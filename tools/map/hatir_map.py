"""Hatirjheel in the finished map: the middle of the lake that lay beyond the edge, the ring road all the way round, raised bridges, a belt of lawn and trees and a promenade along the water.
    python tools/map/hatir_map.py [dhaka.dhk]      after join_map.py, before add_places.py; a second run changes nothing
Reads the OpenStreetMap extracts of data/osm (map data (c) OpenStreetMap contributors, ODbL). Writes the map and src/world/hatir_data.js: shore, steps, lamps, benches, bridges, jetties for src/world/hatir.js. x z in metres as in docs/DESIGN.md."""
import json, math, os, struct, sys, glob, gzip, numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union, substring
from shapely.strtree import STRtree
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..'); sys.path[:0] = [HERE, os.path.join(ROOT, 'tools')]
import build_map as BM
from build_map import ground_chunk, init_worker, poly_list, wall_roles, SIDEW, KIND, GK, log, xz
from dhk import write_dhk
F = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'assets', 'map', 'dhaka.dhk'); CH = 256
NEW = [(x, z) for z in (18, 19, 20) for x in (15, 16, 17)]; CELL = box(3840, 4608, 4608, 5376)  # exactly one part of the cut map (split_map.mjs)
LAKES = (315929350, 7390108, 223058901); RING = {222970768, 315929356, 409568849, 473523953}  # ways left out so far because they led to the edge
h01 = lambda x, z, k=0: (math.sin(x * 12.9898 + z * 78.233 + k * 37.719) * 43758.5453) % 1
raw = open(F, 'rb').read(); n = struct.unpack('<I', raw[4:8])[0]; H = json.loads(raw[8:8 + n]); T = dict(f32='f4', u32='u4', i16='i2', u8='u1', i8='i1', u16='u2')
A = {k: np.frombuffer(raw, T[a['t']], a['n'], 8 + n + a['o']).copy() for k, a in H['arrays'].items()}; meta = {k: v for k, v in H.items() if k != 'arrays'}
if meta.get('hatir'): print('already there'); sys.exit()
meta['hatir'] = 1; WATER, ROAD, LANE, WALK, MEDIAN, GRASS, LOT = (GK.index(k) for k in ('water', 'road', 'lane', 'walk', 'median', 'grass', 'lot'))
at = lambda cx, cz: (cz - meta['cz0']) * meta['nx'] + cx - meta['cx0']; slot = lambda cx, cz: int(A['cMap'][at(cx, cz)]) if 0 <= cx - meta['cx0'] < meta['nx'] and 0 <= cz - meta['cz0'] < meta['nz'] else -1
SQB = lambda c: box(c[0] * CH, c[1] * CH, c[0] * CH + CH, c[1] * CH + CH)
assert all(slot(*c) < 0 for c in NEW), 'the squares are taken'
def osm(kind):
    seen, out = set(), []
    for r in ('dhaka', 'kuril'):
        for f in sorted(glob.glob(os.path.join(ROOT, 'data', 'osm', r, kind))):
            for e in json.load(gzip.open(f, 'rt', encoding='utf8'))['elements']:
                if (e['type'], e['id']) not in seen: seen.add((e['type'], e['id'])); out.append(e)
    return out
lines, areas = osm('lines.json.gz'), osm('areas.json.gz')
def ring_of(e):
    if e['type'] == 'way': return shapely.make_valid(Polygon(xz(e['geometry'])))
    g = lambda role: [LineString(xz(m['geometry'])) for m in e['members'] if m.get('type') == 'way' and (m.get('role') == 'inner') == role and len(m.get('geometry') or []) > 1]
    f = lambda s: unary_union(list(shapely.get_parts(shapely.polygonize([unary_union(s)])))) if s else Polygon()
    return f(g(False)).difference(f(g(True)))
AR = {e['id']: e for e in areas}; LAKE = unary_union([ring_of(AR[i]).buffer(0) for i in LAKES if i in AR]).simplify(.4); shapely.prepare(LAKE); log('lake', round(LAKE.area / 1e4, 1), 'ha')

# ---------------------------------------------------------------- roads
N = [tuple(p) for p in A['nXZ'].reshape(-1, 2).astype(float)]; eo = np.r_[0, np.cumsum(A['eN'].astype(int))]; EX = A['eXZ'].reshape(-1, 2).astype(float)
E = [dict(a=int(A['eA'][e]), b=int(A['eB'][e]), k=int(A['eK'][e]), f=int(A['eF'][e]), w=A['eW'][e] / 10, n=int(A['eName'][e]), p=EX[eo[e]:eo[e + 1]], h=A['eH'][eo[e]:eo[e + 1]].astype(float)) for e in range(len(A['eN']))]
edge = lambda p: (abs(p[0] - 3840) < .6 and 4607 < p[1] < 5380) or (abs(p[1] - 4608) < .6 and 3840 < p[0] < 4610)
dead = [i for i, e in enumerate(E) if e['f'] & 8 and edge(N[e['a']]) and edge(N[e['b']]) and math.dist(N[e['a']], N[e['b']]) > 1]; log('turns at the old edge that go', dead)
BM.BOX = box(3400, 4600, 4620, 5760); R = BM.roads([e for e in lines if e.get('geometry')]); [r.update(w=max(r['w'], 9.0)) for r in R if r['k'] == 'secondary' and r['one'] and not r['link'] and not r['round']]; FOOT = ('path', 'footway', 'steps', 'pedestrian')
# the third arched bridge (Modhubag) is not in the extract: its ends are
c0, c1 = np.array([4037., 5049.5]), np.array([4250., 5166.]); u_ = (c1 - c0) / math.dist(c0, c1); n_ = np.array([u_[1], -u_[0]])
def road(i, p, k='secondary', w=7.2): p = np.array(p, float); return dict(id=i, k=k, link=False, one=True, w=w, p=p, line=LineString(p), name='Modhubag Bridge', bn='মধুবাগ সেতু', round=False)
R += [road(1, [(4035, 5053), c1 - n_ * 3.5, (4264, 5193)]), road(2, [(4267, 5120), (4264, 5146), c1 + n_ * 3.5, (4038, 5046)]), road(3, [(4267, 5120), (4269, 5160), (4264, 5193)])]
have = STRtree([LineString(e['p']) for e in E]); new = []; feet = []
for r in R:
    dom = CELL.union(box(3300, 5100, 3841, 5760)) if r['id'] in RING else CELL; g = r['line'].intersection(dom); g = shapely.line_merge(g) if g.geom_type == 'MultiLineString' else g
    for l in getattr(g, 'geoms', [g]):
        if l.geom_type != 'LineString' or l.length < 3: continue
        if r['k'] in FOOT: feet.append(l.buffer(1.4)); continue
        p = shapely.get_coordinates(l)
        if r['line'].project(Point(*p[0])) > r['line'].project(Point(*p[-1])): p = p[::-1]
        if r['id'] in RING:  # only what the map has not got
            l = LineString(p); s = np.arange(0, l.length, 2.); m = np.array([have.query_nearest(l.interpolate(v), return_distance=True)[1][0] > 6 for v in s]); k = np.where(m)[0]
            if not len(k): continue
            l = substring(l, max(0, s[k[0]] - 4), min(l.length, s[k[-1]] + 2)); p = shapely.get_coordinates(l)
        new.append(dict(r, p=p, line=LineString(p)))
# crossings get a corner of their own
for i, r in enumerate(new):
    for q in new[i + 1:]:
        for c in shapely.get_coordinates(r['line'].intersection(q['line'])):
            for g in (r, q):
                if min(math.dist(c, v) for v in g['p']) > .8:
                    s = g['line'].project(Point(*c)); d = [g['line'].project(Point(*v)) for v in g['p']]; j = int(np.searchsorted(d, s)); g['p'] = np.insert(g['p'], j, c, 0); g['line'] = LineString(g['p'])
# the second carriageway begins and ends in the first one where OpenStreetMap only lets it stop
nt = cKDTree(N)
for r in new:
    for end in (0, -1):
        p = r['p'][end]
        if r['k'] not in ('secondary', 'tertiary') or not r['one'] or nt.query(p)[0] < 9 or any(min(math.dist(p, v) for v in q['p']) < .9 for q in new if q is not r): continue
        d, q = min(((q['line'].distance(Point(*p)), i) for i, q in enumerate(new) if q is not r and q['one'] and q['k'] in ('secondary', 'tertiary')), default=(99, 0)); q = new[q]
        if d > 14: continue
        s = q['line'].project(Point(*p)) + (16 if end else -16); s = min(max(s, 0), q['line'].length); c = np.array(q['line'].interpolate(s).coords[0]); ds = [q['line'].project(Point(*v)) for v in q['p']]
        if min(math.dist(c, v) for v in q['p']) > .8: q['p'] = np.insert(q['p'], int(np.searchsorted(ds, s)), c, 0); q['line'] = LineString(q['p'])
        else: c = min(q['p'], key=lambda v: math.dist(c, v))
        r['p'] = np.vstack([r['p'], c] if end else [c, r['p']]); r['line'] = LineString(r['p']); log('joined', [round(float(v)) for v in p])
key = {}; use = {}
def node(p, end):
    d, j = nt.query(p)
    if end and d < (9 if not edge(p) else 3.5): return int(j)
    for (x, z), v in key.items():
        if math.hypot(x - p[0], z - p[1]) < .9: return v
    v = key[(float(p[0]), float(p[1]))] = len(N); N.append((float(p[0]), float(p[1]))); return v
for r in new:
    p = r['p']; last = len(p) - 1; r['v'] = []
    for i in range(len(p)):
        v = node(p[i], i in (0, last)); r['v'].append(v); use[v] = use.get(v, 0) + (2 if i in (0, last) or r['id'] in (1, 2) and min(math.dist(p[i], c1 - n_ * 3.5), math.dist(p[i], c1 + n_ * 3.5)) < .5 else 1)
names = {tuple(v): i for i, v in reversed(list(enumerate(meta['names'])))}; first = len(E); slots_ = list(dead)
def add(e):
    if slots_: E[slots_.pop()] = e
    else: E.append(e)
drv = []
for r in new:
    nm = (r['name'] or '', r['bn'] or '')
    if nm not in names: names[nm] = len(meta['names']); meta['names'].append(list(nm))
    i0 = 0; r['p'] = np.array([N[v] for v in r['v']]); r['line'] = LineString(r['p'])
    for i in range(1, len(r['p'])):
        if use[r['v'][i]] > 1 or i == len(r['p']) - 1:
            p = r['p'][i0:i + 1]
            if r['v'][i0] != r['v'][i] or len(p) > 2: add(dict(a=r['v'][i0], b=r['v'][i], k=KIND.index(r['k']), f=(1 if r['one'] else 0) | (4 if r['round'] else 0) | (8 if r['link'] else 0) | (16 if r['k'] in SIDEW else 0), w=r['w'], n=names[nm], p=p, h=np.zeros(len(p))))
            i0 = i
    drv.append(r)
assert not slots_, 'a turn was not replaced'; log('new road', sum(len(r['p']) for r in drv), 'corners,', round(sum(r['line'].length for r in drv)), 'm')

# ---------------------------------------------------------------- bridges: carriageway lines -> one deck; H metres in the middle, arches as shares of the length and height, col = colour of the night light
BR = [dict(n='rampura', L=[[(5491, 4190), (5458, 4286)]], H=2.95, cw=4.3, arch=[(.1, .33, 5), (.33, .67, 8.6), (.67, .9, 5)], col=0),
      dict(n='middle', L=[[(4442, 4254), (4571, 4398)], [(4576, 4395), (4447, 4249)]], H=3.1, cw=7.1, arch=[(.1, .33, 8), (.33, .67, 13), (.67, .9, 8)], col=1),
      dict(n='modhubag', L=[[tuple(c0 - n_ * 3.5), tuple(c1 - n_ * 3.5)], [tuple(c1 + n_ * 3.5), tuple(c0 + n_ * 3.5)]], H=3.3, cw=7.1, arch=[(.12, .36, 8.5), (.36, .64, 13), (.64, .88, 8.5)], col=2),
      dict(n='south', L=[[(3536, 5885), (3423, 5882)]], H=2.9, cw=4.4, arch=[], col=1), dict(n='plaza', L=[[(4687, 3838), (4739, 3813)]], H=.9, cw=4.2, arch=[], col=2), dict(n='badda', L=[[(4942, 3759), (5023, 3782)]], H=1.3, cw=4.2, arch=[], col=0)]
prof = lambda t, H: H * (.5 * math.sin(math.pi * t) ** 2 + .5 * math.sin(math.pi * t)) if 0 < t < 1 else 0.
dV, dI, base = [], [], len(A['dV']) // 3
for b in BR:
    ids = []
    for a, c in b['L']:
        m = sorted((math.dist(e['p'][0], a) + math.dist(e['p'][-1], c), i) for i, e in enumerate(E) if e['f'] & 1 and not e['f'] & 2 and math.dist(e['p'][0], a) < 9 and math.dist(e['p'][-1], c) < 9)
        assert m, ('no road for the bridge', b['n'], a); ids.append(m[0][1])
    P = [LineString(E[i]['p']) for i in ids]; k = max(8, round(P[0].length / 6)); s = np.linspace(0, 1, k + 1); C = np.array([P[0].interpolate(v, normalized=True).coords[0] for v in s])
    if len(P) > 1: C = (C + np.array([P[1].interpolate(1 - v, normalized=True).coords[0] for v in s])) / 2
    D = np.gradient(C, axis=0); D /= np.hypot(*D.T)[:, None]; Nn = np.c_[-D[:, 1], D[:, 0]]; hh = np.array([prof(v, b['H']) for v in s]); b.update(C=C, N=Nn, h=hh, len=LineString(C).length)
    for q, i in enumerate(ids):  # the carriageways follow the deck; 2 + 32 raised, 64: no box girder under them (decks.js), hatir.js builds the bridge
        l = P[q]; m = max(2, round(l.length / 8)); t = np.linspace(0, 1, m + 1); E[i]['p'] = np.array([l.interpolate(v, normalized=True).coords[0] for v in t]); E[i]['h'] = np.array([prof(v, b['H']) for v in t]); E[i]['f'] |= 98; E[i]['w'] = min(E[i]['w'], 6.6)
    for i in range(k + 1):
        for sg in (-1, 1): dV.append((C[i][0] + Nn[i][0] * b['cw'] * sg, hh[i] + .02, C[i][1] + Nn[i][1] * b['cw'] * sg))
        if i < k: o = base + i * 2; dI += [o, o + 1, o + 3, o, o + 3, o + 2]
    base += 2 * (k + 1); on = [i for i in range(k + 1) if hh[i] > .3]; b['poly'] = LineString(C).buffer(b['cw'] + 2.6, cap_style=2); b['high'] = LineString(C[on[0]:on[-1] + 1]).buffer(b['cw'] + 2.6, cap_style=2)
A['dV'] = np.r_[A['dV'], np.array(dV, 'f4').ravel()]; A['dI'] = np.r_[A['dI'], np.array(dI, 'u4')]; HIGH = unary_union([b['high'] for b in BR]); DECK = unary_union([b['poly'] for b in BR]); shapely.prepare(DECK)

# ---------------------------------------------------------------- ground as it is now
gr = np.r_[0, np.cumsum(A['gRings'].astype(int))]; gl = np.r_[0, np.cumsum(A['gLen'].astype(int))]; X = A['gXZ'].reshape(-1, 2); G0 = A['gStart'].astype(int)
b_ = LAKE.bounds; SQ = [(x, z) for x in range(int((b_[0] - 60) // CH), int((b_[2] + 60) // CH) + 1) for z in range(int((b_[1] - 60) // CH), int((b_[3] + 60) // CH) + 1) if slot(x, z) >= 0 and SQB((x, z)).distance(LAKE) < 50]
def pieces(k, cx, cz):
    for g in range(G0[k], G0[k + 1]): r = [X[gl[q]:gl[q + 1]] / 64. + (cx * CH, cz * CH) for q in range(gr[g], gr[g + 1])]; yield int(A['gKind'][g]), shapely.make_valid(Polygon(r[0], r[1:]))
SEAM = box(4280, 4584, 4480, 4608)  # here two turns at the old edge led across the lake: this ground is made anew
OLD = {c: list(pieces(slot(*c), *c)) for c in SQ}; hard0 = unary_union([p for v in OLD.values() for k, p in v if k in (ROAD, LANE)]).difference(SEAM)
surf = lambda r, e=0: r['line'].buffer(r['w'] / 2 + e, cap_style=1, quad_segs=4); small = ('unclassified', 'residential', 'living_street', 'service', 'track')
near_ = box(3380, 4500, 4700, 5700); oldroads = [dict(line=LineString(e['p']), w=e['w'], k=KIND[e['k']], one=bool(e['f'] & 1)) for i, e in enumerate(E[:first]) if e['k'] < 9 and i not in dead and not e['f'] & 2 and LineString(e['p']).intersects(near_)]; allr = drv + oldroads
main_ = [surf(r) for r in allr if r['k'] in SIDEW]; lane_ = [surf(r) for r in allr if r['k'] in small]; walk_ = [surf(r, SIDEW[r['k']]) for r in allr if r['k'] in SIDEW]; twin_ = [surf(r) for r in allr if r['one'] and r['k'] in SIDEW]
hard = unary_union([hard0, *main_, *lane_]); shapely.prepare(hard)

# ---------------------------------------------------------------- the belt between water and ring road
lakeside = LAKE.buffer(46); shapely.prepare(lakeside); bars = unary_union([LineString(e['p']).buffer(2) for e in E if e['k'] < 8 and not e['f'] & 2 and lakeside.intersects(LineString(e['p']))] + [DECK]); comp = [g for g in poly_list(lakeside.difference(LAKE).difference(bars), 30) if g.distance(LAKE) < .5]
BELT = unary_union(comp).intersection(LAKE.buffer(40)).buffer(0); shapely.prepare(BELT); log('belt', round(BELT.area / 1e4, 1), 'ha')
AMPH = np.array([4531., 3930.]); amph = shapely.make_valid(Polygon(xz(AR[1065574904]['geometry']))).buffer(3)
# ---- houses: those between ring road and water go, and those in a new road
bO = np.r_[0, np.cumsum(A['bN'].astype(int))]; BS = A['bStart'].astype(int); road_new = unary_union([surf(r, 1.5) for r in drv]); shapely.prepare(road_new); gone = set(); keepB = []; pool = []; around = CELL.buffer(420)
for cx in range(9, 23):
    for cz in range(14, 27):
        k = slot(cx, cz)
        if k < 0: continue
        for b in range(BS[k], BS[k + 1]):
            p = shapely.make_valid(Polygon(A['bXZ'][bO[b] * 2:bO[b + 1] * 2].reshape(-1, 2) / 32. + (cx * CH, cz * CH))); c = p.centroid
            if (BELT.contains(c) and c.distance(LAKE) < 27 and p.area < 900) or road_new.intersects(p) or p.intersection(amph).area > 4 or p.intersection(DECK).area > 1 or LAKE.contains(c): gone.add(b); continue
            keepB.append(p)
            if around.contains(c) and p.area < 900: pool.append((p.area, int(A['bLv'][b]), int(A['bTy'][b]), int(A['bShop'][b])))
log('houses taken away', len(gone))
# ---- houses of the new squares: the outlines there are, and rows of the same kind of houses in between
got = []
for r in ('dhaka', 'kuril'): BM.OSM = os.path.join(ROOT, 'data', 'osm', r); BM.BOX = CELL; got += BM.buildings()[0]
solid = unary_union([*main_, *lane_, *walk_]).buffer(1.0); shapely.prepare(solid); green_ = unary_union([Polygon(xz(AR[i]['geometry'])) for i in (686699727,) if i in AR]); taken = unary_union([LAKE.buffer(30), solid, green_, BELT]); occ = []; nogo = LAKE.buffer(22)
def put_house(p):
    p = p.difference(solid).difference(nogo); p = max(poly_list(p, 30) or [Polygon()], key=lambda q: q.area)
    if p.is_empty: return
    p = Polygon(p.exterior).simplify(.2); q = p.buffer(-.3).buffer(.3, join_style=2); q = Polygon(q.exterior) if q.geom_type == 'Polygon' and not q.is_empty else p
    if q.is_valid and q.area > 30 and not any(q.intersection(o).area > 1 for o in occ if q.intersects(o)): occ.append(orient(q, 1.))
for p in sorted(got, key=lambda q: -q.area):
    if CELL.contains(p) and p.area < 6000: put_house(p)
log('outlines in the extract', len(occ)); free = CELL.buffer(-2).difference(unary_union([taken, *[o.buffer(2.2) for o in occ]])); rl = [r['line'] for r in allr]; big = STRtree(rl); lanes_new = []
for g in poly_list(free.buffer(-2).buffer(2, join_style=2), 90):
    tiles = [g] if g.area < 9000 else [q for i in range(int(g.bounds[0] // 128), int(g.bounds[2] // 128) + 1) for j in range(int(g.bounds[1] // 128), int(g.bounds[3] // 128) + 1) for q in poly_list(g.intersection(box(i * 128, j * 128, i * 128 + 128, j * 128 + 128)), 90)]
    for q in tiles:
        l = rl[big.nearest(q.representative_point())]; s = l.project(q.representative_point()); a, b = np.array(l.interpolate(max(0, s - 6)).coords[0]), np.array(l.interpolate(min(l.length, s + 6)).coords[0]); w = math.atan2(b[1] - a[1], b[0] - a[0]); cs, sn = math.cos(w), math.sin(w)
        rot = lambda P: np.c_[P[:, 0] * cs + P[:, 1] * sn, -P[:, 0] * sn + P[:, 1] * cs]; back = lambda P: np.c_[P[:, 0] * cs - P[:, 1] * sn, P[:, 0] * sn + P[:, 1] * cs]
        qr = shapely.transform(q, rot); x0, y0, x1, y1 = qr.bounds; y = y0; row = 0
        while y < y1 - 5:
            d = 10.5 + 3.2 * h01(y, x0, 1); x = x0 - 6 * h01(y, x0, 2)
            while x < x1:
                w_ = 8.5 + 6.5 * h01(x, y, 3) ** 1.3; p = max(poly_list(box(x + .45, y + .3, x + w_ - .45, y + d - .3).intersection(qr), 40) or [Polygon()], key=lambda v: v.area); x += w_
                if p.is_empty or p.area < .55 * w_ * d or h01(x, y, 4) < .05: continue
                o = shapely.transform(Polygon(p.exterior), back)
                if o.is_valid: occ.append(orient(o, 1.))
            y += d; row += 1
            if row % 2 == 0: lanes_new.append(shapely.transform(box(x0, y, x1, y + 3.2).intersection(qr), back)); y += 3.2
occ = np.array(occ, dtype=object); log('houses in the new squares', len(occ)); pool = sorted(pool); pa = np.array([p[0] for p in pool]); arr = lambda s: np.array(s, dtype=object); role, own, _ = wall_roles(occ, arr(main_ + lane_), arr(main_ + walk_))

# ---------------------------------------------------------------- ground of the new squares, and of the new road in the old ones
prom = LAKE.buffer(4.7, quad_segs=3).difference(LAKE.buffer(1.5, quad_segs=3)).intersection(BELT).difference(hard.buffer(.2)).buffer(-.45).buffer(.45, quad_segs=2); lawn = BELT.difference(unary_union([hard, prom])); none = [Polygon()]
init_worker(dict(low=none, main=main_, lane=lane_ + [g.buffer(0) for g in lanes_new if not g.is_empty], twin=twin_, walk=walk_, path=[g.difference(LAKE.buffer(4)) for g in feet] or none, fly=none, water=poly_list(LAKE, 1), grass=poly_list(lawn, 1) + poly_list(green_, 1), pitch=none, dirt=none))
res = {c: ground_chunk(c)[1] for c in NEW}; ring_ = unary_union([r['line'] for r in drv if r['id'] in RING]).buffer(16); extra = {c: [(k, p.intersection(ring_)) for k, p in ground_chunk(c)[1] if k in (ROAD, WALK, MEDIAN)] for c in SQ if SQB(c).intersects(ring_)}
renew = {c: [(k, p.intersection(SEAM)) for k, p in ground_chunk(c)[1]] for c in SQ if SQB(c).intersection(SEAM).area > 1}
def over(old, top):
    """top: [(kind, shape)], the first one wins; the old pieces keep what is left."""
    out, used = [], Polygon()
    for k, g in top:
        g = g.difference(used)
        if not g.is_empty: out.append((k, g)); used = used.union(g)
    return out + [(k, q) for k, p in old for q in [p.difference(used)] if not q.is_empty]
wet = HIGH.intersection(LAKE); dry = HIGH.difference(LAKE); final = {}
for c in SQ + NEW:
    me = SQB(c); old = OLD.get(c) or res[c]; old = [q for q in renew[c] if not q[1].is_empty] + [(k, p.difference(SEAM)) for k, p in old] if c in renew else old; here = lambda g: g.intersection(me); ex = extra.get(c, [])
    exr = [(k, here(p)) for k, p in ex if k == ROAD]; fixed = unary_union([p for k, p in old if k in (ROAD, LANE, MEDIAN, WATER)]); rest = me.difference(fixed); walk0 = unary_union([p for k, p in old if k == WALK])
    final[c] = over(old, [(WATER, here(wet)), (GRASS, here(dry))] + exr + [(k, here(p).intersection(rest)) for k, p in ex if k != ROAD] + [(WALK, here(prom).intersection(rest)), (GRASS, here(BELT).intersection(rest).difference(walk0))])
for c, v in final.items(): w = unary_union([shapely.set_precision(p, 1 / 64).buffer(.02, join_style=2) for k, p in v if k == WATER] or [Polygon()]).buffer(-.02, join_style=2).intersection(SQB(c)); final[c] = [q for q in v if q[0] != WATER] + ([(WATER, w)] if not w.is_empty else [])  # one piece of water: no bank between two of them
WET = unary_union([p for c in final for k, p in final[c] if k == WATER]); hardF = unary_union([p for c in final for k, p in final[c] if k in (ROAD, LANE, MEDIAN)]); shapely.prepare(hardF); shapely.prepare(WET)

# ---------------------------------------------------------------- shore: lines along the water
wl = WET.buffer(.06).buffer(-.06).intersection(LAKE.buffer(2)); rings = []
for g in poly_list(wl, 400):
    g = orient(g.simplify(.35), 1.)
    for r in (g.exterior, *g.interiors): rings.append(LineString(r.coords))
domain = unary_union([SQB(c) for c in SQ + NEW]); nobank = unary_union([domain.boundary.buffer(1.4), DECK.buffer(.4), unary_union([p for c in final for k, p in final[c] if k in (ROAD, MEDIAN)]).buffer(.35)]); shore = []
for l in rings:
    g = l.difference(nobank); g = shapely.line_merge(g) if g.geom_type == 'MultiLineString' else g
    for q in getattr(g, 'geoms', [g]):
        if q.length < 4: continue
        p = shapely.get_coordinates(shapely.segmentize(q.simplify(.5), 9.)); keep = [p[0]]
        for v in p[1:-1]:
            if math.dist(v, keep[-1]) > 2.2: keep.append(v)
        keep.append(p[-1]); shore.append(np.array(keep))
log('shore', round(sum(LineString(s).length for s in shore)), 'm in', len(shore), 'lines,', sum(map(len, shore)), 'points')
def side(p, q):  # unit vector to the land
    d = q - p; d = d / (np.hypot(*d) + 1e-9); n = np.array([-d[1], d[0]]); m = (p + q) / 2; return n if not WET.contains(Point(*(m + n * .8))) else -n
for i, q in enumerate(shore):  # all lines run with the land on the side (-dz, dx)
    v = sum(1 if side(a, b) @ np.array([a[1] - b[1], b[0] - a[0]]) > 0 else -1 for a, b in zip(q, q[1:])); shore[i] = q if v > 0 else q[::-1]
houseT = STRtree(np.r_[arr(keepB), occ]); blocked = lambda x, z, r: hardF.distance(Point(x, z)) < r or len(houseT.query(Point(x, z).buffer(r), predicate='intersects')) > 0
JET = [('fdc', 3440, 5715), ('rampura', 5425, 4273), ('plaza', 4790, 3831), ('modhubag', 4236, 5262), ('begun', 3690, 5325), ('west', 4180, 4395)]; VIEW = [(3560, 5440), (4125, 4235), (4860, 4232), (5170, 4010), (4395, 4700), (2690, 6420), (3850, 5330), (4500, 4040), (5010, 4170)]; SL = [LineString(s) for s in shore]
def nearest(x, z):
    l = min((l for l in SL if l.length > 20), key=lambda l: l.distance(Point(x, z))); q = min(max(l.project(Point(x, z)), 7), l.length - 7); a, b = np.array(l.interpolate(q - 3).coords[0]), np.array(l.interpolate(q + 3).coords[0]); return np.array(l.interpolate(q).coords[0]), side(a, b)
jets = [(j, *nearest(x, z)) for j, x, z in JET]; views = [nearest(x, z) for x, z in VIEW]; spots = [c for _, c, _ in jets] + [c for c, _ in views]; clear = lambda p, r: all(math.dist(p, c) > r for c in spots) and math.dist(p, AMPH) > r + 32 and DECK.distance(Point(*p)) > r
lamps, bench, steps, kiosk, beds, trees = [], [], [], [], [], []; cellT = {}
def tree(x, z, kind, hh, gap):
    c = (int(x // 12), int(z // 12)); P = Point(x, z)
    if any((a - x) ** 2 + (b - z) ** 2 < gap * gap for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b in cellT.get((c[0] + i, c[1] + j), ())): return
    if not BELT.contains(P) or blocked(x, z, 1.8) or prom.distance(P) < .5 or DECK.distance(P) < 9 or amph.distance(P) < 5: return
    cellT.setdefault(c, []).append((x, z)); trees.append((round(x * 8) / 8, round(z * 8) / 8, 100 * kind + round(hh * 4) / 4))
run = 0
for s in shore:
    l = LineString(s)
    for m0 in range(int(l.length)):
        q = m0 + .5; m = run + m0; p, a, b = (np.array(l.interpolate(v).coords[0]) for v in (q, max(0, q - 1), min(l.length, q + 1))); n = side(a, b); yaw = math.atan2(n[0], n[1])
        if m % 30 == 15 and not blocked(*(p + n * 5.1), .4) and DECK.distance(Point(*p)) > 6: lamps.append((*(p + n * 5.1), yaw))
        if m % 48 == 30 and clear(p, 6) and not blocked(*(p + n * 5.7), .9): bench.append((*(p + n * 5.6), yaw))
        if m % 130 == 60 and l.length > 8 and clear(p, 9): steps.append((*p, yaw))
        if m % 9 == 4 and clear(p, 5): o = 7.4 + 1.6 * h01(*p, 5); w = h01(*p, 6); tree(*(p + n * o), 4 if w < .5 else 5 if w < .72 else 2, 5 + 2.5 * h01(*p, 7) if w < .72 else 8 + 3 * h01(*p, 7), 7)
        if m % 13 == 6 and clear(p, 3): o = 14.5 + 4 * h01(*p, 8); w = h01(*p, 9); tree(*(p + n * o), 1 if w < .3 else 2 if w < .8 else 5, 9 + 4 * h01(*p, 10), 8.5)
        if m % 15 == 9: o = 24 + 6 * h01(*p, 11); tree(*(p + n * o), 1 if h01(*p, 12) < .4 else 2, 9.5 + 4 * h01(*p, 13), 9.5)
        if m % 22 == 1 and clear(p, 6) and not blocked(*(p + n * 6.4), 1.2) and BELT.contains(Point(*(p + n * 6.4))): beds.append((*(p + n * 6.4), yaw))
        if m % 340 == 200 and clear(p, 12) and not blocked(*(p + n * 9.5), 3.4) and BELT.contains(Point(*(p + n * 9.5)).buffer(3)): kiosk.append((*(p + n * 9.5), yaw))
    run += int(l.length)
trees = [t for t in trees if all(math.dist(t[:2], k[:2]) > 5.5 for k in kiosk) and all(math.dist(t[:2], b[:2]) > 1.6 for b in bench + lamps)]
t = A['wT'].reshape(-1, 3); inn = lambda g: shapely.contains_xy(g, t[:, 0], t[:, 1]); no = inn(unary_union([BELT, hardF, DECK.buffer(3)])) & inn(unary_union([LAKE.buffer(60), ring_])); fire = [v for v in trees if v[2] >= 500]
A['wT'] = np.r_[t[~no].ravel(), np.array([v for v in trees if v[2] < 500], 'f4').ravel()].astype('f4'); log('trees', len(trees), 'flowering', len(fire), 'old ones gone', int(no.sum()), 'lamps', len(lamps), 'benches', len(bench), 'steps', len(steps), 'kiosks', len(kiosk), 'beds', len(beds))
W = A['wXZ'].reshape(-1, 2); o = 0; wn, wx, wk = [], [], []; HOLE = unary_union([BELT, road_new, DECK, LAKE]); shapely.prepare(HOLE); nc = 0
for i, c in enumerate(A['wN'].astype(int)):
    q = W[o:o + c]; o += c; l = LineString(q) if c > 1 else None
    if l is None or not HOLE.intersects(l): wn.append(c); wx.append(q); wk.append(A['wK'][i]); continue
    nc += 1; g = l.difference(HOLE)
    for q in getattr(g, 'geoms', [g]):
        if q.length > .6: p = shapely.get_coordinates(q); wn.append(len(p)); wx.append(p); wk.append(A['wK'][i])
A['wN'] = np.array(wn, A['wN'].dtype); A['wXZ'] = np.concatenate(wx).astype('f4').ravel(); A['wK'] = np.array(wk, 'u1'); log('walls cut', nc)

# ---------------------------------------------------------------- for boats: a chain of points through open water with the free half width
from scipy import ndimage, sparse; from scipy.sparse.csgraph import dijkstra
CS = 5.; gx, gz = np.arange(3200, 5700, CS), np.arange(3600, 6150, CS); land = ~shapely.contains_xy(WET.buffer(.05), *np.meshgrid(gx, gz)); GX, GZ = np.meshgrid(gx, gz); dry_ = unary_union([amph] + [LineString([c, c - n * 13]).buffer(4) for _, c, n in jets]); land |= shapely.contains_xy(dry_, GX, GZ)
fr = ndimage.distance_transform_edt(~land) * CS; idx = np.arange(land.size).reshape(land.shape); I, J, V = [], [], []
for dz, dx in ((0, 1), (1, 0), (1, 1), (1, -1)):
    a = (slice(0, len(gz) - dz), slice(max(0, -dx), len(gx) - max(0, dx))); b = (slice(dz, None), slice(max(0, dx), len(gx) - max(0, -dx))); g = (fr[a] > 4) & (fr[b] > 4); I.append(idx[a][g]); J.append(idx[b][g]); V.append(math.hypot(dx, dz) * CS * (1 + 60 / np.minimum(fr[a], fr[b])[g]))
GR = sparse.csr_matrix((np.concatenate(V), (np.concatenate(I), np.concatenate(J))), shape=(land.size,) * 2)
def chain(via):
    cell = [int(idx.ravel()[np.argmin(np.where(fr.ravel() > 8, np.hypot(GX.ravel() - x, GZ.ravel() - z), 1e9))]) for x, z in via]; way = [cell[0]]
    for a, b in zip(cell, cell[1:]):
        _, pre = dijkstra(GR, directed=False, indices=a, return_predecessors=True); w = [b]
        while w[-1] != a: assert pre[w[-1]] >= 0, 'the lake is not one piece'; w.append(int(pre[w[-1]]))
        way += w[::-1][1:]
    l = LineString(np.c_[GX.ravel()[way], GZ.ravel()[way]]).simplify(7); p = shapely.get_coordinates(shapely.segmentize(l, 60.)); return [(x, z, max(0, float(fr[int(round((z - 3600) / CS)), int(round((x - 3200) / CS))]) - 2)) for x, z in p]
SEA = chain([(3440, 5930), (3500, 5700), (4150, 5120), (4340, 4660), (4520, 4320), (4950, 4210), (5440, 4210)]); NORTH = chain([(4640, 4240), (4640, 4040), (4860, 3860), (4980, 3830), (4900, 4000), (4900, 4200)]); log('boat way', len(SEA), len(NORTH), 'narrowest', round(min(v[2] for v in SEA)))

# ---------------------------------------------------------------- write: ground, houses, roads
ok, orr, oln, oxz, st = [], [], [], [], [0]; ns = len(G0) - 1; where = {slot(*c): c for c in SQ}
def put(k, g, c):
    m = 0
    for q in poly_list(shapely.set_precision(g, 1 / 64), .2):
        q = orient(q, 1.); rs = [q.exterior, *q.interiors]; ok.append([k]); orr.append([len(rs)]); m += 1
        for r in rs: p = shapely.get_coordinates(r)[:-1] - (c[0] * CH, c[1] * CH); oln.append([len(p)]); oxz.append(np.clip(np.round(p * 64), -32768, 32767).astype('i2'))
    return m
for k in range(ns):
    if k in where: m = sum(put(kd, g, where[k]) for kd, g in final[where[k]])
    else: a, b = G0[k], G0[k + 1]; ok.append(A['gKind'][a:b]); orr.append(A['gRings'][a:b]); oln.append(A['gLen'][gr[a]:gr[b]]); oxz.append(X[gl[gr[a]]:gl[gr[b]]]); m = b - a
    st.append(st[-1] + m)
for c in NEW: st.append(st[-1] + sum(put(kd, g, c) for kd, g in final[c]))
A['gKind'] = np.concatenate(ok).astype('u1'); A['gRings'] = np.concatenate(orr).astype(A['gRings'].dtype); A['gLen'] = np.concatenate(oln).astype(A['gLen'].dtype); A['gXZ'] = np.concatenate(oxz).astype('i2').ravel(); A['gStart'] = np.array(st, 'u4')
i = BS[900]; assert shapely.LinearRing(A['bXZ'][bO[i] * 2:bO[i + 1] * 2].reshape(-1, 2) / 32.).is_ccw, 'rings of the houses run the other way'
kb = np.ones(len(A['bN']), bool); kb[list(gone)] = False; kp = np.repeat(kb, A['bN'].astype(int)); cnt = [int(kb[BS[k]:BS[k + 1]].sum()) for k in range(ns)]; off = np.r_[0, np.cumsum(np.bincount(own, minlength=len(occ)))]; cen = shapely.get_coordinates(shapely.centroid(occ)); bn, blv, bty, bsh, bx, br, more = [], [], [], [], [], [], []
for c in NEW:
    m = 0
    for i in np.where((np.floor(cen[:, 0] / CH) == c[0]) & (np.floor(cen[:, 1] / CH) == c[1]))[0]:
        p = shapely.get_coordinates(occ[i].exterior)[:-1]; j0, j1 = np.searchsorted(pa, (occ[i].area * .7, occ[i].area * 1.45)); q = pool[min(len(pool) - 1, int(j0 + h01(*cen[i], 21) * max(1, j1 - j0)))]; bn.append(len(p)); blv.append(q[1]); bty.append(q[2]); bsh.append(q[3]); bx.append(np.round((p - (c[0] * CH, c[1] * CH)) * 32).astype('i2')); br.append(role[off[i]:off[i + 1]]); m += 1; assert len(br[-1]) == len(p)
    more.append(m)
A['bXZ'] = np.r_[A['bXZ'].reshape(-1, 2)[kp], np.concatenate(bx)].astype('i2').ravel(); A['bRole'] = np.r_[A['bRole'][kp], np.concatenate(br)].astype('u1')
for k, v in (('bN', bn), ('bLv', blv), ('bTy', bty), ('bShop', bsh)): A[k] = np.r_[A[k][kb], np.array(v)].astype('u1')
A['bStart'] = np.r_[0, np.cumsum(np.r_[cnt, more])].astype('u4')
for i, c in enumerate(NEW): A['cMap'][at(*c)] = ns + i
A['nXZ'] = np.array(N, 'f4').ravel(); A['eXZ'] = np.concatenate([e['p'] for e in E]).astype('f4').ravel(); A['eH'] = np.concatenate([e['h'] for e in E]).astype('f4')
for k, v in dict(eA='a', eB='b', eK='k', eF='f', eName='n').items(): A[k] = np.array([e[v] for e in E]).astype(A[k].dtype)
A['eW'] = np.array([min(255, round(e['w'] * 10)) for e in E]).astype(A['eW'].dtype); A['eN'] = np.array([len(e['p']) for e in E]).astype(A['eN'].dtype)
if not any(str(z[0]).startswith('Hatir') for z in meta['zones']): meta['zones'].append(['Hatirjheel', 'হাতিরঝিল', 4300, 4420, 3])
write_dhk(F + '.tmp', A, meta); os.replace(F + '.tmp', F)
r1 = lambda v: round(float(v), 1); r2 = lambda v: round(float(v), 2); flat = lambda L: [r2(v) for q in L for v in q]
data = dict(shore=[[r1(v) for v in s.ravel()] for s in shore], lamps=flat(lamps), bench=flat(bench), steps=flat(steps), kiosk=flat(kiosk), beds=flat(beds), fire=flat((q[0], q[1], q[2] - 500) for q in fire), views=flat((*c, math.atan2(n[0], n[1])) for c, n in views), jets=[[j, *(r2(v) for v in c), r2(math.atan2(n[0], n[1]))] for j, c, n in jets],
            jetty=[[r2(v) for v in (*(c - n * 12), math.atan2(n[0], n[1]), .16, 2.8)] for _, c, n in jets], lake=[[r1(v) for v in q] for q in SEA], north=[[r1(v) for v in q] for q in NORTH], stage=[4576, 3966, 8],
            bridge=[[r1(b['C'][len(b['C']) // 2][0]), r1(b['C'][len(b['C']) // 2][1]), r2(math.atan2(-b['N'][len(b['C']) // 2][1], b['N'][len(b['C']) // 2][0])), r1(b['len'] * (b['arch'][1][1] - b['arch'][1][0]) if b['arch'] else 20), r2(max(b['h']) - .6 + .5)] for b in BR if b['H'] > 2],
            bridges=[dict(n=b['n'], cw=b['cw'], len=r1(b['len']), arch=b['arch'], col=b['col'], c=[r2(v) for i in range(len(b['C'])) for v in (*b['C'][i], b['h'][i], *b['N'][i])]) for b in BR])
OUT = os.path.join(ROOT, 'src', 'world', 'hatir_data.js'); open(OUT, 'w', encoding='utf8', newline='\n').write('// Written by tools/map/hatir_map.py: Hatirjheel. shore: lines along the water [x, z ...] with the land on the side (-dz, dx); lamps bench steps kiosk beds views: x, z, yaw (its +z axis points to the land); fire: flowering trees x, z, height; jets: name, x, z, yaw; bridges: c = [x, z, height, nx, nz] every 6 m, arch = [from, to, height]. For boats: jetty = [x, z of the outer end, yaw (+z to the land), deck height, width], same order as jets; lake, north = chains through open water [x, z, free half width]; bridge = [x, z of the middle, yaw along the deck, free width of the big span, clear height over the water]; stage = [x, z, radius].\n' + ''.join(f'export const {k.upper()} = {json.dumps(v, separators=(",", ":"))};\n' for k, v in data.items()))
log('map written,', round(os.path.getsize(F) / 1e6, 2), 'MB; hatir_data.js', round(os.path.getsize(OUT) / 1024), 'KB')
