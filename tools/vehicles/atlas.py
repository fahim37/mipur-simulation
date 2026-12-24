"""python atlas.py folder : atlas.png and dirt.png to webp. Colour is bled into clear areas so mip levels have no dark fringes."""
import sys, os
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter
d = sys.argv[1]; out = os.environ.get('VEH_OUT') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'assets', 'models'); a = np.array(Image.open(os.path.join(d, 'atlas.png')).convert('RGBA')); m = a[..., 3] < 24; i = distance_transform_edt(m, return_distances=False, return_indices=True); rgb = a[..., :3][i[0], i[1]]; far = np.stack([gaussian_filter(rgb[..., k].astype(np.float32), 6) for k in range(3)], -1); rgb = np.where(m[..., None], far, rgb).astype(np.uint8); o = Image.fromarray(np.concatenate([rgb, a[..., 3:]], -1), 'RGBA')
q = int(sys.argv[2]) if len(sys.argv) > 2 else 84; p = os.path.join(out, 'vehicles_atlas.webp'); o.save(p, quality=q, method=6, exact=True, alpha_quality=80); p2 = os.path.join(out, 'vehicles_dirt.webp'); e = np.array(Image.open(os.path.join(d, 'dirt.png')).convert('RGB')).astype(int); Image.fromarray(np.clip((e + 8) // 17 * 17, 0, 255).astype(np.uint8)).save(p2, lossless=True, quality=100, method=6); print('atlas', os.path.getsize(p) // 1024, 'KB, dirt', os.path.getsize(p2) // 1024, 'KB')
