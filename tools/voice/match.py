# Finds which script line each phrase of a new recording is (recordings may skip lines) and writes tools/voice/plans/<character>.json.
# python tools/voice/match.py "assets/voice/raw/<file>" <character, e.g. 03_cng_driver> [gap seconds; found by itself when every line was recorded]
# Uses the Whisper medium model; WHISPER_DIR = folder of a copy that is already on the PC. About a second for each phrase and candidate line.
import json, os, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
from faster_whisper.tokenizer import Tokenizer
raw, plan = sys.argv[1:3]; name = plan.rstrip('0123456789').rstrip('_') if plan[-2] == '_' else plan; part = int(plan[-1]) if plan != name else 0; gap = float(sys.argv[3]) if len(sys.argv) > 3 else 0
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
L = [l for l in json.load(open(os.path.join(root, 'tools/voice/lines.json'), encoding='utf8')) if l['file'] == name]
T = [l for l in L if part and l.get('take') == part]; L = T or [l for l in L if 'take' not in l]  # lines added later carry the number of their recording
if part and not T: h = -(-len(L) // 2); L = L[:h] if part == 1 else L[h:]  # for example 12_hero_1, 12_hero_2: a script recorded in two halves
a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', raw, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
n = len(a) // 160; db = np.convolve(20 * np.log10(np.sqrt((a[:n * 160].reshape(n, 160) ** 2).mean(1)) + 1e-6), np.ones(3) / 3, 'same')
on = np.flatnonzero(db > np.percentile(db, 95) - 32); g = np.sort(np.diff(on))[::-1] / 100
if not gap: gap = (g[len(L) - 2] + g[len(L) - 1]) / 2 if len(L) > 1 and g[len(L) - 2] > 1.3 * g[len(L) - 1] else 0.5  # as many clear pauses as the script has? cut there
cut = np.flatnonzero(np.diff(on) > gap * 100)
seg = [(int(s), int(e)) for s, e in zip([on[0], *on[cut + 1]], [*on[cut], on[-1]]) if e - s > 8]
m = WhisperModel(os.environ.get('WHISPER_DIR', 'medium'), device='cpu', compute_type='int8', cpu_threads=6)
tk = Tokenizer(m.hf_tokenizer, True, task='transcribe', language='bn'); K, N = len(L), len(seg); slack = 1 if N == K else max(4, K - N + 2)
score = np.full((N, K), -9.0); pair = {}
for i, (s, e) in enumerate(seg):
    x = a[max(0, s * 160 - 1600):e * 160 + 2400]; f = m.feature_extractor(x)[:, :3000]; enc = m.encode(np.pad(f, ((0, 0), (0, 3000 - f.shape[1]))))
    lp = lambda t: float(np.mean(np.log(np.array(m.model.align(enc, list(tk.sot_sequence), [tk.encode(' ' + t)[:200]], [min(3000, len(x) // 160)], median_filter_width=7)[0].text_token_probs) + 1e-9)))
    mid = i * (K - 1) / max(1, N - 1)
    for k in range(K):
        if abs(k - mid) <= slack: score[i, k] = lp(L[k]['text'])
    b = int(score[i].argmax()); r = np.sort(score[i])[::-1]
    for k in (b - 1, b) if N != K else ():  # two lines run together?
        if 0 <= k < K - 1: pair[i, k] = lp(L[k]['text'] + ' ' + L[k + 1]['text'])
    j = max((v, k) for (q, k), v in pair.items() if q == i) if any(q == i for q, _ in pair) else (-9, 0)
    print(f"{s / 100:6.2f}-{e / 100:6.2f}  line {L[b]['n']:>2} {r[0]:.2f} (next best {r[1]:.2f}){'   MAYBE TWO LINES ' + str(L[j[1]]['n']) + '+' if j[0] > r[0] else ''}  {L[b]['text'][:50]}", flush=True)
D = np.full((N + 1, K + 1), -1e9); D[0] = 0; B = {}  # best order-keeping assignment
for i in range(1, N + 1):
    for k in range(i, K + 1):
        v, w = D[i - 1, k - 1] + score[i - 1, k - 1], D[i, k - 1]
        D[i, k], B[i, k] = (v, 1) if v >= w else (w, 0)
i, k, R = N, K, []
while i > 0 and (i, k) in B:
    if B[i, k]: R.append((i - 1, k - 1)); i -= 1
    k -= 1
if i: raise SystemExit('More phrases than script lines: raise the gap, or split by hand.')
lines = [{'n': L[k]['n'], 'a': seg[i][0] / 100, 'b': seg[i][1] / 100, 'text': L[k]['text']} for i, k in reversed(R)]
p = os.path.join(root, 'tools/voice/plans', plan + '.json'); json.dump({'raw': os.path.basename(raw), 'target': 7.6, 'max': 1.45, 'lines': lines}, open(p, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print('wrote', p, len(lines), 'lines; not in the recording:', [l['n'] for l in L if l['n'] not in {q['n'] for q in lines}])
