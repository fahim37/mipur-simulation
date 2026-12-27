"""assets/map/mirpur.dhk (stays as it is) + region_<name>.pkl ... -> assets/map/dhaka.dhk, what the game loads.
python tools/map/join_map.py kuril
Every number of the old map (squares, houses, corners, roads) stays; what is new comes after it. `cMap` says for each square of the whole rectangle which slot holds it, -1 = no map there; a region's square replaces an old one."""
import pickle, struct, re
from build_map import *
from scipy.spatial import cKDTree
raw = open(os.path.join(OUT, 'mirpur.dhk'), 'rb').read(); n = struct.unpack('<I', raw[4:8])[0]; H = json.loads(raw[8:8 + n]); T = dict(f32='f4', u32='u4', i16='i2', u8='u1', i8='i1', u16='u2'); A = {k: np.frombuffer(raw, T[a['t']], a['n'], 8 + n + a['o']) for k, a in H['arrays'].items()}; meta = {k: v for k, v in H.items() if k != 'arrays'}
i16 = lambda v: np.clip(np.round(v), -32768, 32767).astype(np.int16); tr = open(os.path.join(HERE, 'pack_map.py'), encoding='utf8').read(); TR = eval(next(l for l in tr.splitlines() if l.startswith('TR = '))[5:])
for k in ('poiXZ', 'ptSignal', 'ptStop', 'ptCross', 'ptTree'): A[k] = A[k].astype(np.float32)  # 16 bits do not reach beyond 4.7 km
slot = {(H['cx0'] + i % H['nx'], H['cz0'] + i // H['nx']): i for i in range(H['nx'] * H['nz'])}; K = len(slot); names = {tuple(v): i for i, v in reversed(list(enumerate(meta['names'])))}
A.update(dV=np.zeros(0, 'f4'), dI=np.zeros(0, 'u4'), dS=np.zeros(0, 'f4'), dSF=np.zeros(0, 'u1'), dP=np.zeros(0, 'f4'), rXZ=np.zeros(0, 'f4'), rN=np.zeros(0, 'u2'), rR=np.zeros(0, 'u1'), wXZ=np.zeros(0, 'f4'), wN=np.zeros(0, 'u2'), wT=np.zeros(0, 'f4'), wK=np.zeros(0, 'u1')); bounds = list(meta['bounds']); eo = np.r_[0, np.cumsum(A['eN'].astype(int))]; P0 = A['eXZ'].reshape(-1, 2); add = lambda k, v: A.__setitem__(k, np.concatenate([A[k], np.asarray(v).astype(A[k].dtype).ravel()]))
# the turn at the end of the old flyover: its deck, its parapet and its road go
dead = [e for e in range(len(A['eN'])) if A['eF'][e] & 2 and P0[eo[e]:eo[e + 1], 0].min() > 3051.9]; V = A['fV'].reshape(-1, 3); I = A['fI'].reshape(-1, 3); A['fI'] = I[~(V[I, 0].mean(1) > 3052)].ravel(); S = A['fS'].reshape(-1, 6); ok = (S[:, 0] + S[:, 3]) / 2 < 3051.95; log('old turn: road', dead, 'triangles', len(I) - len(A['fI']) // 3, 'edge pieces', int((~ok).sum())); A['fS'] = S[ok].ravel(); A['fSF'] = A['fSF'][ok]
ARG = sys.argv[1:]; TO = ARG[ARG.index('--out') + 1] if '--out' in ARG else os.path.join(OUT, 'dhaka.dhk'); ARG = ARG[:ARG.index('--out')] if '--out' in ARG else ARG; load_ = lambda q: pickle.load(open(os.path.join(os.environ.get('REGION_OUT') if os.environ.get('REGION_OUT') and os.path.exists(os.path.join(os.environ['REGION_OUT'], f'region_{q}.pkl')) else OUT, f'region_{q}.pkl'), 'rb')); TAKES = [load_(q)['takes'] for q in ARG if q == 'dhaka']  # what the later region takes out of the earlier one
def type_index(names, used, T, near=9):
    """Numbers of a region's house types in the joined list T, which grows. The number is one byte in the map, so there is room for 255: a paint that differs by less than `near` steps from one of the same front takes that one, types without a house stay out."""
    o = np.zeros(len(names), int); rgb = lambda t: [int(t[-6:][k:k + 2], 16) for k in (0, 2, 4)]
    for i, t in enumerate(names):
        if i not in used: continue
        if t not in T:
            c = [(max(abs(a - b) for a, b in zip(rgb(t), rgb(q))), j) for j, q in enumerate(T) if q.count(':') == 2 and q.rsplit(':', 1)[0] == t.rsplit(':', 1)[0]] if t.count(':') == 2 else []; d, j = min(c, default=(99, 0))
            if d < near: o[i] = j; continue
            T.append(t)
        o[i] = T.index(t)
    assert len(T) <= 255, f'{len(T)} house types, one byte holds 255'; return o
FLY, GROUND, RAILS = [], [], []  # for deck_mesh.py: number of every piece of a raised way with its deck, streets and tracks that must stay free of piers
for nm in ARG:
    D = load_(nm); cs = D['cs']; ix = {tuple(c): i for i, c in enumerate(cs)}; b = D['bounds']; bounds = [min(bounds[0], b[0]), min(bounds[1], b[1]), max(bounds[2], b[2]), max(bounds[3], b[3])]
    gk, gr, gn, gx, st = [], [], [], [], []
    for c in cs:
        for k, q in D['res'][tuple(c)]:
            q = shapely.geometry.polygon.orient(q, 1.0); rs = [q.exterior, *q.interiors]; gk.append(k); gr.append(len(rs))
            for r in rs: p = shapely.get_coordinates(r)[:-1] - (c[0] * CH, c[1] * CH); gn.append(len(p)); gx.append(p)
        st.append(len(gk))
    add('gStart', np.array(st) + A['gStart'][-1]); add('gKind', gk); add('gRings', gr); add('gLen', gn); add('gXZ', i16(np.concatenate(gx) * 64))
    # shops and services, points
    ns = D['nodes']; xzn = lambda e: ((e['lon'] - LO) * KX, -(e['lat'] - LA) * KZ); inr = lambda q: (math.floor(q[0] / CH), math.floor(q[1] / CH)) in ix; poi = []
    for e in ns:
        t = e.get('tags', {}); v = t.get('shop') or t.get('amenity') or t.get('office')
        if v and v not in ('toilets', 'bench', 'waste_disposal', 'waste_dump_site', 'water_point', 'drinking_water', 'parking', 'waste_basket', 'vending_machine') and inr(xzn(e)): poi.append((*xzn(e), next(i for i, (_, r) in enumerate(TR) if re.search(r, v))))
    poi = np.array(poi); poi = poi[cKDTree(A['poiXZ'].reshape(-1, 2) / 4).query(poi[:, :2])[0] > 1]; add('poiXZ', np.round(poi[:, :2] * 4)); add('poiT', poi[:, 2])
    for k, f in dict(ptSignal=('highway', 'traffic_signals'), ptStop=('highway', 'bus_stop'), ptCross=('highway', 'crossing'), ptTree=('natural', 'tree')).items():
        q = np.array([xzn(e) for e in ns if e.get('tags', {}).get(f[0]) == f[1] and inr(xzn(e))]).reshape(-1, 2); q = q[cKDTree(A[k].reshape(-1, 2) / 7).query(q)[0] > 1] if len(q) else q; add(k, np.round(q * 7)); log(nm, k, len(q))
    meta['fuel'] += [[round(v, 1) for v in xzn(e)] for e in ns if e.get('tags', {}).get('amenity') == 'fuel' and inr(xzn(e))]; ZR = dict(suburb=3, quarter=2, neighbourhood=1, locality=1, village=2, city_block=0); have = [(z[0], z[2], z[3]) for z in meta['zones']]
    meta['zones'] += [[name(e['tags']), e['tags'].get('name:bn') or e['tags'].get('name', ''), *(round(v) for v in xzn(e)), ZR.get(e['tags']['place'], 1)] for e in ns if 'place' in e.get('tags', {}) and name(e['tags']) and inr(xzn(e)) and not any(name(e['tags']) == h[0] and math.dist(xzn(e), h[1:]) < 400 for h in have)]
    # houses
    arr, own, role = D['arr'], D['own'], D['role']; cen = shapely.get_coordinates(shapely.centroid(arr)); cid = np.array([ix.get((int(x), int(z)), -1) for x, z in np.floor(cen / CH)]); order = np.lexsort((np.arange(len(arr)), cid)); order = order[cid[order] >= 0]; off = np.r_[0, np.cumsum(np.bincount(own, minlength=len(arr)))]
    kt = cKDTree(poi[poi[:, 2] != 19][:, :2]); near = np.array([len(q) for q in kt.query_ball_point(cen, 26)]); shop = np.where(D['db'] < 34, 3, np.where((D['dm'] < 26) | (near > 5), 2, np.where(near > 0, 1, 0))); bn, bx, br = [], [], []
    for i in order:
        p = shapely.get_coordinates(arr[i].exterior)[:-1]; r = role[off[i]:off[i + 1]]; c = np.array(cs[cid[i]])
        if len(p) > 250: p = p[::len(p) // 125 + 1]; r = np.ones(len(p), np.uint8)
        bn.append(len(p)); bx.append(p - c * CH); br.append(r)
    add('bStart', np.cumsum(np.bincount(cid[order], minlength=len(cs))) + A['bStart'][-1]); add('bN', bn); add('bXZ', i16(np.concatenate(bx) * 32)); add('bRole', np.concatenate(br)); add('bLv', D['lv'][order]); T0 = meta['btypes'] = list(meta['btypes']); add('bTy', type_index(D['types'], set(D['ty'][order].tolist()), T0)[D['ty'][order]]); add('bShop', shop[order])
    for i, c in enumerate(cs): slot[tuple(c)] = K + i
    K += len(cs)
    # roads
    R = [r for r in D['R'] if r['k'] not in ('path', 'footway', 'steps', 'pedestrian')]; cnt = {}
    for t in TAKES:
        if nm in t: import seam_south; R = [r for r in R if r['way'] not in t[nm]['roads']]; D['decks'] = seam_south.open_decks(D['decks'], t[nm])
    for r in R:
        for v in r['nodes']: cnt[v] = cnt.get(v, 0) + 1
        for v in (r['nodes'][0], r['nodes'][-1]): cnt[v] = cnt.get(v, 0) + 1
    GROUND += [(np.asarray(r['p'], float), float(r['w']), r['k']) for r in R if not r['fly']]; RAILS += [np.asarray(l, float) for l, _ in D['rails']]
    n0 = len(A['nXZ']) // 2; nid = dict(D['seam']); NP_, E = [], []
    if D.get('join'): jt = cKDTree(A['nXZ'].reshape(-1, 2)); q_ = [(v, *jt.query(q)) for v, q in D['join'].items()]; nid.update({v: int(j) for v, _, j in q_}); log(nm, 'corners of the region before', len(q_), 'largest gap', round(max(d for _, d, _ in q_), 2), 'm'); assert max(d for _, d, _ in q_) < 1, 'build this region again: the one before has changed'
    def node(v, p):
        if v not in nid: nid[v] = n0 + len(NP_); NP_.append(p)
        return nid[v]
    for r in R:
        if len(r['nodes']) != len(r['p']): log('road without corners', r['id']); continue
        key = (r['name'], r['bn'] or ''); names.setdefault(key, len(names)); i0 = 0; p = np.asarray(r['p'])
        for i in range(1, len(p)):
            if cnt[r['nodes'][i]] > 1 or i == len(p) - 1: E.append((node(r['nodes'][i0], p[i0]), node(r['nodes'][i], p[i]), KIND.index(r['k']), (1 if r['one'] else 0) | (34 if r['fly'] else 0) | (4 if r['round'] else 0) | (8 if r['link'] else 0) | (16 if r['k'] in SIDEW else 0), min(255, int(r['w'] * 10)), names[key], p[i0:i + 1], r['hs'][i0:i + 1] if r['fly'] else [0] * (i + 1 - i0), r)); i0 = i
    add('nXZ', np.array(NP_)); new = E[len(dead):]; eo = np.r_[0, np.cumsum(A['eN'].astype(int))]; XZ = [A['eXZ'][eo[e] * 2:eo[e + 1] * 2] for e in range(len(A['eN']))]; HH = [A['eH'][eo[e]:eo[e + 1]] for e in range(len(A['eN']))]; F = {k: A[k].copy() for k in ('eA', 'eB', 'eK', 'eF', 'eW', 'eName', 'eN')}
    for e, q in zip(dead, E): (F['eA'][e], F['eB'][e], F['eK'][e], F['eF'][e], F['eW'][e], F['eName'][e]), F['eN'][e], XZ[e], HH[e] = q[:6], len(q[6]), q[6].ravel(), q[7]
    n_ = len(A['eN']); FLY += [(dead[j] if j < len(dead) else n_ + j - len(dead), dict(way=q[8]['way'], deck=float(q[8]['deck']), x=bool(q[8]['express']), link=bool(q[8]['link']))) for j, q in enumerate(E) if q[8]['fly']]
    A.update(F); dead = []; A['eXZ'] = np.concatenate([*XZ, *[q[6].ravel() for q in new]]).astype('f4'); A['eH'] = np.concatenate([*HH, *[q[7] for q in new]]).astype('f4')
    for j, k in enumerate(('eA', 'eB', 'eK', 'eF', 'eW', 'eName')): add(k, [q[j] for q in new])
    add('eN', [len(q[6]) for q in new]); d = D['decks']; add('dI', d['dI'] + len(A['dV']) // 3); [add(k, d[k]) for k in ('dV', 'dS', 'dSF', 'dP')]; add('rXZ', np.concatenate([l for l, _ in D['rails']])); add('rN', [len(l) for l, _ in D['rails']]); add('rR', [f for _, f in D['rails']]); add('wXZ', np.concatenate(D['walls'])); add('wN', [len(l) for l in D['walls']]); add('wK', D['wkind']); add('wT', D['trees']); meta['closed'] += [[round(float(v), 1) for v in shapely.get_coordinates(g.exterior)[:-1].ravel()] for g in D['shut']]
    if 'metro' in D: A['mXZ'] = D['metro']; meta['stations'] = sorted(D['halts'] + [dict(q, s=round(q['s'] + D['metro_ds'], 2)) for q in meta['stations']], key=lambda q: q['s'])  # plain stations further down the line
    log(nm, len(cs), 'squares', len(order), 'houses', len(NP_), 'corners', len(E), 'road pieces', len(poi), 'shops')
c = np.array(list(slot)); cx0, cz0 = c.min(0); nx, nz = c.max(0) - (cx0, cz0) + 1; M = np.full(nx * nz, -1, np.int16)
for (x, z), i in slot.items(): M[(z - cz0) * nx + x - cx0] = i
A['cMap'] = M; meta.update(cx0=int(cx0), cz0=int(cz0), nx=int(nx), nz=int(nz), bounds=[float(v) for v in bounds], names=[list(k) for k, _ in sorted(names.items(), key=lambda q: q[1])]) if len(set(names.values())) == len(names) else None
import old_deck, deck_mesh; old_deck.build(A, log); BUILT = deck_mesh.built_(A, slot, CH)
deck_mesh.rebuild(A, FLY, GROUND, RAILS, log, built=BUILT); deck_mesh.houses(A, meta, slot, CH, log); old_deck.feet(A, slot, CH, log)
from open_ramps import open_ramps; open_ramps(A, bounds, log)
assert len(meta['names']) == max(names.values()) + 1, 'names'; size = write_dhk(TO, A, meta); import gzip as gz; log('dhaka.dhk', round(size / 1e6, 2), 'MB, gzip', round(len(gz.compress(open(TO, 'rb').read(), 6)) / 1e6, 2)); print({k: f'{v.nbytes // 1024}K' for k, v in A.items() if v.nbytes > 60000})
