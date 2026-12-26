"""How much sky each spot sees between the buildings (4 m grid) -> assets/map/skyview.webp. R = open sky at ground level, G = typical height of the walls around, B = 255 on water/grass edges unused."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_map import *
import pickle
from PIL import Image, ImageDraw
D = pickle.load(open(os.path.join(ROOT, 'data', 'stage1.pkl'), 'rb')); S = 4.0  # python tools/map/sky_view.py kuril ...: with the joined regions
for nm in sys.argv[1:]: RO = os.environ.get('REGION_OUT', OUT); q = pickle.load(open(os.path.join(RO if os.path.exists(os.path.join(RO, f'region_{nm}.pkl')) else OUT, f'region_{nm}.pkl'), 'rb')); D['arr'] = np.r_[D['arr'], q['arr']]; D['lv'] = np.r_[D['lv'], q['lv']]; X1, Z1 = max(X1, q['bounds'][2]), max(Z1, q['bounds'][3])
W, H = int((X1 - X0) / S) + 1, int((Z1 - Z0) / S) + 1; K = 2
im = Image.new('L', (W * K, H * K), 0); d = ImageDraw.Draw(im)
for g, l in zip(D['arr'], D['lv']): d.polygon([((x - X0) / S * K, (z - Z0) / S * K) for x, z in shapely.get_coordinates(g.exterior)], fill=int(min(255, l * 3.2 * 4)))
h = np.asarray(im, np.float32).reshape(H, K, W, K) / 4; cover = (h > 0).mean((1, 3)); hm = h.max((1, 3)); log('raster', W, H)
sv = np.zeros((H, W), np.float32); wall = np.zeros((H, W), np.float32); wn = np.zeros((H, W), np.float32); N = 16
base = np.where(cover > .5, 0, 0).astype(np.float32)
for a in range(N):
    t = np.zeros((H, W), np.float32); dx, dz = math.cos(a / N * 2 * math.pi), math.sin(a / N * 2 * math.pi)
    for r in (1, 2, 3, 4, 6, 8, 11, 15, 20, 27):
        ix, iz = int(round(dx * r)), int(round(dz * r)); q = np.zeros_like(hm); sy = slice(max(0, -iz), min(H, H - iz)); sx = slice(max(0, -ix), min(W, W - ix)); q[sy, sx] = (hm * np.minimum(1, cover * 1.4))[sy.start + iz:sy.stop + iz, sx.start + ix:sx.stop + ix]; t = np.maximum(t, q / (math.hypot(ix, iz) * S * .92)); 
        if r <= 4: wall += q; wn += q > 0
    sv += 1 / (1 + t * t) / N # cos^2 weighted horizon
from scipy.ndimage import gaussian_filter
sv = gaussian_filter(sv, .7); wall = gaussian_filter(np.where(wn > 0, wall / np.maximum(wn, 1), 0), 1.2); log('sky view', sv.min(), sv.mean())
o = np.stack([np.clip(sv * 255, 0, 255), np.clip(wall * 5, 0, 255), np.zeros_like(sv)], -1).astype(np.uint8); TO = os.path.join(os.environ.get('REGION_OUT', OUT), 'skyview.webp'); Image.fromarray(o).save(TO, quality=82, method=6); print(os.path.getsize(TO) // 1024, 'KB', o.shape)
