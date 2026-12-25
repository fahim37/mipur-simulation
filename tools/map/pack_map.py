"""data/stage1.pkl + OSM nodes and rails -> assets/map/mirpur.dhk (what the game loads). See docs/DESIGN.md for axes."""
import pickle, os, sys, math, re, heapq, numpy as np, shapely
from collections import defaultdict
from scipy.spatial import cKDTree
from shapely.geometry import LineString, Polygon, Point, box
from shapely.ops import unary_union, linemerge
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_map import *
D = pickle.load(open(os.path.join(ROOT, 'data', 'stage1.pkl'), 'rb')); R, arr, lv, ty, role, own, db, dm, res, cs = (D[k] for k in ('R', 'arr', 'lv', 'ty', 'role', 'own', 'db', 'dm', 'res', 'cs')); log('stage1 in')
nodes = load('nodes.json.gz'); lines = load('lines.json.gz'); CX0, CZ0 = min(c[0] for c in cs), min(c[1] for c in cs); NX, NZ = max(c[0] for c in cs) - CX0 + 1, max(c[1] for c in cs) - CZ0 + 1
A, meta = {}, dict(chunk=CH, cx0=int(CX0), cz0=int(CZ0), nx=int(NX), nz=int(NZ), bounds=[X0, Z0, X1, Z1])
i16 = lambda v: np.clip(np.round(v), -32768, 32767).astype(np.int16)

# ---------------- ground
gk, gr, gn, gx, start = [], [], [], [], [0]
for iz in range(NZ):
    for ix in range(NX):
        c = (CX0 + ix, CZ0 + iz)
        for k, q in res.get(c, []):
            q = shapely.geometry.polygon.orient(q, 1.0); rs = [q.exterior, *q.interiors]; gk.append(k); gr.append(len(rs))
            for r in rs: p = shapely.get_coordinates(r)[:-1] - (c[0] * CH, c[1] * CH); gn.append(len(p)); gx.append(p)
        start.append(len(gk))
A.update(gStart=np.array(start, np.uint32), gKind=np.array(gk, np.uint8), gRings=np.array(gr, np.uint16), gLen=np.array(gn, np.uint16), gXZ=i16(np.concatenate(gx) * 64).ravel()); meta['ground'] = GK

# ---------------- places and shops
TR = [('pharmacy', r'pharmacy|chemist|medical'), ('clinic', r'hospital|clinic|doctors|dentist|optician'), ('food', r'restaurant|fast_food|cafe|food_court'), ('tea', r'^tea$|coffee'), ('sweets', r'confectionery|bakery|pastry|chocolate'), ('grocery', r'convenience|general|variety|greengrocer|butcher|seafood|grocery|kiosk'), ('super', r'supermarket|department_store|mall|wholesale'), ('clothes', r'clothes|fabric|boutique|tailor|fashion|baby'), ('shoes', r'shoes|bag|leather'), ('phone', r'mobile_phone|money_transfer|telecom'), ('electronics', r'electronics|computer|hifi|appliance|electrical|radio'), ('hardware', r'hardware|trade|paint|doityourself|building|tiles|glaziery'), ('furniture', r'furniture|houseware|interior|bed|kitchen|curtain'), ('salon', r'hairdresser|beauty|cosmetics|perfumery'), ('jewel', r'jewelry|watches|gift'), ('moto', r'motorcycle|car|tyres|bicycle|fuel'), ('books', r'books|stationery|copyshop|library|photo'), ('school', r'school|college|kindergarten|training|university|coaching'), ('bank', r'bank|atm|bureau'), ('mosque', r'place_of_worship'), ('market', r'marketplace'), ('misc', r'.')]
poi = []
for e in nodes:
    t = e.get('tags', {}); v = t.get('shop') or t.get('amenity') or t.get('office')
    if not v or v in ('toilets', 'bench', 'waste_disposal', 'waste_dump_site', 'water_point', 'drinking_water', 'parking', 'waste_basket', 'vending_machine'): continue
    x, z = (e['lon'] - LO) * KX, -(e['lat'] - LA) * KZ
    if X0 < x < X1 and Z0 < z < Z1: poi.append((x, z, next(i for i, (_, r) in enumerate(TR) if re.search(r, v))))
poi = np.array(poi); A.update(poiXZ=i16(poi[:, :2] * 4).ravel(), poiT=poi[:, 2].astype(np.uint8)); meta['trades'] = [t[0] for t in TR]; log(len(poi), 'shops and services')
fuel = [((e['lon'] - LO) * KX, -(e['lat'] - LA) * KZ) for e in nodes if e.get('tags', {}).get('amenity') == 'fuel']; meta['fuel'] = [[round(a, 1), round(b, 1)] for a, b in fuel if X0 < a < X1 and Z0 < b < Z1]

# ---------------- buildings, by chunk
cen = shapely.get_coordinates(shapely.centroid(arr)); ch = np.floor(cen / CH).astype(int) - (CX0, CZ0); inside = (ch[:, 0] >= 0) & (ch[:, 0] < NX) & (ch[:, 1] >= 0) & (ch[:, 1] < NZ); cid = np.where(inside, ch[:, 1] * NX + ch[:, 0], 10 ** 6); order = np.lexsort((np.arange(len(arr)), cid)); order = order[cid[order] < 10 ** 6]
off = np.r_[0, np.cumsum(np.bincount(own, minlength=len(arr)))]; kt = cKDTree(poi[poi[:, 2] != 19][:, :2]); near = np.array([len(q) for q in kt.query_ball_point(cen, 26)])
bn, bx, br, bl = [], [], [], []; shop = np.where(db < 34, 3, np.where((dm < 26) | (near > 5), 2, np.where(near > 0, 1, 0)))
for i in order:
    p = shapely.get_coordinates(arr[i].exterior)[:-1]; c = ch[i] + (CX0, CZ0); r = role[off[i]:off[i + 1]]
    if len(p) > 250: p = p[::len(p) // 125 + 1]; r = np.ones(len(p), np.uint8)
    bn.append(len(p)); bx.append(p - c * CH); br.append(r)
A.update(bStart=np.r_[0, np.cumsum(np.bincount(cid[order], minlength=NX * NZ))].astype(np.uint32), bN=np.array(bn, np.uint8), bXZ=i16(np.concatenate(bx) * 32).ravel(), bRole=np.concatenate(br).astype(np.uint8), bLv=lv[order], bTy=ty[order], bShop=shop[order].astype(np.uint8)); meta['btypes'] = TYPES; log(len(order), 'buildings packed')

# ---------------- flyover
from mapbox_earcut import triangulate_float64
for r in R:  # a point every 8 m: the graph's height is straight between two points, the ramps are not
    if not r['fly']: continue
    P, V, p2, v2 = np.asarray(r['p'], float), r['nodes'], [], []
    for j in range(len(P)):
        p2.append(P[j]); v2.append(V[j]); m = int(math.dist(P[j], P[j + 1]) // 8) if j + 1 < len(P) else 0
        for c in range(1, m + 1): p2.append(P[j] + (P[j + 1] - P[j]) * c / (m + 1)); v2.append(-(10 ** 13 + r['id'] * 10000 + j * 100 + c))
    r['p'], r['nodes'] = np.array(p2), v2; r['line'] = LineString(p2)
decks, ends = fly_model(R); log('flyover meets the ground at', ends); V, I, nV, S, SF, piers = [], [], 0, [], [], []; g = 10.0
roads_below = unary_union([r['line'].buffer(r['w'] / 2 + .9) for r in R if not r['fly'] and r['k'] not in ('path', 'footway', 'steps') and min(r['line'].distance(d['poly']) for d in (decks[0], decks[-1])) < 20])
for di, dk in enumerate(decks):
    deck, HF = dk['poly'], dk['hf']; b = deck.bounds
    for ix in range(int(b[0] // g), int(b[2] // g) + 1):
        for iz in range(int(b[1] // g), int(b[3] // g) + 1):
            for q in poly_list(deck.intersection(box(ix * g, iz * g, ix * g + g, iz * g + g)), .01):
                rs = [shapely.get_coordinates(k)[:-1] for k in (q.exterior, *q.interiors)]; p = np.concatenate(rs); t = triangulate_float64(p, np.cumsum([len(k) for k in rs]).astype(np.uint32)); V.append(np.c_[p, HF(p)]); I.append(t.astype(np.uint32) + nV); nV += len(p)
    for ri, ring_ in enumerate((deck.exterior, *deck.interiors)):
        if Polygon(ring_).area < 6: continue
        p = shapely.get_coordinates(shapely.segmentize(ring_, 3.0)); h = HF(p); m = (p[1:] + p[:-1]) / 2; hm = (h[1:] + h[:-1]) / 2; open_ = np.zeros(len(m), bool)
        for o in decks:
            if o is not dk: open_ |= (shapely.distance(shapely.points(m), o['poly']) < .9) & (np.abs(o['hf'](m) - hm) < .6)
        open_ |= hm < .22
        if ring_.is_ccw != (ri == 0): p, h, open_ = p[::-1], h[::-1], open_[::-1]
        S.append(np.c_[p[:-1, 0], h[:-1], p[:-1, 1], p[1:, 0], h[1:], p[1:, 1]]); SF.append(np.where(open_, 0, 1).astype(np.uint8))
    for r in sorted(dk['lines'], key=lambda r: -r['line'].length):
        L = r['line']
        for s in np.arange(6, L.length - 4, 4.0):
            c, a, b_ = (np.array(L.interpolate(max(0, min(L.length, s + d))).coords[0]) for d in (0, -2, 2)); u = (b_ - a) / (np.hypot(*(b_ - a)) + 1e-9); n = np.array([-u[1], u[0]]); x = LineString([c - n * 14, c + n * 14]).intersection(deck)
            if x.is_empty: continue
            x = min(getattr(x, 'geoms', [x]), key=lambda k: k.distance(Point(c)))
            if x.length < 4: continue
            m = np.array(x.centroid.coords[0]); h = float(HF(m[None])[0])
            if h < 4.6 or any(math.hypot(m[0] - q[0], m[1] - q[1]) < (30 if q[5] == di else 5) for q in piers) or roads_below.contains(Point(m)): continue
            piers.append((m[0], m[1], h, math.atan2(-u[0], -u[1]), x.length, di))
V = np.concatenate(V); A.update(fV=V[:, [0, 2, 1]].astype(np.float32).ravel(), fI=np.concatenate(I), fS=np.concatenate(S).astype(np.float32).ravel(), fSF=np.concatenate(SF), fP=np.array(piers, np.float32).ravel()); hgt = fly_h
log('flyover', nV, 'verts', len(piers), 'piers', len(A['fSF']), 'edge pieces, top', round(float(V[:, 2].max()), 2))

# ---------------- road graph
drv = [r for r in R if r['k'] not in ('path', 'footway', 'steps', 'pedestrian')]; cnt = defaultdict(int)
for r in drv:
    for n in r['nodes']: cnt[n] += 1
    cnt[r['nodes'][0]] += 1; cnt[r['nodes'][-1]] += 1
nid, NP_, E = {}, [], []; nm, names = {}, [['', '']]
def node(n, p):
    if n not in nid: nid[n] = len(NP_); NP_.append(p)
    return nid[n]
for r in drv:
    if len(r['nodes']) != len(r['p']): continue
    key = (r['name'], r['bn']); 
    if key not in nm: nm[key] = len(names) if key[0] or key[1] else 0; names += [[r['name'], r['bn']]] if nm[key] else []
    i0 = 0
    for i in range(1, len(r['p'])):
        if cnt[r['nodes'][i]] > 1 or i == len(r['p']) - 1:
            p = r['p'][i0:i + 1]; hs = r['hs'][i0:i + 1] if r['fly'] else [0] * len(p)
            if np.all((p[:, 0] > X0 - 60) & (p[:, 0] < X1 + 60) & (p[:, 1] > Z0 - 60) & (p[:, 1] < Z1 + 60)): E.append((node(r['nodes'][i0], p[0]), node(r['nodes'][i], p[-1]), KIND.index(r['k']), (1 if r['one'] else 0) | (2 if r['fly'] else 0) | (4 if r['round'] else 0) | (8 if r['link'] else 0) | (16 if r['k'] in SIDEW else 0), int(r['w'] * 10), nm[key], p, hs))
            i0 = i
A.update(nXZ=np.array(NP_, np.float32).ravel(), eA=np.array([e[0] for e in E], np.uint32), eB=np.array([e[1] for e in E], np.uint32), eK=np.array([e[2] for e in E], np.uint8), eF=np.array([e[3] for e in E], np.uint8), eW=np.array([min(255, e[4]) for e in E], np.uint8), eName=np.array([e[5] for e in E], np.uint16), eN=np.array([len(e[6]) for e in E], np.uint16), eXZ=np.concatenate([e[6] for e in E]).astype(np.float32).ravel(), eH=np.concatenate([e[7] for e in E]).astype(np.float32)); meta.update(kinds=KIND, names=names); log(len(NP_), 'junctions', len(E), 'road pieces', len(names), 'names')

# ---------------- metro
rail = [xz(e['geometry']) for e in lines if e.get('tags', {}).get('railway') == 'subway']; m = linemerge([LineString(p) for p in rail]); parts = sorted(getattr(m, 'geoms', [m]), key=lambda l: -l.length); log('metro parts', [round(p.length) for p in parts[:6]])
def zsort(l): return l if l.coords[0][1] > l.coords[-1][1] else l.reverse()
T = [zsort(p) for p in parts if p.length > 1500]; T1 = T[0]; other = unary_union(T[1:]); mid = []
for s in np.arange(0, T1.length, 6.0):
    p = T1.interpolate(s); d = other.distance(p)
    if d < 25 and d > 1.5: q = shapely.ops.nearest_points(p, other)[1]; mid.append(((p.x + q.x) / 2, (p.y + q.y) / 2))
mid = np.array(mid); k = np.ones(9) / 9; pad = lambda v: np.convolve(np.r_[[v[0]] * 4, v, [v[-1]] * 4], k, 'valid'); mid = np.c_[pad(mid[:, 0]), pad(mid[:, 1])]; ml = LineString(mid); mid = np.array([ml.interpolate(s).coords[0] for s in np.arange(0, ml.length, 10.0)]); ml = LineString(mid); A['mXZ'] = mid.astype(np.float32).ravel(); st = []
for e in nodes:
    t = e.get('tags', {})
    if t.get('railway') == 'station' and t.get('station') != 'construction':
        p = Point((e['lon'] - LO) * KX, -(e['lat'] - LA) * KZ)
        if ml.distance(p) < 40: st.append(dict(n=name(t), b=t.get('name:bn') or t.get('name'), s=round(ml.project(p), 1)))
meta['stations'] = sorted(st, key=lambda s: s['s']); log('metro', round(ml.length), 'm', [(s['n'], s['s']) for s in meta['stations']])

# ---------------- zones, lamps, signals, stops, trees, towers
ZR = dict(suburb=3, quarter=2, neighbourhood=1, locality=1, village=2, city_block=0); meta['zones'] = [[name(e['tags']), e['tags'].get('name:bn') or e['tags'].get('name', ''), round((e['lon'] - LO) * KX), round(-(e['lat'] - LA) * KZ), ZR.get(e['tags']['place'], 1)] for e in nodes if 'place' in e.get('tags', {}) and name(e['tags'])]
def pts(f): q = np.array([((e['lon'] - LO) * KX, -(e['lat'] - LA) * KZ) for e in nodes if f(e.get('tags', {}))]); q = q[(q[:, 0] > X0) & (q[:, 0] < X1) & (q[:, 1] > Z0) & (q[:, 1] < Z1)]; return i16(q * 7).ravel()
A.update(ptSignal=pts(lambda t: t.get('highway') == 'traffic_signals'), ptStop=pts(lambda t: t.get('highway') == 'bus_stop'), ptCross=pts(lambda t: t.get('highway') == 'crossing'), ptTree=pts(lambda t: t.get('natural') == 'tree')); meta['ptScale'] = 7
meta['closed'] = [[round(float(v), 1) for v in shapely.get_coordinates(g.exterior)[:-1].ravel()] for g in D['shut']]; meta['attribution'] = 'Map data © OpenStreetMap contributors'; n = write_dhk(os.path.join(OUT, 'mirpur.dhk'), A, meta); import gzip as gz
log('mirpur.dhk', round(n / 1e6, 2), 'MB, gzip', round(len(gz.compress(open(os.path.join(OUT, 'mirpur.dhk'), 'rb').read(), 6)) / 1e6, 2)); print({k: f'{v.nbytes // 1024}K' for k, v in A.items()})
