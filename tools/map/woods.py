"""Trees of the parks, woods, burial grounds and playing fields in woods.json: called by add_places.py when houses and ground are final. Only on grass, off the paths, houses, runways and helipads, not beside a tree that stands there.
-> list of (x, z, 100 * kind + height), kinds as in src/world/dhaka_green.js: 1 rain tree, 2 mahogany, 3 royal palm, 4 small; 500 + 15 * yaw: a goal."""
import json, math, os, numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from scipy.spatial import cKDTree
# standing places of aircraft and the ground they need: x, z, yaw, metres ahead (src/game/air.js PADS); the two strips with their ends
PADS = [(764, -1604, 2.6, 0), (-370, -1830, .4, 0), (-654, -152, 1.2, 0), (-1660, 888, -.6, 0), (608, 1376, .9, 0), (-2354, -608, -1.9, 0), (-2510, -764, 4.86, 225), (-5, -2696, 4.19, 200), (-2610, 2785, 4.19, 230)]
def ray(x, z, ux, uz, a, b, w): return LineString([(x + ux * a, z + uz * a), (x + ux * b, z + uz * b)]).buffer(w, cap_style=2)
CLEAR = unary_union([Point(x, z).buffer(34) for x, z, _, _ in PADS] + [ray(x, z, -math.sin(y), -math.cos(y), -40, l + 140, 28) for x, z, y, l in PADS if l]
    + [ray(1071, -2146, .5023, .8647, -300, 615, 50), box(1000, -2200, 1290, -1830), ray(3019.942, -983.3, -.068, .99769, -330, 760, 46), Polygon([(2660, -1040), (3075, -1040), (3075, -470), (2660, -470)])])
MIX = {'park': ((1, 25), (2, 70), (3, 78), (4, 100)), 'wood': ((1, 14), (2, 82), (4, 100)), 'grave': ((1, 14), (2, 52), (3, 60), (4, 100)), 'rim': ((1, 40), (2, 100))}; STEP = dict(park=15.5, wood=13.5, grave=18.5)
def plant(A, meta, slot, CH, old, avoid, plots=()):
    GK = meta['ground']; g0 = A['gStart'].astype(int); gr = np.r_[0, np.cumsum(A['gRings'].astype(int))]; gl = np.r_[0, np.cumsum(A['gLen'].astype(int))]; X = A['gXZ'].reshape(-1, 2); bO = np.r_[0, np.cumsum(A['bN'].astype(int))]; S = A['bStart'].astype(int); mem = {}
    def square(cx, cz):
        if (cx, cz) in mem: return mem[cx, cz]
        k = slot(cx, cz) if meta['cx0'] <= cx < meta['cx0'] + meta['nx'] and 0 <= (cz - meta['cz0']) * meta['nx'] + cx - meta['cx0'] < len(A['cMap']) else -1; G, H, PT = [], [], []
        if k >= 0:
            for g in range(g0[k], g0[k + 1]):
                if GK[A['gKind'][g]] in ('grass', 'pitch'): R = [X[gl[r]:gl[r + 1]] / 64. + (cx * CH, cz * CH) for r in range(gr[g], gr[g + 1])]; (G if GK[A['gKind'][g]] == 'grass' else PT).append(shapely.make_valid(Polygon(R[0], R[1:])))
            for b in range(S[k], S[k + 1]): H.append(shapely.make_valid(Polygon(A['bXZ'][bO[b] * 2:bO[b + 1] * 2].reshape(-1, 2) / 32. + (cx * CH, cz * CH))))
        mem[cx, cz] = (G, H, PT); return mem[cx, cz]
    rl = A['rXZ'].reshape(-1, 2); ro = np.r_[0, np.cumsum(A['rN'].astype(int))]; T = cKDTree(old[:, :2]); bad = unary_union([avoid, CLEAR] + [LineString(rl[ro[i]:ro[i + 1]]).buffer(6) for i in range(len(ro) - 1) if ro[i + 1] - ro[i] > 1]); shapely.prepare(bad); new = []; near = {}; done = None; n = {}
    def free(x, z, d):
        i, j = int(x // 20), int(z // 20)
        return T.query((x, z))[0] > d and not any(math.hypot(x - a, z - b) < d for e in (-1, 0, 1) for f in (-1, 0, 1) for a, b in near.get((i + e, j + f), ()))
    marks = []
    def goals(P, L, H):
        """Two goals on a field that has room for a game: 500 + 15 * yaw, the mouth looks to the middle."""
        Q = P.buffer(-2.5).minimum_rotated_rectangle
        if Q.geom_type != 'Polygon' or Q.area < 1100 or Q.area > 42000: return
        a, b, c, d = [np.array(p) for p in Q.exterior.coords[:4]]
        if np.hypot(*(b - a)) < np.hypot(*(c - b)): a, b, c = b, c, d
        l, s = np.hypot(*(b - a)), np.hypot(*(c - b)); m = (a + c) / 2; e = (b - a) / l; h = min(l / 2 - 1.5, 50)
        if s < 22 or l < 38 or any(q.distance(Point(m)) < 45 for q in marks): return
        E = [m + e * h, m - e * h]; f = np.array([-e[1], e[0]])
        if any(not L.buffer(.3).contains(LineString([g + f * 3, g - f * 3]).buffer(1.2)) or LineString([g + f * 4, g - f * 4]).intersects(bad) or not free(*g, 4) or H.distance(Point(g)) < 5 for g in E): return
        marks.append(Point(m))
        for g, t in zip(E, (-e, e)): new.append((g[0], g[1], 500 + 15 * (math.atan2(t[0], t[1]) % (2 * math.pi)))); near.setdefault((int(g[0] // 20), int(g[1] // 20)), []).append((g[0], g[1]))
        n['goal'] = n.get('goal', 0) + 2
    for w, R in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'woods.json'))):
        P = shapely.make_valid(Polygon(R)); b = P.bounds; G, H, PT = [], [], []
        for cx in range(int(b[0] // CH), int(b[2] // CH) + 1):
            for cz in range(int(b[1] // CH), int(b[3] // CH) + 1): g, h, t = square(cx, cz); G += g; H += h; PT += t
        if w in ('goal', 'rim'): goals(P, unary_union(G + PT), unary_union(H))
        if w == 'goal' or not G: continue
        L = unary_union(G).buffer(.05).buffer(-1.9).intersection(P.buffer(-1.2)); 
        if H: L = L.difference(unary_union(H).buffer(4.5))
        if L.is_empty: continue
        shapely.prepare(L); C = []
        if w == 'rim':
            for ring in [q.exterior for q in getattr(P.buffer(-3.2), 'geoms', [P.buffer(-3.2)]) if q.geom_type == 'Polygon' and not q.is_empty]: m = max(4, int(ring.length / 12.5)); C += [(q.x, q.y) for q in (ring.interpolate((i + .5) * ring.length / m) for i in range(m))]
        else:
            s = STEP[w]
            for i in range(int(b[0] // s), int(b[2] // s) + 1):
                for j in range(int(b[1] // s), int(b[3] // s) + 1): u = (i * 73856093 ^ j * 19349663) & 0xffffff; C.append((i * s + (u % 97) / 97 * s * .8, j * s + (u // 97 % 89) / 89 * s * .8))
        for x, z in C:
            u = (int(x * 8) * 7919 ^ int(z * 8) * 104729) & 0xffffff
            if u % 100 >= (86 if w == 'rim' else 80) or not shapely.contains_xy(L, x, z) or shapely.contains_xy(bad, x, z) or not free(x, z, 7.5 if w == 'wood' else 8.5): continue
            v = u // 100 % 100; k = next(k for k, p in MIX[w] if v < p); h = {1: 8.8, 2: 8.6, 3: 8, 4: 3.8}[k] + (u // 10000 % 40) / 40 * {1: 3.6, 2: 4.4, 3: 2.4, 4: 1.6}[k]; new.append((x, z, 100 * k + h)); near.setdefault((int(x // 20), int(z // 20)), []).append((x, z)); n[w] = n.get(w, 0) + 1
    # ---- grass between the houses (greens.py): trees in groups; in the first map only the next step plants, as a phone always holds all of that
    s = 13.; mine = [p for k, p in plots if k >= 806]; C = []
    for p in mine:
        b = p.bounds
        for i in range(int(b[0] // s), int(b[2] // s) + 1):
            for j in range(int(b[1] // s), int(b[3] // s) + 1): u = (i * 73856093 ^ j * 19349663) & 0xffffff; C.append((i * s + (u % 97) / 97 * s * .8, j * s + (u // 97 % 89) / 89 * s * .8, u))
    if C:
        C = np.array(C); q = shapely.points(C[:, 0], C[:, 1]); pt = shapely.STRtree([p.buffer(-1.2) for p in mine]); m = np.zeros(len(C), bool); m[pt.query(q, predicate='within')[0]] = True; m &= ~shapely.contains_xy(bad, C[:, 0], C[:, 1])
        for x, z, u in C[m]:
            u = int(u); grove = (int(x // 70) * 7919 ^ int(z // 70) * 104729) % 100
            if u // 9000 % 100 >= (62 if grove < 45 else 26) or not free(x, z, 8): continue
            v = u // 100 % 100; k = next(k for k, p in MIX['wood' if grove < 45 else 'park'] if v < p); h = {1: 8.2, 2: 7.8, 3: 7.8, 4: 3.6}[k] + (u // 10000 % 40) / 40 * {1: 3.2, 2: 4, 3: 2.4, 4: 1.6}[k]; new.append((x, z, 100 * k + h)); near.setdefault((int(x // 20), int(z // 20)), []).append((x, z)); n['green'] = n.get('green', 0) + 1
    # ---- open plots between the houses: a tree here and there
    GAP = 15; SEED = ((2, 42), (1, 56), (3, 66), (4, 100))
    sq = [(cx, cz) for cx in range(meta['cx0'], meta['cx0'] + meta['nx']) for cz in range(meta['cz0'], meta['cz0'] + len(A['cMap']) // meta['nx']) if slot(cx, cz) >= 0]; lots, homes, pts, main = [], [], [], []
    for cx, cz in sq:
        k = slot(cx, cz); homes += square(cx, cz)[1]; o = np.array((cx * CH, cz * CH))
        lots += [shapely.make_valid(Polygon(X[gl[gr[g]]:gl[gr[g] + 1]] / 64. + o, [X[gl[r]:gl[r + 1]] / 64. + o for r in range(gr[g] + 1, gr[g + 1])])) for g in range(g0[k], g0[k + 1]) if GK[A['gKind'][g]] == 'lot']
        main += [shapely.make_valid(Polygon(X[gl[gr[g]]:gl[gr[g] + 1]] / 64. + o)) for g in range(g0[k], g0[k + 1]) if GK[A['gKind'][g]] == 'road']
        i, j = np.meshgrid(np.arange(cx * CH // GAP, (cx + 1) * CH // GAP + 1), np.arange(cz * CH // GAP, (cz + 1) * CH // GAP + 1)); i, j = i.ravel().astype(np.int64), j.ravel().astype(np.int64); u = (i * 73856093 ^ j * 19349663) & 0xffffff; x, z = i * GAP + (u % 97) / 97 * GAP * .9, j * GAP + (u // 97 % 89) / 89 * GAP * .9
        m = (u // 9000 % 100 < 46) & (x >= cx * CH) & (x < cx * CH + CH) & (z >= cz * CH) & (z < cz * CH + CH); pts.append(np.c_[x, z, u][m])
    lots += [p for k, p in plots if k < 806]
    P = np.concatenate(pts); q = shapely.points(P[:, 0], P[:, 1]); inside = np.zeros(len(P), bool); inside[shapely.STRtree(lots).query(q, predicate='within')[0]] = True; P, q = P[inside], q[inside]
    # 2.6 m off the edge of the plot towards anything that is not a plot, 5.6 m off every house
    rim = shapely.STRtree(lots); ok = np.ones(len(P), bool)
    for t in range(8): a = t * math.pi / 4; e = np.zeros(len(P), bool); e[rim.query(shapely.points(P[:, 0] + math.cos(a) * 2.6, P[:, 1] + math.sin(a) * 2.6), predicate='within')[0]] = True; ok &= e
    ok[shapely.STRtree(homes).query(q, predicate='dwithin', distance=5.6)[0]] = False; ok &= ~shapely.contains_xy(bad, P[:, 0], P[:, 1])
    by = np.zeros(len(P), bool); by[shapely.STRtree(main).query(q, predicate='dwithin', distance=30)[0]] = True; ok &= by  # only where they are seen from a main road: a phone always holds all of the first map
    for x, z, u in P[ok]:
        if not free(x, z, 9): continue
        u = int(u); v = u // 100 % 100; k2 = next(k for k, p in SEED if v < p); h = {1: 7.6, 2: 7, 3: 7.5, 4: 3.6}[k2] + (u // 10000 % 40) / 40 * {1: 2.6, 2: 3, 3: 2, 4: 1.6}[k2]; new.append((x, z, 100 * k2 + h)); near.setdefault((int(x // 20), int(z // 20)), []).append((x, z)); n['plot'] = n.get('plot', 0) + 1
    print('parks and woods: trees', n); return new
