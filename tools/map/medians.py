"""Main roads with two carriageways: OpenStreetMap often draws them too close together (no room for the median that is there in the street), or so far apart that the builder took the middle for building land.
spread() moves the lines apart, strips() gives the ground between them, which becomes median. Used by build_map.py; compared with street pictures."""
import json, os
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon, MultiLineString, box
from shapely.ops import unary_union
AVE = {24375726, 142055401, 24375725, 24385693, 1574419250, 537046244, 634639031, 565373886, 634638490, 764329816, 957015628, 565378940, 565373889, 1292917276, 441943600, 610021913, 671612634, 1061604301, 653330445, 653331179}  # Begum Rokeya Avenue, under the metro
AVE_W = {**{i: 7.0 for i in AVE}, **{i: 10.6 for i in (24375726, 142055401, 610021913, 671612634, 653331179)}, **{i: 7.2 for i in (441943600, 1061604301, 653330445)}, **{i: 9.0 for i in (24385693, 1574419250, 24375725)}}
INWARD = {24385693: 1.0, 1574419250: 1.0, 24375725: 1.0}         # Mirpur 10 to Shewrapara: 2 m wider than before, taken from the middle, the outer kerb stays
AVE_Z = [(-2950, -230), (60, 3420)]                             # not at the Mirpur 10 circle
BESIDE = 2.5                                                     # half the median under the metro at least
E13, W13, W13B, MAZ, MAZB = (677364481, 19978190, 344957948, 344958165), 677364030, 6773640301, 444032116, 4440321161  # Mirpur 10 to Mirpur 14: out, back; Mazar Road
SPLIT = [(W13, 607, W13B), (MAZ, -2000, MAZB)]                   # one way in the map, cut in two at x: the part after it gets the new id
# mode: 'min' only moves apart, 'max' only together, 'set' both; w: new widths
PAIRS = [dict(a=E13, b=(W13,), box=(240, -80, 1815, 960), apart=lambda x: 11.0 if x < 600 else 13.0 if x > 660 else 11 + (x - 600) / 30, w={677364481: 8.4, W13B: 8.4, 19978190: 10.0, 344957948: 10.0, 344958165: 10.0, W13: 10.0}),
         dict(a=(1092675179, 421978998), b=(1092675177, 284476598), box=(1150, -1900, 2050, -1500), apart=lambda x: 13.4, w={}),
         dict(a=(MAZ,), b=(24448074,), box=(-2000, 940, -1590, 1190), mode='set', apart=lambda x: 10.2, w={MAZ: 8.6, 24448074: 8.6}),
         dict(a=(155988499,), b=(372968131,), box=(-1770, 130, -1375, 750), mode='set', apart=lambda x: 11.5, w={155988499: 9.0, 372968131: 9.0}),
         dict(a=(344960257,), b=(349875112,), box=(-870, 190, -535, 440), mode='set', apart=lambda x: 13.0, w={}),
         dict(a=(297729345,), b=(349876612,), box=(-1660, 990, -1480, 2420), mode='max', apart=lambda x: 13.2, w={}),
         dict(a=(367724452, 1071432952, 967449476, 1108271151), b=(678088752, 678088753, 678089343, 700096560, 678089344, 678090169, 1108271150, 678090170), box=(-800, 470, 300, 2660), apart=lambda x: float(np.interp(x, (-380, -330, -160, -110), (10.1, 9.2, 9.2, 8.5))), w={}),
         dict(a=(24402705,), b=(MAZB,), box=(-2215, 1540, -2020, 2650), apart=lambda x: 7.4, w={24402705: 6.2, MAZB: 6.2}),
         dict(a=(141697292,), b=(711271206,), box=(-2790, 2560, -800, 3230), apart=lambda x: 13.6, w={141697292: 11.4, 711271206: 11.4})]  # the last three: 60 Feet Road, Mazar Road south, Mirpur Road at Technical
OPEN = [(-9, -22, 62), (1890, 935, 48), (2519, -1736, 45)]       # crossings: no median there
METRO = LineString(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'metro_line.json'))))  # as the game draws it (lm_align.js)

def dense(r, step=12.0):
    P, V, p, v = np.asarray(r['p'], float), list(r['nodes']), [], []
    for i in range(len(P)):
        p.append(P[i]); v.append(V[i])
        if i + 1 < len(P):
            for c in range(1, (m := int(np.hypot(*(P[i + 1] - P[i])) // step)) + 1): p.append(P[i] + (P[i + 1] - P[i]) * c / (m + 1)); v.append(-(r['id'] * 10000 + i * 100 + c))
    r['p'], r['nodes'], r['line'] = np.array(p), v, LineString(p)

def spread(R, log=print):
    W = {r['id']: r for r in R}; move = {}
    for i, x, new in SPLIT:
        r = W[i]; q = np.asarray(r['p']); k = int(np.argmin(np.abs(q[:, 0] - x))); n = dict(r); n['id'] = new; n['p'], n['nodes'] = q[k:], r['nodes'][k:]; r['p'], r['nodes'] = q[:k + 1], r['nodes'][:k + 1]; n['line'], r['line'] = LineString(n['p']), LineString(r['p']); R.append(n); W[new] = n
    for i, w in AVE_W.items(): W[i]['w'] = W[i]['w0'] = w
    for i in AVE:
        r = W[i]; dense(r)
        for q, v in zip(r['p'], r['nodes']):
            if not any(a < q[1] < b for a, b in AVE_Z): continue
            c = METRO.interpolate(METRO.project(Point(*q))); d = np.array([q[0] - c.x, q[1] - c.y]); g = np.hypot(*d); need = r['w'] / 2 + BESIDE; pull = INWARD.get(i, 0) * min(1, max(0, q[1] - 60) / 60)
            if pull and g > 1.5: m = d / g * (max(g - pull, min(need, g + .4)) - g); move[v] = m; continue
            if -715 < q[1] < -595 and q[0] > c.x and g > 7.5: move[v] = d / g * (7.5 - g); continue  # a bulge the street does not have
            if 1.5 < g < need:
                m = d / g * (need - g)
                if v not in move or np.hypot(*m) > np.hypot(*move[v]): move[v] = m
    for Q in PAIRS:
        a, b = [W[i] for i in Q['a']], [W[i] for i in Q['b']] + ([W[W13B]] if W13 in Q['b'] else []); x0, z0, x1, z1 = Q['box']
        for r in a + b: dense(r)
        for i, w in Q['w'].items(): W[i]['w'] = W[i]['w0'] = w
        for s, o in ((a, MultiLineString([r['line'] for r in b])), (b, MultiLineString([r['line'] for r in a]))):
            for r in s:
                for q, v in zip(r['p'], r['nodes']):
                    if not (x0 < q[0] < x1 and z0 < q[1] < z1): continue
                    c = shapely.ops.nearest_points(o, Point(*q))[0]; d = np.array([q[0] - c.x, q[1] - c.y]); g = np.hypot(*d); f = min(1, max(min(q[0] - x0, x1 - q[0]), min(q[1] - z0, z1 - q[1]) if x1 - x0 < z1 - z0 else 0) / 40); t = Q['apart'](q[0]) - g; m = Q.get('mode', 'min')  # eases in at both ends
                    if 2 < g < 26 and (m == 'set' or (t > 0) == (m == 'min')): move[v] = d / g * t / 2 * f
    for r in R:
        if len(r['nodes']) == len(r['p']) and any(v in move for v in r['nodes']): r['p'] = np.array([np.asarray(q) + move.get(v, 0) for q, v in zip(r['p'], r['nodes'])]); r['line'] = LineString(r['p'])
    log('carriageways moved apart', len(move), 'points, at most', round(max(np.hypot(*m) for m in move.values()), 1), 'm')

def strips(R):
    """The ground between the centre lines of the pairs, the crossings left out. The roads themselves still have to be cut away."""
    W = {r['id']: r for r in R}; out = []
    for ids in (AVE, *[{*Q['a'], *Q['b'], *([W13B] if W13 in Q['b'] else [])} for Q in PAIRS]):
        G = [W[i] for i in ids]; T = shapely.STRtree([r['line'] for r in G])
        def way(l, s): a, b = l.interpolate(max(0, s - 1.5)), l.interpolate(min(l.length, s + 1.5)); d = np.array([b.x - a.x, b.y - a.y]); return d / (np.hypot(*d) + 1e-9)
        for r in G:
            l, last = r['line'], None
            for s in np.append(np.arange(0, l.length, 2.0), l.length):
                p = l.interpolate(s); d = way(l, s); hit = None
                for j in T.query(p.buffer(25)):
                    o = G[j]['line']; u = o.project(p); q = o.interpolate(u); v = np.array([q.x - p.x, q.y - p.y]); g = np.hypot(*v)
                    if 3 < g < 25 and way(o, u) @ d < -.8 and abs(v @ d) < .3 * g and (hit is None or g < hit[1]): hit = (q, g)
                if hit and last and Point(hit[0]).distance(last[1]) < 7:
                    q = Polygon([last[0], p, hit[0], last[1]]); out.append(q if q.is_valid else q.convex_hull)
                last = (p, hit[0]) if hit else None
    g = unary_union(out).buffer(.05); return g.difference(unary_union([Point(x, z).buffer(a) for x, z, a in OPEN]))

# Mirpur 13 to 14: walled yards with grass and trees beside the road, houses the pictures show differently
YARD = dict(x=(1000, 1860), reach=45, off=4.0, clinic=(1795, 800, 1850, 1100))
def yards(R):
    L = [r for r in R if r['id'] in (344957948, 344958165, W13)]; b = box(YARD['x'][0], 0, YARD['x'][1], 1200)
    near = unary_union([r['line'].intersection(b).buffer(YARD['reach'], cap_style=2) for r in L]); road = unary_union([r['line'].buffer(r['w'] / 2 + YARD['off']) for r in L])
    x0, z0, x1, z1 = YARD['clinic']; mid = [r['line'] for r in L if r['id'] == W13][0]; north = unary_union([shapely.make_valid(Polygon([*mid.coords, (mid.coords[-1][0], -500), (mid.coords[0][0], -500)]))]); return near.difference(road).difference(box(x0, z0, x1, z1).intersection(north))
