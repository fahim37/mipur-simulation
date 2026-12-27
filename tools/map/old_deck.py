"""The old Kalshi flyover (first map, always loaded) gets its deck from deck_mesh.py too: one surface, girders and parapets where the two side ramps leave the main deck. Called by join_map.py before the raised ways of the regions.
Writes kV kI kS kSF kP kPK kG kF kBV kBI kIK kSM (what the d... arrays are for the regions, drawn by src/world/decks.js in the look of Kalshi) and puts the new deck into fV fI, the piers into fP; the Mirpur-Banani flyover (x > 2650) stays in fV fI fS fSF fP as it is."""
import numpy as np, deck_mesh
from build_map import KIND
WEST = 2650; MAIN = 4.35; SIDE = 3.7
NARROW = 2.4; GAP_ = .2  # a ramp that lies closer to the main deck than both are wide: one lane, its outer edge stays where it was, its line keeps clear of the main deck
def aside(A, O, ramps, main):
    """Lines of such ramps (and the foot with the street that begins there) moved off the main deck. Returns {piece: half width}."""
    from shapely.geometry import LineString, Point; X = A['eXZ'] = A['eXZ'].copy(); X = X.reshape(-1, 2); N = A['nXZ'] = A['nXZ'].copy(); N = N.reshape(-1, 2); H = A['eH']; L = [LineString(X[O[e]:O[e + 1]]) for e in main]; out = {}
    for e in ramps:
        i = np.arange(O[e], O[e + 1]); P = X[i].astype(float); d = np.array([[l.distance(Point(p)) for l in L] for p in P]); low = H[i] < 6
        if not low.any() or d[low].min() > MAIN + SIDE - 1: continue
        m = L[d[low].min(0).argmin()]; out[e] = NARROW
        for k, p in zip(i, P):
            q = np.array(m.interpolate(m.project(Point(p))).coords[0]); v = p - q; w = np.hypot(*v)
            if w > 4: X[k] = q + v / w * (MAIN + GAP_ + NARROW)
        for v, k in ((A['eA'][e], i[0]), (A['eB'][e], i[-1])):
            if H[k] < .3:
                N[v] = X[k]
                for f in np.where((A['eA'] == v) | (A['eB'] == v))[0]: X[O[f] if A['eA'][f] == v else O[f + 1] - 1] = X[k]
    return out
def build(A, log=print):
    O = np.r_[0, np.cumsum(np.asarray(A['eN']).astype(int))]; X = np.asarray(A['eXZ'], float).reshape(-1, 2); H = np.asarray(A['eH'], float); FLY, GROUND = [], []; mid = np.array((938., -1800.))
    for e in range(len(A['eN'])):
        p = X[O[e]:O[e + 1]]
        if A['eF'][e] & 2:
            if A['eF'][e] & 32 or p[:, 0].min() > WEST: continue
            # the two directions of the flyover itself are the pieces that run far beyond the junction; the ramps end within 420 m of it
            far = np.hypot(*(p - mid).T).max() > 420 or p[:, 0].max() > 1200; FLY.append((e, dict(way=e + 1, deck=MAIN if far else SIDE, x=True, link=not far)))
        elif np.abs(p - mid).max(1).min() < 1700: GROUND.append((p, A['eW'][e] / 10, KIND[A['eK'][e]]))
    slim = aside(A, O, [e for e, q in FLY if q['link']], [e for e, q in FLY if not q['link']]); [q.update(deck=slim[e]) for e, q in FLY if e in slim]; log('ramps moved off the main deck', slim)
    log('Kalshi: main', [e for e, q in FLY if not q['link']], 'ramps', [e for e, q in FLY if q['link']]); Z = lambda t: np.zeros(0, t)
    B = {k: A[k] for k in ('eA', 'eB', 'eK', 'eF', 'eW', 'eXZ', 'eH', 'eN', 'nXZ', 'fV', 'fI')}; B.update(dV=Z('f4'), dI=Z('u4'), dS=Z('f4'), dSF=Z('u1'), dP=Z('f4')); deck_mesh.rebuild(B, FLY, GROUND, [], log, barrier=False, room=lambda wd: 2.15 if wd > 9 else 1.7 if wd > 6 else .85)  # columns as buildKalshi in decks.js draws them
    for k in ('eXZ', 'eH', 'eN', 'nXZ'): A[k] = B[k]
    A['eW'], A['eF'] = A['eW'].copy(), A['eF'].copy()
    for e, q in FLY:  # paint and traffic go by the width of the deck; a ramp is a slip road
        A['eW'][e] = round(q['deck'] * 20)
        if q['link']: A['eF'][e] |= 8
    for k in ('V', 'I', 'S', 'SF', 'P', 'PK', 'G', 'F', 'BV', 'BI', 'IK', 'SM'): A['k' + k] = B['d' + k]
    V = A['fV'].reshape(-1, 3); I = A['fI'].reshape(-1, 3); I = I[V[I, 0].mean(1) > WEST]; use, I = np.unique(I, return_inverse=True); V = V[use]; A['fV'] = np.r_[V.ravel(), B['dV']].astype('f4'); A['fI'] = np.r_[I.ravel(), B['dI'] + len(V)].astype(A['fI'].dtype)
    S = A['fS'].reshape(-1, 6); ok = S[:, 0] > WEST; A['fS'] = S[ok].ravel(); A['fSF'] = A['fSF'][ok]; P = A['fP'].reshape(-1, 6); Q = B['dP'].reshape(-1, 7); Q = Q[(Q[:, 5] == Q[:, 6]) & (np.abs(Q[:, 5]) < .7)]; A['fP'] = np.r_[P[P[:, 0] > WEST], np.c_[Q[:, :5], np.zeros(len(Q))]].astype('f4').ravel()

def feet(A, slot, CH, log=print, low=.35):
    """Where a raised way comes down to the street (deck lower than `low`) the ground under it is road, not island: islands (kind 4) are cut there, the piece becomes kind 1. So no kerb stone, no grass and no tree stands in a ramp's mouth."""
    import shapely; from shapely.geometry import Polygon, box; from shapely.ops import unary_union; T = []
    for v, i in (('fV', 'fI'), ('dV', 'dI')): V = A[v].reshape(-1, 3).astype(float); t = V[A[i].reshape(-1, 3)]; T.append(t[t[:, :, 1].min(1) < low])
    T = np.concatenate(T); D = unary_union(list(shapely.buffer(shapely.polygons(T[:, :, [0, 2]]), .35, join_style=2))); D = shapely.get_parts(D); tree = shapely.STRtree(D); gS = A['gStart'].astype(int); gO = np.r_[0, np.cumsum(A['gRings'].astype(int))]; rO = np.r_[0, np.cumsum(A['gLen'].astype(int))]; X = A['gXZ'].reshape(-1, 2); new = {}; n = 0
    for (cx, cz), k in slot.items():
        if k + 1 >= len(gS): continue
        hit = tree.query(box(cx * CH, cz * CH, cx * CH + CH, cz * CH + CH), predicate='intersects')
        if not len(hit): continue
        W = shapely.affinity.translate(unary_union([D[h] for h in hit]), -cx * CH, -cz * CH); out = []; ch = False
        for g in range(gS[k], gS[k + 1]):
            rings = [X[rO[r]:rO[r + 1]] for r in range(gO[g], gO[g + 1])]; kd = int(A['gKind'][g])
            if kd == 4 and len(rings[0]) > 2:
                p = Polygon(rings[0] / 64., [r / 64. for r in rings[1:] if len(r) > 2]).buffer(0)
                if p.intersection(W).area > .05:
                    ch = True; n += 1
                    for kk, q in ((4, p.difference(W)), (1, p.intersection(W))):
                        for s in shapely.get_parts(q):
                            if s.geom_type != 'Polygon' or s.area < (1. if kk == 4 else .02): continue
                            s = shapely.geometry.polygon.orient(s, 1.); out.append((kk, [np.round(shapely.get_coordinates(r)[:-1] * 64).astype(X.dtype) for r in (s.exterior, *s.interiors)]))
                    continue
            out.append((kd, rings))
        if ch: new[k] = out
    K, R, L, P, S = [], [], [], [], [0]  # the arrays anew, square by square
    for k in range(len(gS) - 1):
        if k in new:
            for kd, rs in new[k]: K.append([kd]); R.append([len(rs)]); L.append([len(r) for r in rs]); P += rs
            S.append(S[-1] + len(new[k]))
        else: a, b = gS[k], gS[k + 1]; K.append(A['gKind'][a:b]); R.append(A['gRings'][a:b]); L.append(A['gLen'][gO[a]:gO[b]]); P.append(X[rO[gO[a]]:rO[gO[b]]]); S.append(S[-1] + b - a)
    for a, q in (('gKind', K), ('gRings', R), ('gLen', L), ('gXZ', P)): A[a] = np.concatenate([np.asarray(v).ravel() for v in q]).astype(A[a].dtype)
    A['gStart'] = np.array(S).astype(A['gStart'].dtype); log('islands cut at ramp feet', n, 'in squares', len(new))
