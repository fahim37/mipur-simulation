"""Picture of the built map: python draw_stage1.py x0 z0 x1 z1 px_per_m out.png"""
import pickle, sys, os, numpy as np, shapely
from PIL import Image, ImageDraw
x0, z0, x1, z1, s = map(float, sys.argv[1:6]); D = pickle.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../data/stage1.pkl'), 'rb'))
GK = ['lot', 'road', 'lane', 'walk', 'median', 'grass', 'water', 'dirt', 'pitch', 'path']; C = ['#d9cfbd', '#55565a', '#8b8882', '#c9a78f', '#5f8f4a', '#9cc27c', '#6fa3c4', '#c9ae7f', '#7fb562', '#b7aa92']
im = Image.new('RGB', (int((x1 - x0) * s), int((z1 - z0) * s)), 'white'); d = ImageDraw.Draw(im); P = lambda r: [((a - x0) * s, (b - z0) * s) for a, b in shapely.get_coordinates(r)]
for c, L in D['res'].items():
    if (c[0] + 1) * 256 < x0 or c[0] * 256 > x1 or (c[1] + 1) * 256 < z0 or c[1] * 256 > z1: continue
    for k, q in sorted(L, key=lambda v: v[0]):
        tri = shapely.constrained_delaunay_triangles(q) if hasattr(shapely, 'constrained_delaunay_triangles') else None
        for t in (tri.geoms if tri is not None else [q]): d.polygon(P(t.exterior), fill=C[k])
R = {0: '#1c1c1c', 1: '#7a7a7a', 2: '#1f5fd0', 3: '#d01f2f'}; o = 0
bb = shapely.bounds(D['arr'])
start = np.r_[0, np.cumsum(np.bincount(D['own'], minlength=len(D['arr'])))]
for i in np.where((bb[:, 2] > x0) & (bb[:, 0] < x1) & (bb[:, 3] > z0) & (bb[:, 1] < z1))[0]:
    l = int(D['lv'][i]); t = min(l / 11, 1); p = P(D['arr'][i].exterior); d.polygon(p, fill=(int(250 - 95 * t), int(232 - 170 * t), int(180 - 140 * t)))
    for e, r in zip(range(len(p) - 1), D['role'][start[i]:start[i + 1]]): d.line([p[e], p[e + 1]], fill=R[int(r)], width=1)
for r in D['R']:
    if r['fly']: d.line([((a - x0) * s, (b - z0) * s) for a, b in r['p']], fill='#ff8a00', width=max(2, int(1.2 * s)))
im.save(sys.argv[6]); print(im.size)
