# For a short recording (under 30 s) in which every line was spoken but the pauses between lines are no longer than those inside: aligns the whole text and
# cuts at the pause nearest to each change of line. python tools/voice/split.py "assets/voice/raw/<file>" <character_take, e.g. 02_bus_helper_2>
import json, os, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
from faster_whisper.tokenizer import Tokenizer
raw, plan = sys.argv[1:3]; name, take = plan[:-2], int(plan[-1]); root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
L = [l for l in json.load(open(os.path.join(root, 'tools/voice/lines.json'), encoding='utf8')) if l['file'] == name and l.get('take') == take]
a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', raw, '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
n = len(a) // 160; db = np.convolve(20 * np.log10(np.sqrt((a[:n * 160].reshape(n, 160) ** 2).mean(1)) + 1e-6), np.ones(3) / 3, 'same'); on = np.flatnonzero(db > np.percentile(db, 95) - 32)
m = WhisperModel(os.environ.get('WHISPER_DIR', 'medium'), device='cpu', compute_type='int8', cpu_threads=4)
tk = Tokenizer(m.hf_tokenizer, True, task='transcribe', language='bn'); f = m.feature_extractor(a)[:, :3000]; enc = m.encode(np.pad(f, ((0, 0), (0, 3000 - f.shape[1]))))
T = [tk.encode(' ' + l['text']) for l in L]; A = T if sum(map(len, T)) < 440 else T[:-1]  # the model reads at most 448 tokens
r = m.model.align(enc, list(tk.sot_sequence), [sum(A, [])], [min(3000, n)], median_filter_width=7)[0]
at = {}
for t, x in r.alignments: at.setdefault(t, x * .02)
d = np.diff(on); gaps = [(on[k] / 100, on[k + 1] / 100) for k in np.flatnonzero(d >= 7)]; cut, pos = [], 0
for t in T[:-1]:
    pos += len(t); w = at.get(pos, at[max(k for k in at if k <= pos)]); g = max(gaps, key=lambda g: min(g[1] - g[0], .45) - .55 * abs((g[0] + g[1]) / 2 - w)); cut.append(g); print(f'change of line at {w:.2f}, cut in the pause {g[0]:.2f}-{g[1]:.2f}')
S = [on[0] / 100, *[g[1] for g in cut]]; E = [*[g[0] for g in cut], on[-1] / 100]; assert all(b > s for s, b in zip(S, E)), 'cuts out of order'
lines = [{'n': l['n'], 'a': round(float(s), 2), 'b': round(float(b), 2), 'text': l['text']} for l, s, b in zip(L, S, E)]
# check: does each piece fit its own line best?
for i, l in enumerate(lines):
    x = a[max(0, int(l['a'] * 16000) - 1200):int(l['b'] * 16000) + 1600]; f = m.feature_extractor(x)[:, :3000]; e = m.encode(np.pad(f, ((0, 0), (0, 3000 - f.shape[1]))))
    sc = [float(np.mean(np.log(np.array(m.model.align(e, list(tk.sot_sequence), [t], [min(3000, len(x) // 160)], median_filter_width=7)[0].text_token_probs) + 1e-9))) for t in T]; print(f"{l['a']:6.2f}-{l['b']:6.2f} line {l['n']} {'ok ' if int(np.argmax(sc)) == i else 'BAD'} {sc[i]:.2f} (others {max([s for j, s in enumerate(sc) if j != i], default=-9):.2f}) {l['text'][:46]}")
json.dump({'raw': os.path.basename(raw), 'target': 7.6, 'max': 1.45, 'lines': lines}, open(os.path.join(root, 'tools/voice/plans', plan + '.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
