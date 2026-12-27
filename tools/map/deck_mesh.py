"""The raised ways of all joined regions as ONE surface. Called by join_map.py when all roads are in; writes dV dI dS dSF dP anew and puts the lines and heights of the roads (eXZ, eH, nXZ) exactly on it.
1. strands(): pieces of raised way that run on into each other become one line, sampled every 2 m and smoothed; a slip road starts along the main road's direction.
2. profile(): one system of equations for all heights. Where two decks lie on one another they have one height, the slope changes slowly, a foot is at 0.
3. faces(): each strand is cut across into slabs; what a more important deck covers already is cut away; the narrow wedge between two parting decks is closed and ends round; both directions of the expressway meet in the middle.
4. mesh(): every corner is shared by all slabs that touch it (no cracks), height = smooth mixture of the decks that cover the point. What is left with one neighbour only is an outer edge and gets a parapet.
Kinds in dSF: 0 open (foot of a ramp, seam to the old flyover), 1 concrete parapet (expressway), 2 low wall with a tube, 3 barrier between two directions. dS: the outside lies at (dz, -dx), pieces of one outline follow one another."""
import math, os
from collections import defaultdict
import numpy as np, shapely, shapely.ops
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
from shapely.strtree import STRtree
from scipy.spatial import cKDTree
from scipy import sparse
from scipy.sparse.linalg import spsolve
DS = 2.; SMOOTH = 9.; ROUND = .6; SPLIT = .25
# heights that the map data gets wrong: way -> level (metres). The expressway stays level where a slip road used to pull it down
LEVEL = {1141567280: 14.6, 1141567281: 14.6, 1172183209: (14.6, 'north'), 1172183210: 14.6}; CAP = {1093406794: 8.2, 656540934: 8.2, 809647438: 8.2, 507171179: 8.2}
TURN = lambda w: 9.1e6 <= w < 9.2e6

class Strand: pass

def strands(A, FLY):
    X = np.asarray(A['eXZ'], float).reshape(-1, 2); H = np.asarray(A['eH'], float); O = np.r_[0, np.cumsum(np.asarray(A['eN']).astype(int))]; E = {}; at = defaultdict(list)
    for e, q in FLY: E[e] = dict(q, e=e, p=X[O[e]:O[e + 1]], h=H[O[e]:O[e + 1]], a=int(A['eA'][e]), b=int(A['eB'][e])); at[E[e]['a']].append((e, 0)); at[E[e]['b']].append((e, 1))
    fly = set(E); ground, old = set(), set()
    for e in range(len(A['eN'])):
        if e in fly or A['eK'][e] > 8: continue
        for v in (int(A['eA'][e]), int(A['eB'][e])):
            if v in at: (old if A['eF'][e] & 2 else ground).add(v)
    def out(e, end): p = E[e]['p'][::-1] if end else E[e]['p']; c = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; q = [np.interp(min(8., c[-1]), c, p[:, k]) for k in (0, 1)] - p[0]; return q / (np.hypot(*q) + 1e-9)
    mate = {}
    for v, L in at.items():
        if v in ground: continue
        c = []
        for i, (e, m) in enumerate(L):
            for f, n in L[i + 1:]:
                if e == f or m == n: continue  # one-way: the end of one, the start of the next
                g = math.degrees(math.acos(np.clip(-out(e, m) @ out(f, n), -1, 1))); u, w = E[e], E[f]
                if TURN(u['way']) != TURN(w['way']) or g > 60: continue
                c.append((g + 40 * (u['link'] != w['link']) + 6 * (u['way'] != w['way']) + 10 * (abs(u['deck'] - w['deck']) > .3), (e, m), (f, n)))
        for _, i, j in sorted(c):
            if i not in mate and j not in mate: mate[i] = j; mate[j] = i
    S, done = [], set()
    for e0 in E:
        if e0 in done: continue
        e, seen = e0, {e0}
        while (e, 0) in mate and mate[(e, 0)][0] not in seen: e = mate[(e, 0)][0]; seen.add(e)
        L = [e]; done.add(e)
        while (e, 1) in mate and mate[(e, 1)][0] not in done: e = mate[(e, 1)][0]; L.append(e); done.add(e)
        s = Strand(); s.edges = L; P, h, dk, nd, own = [], [], [], {}, []
        for k, e in enumerate(L):
            q = E[e]; c = np.r_[0, np.cumsum(np.hypot(*np.diff(q['p'], axis=0).T))]; n = max(1, round(c[-1] / (.4 if TURN(q['way']) else DS))); t = np.linspace(0, c[-1], n + 1); z = np.c_[np.interp(t, c, q['p'][:, 0]), np.interp(t, c, q['p'][:, 1])]; y = np.interp(t, c, q['h'])
            lv = LEVEL.get(q['way']); j = 1 if P else 0
            if lv is not None: y = np.maximum(y, lv if not isinstance(lv, tuple) else np.where(z[:, 1] < 4600, lv[0], 0))
            y = np.minimum(y, CAP.get(q['way'], 99)); nd[max(0, len(P) - 1)] = q['a']; P += list(z[j:]); h += list(y[j:]); dk += [q['deck']] * (n + 1 - j); own += [e] * (n + 1 - j); nd[len(P) - 1] = q['b']
        s.p = np.array(P); s.h0 = np.array(h); s.deck = np.array(dk); s.node = nd; s.x = E[L[0]]['x']; s.link = all(E[e]['link'] for e in L); s.turn = TURN(E[L[0]]['way']); s.ways = [E[e]['way'] for e in L]; s.own = own; s.len = len(P) * DS; S.append(s)
    S.sort(key=lambda s: (s.turn, s.link, not s.x, -s.deck.max(), -s.len))
    for i, s in enumerate(S): s.i = i; s.raw = s.p.copy(); s.dk0 = s.deck.copy(); s.push = np.zeros_like(s.p)
    N0 = np.asarray(A['nXZ'], float).reshape(-1, 2); keep = {v: (N0[v], None) for v in ground | old}; spot = lines(S, keep)
    for _ in range(3):  # two opposite directions that would lie on one another move apart, half each
        for s in S:
            if s.turn: continue
            for o in S:
                if o is s or o.turn or (s.x and o.x and not (s.link or o.link)) or not s.box.intersects(o.box): continue
                u, d, by = project(o, s.p); k = np.clip(np.round(u).astype(int), 0, len(o.p) - 1); need = s.deck + o.deck[k] + .15 - np.abs(d); g = (need > 0) & (need < 6) & (by < .1) & ((s.t * o.t[k]).sum(1) < -.85) & (np.abs(s.h0 - o.h0[k]) < 4.5)
                own = s.link and s.i > o.i; r = own & (need > 0) & (need < 4) & (by < .1) & (np.abs((s.t * o.t[k]).sum(1)) > .85) & (np.abs(s.h0 - o.h0[k]) > 1.) & (np.abs(s.h0 - o.h0[k]) < 4.5)  # a slip road that is already at another height: it alone makes room
                need = np.where(r, 2 * need, need); g |= r
                if g.any(): q = s.p - np.c_[np.interp(u, np.arange(len(o.p)), o.p[:, 0]), np.interp(u, np.arange(len(o.p)), o.p[:, 1])]; q /= np.hypot(*q.T)[:, None] + 1e-9; s.push[g] += (q * need[:, None] / 2)[g]
        spot = lines(S, keep)
    return S, E, ground, old, spot, max(s.off for s in S)

def lines(S, keep):
    """Smooth lines, the main roads first; a slip road starts in the direction of the road it leaves."""
    spot = dict(keep)
    for s in S:
        n = len(s.raw); w = np.ones(n); t = s.raw + s.push; s.off = 0.
        for k, v in s.node.items():
            if v in spot:
                w[k] = 1e5; t[k] = spot[v][0]; d = spot[v][1]
                if d is not None and k in (0, n - 1) and not s.turn and n > 8:
                    j, u = (1, s.raw[5] - s.raw[0]) if k == 0 else (n - 2, s.raw[-1] - s.raw[-6]); u = u / (np.hypot(*u) + 1e-9)
                    if abs(u @ d) > .8: t[j] = t[k] + d * np.sign(u @ d) * DS * (1 if k == 0 else -1); w[j] = 1e5
        if n > 4 and not s.turn: D = sparse.diags([1., -2., 1.], [0, 1, 2], shape=(n - 2, n)); M = (sparse.diags(w) + (SMOOTH / DS) ** 4 * (D.T @ D)).tocsc(); q = np.c_[spsolve(M, w * t[:, 0]), spsolve(M, w * t[:, 1])]; s.off = float(np.hypot(*(q - s.raw).T).max()); s.p = q
        elif s.turn:  # the turn at the edge of the map keeps its shape between the two ends, wherever these have gone
            a, b, c, d = (complex(*q) for q in (s.raw[0], s.raw[-1], t[0], t[-1])); z = (s.raw[:, 0] + 1j * s.raw[:, 1] - a) * (d - c) / (b - a) + c; s.p = np.c_[z.real, z.imag]
        else: s.p = t
        g = np.gradient(s.p, axis=0); g /= np.hypot(*g.T)[:, None] + 1e-9; s.t = g; s.n = np.c_[-g[:, 1], g[:, 0]]; s.s = np.r_[0, np.cumsum(np.hypot(*np.diff(s.p, axis=0).T))]; s.tree = cKDTree(s.p); s.box = LineString(s.p).buffer(12, quad_segs=2)
        for k, v in s.node.items(): spot.setdefault(v, (s.p[k], s.t[k]))
        # width: no jump where a wider deck goes on as a narrower one
        if n > 12 and np.ptp(s.dk0) > .05: k = np.exp(-.5 * (np.arange(-15, 16) * DS / 9) ** 2); k /= k.sum(); s.deck = np.convolve(np.pad(s.dk0, 15, mode='edge'), k, 'valid')
    return spot

def project(s, P, h=None, tol=2.6):
    """Nearest place of each point on strand s (where a height is given, only where the strand has about that height): position in samples, signed distance, metres beyond an end."""
    P = np.atleast_2d(P); d, i = s.tree.query(P, k=min(24, len(s.p)))
    if h is not None: H = getattr(s, 'h', s.h0); d = np.where(np.abs(H[i] - np.asarray(h).reshape(-1, 1)) < tol, d, 1e6)
    b = d.argmin(1); r = np.arange(len(P)); i = i[r, b]; bad = d[r, b] > 1e5; best = None
    for j in (np.clip(i - 1, 0, len(s.p) - 2), np.clip(i, 0, len(s.p) - 2)):
        a, c = s.p[j], s.p[j + 1]; e = c - a; l = np.hypot(*e.T); f = ((P - a) * e).sum(1) / l ** 2; g = np.clip(f, 0, 1); m = np.hypot(*(P - a - e * g[:, None]).T); beyond = np.where((j == 0) & (f < 0), -f, np.where((j == len(s.p) - 2) & (f > 1), f - 1, 0)) * l; x = (e[:, 0] * (P - a)[:, 1] - e[:, 1] * (P - a)[:, 0]) / l; v = np.stack([j + g, np.where(beyond > 0, x, np.where(x < 0, -m, m)), beyond, m], 1)
        best = v if best is None else np.where((v[:, 3] < best[:, 3])[:, None], v, best)
    best[bad, 1] = 1e6; return best[:, 0], best[:, 1], best[:, 2]
at_ = lambda v, u: np.interp(u, np.arange(len(v)), v)

def relations(S, log):
    """Where two strands lie on or beside one another at one height: (i, j, first and last sample of i, kind, ...). 'join': one deck, 'twin': the two directions of the expressway, 'apart': only side by side."""
    rel = []; B = [LineString(s.p).buffer(float(s.deck.max()) + 1.6) for s in S]; T = STRtree(B)
    for i, s in enumerate(S):
        for j in sorted(T.query(B[i], predicate='intersects')):
            if j == i: continue
            o = S[j]; u, d, by = project(o, s.p, h=s.h0); w = s.deck + at_(o.deck, u); ex = s.x and o.x and not (s.link or o.link); dh = np.abs(s.h0 - at_(o.h0, u)); twin = ((s.t * o.t[np.round(u).astype(int)]).sum(1) < -.85) & (dh < (9 if ex else 1.)) & (not (s.turn or o.turn))
            k = np.where((np.abs(d) < w + np.where(twin, 3. if ex else 1., -.3)) & (by < .5))[0]
            if not len(k): continue
            for run in np.split(k, np.where((np.diff(k) > 3) | (np.diff(twin[k].astype(int)) != 0))[0] + 1):
                a, b = int(run[0]), int(run[-1]); m = (a + b) // 2; shared = [n for n, v in s.node.items() if v in set(o.node.values()) and a - 6 <= n <= b + 6]
                kind = 'twin' if twin[m] else 'join' if shared or dh[a:b + 1].max() < .6 else 'apart'; rel.append((i, int(j), a, b, kind, float(np.abs(d[a:b + 1]).min()), float(dh[a:b + 1].max())))
    return rel

def profile(S, rel, ground, old, log):
    solve(S, rel, ground, old)
    for s in S:  # slip roads between what holds them: as gentle as the length allows, then once more
        if not s.link or s.turn or not any(i == s.i and i > j and kind != 'apart' for i, j, _, _, kind, _, _ in rel): continue
        hold = np.zeros(len(s.p), bool); hold[[k for k, v in s.node.items() if v in ground or k in (0, len(s.p) - 1)]] = True
        for i, j, a, z, kind, _, _ in rel:
            if i == s.i and i > j and kind != 'apart': hold[a:z + 1] = True
        k = np.where(hold)[0]; s.h1 = s.h0.copy(); s.h0 = np.where(hold, s.h, s.h0)
        for a, z in zip(k, k[1:]):
            if z - a < 2: continue
            x = s.s[a:z + 1] - s.s[a]; g = max(.058, abs(s.h[z] - s.h[a]) / x[-1] * 1.08); s.h0[a:z + 1] = np.clip(s.h0[a:z + 1], np.maximum(s.h[a] - g * x, s.h[z] - g * (x[-1] - x)), np.minimum(s.h[a] + g * x, s.h[z] + g * (x[-1] - x)))
    solve(S, rel, ground, old)

def solve(S, rel, ground, old):
    """Heights of all samples from one system of equations."""
    off = np.r_[0, np.cumsum([len(s.p) for s in S])]; R, C, V, b = [], [], [], []
    def row(ix, v, y): R.extend([len(b)] * len(ix)); C.extend(ix); V.extend(v); b.append(y)
    node = {}
    for s in S:
        o = off[s.i]; w = 1 / (22. if s.link else 14.) ** 2; g = 1 / DS ** 2
        for k in range(len(s.p)):
            row([o + k], [w], w * s.h0[k])
            if 0 < k < len(s.p) - 1: row([o + k - 1, o + k, o + k + 1], [g, -2 * g, g], 0.)
        for k, v in s.node.items():
            if v in ground: row([o + k], [50.], 0.)
            elif v in old: row([o + k], [50.], 50. * 8.2); row([o + (k + 1 if k == 0 else k - 1)], [50.], 50. * 8.2)
            if v in node: row([node[v], o + k], [50., -50.], 0.)
            else: node[v] = o + k
    for i, j, a, z, kind, _, _ in rel:
        if kind == 'apart' or i < j: continue  # only one of the two follows: both ways would force the slope to nothing where the lines meet at an angle
        s, o = S[i], S[j]; u, d, by = project(o, s.p[a:z + 1], h=s.h0[a:z + 1]); w = np.clip((s.deck[a:z + 1] + at_(o.deck, u) - np.abs(d) + (3 if kind == 'twin' and s.x else 1 if kind == 'twin' else 0)) / .8, 0, 1) * (by < .5)
        if kind == 'twin' and not s.x: w = w * np.clip((1 - np.abs(s.h0[a:z + 1] - at_(o.h0, u))) / .5, 0, 1)
        for k in np.where(w > .02)[0]: f = u[k] - int(u[k]); m = off[j] + int(u[k]); q = 3. * w[k]; more = f > 1e-6; row([off[i] + a + k, m] + ([m + 1] if more else []), [q, -q * (1 - f)] + ([-q * f] if more else []), 0.)
    M = sparse.csr_matrix((V, (R, C)), shape=(len(b), off[-1])); h = spsolve((M.T @ M).tocsc(), M.T @ np.array(b))
    for s in S: s.h = np.maximum(h[off[s.i]:off[s.i + 1]], 0); s.slope = np.diff(s.h) / np.diff(s.s)

# ---- faces
def stations(s, near):
    """Where strand s is cut across: at most 12 m apart, closer on bends and where the slope or the width changes; `near` = samples beside another deck."""
    n = len(s.p); out = [0]; k = 0; must = {0, n - 1}
    while k < n - 1:
        m = min(n - 1, k + 6 if not near[k] else k + 3)
        while m > k + 1:
            t = (s.s[k:m + 1] - s.s[k]) / (s.s[m] - s.s[k]); L = s.p[k] + (s.p[m] - s.p[k]) * t[:, None]
            if np.hypot(*(s.p[k:m + 1] - L).T).max() < .035 and np.abs(s.h[k:m + 1] - s.h[k] - (s.h[m] - s.h[k]) * t).max() < .012 and max(np.abs(w[k:m + 1] - w[k] - (w[m] - w[k]) * t).max() for w in (s.wl, s.wr)) < .04: break
            m -= 1
        out.append(m); k = m
    return out

def faces(S, rel, old_poly, old, log):
    """Slabs of every strand: dict(poly, strand, h at the middle)."""
    for s in S: s.wl = s.deck.copy(); s.wr = s.deck.copy(); s.near = np.zeros(len(s.p), bool); s.with_ = set()
    for i, j, a, z, kind, _, _ in rel:
        s, o = S[i], S[j]; s.near[max(0, a - 4):z + 5] = True; s.with_.add(j); o.with_.add(i)
        if kind == 'twin':
            k = np.arange(a, z + 1); u, d, _ = project(o, s.p[k], h=s.h[k]); ok = np.abs(d) < 1e3; k, d = k[ok], d[ok]; w = np.abs(d) / 2 + (0 if i < j else .8); w = np.minimum(w, s.deck[k] + 2.4)
            for g, side in ((d > 0, s.wl), (d < 0, s.wr)): side[k[g]] = w[g]
    F = []
    for s in S:
        if s.turn: F.append(dict(poly=LineString(np.r_[[s.p[0] - s.t[0] * 2], s.p, [s.p[-1] + s.t[-1] * 2]]).simplify(.02).buffer(float(s.deck.max()), cap_style=2, quad_segs=3), s=s.i, h=float(s.h.mean()))); continue
        K = stations(s, s.near); L = s.p + s.n * s.wl[:, None]; R = s.p - s.n * s.wr[:, None]
        for a, b in zip(K, K[1:]):
            q = Polygon([L[a], R[a], R[b], L[b]])
            if not q.is_valid: q = q.convex_hull
            F.append(dict(poly=q, s=s.i, h=float((s.h[a] + s.h[b]) / 2)))
        for k, v in s.node.items():
            if v in old and old_poly is not None:  # under the end of the old flyover, cut along its edge
                sg = -1 if k == 0 else 1; e = s.t[k] * sg * 14; q = Polygon([L[k], R[k], R[k] + e, L[k] + e]).difference(old_poly)
                for g in shapely.get_parts(q):
                    if g.area > .02 and g.distance(Point(*s.p[k])) < 3: F.append(dict(poly=g, s=s.i, h=8.2))
        if old and any(v in old for v in s.node.values()): 
            for f in F:
                if f['s'] == s.i and f['poly'].intersects(old_poly): f['poly'] = f['poly'].difference(old_poly)
    full = [f['poly'] for f in F]; T = STRtree(full); out = []
    for n, f in enumerate(F):
        g = f['poly']; cut = []
        for m in sorted(T.query(g.buffer(.3), predicate='intersects')):
            o = F[m]
            if o['s'] == f['s']:
                if m < n and abs(o['h'] - f['h']) < 1.5 and o['poly'].intersection(g).area > .01: cut.append(o['poly'])  # inside of a tight bend
                continue
            if o['s'] > f['s']: continue
            x = o['poly'].buffer(.3).intersection(g)
            if x.is_empty: continue
            c = np.array(x.representative_point().coords[0]); dh = abs(at_(S[f['s']].h, project(S[f['s']], c, h=[f['h']])[0][0]) - at_(S[o['s']].h, project(S[o['s']], c, h=[o['h']])[0][0]))
            if dh < SPLIT * 1.4: cut.append(o['poly'])
            elif dh < 2.6: cut.append(o['poly'].buffer(.16, join_style=2))
        if cut: g = g.difference(unary_union(cut))
        for q in shapely.get_parts(g):
            if q.geom_type == 'Polygon' and q.area > .02 and not q.buffer(-.025).is_empty: out.append(dict(f, poly=q))
    # the wedge where two decks part: closed until it is 1.2 m wide, its end is round
    T = STRtree([f['poly'] for f in out]); fill = []
    for i, j, a, z, kind, _, _ in rel:
        if i < j: continue
        s = S[i]
        for k in (a, z):
            if k < 4 or k > len(s.p) - 5: continue
            c = Point(*s.p[k]); reg = c.buffer(26); hk = s.h[k]; near = [out[m] for m in T.query(reg, predicate='intersects') if out[m]['s'] in (i, j) or out[m]['s'] in s.with_]
            near = [f['poly'] for f in near if abs(f['h'] - hk) < .6 + .07 * f['poly'].distance(c)]
            if not near: continue
            U = unary_union(near).buffer(.004, join_style=2); x = U.buffer(ROUND, quad_segs=5).buffer(-ROUND - .004, quad_segs=5).difference(unary_union(near)).intersection(reg)
            for q in shapely.get_parts(x):
                if q.geom_type != 'Polygon' or q.area < .03 or q.buffer(-.02).is_empty: continue
                q = Polygon(q.exterior).simplify(.01); v = q.representative_point().coords[0]; hv = at_(s.h, project(s, v, h=[hk], tol=3.)[0][0]); ho = at_(S[j].h, project(S[j], v, h=[hk], tol=3.)[0][0])
                if abs(hv - ho) < SPLIT * 1.4 and q.distance(shapely.LineString(s.p)) < s.deck.max() + 1.3: fill.append(dict(poly=q, s=i, h=float(hv), fill=True))
    done = []
    for f in fill:
        g = f['poly']
        for m in T.query(g, predicate='intersects'):
            if abs(out[m]['h'] - f['h']) < 1.5 and not g.is_empty: g = g.difference(out[m]['poly'])
        for o in done:
            if abs(o['h'] - f['h']) < 1 and o['poly'].intersects(g): g = g.difference(o['poly'])
        for q in shapely.get_parts(g):
            if q.geom_type == 'Polygon' and q.area > .02: done.append(dict(f, poly=q))
    log('slabs', len(out), 'closed wedges', len(done)); return out + done

def height(S, k, P, h):
    """Height of the common surface at points P that belong to strand k (h = about that height)."""
    s = S[k]; u, d, by = project(s, P, h=h); y = at_(s.h, u); W = np.maximum(at_(s.deck, u) + 1.6 - np.abs(d), .02) ** 2; N = W * y; D = W.copy()
    for j in s.with_:
        o = S[j]; v, e, b = project(o, P, h=y, tol=1.2); z = at_(o.h, v); w = np.maximum(at_(o.deck, v) + 1.6 - np.abs(e), 0) ** 2 * np.clip(1 - b / 3, 0, 1) * np.clip((.8 - np.abs(z - y)) / .4, 0, 1); N += w * z; D += w
    return N / D

def mesh(S, F, old_poly, log):
    from mapbox_earcut import triangulate_float64
    # corners that lie on the edge of a neighbour are put into that edge
    rings = [[shapely.get_coordinates(r)[:-1] for r in ((lambda q: (q.exterior, *q.interiors))(shapely.geometry.polygon.orient(f['poly'], 1.)))] for f in F]
    P = np.concatenate([r for q in rings for r in q]); fh = np.concatenate([np.full(len(r), f['h']) for f, q in zip(F, rings) for r in q]); T = cKDTree(P); new = []
    # one place per cluster of corners closer than 6 mm
    par = np.arange(len(P))
    def root(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for i, j in T.query_pairs(.006): par[max(root(i), root(j))] = min(root(i), root(j))
    rt = np.array([root(i) for i in range(len(P))]); P = P[rt]; n = 0; T = cKDTree(P)
    for f, q in zip(F, rings):
        o = []
        for r in q:
            ids = rt[n:n + len(r)]; n += len(r); ids = [v for v, w in zip(ids, np.roll(ids, 1)) if v != w]; full = []
            for a, b in zip(ids, ids[1:] + ids[:1]):
                full.append(a); p, e = P[a], P[b] - P[a]; l = np.hypot(*e); c = np.array(sorted({int(rt[v]) for v in T.query_ball_point(p + e / 2, l / 2 + .01)} - {a, b}), int)
                if len(c): t = (P[c] - p) @ e / l; x = np.abs(e[0] * (P[c] - p)[:, 1] - e[1] * (P[c] - p)[:, 0]) / l; g = (x < .006) & (t > .006) & (t < l - .006) & (np.abs(fh[c] - f['h']) < 3.); full += c[g][np.argsort(t[g])].tolist()
            if len(full) > 2: o.append(full)
        new.append(o)
    # heights; corners at one place but at two heights (one deck passes beside another) stay two
    want = defaultdict(list)
    for m, (f, q) in enumerate(zip(F, new)):
        if not q: continue
        ids = np.concatenate(q).astype(int); y = height(S, f['s'], P[ids], np.full(len(ids), f['h']))
        for v, h in zip(ids, y): want[int(v)].append((float(h), m))
    V, at = [], {}
    for v, L in want.items():
        L.sort(); g = [[L[0]]]
        for h in L[1:]: (g[-1].append(h) if h[0] - g[-1][0][0] < SPLIT else g.append([h]))
        for q in g:
            y = sum(h for h, _ in q) / len(q)
            for _, m in q: at[(v, m)] = len(V)
            V.append((P[v][0], max(0., y), P[v][1]))
    V = np.array(V); I, cnt, face = [], {}, {}
    for m, q in enumerate(new):
        if not q: continue
        ids = [[at[(int(v), m)] for v in r] for r in q]; p = np.concatenate([V[r][:, [0, 2]] for r in ids]); k = triangulate_float64(p, np.cumsum([len(r) for r in ids]).astype(np.uint32)); fl = np.concatenate(ids); I.append(fl[k])
        for r in ids:
            for a, b in zip(r, r[1:] + r[:1]): cnt.setdefault((min(a, b), max(a, b)), []).append((a, b, m))
    I = np.concatenate(I); E = {}; B = []
    for L in cnt.values():
        up = [q for q in L if q[0] < q[1]]; dn = [q for q in L if q[0] > q[1]]
        if len(up) != len(dn): q = (up if len(up) > len(dn) else dn)[0]; E[q[0], q[1]] = q[2]
        elif len(L) == 2:
            s, o = S[F[L[0][2]]['s']], S[F[L[1][2]]['s']]
            if s.i != o.i and not (s.turn or o.turn) and (s.link == o.link):
                a, b, m = min(L, key=lambda q: F[q[2]]['s']); g = (V[b] - V[a])[[0, 2]]; g = g / (np.hypot(*g) + 1e-9); c = (V[a] + V[b])[[0, 2]] / 2; u, v = project(s, c, h=[F[L[0][2]]['h']])[0][0], project(o, c, h=[F[L[1][2]]['h']])[0][0]
                if s.t[int(round(u))] @ o.t[int(round(v))] < -.8 and abs(g @ s.t[int(round(u))]) > .7 and (V[a, 1] + V[b, 1]) > .5: B.append((a, b, 3))
    # outlines in order, pieces of at most 4 m
    nxt = defaultdict(list); [nxt[a].append(b) for a, b in E]; left = set(E); lines = []
    while left:
        a, b = next(iter(left)); st = a
        while True:  # back to the beginning of an open line is not needed: outlines are closed
            left.discard((a, b)); lines.append((a, b, E[a, b])); c = [q for q in nxt[b] if (b, q) in left]
            if not c: break
            if len(c) > 1: d = V[b] - V[a]; c.sort(key=lambda q: math.atan2(d[0] * (V[q] - V[b])[2] - d[2] * (V[q] - V[b])[0], d[0] * (V[q] - V[b])[0] + d[2] * (V[q] - V[b])[2]))
            a, b = b, c[0]
    out, kind = [], []
    if old_poly is not None: shapely.prepare(near := old_poly.buffer(.3))
    run = []
    def flush():
        i = 0
        while i < len(run):  # as long as the outline is straight (1 cm), at most 12 m in one piece
            j = i + 1; a = V[run[i][0]]
            while j < len(run):
                b = V[run[j][1]]; d = b - a; l = np.hypot(d[0], d[2]); q = V[[r[1] for r in run[i:j]]] - a; t = (q[:, 0] * d[0] + q[:, 2] * d[2]) / max(l, 1e-9) ** 2
                if l > 12.2 or np.abs(q[:, 0] * d[2] - q[:, 2] * d[0]).max() / max(l, 1e-9) > .01 or np.abs(q[:, 1] - d[1] * t).max() > .01 or t.min() < 0 or t.max() > 1: break
                j += 1
            out.append(np.r_[a, V[run[j - 1][1]]]); kind.append(run[i][2]); i = j
        run.clear()
    for a, b, m in lines:
        hm = (V[a, 1] + V[b, 1]) / 2; c = (V[a] + V[b])[[0, 2]] / 2; s = S[F[m]['s']]; k = 0 if hm < .22 or (old_poly is not None and near.contains(Point(*c))) else 1 if s.x else 2
        if run and (run[-1][1] != a or run[-1][2] != k): flush()
        run.append((a, b, k))
    flush(); go = {a: (a, b, k) for a, b, k in B}; ends = {b for _, b, _ in B}
    for a in [a for a in go if a not in ends] + list(go):  # barriers in the middle, each from its beginning
        while a in go: q = go.pop(a); run.append(q); a = q[1]
        flush()
    return V, I, np.array(out), np.array(kind, np.uint8), cnt

# ---- piers
def piers(S, F, solid, log, step=31., top=1.75):
    """Regular spans of about 32 m along every strand; one column where no road runs below, else two beside the road. [x, z, deck height, yaw, width of the beam, column, second column]"""
    T = STRtree([f['poly'] for f in F]); fh = np.array([f['h'] for f in F]); shapely.prepare(solid); P = []; lost = []; longest = []; who = []
    for s in S: s.sup = []
    def deck(q, h, tol=1.1): return any(abs(fh[m] - h) < tol for m in T.query(Point(*q), predicate='dwithin', distance=.05))
    for s in S:
        if s.turn: continue
        high = s.h > 4.4; k = np.where(high)[0]
        if not len(k): continue
        for run in np.split(k, np.where(np.diff(k) > 1)[0] + 1):
            a, b = s.s[run[0]], s.s[run[-1]]; n = max(1, round((b - a) / step)); had = []
            for t in range(n):
                s0 = a + (t + .5) * (b - a) / n; best = None
                for ds in (0, 3, -3, 6, -6, 9, -9, 12, -12, 15, -15, 18, -18):
                    if abs(ds) > 9 and best is not None: break
                    x = np.clip(s0 + ds, a, b); u = np.interp(x, s.s, np.arange(len(s.p))); j = int(round(u)); c = np.array([np.interp(x, s.s, s.p[:, i]) for i in (0, 1)]); h = float(at_(s.h, u)); d = s.t[j]; v = np.array([-d[1], d[0]])
                    same = [q for q in P if abs(q[2] - h) < 1.6 and abs((c - q[:2]) @ d) < 15 and abs((c - q[:2]) @ np.array([math.cos(q[3]), -math.sin(q[3])])) < q[4] / 2 + .5]
                    if same: best = 'has'; had.append(x); break
                    w = []
                    for sg in (1, -1):
                        e = 1.
                        while e < 17 and deck(c + v * sg * e, h): e += .4
                        w.append(e - .4)
                    m = c + v * (w[0] - w[1]) / 2; wd = w[0] + w[1]
                    low = unary_union([F[i]['poly'] for i in T.query(Point(*m).buffer(24), predicate='intersects') if fh[i] < h - 2.4] or [Point(0, 0)]).buffer(1.3); high_ = lambda q: any(h + 1.1 < fh[i] < h + 4 for i in T.query(Point(*q)))
                    good = lambda o: not solid.intersects(Point(*(m + v * o)).buffer(1.05)) and not low.contains(Point(*(m + v * o)))
                    off = next((o for o in sorted(np.arange(-wd / 2 + 1.3, wd / 2 - 1.2, .5), key=abs) if good(o)), None); cost = abs(ds) + .8 * max([15 - math.dist(m, q[:2]) for q in P if abs(q[2] - h) < 3 and math.dist(m, q[:2]) < 15], default=0)
                    if off is not None: q = (off, off); cost += abs(off) * (3 if wd < 9 else 1.2)
                    else:
                        l = next((o for o in np.arange(wd / 2 + .2, 24, .5) if good(-o)), None); r = next((o for o in np.arange(wd / 2 + .2, 24, .5) if good(o)), None)
                        if l is None or r is None or l + r > 38: continue
                        q = (-l, r); cost += 9 + (l + r - wd) * .8
                    if best is None or cost < best[0]: best = (cost, (*m, h, math.atan2(-d[0], -d[1]), wd, *q), x)
                    if best[0] < 1.5: break
                if best is None: lost.append(tuple(np.round([np.interp(s0, s.s, s.p[:, i]) for i in (0, 1)]).astype(int)))
                elif best != 'has': P.append(np.array(best[1])); had.append(best[2]); who.append((s.i, best[2]))
            g = np.diff(sorted([a, *had, b])); s.sup.append(sorted(had))
            if len(g) and g.max() > 50: longest.append((round(float(g.max())), s.i, *np.round([np.interp(sorted([a, *had, b])[g.argmax()], s.s, s.p[:, i]) for i in (0, 1)]).astype(int).tolist()))
    log('piers', len(P), 'portals', sum(q[5] != q[6] for q in P), 'no place at', lost, 'spans over 50 m', longest); return np.array(P), who

def corridor(S, E, out, kind, log):
    """Does anything stand in a lane? Edges with a parapet inside the carriageway of a line of travel at its height."""
    k = np.where(kind > 0)[0]; Q = shapely.linestrings(out[k][:, [0, 2, 3, 5]].reshape(-1, 2, 2)); T = STRtree(Q); y = (out[k, 1] + out[k, 4]) / 2; bad = []
    for s in S:
        w = 2.7 if s.link else 3.1
        for a in range(0, len(s.p) - 1, 5):
            b = min(len(s.p) - 1, a + 5); c = LineString(s.p[a:b + 1]).buffer(w, cap_style=2); h = s.h[a:b + 1].mean()
            for m in T.query(c, predicate='intersects'):
                if abs(y[m] - h) < 1.3 and Q[m].intersection(c).length > .1: bad.append((s.i, round(float(LineString(s.p[a:b + 1]).distance(Q[m])), 1), *out[k[m], [0, 1, 2]].round(1).tolist(), int(kind[k[m]])))
    log('edges in a lane', len(bad)); return bad

def rebuild(A, FLY, GROUND, RAILS, log=print):
    S, E, ground, old, spot, moved = strands(A, FLY); rel = relations(S, log); profile(S, rel, ground, old, log); rel = relations(S, log)
    log('raised ways:', len(S), 'lines,', round(sum(s.s[-1] for s in S)), 'm, moved at most', round(moved, 2), 'm, steepest', round(max(float(np.abs(s.slope).max()) for s in S if not s.turn) * 100, 1), '%')
    V = np.asarray(A['fV'], float).reshape(-1, 3); I = np.asarray(A['fI']).reshape(-1, 3); t = V[I]; t = t[t[:, :, 0].mean(1) > 2990]; old_poly = unary_union([Polygon(q).buffer(.02) for q in t[:, :, [0, 2]]]) if old else None
    F = faces(S, rel, old_poly, old, log); V, I, out, kind, _ = mesh(S, F, old_poly, log); near = lambda q: q[0].size
    solid = unary_union([LineString(p).buffer(w / 2 + .1) for p, w, k in GROUND if k not in ('path', 'footway', 'steps', 'pedestrian') and len(p) > 1] + [LineString(p).buffer(2.6) for p in RAILS if len(p) > 1]); P, who = piers(S, F, solid, log); bad = corridor(S, E, out, kind, log); [log('  ', b) for b in bad[:20]]
    # what crosses what, and how much room there is
    for s in S:
        for o in S:
            if s.i < o.i and s.box.intersects(o.box):
                x = LineString(s.p).intersection(LineString(o.p))
                for c in shapely.get_coordinates(x):
                    a, b = at_(s.h, project(s, c)[0][0]), at_(o.h, project(o, c)[0][0])
                    if .3 < abs(a - b) < 5.4: log('  little room where one deck crosses another', c.round(), round(float(a), 1), round(float(b), 1))
    G, X_, U_, PK = fit(S, F, rel, P, who, V, out, kind, log)
    # the roads get the new lines and heights: as few points as keep them within 3 cm (heights 1 cm) of the surface
    line = {}
    for s in S:
        own = np.array(s.own); ks = sorted(s.node); 
        for a, b, e in zip(ks, ks[1:], s.edges):
            k, i = [a], a
            while i < b:
                m = min(b, i + 9)
                while m > i + 1:
                    f = (s.s[i:m + 1] - s.s[i]) / (s.s[m] - s.s[i]); L = s.p[i] + (s.p[m] - s.p[i]) * f[:, None]
                    if np.hypot(*(s.p[i:m + 1] - L).T).max() < .03 and np.abs(s.h[i:m + 1] - s.h[i] - (s.h[m] - s.h[i]) * f).max() < .01: break
                    m -= 1
                k.append(m); i = m
            line[e] = (s.p[k], height(S, s.i, s.p[k], s.h[k]) if not s.turn else s.h[k])
    assert set(line) == set(E); O = np.r_[0, np.cumsum(np.asarray(A['eN']).astype(int))]; X, H = A['eXZ'].reshape(-1, 2), A['eH']; N = A['nXZ'].reshape(-1, 2).copy()
    for v, (p, _) in spot.items(): N[v] = p
    L = [(line[e][0], line[e][1]) if e in line else (X[O[e]:O[e + 1]], H[O[e]:O[e + 1]]) for e in range(len(A['eN']))]
    A['nXZ'] = N.astype('f4').ravel(); A['eN'] = np.array([len(p) for p, _ in L]).astype(A['eN'].dtype); A['eXZ'] = np.concatenate([p for p, _ in L]).astype('f4').ravel(); A['eH'] = np.concatenate([h for _, h in L]).astype('f4')
    was = {k: len(A[k]) for k in ('dV', 'dI', 'dSF', 'dP')}
    A.update(dV=V.astype('f4').ravel(), dI=I.astype('u4'), dS=out.astype('f4').ravel(), dSF=kind.astype('u1'), dP=P.astype('f4').ravel(), dPK=PK, dG=G, dX=X_, dF=U_)
    log('decks: triangles', was['dI'] // 3, '->', len(I) // 3, 'corners', was['dV'] // 3, '->', len(V), 'edges', was['dSF'], '->', len(kind), np.bincount(kind).tolist(), 'piers', was['dP'] // 7, '->', len(P)); return S, F, rel

# ---- what stands on the decks and hangs under them (drawn by src/world/decks.js)
def fit(S, F, rel, P, who, V, out, kind, log):
    """dG I-girders of the expressway, straight from support to support: [ax, ay, az, bx, by, bz] at deck height.
    dX box girders of the others and of tight bends, piece by piece: two times [left edge x z, left foot x z, right foot x z, right edge x z, height], then closed ends (1 the first, 2 the second).
    dF single things, 7 numbers each: kind, x, y, z, yaw, a, b. kind 0 double lamp in the middle, 1 lamp at an edge (a = side of the arm), 2 nose where two decks part (a = width, b = 1 traffic comes towards it), 3 end of a middle barrier at a foot, 4 joint across the deck (a, b = metres to the left and right), 7 the same over a box girder, 5 end of a parapet, 6 wall that closes the ramp's foot below the deck (a, b as 4).
    dPK per pier: 1 expressway (Y column), 0 round column. yaw: -z of the thing looks along the way."""
    G, X, U = [], [], []; T = STRtree([f['poly'] for f in F]); fh = np.array([f['h'] for f in F]); yaw = lambda d: math.atan2(-d[0], -d[1])
    roof = lambda q, h, r=2.6: any(h + 1. < fh[i] < h + 13 for i in T.query(Point(*q).buffer(r), predicate='intersects'))
    for s in S:  # how much of the deck is a strand's own, left and right
        s.el, s.er = s.deck.copy(), s.deck.copy(); s.twin = np.full(len(s.p), -1)
    for i, j, a, z, kind_, _, _ in rel:
        s, o = S[i], S[j]; k = np.arange(a, z + 1); u, d, _ = project(o, s.p[k], h=s.h[k]); ok = (np.abs(d) < 60) & (np.abs(at_(o.h, u) - s.h[k]) < .8); k, d, u = k[ok], d[ok], u[ok]
        if kind_ == 'twin': w = np.minimum(np.abs(d) / 2, s.deck[k] + 1.5); s.twin[k] = j
        elif j < i: w = np.abs(d) - at_(o.deck, u)
        else: continue
        for g, side in ((d > 0, s.el), (d < 0, s.er)): side[k[g]] = np.where(kind_ == 'twin', w[g], np.minimum(side[k[g]], w[g]))
    xy = lambda s, x: np.array([np.interp(x, s.s, s.p[:, 0]), np.interp(x, s.s, s.p[:, 1])]); at = lambda s, v, x: float(np.interp(x, s.s, v)); nor = lambda s, x: s.n[int(round(np.interp(x, s.s, np.arange(len(s.p)))))]
    for s in S:
        if s.turn: k = [(0, len(s.p) - 1)]
        high = s.h > 3.2; k = np.where(high)[0]
        if not len(k): continue
        runs = [(s.s[r[0]], s.s[r[-1]]) for r in np.split(k, np.where(np.diff(k) > 1)[0] + 1)]
        for a, b in runs:
            sup = sorted({round(x, 2) for q in s.sup for x in q if a + 6 < x < b - 6}); st = [a, *sup, b]
            for x, e in ((a, 0), (b, 1)):  # feet: the space under the deck is closed there
                if 0 < x < s.s[-1] - .1 and at(s, s.h, x) < 4: U.append((6, *xy(s, x)[[0]], at(s, s.h, x), xy(s, x)[1], yaw(nor(s, x)[[1, 0]] * (1, -1)), at(s, s.el, x), at(s, s.er, x)))
            spans = []
            for x0, x1 in zip(st, st[1:]):
                m = (s.s >= x0) & (s.s <= x1); p, q = xy(s, x0), xy(s, x1); l = math.dist(p, q); sag = np.abs((s.p[m] - p) @ np.array([-(q - p)[1], (q - p)[0]]) / l).max() if m.any() else 0
                spans.append((x0, x1, bool(s.x and sag < .55 and not s.turn)))
            for x0, x1, straight in spans:
                if straight:
                    L0, R0, L1, R1 = at(s, s.el, x0), at(s, s.er, x0), at(s, s.el, x1), at(s, s.er, x1); D0, D1 = at(s, s.deck, x0), at(s, s.deck, x1); tw = s.twin[int(np.interp((x0 + x1) / 2, s.s, np.arange(len(s.p))))] >= 0
                    if not tw: L0 = R0 = D0; L1 = R1 = D1
                    n = max(2, round((L0 + R0 + L1 + R1) / 2 / 2.7)); 
                    for g in range(n):
                        f = (g + .5) / n; o0, o1 = -R0 + (L0 + R0) * f, -R1 + (L1 + R1) * f; p, q = xy(s, x0) + nor(s, x0) * o0, xy(s, x1) + nor(s, x1) * o1; t = np.linspace(0, 1, 13); c = p + (q - p) * t[:, None]; keep = np.ones(13, bool); hc = at(s, s.h, x0) + (at(s, s.h, x1) - at(s, s.h, x0)) * t
                        for j in s.with_:
                            o = S[j]
                            if j < s.i and not o.turn: u, d, by = project(o, c, h=hc, tol=1.); keep &= ~((np.abs(d) < at_(o.deck, u) + .5) & (by < .5))
                        if keep.sum() < 3: continue
                        r = np.where(keep)[0]; t0, t1 = t[r[0]], t[r[-1]]; y = lambda t_: at(s, s.h, x0) + (at(s, s.h, x1) - at(s, s.h, x0)) * t_; G.append((*(p + (q - p) * t0)[[0]], y(t0), (p + (q - p) * t0)[1], (p + (q - p) * t1)[0], y(t1), (p + (q - p) * t1)[1]))
                else:
                    K = stations(s, s.near); K = [i for i in K if x0 - .01 <= s.s[i] <= x1 + .01]; Q = sorted({x0, x1, *[float(s.s[i]) for i in K if s.s[i] - x0 > 1.5 and x1 - s.s[i] > 1.5]}); sec = []
                    for x in Q:
                        l, r = at(s, s.el, x), at(s, s.er, x)
                        if l + r < 3.4: sec.append(None); continue
                        c, v, h = xy(s, x), nor(s, x), at(s, s.h, x); D = at(s, s.deck, x); fl = l - (2.1 if l > D - .2 else .55); fr = r - (2.1 if r > D - .2 else .55); sec.append((*(c + v * (l - .22)), *(c + v * fl), *(c - v * fr), *(c - v * (r - .22)), h))
                    for i in range(len(sec) - 1):
                        if sec[i] is None or sec[i + 1] is None: continue
                        first = i == 0 and (x0 == a or not_box(spans, x0)) or i > 0 and sec[i - 1] is None; last = i == len(sec) - 2 and (x1 == b or not_box(spans, x1, 0)) or i < len(sec) - 2 and sec[i + 2] is None; X.append((*sec[i], *sec[i + 1], (1 if first else 0) + (2 if last else 0)))
            # joints and lamps stand at the supports
            for n, x in enumerate(st):
                i = int(round(np.interp(x, s.s, np.arange(len(s.p))))); c, v, h = xy(s, x), nor(s, x), at(s, s.h, x); d = s.t[i]; el, er, D = at(s, s.el, x), at(s, s.er, x), at(s, s.deck, x)
                if el + er > 3 and (s.x or n % 2 == 0): U.append((4 if any(q and (abs(y0 - x) < .01 or abs(y1 - x) < .01) for y0, y1, q in spans) else 7, c[0], h, c[1], yaw(d), el, er))
                if x in (a, b) or s.turn: continue
                j = s.twin[i]
                if j >= 0:
                    if j > s.i: sg = 1 if el < D + 1.5 and abs(project(S[j], c, h=[h])[1][0]) and (S[j].p[int(round(project(S[j], c, h=[h])[0][0]))] - c) @ v > 0 else -1; q = c + v * sg * (el if sg > 0 else er); roof(q, h) or U.append((0, q[0], h, q[1], yaw(d), 0, 0))
                else:
                    for sg in (-1, 1):  # at the right edge, else at the left one
                        e = el if sg > 0 else er
                        if e > D - .1 and not any(abs(project(S[m], c + v * sg * (e + .8), h=[h], tol=1.)[1][0]) < at_(S[m].deck, project(S[m], c + v * sg * (e + .8), h=[h], tol=1.)[0][0]) for m in s.with_):
                            q = c + v * sg * (e - .1); roof(q, h) or U.append((1, q[0], h, q[1], yaw(d), -sg, 0)); break
    # noses: where the gap between two parting decks has grown to 1.2 m
    seen = []
    for i, j, a, z, kind_, _, _ in rel:
        if i < j or kind_ == 'apart': continue
        s, o = S[i], S[j]
        for k, st in ((a, -1), (z, 1)):
            if k < 3 or k > len(s.p) - 4: continue
            for m in range(k, k + st * 30, st):
                if not 0 < m < len(s.p) - 1: break
                u, d, by = (float(q[0]) for q in project(o, s.p[m], h=[s.h[m]], tol=3.)); gap = abs(d) - s.deck[m] - at_(o.deck, u)
                if gap > 2 * ROUND - .02:
                    w = np.sign(d); g = s.p[m] + (np.array([at_(o.p[:, 0], u), at_(o.p[:, 1], u)]) - s.p[m]) / max(abs(d), .1) * (s.deck[m] + gap / 2); f = s.t[m] * st; y = (s.h[m] + at_(o.h, u)) / 2
                    if y > .5 and abs(s.h[m] - at_(o.h, u)) < 1 and not any(math.dist(g, q) < 5 for q in seen): seen.append(g); U.append((2, g[0], y, g[1], yaw(f), 2 * ROUND, 1 if st > 0 or kind_ == 'twin' else 0))
                    break
    # ends of parapets and barriers
    first, last = {}, {}
    for q, k in zip(out, kind):
        if k: first[tuple(np.round(q[[0, 2]], 2))] = (q, k); last[tuple(np.round(q[[3, 5]], 2))] = (q, k)
    for mine, other, sg in ((first, last, -1), (last, first, 1)):
        for c, (q, k) in mine.items():
            if c in other: continue
            d = (q[3:] - q[:3])[[0, 2]] * sg; d /= np.hypot(*d) + 1e-9; e = q[:3] if sg < 0 else q[3:]; U.append((3 if k == 3 else 5, *e, yaw(d), sg, k))
    PK = np.zeros(len(P), 'u1')
    for n, (i, x) in enumerate(who): PK[n] = 1 if S[i].x else 0
    G, X, U = (np.array(q, 'f4').ravel() for q in (G, X, U)); log('girders', len(G) // 6, 'box pieces', len(X) // 19, 'things on the deck', np.bincount(U[::7].astype(int)).tolist()); return G, X, U, PK

def not_box(spans, x, side=1):
    """Does the span before (side 1) or after x have straight girders instead of a box?"""
    return any(st and abs((b if side else a) - x) < .01 for a, b, st in spans)

# ---- houses
def houses(A, meta, slot, CH, log):
    """The decks moved by up to 2 m in places: a house whose corner now stands in one steps back (numbers and corners stay), one that lies under it for the most part becomes lower."""
    V = A['dV'].reshape(-1, 3); T3 = V[A['dI'].reshape(-1, 3)].astype(float); tri = shapely.polygons(T3[:, :, [0, 2]]); ST = STRtree(tri); bO = np.r_[0, np.cumsum(A['bN'].astype(int))]; X = A['bXZ'] = A['bXZ'].copy(); L = A['bLv'] = A['bLv'].copy(); n = [0, 0, 0]
    for c, k in slot.items():
        if k + 1 >= len(A['bStart']) or not len(ST.query(shapely.box(c[0] * CH, c[1] * CH, c[0] * CH + CH, c[1] * CH + CH))): continue
        for b in range(A['bStart'][k], A['bStart'][k + 1]):
            q = X[bO[b] * 2:bO[b + 1] * 2].reshape(-1, 2) / 32 + np.array(c) * CH; p = Polygon(q).buffer(0); j = ST.query(p.buffer(.3), predicate='intersects')
            if not len(j): continue
            h = float(T3[j][:, :, 1].min()); D = unary_union(list(tri[j])).buffer(.02); a = D.intersection(p.buffer(.2)).area
            if L[b] * 3.2 < h - 2.2 or a < .3: continue
            if a < .25 * p.area:
                D = unary_union(list(tri[ST.query(p.buffer(6), predicate='intersects')])).buffer(.35, join_style=2); w = q.copy()
                for i, v in enumerate(q):
                    if D.contains(Point(*v)): w[i] = shapely.get_coordinates(shapely.ops.nearest_points(D.boundary, Point(*v))[0])[0]
                g = Polygon(w)
                if g.is_valid and g.area > .7 * p.area and D.buffer(-.35).intersection(g).area < a * .3: X[bO[b] * 2:bO[b + 1] * 2] = np.round((w - np.array(c) * CH) * 32).astype(X.dtype).ravel(); n[0] += 1; continue
            f = max(1, int((h - 2.4) // 3.2))
            if f < L[b]: L[b] = f; n[1] += 1
            else: n[2] += 1
    log('houses at a deck: stepped back', n[0], 'lower', n[1], 'left as they are', n[2])
