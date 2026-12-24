"""Asphalt (4) and city dust (16), second version: small grain, nothing that catches the eye when it repeats.
The mask channel, which ground does not need for tint, carries an even noise the ground shader uses for patches, dust and wear. OUT=preview.png for a look."""
import numpy as np, json, os
from PIL import Image, ImageDraw, ImageFilter
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../assets/textures')
def noise(n, beta, lo, hi, seed):
    r = np.random.default_rng(seed); f = np.fft.fftfreq(n) * n; k = np.hypot(*np.meshgrid(f, f)); k[0, 0] = 1; a = np.where((k >= lo) & (k <= hi), k ** -beta, 0); a[0, 0] = 0
    v = np.fft.ifft2(np.fft.fft2(r.standard_normal((n, n))) * a).real; return v / v.std()
def flat(v): # even spread 0..1, so a threshold t covers a share t of the ground
    o = np.empty(v.size); o[np.argsort(v.ravel())] = np.linspace(0, 1, v.size); return o.reshape(v.shape)
def cracks(n, count, seed, branch=0.5, steps=(60, 220)):
    r = np.random.default_rng(seed); im = Image.new('L', (n * 3, n * 3), 0); d = ImageDraw.Draw(im)
    def run(x, y, a, L):
        for _ in range(L):
            a += r.normal(0, .2); q = (x + np.cos(a) * 4, y + np.sin(a) * 4)
            for i in range(3):
                for j in range(3): d.line([(x + i * n, y + j * n), (q[0] + i * n, q[1] + j * n)], fill=int(r.uniform(130, 255)), width=1)
            x, y = q[0], q[1]
            if r.uniform() < branch * .02 and L > 30: run(x, y, a + r.choice([-1, 1]) * r.uniform(.5, 1.2), L // 3)
    for _ in range(count): run(*r.uniform(0, n, 2), r.uniform(0, 6.28), int(r.integers(*steps)))
    return np.asarray(im.crop((n, n, 2 * n, 2 * n)).filter(ImageFilter.GaussianBlur(.55))) / 255
def save(i, name, n, col, h, rough, mask, tile, depth):
    q = np.clip(col, 0, 1); Image.fromarray((q * 255).astype(np.uint8)).save(f'{D}/{i:02d}_{name}_a.webp', quality=84)
    o = np.zeros((n, n * 3 // 2), np.uint8); o[:, :n] = np.clip(h, 0, 1) * 255; s = lambda v: np.asarray(Image.fromarray((np.clip(v, 0, 1) * 255).astype(np.uint8)).resize((n // 2, n // 2), Image.LANCZOS)); o[:n // 2, n:] = s(rough); o[n // 2:, n:] = s(mask); Image.fromarray(o).save(f'{D}/{i:02d}_{name}_h.webp', quality=86)
    L = json.load(open(f'{D}/layers.json')); l = np.where(q <= .04045, q / 12.92, ((q + .055) / 1.055) ** 2.4); L[name].update(size=n, tile=tile, depth=depth, mean=[round(float(v), 4) for v in l.mean((0, 1))]); json.dump(L, open(f'{D}/layers.json', 'w'), indent=1); print(name, L[name])
# asphalt, 6 m: aggregate of 1 to 2 cm in dark binder, worn paler where the stones show, hairline cracks with dust in them
n = 768; g = noise(n, .15, 90, 384, 1); g2 = noise(n, .5, 40, 200, 2); w = noise(n, 1.3, 2, 40, 3); stone = np.clip((g - .9) * .55, 0, 1); pit = np.clip((-g - 1.2) * .6, 0, 1); cr = cracks(n, 5, 7)
v = .405 + .018 * g + .012 * g2 + .016 * w; c = np.stack([v * 1.0, v * .992, v * .972], -1); c = c * (1 - .20 * pit[..., None]) + stone[..., None] * np.array([.085, .082, .075]); c *= 1 - .34 * cr[..., None]
save(4, 'asphalt', n, c, .55 + .11 * g + .05 * g2 + .05 * w - .4 * cr, .80 - .05 * stone + .03 * w, flat(noise(n, 1.45, 1, 90, 21)), 6.0, .006)
# dust, 3 m: trodden grey-brown earth, few flat stones in nearly the same colour, a rare brick crumb
n = 512; b, f, m = noise(n, 1.2, 2, 60, 4), noise(n, .4, 40, 256, 5), noise(n, 1.7, 1, 10, 6); r = np.random.default_rng(8); h = .4 + .07 * b + .045 * f; c = np.array([.585, .535, .462]) * (1 + .055 * b + .045 * f + .05 * m)[..., None]
for i in range(1500):
    cx, cy, R = r.integers(0, n), r.integers(0, n), r.uniform(.8, 2.7) if i % 9 else r.uniform(2.6, 4.2); k = int(R + 2); y, x = np.mgrid[-k:k + 1, -k:k + 1]; a = r.uniform(0, 3.14); u, z = x * np.cos(a) + y * np.sin(a), -x * np.sin(a) + y * np.cos(a); q = np.clip(1.25 * (1 - (u / R) ** 2 - (z / (R * r.uniform(.55, 1))) ** 2), 0, 1); iy, ix = (y + cy) % n, (x + cx) % n
    t = np.array([.47, .30, .24]) if r.uniform() < .10 else np.array([.60, .565, .51]) * r.uniform(.78, 1.10); c[iy, ix] = c[iy, ix] * (1 - q[..., None] * .8) + t * q[..., None] * .8; h[iy, ix] = np.where(q > .05, np.maximum(h[iy, ix], .40 + .10 * R * q), h[iy, ix])
save(16, 'dust', n, c, h, .90 + .03 * f, flat(noise(n, 1.35, 1, 128, 22)), 3.0, .010)
if os.environ.get('OUT'): Image.fromarray(np.hstack([np.asarray(Image.open(f'{D}/{x}_a.webp').convert('RGB').resize((768, 768))) for x in ('04_asphalt', '16_dust')] + [np.asarray(Image.open(f'{D}/16_dust_h.webp').convert('RGB').resize((1152, 768)))])).save(os.environ['OUT'])
