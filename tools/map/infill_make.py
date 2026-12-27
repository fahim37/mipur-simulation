"""Houses for the bare plots along the roads outside the first map -> tools/map/infill.json [[ring of 4, floors, type, shop], ...], read by lowhouses.py.
    python tools/map/infill_make.py [map]        the map must be built WITHOUT them (NOFILL=1 in front of map.sh); once, and again after roads or places changed
A plot counts when it is bare ground ('lot', 'dirt'): no road, lane, path, lawn, water, wall, tree, deck, rail, runway, pad or known place in it. Type, floors and shop come from a house nearby, so each quarter keeps its look."""
import json, math, os, re, struct, sys, time, numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely.strtree import STRtree
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); sys.path.insert(0, HERE); from woods import CLEAR
t0 = time.time(); raw = open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'assets/map/dhaka.dhk'), 'rb').read(); n = struct.unpack('<I', raw[4:8])[0]; H = json.loads(raw[8:8 + n]); T = dict(f32='f4', u32='u4', i16='i2', u8='u1', i8='i1', u16='u2'); CH = 256
A = {k: np.frombuffer(raw, T[a['t']], a['n'], 8 + n + a['o']) for k, a in H['arrays'].items()}; assert not H.get('fill'), 'this map has them already'; BT = H['btypes']; GK = H['ground']
S = A['bStart'].astype(int); nb = len(A['bN']); bO = np.r_[0, np.cumsum(A['bN'].astype(int))]; org = np.full((len(S) - 1, 2), np.nan)
for i, k in enumerate(A['cMap'].astype(int)):
    if 0 <= k < len(S) - 1: org[k] = ((H['cx0'] + i % H['nx']) * CH, (H['cz0'] + i // H['nx']) * CH)
OLD = unary_union([box(*org[k], *(org[k] + CH)) for k in range(806) if org[k][0] == org[k][0]]).buffer(12); ALL = unary_union([box(*o, *(o + CH)) for o in org if o[0] == o[0]]).buffer(-25); shapely.prepare(OLD); shapely.prepare(ALL)
sl = np.repeat(np.arange(len(S) - 1), np.diff(S)); xy = A['bXZ'].reshape(-1, 2) / 32. + np.repeat(org[sl], A['bN'].astype(int), 0)
P = np.array([shapely.make_valid(Polygon(xy[bO[i]:bO[i + 1]])) if xy[bO[i], 0] == xy[bO[i], 0] else box(1e6, 1e6, 1e6 + 1, 1e6 + 1) for i in range(nb)], object); ar = shapely.area(P); C = shapely.get_coordinates(shapely.centroid(P))
g0 = A['gStart'].astype(int); gr = np.r_[0, np.cumsum(A['gRings'].astype(int))]; gl = np.r_[0, np.cumsum(A['gLen'].astype(int))]; X = A['gXZ'].reshape(-1, 2) / 64.; bad, own = [], []
for k in range(len(g0) - 1):
    if org[k][0] != org[k][0]: continue
    for g in range(g0[k], g0[k + 1]):
        kd = GK[A['gKind'][g]]
        if kd in ('lot', 'dirt'): continue
        R = [X[gl[r]:gl[r + 1]] + org[k] for r in range(gr[g], gr[g + 1])]; bad.append(shapely.make_valid(Polygon(R[0], R[1:]))); own.append(kd)
def lines(N, XZ, w):
    o = np.r_[0, np.cumsum(A[N].astype(int))]; Q = A[XZ].reshape(-1, 2); return [LineString(Q[o[i]:o[i + 1]]).buffer(w) for i in range(len(o) - 1) if o[i + 1] - o[i] > 1]
V3 = A['dV'].reshape(-1, 3).astype(float)[:, [0, 2]]; T3 = V3[A['dI'].reshape(-1, 3).astype(int)]
# known places: every M.at(x, z) and every row of a PLACES list in src/world, with room round them
pts = []
for f in os.listdir(os.path.join(ROOT, 'src/world')):
    if f.endswith('.js') and ('place' in f or f in ('hatir.js', 'base_site.js', 'kuril_roads.js')): s = open(os.path.join(ROOT, 'src/world', f), encoding='utf8').read(); pts += [(float(a), float(b), 30) for a, b in re.findall(r"(?:\.at\(|\[(?:'\w+', )?)(-?\d{3,4}(?:\.\d+)?), (-?\d{2,4}(?:\.\d+)?)[,\])]", s)]
for f in ('air.js', 'base.js', 'buswork.js', 'missions.js', 'story_data.js', 'boat_data.js', 'crime_data.js', 'race.js', 'rail.js'):
    p = os.path.join(ROOT, 'src/game', f)
    if os.path.exists(p): pts += [(float(a), float(b), 22) for a, b in re.findall(r'[\[(](-?\d{3,4}(?:\.\d+)?), (-?\d{2,4}(?:\.\d+)?)[,\])]', open(p, encoding='utf8').read())]
fu = H.get('fuel') or []; pts += [(float(f[0]), float(f[1]), 32) for f in fu if isinstance(f, list) and len(f) > 1 and not isinstance(f[0], str)]
shut = [shapely.make_valid(Polygon(np.array(r).reshape(-1, 2))) for r in (H.get('closed') or []) if len(r) > 5]
BAD = [*bad, *P, *lines('wN', 'wXZ', .5), *lines('rN', 'rXZ', 9), *shapely.buffer(shapely.make_valid(shapely.polygons(T3)), 2.5), *[Point(x, z).buffer(r) for x, z, r in pts], *getattr(CLEAR, 'geoms', [CLEAR]), box(5330, -870, 5545, -555), *shut]; BAD = np.array(BAD, object); shapely.prepare(BAD); BTREE = STRtree(BAD); t = A['wT'].reshape(-1, 3); TT = cKDTree(t[:, :2])
woods = STRtree([shapely.make_valid(Polygon(R)) for w, R in json.load(open(os.path.join(HERE, 'woods.json')))])
name = np.array([BT[q].split(':')[0] for q in A['bTy']]); lv = A['bLv'].astype(int); good = np.where((ar > 90) & (ar < 700) & (lv >= 3) & (lv <= 13) & np.isin(name, ('res', 'comm', 'flat', 'tower', 'glass')))[0]; NT = cKDTree(C[good]); print('places kept free', len(pts), 'closed', len(shut), 'read', round(time.time() - t0, 1), 's')
eo = np.r_[0, np.cumsum(A['eN'].astype(int))]; EX = A['eXZ'].reshape(-1, 2).astype(float); new = []; cells = {}; stat = {}
def near(q):
    b = q.bounds; return [m for i in range(int(b[0] // 40) - 1, int(b[2] // 40) + 2) for j in range(int(b[1] // 40) - 1, int(b[3] // 40) + 2) for m in cells.get((i, j), ())]
def free(q, gap):
    if not ALL.contains(q) or OLD.intersects(q) or len(BTREE.query(q.buffer(gap, join_style=2), predicate='intersects')): return False
    c = q.centroid
    if len(woods.query(q, predicate='intersects')): return False
    for i in TT.query_ball_point((c.x, c.y), 16):
        if q.distance(Point(t[i, 0], t[i, 1])) < 1.6: return False
    return not any(m.distance(q) < 1.3 for m in near(q))
def openings(L, W, side, K):
    """For every 1.5 m of the road and every distance from it: is the middle of a small house there on free ground? (all points of a road at once)"""
    s = np.arange(0, L.length + 1.5, 1.5); a, b = shapely.get_coordinates(shapely.line_interpolate_point(L, np.maximum(0, s - 3))), shapely.get_coordinates(shapely.line_interpolate_point(L, np.minimum(L.length, s + 3))); d = b - a; d /= np.maximum(1e-6, np.hypot(d[:, 0], d[:, 1]))[:, None]; c = shapely.get_coordinates(shapely.line_interpolate_point(L, np.minimum(s, L.length))); N = np.stack((-d[:, 1], d[:, 0]), 1) * side; off = np.arange(W / 2 + 1.5, W / 2 + (19.6 if K <= 3 else 13.6), 1.5) + 5
    q = (c[:, None] + N[:, None] * off[None, :, None]).reshape(-1, 2); ok = shapely.contains_xy(ALL, q[:, 0], q[:, 1]) & ~shapely.contains_xy(OLD, q[:, 0], q[:, 1]); w = np.where(ok)[0]
    if len(w): hit = BTREE.query(shapely.points(q[w]), predicate='intersects')[0]; ok[w[np.unique(hit)]] = False
    return ok.reshape(len(s), -1)
order = sorted((e for e in range(len(A['eN'])) if A['eK'][e] <= 7 and not A['eF'][e] & 3), key=lambda e: (A['eK'][e], e))
for e in order:
    p = EX[eo[e]:eo[e + 1]]; L = LineString(p) if len(p) > 1 else None; K = int(A['eK'][e])
    if L is None or L.length < 16 or not ALL.intersects(L): continue
    W = float(A['eW'][e]) / (1 if A['eW'].dtype.kind == 'f' else 10); W = W if 2.5 < W < 60 else 8
    for side in (-1, 1):
        s = 3.; OP = openings(L, W, side, K)
        if not OP.any(): continue
        while s < L.length - 5:
            u = (int(s * 8) * 73856093 ^ e * 19349663 ^ (side + 2) * 83492791) & 0xffffff; h = lambda k: (u * (k * 2 + 7919) >> 5) % 1009 / 1009.
            put = None
            if h(9) > .07:
                for w, d in ((19 + 5 * h(1), 17 + 4 * h(2)), (15 + 2 * h(1), 14 + 2 * h(2)), (11.5, 12), (9, 10)):
                    m = s + w / 2
                    if m > L.length: continue
                    a, b = L.interpolate(max(0, m - 3)), L.interpolate(min(L.length, m + 3)); l = math.hypot(b.x - a.x, b.y - a.y) or 1; ux, uz = (b.x - a.x) / l, (b.y - a.y) / l; nx, nz = -uz * side, ux * side; c = L.interpolate(m)
                    if m > L.length: continue
                    for io, off in enumerate(np.arange(W / 2 + 1.5, W / 2 + (19.6 if K <= 3 else 13.6), 1.5)):
                        if not OP[int(m / 1.5), io]: continue
                        q = Polygon([(c.x + ux * i * w / 2 + nx * (off + j * d), c.y + uz * i * w / 2 + nz * (off + j * d)) for i, j in ((-1, 0), (1, 0), (1, 1), (-1, 1))])
                        if free(q, .7): put = (q, w, d, off, ux, uz, nx, nz, c); break
                    if put: break
            if not put: s += 4.5; continue
            q, w, d, off, ux, uz, nx, nz, c = put; rows = 3 if K <= 4 else 2
            for r in range(rows):
                if r:
                    o2 = off + r * (d + 3.2 + 2 * h(20 + r)); q = Polygon([(c.x + ux * i * w / 2 + nx * (o2 + j * d), c.y + uz * i * w / 2 + nz * (o2 + j * d)) for i, j in ((-1, 0), (1, 0), (1, 1), (-1, 1))])
                    if h(30 + r) < .1 or not free(q, .7): continue
                x, z = q.centroid.x, q.centroid.y; D, I = NT.query((x, z), 14); I = I[D < 190]
                if not len(I): continue
                g = good[I[int(h(40 + r) * len(I))]]; f = int(np.clip(lv[g] + int(h(50 + r) * 3) - 1, 3, 12 if q.area > 190 else 8 if q.area > 120 else 6)); shop = max(int(A['bShop'][g]), 0 if h(12) < .22 else 3 if h(12) < .6 else 2) if r == 0 and K <= 3 else int(A['bShop'][g]) if r == 0 else 0
                new.append([[[round(a, 2), round(b, 2)] for a, b in q.exterior.coords[:4]], f, BT[A['bTy'][g]], shop]); stat[K] = stat.get(K, 0) + 1
                for i in range(int(q.bounds[0] // 40), int(q.bounds[2] // 40) + 1):
                    for j in range(int(q.bounds[1] // 40), int(q.bounds[3] // 40) + 1): cells.setdefault((i, j), []).append(q)
            s += w + 1.4 + 2.2 * h(3)
json.dump(new, open(os.path.join(HERE, 'infill.json'), 'w'), separators=(',', ':')); print('new houses', len(new), 'per kind of road', stat, 'area', round(sum(Polygon(r[0]).area for r in new)), 'mean floors', round(np.mean([r[1] for r in new]), 1), round(time.time() - t0, 1), 's')
