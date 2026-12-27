"""Takes the bank, lamps, benches ... off the strips that became water (lake_strips.json). Rewrites src/world/hatir_data.js; can be run again."""
import json, os, re, numpy as np, shapely
from shapely.geometry import LineString, Polygon, Point
from shapely.ops import unary_union
H = os.path.dirname(os.path.abspath(__file__)); F = os.path.join(H, '..', '..', 'src', 'world', 'hatir_data.js'); S = unary_union([Polygon(r) for r in json.load(open(os.path.join(H, 'lake_strips.json')))])
t = open(F, encoding='utf8').read()
def get(n): return json.loads(re.search(r'export const ' + n + r' = (\[.*?\]);\n', t, re.S).group(1))
def lake():
    """Water of the finished map near the bridges."""
    import struct
    raw = open(os.path.join(H, '..', '..', 'assets', 'map', 'dhaka.dhk'), 'rb').read(); n = struct.unpack('<I', raw[4:8])[0]; h = json.loads(raw[8:8 + n]); T = dict(f32='f4', u32='u4', i16='i2', u8='u1', i8='i1', u16='u2'); A = {k: np.frombuffer(raw, T[a['t']], a['n'], 8 + n + a['o']) for k, a in h['arrays'].items()}
    g0 = A['gStart'].astype(int); gr = np.r_[0, np.cumsum(A['gRings'].astype(int))]; gl = np.r_[0, np.cumsum(A['gLen'].astype(int))]; X = A['gXZ'].reshape(-1, 2); W = []
    for cx in range(10, 23):
        for cz in range(13, 26):
            k = int(A['cMap'][(cz - h['cz0']) * h['nx'] + cx - h['cx0']])
            if 0 <= k < len(g0) - 1:
                for g in range(g0[k], g0[k + 1]):
                    if h['ground'][A['gKind'][g]] == 'water': R = [X[gl[r]:gl[r + 1]] / 64. + (cx * 256, cz * 256) for r in range(gr[g], gr[g + 1])]; W.append(shapely.make_valid(Polygon(R[0], R[1:])).buffer(.05))
    return unary_union(W)
def put(n, v): global t; t = re.sub(r'(export const ' + n + r' = )\[.*?\];\n', lambda m: m.group(1) + json.dumps(v, separators=(',', ':')) + ';\n', t, count=1, flags=re.S)
WET = lake().buffer(-.3); BR = unary_union([LineString(np.array(b['c']).reshape(-1, 5)[:, :2]).buffer(17, cap_style=2) for b in get('BRIDGES')]); shapely.prepare(WET); out, cut = [], 0
for s in get('SHORE'):
    p = np.array(s).reshape(-1, 2); run = [p[0]]
    for a, b in zip(p, p[1:]):
        d = b - a; l = np.hypot(*d) or 1; m = (a + b) / 2; n = np.array([-d[1], d[0]]) / l
        # the bank stands on ground that is gone: 1.5 m on its land side is the strip
        if S.distance(Point(m + n * 1.5)) < .3 or (S.distance(Point(m)) < 1.2 and l < 40 and S.distance(Point(m + n * 3)) < .3) or (BR.contains(Point(m)) and WET.contains(Point(m + n * 1.5))):
            cut += l
            if len(run) > 1: out.append(run)
            run = [b]
        else: run.append(b)
    if len(run) > 1: out.append(run)
put('SHORE', [[round(float(v), 1) for q in r for v in q] for r in out]); print('bank taken away', round(cut), 'm')
for n in ('LAMPS', 'BENCH', 'STEPS', 'KIOSK', 'BEDS', 'FIRE', 'VIEWS'):
    a = get(n); k = [a[i:i + 3] for i in range(0, len(a), 3)]; g = [q for q in k if S.distance(Point(q[0], q[1])) > .6]
    if len(g) < len(k): print(n, len(k) - len(g), 'away'); put(n, [v for q in g for v in q])
open(F, 'w', encoding='utf8', newline='\n').write(t)
