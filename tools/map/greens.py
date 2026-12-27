"""Grass on the open middle of bare plots, so that the land between the houses is not all sand: called by add_places.py when houses and ground are final. Only ground of the kind 'lot' changes; a strip along houses, walls of the road and every edge stays bare, paved grounds (grounds.json: hard) and what add_places.py has laid stay as they are. -> number of the pieces, the pieces for trees [(square, polygon)]"""
import json, os, numpy as np, shapely
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
HERE = os.path.dirname(os.path.abspath(__file__)); NEAR, EDGE, LEAST = 3.6, 2.6, 90
def pieces(g): return [] if g.is_empty else [g] if g.geom_type == 'Polygon' else [q for v in getattr(g, 'geoms', []) for q in pieces(v)]
def green(A, meta, slot, CH, keep):
    J = json.load(open(os.path.join(HERE, 'grounds.json'))); hard = shapely.STRtree([Polygon(r).buffer(0) for r in J['hard']]); named = shapely.STRtree([Polygon(r).buffer(0) for r in J['green']])
    GK = meta['ground']; lot, grass = GK.index('lot'), GK.index('grass'); G0 = A['gStart'].astype(int); gr = np.r_[0, np.cumsum(A['gRings'].astype(int))]; gl = np.r_[0, np.cumsum(A['gLen'].astype(int))]; X = A['gXZ'].reshape(-1, 2); bO = np.r_[0, np.cumsum(A['bN'].astype(int))]; S = A['bStart'].astype(int)
    at = {slot(cx, cz): (cx, cz) for cx in range(meta['cx0'], meta['cx0'] + meta['nx']) for cz in range(meta['cz0'], meta['cz0'] + len(A['cMap']) // meta['nx']) if slot(cx, cz) >= 0}
    sl = {v: k for k, v in at.items()}
    ok, orr, oln, oxz, st, out = [], [], [], [], [0], []
    def put(k, q):
        q = shapely.geometry.polygon.orient(q, 1.0); R = [q.exterior, *q.interiors]; ok.append([k]); orr.append([len(R)])
        for r in R: p = shapely.get_coordinates(r)[:-1]; oln.append([len(p)]); oxz.append(np.clip(np.round(p * 64), -32768, 32767).astype(np.int16))
    houses = {}
    def home(k):
        if k not in houses: houses[k] = [shapely.make_valid(Polygon(A['bXZ'][bO[b] * 2:bO[b + 1] * 2].reshape(-1, 2) / 32. + (at[k][0] * CH, at[k][1] * CH))) for b in range(S[k], S[k + 1])]
        return houses[k]
    n = 0; area = 0
    for k in range(len(G0) - 1):
        cx, cz = at.get(k, (0, 0)); o = np.array((cx * CH, cz * CH)); me = box(*o, *(o + CH)); L = []; m0 = len(ok)
        for g in range(G0[k], G0[k + 1]):
            R = [X[gl[r]:gl[r + 1]] / 64. for r in range(gr[g], gr[g + 1])]
            if A['gKind'][g] == lot and k in at: L += pieces(shapely.make_valid(Polygon(R[0], R[1:])))
            else: ok.append([int(A['gKind'][g])]); orr.append([len(R)]); [(oln.append([len(p)]), oxz.append((p * 64).astype(np.int16))) for p in R]
        if L:
            wide = me.buffer(8); hs = [h for i in (-1, 0, 1) for j in (-1, 0, 1) if (cx + i, cz + j) in sl for h in home(sl[cx + i, cz + j]) if h.intersects(wide)]; H = shapely.transform(unary_union(hs).buffer(NEAR, quad_segs=1, join_style=2) if hs else Polygon(), lambda p: p - o)
            Z = unary_union([keep] + [hard.geometries[i] for i in hard.query(me, 'intersects')]); Z = shapely.transform(Z.intersection(wide), lambda p: p - o); U = unary_union(L)
            # the seam to the next square is no edge: the plot goes on there
            b = box(0, 0, CH, CH); edge = unary_union([l.buffer(EDGE, quad_segs=1) for l in [U.boundary.difference(b.exterior.buffer(.06))] if not l.is_empty]); F_ = U.difference(unary_union([edge, H, Z])).buffer(-2.2, join_style=2).buffer(2.0, join_style=2).buffer(0).intersection(U.buffer(0)).simplify(.35)
            seam = b.difference(b.buffer(-2.3)); F_ = unary_union([F_, U.difference(unary_union([edge, H, Z])).intersection(seam.intersection(F_.buffer(2.6)))]) if not F_.is_empty else F_
            keepers = []
            for q in pieces(shapely.make_valid(F_)):
                c = q.centroid; w = shapely.transform(q, lambda p: p + o); touch = q.distance(b.exterior) < .1; u = int(c.x * 7 + cx * 911) * 73856093 ^ int(c.y * 7 + cz * 577) * 19349663; nm = len(named.query(w.centroid, 'within')) > 0
                if q.area < (30 if touch or nm else LEAST) or (not nm and not touch and q.area < 700 and u % 100 < 22): continue
                q = shapely.set_precision(q, 1 / 64.)
                for v in pieces(q):
                    if v.area > 12: keepers.append(v); out.append((k, shapely.transform(v, lambda p: p + o))); area += v.area; n += 1
            rest = U.difference(unary_union(keepers)) if keepers else None
            for q in (pieces(shapely.make_valid(shapely.set_precision(rest, 1 / 64.))) if keepers else L):
                if q.area > .3: put(lot, q)
            for q in keepers: put(grass, q)
        st.append(st[-1] + len(ok) - m0)
    A['gKind'] = np.concatenate(ok).astype(np.uint8); A['gRings'] = np.concatenate(orr).astype(A['gRings'].dtype); A['gLen'] = np.concatenate(oln).astype(A['gLen'].dtype); A['gXZ'] = np.concatenate(oxz).astype(np.int16).ravel(); A['gStart'] = np.array(st, np.uint32)
    print('grass on bare plots:', n, 'pieces', round(area / 1e6, 2), 'km2'); return out
