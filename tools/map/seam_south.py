"""The seams of region `dhaka` (Agargaon to Dhaka University): in the north it goes on from the finished map, in the north-east from region kuril. Called by build_region.py where C['south'] is set, and by join_map.py.
North: whatever piece of an old street the finished map has in its road net stays there; the rest of that street, with the same corners, width and place, comes from here. North of `z` the ground and the houses are the old ones.
Kuril: both regions cut at the same line, so the ends meet; the turn that kuril made there goes. Build kuril first, then dhaka."""
import json, math, os, pickle, struct
from collections import Counter
import numpy as np, shapely
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from shapely.strtree import STRtree
from scipy.spatial import cKDTree
FOOT = ('path', 'footway', 'steps', 'pedestrian')

def exact(f, r, q, i):
    """Height of a deck near a seam: from its own line, so that both decks meet without a step."""
    P, h = (np.asarray(r['p']), np.array(r['hs'])) if i == 0 else (np.asarray(r['p'])[::-1], np.array(r['hs'])[::-1]); cum = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; n = int(np.searchsorted(cum, 30)) + 1; u = P[n - 1] - P[0]; u = u / np.hypot(*u)
    def g(p): p = np.atleast_2d(p); a = (p - q) @ u; w = np.clip((a - 6) / 18, 0, 1); return w * f(p) + (1 - w) * np.interp(a, cum, h)
    return g

TWIN = {343016048, 1055297794}  # Khamar Bari Road at Farmgate: both carriageways go east, the metro stands between them
class Seam:
    def __init__(self, C, land, lines, areas, old, out, root, ch, xz, ring, log):
        self.C, self.old, self.ch, self.log, self.root = C, old, ch, log, root; self.z = C['south']; ku_ = os.path.join(os.environ.get('REGION_OUT', ''), 'region_kuril.pkl'); self.ku = pickle.load(open(ku_ if os.environ.get('REGION_OUT') and os.path.exists(ku_) else os.path.join(root, 'assets', 'map', 'region_kuril.pkl'), 'rb'))
        self.kland = unary_union([box(x * ch, z * ch, x * ch + ch, z * ch + ch) for x, z in self.ku['cs']]); self.kx = 2650.; own = land.difference(self.kland).union(land.intersection(box(-9999, -9999, self.kx, 99999))); self.dom = own.buffer(0)
        raw = open(os.path.join(out, 'mirpur.dhk'), 'rb').read(); n = struct.unpack('<I', raw[4:8])[0]; H = json.loads(raw[8:8 + n]); a = H['arrays']['nXZ']; self.N0 = np.frombuffer(raw, 'f4', a['n'], 8 + n + a['o']).reshape(-1, 2).astype(float); self.t0 = cKDTree(self.N0); self.box = H['bounds']
        # closed ground: by number, by corners, and the faces between main roads that hold a point
        main = [LineString(xz(e['geometry'])) for e in lines if e.get('tags', {}).get('highway', '').split('_')[0] in ('trunk', 'primary', 'secondary') and len(e['geometry']) > 1]; faces = list(shapely.get_parts(shapely.polygonize([unary_union(main + [land.boundary])]))); face = lambda p: next(f for f in faces if f.contains(Point(*p)))
        A = {e['id']: e for e in areas}; g = [ring(A[i]) for i in C['shut']] + [Polygon(p) for p in C['shut_xy']] + [face(p) for p in C['shut_face']]; low = box(-9999, self.z, 99999, 99999)
        self.shut = unary_union(g).intersection(low).intersection(land).buffer(0); self.quiet = unary_union([face(p) for p in C['quiet']]).intersection(low).buffer(0); self.bare = unary_union([ring(A[i]) for i in C['bare']] + [Point(x, z).buffer(3) for x, z in C['drop']]).buffer(0)
    def closed(self): return self.shut.union(self.quiet)
    def roads(self, R):
        """Streets that the finished map has too: only what its road net does not hold, with the old corners."""
        O = [r for r in self.old['R'] if r['k'] not in FOOT and len(r['p']) == len(r['nodes'])]; cnt = Counter(); W = {r['id']: r for r in R}; X0, Z0, X1, Z1 = self.box; self.was, self.held, new, seen = {}, [], [], set()
        for r in O: cnt.update(r['nodes']); cnt.update((r['nodes'][0], r['nodes'][-1]))
        for r in self.old['R']:
            if len(r['p']) == len(r['nodes']): self.was.update({v: np.asarray(q, float) for v, q in zip(r['nodes'], r['p'])})
        for r in O:
            q = W.get(r['id'])
            if q is None: continue
            seen.add(r['id']); p = np.asarray(r['p'], float); i0 = 0; held = np.zeros(len(p) - 1, bool)
            for i in range(1, len(p)):
                if cnt[r['nodes'][i]] > 1 or i == len(p) - 1: s = p[i0:i + 1]; held[i0:i] = np.all((s[:, 0] > X0 - 60) & (s[:, 0] < X1 + 60) & (s[:, 1] > Z0 - 60) & (s[:, 1] < Z1 + 60)); i0 = i
            for want, L in ((False, new), (True, self.held)):
                i = k = 0
                while i < len(held):
                    if held[i] != want: i += 1; continue
                    j = i
                    while j < len(held) and held[j] == want: j += 1
                    L.append(dict(q, id=r['id'] * 10 + k if k else r['id'], way=r['id'], p=p[i:j + 1], nodes=list(r['nodes'][i:j + 1]), line=LineString(p[i:j + 1]), was=(r['w'], r.get('side'), r.get('gap', 99)))); k += 1; i = j
        self.log('streets of the finished map that go on', len(seen), 'in', len(new), 'pieces'); return [r for r in R if r['id'] not in seen and r['id'] not in self.C['cut']] + new
    def settle(self, R, known={}):
        """After widths and places are found: old streets get their old ones back; ends at the seams take the corner that is there."""
        for r in R:
            if known.get(str(r['way']), [0, 1])[1] == 0 and not r['fly']: r.pop('side', None)  # 0 = the footpath was not measured
        kr = [r for r in self.ku['R'] if r['k'] not in FOOT]; E = [(np.asarray(r['p'][i], float), r, i) for r in kr if not 9.1e6 <= r['way'] < 9.2e6 for i in (0, -1)]; edge = self.dom.boundary.intersection(self.kland.buffer(.01)); E = [e for e in E if edge.distance(Point(*e[0])) < .6]; kt = cKDTree([e[0] for e in E]); seam, join, fixed, miss = {}, {}, {}, []; self.kends = set()
        for r in R:
            if 'was' in r: r['w'], side, r['gap'] = r['was']; r.pop('side', None); r.update({} if side is None else dict(side=side)); r['w'] = known.get(str(r['way']), [r['w']])[0]
            p = np.array(r['p'], float); hit = False
            for i, v in enumerate(r['nodes']):
                if v in self.was:
                    d, j = self.t0.query(self.was[v]); p[i] = self.was[v]
                    if d < 9 and r['k'] not in FOOT: seam[v] = int(j); p[i] = self.N0[j]; hit = True
            for i in (0, -1):
                if edge.distance(Point(*p[i])) > .3: continue
                c = [(math.dist(p[i], E[j][0]), j) for j in kt.query_ball_point(p[i], 9) if E[j][1]['fly'] == r['fly']]
                if not c: miss += [(r['way'], r['k'], p[i].round().tolist())] if r['k'] not in FOOT else []; continue
                q, k, ke = E[min(c)[1]]; v = r['nodes'][i]; join[v] = (float(q[0]), float(q[1])); p[i] = q; hit = True; r['at'] = r.get('at', []) + [i]; self.kends.add((k['way'], ke, tuple(q.round(1).tolist())))
                if r['fly']: fixed[v] = float(k['hs'][ke]); r['deck'] = k['deck']
            r['p'] = p; r['line'] = LineString(p); r.update(dict(seam=1, open=[r['nodes'][i] for i in (0, -1) if r['nodes'][i] not in seam and r['nodes'][i] not in join]) if hit else {})
        self.join = join; self.spread(R, known, set(seam) | set(join)); self.log('joined to old corners', len(seam), ', to corners of kuril', len(join), 'without one', miss); return seam, fixed
    def spread(self, R, known, fixed):
        """The two directions of a main road move apart where their measured widths and a middle strip of 3.4 m do not fit between the lines."""
        big = [r for r in R if r['one'] and not r['fly'] and not r['link'] and r['k'] in ('trunk', 'primary', 'secondary')]; t = STRtree([r['line'] for r in big]); move, n = {}, 0
        for r in big:
            w = known.get(str(r['way']), [r['w']])[0]; p = np.asarray(r['p'], float); u = np.gradient(p, axis=0); u /= np.hypot(*u.T)[:, None] + 1e-9
            for i, v in enumerate(r['nodes']):
                if v in fixed or v in self.was: continue
                P = Point(*p[i]); best = None
                for j in t.query(P.buffer(32), predicate='intersects'):
                    q = big[j]
                    if q is r or v in q['nodes'] or not (str(r['way']) in known or str(q['way']) in known): continue
                    s = q['line'].project(P)
                    if s < 1 or s > q['line'].length - 1: continue
                    c = np.asarray(q['line'].interpolate(s).coords[0]); f = np.asarray(q['line'].interpolate(s + 1).coords[0]) - c; g = math.dist(c, p[i])
                    if (abs(f @ u[i]) < .85 if {r['way'], q['way']} == TWIN else f @ u[i] > -.85) or g < 5: continue
                    need = (w + known.get(str(q['way']), [q['w']])[0]) / 2 + 3.4
                    if g < need and (best is None or g < best[0]): best = (g, (p[i] - c) / g * min(3.6, (need - g) / 2))
                if best: move.setdefault(v, []).append(best[1])
        ave = unary_union([r['line'] for r in R if r['way'] == 24375726])  # Begum Rokeya Sharani southbound: the two lanes of Agargaon Link Road lie right against it in the map, really a footpath with trees is between them
        for r in R:
            far = {141821926: 11.8, 141821930: 21.4}.get(r['way'])
            if far:  # its line runs up to 430 m without a corner: corners every 40 m, or only its ends would move
                P_, V_ = [np.asarray(r['p'][0], float)], [r['nodes'][0]]
                for u, q, v in zip(r['p'], r['p'][1:], r['nodes'][1:]):
                    m = int(math.dist(u, q) // 40) if max(u[1], q[1]) > 3540 and min(u[1], q[1]) < 4115 else 0
                    for j in range(1, m + 1): P_.append(np.asarray(u, float) + (np.asarray(q, float) - u) * j / (m + 1)); V_.append(-(r['way'] * 1000 + len(P_)))
                    P_.append(np.asarray(q, float)); V_.append(v)
                r['p'], r['nodes'] = np.array(P_), V_
            for v, q in zip(r['nodes'], r['p']) if far and not ave.is_empty else ():
                P = Point(*q); c = np.asarray(ave.interpolate(ave.project(P)).coords[0]) if ave.geom_type == 'LineString' else np.asarray(shapely.ops.nearest_points(ave, P)[0].coords[0]); g = math.dist(c, q); t = min(1, max(0, (q[1] - 3540) / 60)) * min(1, max(0, (4115 - q[1]) / 50))
                if v not in fixed and t and 3 < g < far: move[v] = [(np.asarray(q, float) - c) / g * (far - g) * t]
        for r in R:
            if r['fly'] or not any(v in move for v in r['nodes']): continue
            r['p'] = np.array([np.asarray(q, float) + (np.mean(move[v], axis=0) if v in move else 0) for q, v in zip(r['p'], r['nodes'])]); r['line'] = LineString(r['p']); n += 1
        for r in big:  # the measured width where there is room for it now, with a strip of 3 m between
            if str(r['way']) not in known: continue
            g = [min((q['line'].distance(Point(*p)) for q in big if q is not r and str(q['way']) in known and q['line'].distance(Point(*p)) < 32 and (np.asarray(q['p'][-1], float) - q['p'][0]) @ (np.asarray(r['p'][-1], float) - r['p'][0]) * (-1 if {r['way'], q['way']} == TWIN else 1) < 0), default=99) for p in r['p']]; g = [v for v in g if v > 5]
            if g: r['w'] = min(known[str(r['way'])][0], max(r['w'], float(np.percentile(g, 35)) - 3))
        self.log('main roads moved apart at', len(move), 'points, largest', round(max((float(np.hypot(*np.mean(m, axis=0))) for m in move.values()), default=0), 1), 'm')
    def metro(self, R, nodes, xzn):
        """The metro line south of the finished map goes to the middle strip of the road it runs over; the roads leave room for the columns. The number of points, the first x and the length up to the finished part stay (stations are found by length)."""
        raw = open(os.path.join(self.root, 'assets', 'map', 'mirpur.dhk'), 'rb').read(); n = struct.unpack('<I', raw[4:8])[0]; H = json.loads(raw[8:8 + n]); a = H['arrays']['mXZ']; M = np.frombuffer(raw, 'f4', a['n'], 8 + n + a['o']).reshape(-1, 2).astype(float); i0 = int(np.argmax(M[:, 1] <= 4000)); P = M[:i0 + 1].copy(); big = [r for r in R if r['one'] and not r['fly'] and not r['link'] and r['k'] in ('trunk', 'primary', 'secondary')]; t = STRtree([r['line'] for r in big])
        D = np.gradient(P, axis=0); D /= np.hypot(*D.T)[:, None]; N = np.c_[-D[:, 1], D[:, 0]]; off = np.full(len(P), np.nan); shapely.prepare(self.dom); pair = []
        for i in range(len(P)):
            if not self.dom.contains(Point(*P[i])): continue
            l = LineString([P[i] - N[i] * 24, P[i] + N[i] * 24]); hit = []
            for j in t.query(l, predicate='intersects'):
                for q in shapely.get_coordinates(l.intersection(big[j]['line'])):
                    s = big[j]['line'].project(Point(*q)); u = np.asarray(big[j]['line'].interpolate(s + 1).coords[0]) - np.asarray(big[j]['line'].interpolate(max(0, s - 1)).coords[0]); c = u @ D[i] / (np.hypot(*u) + 1e-9)
                    if abs(c) > .8: hit.append(((q - P[i]) @ N[i], np.sign(c), big[j]))
            hit.sort(key=lambda h: h[0]); c = [((x[0] + x[2]['w'] / 2 + y[0] - y[2]['w'] / 2) / 2, x, y) for x, y in zip(hit, hit[1:]) if (x[1] != y[1] or {x[2]['way'], y[2]['way']} == TWIN) and 6 < y[0] - x[0] < 34]
            if c: b = min(c, key=lambda c: abs(c[0])); off[i] = b[0] if abs(b[0]) < 16 else np.nan; pair += [(b[1][2], b[2][2], b[2][0] - b[1][0])] if abs(b[0]) < 16 else []
        gaps = {}  # both carriageways give way evenly
        for x, y, g in pair:
            for r in (x, y): gaps.setdefault(id(r), (r, []))[1].append(g)
        for r, g in gaps.values(): r['w'] = max(6., min(r['w'], float(np.percentile(g, 35)) - 3.4))
        inn = shapely.contains_xy(self.dom, P); k = np.where(~np.isnan(off))[0]; full = np.interp(np.arange(len(P)), k, off[k]); end = i0 - np.arange(len(P)); full *= np.clip((end - 3) / 14, 0, 1)
        for sg in (4., 4., 3.): x = np.arange(-15, 16); w = np.exp(-x ** 2 / (2 * sg * sg)); w /= w.sum(); full = np.convolve(np.pad(full, 15, mode='edge'), w, 'valid')
        full *= np.clip((end - 2) / 6, 0, 1); Q = P + N * full[:, None]; e = int(np.argmax(inn)); st = np.hypot(*np.diff(P, axis=0).T); Q[0, 0] = P[0, 0]
        # beyond the edge of the region the line may take a shorter or longer way, so that its length stays; then equal steps again, from the finished part backwards
        way = lambda f: LineString(np.r_[Q[:e] * (1 - f) + (Q[0] + (Q[e] - Q[0]) * np.linspace(0, 1, e + 1)[:e, None]) * f, Q[e:]][::-1]); lo, hi = -.6, 1.
        for _ in range(40): f = (lo + hi) / 2; lo, hi = (f, hi) if way(f).length > st.sum() else (lo, f)
        L = way(f); Z = np.array([L.interpolate(min(c, L.length)).coords[0] for c in np.r_[0, np.cumsum(st[::-1])]])[::-1]; Z[0] = Q[0]; self.log('metro: moved by up to', round(float(np.abs(full).max()), 1), 'm; middle strip found at', len(k), 'of', int(inn.sum()), 'points; beyond the edge', round(f, 2), round(L.length, 1))
        M[:i0 + 1] = Z; self.line = LineString(Z[1:]); S0 = np.r_[0, np.cumsum(np.hypot(*np.diff(Z, axis=0).T))]; self.log('metro: length to the finished part', round(float(S0[-1]), 2), 'was', round(float(st.sum()), 2)); self.halts = []; self.ds = round(float(S0[-1] - np.hypot(*np.diff(P, axis=0).T).sum()), 3)
        for e in nodes:
            g = e.get('tags', {})
            if g.get('railway') == 'station' and g.get('station') == 'subway':
                p = Point(*xzn(e))
                if self.line.distance(p) < 60 and self.dom.contains(p.buffer(100)): self.halts.append(dict(n=g.get('name:en') or g['name'], b=g.get('name:bn') or g['name'], s=round(float(S0[1] + self.line.project(p)), 1), plain=1))
        self.halts.sort(key=lambda h: h['s']); self.log('stations', [(h['n'], h['s']) for h in self.halts]); self.mxz = M; hall = [shapely.ops.substring(self.line, h['s'] - S0[1] - 92, h['s'] - S0[1] + 92).buffer(12.5, cap_style=2) for h in self.halts]; self.free = unary_union([self.line.intersection(self.dom).buffer(6.3), *hall])
    def fence(self, solid, no):
        """Round the quiet ground: a low open fence along the public roads."""
        g = unary_union([k for k in shapely.get_parts(self.quiet.difference(solid.buffer(.5)).buffer(-1).buffer(1, join_style=2)) if k.area > 3000]); l = g.boundary.simplify(.3).difference(no); L = [k for k in getattr(l, 'geoms', [l]) if k.length > 4]; out = []
        for k in L: n = max(1, math.ceil(k.length / 40)); out += [shapely.ops.substring(k, k.length * i / n, k.length * (i + 1) / n) for i in range(n)]
        self.log('open fence', round(sum(k.length for k in out)), 'm'); return out
    def around(self):
        """Streets beside the seams, for the ground."""
        a = box(-9999, self.z - 40, self.kx, self.z + 200); b = box(self.kx - 60, self.z, 11 * self.ch + 40, 18 * self.ch + 20); return [dict(r, w=r['was'][0], gap=r['was'][2], **({} if r['was'][1] is None else dict(side=r['was'][1]))) for r in self.held if r['line'].intersects(a)] + [r for r in self.ku['R'] if not r['fly'] and not 9.1e6 <= r['way'] < 9.2e6 and r['line'].intersects(b)]
    def decks(self, D):
        """No parapet across an elevated road where kuril's deck goes on."""
        ends = {e[2] for e in self.kends}; kd = unary_union([LineString(k['p']).buffer(k['deck'], cap_style=2, quad_segs=6) for k in self.ku['R'] if k['fly'] and not 9.1e6 <= k['way'] < 9.2e6 and any(math.dist(k['p'][i], e) < .5 for i in (0, -1) for e in ends)])
        for d in D:
            r = d['r']; g = []
            for i in r.get('at', []):
                q = np.asarray(r['p'][i]); o = np.asarray(r['p'][1 if i == 0 else -2]); u = (q - o) / math.dist(q, o); v = np.array([-u[1], u[0]]) * (r['deck'] + .5); g.append(LineString([q - v, q + v]).buffer(.6, cap_style=2))
                if d['line'].distance(Point(*q)) < .5: d['hf'] = exact(d['hf'], r, q, i)
                if d['line'].distance(Point(*q)) < .5: d['poly'] = d['poly'].union(LineString([o, q + u * 2]).buffer(r['deck'], cap_style=2)).difference(kd.buffer(-.03)); d['parts'] = [k for k in shapely.get_parts(d['poly'].buffer(-.04).buffer(.04, join_style=2)) if k.area > 1.5]; d['at_old'] = d.get('at_old', Polygon()).union(kd.buffer(.4))
            if g and d['poly'].distance(unary_union(g)) < 1: d['at_old'] = unary_union(g + [d['at_old']] if 'at_old' in d else g)
        return D
    def along(self, arr, lv, ty, db, dm, TY, sq):
        """Houses of the finished map north of the line and of kuril's part of the squares that are built anew."""
        TY = list(TY); S = {tuple(c) for c in sq}; cell = lambda c: np.array([(int(x), int(z)) in S for x, z in np.floor(c / self.ch)]); c = shapely.get_coordinates(shapely.centroid(arr)); keep = (c[:, 1] > self.z) & ~shapely.intersects(arr, self.free); o = self.old; oc = shapely.get_coordinates(shapely.centroid(o['arr'])); a = cell(oc) & (oc[:, 0] < self.kx) & (oc[:, 1] < self.z + 40); t = STRtree(o['arr'][a])
        i, _ = t.query(arr, predicate='intersects'); keep[np.unique(i)] = False; k = self.ku; kc = shapely.get_coordinates(shapely.centroid(k['arr'])); b = cell(kc) & (kc[:, 0] > self.kx); KT = k.get('types')
        kt = np.array([TY.index(KT[j]) if KT[j] in TY else (TY.append(KT[j]), len(TY) - 1)[1] for j in k['ty'][b]], np.uint8) if KT else k['ty'][b]; self.log('houses taken along from the finished map', int(a.sum()), 'from kuril', int(b.sum()))
        return np.r_[arr[keep], o['arr'][a], k['arr'][b]], np.r_[lv[keep], o['lv'][a], k['lv'][b]].astype(np.uint8), np.r_[ty[keep], o['ty'][a], kt].astype(np.uint8), np.r_[db[keep], o['db'][a], k['db'][b]], np.r_[dm[keep], o['dm'][a], k['dm'][b]], TY
    def ground(self, res, plist):
        """North of the line the old ground stays as it was."""
        cut = lambda L, g, lo: [(k, q) for k, p in L for q in plist(shapely.set_precision(p.intersection(g), 1 / 64), lo)]; n = 0
        for c in list(res):
            if c in self.old['res'] and c[1] * self.ch < self.z: a = box(c[0] * self.ch, c[1] * self.ch, (c[0] + 1) * self.ch, self.z); b = box(c[0] * self.ch, self.z, (c[0] + 1) * self.ch, (c[1] + 1) * self.ch); res[c] = cut(self.old['res'][c], a, .05) + cut(res[c], b, .05); n += 1
        self.log('squares with old ground in the north', n); return res
    def extra(self, rails, nodes, xzn):
        """What goes into the pickle besides: corners of kuril by place, the turns that go, and only what kuril has not got already."""
        shapely.prepare(self.dom); K = self.ku['R']; ends = {e[2] for e in self.kends}; near = lambda q: any(math.dist(q, e) < .5 for e in ends); T = [r for r in K if 9.1e6 <= r['way'] < 9.2e6 and near(r['p'][0]) and near(r['p'][-1])]; self.log('turns of kuril that go', [r['way'] for r in T]); parts = lambda g: getattr(g, 'geoms', [g])
        takes = dict(kuril=dict(roads={r['way'] for r in T}, decks=[(np.asarray(r['p']), r['deck']) for r in T if r['fly']], lines=[(np.asarray(k['p']), k['deck']) for k in K if k['fly'] and not 9.1e6 <= k['way'] < 9.2e6 and any(near(k['p'][i]) for i in (0, -1))]))
        return dict(join=self.join, takes=takes, metro=self.mxz.astype(np.float32).ravel(), halts=self.halts, metro_ds=self.ds), [(q, f) for l, f in rails for q in (shapely.get_coordinates(g) for g in parts(LineString(l).difference(self.kland))) if len(q) > 1], [e for e in nodes if e.get('lat') and xzn(e)[1] > self.z and self.dom.contains(Point(*xzn(e)))]

def open_decks(d, t):
    """Takes kuril's turns out of its decks and opens the parapet where the next region goes on."""
    if not t.get('decks'): return d
    main = unary_union([LineString(p).buffer(w, cap_style=2) for p, w in t['lines']]); turn = unary_union([LineString(p).buffer(w + .1, cap_style=2) for p, w in t['decks']]).difference(main.buffer(-.02)); shapely.prepare(turn); caps = []; ends = [np.asarray(q) for p, _ in t['decks'] for q in (p[0], p[-1])]
    for p, w in t['lines']:
        for i, j in ((0, 1), (-1, -2)):
            q, o = np.asarray(p[i]), np.asarray(p[j])
            if min(math.dist(q, e) for e in ends) < .5: u = (q - o) / math.dist(q, o); v = np.array([-u[1], u[0]]) * (w + .4); caps.append(LineString([q - v, q + v]).buffer(.7, cap_style=2))
    V = d['dV'].reshape(-1, 3); I = d['dI'].reshape(-1, 3); c = V[I][:, :, [0, 2]].mean(1); S = d['dS'].reshape(-1, 6); m = shapely.points((S[:, 0] + S[:, 3]) / 2, (S[:, 2] + S[:, 5]) / 2); ti = shapely.contains_xy(turn, c); near = shapely.distance(m, turn) < .9; atcap = shapely.contains(unary_union(caps), m); onmain = shapely.distance(m, main.boundary) < .25; F = d['dSF'].copy()
    go = atcap | (near & ~onmain); shut = near & onmain & ~atcap & (F == 0); F[shut] = 1; print('   turn of kuril taken out: triangles', int(ti.sum()), 'edge pieces', int(go.sum()), 'closed', int(shut.sum())); return dict(d, dI=I[~ti].ravel(), dS=S[~go].ravel(), dSF=F[~go])
