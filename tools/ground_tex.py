"""Two extra tiling ground layers: dusty city soil and rough lawn. Same packing as the other layers (_a colour, _h height | rough over mask)."""
import numpy as np, json, os
from PIL import Image
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../assets/textures'); n = 512; rg = np.random.default_rng(5)
def noise(beta, lo=0, hi=1e9, seed=0):
    r = np.random.default_rng(seed); f = np.fft.fftfreq(n) * n; k = np.hypot(*np.meshgrid(f, f)); k[0, 0] = 1; a = np.where((k >= lo) & (k <= hi), k ** -beta, 0); a[0, 0] = 0
    v = np.fft.ifft2(np.fft.fft2(r.standard_normal((n, n))) * a).real; v -= v.min(); return v / v.max()
def norm(v): v = v - v.min(); return v / v.max()
def dots(count, r0, r1, seed): # tiling pebbles: height field of small domes
    r = np.random.default_rng(seed); h = np.zeros((n, n)); idv = np.zeros((n, n))
    for _ in range(count):
        cx, cy, R = r.integers(0, n), r.integers(0, n), r.uniform(r0, r1); k = int(R + 2); y, x = np.mgrid[-k:k + 1, -k:k + 1]; an = r.uniform(0, 3.14); u = x * np.cos(an) + y * np.sin(an); w = -x * np.sin(an) + y * np.cos(an); q = 1 - (u / R) ** 2 - (w / (R * r.uniform(.6, 1))) ** 2; d = np.sqrt(np.maximum(q, 0)) * R / r1; iy, ix = (y + cy) % n, (x + cx) % n; m = d > h[iy, ix]; h[iy, ix] = np.where(m, d, h[iy, ix]); idv[iy, ix] = np.where(m, r.uniform(), idv[iy, ix])
    return h, idv
def save(i, name, col, h, rough, mask, tile, depth):
    Image.fromarray(np.clip(col * 255, 0, 255).astype(np.uint8)).save(f'{D}/{i}_{name}_a.webp', quality=86); o = np.zeros((n, n * 3 // 2), np.uint8); o[:, :n] = np.clip(h * 255, 0, 255); s = lambda v: np.asarray(Image.fromarray(np.clip(v * 255, 0, 255).astype(np.uint8)).resize((n // 2, n // 2), Image.LANCZOS)); o[:n // 2, n:] = s(rough); o[n // 2:, n:] = s(mask); Image.fromarray(o).save(f'{D}/{i}_{name}_h.webp', quality=88)
    L = json.load(open(f'{D}/layers.json')); L[name] = dict(index=i, size=n, tile=tile, depth=depth); json.dump(L, open(f'{D}/layers.json', 'w'), indent=1)
b, f, g = noise(1.1, 2, 60, 1), noise(.6, 20, 256, 2), noise(1.6, 1, 12, 3); p, idv = dots(2600, 1.2, 4.2, 4); crumb, ci = dots(9000, .7, 1.6, 9)
h = norm(b * .5 + f * .18 + p * .5 + crumb * .15); base = np.array([.60, .525, .42]); c = base * (0.74 + .30 * b + .12 * f + .16 * g)[..., None]; st = np.stack([.62 + .2 * idv, .57 + .18 * idv, .50 + .18 * idv], -1); c = np.where((p > .12)[..., None], st * (0.75 + .4 * p)[..., None], c); c = np.where((crumb > .3)[..., None] & (ci > .8)[..., None], np.array([.50, .27, .20]), c)
save(16, 'dust', c, h, .86 + .1 * f - .1 * p, np.zeros((n, n)), 2.4, .012)
# lawn: thousands of short strokes
hh = np.zeros((n, n)); cc = np.ones((n, n, 3)) * np.array([.40, .345, .25]) * (.75 + .5 * f)[..., None]; r = np.random.default_rng(12); dens = noise(1.4, 1, 10, 21)
for _ in range(15000):
    x, y = r.uniform(0, n, 2)
    if dens[int(y), int(x)] < r.uniform(.18, .62): continue
    a = r.uniform(0, 6.283); L = r.uniform(7, 17); k = r.uniform(.6, 1.0); dry = r.uniform() < .26; q = np.array([.56, .52, .30]) if dry else np.array([.33, .43, .17]); q = q * r.uniform(.65, 1.2); t = np.linspace(0, 1, int(L * 1.4)); X = (x + np.cos(a) * t * L + np.sin(a) * t * t * 2).astype(int) % n; Y = (y + np.sin(a) * t * L).astype(int) % n; z = k * (.35 + .65 * np.sin(t * 2.6)); m = z > hh[Y, X]; hh[Y[m], X[m]] = z[m]; cc[Y[m], X[m]] = q * (.55 + .5 * z[m])[:, None]
save(17, 'grass', cc, np.maximum(hh, .15 * f), .8 + .1 * f, np.zeros((n, n)), 1.7, .03); print({k: v['index'] for k, v in json.load(open(f'{D}/layers.json')).items()})
Image.fromarray(np.hstack([np.clip(c * 255, 0, 255), np.clip(cc * 255, 0, 255)]).astype(np.uint8)).save(os.environ.get('OUT', 'gt.png'))
