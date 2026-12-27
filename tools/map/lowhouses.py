"""No more rows of tin boxes: neighbouring ones become one concrete house of two to six floors on the same ground, single ones a neat small house with a flat roof, a few stay as they are (tea stalls, sheds). Low houses of the other kinds get a floor more here and there.
    python tools/map/lowhouses.py in.dhk out.dhk        once, after hatir_map.py and before add_places.py (which copies `out`)
Round E-Block only the kind and the floors change, not the ground plan. Untouched: every house that has a front of its own (hand_houses.json: x, z of each, from the game), the places in add_places.py."""
import json, math, os, re, struct, sys, time, numpy as np, shapely
from shapely.geometry import Polygon, box
from shapely.strtree import STRtree
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..')); from dhk import write_dhk
t0 = time.time(); raw = open(sys.argv[1], 'rb').read(); n = struct.unpack('<I', raw[4:8])[0]; H = json.loads(raw[8:8 + n]); T = dict(f32='f4', u32='u4', i16='i2', u8='u1', i8='i1', u16='u2'); CH = 256
A = {k: np.frombuffer(raw, T[a['t']], a['n'], 8 + n + a['o']).copy() for k, a in H['arrays'].items()}; meta = {k: v for k, v in H.items() if k != 'arrays'}
assert meta.get('low') != 1, 'already done'
meta['low'] = 1; BT = meta['btypes']; ty = lambda t: BT.index(t) if t in BT else (BT.append(t), len(BT) - 1)[1]
S = A['bStart'].astype(int); nb = len(A['bN']); bO = np.r_[0, np.cumsum(A['bN'].astype(int))]; org = np.zeros((len(S) - 1, 2)); used = np.zeros(len(S) - 1, bool)
for i, k in enumerate(A['cMap']):
    if 0 <= k < len(S) - 1: org[k] = ((meta['cx0'] + i % meta['nx']) * CH, (meta['cz0'] + i // meta['nx']) * CH); used[k] = True
sl = np.repeat(np.arange(len(S) - 1), np.diff(S)); xy = A['bXZ'].reshape(-1, 2) / 32. + np.repeat(org[sl], A['bN'].astype(int), 0); rid = np.repeat(np.arange(nb), A['bN'].astype(int))
P = shapely.make_valid(shapely.polygons(shapely.linearrings(np.r_[xy, xy[bO[:-1]]][np.lexsort((np.r_[np.arange(len(xy)), np.full(nb, len(xy))], np.r_[rid, np.arange(nb)]))], indices=np.sort(np.r_[rid, np.arange(nb)])))); ar = shapely.area(P); C = shapely.get_coordinates(shapely.centroid(P))
src = open(os.path.join(HERE, 'add_places.py'), encoding='utf8').read(); keep = np.array(json.load(open(os.path.join(HERE, 'hand_houses.json')))).reshape(-1, 2).astype(float); pts = np.array([[float(a), float(b)] for a, b in re.findall(r'\[(-?\d+(?:\.\d+)?), (-?\d+(?:\.\d+)?)[,\]]', src)]); pts = pts[np.abs(pts).max(1) > 60]
own = cKDTree(keep).query(C)[0] < 3; own |= cKDTree(pts).query(C)[0] < 14; own |= (C[:, 0] > 480) & (C[:, 0] < 1160) & (C[:, 1] > -2420) & (C[:, 1] < -1560)
name = np.array([BT[t].split(':')[0] for t in A['bTy']]); lv = A['bLv'].astype(int); low = ((name == 'slum') | (name == 'shed')) & (lv <= 2) & ~own & (ar < 130); print('tin boxes', int(((name == 'slum') | (name == 'shed')).sum()), 'to renew', int(low.sum()), 'read', round(time.time() - t0, 1))
# what a new house may not stand on
GK = meta['ground']; hard = [i for i, g in enumerate(GK) if g in ('road', 'lane', 'walk', 'median', 'water', 'pitch')]; gS = A['gStart'].astype(int); gr = np.r_[0, np.cumsum(A['gRings'].astype(int))]; gl = np.r_[0, np.cumsum(A['gLen'].astype(int))]; X = A['gXZ'].reshape(-1, 2) / 64.; bad, kind = [], []
for k in np.where(used)[0]:
    for g in range(gS[k], gS[k + 1]):
        if A['gKind'][g] in hard: R = [X[gl[r]:gl[r + 1]] + org[k] for r in range(gr[g], gr[g + 1])]; bad.append(shapely.make_valid(Polygon(R[0], R[1:]))); kind.append(GK[A['gKind'][g]])
bad = np.array(bad, object); kind = np.array(kind); shapely.prepare(bad); GT = STRtree(bad); AT = STRtree(P); h = lambda i, k=0: ((int(C[i, 0] * 8) * 73856093 ^ int(C[i, 1] * 8) * 19349663 ^ k * 83492791) & 0xffffff) % 10007 / 10007
gone = np.zeros(nb, bool); _gd, _gi = cKDTree(C).query(np.array(json.load(open(os.path.join(HERE, 'grounds.json')))['gone'])); gone[_gi[_gd < .6]] = True; print('old fillers on named grounds taken out', int(gone.sum())); done = ~low | gone; idx = np.where(low)[0]; NT = cKDTree(C[idx]); new = []
def fits(q, mem):
    r = q.buffer(-.2)
    if len(GT.query(r, predicate='intersects')): return False
    o = [j for j in AT.query(r, predicate='intersects') if j not in mem and not gone[j]]; return not o or shapely.area(shapely.intersection(P[o], r)).sum() < .4
for i in idx[np.lexsort((C[idx, 0], np.floor(C[idx, 1] / 24)))]:
    if done[i]: continue
    mem, ok = [i], None; goal = 85 + h(i, 1) ** 1.4 * 190
    for j in idx[NT.query(C[i], 14)[1]]:
        if done[j] or j == i or shapely.distance(P[mem], P[j]).min() > 1.7: continue
        q = shapely.multipoints(np.concatenate([xy[bO[m]:bO[m + 1]] for m in [*mem, j]])).minimum_rotated_rectangle
        if q.geom_type != 'Polygon' or q.area > goal: continue
        c = shapely.get_coordinates(q); a, b = np.hypot(*(c[1] - c[0])), np.hypot(*(c[2] - c[1])); full = (ar[mem].sum() + ar[j]) / q.area
        if max(a, b) > 23 or max(a, b) > 2.9 * min(a, b) or full < .5: continue
        mem.append(j)
        if full >= .66 and q.area >= 42 and min(a, b) >= 5.2 and fits(q, set(mem)): ok = (q, list(mem))
        if q.area > goal * .82: break
    best, mem = ok or (None, [i])
    if best is not None:
        gone[mem] = True; done[mem] = True; a, u, v = best.area, h(i, 2), h(i, 3); s = int(A['bShop'][mem].max())
        f = 1 + int(u * 3) if a < 65 else 2 + int(u * 3) if a < 105 else 3 + int(u * 3.4) if a < 170 else 3 + int(u * 4.4)
        t = 'house' if f < 3 else 'comm' if s > 1 and v < .4 else 'res' if v < .72 else 'flat:0:' + ('e6dcc6', 'd9d2c4', 'e9ece8', 'e0dccf', 'd8c4b4', 'cfc6b6')[int(v * 1000) % 6]; new.append((best, f, t, s))
    else:
        done[i] = True; a, u = ar[i], h(i, 4)
        if u < .07: continue  # stays a tin stall
        if a < 15 and u < .62 or a < 24 and u < .30: gone[i] = True; continue
        if a >= 15: A['bTy'][i] = ty('house'); A['bLv'][i] = 1 if h(i, 5) < .62 or a < 20 else 2
        else: A['bTy'][i] = ty('house'); A['bLv'][i] = 1
print('merged into', len(new), 'houses, boxes gone', int(gone.sum()), 'mean floors', round(np.mean([x[1] for x in new]), 2), 'mean area', round(np.mean([x[0].area for x in new])), round(time.time() - t0, 1), 's')
up = 0
for i in np.where((lv == 1) & ~own & ((name == 'house') & (ar > 45) & (ar < 200) | np.isin(name, ('res', 'flat')) & (ar > 60) & (ar < 270)))[0]:
    u = h(i, 6)
    if name[i] == 'house': f = 1 if u < .42 else 2 if u < .8 else 3
    else: f = 1 if u < .25 else 2 if u < .45 else 3 + int(h(i, 7) * 3)
    if f > 1: A['bLv'][i] = f; up += 1
# ---- under a flyover a house stays below the deck: 2 m of air over its roof, or it goes
V3 = A['dV'].reshape(-1, 3).astype(float); T3 = V3[A['dI'].reshape(-1, 3).astype(int)]; DT = STRtree(shapely.polygons(T3[:, :, [0, 2]]))
def cap(poly, f):
    j = DT.query(poly.buffer(1), predicate='intersects'); return f if not len(j) else min(f, int((T3[j][:, :, 1].min() - 3) // 3.2))
c0 = len(new); new = [(q, min(f, cap(q, f)), t if cap(q, f) >= min(f, 3) else 'house', s) for q, f, t, s in new]; new = [x for x in new if x[1] >= 1]; lo = 0
for i in np.where(~gone & ~own & (A['bLv'] <= 5) & ((A['bLv'] != lv) | low))[0]:
    f = cap(P[i], int(A['bLv'][i]))
    if f < A['bLv'][i]: lo += 1; A['bLv'][i] = max(f, 1); gone[i] |= f < 1
# ---- round E-Block the ground plan stays as it was made; the tin boxes there become small houses with flat roofs on the same ground, one in ten stays a stall
_ho = cKDTree(keep).query(C)[0] < 3; _ho |= cKDTree(pts).query(C)[0] < 14; eb = 0
for i in np.where((C[:, 0] > 480) & (C[:, 0] < 1160) & (C[:, 1] > -2420) & (C[:, 1] < -1560) & np.isin(name, ('slum', 'shed')) & (lv <= 2) & ~_ho & ~gone & (ar >= 12))[0]:
    if h(i, 4) < .1: continue
    u = h(i, 5); f = cap(P[i], 1 if ar[i] < 26 else 1 + (u > .7) if ar[i] < 60 else 2)
    if f >= 1: A['bTy'][i] = ty('house'); A['bLv'][i] = f; eb += 1
# a small house shows a door and windows somewhere: without a side to a lane its longest free side does
for i in np.where(~gone & np.isin(name, ('slum', 'shed')) & ~_ho & (A['bTy'] == ty('house')))[0]:
    r = A['bRole'][bO[i]:bO[i + 1]]; c = xy[bO[i]:bO[i + 1]]; L = np.hypot(*(np.roll(c, -1, 0) - c).T); w = np.where((r == 1) & (L > 2.6))[0]
    if len(w) and (r >= 2).sum() == 0: r[w[np.argmax(L[w])]] = 2
print('small houses round E-Block', eb)
print('under flyovers: taken out', c0 - len(new), 'lowered', lo)
# ---- houses for the bare plots beside the roads (infill_make.py)
if not os.environ.get('NOFILL') and os.path.exists(os.path.join(HERE, 'infill.json')): _f = json.load(open(os.path.join(HERE, 'infill.json'))); import shapely as _s; _op = _s.STRtree([Polygon(r).buffer(0) for r in json.load(open(os.path.join(HERE, 'grounds.json')))['open']]); _no = set(_op.query([Polygon(r).centroid for r, *_ in _f], predicate='within')[0].tolist()); print('not on named grounds', len(_no)); _f = [h for i, h in enumerate(_f) if i not in _no]; _q = np.array([Polygon(r) for r, *_ in _f], object); _i, _j = GT.query(_q, predicate='intersects'); _w = {int(i) for i, s in zip(_i, shapely.area(shapely.intersection(_q[_i], bad[_j]))) if s > .4}; print('in a road or footpath that is broader now', len(_w)); _i, _j = _s.STRtree(P).query(_q, predicate='intersects'); _w |= {int(i) for i, s in zip(_i, shapely.area(shapely.intersection(_q[_i], np.array(P, object)[_j]))) if s > 1.5}; print('with houses that stand there now', len(_w)); _f = [h for i, h in enumerate(_f) if i not in _w]; new += [(Polygon(r), f, t, s) for r, f, t, s in _f]; meta['fill'] = 1; print('bare plots filled', len(_f))
# ---- fronts of the new houses as in build_map.py wall_roles(): 0 touches a neighbour, 1 open, 2 a lane, 3 a main road
a0 = xy[:bO[1]]; CCW = bool(shapely.LinearRing(a0).is_ccw); rings = []
for q, *_ in new: p = shapely.get_coordinates(q)[:-1]; rings.append(p if bool(shapely.LinearRing(p).is_ccw) == CCW else p[::-1])
R = np.array(rings); Q = np.roll(R, -1, 1); d = Q - R; l = np.hypot(d[..., 0], d[..., 1]) + 1e-9; m = (R + Q) / 2; nx = d[..., 1] / l; nz = -d[..., 0] / l; ce = R.mean(1)[:, None]; sg = np.sign((m[..., 0] - ce[..., 0]) * nx + (m[..., 1] - ce[..., 1]) * nz); nx *= sg; nz *= sg; role = np.ones(l.shape, np.uint8).ravel(); at = lambda e: shapely.points((m[..., 0] + nx * e).ravel(), (m[..., 1] + nz * e).ravel())
left = np.where(~gone)[0]; allp = np.concatenate([P[left], shapely.polygons(R)]); LT = STRtree(allp); me = len(left) + np.repeat(np.arange(len(new)), 4)
for e in (.35, .9, 1.5): a, b = LT.query(at(e), predicate='intersects'); k = me[a] != b; role[a[k]] = 0
for ks, code in ((('road', 'lane'), 2), (('road',), 3)):
    G2 = STRtree(bad[np.isin(kind, ks)])
    for e in (.6, 2, 3.6, 5.5): w = np.where(role > 0)[0]; a, _ = G2.query(at(e)[w], predicate='intersects'); role[w[np.unique(a)]] = code
role = role.reshape(-1, 4)
# ---- put together again, square by square
inv = {tuple(org[k].astype(int)): k for k in np.where(used)[0]}; add = {}
for i, (q, f, t, s) in enumerate(new): c = R[i].mean(0); k = inv.get((int(c[0] // CH) * CH, int(c[1] // CH) * CH)); add.setdefault(k, []).append(i) if k is not None else print('no square', c)
bn, bl, bt, bs, bx, br, st = [], [], [], [], [], [], [0]
for k in range(len(S) - 1):
    I = np.arange(S[k], S[k + 1])[~gone[S[k]:S[k + 1]]]; J = add.get(k, [])
    for b in I: bx.append(A['bXZ'][bO[b] * 2:bO[b + 1] * 2]); br.append(A['bRole'][bO[b]:bO[b + 1]])
    bn += A['bN'][I].tolist() + [4] * len(J); bl += A['bLv'][I].tolist() + [new[j][1] for j in J]; bt += A['bTy'][I].tolist() + [ty(new[j][2]) for j in J]; bs += A['bShop'][I].tolist() + [new[j][3] for j in J]
    for j in J: bx.append(np.round((R[j] - org[k]) * 32).astype(np.int16).ravel()); br.append(role[j])
    st.append(len(bn))
A['bN'], A['bLv'], A['bTy'], A['bShop'] = (np.array(v, np.uint8) for v in (bn, bl, bt, bs)); A['bXZ'] = np.concatenate(bx).astype(np.int16); A['bRole'] = np.concatenate(br).astype(np.uint8); A['bStart'] = np.array(st, np.uint32)
write_dhk(sys.argv[2], A, meta); print('houses', nb, '->', len(bn), 'raised', up, 'tin left', int(np.isin([BT[t] for t in bt], ('slum', 'shed')).sum()), 'corners', len(rid), '->', len(A['bRole']), round(time.time() - t0, 1), 's')
