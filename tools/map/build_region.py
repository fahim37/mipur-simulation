"""A region that is joined to the finished Mirpur map: OpenStreetMap -> data/region_<name>.pkl -> assets/map/<name>.dhk (join_map.py puts the two together).
python tools/map/build_region.py kuril [--jobs 6]
Mirpur keeps every road number, house number and corner; old streets end at a seam and the new ones start at the same points.
Map data (c) OpenStreetMap contributors, ODbL."""
import pickle, heapq
from collections import defaultdict
import build_map as BM
from build_map import *
from scipy.spatial import cKDTree
import town, slips, roomy
LV = {1: 8.2, 2: 14.6, 3: 14.6}; SLOPE = .062; STEP = 8.0
REG = dict(kuril=dict(
    squares=[(12, -11, 23, 17), (10, 9, 11, 17), (11, 4, 11, 8)],  # first and last square, x and z, both included
    # where new roads may run: everything in the squares east of the seam, and the flyover from where the old one was cut
    seam_x=2650, fly_from=(3052, -1500, -900), shut=(1327359100, 24821750, 295636414), rails=True, open=((4899, 2934, 34), (4640, 1335, 36), (2651, 3340, 8)),
    # ways inside the closed ground that everybody uses
    public=('trunk', 'primary'), private={240050928, 1059454112},
    raise_=(316785310,),  # the arm of the Kuril flyover to the 300 Feet Road: without a bridge tag in the map data it pulled the whole flyover down to the street at (5346, -2009)
    levels={1172183231: 14.6, 1172183232: 14.6, 1172183233: 14.6, 565413536: 8.2, 917305509: 8.2}, steep={1172183231: .09, 1172183232: .09, 1172183233: .09},
    lift={1172183227: ((2790, 3990, 2830, 4060), 14.6)}))  # the slip road at Tejgaon stays level with the expressway until the two carriageways lie side by side, and goes down after it
# stage 2, south of the finished map and of kuril; the seams are in seam_south.py. south = the line up to which the old ground stays. shut: closed ground with a wall (numbers, corners, a point between main roads); quiet: seen from the road only, no wall here; bare: parks without houses; drop: houses that dhaka_places.js builds
REG['dhaka'] = dict(squares=[(1, 13, 9, 13), (1, 14, 10, 17), (1, 18, 14, 28), (4, 29, 14, 34)], south=3500, seam_x=-1e9, fly_from=(1e9, 0, 0), public=('trunk', 'primary', 'secondary'), private=set(), layers={809643782: 1}, cut={315929356, 473523953, 1055297793, 670151666, 1234574944},  # cut: ways out at the edge whose way back lies too far off, and three short links over a median (Rokeya Sharani, TSC twice) where turning cars blocked the avenue; there are other turns near by
     levels={809643782: 14.6, 1558255166: 5.4, 566501599: 7.8, 143870423: 7.8, 1205213667: 7.8, 1207086862: 13.5, 1558255167: 14.6, 1172183222: 14.6, 1172183208: 20.4, 1172183209: 20.4}, steep={1172183208: .09, 1172183209: .09},
    shut=(541428668, 320968762), shut_face=[(1750, 3900)], quiet=[(1000, 4900)], bare=(24448418, 236956073, 259718467, 31664637),
    shut_xy=[((2084, 4438), (2098, 4294), (2110, 4258), (2126, 4156), (2306, 4178), (2318, 4184), (2412, 4174), (2496, 4184), (2510, 4240), (2546, 4238), (2564, 4422), (2502, 4478), (2358, 4478), (2310, 4458), (2190, 4518), (2174, 4482), (2084, 4446)),
        ((2178, 3842), (2222, 3816), (2382, 3802), (2470, 3758), (2466, 3810), (2374, 3906), (2310, 3978), (2150, 4002), (2142, 3970)), ((366, 4545), (570, 4473), (585, 4691), (391, 4720))],
    drop=[(2627, 7688), (2740, 8325), (2758, 8290), (2845, 8791), (3385, 8811), (3180, 8616)])

def rel_or_ring(e):
    if e['type'] == 'way': p = xz(e['geometry']); return shapely.make_valid(Polygon(p)) if len(p) > 3 and np.allclose(p[0], p[-1]) else None
    o = [LineString(xz(m['geometry'])) for m in e.get('members', []) if m.get('type') == 'way' and m.get('role') != 'inner' and len(m.get('geometry') or []) > 1]; i = [LineString(xz(m['geometry'])) for m in e.get('members', []) if m.get('type') == 'way' and m.get('role') == 'inner' and len(m.get('geometry') or []) > 1]
    f = lambda s: unary_union(list(shapely.get_parts(shapely.polygonize([unary_union(s)] if len(s) > 1 else s)))) if s else Polygon(); return f(o).difference(f(i))
def area_kind(t):
    if t.get('natural') in ('water', 'wetland') or t.get('water') or t.get('waterway') == 'riverbank': return 'water'
    if t.get('leisure') in ('pitch', 'stadium', 'track'): return 'pitch'
    if t.get('leisure') in ('park', 'garden', 'playground', 'golf_course', 'nature_reserve') or t.get('landuse') in ('grass', 'forest', 'meadow', 'farmland', 'recreation_ground', 'village_green', 'cemetery') or t.get('natural') in ('wood', 'scrub', 'grassland') or t.get('amenity') == 'grave_yard': return 'grass'
    if t.get('landuse') in ('construction', 'brownfield', 'landfill', 'railway') or t.get('natural') in ('sand', 'bare_rock'): return 'dirt'

def clip(r, keep):
    """The pieces of a road inside `keep`; a cut end gets its point on the line and a new node number."""
    P, n = np.asarray(r['p'], float), r['nodes']; ok = shapely.intersects_xy(keep, P); edge = keep.boundary; runs, cur = [], []
    if ok.all() and not LineString(P).crosses(edge): return [r]
    for j in range(len(P)):
        if ok[j]: cur.append((P[j], n[j]))
        if j + 1 < len(P):
            x = LineString([P[j], P[j + 1]]).intersection(edge); xs = sorted((q for q in shapely.get_coordinates(x)), key=lambda q: math.dist(q, P[j])); inside = bool(ok[j])
            for c, q in enumerate(xs):
                if math.dist(q, P[j]) < .02 or math.dist(q, P[j + 1]) < .02: continue
                cur.append((q, -(r['id'] * 1000 + j * 4 + c)))
                if inside: runs.append(cur); cur = []
                inside = not inside
            if not ok[j + 1] and cur: runs.append(cur); cur = []
    runs.append(cur); out = []
    for q in runs:
        if len(q) < 2 or sum(math.dist(u[0], v[0]) for u, v in zip(q, q[1:])) < 5: continue
        z = np.array([u for u, _ in q]); out.append(dict(r, id=r['id'] if not out else r['id'] * 10 + len(out), way=r['id'], p=z, nodes=[v for _, v in q], line=LineString(z)))
    return out

def densify(r, step=STEP):
    P, V, p2, v2 = np.asarray(r['p'], float), r['nodes'], [], []
    for j in range(len(P)):
        p2.append(P[j]); v2.append(V[j]); m = int(math.dist(P[j], P[j + 1]) // step) if j + 1 < len(P) else 0
        for c in range(1, m + 1): p2.append(P[j] + (P[j + 1] - P[j]) * c / (m + 1)); v2.append(-(2 * 10 ** 13 + r['id'] * 10000 + j * 100 + c))
    r['p'], r['nodes'] = np.array(p2), v2; r['line'] = LineString(p2)

def heights(R, C, fixed):
    """Height of every elevated road point: the level of its layer, never steeper than SLOPE, 0 where it meets the ground."""
    F = [r for r in R if r['fly']]; gn = {n for r in R if not r['fly'] and r['k'] not in ('path', 'footway', 'steps', 'pedestrian') for n in r['nodes']}
    adj, top, pos = defaultdict(list), {}, {}
    for r in F:
        densify(r)
        for a, b, u, v in zip(r['nodes'], r['nodes'][1:], r['p'], r['p'][1:]): l = math.dist(u, v); g = C['steep'].get(r['way'], SLOPE); adj[a].append((b, l, g)); adj[b].append((a, l, g))
        bx, lv_ = C.get('lift', {}).get(r['way'], (None, 0))
        for n, u in zip(r['nodes'], r['p']): top[n] = max(top.get(n, 0), lv_ if bx and bx[0] < u[0] < bx[2] and bx[1] < u[1] < bx[3] else C['levels'].get(r['way'], LV[r['layer']])); pos[n] = u
    ground = {n for n in adj if n in gn}; H = {n: 0. if n in ground else fixed.get(n, t) for n, t in top.items()}; hold = ground | set(fixed); pq = [(h, n) for n, h in H.items()]; heapq.heapify(pq)
    while pq:
        h, n = heapq.heappop(pq)
        if h > H[n]: continue
        for m, l, g in adj[n]:
            if m not in hold and h + l * g < H[m]: H[m] = h + l * g; heapq.heappush(pq, (H[m], m))
    for _ in range(30):
        H.update({n: .5 * H[n] + .5 * sum(H[m] / max(l, 1) for m, l, _ in adj[n]) / sum(1 / max(l, 1) for _, l, _ in adj[n]) for n in H if n not in hold})
    slips.level.main = {n for r in F if not r['link'] for n in r['nodes']}; slips.level(slips.beside(F, gn, H), H, hold, SLOPE, C['steep'], log)
    for r in F: r['hs'] = [H[n] for n in r['nodes']]
    log('elevated roads', len(F), 'meet the ground at', len(ground), 'points'); return ground

def old_deck(x1):
    """The deck of the finished map as it is left after join_map.py has taken its turn away."""
    import struct
    raw = open(os.path.join(OUT, 'mirpur.dhk'), 'rb').read(); n = struct.unpack('<I', raw[4:8])[0]; H = json.loads(raw[8:8 + n])['arrays']; g = lambda k, t: np.frombuffer(raw, t, H[k]['n'], 8 + n + H[k]['o']).reshape(-1, 3)
    V, I = g('fV', 'f4'), g('fI', 'u4'); T = V[I]; T = T[(T[:, :, 0].mean(1) <= x1) & (T[:, :, 0].mean(1) > x1 - 60)]; return unary_union([Polygon(t).buffer(.02) for t in T[:, :, [0, 2]]])

def pieces(R, size=104., old=None):
    """Decks: every elevated road in pieces of about 100 m, so that a loop never lies over itself in one piece."""
    out = []; allp, allh = [], []
    for r in (r for r in R if r['fly']):
        P, h = np.asarray(r['p']), np.array(r['hs']); cum = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; L = cum[-1]; n = max(1, round(L / size)); s = np.arange(0, L + .01, 3.); allp.append(np.c_[np.interp(s, cum, P[:, 0]), np.interp(s, cum, P[:, 1])]); allh.append(np.interp(s, cum, h)); cuts = [0.]
        for i in range(1, n): j = int(np.searchsorted(cum, L * i / n)); cuts.append((cum[j - 1] + cum[j]) / 2)
        cuts.append(L)
        for a, b in zip(cuts, cuts[1:]):
            l = shapely.ops.substring(r['line'], a, b); t = np.arange(max(0, a - 24), min(L, b + 24) + .01, 3.); q = np.c_[np.interp(t, cum, P[:, 0]), np.interp(t, cum, P[:, 1])]; out.append(dict(r=r, line=l, poly=l.buffer(r['deck'], cap_style=2, quad_segs=6), t=cKDTree(q), h=np.interp(t, cum, h)))
    AP, AH = np.concatenate(allp), np.concatenate(allh); G3 = cKDTree(np.c_[AP, AH * 7])
    def hf(d):
        def f(p):
            p = np.atleast_2d(p); e, i = d['t'].query(p, k=min(3, len(d['h']))); w = 1 / (e + .3) ** 2; h0 = (w * d['h'][i]).sum(1) / w.sum(1); e, i = G3.query(np.c_[p, h0 * 7], k=6); w = np.where(np.abs(AH[i] - h0[:, None]) < 1.3, 1 / (e + .5) ** 2, 1e-9); return (w * AH[i]).sum(1) / w.sum(1)
        return f
    for d in out: d['hf'] = hf(d); d['mid'] = float(d['h'].mean())
    out.sort(key=lambda d: -d['r']['deck']); t = STRtree([d['poly'] for d in out]); full = [d['poly'] for d in out]
    for i, d in enumerate(out):  # where two decks of one height touch, the later one is cut
        for j in sorted(t.query(full[i], predicate='intersects')):
            if j >= i: continue
            x = d['poly'].intersection(out[j]['poly'])
            if x.is_empty or x.area < .05: continue
            c = np.array([x.representative_point().coords[0]])
            if abs(d['hf'](c)[0] - out[j]['hf'](c)[0]) < 2.2: d['poly'] = d['poly'].difference(out[j]['poly'])
        if old is not None and 'seam' in d['r'] and d['poly'].distance(old) < 14:  # the first piece reaches back under the old deck and is cut along its edge
            q = next(np.asarray(d['r']['p'][i]) for i in (0, -1) if Point(*d['r']['p'][i]).distance(old) < 2); o_ = np.asarray(d['line'].interpolate(12 if math.dist(d['line'].coords[0], q) < 1 else d['line'].length - 12).coords[0]); u = (q - o_) / math.dist(q, o_); d['poly'] = d['poly'].union(LineString([o_, q + u * 12]).buffer(d['r']['deck'], cap_style=2)).difference(old); d['at_old'] = old.buffer(.6)
        q = poly_list(d['poly'].buffer(-.04).buffer(.04, join_style=2), 1.5); d['parts'] = q
    return [d for d in out if d['parts']]

def deck_arrays(D, solid):
    from mapbox_earcut import triangulate_float64
    V, I, nV, S, SF, piers = [], [], 0, [], [], []; g = 12.; t = STRtree([d['poly'] for d in D])
    for i, d in enumerate(D): d['i'] = i
    for i, d in enumerate(D):
        near = [D[j] for j in t.query(d['poly'].buffer(1.2), predicate='intersects') if j != i]
        for poly in d['parts']:
            b = poly.bounds
            for ix in range(int(b[0] // g), int(b[2] // g) + 1):
                for iz in range(int(b[1] // g), int(b[3] // g) + 1):
                    for q in poly_list(poly.intersection(box(ix * g, iz * g, ix * g + g, iz * g + g)), .01):
                        rs = [shapely.get_coordinates(k)[:-1] for k in (q.exterior, *q.interiors)]; p = np.concatenate(rs); k = triangulate_float64(p, np.cumsum([len(k) for k in rs]).astype(np.uint32)); V.append(np.c_[p, d['hf'](p)]); I.append(k.astype(np.uint32) + nV); nV += len(p)
            for ri, ring_ in enumerate((poly.exterior, *poly.interiors)):
                p = shapely.get_coordinates(shapely.segmentize(ring_, 4.0)); h = d['hf'](p); m = (p[1:] + p[:-1]) / 2; hm = (h[1:] + h[:-1]) / 2; open_ = hm < .22; main_x = d['r']['express'] and not d['r']['link']; mid = np.zeros(len(m), bool)
                if 'at_old' in d: open_ |= shapely.contains(d['at_old'], shapely.points(m))
                for o in near:
                    w = shapely.distance(shapely.points(m), o['poly']) < .7
                    if w.any(): w[w] = np.abs(o['hf'](m[w]) - hm[w]) < 1.3; open_ |= w
                    if main_x and o['r']['express'] and not o['r']['link'] and o['r']['way'] != d['r']['way'] and o['i'] < i:  # the two directions of the expressway: a barrier between them
                        a_, b_ = (np.asarray(q['line'].coords[-1]) - np.asarray(q['line'].coords[0]) for q in (d, o)); mid |= w if a_ @ b_ < 0 else False
                if ring_.is_ccw != (ri == 0): p, h, open_, mid = p[::-1], h[::-1], open_[::-1], mid[::-1]
                S.append(np.c_[p[:-1, 0], h[:-1], p[:-1, 1], p[1:, 0], h[1:], p[1:, 1]]); SF.append(np.where(mid, 3, np.where(open_, 0, 1 if d['r']['express'] else 2)).astype(np.uint8))
    # piers: a beam across everything of one height, one column where no road runs, else two outside the road
    shapely.prepare(solid); free = lambda q: not solid.intersects(Point(*q).buffer(1.05)); lost = 0
    for d in D:
        L = d['line']; n = max(1, round(L.length / 34))
        for k in range(n):
            for ds in (0, 5, -5, 10, -10, 14, -14, None):
                s = np.clip((k + .5) * L.length / n + (ds or 0), .5, L.length - .5); c = np.array(L.interpolate(s).coords[0]); u = np.array(L.interpolate(min(L.length, s + 2)).coords[0]) - np.array(L.interpolate(max(0, s - 2)).coords[0]); u /= np.hypot(*u) + 1e-9; v = np.array([-u[1], u[0]]); h = float(d['hf'](c)[0])
                if h < 4.4: break
                a = b = 0.
                for sg in (1, -1):  # how far the deck goes to each side at this height
                    e = 1.
                    while e < 16 and any(o['poly'].distance(Point(*(c + v * sg * e))) < .3 and abs(o['hf'](c + v * sg * e)[0] - h) < .9 for o in [d] + [D[j] for j in t.query(Point(*(c + v * sg * e)).buffer(.4), predicate='intersects')]): e += .5
                    if sg > 0: b = e - .5
                    else: a = e - .5
                m = c + v * (b - a) / 2; w = a + b
                if any(math.hypot(m[0] - q[0], m[1] - q[1]) < 17 and abs(q[2] - h) < 2 for q in piers): break
                low = [o for o in (D[j] for j in t.query(Point(*m).buffer(1.4), predicate='intersects')) if o is not d and o['hf'](m)[0] < h - 2.4]  # another deck below: no column through it
                blocked = unary_union([o['poly'] for o in low]).buffer(1.2) if low else None; good = lambda o: free(m + v * o) and (blocked is None or not blocked.contains(Point(*(m + v * o))))
                off = next((o for o in sorted(np.arange(-w / 2 + 1.2, w / 2 - 1.1, .6), key=abs) if good(o)), None)
                if off is not None: piers.append((*m, h, math.atan2(-u[0], -u[1]), w, off, off)); break
                if ds is None:
                    l = next((o for o in np.arange(w / 2, 21, .6) if good(-o)), None); r = next((o for o in np.arange(w / 2, 21, .6) if good(o)), None)
                    if l and r and l + r < 34: piers.append((*m, h, math.atan2(-u[0], -u[1]), w, -l, r))
                    else: lost += 1
    V = np.concatenate(V); log('decks', len(D), 'pieces', nV, 'verts', sum(len(s) for s in SF), 'edge pieces,', len(piers), 'piers,', sum(q[5] != q[6] for q in piers), 'of them portals; no place for', lost, '; top', round(float(V[:, 2].max()), 1))
    return dict(dV=V[:, [0, 2, 1]].astype(np.float32).ravel(), dI=np.concatenate(I), dS=np.concatenate(S).astype(np.float32).ravel(), dSF=np.concatenate(SF), dP=np.array(piers, np.float32).ravel())

def turns(R, dom):
    """Where the edge of the map cuts a pair of one-way roads, the way out is joined to the way back."""
    e = dom.boundary; ends = []; n = 0
    for r in R:
        if not r['one'] or r['k'] not in SIDEW: continue
        for i, j in ((-1, -2), (0, 1)):
            q = r['p'][i]
            if r['nodes'][i] < 0 and r['nodes'][i] > -(10 ** 13) and e.distance(Point(*q)) < .5 and (r.get('seam') is None or r['nodes'][i] in r.get('open', ())): d = q - r['p'][j]; ends.append(dict(r=r, out=i == -1, q=q, d=d / (np.hypot(*d) + 1e-9), n=r['nodes'][i], h=r['layer'] if r['fly'] else 0))
    new = []
    far = 0; near_ = lambda a: min((math.dist(a['q'], b['q']) for b in ends if not b['out'] and b['h'] == a['h']), default=1e9)
    for a in sorted((a for a in ends if a['out']), key=near_):  # the closest pair first, so that turns lie inside one another and do not cross
        c = sorted((b for b in ends if not b['out'] and b['h'] == a['h'] and 'used' not in b and math.dist(a['q'], b['q']) < 150), key=lambda b: math.dist(a['q'], b['q']))
        if not c: log('  way out without a way back', a['r']['name'], a['q'].round()); continue
        b = c[0]; b['used'] = 1; m, h = (a['q'] + b['q']) / 2, (a['q'] - b['q']) / 2; g = np.hypot(*h); d = a['d']; i = 9100000 + n; n += 1
        # inside the map: both roads are cut back by the room the turn needs
        p = np.array([a['q'], *[m + h * math.cos(t) + d * (min(g, 6) + (7 * far if g > 50 else 0)) * math.sin(t) for t in np.linspace(0, math.pi, 9)[1:-1]], b['q']])
        w, dk = 6.5, 3.9
        if a['r']['fly']:  # on a raised way the turn is as wide as the decks it joins, first straight on, so that no end of a parapet stands in a lane
            w, dk = max(w, min(a['r']['w'], b['r']['w'])), max(dk, a['r']['deck'], b['r']['deck']); p = np.array([a['q'], a['q'] + d * 2, *[m + h * math.cos(t) + d * (2 + min(g, 5) * math.sin(t)) for t in np.linspace(0, math.pi, 9)[1:-1]], b['q'] + d * 2, b['q']])
        new.append(dict(a['r'], id=i, way=i, link=True, w=w, w0=w, p=p, line=LineString(p), nodes=[a['n'], *[-(i * 100 + j) for j in range(len(p) - 2)], b['n']], name='', bn='', deck=dk)); far += g > 50; log('  turn at the edge', a['r']['name'], a['q'].round(), 'over', round(2 * g), 'm')
    return R + new

def main():
    nm = sys.argv[1]; C = REG[nm]; jobs = int(sys.argv[sys.argv.index('--jobs') + 1]) if '--jobs' in sys.argv else 6
    sq = sorted({(x, z) for a, b, c, d in C['squares'] for x in range(a, c + 1) for z in range(b, d + 1)}, key=lambda c: (c[1], c[0])); land = unary_union([box(x * CH, z * CH, x * CH + CH, z * CH + CH) for x, z in sq]); b = land.bounds
    BM.OSM = os.path.join(OSM, nm); BM.MORE = []; BM.X0, BM.Z0, BM.X1, BM.Z1 = b; BM.BOX = box(*b)
    read = lambda n: json.load(gzip.open(os.path.join(BM.OSM, n + '.json.gz'), 'rt', encoding='utf8'))['elements']
    lines, areas, nodes = read('lines'), read('areas'), read('nodes'); old = pickle.load(open(os.path.join(ROOT, 'data', 'stage1.pkl'), 'rb')); K = json.load(open(os.path.join(HERE, nm + '_known.json'), encoding='utf8')) if os.path.exists(os.path.join(HERE, nm + '_known.json')) else dict(known=[], widths={}); log('data in', len(sq), 'squares')
    # ---- closed ground and the area where new roads may run
    shut = unary_union([rel_or_ring(e) for e in areas if e['id'] in C['shut']]).buffer(0).intersection(box(C['seam_x'], -9999, 99999, 99999)); dom = land.intersection(box(C['seam_x'], -9999, 99999, 99999)); fx, fz0, fz1 = C['fly_from']; tag = {e['id']: e.get('tags', {}) for e in lines}; S = None
    if C.get('south'): import seam_south; S = seam_south.Seam(C, land, lines, areas, old, OUT, ROOT, CH, xz, rel_or_ring, log); dom = S.dom; shut = S.closed()
    for e in lines:
        t = e.get('tags', {}); h = t.get('highway', '')
        if h.startswith('motorway'): t['highway'] = h.replace('motorway', 'trunk'); t['express'] = 1
    R = roads(lines); W = {r['id']: r for r in R}
    # elevated: bridges of the main roads that hang together for more than 230 m; short ones over a canal stay on the ground
    cand = [r for r in R if tag[r['id']].get('bridge') and tag[r['id']].get('bridge') != 'no' and r['k'] in SIDEW]; by = defaultdict(list); [by[n].append(r['id']) for r in cand for n in (r['nodes'][0], r['nodes'][-1])]; grp = {r['id']: r['id'] for r in cand}
    def root(i):
        while grp[i] != i: i = grp[i]
        return i
    for v in by.values():
        for i in v[1:]: grp[root(i)] = root(v[0])
    ln = defaultdict(float); [ln.__setitem__(root(r['id']), ln[root(r['id'])] + r['line'].length) for r in cand]
    for r in R:
        t = tag[r['id']]; r['way'] = r['id']; r['fly'] = r['id'] in grp and ln[root(r['id'])] > 230 or r['id'] in C.get('raise_', ()); r['express'] = bool(t.get('express'))
        if r['fly']: r['layer'] = max(1, min(3, C.get('layers', {}).get(r['id']) or int(t.get('layer') or 1))); r['w'] = r['w0'] = 7.4 if not r['link'] else 6.2; r['deck'] = 5.0 if r['express'] and not r['link'] else 4.35 if not r['link'] else 3.9
    out = []; R = S.roads(R) if S else R
    for r in R:
        k = dom
        if r['fly'] and r['line'].intersects(box(fx - 400, fz0, fx + 30, fz1)): k = dom.union(box(fx, fz0, 12 * CH, fz1))
        if 'was' in r: k = dom.union(box(*S.box[:2], S.kx, C['south']))  # an old street may bend back over the edge
        q = clip(r, k)
        if not (r['fly'] or (r['k'] in C['public'] and r['way'] not in C['private'] and tag[r['way']].get('access') not in ('no', 'private', 'permit'))): q = [y for x in q for y in clip(x, shapely.difference(k, shut))] if r['line'].intersects(shut) else q
        out += q
    # a one-way main road that would lead into the closed ground, or out of it, is left out
    e_ = shapely.difference(dom, shut).boundary.intersection(shut.buffer(1)); n_ = len(out); out = [r for r in out if not (r['one'] and r['k'] in SIDEW and not r['fly'] and any(e_.distance(Point(*r['p'][i])) < .3 for i in (0, -1)) and r['way'] in {q['id'] for q in W.values() if q['line'].intersects(shut)} and not (r['k'] in C['public'] and tag[r['way']].get('access') not in ('no', 'private', 'permit')))]; log('one-way stubs at the closed ground left out', n_ - len(out))
    R = out; ids = set()
    for r in R:
        while r['id'] in ids: r['id'] = r['id'] * 10 + 7
        ids.add(r['id'])
    log(len(R), 'road pieces, elevated', sum(r['fly'] for r in R), round(sum(r['line'].length for r in R if r['fly'])), 'm')
    # ---- houses
    B, tags = buildings(); c = shapely.get_coordinates(shapely.centroid(np.array(B, dtype=object))); ok = shapely.contains_xy(dom, c) & ~shapely.contains_xy(shut, c) & (~shapely.intersects(np.array(B, dtype=object), S.bare) if S else True); B = [b for b, o in zip(B, ok) if o]; tags = [t for t, o in zip(tags, ok) if o]; log(len(B), 'buildings'); BB = np.array(B, dtype=object)
    roomy.roomy(R, BB, log, tuned={int(k) for k in K['widths']}, edge=dom.boundary, loose={int(k): (v[0], v[1], None) for k, v in K.get('roomy', {}).items()}); G2 = [r for r in R if not r['fly']]; centre(G2, BB); fit_widths(R, BB)
    for r in R:
        if str(r['way']) in K.get('roomy', {}) and not r['fly']: q = K['roomy'][str(r['way'])]; r['side'] = q[2]; r['w'] = max(r['w'], q[3])  # [most for one direction, strip in the middle, footpath, least for one direction]
        if str(r['way']) in K['widths'] and not r['fly']: r['w'], r['side'] = K['widths'][str(r['way'])]
        if str(r['way']) in K['widths'] and not r['fly'] and r.get('gap', 99) < 40: r['w'] = min(r['w'], max(6.5, r['gap'] - 2.4))  # room for the planted strip between the two directions
        if r['fly']:
            r['w'] = r['w0']; k = K['widths'].get(str(r['way']))
            if k: r['w'] = min(k[0], 9.6) - (1.2 if r['express'] else .3); r['deck'] = k[0] / 2 + (.55 if r['express'] else .35)
    if nm == 'kuril': R = town.apart(R, SIDEW, log)
    # ---- the seam: ends at the old edge take over the old corner
    mir = D0 = None; import struct
    raw = open(os.path.join(OUT, 'mirpur.dhk'), 'rb').read(); hn = struct.unpack('<I', raw[4:8])[0]; H0 = json.loads(raw[8:8 + hn]); a = H0['arrays']['nXZ']; N0 = np.frombuffer(raw, 'f4', a['n'], 8 + hn + a['o']).reshape(-1, 2); near = np.where((N0[:, 0] > 2600) & (N0[:, 0] < 3060))[0]; nt = cKDTree(N0[near]); seam, fixed = {}, {}; miss = 0
    for r in R:
        for i in (0, -1):
            q = r['p'][i]; atf = r['fly'] and abs(q[0] - fx) < .1 and fz0 < q[1] < fz1
            if not (abs(q[0] - C['seam_x']) < .1 or atf): continue
            d, j = nt.query(q)
            if d > 9: miss += r['k'] not in ('path', 'footway', 'steps'); continue
            j = int(near[j]); n = r['nodes'][i]; seam[n] = j; r['p'] = np.array(r['p'], float); r['p'][i] = N0[j]; r['line'] = LineString(r['p']); r['seam'] = 1
            if r['fly']: fixed[n] = 8.2 if atf else 0.  # the old flyover goes on; the west end of the Mohakhali flyover comes down to the old street
    log('joined to old corners', len(seam), 'without one', miss)
    if S: seam, fixed = S.settle(R, K['widths']); S.metro(R, nodes, lambda e: ((e['lon'] - LO) * KX, -(e['lat'] - LA) * KZ))
    R = turns(town.prune(R, SIDEW, dom.boundary, log), dom); ground_ends = heights(R, C, fixed)
    # ---- surfaces, old streets of the squares that are built anew are taken along
    oldsq = box(2300, 2200, C['seam_x'], 3600); OR = [r for r in old['R'] if r['line'].intersects(oldsq) and not r['fly']]
    if S: OR = S.around()
    surf = lambda r, e=0: r['line'].buffer(r['w'] / 2 + e, cap_style=1, quad_segs=4); ground = [r for r in R if not r['fly']] + OR; small = ('unclassified', 'residential', 'living_street', 'service', 'pedestrian', 'track'); foot = ('path', 'footway', 'steps')
    main_ = [surf(r) for r in ground if r['k'] in SIDEW]; lane = [surf(r) for r in ground if r['k'] in small]; twin = [surf(r) for r in ground if r.get('gap', 99) < 40]; walk = [surf(r, r.get('side') if r.get('side') is not None else SIDEW[r['k']]) for r in ground if r['k'] in SIDEW] + [surf(r, r['side']) for r in ground if r['k'] not in SIDEW and (r.get('side') or 0) > .7]; path = [surf(r) for r in ground if r['k'] in foot]
    D = S.decks(pieces(R)) if S else pieces(R, old=old_deck(fx)); low = unary_union([Point(*p).buffer(r['deck'] + .6) for r in R if r['fly'] for p, h in zip(r['p'], r['hs']) if .35 < h < 4.7]); feet = unary_union([Point(*p).buffer(r['deck'] + 1.5) for r in R if r['fly'] for p, h in zip(r['p'], r['hs']) if h <= .35]); low = low.difference(feet); main_ += [Point(*p).buffer(r['deck']) for r in R if r['fly'] for p, h in zip(r['p'], r['hs']) if h <= .35]
    for x, z, a in C.get('open', ()): c_ = Point(x, z).buffer(a); main_ += [unary_union([low.intersection(c_), *[g for g in main_ if g.intersects(c_)]]).buffer(8).buffer(-8.02).intersection(c_)]; low = low.difference(c_)  # open squares, and the foot of the Mohakhali flyover: no median and no turn island
    main_, lane, walk = ([g if g.disjoint(low) else g.difference(low) for g in v] for v in (main_, lane, walk))
    A = dict(water=[], grass=[], pitch=[], dirt=[]); rails = [xz(e['geometry']) for e in lines if e.get('tags', {}).get('railway') == 'rail' and len(e['geometry']) > 1]; rails = [q for p in rails for q in getattr(LineString(p).intersection(land), 'geoms', [LineString(p).intersection(land)]) if q.length > 20]
    for e in areas + [e for e in lines if e.get('tags', {}).get('waterway')]:
        t = e.get('tags', {}); k = area_kind(t)
        if t.get('waterway') in ('canal', 'river', 'stream', 'drain') and e.get('geometry') and not k:
            l = LineString(xz(e['geometry'])) if len(e['geometry']) > 1 else None
            if l is not None and l.intersects(land): A['water'].append(l.buffer({'river': 14, 'canal': 5}.get(t['waterway'], 1.6)))
        if not k: continue
        try: g = rel_or_ring(e)
        except Exception as x: log('area skipped', e['id'], x); continue
        if g is not None and not g.is_empty and g.intersects(land): A[k].append(simp(g, .4))
    if S: shut = S.shut; A['grass'].append(S.quiet)
    A['dirt'] += [l.buffer(3.4, cap_style=2) for l in rails]; wide = unary_union([r['line'].buffer(r['w'] / 2 + SIDEW.get(r['k'], .5) + 1.4) for r in ground if r['line'].intersects(shut.buffer(20))]); lost = shut.intersection(land).difference(wide); shutp = [simp(g, .5) for g in poly_list(lost.buffer(-1).buffer(1, join_style=2), 300)]; A['grass'] += shutp; log({k: len(v) for k, v in A.items()}, 'closed ground', len(shutp), 'pieces; rails', round(sum(l.length for l in rails)), 'm')
    # ---- houses cut out of the roads (as in build_map.main)
    arr = BB.copy(); rail_ = [l.buffer(3.8) for l in rails]; hard = np.array(main_ + lane + rail_ + poly_list(low, 1), dtype=object); ht = STRtree(hard); by = {}; keep = np.ones(len(arr), bool)
    for b_, r in zip(*ht.query(arr, predicate='intersects')): by.setdefault(b_, []).append(r)
    ps = np.array([surf(r, min(FREE, SIDEW[r['k']])) for r in ground if r['k'] in SIDEW], dtype=object); byw = {}
    for b_, r in zip(*STRtree(ps).query(arr, predicate='intersects')): byw.setdefault(b_, []).append(r); by.setdefault(b_, [])
    for b_, rs in by.items():
        g = arr[b_].difference(unary_union(list(hard[rs])).buffer(.12)) if rs else arr[b_]
        if b_ in byw:
            h = g.difference(unary_union(list(ps[byw[b_]])))
            if max((k.area for k in poly_list(h, 6)), default=0) > .75 * g.area: g = h
        q = poly_list(g, 6)
        if not q or max(k.area for k in q) < .42 * arr[b_].area: keep[b_] = False; continue
        q = poly_list(max(q, key=lambda k: k.area).buffer(-.35).buffer(.35, join_style=2), 6)
        if not q: keep[b_] = False; continue
        arr[b_] = Polygon(max(q, key=lambda k: k.area).exterior)
    arr = arr[keep]; tags = [t for t, k in zip(tags, keep) if k]; arr = shapely.simplify(arr, .18, preserve_topology=True); arr = np.array([shapely.geometry.polygon.orient(g, 1.0) for g in arr], dtype=object); BM.KNOWN = [tuple(k) for k in K['known']]; lv, ty, db, dm = classify(list(arr), tags, R); arr, lv, ty, db, dm, TY = town.dress(arr, lv, ty, db, dm, BM.TYPES); log('removed for roads', int((~keep).sum()))
    # nothing grows through a deck: houses below one are lower than it, or go
    dk = STRtree([d['poly'] for d in D]); gone = np.zeros(len(arr), bool)
    for b_, j in zip(*dk.query(arr, predicate='intersects')):
        h = float(D[j]['hf'](np.array(arr[b_].centroid.coords[0]))[0]); f = int((h - 2.4) // 3.2)
        if arr[b_].intersection(D[j]['poly']).area > .06 * arr[b_].area and f < lv[b_]:
            if f < 1 or lv[b_] > 5: gone[b_] = True
            else: lv[b_] = f
    log('houses in the way of a deck', int(gone.sum())); arr, lv, ty, db, dm = (v[~gone] for v in (arr, lv, ty, db, dm))
    oc = shapely.get_coordinates(shapely.centroid(old['arr'])); o = np.where((oc[:, 0] < C['seam_x']) & np.isin(np.floor(oc / CH).astype(int) @ [1000, 1], [x * 1000 + z for x, z in sq]))[0]; arr = np.r_[arr, old['arr'][o]]; lv, ty, db, dm = (np.r_[a, old[k][o]] for a, k in ((lv, 'lv'), (ty, 'ty'), (db, 'db'), (dm, 'dm'))); log('old houses taken along', len(o))
    lane += town.yards(nm, 'lane'); [A[k].extend(town.yards(nm, k)) for k in ('grass', 'dirt')]
    if S: arr, lv, ty, db, dm, TY = S.along(arr, lv, ty, db, dm, TY, sq)
    # open plots beside the main roads (town.fill): grass, car parks, sites, sheds, houses
    used = unary_union([*main_, *lane, *walk, *path, *[g for k in A for g in A[k]], *[d['poly'].buffer(3) for d in D], *[l.buffer(9) for l in rails], shut]); used = used.union(S.bare) if S else used
    G_, hs, ptr, pwl = town.fill(nm, dom.buffer(-6), ground, surf, SIDEW, used, arr, lv, TY, db, dm, log); [A[k].extend(G_[k]) for k in ('grass', 'dirt')]; lane += G_['lane']
    if hs:
        hs = [q for q in hs if q[0].is_valid and q[0].area > 30]; arr = np.r_[arr, np.array([shapely.geometry.polygon.orient(q[0], 1.0) for q in hs], dtype=object)]; lv = np.r_[lv, [q[1] for q in hs]].astype(np.uint8); ty = np.r_[ty, [TY.index(q[2]) for q in hs]].astype(ty.dtype); db = np.r_[db, [q[3] for q in hs]]; dm = np.r_[dm, np.full(len(hs), 30., float) if np.ndim(dm) == 1 else np.zeros((len(hs),) + np.shape(dm)[1:])]
    # a house whose corner still stands in a deck steps back from it; one that stands under it for the most part becomes lower, or goes
    back = low_ = 0; gone = np.zeros(len(arr), bool)
    for b_, j in zip(*dk.query(arr, predicate='intersects')):
        x = arr[b_].intersection(D[j]['poly'].buffer(.4))
        if x.area < .05 or gone[b_]: continue
        h = float(D[j]['hf'](np.array(x.representative_point().coords[0]))[0])
        if lv[b_] * 3.2 < h - 2.2: continue
        q = max(poly_list(arr[b_].difference(D[j]['poly'].buffer(.8, join_style=2)).buffer(-.3, join_style=2).buffer(.3, join_style=2), 1) or [Polygon()], key=lambda g_: g_.area); f = int((h - 2.4) // 3.2)
        if q.area > max(30, .5 * arr[b_].area): arr[b_] = shapely.geometry.polygon.orient(simp(Polygon(q.exterior), .1), 1.0); back += 1
        elif f >= 1 and lv[b_] <= 6: lv[b_] = f; low_ += 1
        else: gone[b_] = True
    arr, lv, ty, db, dm = (v[~gone] for v in (arr, lv, ty, db, dm)); log('houses in a deck: moved back', back, 'made lower', low_, 'gone', int(gone.sum()))
    role, own, _ = wall_roles(arr, np.array(main_ + lane, dtype=object), np.array(main_ + walk, dtype=object)); log(len(arr), 'houses, wall roles', np.bincount(role))
    # a wall that looks at a main road over an open forecourt is a front too (role 2), or bathroom pipes and bare plaster look at the road
    p_ = [shapely.get_coordinates(q.exterior)[:-1] for q in arr]; q_ = np.concatenate([np.roll(v, -1, 0) for v in p_]); p_ = np.concatenate(p_); d_ = q_ - p_; l_ = np.hypot(*d_.T) + 1e-9; m_ = np.where((role == 1) & (l_ > 4))[0]; c_ = (p_[m_] + q_[m_]) / 2; n_ = np.c_[d_[m_, 1], -d_[m_, 0]] / l_[m_, None]
    ray = shapely.linestrings(np.stack([c_ + n_ * .4, c_ + n_ * 24], 1)); hit = np.full(len(m_), 99.); a_, b_ = STRtree(np.array(main_, dtype=object)).query(ray, predicate='intersects'); np.minimum.at(hit, a_, shapely.distance(shapely.points(c_[a_]), shapely.intersection(ray[a_], np.array(main_, dtype=object)[b_])))
    w_ = shapely.linestrings(np.stack([c_ + n_ * .4, c_ + n_ * np.maximum(.5, np.minimum(hit, 24.))[:, None]], 1)); a_, _ = STRtree(arr).query(w_, predicate='intersects'); ok = hit < 90; ok[a_] = False; role[m_[ok]] = 2; log('walls that see a main road over a forecourt', int(ok.sum()))
    if S: import green_south; GR = green_south.green(areas, rel_or_ring, xz, R, surf, arr, main_, lane, walk, path, low, A, D, S, dom, log); A['grass'] += GR['grass']; path = path + GR['path']
    g = dict(low=[low], main=main_, lane=lane, twin=twin, walk=walk, path=path, fly=[r['line'] for r in R if r['fly']], **A)
    from multiprocessing import Pool
    with Pool(jobs, init_worker, (g,)) as p: res = dict(p.imap_unordered(ground_chunk, sq, chunksize=6))
    log('ground', sum(len(v) for v in res.values()), 'pieces', sum(shapely.get_num_coordinates(q) for v in res.values() for _, q in v), 'points'); res = S.ground(res, poly_list) if S else res
    solid = unary_union(main_ + lane + [l.buffer(2.6) for l in rails]); decks = deck_arrays(D, solid)
    # clearance where one elevated road crosses another or a road
    F = [r for r in R if r['fly']]; bad = []
    for i, r in enumerate(F):
        for q in F[i + 1:]:
            if set(r['nodes']) & set(q['nodes']) or not r['line'].crosses(q['line']): continue
            for x in shapely.get_coordinates(r['line'].intersection(q['line'])): h = [float(np.interp(l['line'].project(Point(*x)), np.r_[0, np.cumsum(np.hypot(*np.diff(l['p'], axis=0).T))], l['hs'])) for l in (r, q)]; bad += [(x.round().tolist(), r['way'], q['way'], [round(v, 1) for v in h])] if abs(h[0] - h[1]) < 5.6 else []
    log('crossings of elevated roads with less than 5.6 m between them', len(bad)); [print('   ', b_) for b_ in bad]
    # plain walls round the closed ground, not along the edge of the squares, not through a road, water or a low deck; a tree behind them every 15 m where a main road passes
    no = unary_union([land.boundary.buffer(1.5), shapely.unary_union(main_ + lane).buffer(.4), low.buffer(1), *[l.buffer(3) for l in rails]] + [g for g in A['water']]); ws = [l for g in shutp for l in getattr(g.boundary.difference(no), 'geoms', [g.boundary.difference(no)]) if l.length > 4]; big_ = unary_union([r['line'] for r in ground if r['k'] in ('trunk', 'primary', 'secondary')]).buffer(45); shapely.prepare(big_); rnd = np.random.RandomState(5); trees = []; shutu = unary_union(shutp); shapely.prepare(shutu)
    for l in ws:
        for s in np.arange(6, l.length, 15):
            p = l.interpolate(s + rnd.uniform(-4, 4)); q = l.interpolate(min(l.length, s + 5)); u = np.array([q.x - p.x, q.y - p.y]); u /= np.hypot(*u) + 1e-9; d = rnd.uniform(3.5, 9)
            for sg in (1, -1):
                t = Point(p.x - u[1] * d * sg, p.y + u[0] * d * sg)
                if shutu.contains(t.buffer(2.4)) and big_.contains(t): trees.append((t.x, t.y, rnd.uniform(7, 12.5))); break
    log('walls', round(sum(l.length for l in ws)), 'm, trees behind them', len(trees))
    pw, pt = town.plots(arr, ty, TY, [r for r in R if not r['fly']], surf, unary_union(main_ + walk), unary_union(A['water']), unary_union([w.buffer(6) for w in pwl]) if pwl else None); trees += pt + town.yard_trees(nm) + ptr; pw = pw + [shapely.ops.substring(w, w.length * i / 4, w.length * (i + 1) / 4) for w in pwl for i in range(4)]; qf = S.fence(unary_union(main_ + walk), no) if S else []
    gf = GR['fence'] if S else []; trees += GR['trees'] if S else []
    xr = unary_union(main_ + lane).buffer(.6)
    o_ = dict(walls=[shapely.get_coordinates(l) for l in ws + pw + qf + [q for _, q in gf]], wkind=[0] * len(ws) + [1] * len(pw) + [2] * len(qf) + [k for k, _ in gf], types=TY, trees=np.array(trees), R=R, arr=arr, lv=lv, ty=ty, role=role, own=own, db=db, dm=dm, res=res, cs=sq, shut=shutp, decks=decks, seam=seam, rails=[(shapely.get_coordinates(q), f) for l in rails for g_, f in ((l.difference(xr), 0), (l.intersection(xr), 1)) for q in getattr(g_, 'geoms', [g_]) if q.length > .5], nodes=nodes, bounds=b)
    if S: x_, o_['rails'], o_['nodes'] = S.extra(o_['rails'], nodes, lambda e: ((e['lon'] - LO) * KX, -(e['lat'] - LA) * KZ)); o_.update(x_)
    import clear_walls; clear_walls.clear(o_)  # no plot wall in a roadway
    pickle.dump(o_, open(os.path.join(os.environ.get('REGION_OUT') or os.path.join(ROOT, 'assets', 'map'), f'region_{nm}.pkl'), 'wb')); log('saved')
if __name__ == '__main__': main()
