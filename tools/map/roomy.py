"""Broad main roads (user, 27 Dec: "many roads are very narrow", compared with street pictures and pictures from above). The map data draws the two directions of a main road too close together and often gives no number of lanes, so they came out 6 to 7 m wide where 9 to 11 m are there.
roomy() moves such pairs outward, as far as the houses leave room for a footpath, and gives every main road the width that fits. fit_widths() of build_map.py runs after it."""
import numpy as np, shapely
from shapely.geometry import LineString, Point
from shapely.strtree import STRtree
MAIN = ('trunk', 'primary', 'secondary', 'tertiary')
ONE = dict(trunk=11.0, primary=10.8, secondary=10.4, tertiary=9.8)      # one direction
TWO = dict(trunk=14.0, primary=13.0, secondary=12.6, tertiary=11.6)    # both on one surface
FOOT = dict(trunk=2.2, primary=2.2, secondary=1.8, tertiary=1.5)       # footpath kept free beside it
SIDE = 3.0                                                              # most a road with both directions on one surface moves to the middle
MID, FAR, EASE = 1.8, 3.6, 36.                                         # strip between the kerbs, most a line moves, metres over which it eases in

def dense(r, step=12.0):
    P, V, p, v = np.asarray(r['p'], float), list(r['nodes']), [], []
    if len(P) != len(V): return False
    for i in range(len(P)):
        p.append(P[i]); v.append(V[i])
        if i + 1 < len(P):
            for c in range(1, (m := int(np.hypot(*(P[i + 1] - P[i])) // step)) + 1): p.append(P[i] + (P[i + 1] - P[i]) * c / (m + 1)); v.append(-(r['id'] * 100000 + i * 100 + c))
    r['p'], r['nodes'], r['line'] = np.array(p), v, LineString(p); return True

def rays(P, N, tree, B, reach):
    ln = shapely.linestrings(np.stack([P, P + N * reach], 1)); D = np.full(len(P), float(reach)); i, j = tree.query(ln, predicate='intersects')
    if len(i): np.minimum.at(D, i, shapely.distance(shapely.points(P[i]), shapely.intersection(ln[i], B[j])))
    return D

def clear(R, B):
    """The houses without those a main road runs right through for more than 20 m (a metro station over the road, a wrong outline): the builder takes them away, so they do not count for the widths."""
    B = np.asarray(B, dtype=object); M = np.array([r['line'] for r in R if r['k'] in MAIN and not r['fly']], dtype=object); i, j = STRtree(B).query(M, predicate='intersects'); L = np.zeros(len(B)); np.maximum.at(L, j, shapely.length(shapely.intersection(M[i], B[j]))); return B[L <= 20]

def roomy(R, B, log=print, tuned=(), edge=None, stay=(), loose={}):
    """tuned: ways set by hand, they stay as they are. edge: seams to other parts of the map, there nothing moves. stay: corners that must not move.
    loose: ways set by hand that are broadened all the same, id -> (width of one direction, strip between the kerbs, middle line or None): under the metro the strip is measured from its line."""
    B = clear(R, B); T = STRtree(B); tuned = set(tuned) - set(loose); key = lambda r: r.get('way', r['id']); main = [r for r in R if r['k'] in MAIN and not r['fly'] and not r.get('round') and 'was' not in r]
    hold = set(stay) | {v for r in R if r['fly'] or r.get('round') for v in r['nodes']}; one = [r for r in main if r['one'] and not r['link']]; mine = [r for r in one if key(r) not in tuned and r['id'] not in tuned and dense(r)]; my = {id(r) for r in mine}
    lines = [r['line'] for r in one]; t = STRtree(lines); way = lambda l, s: (lambda a, b: np.array([b.x - a.x, b.y - a.y]) / (a.distance(b) + 1e-9))(l.interpolate(max(0, s - 2)), l.interpolate(min(l.length, s + 2))); move, wide, km = {}, {}, [0., 0.]
    for r in mine:
        P = np.asarray(r['p']); n = len(P); g = np.full(n, np.nan); N = np.zeros((n, 2)); wt = np.zeros(n); sh = np.ones(n); L = r['line']; at = np.array([L.project(Point(*q)) for q in P])
        aim, mid, axis = loose.get(key(r), (ONE[r['k']], MID, None))
        for i in range(n):
            q = Point(*P[i]); d = way(L, at[i]); best = None
            for j in t.query(q.buffer(26)):
                o = one[j]
                if o is r: continue
                u = lines[j].project(q); c = lines[j].interpolate(u); m = c.distance(q)
                if 3 < m < 26 and way(lines[j], u) @ d < -.8 and abs(np.array([q.x - c.x, q.y - c.y]) @ d) < .35 * m and (best is None or m < best[0]): best = (m, o, c)
            if best and axis is not None and 1.5 < (m := q.distance(axis)) < 14: c = axis.interpolate(axis.project(q)); g[i] = 2 * m; N[i] = (P[i] - (c.x, c.y)) / m; sh[i] = .5; continue
            if best: g[i] = best[0]; N[i] = (P[i] - (best[2].x, best[2].y)) / best[0]; wt[i] = best[1]['w']; sh[i] = .5 if id(best[1]) in my else 1.
        ok = ~np.isnan(g); r['pair'] = bool(ok.mean() > .5)
        if ok.sum() < 2 or not r['pair']: continue
        out = np.full(n, 16.); out[ok] = rays(P[ok], N[ok], T, B, 16.); foot = FOOT[r['k']]; o = np.array([np.percentile(out[max(0, i - 2):i + 3], 40) for i in range(n)])  # one crooked footprint does not count, the builder cuts it back
        half = np.where(sh == .5, g / 2 - mid / 2, g - wt / 2 - mid)  # from the line to the kerb in the middle, as it lies
        fit = half + np.minimum(o - foot, half + 2 * FAR); w = float(np.clip(np.percentile(fit[ok], 30), min(r['w'], ONE[r['k']]), max(aim, r['w']))); wide[id(r)] = w
        lo, hi = w / 2 - half, o - foot - w / 2  # how far the line has to move for the strip in the middle, how far it may for the footpath; less than 0: towards the middle, where a house stands close
        need = np.where(lo <= hi, np.clip(0, lo, hi), np.where(lo < 0, lo, np.minimum(lo, np.maximum(0, hi + .6)))); need = np.where(ok, np.clip(need, -FAR, FAR), 0)
        no = at[~ok | np.array([v in hold for v in r['nodes']])]; ease = np.ones(n) if not len(no) else np.clip(np.abs(at[:, None] - no[None]).min(1) / EASE, 0, 1)
        if edge is not None: ease = np.minimum(ease, np.clip((shapely.distance(shapely.points(P), edge) - 2) / EASE, 0, 1))
        need = np.convolve(np.pad(need, 2, 'edge'), np.ones(5) / 5, 'valid') * ease; km[0] += L.length / 1000; km[1] += L.length / 1000 * (w - r['w'])
        for i, v in enumerate(r['nodes']):
            if abs(need[i]) > .05 and v not in hold: move.setdefault(v, []).append(N[i] * need[i])
    for r in main:  # both directions on one surface, or a single one: to the middle between the houses where one side is too close
        if key(r) in tuned or r['id'] in tuned or r['link'] or r.get('pair') or not dense(r): continue
        P = np.asarray(r['p']); n = len(P); d = np.gradient(P, axis=0); d /= np.maximum(np.hypot(*d.T), 1e-6)[:, None]; N = np.c_[-d[:, 1], d[:, 0]]; far = np.stack([rays(P, N, T, B, 13.), rays(P, -N, T, B, 13.)]); a, b = (np.array([np.percentile(s[max(0, i - 2):i + 3], 40) for i in range(n)]) for s in far)
        L = r['line']; at = np.array([L.project(Point(*q)) for q in P]); h = min((ONE if r['one'] else TWO)[r['k']], max(r['w'], np.percentile(a + b, 30) - 2 * FOOT[r['k']])) / 2 + FOOT[r['k']]; lo, hi = h - b, a - h; need = np.where(lo <= hi, np.clip(0, lo, hi), (a - b) / 2)
        need = np.convolve(np.pad(np.clip(need, -SIDE, SIDE), 2, 'edge'), np.ones(5) / 5, 'valid'); no = at[[v in hold for v in r['nodes']]]; ease = np.ones(n) if not len(no) else np.clip(np.abs(at[:, None] - no[None]).min(1) / EASE, 0, 1)
        if edge is not None: ease = np.minimum(ease, np.clip((shapely.distance(shapely.points(P), edge) - 2) / EASE, 0, 1))
        for i, v in enumerate(r['nodes']):
            if abs(need[i] * ease[i]) > .05 and v not in hold: move.setdefault(v, []).append(N[i] * need[i] * ease[i])
    mv = {v: np.mean(m, 0) for v, m in move.items()}
    for r in R:
        if len(r['nodes']) == len(r['p']) and any(v in mv for v in r['nodes']): r['p'] = np.array([np.asarray(q, float) + mv.get(v, 0) for q, v in zip(r['p'], r['nodes'])]); r['line'] = LineString(r['p'])
    n2 = 0
    for r in main:  # the widths: pairs as measured, all others what lies between the houses
        if key(r) in tuned or r['id'] in tuned or r['link']: continue
        if id(r) in wide: r['w'] = r['w0'] = wide[id(r)]; continue
        L = r['line']; s = np.linspace(.05, .95, max(3, int(L.length / 6))) * L.length; P = shapely.get_coordinates(shapely.line_interpolate_point(L, s)); Q = shapely.get_coordinates(shapely.line_interpolate_point(L, np.minimum(s + .5, L.length))); d = Q - P; d /= np.maximum(np.hypot(*d.T), 1e-6)[:, None]; nn = np.c_[-d[:, 1], d[:, 0]]
        c = 2 * min(np.percentile(rays(P, nn, T, B, 13.), 30), np.percentile(rays(P, -nn, T, B, 13.), 30)) - 2 * FOOT[r['k']]; w = float(np.clip(c, r['w'], max((ONE if r['one'] else TWO)[r['k']], r['w']))); n2 += w > r['w'] + .2; r['w'] = r['w0'] = w
    log('roomy: pairs', round(km[0], 1), 'km, wider by', round(km[1] / max(km[0], .01), 2), 'm on average,', len(mv), 'corners moved, most', round(max((float(np.hypot(*m)) for m in mv.values()), default=0), 2), 'm; other main roads widened', n2); return R
