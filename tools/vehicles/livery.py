"""python livery.py folder out.webp : L<scheme>_<layer>.png (from livery.mjs) to distance fields. One 1024 x 1024 sheet per layer, five schemes under each other, the four sheets as grey planes in one picture."""
import sys, os
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt as edt
d, out = sys.argv[1:3]; N, W, H = 5, 1024, 1024; SP = .050  # metres from the edge to full black or white
pl = []
for k in range(4):
    rows = []; e = np.linspace(0, H, N + 1).round().astype(int)
    for m in range(N):
        a = np.asarray(Image.open(os.path.join(d, f'L{m}_{k}.png')))[..., 3] > 127; s = (2.5 / a.shape[0], 8.15 / a.shape[1]); h = e[m + 1] - e[m]
        f = np.full(a.shape, -1.) if not a.any() else np.ones(a.shape) if a.all() else np.where(a, edt(a, sampling=s), -edt(~a, sampling=s)) / SP
        g = np.asarray(Image.fromarray((np.clip(f, -1, 1) * 127.5 + 127.5).astype(np.float32), 'F').resize((W, h - 4), Image.BOX)); rows.append(np.pad(g, ((2, 2), (0, 0)), 'edge'))
    pl.append(np.concatenate(rows))
s = np.block([[pl[0], pl[1]], [pl[2], pl[3]]]).round().clip(0, 255).astype(np.uint8); Image.fromarray(s, 'L').convert('RGB').save(out, quality=82, method=6); print(s.shape, os.path.getsize(out) // 1024, 'KB')
