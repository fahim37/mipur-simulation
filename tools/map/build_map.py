"""OpenStreetMap extract -> game map (assets/map/mirpur.dhk).
Run with the geo venv python:  python tools/map/build_map.py [--only cx0,cz0,cx1,cz1] [--jobs 4]
Stages: load, roads (widths from real clearance), buildings (cut from roads, floors, wall roles), ground partition per 256 m chunk, road graph, metro, flyover, places.
Map data (c) OpenStreetMap contributors, ODbL."""
import gzip, json, glob, math, os, sys, time, re
import numpy as np, shapely
from shapely import STRtree
from shapely.geometry import LineString, Polygon, MultiPolygon, Point, box
from shapely.ops import unary_union, linemerge
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); sys.path.insert(0, os.path.join(ROOT, 'tools'))
from dhk import write_dhk
import medians, roomy
OSM = os.path.join(ROOT, 'data', 'osm'); OUT = os.path.join(ROOT, 'assets', 'map'); os.makedirs(OUT, exist_ok=True)
KX, KZ, LA, LO = 101850.0, 110750.0, 23.8069, 90.3687
X0, Z0, X1, Z1 = -3400, -4200, 3072, 3500; CH = 256
T0 = time.time()
def log(*a): print(f'[{time.time() - T0:6.1f}s]', *a, flush=True)
def load(n):
    """One extract; for lines, areas and nodes the later one of the eastern strip (e_*.json.gz) is added. What is in both is taken from the first."""
    out, seen = [], set()
    for f in (n, 'e_' + n):
        if not os.path.exists(os.path.join(OSM, f)): continue
        with gzip.open(os.path.join(OSM, f), 'rt', encoding='utf8') as h: new = [e for e in json.load(h)['elements'] if (e['type'], e['id']) not in seen]
        seen.update((e['type'], e['id']) for e in new); out += new
    return out
def xz(g): return np.array([((p['lon'] - LO) * KX, -(p['lat'] - LA) * KZ) for p in g if p])
def name(t): return (t.get('name:en') or t.get('int_name') or t.get('name') or '').strip()
BOX = box(X0, Z0, X1, Z1)

# ------------------------------------------------------------------ roads
KIND = ['trunk', 'primary', 'secondary', 'tertiary', 'unclassified', 'residential', 'living_street', 'service', 'pedestrian', 'track', 'path', 'footway', 'steps']
ONEW = dict(trunk=10.6, primary=10.6, secondary=7.2, tertiary=6.4, unclassified=5.5, residential=5.0, living_street=3.6, service=4.6)
TWOW = dict(trunk=14.0, primary=13.0, secondary=10.5, tertiary=8.0, unclassified=6.6, residential=6.4, living_street=4.2, service=5.6, pedestrian=3.6, track=3.4, path=1.9, footway=1.9, steps=1.9)
FREE = 1.3  # metres of footpath beside a main road that no house may stand on
SIDEW = dict(trunk=2.6, primary=2.6, secondary=2.2, tertiary=1.5)
FLY = {1147639728, 1147639730, 1147639729, 1147639732, 1207772129, 1147795152, 571096220, 223107145}  # 1147795152: the foot of the west ramp at Kalshi, no bridge in OpenStreetMap

def roads(lines):
    R = []
    for e in lines:
        t = e.get('tags', {}); h = t.get('highway')
        if not h or not e.get('geometry') or t.get('area') == 'yes': continue
        link = h.endswith('_link'); h = h.replace('_link', '')
        if h == 'road': h = 'residential'
        if h not in KIND: continue
        if t.get('footway') in ('sidewalk', 'crossing'): continue
        p = xz(e['geometry']);
        if len(p) < 2: continue
        l = LineString(p)
        if not l.intersects(BOX): continue
        one = t.get('oneway') in ('yes', '1', 'true') or t.get('junction') == 'roundabout'
        if t.get('oneway') == '-1': p = p[::-1]; one = True; e['nodes'] = e['nodes'][::-1]; l = LineString(p)
        w = (ONEW if one and h in ONEW else TWOW)[h]
        try: w = max(w, float(t.get('lanes', 0)) * 3.2) if h in ('trunk', 'primary', 'secondary', 'tertiary') else w
        except ValueError: pass
        if link: w = min(w, 6.5)
        R.append(dict(id=e['id'], k=h, link=link, one=one, w=w, p=p, line=l, nodes=e['nodes'], name=name(t), bn=t.get('name:bn') or t.get('name') or '', fly=e['id'] in FLY, tunnel=False, round=t.get('junction') == 'roundabout'))
    return R

# East of ECB Chattar (x > 2650): the flyover at Matikata and the roads below it go on beyond the map. They are cut at x = `edge` and each pair is joined by a turn, so nobody drives into nothing: way out, way back, id of the turn.
# Behind the wall of the cantonment nothing is shown but trees and ponds: no buildings, no inner roads. `open` are the public roads at its edge. North and south of `z` there is no data east of x0, that ground is closed too.
# `beside`: roads along the ramp with their widths, and the half width of the deck with its parapet; they are pushed out from under it.
EAST = dict(x0=2650, edge=3052, turns=((571096220, 223107145, 9000001), (240050928, 1059454112, 9000002)), wall=1327359100, park=785062459, z=(-2700, -300), beside=({1054140602: 5.6, 509900979: 5.6, 509900977: 5.6, 1560882362: 5.6}, 4.95), open={770635698, 509900977, 509900979, 509900981, 1054140602, 1560882362, 240050928, 1059454112, 571093482, 571096219, 571096220, 223107145})
def closed(lines, areas):
    """The closed ground east of x0 without the lake park."""
    w = next(e for e in areas if e['id'] == EAST['wall']); k = next(e for e in lines if e['id'] == EAST['park'])
    z0, z1 = EAST['z']; far = X1 + 2000
    return unary_union([shapely.make_valid(Polygon(xz(w['geometry']))), box(EAST['x0'], Z0 - 900, far, z0), box(EAST['x0'], z1, far, Z1 + 900), box(X1, Z0 - 900, far, Z1 + 900)]).intersection(box(EAST['x0'], Z0 - 900, far, Z1 + 900)).difference(shapely.make_valid(Polygon(xz(k['geometry']))).buffer(9))
def east(R, shut):
    W = {r['id']: r for r in R}; k = 0
    for go, back, i in EAST['turns']:
        ends = []
        for r, out in ((W[go], True), (W[back], False)):
            p, n = np.asarray(r['p']), list(r['nodes']); p, n = (p, n) if out else (p[::-1], n[::-1]); j = int(np.argmax(p[:, 0] > EAST['edge'])); f = (EAST['edge'] - p[j - 1, 0]) / (p[j, 0] - p[j - 1, 0]); q = p[j - 1] + f * (p[j] - p[j - 1]); d = (p[j] - p[j - 1]) / np.hypot(*(p[j] - p[j - 1])); p = np.r_[p[:j], [q]]; n = n[:j] + [i * 10 + out]
            r['p'], r['nodes'] = (p, n) if out else (p[::-1], n[::-1]); r['line'] = LineString(r['p']); ends.append((q, d))
        (a, d), (b, _) = ends; c, h = (a + b) / 2, (a - b) / 2; g = np.hypot(*h); p = np.array([a, *[c + h * math.cos(t) + d * min(g, 5.5) * math.sin(t) for t in np.linspace(0, math.pi, 9)[1:-1]], b]); r = W[go]
        R.append(dict(r, id=i, link=True, w=6.5, p=p, line=LineString(p), nodes=[i * 10 + 1, *[i * 10 + 2 + j for j in range(len(p) - 2)], i * 10], name='', bn=''))
    for i in EAST['turns'][0][:2]: W[i]['w0'] = W[i]['w'] = 7.4  # two lanes each, concrete blocks between them
    wide, half = EAST['beside']; deck = shapely.MultiLineString([W[i]['line'] for q in EAST['turns'][:1] for i in q[:2]]); move = {}
    for i, w in wide.items():
        W[i]['w0'] = w
        P, V, p2, v2 = np.asarray(W[i]['p'], float), W[i]['nodes'], [], []
        for j in range(len(P)):  # a point every 10 m, so that it can bend round the foot of the ramp
            p2.append(P[j]); v2.append(V[j]); m = int(math.dist(P[j], P[j + 1]) // 10) if j + 1 < len(P) else 0
            for c in range(1, m + 1): p2.append(P[j] + (P[j + 1] - P[j]) * c / (m + 1)); v2.append(-(i * 1000 + j * 40 + c))
        W[i]['p'], W[i]['nodes'] = np.array(p2), v2; W[i]['line'] = LineString(p2)
        for q, v in zip(W[i]['p'], W[i]['nodes']):
            o = shapely.ops.nearest_points(deck, Point(*q))[0]; d = np.array([q[0] - o.x, q[1] - o.y]); g = np.hypot(*d); need = half + w / 2
            if .5 < g < need: move[v] = d / g * (need - g)
    for r in R:
        if not r['fly'] and len(r['nodes']) == len(r['p']) and any(v in move for v in r['nodes']): r['p'] = np.array([np.asarray(q) + move.get(v, 0) for q, v in zip(r['p'], r['nodes'])]); r['line'] = LineString(r['p'])
    shapely.prepare(shut); edge = shut.boundary; out = []
    for r in R:
        if r['id'] in EAST['open'] or 9e6 < r['id'] < 9.1e6 or not r['line'].intersects(shut) or len(r['nodes']) != len(r['p']): out.append(r); continue
        P, bad, runs, cur = np.asarray(r['p'], float), shapely.intersects_xy(shut, np.asarray(r['p'])), [], []; k += 1
        for j in range(len(P)):  # a road that crosses the line gets its last point on the line
            if not bad[j]: cur.append((P[j], r['nodes'][j]))
            if j + 1 < len(P) and bad[j] != bad[j + 1]:
                x = LineString([P[j], P[j + 1]]).intersection(edge); x = [g for g in getattr(x, 'geoms', [x]) if not g.is_empty]; x = min(x, key=lambda g: g.distance(Point(P[j] if bad[j + 1] else P[j + 1]))) if x else None
                if x is not None: cur.append((shapely.get_coordinates(x)[0], -(r['id'] * 1000 + j)))
            if j + 1 == len(P) or (not bad[j] and bad[j + 1]): runs.append(cur); cur = []
        runs = [c for c in runs if len(c) > 1 and sum(math.dist(u[0], v[0]) for u, v in zip(c, c[1:])) > 4]
        for c, q in enumerate(runs): z = np.array([u for u, _ in q]); out.append(dict(r, id=r['id'] if not c else r['id'] * 10 + c, p=z, nodes=[v for _, v in q], line=LineString(z)))
    log('roads ending at the closed ground', k); return out

# Streets measured by hand on the satellite picture and in Street View (E-Block, the ones the player should recognise): carriageway, footpath each side, metres.
WIDE = {337766911: (11.6, 1.5), 1044726326: (11.6, 1.5), 653329416: (8.0, 1.4), 337764378: (7.0, 1.0), 337767329: (8.4, 1.8), 337767224: (8.4, 1.8), 337766997: (6.4, 0), 972419100: (6.4, 0), 700093739: (7.0, 1.0), 337767363: (6.4, 0),
        # second look, street by street (docs/streetview/06-eblock.md)
        337767171: (7.0, 1.5), 337767605: (7.0, 1.3), 337767619: (7.2, 1.4), 39763308: (7.4, 1.4), 337768205: (7.6, 1.4), 337766746: (6.4, 0.8), 337766909: (6.0, 0), 39763298: (4.8, 0), 337767939: (6.4, 0),
        284328403: (11.0, 1.8), 284356796: (7.2, 1.3), 284329101: (8.0, 1.4), 284329315: (7.0, 1.4), 284329205: (7.0, 1.4), 284328842: (7.0, 1.4), 284328474: (7.0, 1.4), 337764379: (6.5, 0),
        # table "Widths to build"; 6.8 = as wide as a numbered street but without painted lines
        39763296: (10.0, 1.8), 337772685: (6.9, 1.4), 337767400: (6.8, 0.8), 337766912: (6.0, 0), 337766554: (6.8, 0), 337767214: (5.5, 0), 379526319: (6.0, 1.5), 379526320: (6.0, 1.5), 379526321: (6.0, 1.5), 456348353: (6.4, 0), 449978629: (6.8, 0),
        284329317: (6.6, 1.5), 337769492: (5.0, 0), 337769744: (6.5, 0), 337764135: (7.0, 1.4), 337764173: (7.0, 1.5), 337764184: (7.0, 1.4), 450732464: (6.8, 0), 337769513: (5.0, 0), 456348560: (6.5, 0), 429272102: (9.0, 1.5), 285558033: (6.5, 1.0), 285558031: (7.0, 1.0),
        284327217: (5.5, 0), 285558035: (5.0, 0), 284327366: (7.0, 1.5), 284327413: (6.0, 1.0), 284327525: (6.5, 1.4), 971496896: (6.5, 1.4), 284330574: (5.5, 0), 284327623: (6.8, 1.5), 1218711106: (7.5, 1.5), 359175835: (6.0, 0), 359175836: (6.0, 0), 359175837: (6.0, 0)}
# Roads 12 and 33 run on the two sides of a fenced park strip; OpenStreetMap draws them 7 m apart. Metres to move them sideways (north for 12, south for 33).
PARK = {337772685: -3.4, 39763308: 3.4}; PARK_X = (425, 768)
# Road No. 2 has a planted middle strip with benches on this stretch: x from, to, half width
ISLE = (337766911, 588, 752, 1.25)

def side_room(r, tree, B, reach=13.0):
    """Free metres to the left and right of a road line, sampled every 5 m. The lower quartile: a porch or one crooked footprint does not count."""
    L = r['line'].length; n = max(3, int(L / 5)); t = np.linspace(.06 * L, .94 * L, n); P = shapely.get_coordinates(shapely.line_interpolate_point(r['line'], t)); Q = shapely.get_coordinates(shapely.line_interpolate_point(r['line'], np.minimum(t + .5, L))); W = shapely.get_coordinates(shapely.line_interpolate_point(r['line'], np.maximum(t - .5, 0)))
    d = Q - W; d /= np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-6)[:, None]; N = np.stack([-d[:, 1], d[:, 0]], 1); out = []
    for sg in (1, -1):
        ln = shapely.linestrings(np.stack([P, P + N * sg * reach], 1)); D = np.full(n, reach); i, j = tree.query(ln, predicate='intersects')
        if len(i): np.minimum.at(D, i, shapely.distance(shapely.points(P[i]), shapely.intersection(ln[i], B[j])))
        out.append(D)
    return out[0], out[1], N

def centre(R, B):
    """OSM lines of small streets often run along one side. Move them to the middle between the houses, junctions in agreement with every street that meets there."""
    tree = STRtree(B); fixed = set(); want = {}
    for r in R:
        small = r['k'] in ('residential', 'unclassified', 'living_street') and not r['fly'] and len(r['nodes']) == len(r['p'])
        if not small: fixed.update(r['nodes']); continue
        a, b, N = side_room(r, tree, B); lo, hi = np.percentile(a, 25), np.percentile(b, 25); ok = lo + hi < 22; r['off'] = float(np.clip((lo - hi) / 2, -3.2, 3.2)) if ok else 0.0
        p = np.asarray(r['p']); e = np.diff(p, axis=0); e /= np.maximum(np.hypot(e[:, 0], e[:, 1]), 1e-6)[:, None]; nn = np.stack([-e[:, 1], e[:, 0]], 1)
        for i, v in enumerate(r['nodes']):
            for j in (i - 1, i):
                if 0 <= j < len(nn): want.setdefault(v, []).append((nn[j], r['off']))
    move = {}
    for v, w in want.items():
        if v in fixed: continue
        A = np.array([n for n, _ in w]); o = np.array([x for _, x in w]); m = np.linalg.solve(A.T @ A + .05 * np.eye(2), A.T @ o); l = np.hypot(*m); move[v] = m if l < 3.4 else m * 3.4 / l
    for r in R:  # the park between Roads 12 and 33: whatever crosses is only stretched
        if r['id'] in PARK:
            for q, v in zip(r['p'], r['nodes']):
                if q[0] > 400: move[v] = np.array([-.16, -.987]) * -PARK[r['id']]
    k = 0
    for r in R:
        if 'off' not in r: continue
        p = np.array([np.asarray(q) + move.get(v, 0) for q, v in zip(r['p'], r['nodes'])]); k += abs(r['off']) > .4; r['p'] = p; r['line'] = LineString(p)
    log('streets moved to the middle', k)

# Kalshi Road between Mirpur 11 and x = 0: OpenStreetMap draws the two carriageways only 6 to 9 m apart. Real: two lanes each way and a planted median of 2.5 m.
KAL = dict(north=(653329413, 653330178, 653330179, 653329414), south=653329412, west=6533294121, x=0, apart=10.8, w=8.3)
def kalshi(R):
    """Moves the two lines apart by what is missing; ways which share a node follow. The southern way is cut in two, so that only its western part gets the new width."""
    S = next(r for r in R if r['id'] == KAL['south']); N = [r for r in R if r['id'] in KAL['north']]; ln = {id(S): shapely.MultiLineString([list(map(tuple, r['p'])) for r in N]), **{id(r): S['line'] for r in N}}; move = {}
    for r in (S, *N):
        for q, v in zip(r['p'], r['nodes']):
            if not -380 < q[0] < KAL['x']: continue
            o = ln[id(r)]; P = shapely.Point(*q); c = o.interpolate(o.project(P)) if r is not S else shapely.ops.nearest_points(o, P)[0]; d = np.array([q[0] - c.x, q[1] - c.y]); g = np.hypot(*d)
            if 2 < g < KAL['apart']: move[v] = d / g * (KAL['apart'] - g) / 2
    for r in R:
        if len(r['nodes']) == len(r['p']) and any(v in move for v in r['nodes']): r['p'] = np.array([np.asarray(q) + move.get(v, 0) for q, v in zip(r['p'], r['nodes'])]); r['line'] = LineString(r['p'])
    p = np.asarray(S['p']); k = int(np.argmin(np.abs(p[:, 0] - KAL['x']))); W = dict(S); W['id'] = KAL['west']; a, b = (slice(0, k + 1), slice(k, None)); (a, b) = (a, b) if p[0, 0] < p[-1, 0] else (b, a)
    for r, c in ((W, a), (S, b)): r['p'] = p[c]; r['nodes'] = S['nodes'][c] if r is W else r['nodes'][c]; r['line'] = LineString(r['p'])
    R.append(W); log('Kalshi Road: nodes moved', len(move), 'cut at x', round(float(p[k, 0])))

def fit_widths(R, B):
    for r in R: r['w'] = r.get('w0', r['w'])
    """Real clearance between the building lines decides how wide a small road can be; twin carriageways keep a median."""
    B = roomy.clear(R, B); tree = STRtree(B); big = [r for r in R if r['one'] and r['k'] in ('trunk', 'primary', 'secondary', 'tertiary') and not r['fly']]; bt = STRtree([r['line'] for r in big]) if big else None
    for r in R:
        if r['fly']: continue
        L = r['line'].length; n = max(2, int(L / 7)); s = shapely.line_interpolate_point(r['line'], np.linspace(0.04 * L, 0.96 * L, n))
        if r['k'] not in ('path', 'footway', 'steps'):
            i, d = tree.query_nearest(s, max_distance=16, return_distance=True, all_matches=False); D = np.full(n, 16.0); D[i[0]] = d; c = float(np.percentile(D, 30)) * 2
            one = r['one'] or r['link']; lo = {'trunk': 8.6 if not r['link'] else 6.0, 'primary': 8.4 if not r['link'] else 6.0, 'secondary': (7.6 if one else 9.0) if not r['link'] else 5.6, 'tertiary': (7.0 if one else 8.0) if not r['link'] else 5.2, 'unclassified': 4.2, 'residential': 3.6, 'living_street': 2.4, 'service': 2.8}.get(r['k'], 2.0)
            r['clear'] = c; r['w'] = float(np.clip(c - (0.5 if r['k'] in SIDEW else 0.7), lo, r['w']))
            if 'off' in r:  # small street: both sides measured on their own
                a, b, _ = side_room(r, tree, B); c = min(np.percentile(a, 25), 9) + min(np.percentile(b, 25), 9); r['clear'] = float(c); q = r['line'].interpolate(.5, normalized=True); block = 128 < q.x < 860 and -2560 < q.y < -1600 and r['k'] != 'living_street'; r['w'] = float(np.clip(c - 1.0, 5.6 if block else 5.2 if r['k'] != 'living_street' else 3.4, max(6.4, min(c - 1.8, 9.2 if r['k'] != 'living_street' else 7.2)))); r['side'] = .5 if block else 0.0  # house outlines in the map stand 1 to 2 m too far out here (compared with Street View)
            if r['id'] in WIDE: r['w'], r['side'] = WIDE[r['id']]
            if r['id'] in medians.INWARD: r['w'] = medians.AVE_W[r['id']]  # the houses there are set back afterwards
        if r in big[:0]: pass
    for a, r in enumerate(big):
        L = r['line'].length; s = shapely.line_interpolate_point(r['line'], np.linspace(0, L, max(3, int(L / 12)))); best = 99
        for j in bt.query(r['line'].buffer(16)):
            if j == a: continue
            q = big[j]; d = shapely.distance(s, q['line']); m = float(np.median(d))
            if m < 1.5: continue
            f = lambda u, v: (u.line_interpolate_point(min(v + 2, u.length)).x - u.line_interpolate_point(max(v - 2, 0)).x, u.line_interpolate_point(min(v + 2, u.length)).y - u.line_interpolate_point(max(v - 2, 0)).y)
            u = f(r['line'], L / 2); v = f(q['line'], q['line'].project(s[len(s) // 2]))
            if u[0] * v[0] + u[1] * v[1] < 0: best = min(best, m)
        if best < 40: r['gap'] = best; r['w'] = min(r['w'], max(5.5, best - 0.9))
        if r['id'] in (KAL['west'], *KAL['north'][:3]): r['w'] = KAL['w']; r['gap'] = KAL['apart']

# ------------------------------------------------------------------ buildings
# Houses the map data draws as an outline with courtyards (multipolygons): halls and schools of the university, office blocks. A house of the game is one ring, so each is cut through its courtyards into plain pieces.
YARDS_NOT = {6385797, 7392256, 12701074, 15508050, 18085269, 18084983, 13103056, 17840329, 17840330, 17732568}  # built by hand in the game, closed ground, wrong outlines
def courtyards(have):
    out, t0 = [], STRtree(have) if len(have) else None
    def plain(p):
        if p.geom_type != 'Polygon': return [q for g in getattr(p, 'geoms', []) for q in plain(g)]
        if not p.interiors: return [p] if p.area > 12 else []
        h = Polygon(p.interiors[0]); c = h.centroid if h.contains(h.centroid) else h.representative_point(); r = shapely.get_coordinates(p.minimum_rotated_rectangle)[:-1]; a, b = r[1] - r[0], r[2] - r[1]; d = a if np.hypot(*a) < np.hypot(*b) else b; d = d / np.hypot(*d); f = np.array([c.x, c.y])
        return [q for g in shapely.ops.split(p, LineString([f - d * 900, f + d * 900])).geoms for q in plain(g)]
    for e in load('areas.json.gz'):
        t = e.get('tags', {})
        if e['type'] != 'relation' or not t.get('building') or e['id'] in YARDS_NOT: continue
        g = lambda role: [LineString(xz(m['geometry'])) for m in e['members'] if m.get('type') == 'way' and (m.get('role') == 'inner') == role and len(m.get('geometry') or []) > 1]; f = lambda s: unary_union(list(shapely.get_parts(shapely.polygonize([unary_union(s)])))) if s else Polygon(); p = shapely.make_valid(f(g(False)).difference(f(g(True)).buffer(0)))
        if p.is_empty or not p.intersects(BOX) or t0 is not None and sum(p.intersection(have[i]).area for i in t0.query(p, predicate='intersects')) > .3 * p.area: continue
        out += [(q, t) for q in plain(p.simplify(.15))]
    log('houses with courtyards, pieces', len(out)); return out
def buildings():
    P, T = [], []
    for f in sorted(glob.glob(OSM + '/b_*.json.gz')):
        for e in load(os.path.basename(f)):
            g = xz(e.get('geometry') or [])
            if len(g) < 4: continue
            P.append(g); T.append((e['id'], e.get('tags', {})))
    seen, p2, t2 = set(), [], []
    for g, t in zip(P, T):
        if t[0] in seen: continue
        seen.add(t[0]); p2.append(Polygon(g)); t2.append(t[1])
    a = np.array(p2, dtype=object); a = shapely.make_valid(a); out, tg = [], []
    for g, t in zip(a, t2):
        if g.geom_type != 'Polygon':
            q = [k for k in getattr(g, 'geoms', []) if k.geom_type == 'Polygon']
            if not q: continue
            g = max(q, key=lambda k: k.area)
        if not 5 < g.area < 2e5 or not g.intersects(BOX): continue  # way 1595877707 is a "building" of 1.5 km2 over the whole of Mirpur 10: every street in it was drawn as thin as allowed
        out.append(Polygon(g.exterior)); tg.append(t)
    for q, t in courtyards(np.array(out, dtype=object)):
        if q.intersects(BOX): out.append(Polygon(q.exterior)); tg.append(t)
    for q in MORE:
        g = Polygon(q)
        if any(g.intersection(b).area > 4 for b in out if b.distance(g) == 0): log('hand-made building overlaps the map, left out', q[0]); continue
        out.append(g); tg.append({})
    return out, tg

TYPES = ['res', 'comm', 'slum', 'shed', 'mosque', 'school', 'site', 'hospital', 'glass', 'house']
def hsh(x, z, k=0):
    n = (int(round(x * 8)) * 374761393 + int(round(z * 8)) * 668265263 + k * 1274126177) & 0xffffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffff) / 65535.0

def classify(B, tags, R):
    ar = shapely.area(np.array(B, dtype=object)); c = shapely.centroid(np.array(B, dtype=object)); cx, cz = shapely.get_x(c), shapely.get_y(c)
    from scipy.spatial import cKDTree
    kt = cKDTree(np.c_[cx, cz]); _, nb = kt.query(np.c_[cx, cz], k=10); near = np.median(ar[nb], 1)
    big = unary_union([r['line'] for r in R if r['k'] in ('trunk', 'primary', 'secondary') and not r['fly']]); db = shapely.distance(c, big); mid = unary_union([r['line'] for r in R if r['k'] == 'tertiary']); dm = shapely.distance(c, mid)
    lv = np.zeros(len(B), np.uint8); ty = np.zeros(len(B), np.uint8)
    for i, t in enumerate(tags):
        b = t.get('building', 'yes'); a = ar[i]; h0, h1, h2 = hsh(cx[i], cz[i]), hsh(cx[i], cz[i], 1), hsh(cx[i], cz[i], 2); k = 'res'
        if t.get('amenity') == 'place_of_worship' or b in ('mosque', 'religious', 'temple', 'church'): k, n = 'mosque', 2 + int(h0 * 2.2)
        elif b in ('construction',) or (h2 > 0.972 and a > 90): k, n = 'site', 2 + int(h0 * 6)
        elif b in ('hut', 'shed', 'roof', 'garage', 'garages', 'cabin', 'kiosk'): k, n = 'shed', 1
        elif b in ('industrial', 'warehouse', 'hangar', 'factory', 'manufacture'): k, n = ('shed', 2) if h0 < .45 or a > 2200 else ('comm', 4 + int(h1 * 3))
        elif b in ('school', 'college', 'university', 'kindergarten') or t.get('amenity') in ('school', 'college', 'university'): k, n = 'school', 3 + int(h0 * 4)
        elif b in ('hospital', 'clinic') or t.get('amenity') in ('hospital', 'clinic'): k, n = 'hospital', 5 + int(h0 * 5)
        elif near[i] < 46 and a < 75: k, n = 'slum', 1 + (h0 > .80)
        elif a < 26: k, n = 'shed', 1
        elif near[i] < 75 and a < 110: k, n = 'house', 1 + int(h0 * h0 * 5)
        else:
            n = 3 + int(h0 * 3.4) if a < 95 else 4 + int(h0 * 3.6) if a < 260 else 5 + int(h0 * 4.2) if a < 700 else 5 + int(h0 * 6)
            if h1 > .90: n = max(1, n - 3)
            if db[i] < 45: n += int(1 + h1 * (4 if a > 220 else 1.5)); k = 'glass' if a > 260 and h2 > .62 else 'comm' if h2 > .22 or a > 420 else 'res'
            elif dm[i] < 30: n += int(h1 * 2); k = 'comm' if h2 > .55 else 'res'
        try: L = int(float(t.get('building:levels', '0')))
        except ValueError: L = 0
        if 0 < L < 40: n = L
        elif a > 900: n = min(n, 5 + int(h1 * 4))
        lv[i] = min(n, 30); ty[i] = TYPES.index(k)
    near = unary_union([r['line'] for r in R if r['id'] in (337766909, 39763298, 337766997, 337767939, 337767171, 337767605, 337767619, 284328842, 284328474, 284329205, 284329315, 284356796, 337764135, 337764173, 337764184)]).buffer(9); shapely.prepare(near)  # no tin sheds in front there, only plastered or brick houses
    for i in np.where(np.isin(ty, [TYPES.index('shed'), TYPES.index('slum')]) & (cx > 128) & (cx < 745) & (cz < -1700) & (cz > -2560))[0]:
        if near.intersects(B[i]): ty[i] = TYPES.index('house')
    t = STRtree(np.array(B, dtype=object))
    for x, z, n, k in KNOWN:
        i = t.query(Point(x, z), predicate='intersects')
        for i in i if len(i) else t.query_nearest(Point(x, z), max_distance=6)[:1]: lv[i] = n; ty[i] = TYPES.index(k) if k else ty[i]
    return lv, ty, db, dm

# Real landmarks the generic guess gets wrong: (x, z, floors, type)
KNOWN = [(647, -1618, 22, 'comm'), (-1510, 848, 9, 'comm'), *[(x, z, 5, 'school') for x, z in ((1085.6, 537), (1202.4, 644.3), (1302.9, 622.1))], *[(x, z, 5, 'res') for x, z in ((1138.5, 592.8), (1366, 746.1), (1510.4, 815.3))], (1830.8, 879.2, 8, None), (1862.7, 997.9, 5, 'res'), (-1686.3, 41.8, 6, 'school'),
         (-1418.9, 776.9, 14, 'glass'), (-1429.5, 759.9, 15, 'comm'), (-1433.8, 745.8, 15, 'comm'), (-1733, 1056, 6, 'comm'), (-1791.2, 1020.5, 5, 'comm'), (-1570.9, 496.9, 8, 'comm')]
DROP = [(1858.8, 1033.3), (-1673.6, 55.3), (-1695.5, 67.4), (-1702, 72.9), (-1706, 67.8), (-1707, 73.7)]  # built by hand in the game
# Buildings OpenStreetMap does not have, seen in the street pictures (outlines estimated): market block at Mirpur 1
MORE = [[(-1519, 863), (-1493, 842), (-1501, 833), (-1527, 854)]]
def wall_roles(B, road_all, road_big):
    """Per wall: 0 touches a neighbour, 1 open side, 2 faces a lane, 3 faces a big road."""
    mx, mz, nx, nz, ln, own = [], [], [], [], [], []
    for i, b in enumerate(B):
        p = shapely.get_coordinates(b.exterior)[:-1]; q = np.roll(p, -1, 0); d = q - p; l = np.hypot(d[:, 0], d[:, 1]) + 1e-9
        mx.append((p[:, 0] + q[:, 0]) / 2); mz.append((p[:, 1] + q[:, 1]) / 2); nx.append(d[:, 1] / l); nz.append(-d[:, 0] / l); ln.append(l); own.append(np.full(len(p), i))
    mx, mz, nx, nz, ln, own = map(np.concatenate, (mx, mz, nx, nz, ln, own)); arr = np.array(B, dtype=object); tr = STRtree(arr); role = np.ones(len(mx), np.uint8)
    for d in (0.35, 0.9, 1.5): # neighbour close to the middle of the wall
        pt = shapely.points(mx + nx * d, mz + nz * d); a, b = tr.query(pt, predicate='intersects'); ok = own[a] != b; role[a[ok]] = 0
    for geo, code in ((road_all, 2), (road_big, 3)):
        rt = STRtree(geo)
        for d in (0.6, 2.0, 3.6, 5.5):
            m = np.where(role > 0)[0]; pt = shapely.points(mx[m] + nx[m] * d, mz[m] + nz[m] * d); a, _ = rt.query(pt, predicate='intersects'); role[m[np.unique(a)]] = code
    return role, own, ln

# ------------------------------------------------------------------ ground partition
GK = ['lot', 'road', 'lane', 'walk', 'median', 'grass', 'water', 'dirt', 'pitch', 'path']
G = {}
def poly_list(g, amin=0.25):
    if g.is_empty: return []
    if g.geom_type == 'Polygon': return [g] if g.area > amin else []
    return [q for k in getattr(g, 'geoms', []) for q in poly_list(k, amin)]
def ground_chunk(c):
    cx, cz = c; bx = box(cx * CH, cz * CH, (cx + 1) * CH, (cz + 1) * CH); big = bx.buffer(14, join_style=2); gs = 1 / 64
    def take(key):
        t, a = G[key]; i = t.query(big, predicate='intersects'); return unary_union([a[k] for k in i]) if len(i) else Polygon()
    raw = take('main'); lane = take('lane'); tw = take('twin'); fly = take('fly')
    # dividers: the strip between twin carriageways, found before corners are rounded off; under the flyover it is much wider
    med = unary_union([tw.buffer(5.6, quad_segs=5).buffer(-5.65, quad_segs=5), tw.buffer(15, quad_segs=6).buffer(-15.05, quad_segs=6).intersection(fly.buffer(17)) if not fly.is_empty else Polygon()]).difference(unary_union([raw, lane]))
    med = med.union(take('low'))
    med = unary_union([q for q in poly_list(med.buffer(-0.12).buffer(0.12, join_style=2), 9)]) 
    main = raw.buffer(3.2, quad_segs=4).buffer(-3.2, quad_segs=4).difference(med); both = unary_union([main, lane]).buffer(1.3, quad_segs=3).buffer(-1.3, quad_segs=3).difference(med); lane = both.difference(main)
    walk = take('walk').difference(both.buffer(0.01)).difference(med.buffer(0.01))
    walk = walk.buffer(-0.35).buffer(0.35, quad_segs=2); path = take('path').difference(unary_union([both, walk, med])); used = unary_union([both, med, walk, path])
    out = [];
    def put(k, g, amin=0.25):
        g = shapely.set_precision(g.intersection(bx), gs)
        for q in poly_list(g, amin): out.append((GK.index(k), q))
    water = take('water').difference(used); green = take('grass').difference(unary_union([used, water])); pitch = take('pitch').difference(unary_union([used, water])); green = green.difference(pitch); dirt = take('dirt').difference(unary_union([used, water, green, pitch]))
    for k, g in (('road', main), ('lane', lane), ('walk', walk), ('median', med), ('path', path), ('water', water), ('grass', green), ('pitch', pitch), ('dirt', dirt)): put(k, g, 0.6 if k in ('walk', 'median') else 0.25)
    rest = bx.difference(unary_union([used, water, green, pitch, dirt])); put('lot', rest, 0.05)
    return c, out

FLY_MAIN = {1147639728, 1147639729, 1207772129, 1147795152}; FLY_EAST = {571096220, 223107145, 9000001}; TOP, RAMP = 8.2, 205.0
def fly_h(d): t = min(1, d / RAMP); return TOP * (t * t * (3 - 2 * t) * .55 + t * .45)
def fly_model(R):
    """Height along every flyover line (distance to where it meets the ground), then one deck for the main pair and one per side ramp."""
    import heapq; from collections import defaultdict; from scipy.spatial import cKDTree
    F = [r for r in R if r['fly']]; gn = {n for r in R if not r['fly'] and r['k'] not in ('path', 'footway', 'steps') for n in r['nodes']}; adj = defaultdict(list); pos = {}
    for r in F:
        for a, b, u, v in zip(r['nodes'], r['nodes'][1:], r['p'], r['p'][1:]): l = math.dist(u, v); adj[a].append((b, l)); adj[b].append((a, l)); pos[a] = u; pos[b] = v
    ends = {n for r in F for n in (r['nodes'][0], r['nodes'][-1]) if n in gn and len({m for m, _ in adj[n]}) == 1}; dist = {n: 0.0 for n in ends}; pq = [(0.0, n) for n in ends]
    while pq:
        d, n = heapq.heappop(pq)
        if d > dist.get(n, 1e9): continue
        for m, l in adj[n]:
            if d + l < dist.get(m, 1e9): dist[m] = d + l; heapq.heappush(pq, (d + l, m))
    def samples(L):
        P, H = [], []
        for r in L:
            cum = np.r_[0, np.cumsum(np.hypot(*np.diff(r['p'], axis=0).T))]; dn = [dist.get(n, 999) for n in r['nodes']]; r['hs'] = [fly_h(d) for d in dn]
            for t in np.arange(0, cum[-1] + .01, 3.0):
                i = min(np.searchsorted(cum, t, side='right') - 1, len(cum) - 2); l = cum[i + 1] - cum[i]; f = (t - cum[i]) / max(l, 1e-6); P.append(r['p'][i] + f * (r['p'][i + 1] - r['p'][i])); H.append(fly_h(min(dn[i] + f * l, dn[i + 1] + (1 - f) * l)))
        return np.array(P), np.array(H)
    # beside its foot the west ramp at Kalshi is cut back, so that a car on the carriageway next to it passes the parapet
    side = next((r['line'].intersection(box(594.5, -1700, 720, -1600)).buffer(1.75, cap_style=2) for r in R if r['id'] == 653329414), None)
    out = []; done = Polygon()
    for L, w in [([r for r in F if r['id'] in FLY_MAIN], 4.35)] + [([r], 3.7) for r in F if r['id'] not in FLY_MAIN | FLY_EAST] + [([r for r in F if r['id'] in FLY_EAST], 4.35)]:
        P, H = samples(L); t = cKDTree(P); hf = (lambda t, H: lambda p: (lambda d, i: ((1 / (d + .3) ** 2) * H[i]).sum(1) / (1 / (d + .3) ** 2).sum(1))(*t.query(p, k=4)))(t, H)
        poly = unary_union([r['line'].buffer(w, cap_style=2, quad_segs=6) for r in L]).buffer(1.6, quad_segs=5).buffer(-1.6, quad_segs=5).simplify(.05).difference(done)
        if side is not None: poly = poly.difference(side)
        poly = max(poly_list(poly, 1), key=lambda q: q.area); done = done.union(poly); low = [Point(p).buffer(w + .5) for p, h in zip(P, H) if .3 < h < 4.7]; foot = [Point(p).buffer(w + 1.5) for p, h in zip(P, H) if h <= .3]  # where the ramp meets the road there is road, not median
        out.append(dict(poly=poly, hf=hf, lines=L, low=unary_union(low).difference(unary_union(foot)).intersection(poly.buffer(.5))))
    return out, [tuple(int(v) for v in pos[n]) for n in ends]

# Corner lots of E-Block are not empty: OpenStreetMap has holes there, and houses that stood in a widened street were dropped. Small shops and houses go in, one row deep.
EMPTY = [(654, -1668, 8), (828, -1781, 9), (576, -1728, 66), (483, -1639, 9), (328, -1587, 9), (405, -2045, 30), (742, -1816, 5), (365, -1779, 62), (736, -1902, 16), (597, -1933, 13), (734, -2173, 14), (682, -2319, 15)]  # x, z, radius: jobs, bazaars, the college, hand-made places
def infill(R, arr, taken):
    tree = STRtree(arr); no = unary_union([Point(x, z).buffer(r) for x, z, r in EMPTY] + taken); road = unary_union([r['line'].buffer(r['w'] / 2 + max(r.get('side', 0), .5) + .1) for r in R if r['k'] not in ('path', 'footway', 'steps') and r['line'].intersects(box(100, -2600, 880, -1580))]); shapely.prepare(no); shapely.prepare(road); out, lv, ty = [], [], []; rnd = np.random.RandomState(12)
    for r in sorted((r for r in R if r['id'] in WIDE and r['w'] >= 5.4), key=lambda r: r['id']):
        L = r['line'].length
        for sg in (1, -1):
            s = 1.0
            while s < L - 5:
                m = r['line'].interpolate(min(L - .1, s + 3)); hit = False
                if 135 < m.x < 745 and -2540 < m.y < -1640:
                    for w, dp in ((rnd.uniform(8, 12), rnd.uniform(8, 11)), (rnd.uniform(6, 8), rnd.uniform(6, 9)), (4.6, 5.0)):
                        if s + w > L - .5: continue
                        a, b = (np.array(r['line'].interpolate(q).coords[0]) for q in (s, s + w)); d = (b - a) / (np.hypot(*(b - a)) + 1e-9); n = np.array([-d[1], d[0]]) * sg; o = r['w'] / 2 + max(r.get('side', 0), .6) + .25; q = Polygon([a + n * o, b + n * o, b + n * (o + dp), a + n * (o + dp)])
                        if no.intersects(q) or road.intersects(q) or len(tree.query(q.buffer(-.02), predicate='intersects')) or any(q.intersects(k) for k in out): continue
                        h = rnd.random(); big = w > 7.9; out.append(shapely.geometry.polygon.orient(q, 1.0)); lv.append(int((1 if h < .55 else 2) if not big else (1 if h < .3 else 2 if h < .5 else 3 if h < .65 else rnd.randint(4, 7)))); ty.append('house' if lv[-1] < 4 else 'res'); s += w + (.15 if rnd.random() < .8 else 1.6); hit = True; break
                if not hit: s += 1.0
    return out, lv, ty

# Main roads where a row of small shops stands right behind the footpath (Street View, docs/streetview/shots rokeya-avenue_*): name, x and z from, to
ROWS = [('Rokeya', -600, -2500, 1300, 2100), ('Kalshi', -380, -1800, 915, -1450), ('Kalsi', -230, -1800, 940, -1450), ('Mirpur 10 Road', -1570, 190, -520, 930), ('Main Road', -570, -30, -10, 240), ('Mirpur Road -13', 40, -45, 610, 80), ('Darus Salam', -1730, 900, -1480, 1500)]
def infill_main(R, arr, taken):
    """Shops of one or two floors, now and then a taller house, in the bare ground between the footpath of a main road and the buildings set back from it. tools/map/keepout.json (keepout.mjs) says where landmarks, stations, jobs and tea stalls stand."""
    K = json.load(open(os.path.join(HERE, 'keepout.json'))); no = [Point(x, z).buffer(r + .3, quad_segs=2) for x, z, r in K['spots']] + [Polygon([(x - nz * h, z + nx * h), (x + nz * h, z - nx * h), (x + nz * h + nx * 24, z - nx * h + nz * 24), (x - nz * h + nx * 24, z + nx * h + nz * 24)]) for x, z, h, nx, nz in K['fronts']] + taken
    nt = STRtree(no); tree = STRtree(arr); roads = [r['line'].buffer(r['w'] / 2 + max(r.get('side', 0), SIDEW.get(r['k'], .5)) + .3) for r in R if r['k'] not in ('path', 'footway', 'steps') and not r['fly']] + [r['line'].buffer(r['w'] / 2 + 3) for r in R if r['fly']]; rt = STRtree(roads); rnd = np.random.RandomState(41); out, lv, ty = [], [], []; ot = None
    free = lambda q: not len(nt.query(q, predicate='intersects')) and not len(rt.query(q, predicate='intersects')) and not len(tree.query(q.buffer(-.02), predicate='intersects')) and not any(q.intersects(k) for k in out[-40:]) and (ot is None or not len(ot.query(q, predicate='intersects')))
    for r in sorted((r for r in R if not r['fly'] and r['k'] in SIDEW and any(n in r['name'] and box(a, b, c, d).intersects(r['line']) for n, a, b, c, d in ROWS)), key=lambda r: r['id']):
        L = r['line'].length; Z = [box(a, b, c, d) for n, a, b, c, d in ROWS if n in r['name']]; ot = STRtree(out) if out else None
        for sg in (1, -1):
            s, run, stop = 1.0, 0., rnd.uniform(30, 60)
            while s < L - 6.5:
                m = r['line'].interpolate(s + 3); hit = False
                if any(z.contains(m) for z in Z):
                    for w, dp in ((rnd.choice([9.6, 12.8]), rnd.uniform(7, 9.5)), (rnd.choice([6.4, 9.6]), rnd.uniform(6, 8)), (6.4, 5.0)):
                        if s + w > L - .5: continue
                        a, b = (np.array(r['line'].interpolate(q).coords[0]) for q in (s, s + w)); d = (b - a) / (np.hypot(*(b - a)) + 1e-9); n = np.array([-d[1], d[0]]) * sg; o = r['w'] / 2 + SIDEW[r['k']] + .45 + rnd.uniform(0, .35); q = Polygon([a + n * o, b + n * o, b + n * (o + dp), a + n * (o + dp)])
                        if not free(q): continue
                        h = rnd.random(); f = 1 if h < .56 else 2 if h < .86 or w < 9 or dp < 7 else rnd.randint(3, 6); out.append(shapely.geometry.polygon.orient(q, 1.0)); lv.append(int(f)); ty.append('comm'); s += w + (.12 if rnd.random() < .85 else 1.4); run += w; hit = True; break
                if not hit: s += 1.; run = 0. if rnd.random() < .1 else run
                elif run > stop: s += rnd.uniform(3.2, 7); run, stop = 0., rnd.uniform(30, 60)
    return out, lv, ty
def tidy_main(R, arr, lv, ty):
    """Tin shacks and bare shells right at the main roads of ROWS become shops of one or two floors and flats: nothing of the kind stands there in the pictures."""
    near = [r['line'].intersection(box(a, b, c, d)).buffer(r['w'] / 2 + SIDEW[r['k']] + 6) for r in R if not r['fly'] and r['k'] in SIDEW for n, a, b, c, d in ROWS if n in r['name']]; hit = np.unique(STRtree(arr).query([g for g in near if not g.is_empty], predicate='intersects')[1]); rnd = np.random.RandomState(7); T = TYPES.index; k = 0
    for b in hit:
        if ty[b] in (T('slum'), T('shed')) and shapely.area(arr[b]) > 12: ty[b] = T('comm'); lv[b] = 1 if rnd.random() < .6 else 2; k += 1
        elif ty[b] == T('site') and rnd.random() < .7: ty[b] = T('res'); lv[b] = max(int(lv[b]), rnd.randint(4, 8)); k += 1
    log('shacks and shells at the main roads made into shops and flats', k)

# Corrections after the last look at the street pictures. They come after the houses are placed, and the road pieces keep their place in the list, so that nothing else in the city changes and edge numbers stay.
FIX = dict(shut=(284356796, 2880985749), street=(9000101, 3448205690, 337772685, 626.0, 7.0, 1.4), middle=(337767939, 3448194497, 9000102, 7.0, 1.4), extra=(9000103, 9000104, 9000105),
           corner=[[(1880, 959), (1878.4, 953), (1875.5, 947), (1871.5, 941), (1866, 936.5), (1856, 931), (1880, 936), (1884, 950)]], round=[(33784192, 677364030, 1801, 917, 4.0)], filled=(650559290, 650559291, -336), planted=((566490697,), (1136215453, 1070305234), 566, 1120))
PARKSIDE = {*PARK, *FIX['extra'], FIX['shut'][0]}
def between(R, a, b, step=3.0, reach=25):
    """The ground between the centre lines of two carriageways."""
    W = {r['id']: r for r in R}; o = shapely.MultiLineString([W[i]['line'] for i in b]); out = []
    for i in a:
        l, last = W[i]['line'], None
        for s in np.append(np.arange(0, l.length, step), l.length):
            p = l.interpolate(s); q = shapely.ops.nearest_points(o, p)[0]; g = p.distance(q)
            if 3 < g < reach and last and q.distance(last[1]) < step * 2.5: k = Polygon([last[0], p, q, last[1]]); out.append(k if k.is_valid else k.convex_hull)
            last = (p, q) if 3 < g < reach else None
    return unary_union(out).buffer(.05)
def corrections(R, arr):
    """The park at Road 33: the way through it lies in line with the middle road, not 26 m west of it; the middle road from Road 33 to Road 5 is 7 m wide with footpaths, its houses are cut back. Two rounded corners at Mirpur 14, Milk Vita Road without a median from the avenue to the first crossing, one planted median on Syed Mahbub Morshed Avenue."""
    at = lambda i: next(k for k, r in enumerate(R) if r['id'] == i); R = list(R); arr = arr.copy()
    def part(r, p, n, **kw): p = np.asarray(p, float); return dict(r, p=p, nodes=list(n), line=LineString(p), **kw)
    i, v = FIX['shut']; k = at(i); r = R[k]; assert r['nodes'][-1] == v; R[k] = part(r, r['p'][:-1], r['nodes'][:-1]); j = next(i for i, q in enumerate(R) if q['id'] in PARK and v in q['nodes']); q = R[j]; s = q['nodes'].index(v); R[j:j + 1] = [part(q, q['p'][:s + 1], q['nodes'][:s + 1]), dict(part(q, q['p'][s:], q['nodes'][s:]), id=FIX['extra'][2])]  # Road 33 stays in two pieces there: the numbers of the edges behind it do not move
    k = at(i); n, v, road, x, w, side = FIX['street']; q = R[at(road)]; P = np.asarray(q['p']); s = next(m for m in range(len(P) - 1) if (P[m, 0] - x) * (P[m + 1, 0] - x) <= 0); c = P[s] + (P[s + 1] - P[s]) * (x - P[s, 0]) / (P[s + 1, 0] - P[s, 0]); new = -n
    m = R[at(FIX['middle'][0])]; a = np.asarray(m['p'])[m['nodes'].index(v)]; e = FIX['extra']
    R.insert(k + 1, dict(part(r, [a, c], [v, new]), id=n, w=w, side=side, name='', bn=''))
    j = at(road); R[j:j + 1] = [part(q, [*P[:s + 1], c], [*q['nodes'][:s + 1], new]), dict(part(q, P[s + 1:], q['nodes'][s + 1:]), id=e[1])]; R.append(dict(part(q, [c, P[s + 1]], [new, q['nodes'][s + 1]]), id=e[0]))
    i, v, n, w, side = FIX['middle']; k = at(i); r = R[k]; s = r['nodes'].index(v); north = dict(part(r, r['p'][:s + 1], r['nodes'][:s + 1]), id=n, w=w, side=side); R[k:k + 1] = [north, part(r, r['p'][s:], r['nodes'][s:])]
    room = north['line'].buffer(w / 2 + side + .08, cap_style=2); cut = []
    for b in STRtree(arr).query(room, predicate='intersects'):
        g = max(poly_list(arr[b].difference(room).buffer(-.35).buffer(.35, join_style=2), 1), key=lambda k: k.area); g = shapely.simplify(Polygon(g.exterior), .18); g = shapely.geometry.polygon.orient(g, 1.0); d = arr[b].centroid.distance(g.centroid)
        if g.area > .5 * arr[b].area and d < 1.6: cut.append((round(d, 2), round(g.area / arr[b].area, 2))); arr[b] = g
        else: log('house at the middle road NOT cut', [round(t, 1) for t in arr[b].centroid.coords[0]], round(d, 2), round(g.area / arr[b].area, 2))
    W = {r['id']: r for r in R}; surf = lambda r: r['line'].buffer(r['w'] / 2, quad_segs=4); main = [Polygon(p) for p in FIX['corner']]; main = [q for g in main for q in poly_list(g.difference(unary_union([arr[b] for b in STRtree(arr).query(g.buffer(2), predicate='intersects')]).buffer(1.6)).buffer(-.4).buffer(.4), 2)]; lane, walk = [], [q.buffer(2) for q in main]
    for a, b, x, z, t in FIX['round']: U = unary_union([surf(W[a]), surf(W[b])]); g = poly_list(U.buffer(t).buffer(-t).difference(U.buffer(.01)).intersection(Point(x, z).buffer(17)), .3); lane += [q.buffer(.05) for q in g]; walk += [q.buffer(2) for q in g]
    a, b, x0 = FIX['filled']; main += poly_list(between(R, (a,), (b,), reach=12).intersection(box(x0, -1010, x0 + 200, -900)), 1); a, b, x0, x1 = FIX['planted']; mid = between(R, a, b).intersection(box(x0, -9999, x1, 9999)); cross = unary_union([surf(r).buffer(1.5) for r in R if r['id'] not in (*a, *b) and not r['fly'] and r['k'] not in ('path', 'footway', 'steps') and r['line'].intersects(mid)]); mid = poly_list(mid.difference(unary_union([surf(W[i]) for i in (*a, *b)] + [cross])).buffer(-.6).buffer(.6), 12)
    for g in (*main, *lane, *mid):
        for b in STRtree(arr).query(g, predicate='intersects'):
            if arr[b].intersection(g).area > .3: log('house in the way of a correction', [round(t, 1) for t in arr[b].centroid.coords[0]], round(arr[b].intersection(g).area, 1), 'of', round(arr[b].area, 1))
    log('corrections: houses cut back', cut, 'rounded corners', [round(q.area, 1) for q in lane], 'median', round(sum(q.area for q in mid)), 'm2'); return R, arr, main, lane, walk, mid

def init(g): G.update(g)

def simp(g, t): return g.simplify(t, preserve_topology=True)

# ------------------------------------------------------------------ main
# ways whose lines and widths are set by hand (medians.py, Kalshi, Road 2 and round it, the park); the seams to the other parts of the map
TUNED = {*medians.AVE, *medians.AVE_W, *[i for Q in medians.PAIRS for i in (*Q['a'], *Q['b'], *Q['w'])], *[i for s in medians.SPLIT for i in (s[0], s[2])], *KAL['north'], KAL['south'], KAL['west'], *WIDE, *PARK, *EAST['beside'][0], *EAST['open'], ISLE[0]}; SEAM = unary_union([LineString([(EAST['x0'], -9999), (EAST['x0'], 9999)]), LineString([(-9999, 3500), (9999, 3500)])])
# Set by hand, but thinner than the street: one direction, strip in the middle. Begum Rokeya Avenue (columns of the metro in the strip), Mirpur 10 to 14, Mazar Road, 60 Feet Road
LOOSE = {**{i: (9.6, 2 * medians.BESIDE, medians.METRO) for i in medians.AVE}, **{i: (10.0, 2.4, None) for i in (677364481, 19978190, 344957948, 344958165, medians.W13, medians.W13B)}, **{i: (8.8, 1.6, None) for i in (medians.MAZ, medians.MAZB, 24448074, 24402705)}, **{i: (8.8, 2.0, None) for i in medians.PAIRS[6]['a'] + medians.PAIRS[6]['b']}}
# 60 Feet Road: least width of one direction, the houses give way (it came out thinner than before where one house stands close)
LEAST = {372968130: 10.4, 33762830: 9.6, **{i: 7.2 for i in medians.PAIRS[6]['a'] + medians.PAIRS[6]['b']}, 967449476: 8.3, 1108271151: 7.6}
def main():
    only = None; jobs = 4
    for i, a in enumerate(sys.argv):
        if a == '--only': only = [int(v) for v in sys.argv[i + 1].split(',')]
        if a == '--jobs': jobs = int(sys.argv[i + 1])
    lines, areas, nodes = load('lines.json.gz'), load('areas.json.gz'), load('nodes.json.gz'); shut = closed(lines, areas); R = east(roads(lines), shut); log(len(R), 'road ways')
    B, tags = buildings(); inn = shapely.intersects(shut, shapely.centroid(np.array(B, dtype=object))); B = [b for b, i in zip(B, inn) if not i]; tags = [t for t, i in zip(tags, inn) if not i]; log(len(B), 'buildings, left out in the closed ground', int(inn.sum())); kalshi(R); medians.spread(R, log); roomy.roomy(R, B, log, tuned=TUNED, edge=SEAM, loose=LOOSE); mid = medians.strips(R); shapely.prepare(mid)
    out_ = [shapely.contains_xy(mid, *shapely.get_coordinates(shapely.centroid(b))[0]) or any(b.contains(Point(x, z)) for x, z in DROP) for b in B]; B = [b for b, o in zip(B, out_) if not o]; tags = [t for t, o in zip(tags, out_) if not o]; log('houses between the carriageways left out', sum(out_)); BB = np.array(B, dtype=object); centre(R, BB); fit_widths(R, BB); [r.update(w=max(r['w'], LEAST[r['id']])) for r in R if r['id'] in LEAST]; log('road widths fitted')
    # surfaces
    surf = lambda r, e=0: r['line'].buffer(r['w'] / 2 + e, cap_style=1, quad_segs=4)
    ground = [r for r in R if not r['fly']]; main_ = [surf(r) for r in ground if r['k'] in SIDEW]; lane = [surf(r) for r in ground if r['k'] in ('unclassified', 'residential', 'living_street', 'service', 'pedestrian', 'track')]
    twin = [surf(r) for r in ground if r.get('gap', 99) < 40]; Wp = {r['id']: r for r in ground if r['id'] in PARK}; pa, pb = (np.asarray(Wp[i]['p']) for i in PARK); cutp = lambda p: np.array(shapely.get_coordinates(LineString(p[np.argsort(p[:, 0])]).intersection(box(PARK_X[0], -9999, PARK_X[1], 9999)))); park = Polygon(np.r_[cutp(pa), cutp(pb)[::-1]])
    walk = [surf(r, SIDEW[r['k']]) for r in ground if r['k'] in SIDEW] + [surf(r, r['side']).difference(park) if r['id'] in PARK else surf(r, r['side']) for r in ground if r.get('side', 0) > .7]; path = [surf(r) for r in ground if r['k'] in ('path', 'footway', 'steps')]
    mid = poly_list(medians.strips(R).difference(unary_union(main_ + lane)), 1.5); log('medians of the main roads', round(sum(g.area for g in mid)), 'm2')
    decks, _ = fly_model(R); low = unary_union([d['low'] for d in decks]);  main_ = [g if g.disjoint(low) else g.difference(low) for g in main_]; walk = [g if g.disjoint(low) else g.difference(low) for g in walk]
    # areas
    A = dict(water=[], grass=[], pitch=[], dirt=[]); free = shut.difference(unary_union([r['line'].buffer(r['w'] / 2 + SIDEW.get(r['k'], .5) + 1.4) for r in R if r['line'].intersects(box(EAST['x0'] - 80, Z0, X1 + 200, Z1))])).intersection(box(EAST['x0'], Z0, X1, Z1)); shutp = [simp(g, .5) for g in poly_list(free.buffer(-1).buffer(1, join_style=2), 300)]; A['grass'] += shutp; log('closed ground', len(shutp), 'pieces', round(sum(g.area for g in shutp) / 1e4, 1), 'ha')
    def ring(e): p = xz(e['geometry']); return shapely.make_valid(Polygon(p)) if len(p) > 3 and np.allclose(p[0], p[-1]) else None
    def rel(e):
        o = [LineString(xz(m['geometry'])) for m in e.get('members', []) if m.get('type') == 'way' and m.get('role') != 'inner' and len(m.get('geometry') or []) > 1]; i = [LineString(xz(m['geometry'])) for m in e.get('members', []) if m.get('type') == 'way' and m.get('role') == 'inner' and len(m.get('geometry') or []) > 1]
        f = lambda s: unary_union(list(shapely.get_parts(shapely.polygonize(s)))) if s else Polygon(); return f(o).difference(f(i))
    for e in areas:
        t = e.get('tags', {}); k = 'water' if t.get('natural') in ('water', 'wetland') or t.get('water') or t.get('waterway') == 'riverbank' else 'pitch' if t.get('leisure') in ('pitch', 'stadium', 'track') else 'grass' if t.get('leisure') in ('park', 'garden', 'playground', 'golf_course', 'nature_reserve') or t.get('landuse') in ('grass', 'forest', 'meadow', 'farmland', 'recreation_ground', 'village_green', 'cemetery', 'orchard', 'plant_nursery') or t.get('natural') in ('wood', 'grassland', 'scrub') or t.get('tourism') == 'zoo' else 'dirt' if t.get('landuse') in ('construction', 'brownfield', 'greenfield', 'landfill') or t.get('natural') in ('sand', 'bare_rock') else None
        if not k:
            if t.get('waterway') in ('canal', 'river', 'stream', 'drain') and e.get('geometry'):
                l = LineString(xz(e['geometry'])) if len(e['geometry']) > 1 else None
                if l is not None and l.intersects(BOX): A['water'].append(l.buffer({'river': 14, 'canal': 5}.get(t['waterway'], 1.6)))
            continue
        try: g = ring(e) if e['type'] == 'way' else rel(e)
        except Exception as x: log('area skipped', e['id'], x); continue
        if g is not None and not g.is_empty and g.intersects(BOX): A[k].append(simp(g, .4))
    W = {r['id']: r for r in ground}; A['dirt'].append(park); A['grass'].append(medians.yards(R)); A['grass'] = [g if g.disjoint(park) else shapely.make_valid(g).difference(park) for g in A['grass']]
    r = W[ISLE[0]]; l = r['line'].intersection(box(ISLE[1], -9999, ISLE[2], 9999)); cross = unary_union([q['line'].buffer(q['w'] / 2 + 2.6) for q in ground if q is not r and q['id'] != 1044726326 and q['k'] not in ('path', 'footway', 'steps') and q['line'].intersects(l)]); isle = unary_union([g for g in poly_list(l.difference(cross).buffer(ISLE[3], quad_segs=6), 12)]); log('middle strip of Road 2', round(isle.area), 'm2')
    log({k: len(v) for k, v in A.items()})
    # cut buildings out of the roads
    allr = main_ + lane + path; big = np.array(main_ + walk, dtype=object); arr = np.array(B, dtype=object); hard = np.array(main_ + lane + [surf(r, r['side']) for r in ground if r.get('side')] + mid, dtype=object); ht = STRtree(hard); bi, ri = ht.query(arr, predicate='intersects'); by = {}
    for b, r in zip(bi, ri): by.setdefault(b, []).append(r)
    keep = np.ones(len(B), bool); cut = 0
    pass_ = np.array([surf(r, min(FREE, SIDEW[r['k']])) for r in ground if r['k'] in SIDEW], dtype=object); pt = STRtree(pass_); byw = {}; trim = 0  # main roads: room to walk past every house, unless that would cost it a quarter of its ground
    for b, r in zip(*pt.query(arr, predicate='intersects')): byw.setdefault(b, []).append(r); by.setdefault(b, [])
    for b, rs in by.items():
        g = arr[b].difference(unary_union(list(hard[rs])).buffer(.12)) if rs else arr[b]
        if b in byw:
            h = g.difference(unary_union(list(pass_[byw[b]])))
            if max((k.area for k in poly_list(h, 6)), default=0) > .75 * g.area: trim += h.area < g.area - .1; g = h
        q = poly_list(g, 6)
        if not q or max(k.area for k in q) < .42 * arr[b].area: keep[b] = False; continue
        k = max(q, key=lambda k: k.area).buffer(-.35).buffer(.35, join_style=2); k = poly_list(k, 6)
        if not k: keep[b] = False; continue
        arr[b] = Polygon(max(k, key=lambda k: k.area).exterior); cut += 1
    log('roads cut', cut, 'set back from the footpath', trim, 'buildings, removed', int((~keep).sum())); arr = arr[keep]; tags = [t for t, k in zip(tags, keep) if k]
    arr = shapely.simplify(arr, .18, preserve_topology=True); arr = np.array([shapely.geometry.polygon.orient(g, 1.0) for g in arr], dtype=object); nf = len(arr); fb, fl, ft = infill(R, arr, [park]); arr = np.r_[arr, np.array(fb, dtype=object)]; tags += [{}] * len(fb); log('empty lots of E-Block filled with', len(fb)); mb, ml, mt = infill_main(R, arr, [park, *A['water'], *mid]) if '--norows' not in sys.argv else ([], [], []); fb += mb; fl += ml; ft += mt; arr = np.r_[arr, np.array(mb, dtype=object)]; tags += [{}] * len(mb); log('shops along the main roads', len(mb)); lv, ty, db, dm = classify(arr, tags, R); lv[nf:] = fl; ty[nf:] = [TYPES.index(t) for t in ft]; tidy_main(R, arr[:nf], lv, ty) if '--norows' not in sys.argv else None; log('levels', np.bincount(lv)[:16], 'types', dict(zip(TYPES, np.bincount(ty, minlength=len(TYPES)))))
    R, arr, fm, fl_, fw, mid2 = corrections(R, arr); ground = [r for r in R if not r['fly']]; lane = [surf(r).difference(park) if r['id'] == FIX['shut'][0] else surf(r) for r in ground if r['k'] in ('unclassified', 'residential', 'living_street', 'service', 'pedestrian', 'track')] + fl_; main_ = main_ + fm; mid = mid + mid2
    walk = [surf(r, SIDEW[r['k']]) for r in ground if r['k'] in SIDEW] + [surf(r, r['side']).difference(park) if r['id'] in PARKSIDE else surf(r, r['side']) for r in ground if r.get('side', 0) > .7] + fw; walk = [g if g.disjoint(low) else g.difference(low) for g in walk]; big = np.array(main_ + walk, dtype=object)
    role, own, ln = wall_roles(arr, np.array(main_ + lane, dtype=object), big); log('wall roles', np.bincount(role))
    # ground
    fly = [r['line'] for r in R if r['fly']]; g = dict(low=[low, isle, *mid], main=main_, lane=lane, twin=twin, walk=walk, path=path, fly=fly, **A); init({k: (STRtree(v), v) for k, v in g.items()})
    cs = [(cx, cz) for cz in range(math.floor(Z0 / CH), math.ceil(Z1 / CH)) for cx in range(math.floor(X0 / CH), math.ceil(X1 / CH))]
    if only: cs = [c for c in cs if only[0] <= c[0] <= only[2] and only[1] <= c[1] <= only[3]]
    if jobs > 1:
        from multiprocessing import Pool
        with Pool(jobs, init_worker, (g,)) as p: res = dict(p.imap_unordered(ground_chunk, cs, chunksize=6))
    else: res = dict(ground_chunk(c) for c in cs)
    log('ground', len(res), 'chunks', sum(len(v) for v in res.values()), 'pieces', sum(shapely.get_num_coordinates(q) for v in res.values() for _, q in v), 'points')
    import pickle; pickle.dump(dict(R=R, arr=arr, lv=lv, ty=ty, role=role, own=own, db=db, dm=dm, res=res, cs=cs, shut=shutp), open(os.path.join(ROOT, 'data', 'stage1.pkl'), 'wb')); log('saved stage1')

def init_worker(g): init({k: (STRtree(v), v) for k, v in g.items()})
if __name__ == '__main__': main()
