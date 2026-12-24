# Takes one raw recording apart into its script lines, tightens slow delivery and dead air, and evens the loudness.
# python tools/voice/pace.py <raw file> <out dir> <plan.json>
#   plan.json: { "target": 7.4, "lines": [ { "n": 1, "a": 0.0, "b": 3.4, "text": "..." }, ... ] }   a, b = seconds in the recording
# Prints one row per line: syllables a second before and after, and writes <out dir>/<n>.wav (44.1 kHz mono).
import json, re, subprocess, sys
import numpy as np

SR = 44100
raw, out, plan = sys.argv[1], sys.argv[2], json.load(open(sys.argv[3], encoding='utf8'))
PAUSE = plan.get('pause', 0.16)      # longest silence kept inside a line
TARGET = plan['target']              # wanted syllables a second while talking
MAX = plan.get('max', 1.5)           # never stretch a phrase more than this


def syllables(t):
    """Rough count for Bangla: written vowels, plus half of the vowels that are only implied."""
    t = re.sub('ড়', 'ড', re.sub('ঢ়', 'ঢ', re.sub('য়', 'য', t)))
    c = 0.0
    for w in re.findall('[\u0980-\u09ff]+', t):
        c += max(1, len(re.findall('[অআইঈউঊঋএঐওঔািীুূৃেৈোৌ]', w))) + max(0, len(re.findall('[ক-হ](?![া-্])', w)) - 1) * 0.5
    return c


def ff(args, data=None):
    r = subprocess.run(['ffmpeg', '-v', 'error', *args], input=data, capture_output=True)
    if r.returncode: raise SystemExit(r.stderr.decode())
    return r.stdout


def pcm(x): return np.asarray(x, np.float32).tobytes()


F32 = ['-ac', '1', '-ar', str(SR), '-f', 'f32le']


def stretch(x, k):
    """Faster without a higher voice. Formants stay where they are."""
    if abs(k - 1) < 0.02: return x
    pad = np.zeros(SR // 10, np.float32)
    y = np.frombuffer(ff([*F32, '-i', '-', '-af', f'rubberband=tempo={k:.4f}:transients=mixed:formant=preserved:pitchq=quality:window=short', *F32, '-'], pcm(np.concatenate([x, pad]))), np.float32)
    return y[:int(len(x) / k + SR * 0.02)]


def level(x, hop):
    n = max(1, len(x) // hop)
    e = 20 * np.log10(np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-6)
    return np.convolve(np.pad(e, 1, 'edge'), np.ones(3) / 3, 'valid')


def beats(x):
    """Syllable peaks in the loudness curve, to see where inside a line the speaker drags."""
    b = np.frombuffer(ff([*F32, '-i', '-', '-af', 'highpass=f=250,lowpass=f=3200', *F32, '-'], pcm(x)), np.float32)
    e = level(b, SR // 100); e = np.convolve(np.pad(e, 2, 'edge'), np.ones(5) / 5, 'valid'); n = 0; lo = e[0]; hi = -99.0; up = True
    for v in e:
        if up:
            hi = max(hi, v)
            if v < hi - 1.8: n += hi > floor + 8; up = False; lo = v
        else:
            lo = min(lo, v)
            if v > lo + 1.8: up = True; hi = v
    return max(1, n + (1 if up and hi > floor + 8 else 0))


a = np.frombuffer(ff(['-i', raw, *F32, '-']), np.float32)
hop = SR // 100
floor = np.percentile(level(a, hop), 95) - 34
fade = lambda x, i, o: x * np.minimum(1, np.minimum(np.arange(len(x)) / (i * SR), np.arange(len(x))[::-1] / (o * SR)))
tot0 = tot1 = 0
for q in plan['lines']:
    x = a[max(0, int((q['a'] - 0.05) * SR)):int((q['b'] + 0.12) * SR)]
    on = np.flatnonzero(level(x, hop) > floor)
    if not len(on): print(q['n'], 'EMPTY'); continue
    # phrases: speech between silences longer than 90 ms
    br = np.flatnonzero(np.diff(on) > 9)
    ph = list(zip([on[0], *on[br + 1]], [*on[br], on[-1]]))
    talk = sum(e - s + 1 for s, e in ph) / 100
    syl = syllables(q['text']); rate = syl / talk
    cut = [x[max(0, (s - 2) * hop):min(len(x), (e + 4) * hop)] for s, e in ph]
    nb = np.array([beats(c) for c in cut], float); dur = np.array([(e - s + 1) / 100 for s, e in ph]); local = syl * nb / nb.sum() / dur
    top = q.get('max', MAX); base = float(np.clip(TARGET / rate, 1.0, top)); ks = [q.get('tempo') or float(np.clip(0.45 * base + 0.55 * TARGET / r, 1.0, top)) for r in local]
    k = talk / sum(d / kk for d, kk in zip(dur, ks)); parts = []
    for i, (s, e) in enumerate(ph):
        parts.append(fade(stretch(cut[i], ks[i]), 0.004, 0.02))
        if i < len(ph) - 1:
            gap = (ph[i + 1][0] - e) / 100
            parts.append(np.zeros(int(max(0.0, min(PAUSE, gap / k) - 0.06) * SR), np.float32))
    y = np.concatenate(parts).astype(np.float32)
    ff(['-y', *F32, '-i', '-', '-af', 'highpass=f=75,acompressor=threshold=-20dB:ratio=2.5:attack=6:release=90,loudnorm=I=-16:TP=-1.5:LRA=7', '-ac', '1', '-ar', str(SR), f"{out}/{q['n']}.wav"], pcm(y))
    z = np.frombuffer(ff(['-i', f"{out}/{q['n']}.wav", *F32, '-']), np.float32); act = z[np.abs(z) > 0.01]; g = 10 ** ((-15.5 - 20 * np.log10(np.sqrt((act ** 2).mean()))) / 20)
    ff(['-y', *F32, '-i', '-', '-af', 'alimiter=limit=0.9:level=false', '-ac', '1', '-ar', str(SR), f"{out}/{q['n']}.wav"], pcm(z * float(np.clip(g, 0.6, 2.2))))
    d0 = (ph[-1][1] - ph[0][0] + 1) / 100; d1 = len(y) / SR; tot0 += d0; tot1 += d1
    print(f"{q['n']:>3}  {d0:5.2f}s -> {d1:5.2f}s   x{k:4.2f} [{' '.join(f'{v:.2f}' for v in ks)}]   {rate:4.1f} -> {rate * k:4.1f} syl/s   {q['text'][:44]}")
print(f'all  {tot0:5.1f}s -> {tot1:5.1f}s')
