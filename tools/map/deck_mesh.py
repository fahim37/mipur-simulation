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
DS = 2.; SMOOTH = 9.; ROUND = 1.3; SPLIT = .25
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
        if n > 12 and np.ptp(s.dk0) > .05: k = np.exp(-.5 * (np.arange(-30, 31) * DS / 20) ** 2); k /= k.sum(); s.deck = np.convolve(np.pad(s.dk0, 30, mode='edge'), k, 'valid')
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
            k = np.where((np.abs(d) < w + np.where(twin & (dh < (9 if ex else .7)), 3., -.3)) & (by < .5))[0]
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
        s, o = S[i], S[j]; u, d, by = project(o, s.p[a:z + 1], h=s.h0[a:z + 1]); w = np.clip((s.deck[a:z + 1] + at_(o.deck, u) - np.abs(d) + (3 if kind == 'twin' else 0)) / .8, 0, 1) * (by < .5)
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
    for s in S: s.wl = s.deck.copy(); s.wr = s.deck.copy(); s.near = np.zeros(len(s.p), bool); s.with_ = set(); s.tl = np.zeros(len(s.p), bool); s.tr = s.tl.copy()
    for i, j, a, z, kind, _, _ in rel:
        s, o = S[i], S[j]; s.near[max(0, a - 4):z + 5] = True; s.with_.add(j); o.with_.add(i)
        if kind == 'twin':
            k = np.arange(a, z + 1); u, d, _ = project(o, s.p[k], h=s.h[k]); ok = np.abs(d) < 1e3; k, d = k[ok], d[ok]; w = np.abs(d) / 2 + (0 if i < j else .8); w = np.minimum(w, s.deck[k] + 2.4)
            for g, side, had in ((d > 0, s.wl, s.tl), (d < 0, s.wr, s.tr)): side[k[g]] = np.where(had[k[g]], np.minimum(side[k[g]], w[g]), w[g]); had[k[g]] = True  # beside two of them the nearer one counts, else the barrier in the middle would jump
    F = []
    for s in S:
        if s.turn: F.append(dict(poly=LineString(np.r_[[s.p[0] - s.t[0] * 2], s.p, [s.p[-1] + s.t[-1] * 2]]).simplify(.02).buffer(float(s.deck.max()), cap_style=2, quad_segs=3), s=s.i, h=float(s.h.mean()))); continue
        K = stations(s, s.near); L = s.p + s.n * s.wl[:, None]; R = s.p - s.n * s.wr[:, None]
        for a, b in zip(K, K[1:]):
            q = Polygon([L[a], R[a], R[b], L[b]])
            if not q.is_valid: q = q.convex_hull
            F.append(dict(poly=q, s=s.i, h=float((s.h[a] + s.h[b]) / 2), x=(float(s.s[a]), float(s.s[b]))))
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
    # wedges and slots between two decks at one height are closed where they are narrower than 2 ROUND; the end is round. In pieces of at most 24 m along the less important strand
    T = STRtree([f['poly'] for f in out]); fill = []; pairs = set()
    for s in S:
        if s.turn: continue
        for o in S:
            if o.i >= s.i or o.turn or not s.box.intersects(o.box): continue
            u, d, by = project(o, s.p, h=s.h, tol=1.2); gap = np.abs(d) - s.deck - at_(o.deck, u); ok = (gap < 2 * ROUND + .5) & (gap > -2.) & (by < 1.) & (np.abs(at_(o.h, u) - s.h) < SPLIT * 1.4) & (s.h > .6)
            k = np.where(ok)[0]
            if not len(k) or not (gap[k] > .02).any(): continue
            for run in np.split(k, np.where(np.diff(k) > 2)[0] + 1):
                a, b = max(0, run[0] - 2), min(len(s.p) - 1, run[-1] + 2); kk = run[len(run) // 2]; sd = np.sign((np.array([at_(o.p[:, 0], u[kk]), at_(o.p[:, 1], u[kk])]) - s.p[kk]) @ s.n[kk]) or 1.
                for c in range(a, b, 12):
                    e = min(b, c + 12); w = s.deck[c:e + 1] + 3.4; band = Polygon(np.r_[s.p[c:e + 1] - s.n[c:e + 1] * .1 * sd, (s.p[c:e + 1] + s.n[c:e + 1] * (w * sd)[:, None])[::-1]]).buffer(0)
                    if band.area < .1: continue
                    hk = float(s.h[c:e + 1].mean()); reg = band.buffer(6); near = [out[m]['poly'] for m in T.query(reg, predicate='intersects') if out[m]['s'] in {i for i in (s.i, o.i)} | s.with_ | o.with_ and abs(out[m]['h'] - hk) < .6 + .07 * out[m]['poly'].distance(band)]
                    if not near: continue
                    N_ = unary_union(near); x = N_.buffer(.004, join_style=2).buffer(ROUND, quad_segs=4).buffer(-ROUND - .004, quad_segs=4).difference(N_).intersection(band)
                    for q in shapely.get_parts(x):
                        if q.geom_type != 'Polygon' or q.area < .02 or q.buffer(-.015).is_empty: continue
                        q = Polygon(q.exterior).simplify(.008); v = np.array(q.representative_point().coords[0]); hv = at_(s.h, project(s, v, h=[hk], tol=3.)[0][0]); fill.append(dict(poly=q, s=s.i, o=o.i, h=float(hv), fill=True, x=(float(s.s[c]), float(s.s[e])))); pairs.add((s.i, o.i))
    done = []
    for f in fill:
        g = f['poly']
        for m in T.query(g, predicate='intersects'):
            if abs(out[m]['h'] - f['h']) < 1.5 and not g.is_empty: g = g.difference(out[m]['poly'])
        for o in done:
            if abs(o['h'] - f['h']) < 1 and o['poly'].intersects(g): g = g.difference(o['poly'])
        for q in shapely.get_parts(g):
            if q.geom_type == 'Polygon' and q.area > .01 and not q.buffer(-.01).is_empty: done.append(dict(f, poly=q))
    for i, j in pairs: S[i].with_.add(j); S[j].with_.add(i)
    have = STRtree([f['poly'] for f in out + done]); every = out + done; soft = []
    for i, j, a, z, kind, _, _ in rel:
        s, o = S[i], S[j]
        if i < j or kind != 'join' or s.turn or o.turn: continue
        for es in (s.p + s.n * s.wl[:, None], s.p - s.n * s.wr[:, None]):
            for eo in (o.p + o.n * o.wl[:, None], o.p - o.n * o.wr[:, None]):
                ls, lo = LineString(es), LineString(eo)
                for c in shapely.get_coordinates(ls.intersection(lo)):
                    c = Point(*c); ks, ko = ls.project(c), lo.project(c); hs, ho = float(at_(s.h, project(s, c.coords[0])[0][0])), float(at_(o.h, project(o, c.coords[0])[0][0]))
                    if abs(hs - ho) > .5 or min(hs, ho) < .3: continue
                    T_ = min(22., ls.length / 3, lo.length / 3); at_l = lambda l, k, q: np.array(l.interpolate(min(max(k + q, 0), l.length)).coords[0]); C = np.array(c.coords[0])
                    def outside(p, x): u_, d_, _ = (float(q[0]) for q in project(x, p)); return abs(d_) > float(at_(x.wl if d_ > 0 else x.wr, u_)) + .02
                    for u in (1, -1):
                        for w in (1, -1):
                            p, q = at_l(ls, ks, 6 * u), at_l(lo, ko, 6 * w)
                            if not outside(p, o) or not outside(q, s): continue
                            x, y = (p - C) / (np.hypot(*(p - C)) + 1e-9), (q - C) / (np.hypot(*(q - C)) + 1e-9); g = math.degrees(math.acos(np.clip(x @ y, -1, 1)))
                            if g < 125 or g > 178.8: continue
                            A_, B_ = at_l(ls, ks, T_ * u), at_l(lo, ko, T_ * w); v = np.linspace(0, 1, 7)[:, None]; bez = A_ * (1 - v) ** 2 + 2 * C * v * (1 - v) + B_ * v ** 2
                            inn = lambda x, p: p + (np.array([np.interp(project(x, p)[0][0], np.arange(len(x.p)), x.p[:, c_]) for c_ in (0, 1)]) - p) * .12
                            poly = Polygon(np.r_[bez, [inn(o, at_l(lo, ko, T_ * w * m)) for m in np.linspace(1, .1, 10)], [inn(o, C)], [inn(s, C)], [inn(s, at_l(ls, ks, T_ * u * m)) for m in np.linspace(.1, 1, 10)]]).buffer(0)  # its inner side lies inside the decks, which are cut off it
                            for m in have.query(poly, predicate='intersects'):
                                if abs(every[m]['h'] - hs) < 1.5: poly = poly.difference(every[m]['poly'])
                            for m in soft:
                                if abs(m['h'] - hs) < 1.5 and m['poly'].intersects(poly): poly = poly.difference(m['poly'])
                            ux = s.s[int(round(project(s, C)[0][0]))]
                            for q_ in shapely.get_parts(poly):
                                if q_.geom_type == 'Polygon' and q_.area > .02 and not q_.buffer(-.01).is_empty: soft.append(dict(poly=q_, s=s.i, o=o.i, h=float(hs), fill=True, x=(float(ux) - T_, float(ux) + T_)))
    log('rounded corners', len(soft)); done += soft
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
    for v, L in want.items():
        own = [h for h, m in L if not F[m].get('fill')]
        if own and len(own) < len(L): want[v] = [(h if not F[m].get('fill') else min(own, key=lambda q: abs(q - h)) if min(abs(q - h) for q in own) < .4 else h, m) for h, m in L]
    V, at = [], {}
    for v, L in want.items():
        L.sort(); g = [[L[0]]]
        for h in L[1:]: (g[-1].append(h) if h[0] - g[-1][0][0] < SPLIT else g.append([h]))
        for q in g:
            y = sum(h for h, _ in q) / len(q)
            for _, m in q: at[(v, m)] = len(V)
            V.append((P[v][0], max(0., y), P[v][1]))
    V = np.array(V); I, cnt, face = [], {}, [None] * len(F)
    for m, q in enumerate(new):
        if not q: continue
        ids = [[at[(int(v), m)] for v in r] for r in q]; p = np.concatenate([V[r][:, [0, 2]] for r in ids]); k = triangulate_float64(p, np.cumsum([len(r) for r in ids]).astype(np.uint32)); fl = np.concatenate(ids); I.append(fl[k]); face[m] = (ids, fl[k].reshape(-1, 3))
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
    # a hole smaller than a person's step between slabs is no edge: it is closed, else a scrap of parapet would stand on the road
    keep, i, shut = [], 0, []
    while i < len(lines):
        j = i
        while j + 1 < len(lines) and lines[j][1] == lines[j + 1][0] and lines[j][1] != lines[i][0]: j += 1
        r = lines[i:j + 1]
        if lines[j][1] == lines[i][0] and len(r) > 1 and sum(math.dist(V[a], V[b]) for a, b, _ in r) < 5 and Polygon([V[a][[0, 2]] for a, _, _ in r]).area < .8 if len(r) > 2 else False:
            c = [a for a, _, _ in r]; f = triangulate_float64(V[c][:, [0, 2]], np.array([len(c)], np.uint32)); m = r[0][2]; f = np.array(c)[f].reshape(-1, 3); shut.append(tuple(V[c[0]][[0, 2]].round().astype(int).tolist()))
            if len(f): face[m] = (face[m][0], np.r_[face[m][1], f])
        else: keep += r
        i = j + 1
    if shut: lines = keep; I = np.concatenate([q[1].ravel() for q in face if q is not None]); log('small holes closed', len(shut), shut[:12])
    out, kind = [], []
    if old_poly is not None: shapely.prepare(near := old_poly.buffer(.3))
    KD = [0 if (V[a, 1] + V[b, 1]) / 2 < .22 or (old_poly is not None and near.contains(Point(*((V[a] + V[b])[[0, 2]] / 2)))) else 1 if S[F[m]['s']].x else 2 for a, b, m in lines]; LN = np.array([math.dist(V[a], V[b]) for a, b, _ in lines])
    for _ in range(3):  # short stretches take the kind of what lies on both sides of them
        g = [0] + [i for i in range(1, len(lines)) if lines[i][0] != lines[i - 1][1] or KD[i] != KD[i - 1]] + [len(lines)]
        for n in range(1, len(g) - 2):
            a, b = g[n], g[n + 1]
            if KD[a] and lines[a][0] == lines[a - 1][1] and lines[b][0] == lines[b - 1][1] and KD[a - 1] and KD[a - 1] == KD[b] and LN[a:b].sum() < 45: KD[a:b] = [KD[b]] * (b - a)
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
    for (a, b, m), k in zip(lines, KD):
        if run and (run[-1][1] != a or run[-1][2] != k): flush()
        run.append((a, b, k))
    flush(); go = {a: (a, b, k) for a, b, k in B}; ends = {b for _, b, _ in B}
    for a in [a for a in go if a not in ends] + list(go):  # barriers in the middle, each from its beginning
        while a in go: q = go.pop(a); run.append(q); a = q[1]
        flush()
    return V, I, np.array(out), np.array(kind, np.uint8), face, np.array([(a, b) for a, b, _ in lines])

# ---- piers
def piers(S, F, solid, log, step=31., top=1.75, room=lambda wd: 1.7 if wd > 15 else 1.4, built=None):
    """Regular spans of about 32 m along every strand; one column where no road runs below, else two beside the road. [x, z, deck height, yaw, width of the beam, column, second column]. room: metres from the middle of a column that must be free of street, for a beam of that width (half the column as decks.js draws it, and 0.35 m)"""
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
                    good = lambda o: not solid.intersects(Point(*(m + v * o)).buffer(room(wd))) and not low.contains(Point(*(m + v * o)))
                    off = next((o for o in sorted(np.arange(-wd / 2 + 1.3, wd / 2 - 1.2, .5), key=abs) if good(o)), None); cost = abs(ds) + .8 * max([15 - math.dist(m, q[:2]) for q in P if abs(q[2] - h) < 3 and math.dist(m, q[:2]) < 15], default=0)
                    if off is not None: q = (off, off); cost += abs(off) * (3 if wd < 9 else 1.2)
                    else:
                        l = next((o for o in np.arange(wd / 2 + .2, 24, .5) if good(-o)), None); r = next((o for o in np.arange(wd / 2 + .2, 24, .5) if good(o)), None)
                        if l is None or r is None or l + r > 38: continue
                        q = (-l, r); cost += 9 + (l + r - wd) * .8
                    if built is not None: cost += 7 * sum(built.intersects(Point(*(m + v * o)).buffer(1.1)) for o in set(q))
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

def rebuild(A, FLY, GROUND, RAILS, log=print, barrier=True, room=None, built=None):
    S, E, ground, old, spot, moved = strands(A, FLY); rel = relations(S, log); profile(S, rel, ground, old, log); rel = relations(S, log)
    log('raised ways:', len(S), 'lines,', round(sum(s.s[-1] for s in S)), 'm, moved at most', round(moved, 2), 'm, steepest', round(max(float(np.abs(s.slope).max()) for s in S if not s.turn) * 100, 1), '%')
    V = np.asarray(A['fV'], float).reshape(-1, 3); I = np.asarray(A['fI']).reshape(-1, 3); t = V[I]; t = t[t[:, :, 0].mean(1) > 2990]; old_poly = unary_union([Polygon(q).buffer(.02) for q in t[:, :, [0, 2]]]) if old else None
    F = faces(S, rel, old_poly, old, log); V, I, out, kind, face, free = mesh(S, F, old_poly, log)
    if not barrier: out, kind = out[kind != 3], kind[kind != 3]
    solid = unary_union([LineString(p).buffer(w / 2 + .1) for p, w, k in GROUND if k not in ('path', 'footway', 'steps', 'pedestrian') and len(p) > 1] + [LineString(p).buffer(2.6) for p in RAILS if len(p) > 1]); P, who = piers(S, F, solid, log, built=built, **(dict(room=room) if room else {})); bad = corridor(S, E, out, kind, log); [log('  ', b) for b in bad[:20]]
    # what crosses what, and how much room there is
    for s in S:
        for o in S:
            if s.i < o.i and s.box.intersects(o.box):
                x = LineString(s.p).intersection(LineString(o.p))
                for c in shapely.get_coordinates(x):
                    a, b = at_(s.h, project(s, c)[0][0]), at_(o.h, project(o, c)[0][0])
                    if .3 < abs(a - b) < 5.4: log('  little room where one deck crosses another', c.round(), round(float(a), 1), round(float(b), 1))
    supports(S, P); G, U_, PK = fit(S, F, rel, P, who, V, out, kind, log); BV, BI, IK = belly(S, F, face, V, free, old_poly, log); assert len(IK) * 3 == len(I); SM = mitres(out, kind)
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
    A.update(dV=V.astype('f4').ravel(), dI=I.astype('u4'), dS=out.astype('f4').ravel(), dSF=kind.astype('u1'), dP=P.astype('f4').ravel(), dPK=PK, dG=G, dF=U_, dBV=BV, dBI=BI, dIK=IK, dSM=SM); A.pop('dX', None)
    log('decks: triangles', was['dI'] // 3, '->', len(I) // 3, 'corners', was['dV'] // 3, '->', len(V), 'edges', was['dSF'], '->', len(kind), np.bincount(kind).tolist(), 'piers', was['dP'] // 7, '->', len(P)); return S, F, rel

# ---- what stands on the decks and hangs under them (drawn by src/world/decks.js)
FOOT = 3.2  # from here down walls close the space under a ramp
def supports(S, P):
    """Where each strand crosses the beams of the piers: s.sup = [(metres along, direction across)], so that girders, joints and lamps are exactly over a beam."""
    for s in S:
        s.sup = []
        if s.turn: continue
        got = []
        for q in P:
            r = s.p - q[:2]; k = np.where((np.hypot(*r.T) < 26) & (np.abs(s.h - q[2]) < 1.))[0]
            if len(k) < 2: continue
            d = np.array([-math.sin(q[3]), -math.cos(q[3])]); v = np.array([math.cos(q[3]), -math.sin(q[3])]); al, ac = r @ d, r @ v
            for i in k[:-1]:
                if al[i] * al[i + 1] <= 0 and al[i] != al[i + 1] and abs(s.t[i] @ d) > .8:
                    f = al[i] / (al[i] - al[i + 1]); c = ac[i] + (ac[i + 1] - ac[i]) * f
                    if abs(c) < q[4] / 2 + .6: got.append((s.s[i] + (s.s[i + 1] - s.s[i]) * f, abs(c), v * np.sign(v @ s.n[i])))
        for x, c, v in sorted(got, key=lambda g: g[1]):  # two beams close together: the nearer column carries
            if all(abs(x - y) > 9 for y, _ in s.sup): s.sup.append((float(x), v))
        s.sup.sort(key=lambda g: g[0])

def fit(S, F, rel, P, who, V, out, kind, log):
    """dG I-girders of the expressway, straight from beam to beam: [ax, ay, az, bx, by, bz] at deck height; where one runs into the deck beside it, it ends in the outer girder there.
    s.box: stretches of a strand that get a box girder instead (belly()): [from, to, direction across at both ends].
    dF single things, 7 numbers each: kind, x, y, z, yaw, a, b. kind 0 double lamp in the middle, 1 lamp at an edge (a = side of the arm), 2 board on the nose where two decks part (a = width), 3 end of a middle barrier at a foot, 4 joint across the deck (a, b = metres to the left and right), 7 the same over a box girder, 5 end of a parapet, 6 wall that closes the ramp's foot below the deck (a, b as 4), 8 one stripe of the hatched field before a nose (a = half width, b = how far its ends lie back), 9 post where one kind of parapet meets the other.
    dPK per pier: 1 expressway (Y column), 0 round column. yaw: -z of the thing looks along the way."""
    G, U = [], []; T = STRtree([f['poly'] for f in F]); fh = np.array([f['h'] for f in F]); yaw = lambda d: math.atan2(-d[0], -d[1])
    roof = lambda q, h, r=2.6: any(h + 1. < fh[i] < h + 13 for i in T.query(Point(*q).buffer(r), predicate='intersects'))
    for s in S:  # how much of the deck is a strand's own, left and right
        s.el, s.er = s.deck.copy(), s.deck.copy(); s.twin = np.full(len(s.p), -1); s.box = []
    for i, j, a, z, kind_, _, _ in rel:
        s, o = S[i], S[j]; k = np.arange(a, z + 1); u, d, _ = project(o, s.p[k], h=s.h[k]); ok = (np.abs(d) < 60) & (np.abs(at_(o.h, u) - s.h[k]) < .8); k, d, u = k[ok], d[ok], u[ok]
        if kind_ == 'twin': w = np.minimum(np.abs(d) / 2, s.deck[k] + 1.5); new = (s.twin[k] < 0) | (s.twin[k] > j); k, d, w = k[new], d[new], w[new]; s.twin[k] = j
        elif j < i: w = np.abs(d) - at_(o.deck, u)
        else: continue
        for g, side in ((d > 0, s.el), (d < 0, s.er)): side[k[g]] = np.where(kind_ == 'twin', w[g], np.minimum(side[k[g]], w[g]))
    xy = lambda s, x: np.array([np.interp(x, s.s, s.p[:, 0]), np.interp(x, s.s, s.p[:, 1])]); at = lambda s, v, x: float(np.interp(x, s.s, v)); ix = lambda s, x: int(round(np.interp(x, s.s, np.arange(len(s.p))))); nor = lambda s, x: s.n[ix(s, x)]
    cross = []  # where an outer edge passes the height at which the walls begin
    for q, k in zip(out, kind):
        if k in (1, 2) and (q[1] - FOOT) * (q[4] - FOOT) < 0: f = (FOOT - q[1]) / (q[4] - q[1]); cross.append((q[:3] + (q[3:] - q[:3]) * f)[[0, 2]])
    cross = np.array(cross).reshape(-1, 2); shut = []
    def along(s, x, v, o):
        """The point o metres to the left of the strand on the line across it that a beam gives."""
        n = nor(s, x); t = s.t[ix(s, x)]; q = np.array([-v[1], v[0]]); p = xy(s, x) + n * o; return p + t * (-((p - xy(s, x)) @ q) / (t @ q))
    for s in S:
        high = s.h > FOOT; k = np.where(high)[0]
        if s.turn: s.box = [(0., float(s.s[-1]), None, None)] if s.h.mean() > FOOT else []; continue
        if not len(k): continue
        for r in np.split(k, np.where(np.diff(k) > 1)[0] + 1):
            a, b = float(s.s[r[0]]), float(s.s[r[-1]]); ends = []
            for x, i, o in ((a, r[0], r[0] - 1), (b, r[-1], r[-1] + 1)):  # feet: the space under the deck is closed there, exactly between the two walls
                if 0 <= o < len(s.p) and s.h[o] <= FOOT:
                    x = float(s.s[o] + (s.s[i] - s.s[o]) * (FOOT - s.h[o]) / (s.h[i] - s.h[o] + 1e-9)); c, n, t_ = xy(s, x), nor(s, x), s.t[i]; e = []
                    if len(cross):
                        rr = cross - c; al, ac = rr @ t_, rr @ n
                        for sg in (1, -1):
                            g = np.where((np.abs(al) < 7) & (ac * sg > .8) & (ac * sg < 16))[0]
                            if not len(g): e.append(c + n * sg * at(s, s.el if sg > 0 else s.er, x))  # towards the other direction, which has another height here
                            else: e.append(cross[g[np.argmin(np.abs(ac[g]) + .5 * np.abs(al[g]))]])
                    if len(e) == 2:
                        m, d = (e[0] + e[1]) / 2, e[0] - e[1]; l = np.hypot(*d); d = d / l
                        if not any(math.dist(m, q) < 1.5 for q in shut): shut.append(m); U.append((6, m[0], FOOT, m[1], yaw(np.array([d[1], -d[0]])), l / 2 - .1, l / 2 - .1))
                        n = d * np.sign(d @ n)
                    else: log('foot without two walls', c.round(), len(e))
                    ends.append((x, n))
                else: ends.append((x, nor(s, x)))
            a, b = ends[0][0], ends[1][0]; st = [ends[0], *[q for q in s.sup if a + 6 < q[0] < b - 6], ends[1]]; spans = []
            for (x0, v0), (x1, v1) in zip(st, st[1:]):
                m = (s.s >= x0) & (s.s <= x1); p, q = xy(s, x0), xy(s, x1); l = math.dist(p, q); sag = np.abs((s.p[m] - p) @ np.array([-(q - p)[1], (q - p)[0]]) / l).max() if m.any() else 0; spans.append([x0, x1, bool(s.x and sag < .55), v0, v1])
            for i in range(len(spans)):  # no single span of straight girders between boxes; a winding slip road is a box all the way
                if spans[i][2] and not (i and spans[i - 1][2] or i + 1 < len(spans) and spans[i + 1][2]) and len(spans) > 1: spans[i][2] = False
            if s.link and sum(q[1] - q[0] for q in spans if q[2]) < .6 * (b - a):
                for q in spans: q[2] = False
            for x0, x1, straight, v0, v1 in spans:
                if not straight:
                    if s.box and abs(s.box[-1][1] - x0) < .01: s.box[-1] = (s.box[-1][0], x1, s.box[-1][2], v1)
                    else: s.box.append((x0, x1, v0, v1))
                    continue
                L0, R0, L1, R1 = at(s, s.el, x0), at(s, s.er, x0), at(s, s.el, x1), at(s, s.er, x1); D0, D1 = at(s, s.deck, x0), at(s, s.deck, x1); tw = s.twin[ix(s, (x0 + x1) / 2)] >= 0
                if not tw: L0 = R0 = D0; L1 = R1 = D1
                n = max(2, round((L0 + R0 + L1 + R1) / 2 / 2.7))
                for g in range(n):
                    f = (g + .5) / n; p, q = along(s, x0, v0, -R0 + (L0 + R0) * f), along(s, x1, v1, -R1 + (L1 + R1) * f); t = np.linspace(0, 1, 49); c = p + (q - p) * t[:, None]; keep = np.ones(49, bool); hc = at(s, s.h, x0) + (at(s, s.h, x1) - at(s, s.h, x0)) * t
                    for j in s.with_:
                        o = S[j]
                        if j < s.i and not o.turn and s.twin[ix(s, (x0 + x1) / 2)] != j: u, d, by = project(o, c, h=hc, tol=1.); keep &= ~((np.abs(d) < at_(o.deck, u) - 1.3) & (by < .5))
                    for r_ in np.split(np.arange(49), np.where(np.diff(keep.astype(int)) != 0)[0] + 1):
                        if keep[r_[0]] and (t[r_[-1]] - t[r_[0]]) * math.dist(p, q) > 1.2: t0, t1 = t[r_[0]], t[r_[-1]]; y0, y1 = at(s, s.h, x0), at(s, s.h, x1); G.append((*(p + (q - p) * t0)[[0]], y0 + (y1 - y0) * t0, (p + (q - p) * t0)[1], (p + (q - p) * t1)[0], y0 + (y1 - y0) * t1, (p + (q - p) * t1)[1]))
            # joints and lamps stand at the supports
            for n, (x, v) in enumerate(st):
                i = ix(s, x); c, h = xy(s, x), at(s, s.h, x); d = s.t[i]; el, er, D = at(s, s.el, x), at(s, s.er, x), at(s, s.deck, x); side = [q for x0, x1, q, _, _ in spans if abs(x0 - x) < .01 or abs(x1 - x) < .01]; foot = x in (a, b) and h < FOOT + .3
                if el + er > 1.5 and (s.x or n % 2 == 0 or any(side)) and not foot: e = 1 / max(.8, abs(nor(s, x) @ v)); U.append((4 if any(side) else 7, c[0], h, c[1], yaw(np.array([v[1], -v[0]]) * np.sign(np.array([v[1], -v[0]]) @ d)), el * e, er * e))
                if x in (a, b): continue
                v = nor(s, x); j = s.twin[i]
                if j >= 0:
                    if j > s.i: sg = 1 if (S[j].p[int(round(project(S[j], c, h=[h])[0][0]))] - c) @ v > 0 else -1; q = c + v * sg * (el if sg > 0 else er); roof(q, h) or U.append((0, q[0], h, q[1], yaw(d), 0, 0))
                else:
                    for sg in (-1, 1):  # at the right edge, else at the left one
                        e = el if sg > 0 else er
                        if e > D - .1 and not any(abs(project(S[m], c + v * sg * (e + .8), h=[h], tol=1.)[1][0]) < at_(S[m].deck, project(S[m], c + v * sg * (e + .8), h=[h], tol=1.)[0][0]) + 2.7 for m in s.with_):
                            q = c + v * sg * (e - .1); roof(q, h) or U.append((1, q[0], h, q[1], yaw(d), -sg, 0)); break
    # noses: where the gap between two parting decks has grown to 2 ROUND; the hatched field before it fills what lies between the lines of the two ways
    seen = []
    for i, j, a, z, kind_, _, _ in rel:
        if i < j or kind_ != 'join': continue
        s, o = S[i], S[j]
        for k, st in ((a, -1), (z, 1)):
            if k < 3 or k > len(s.p) - 4: continue
            for m in range(k, k + st * 40, st):
                if not 0 < m < len(s.p) - 1: break
                u, d, by = (float(q[0]) for q in project(o, s.p[m], h=[s.h[m]], tol=3.)); gap = abs(d) - s.deck[m] - at_(o.deck, u)
                if gap > 2 * ROUND - .02:
                    mid = lambda m_, u_, d_: s.p[m_] + (np.array([at_(o.p[:, 0], u_), at_(o.p[:, 1], u_)]) - s.p[m_]) / max(abs(d_), .1) * (s.deck[m_] + (abs(d_) - s.deck[m_] - at_(o.deck, u_)) / 2)
                    g = mid(m, u, d); f = s.t[m] * st; y = (s.h[m] + at_(o.h, u)) / 2
                    if y > .5 and abs(s.h[m] - at_(o.h, u)) < 1 and not any(math.dist(g, q) < 5 for q in seen) and not any(abs(fh[i_] - y) < 1.2 for i_ in T.query(Point(*(g + f * 2.5)))):
                        seen.append(g); U.append((2, *(g + f * .5)[[0]], y, (g + f * .5)[1], yaw(f), 2 * ROUND, 1 if st > 0 else 0)); last = g + f * 2
                        for n in range(m - st, max(-1, m - 40) if st > 0 else min(len(s.p), m + 40), -st):
                            u, d, by = (float(q[0]) for q in project(o, s.p[n], h=[s.h[n]], tol=3.)); w = abs(d) - s.deck[n] - at_(o.deck, u) + 1.7  # between the edge lines
                            if w < .7: break
                            c = mid(n, u, d)
                            if math.dist(c, last) > 2.9: last = c; U.append((8, c[0], (s.h[n] + at_(o.h, u)) / 2, c[1], yaw(s.t[n] * st), w / 2 - .12, min(1.1, w * .45)))
                    break
    # a lamp in the middle stands on a barrier, never on the bare road; a joint goes on over the deck beside it, to the parapet or the barrier
    k = np.where(kind > 0)[0]; Q = shapely.linestrings(out[k][:, [0, 2, 3, 5]].reshape(-1, 2, 2)); TE = STRtree(Q); ye = (out[k, 1] + out[k, 4]) / 2; more = []; gone = 0; n0 = 0
    def reach(c, y, d, r):  # metres from c along d to the first edge, None if there is none within r
        e = LineString([c, c + d * r]); g = [Point(*c).distance(Q[m].intersection(e)) for m in TE.query(e, predicate='intersects') if abs(ye[m] - y) < 1.2]; return min(g) if g else None
    for u in U:
        if u[0] == 0:
            c = Point(u[1], u[3]); n0 += 1
            if not any(kind[k[m]] == 3 and abs(ye[m] - u[2]) < 1.2 and Q[m].distance(c) < .7 for m in TE.query(c.buffer(.8))): gone += 1; continue
        if u[0] in (4, 7) and u[5] + u[6] > 1.5:
            c = np.array([u[1], u[3]]); d = np.array([math.cos(u[4]), -math.sin(u[4])]); a, b = float(u[5]), float(u[6])
            for sg, e in ((1, a), (-1, b)):
                r = reach(c + d * sg * max(0, e - 1.2), u[2], d * sg, 13.5)
                if r is None: continue
                r += max(0, e - 1.2)
                if r > e + .5:
                    m = c + d * sg * (e - .3 + r) / 2; h = (r - e + .3) / 2
                    if h > .4: more.append((7, m[0], u[2], m[1], u[4], h, h))
                elif u[0] == 7: a, b = (r, b) if sg > 0 else (a, r)
            u = (*u[:5], a, b)
        more.append(u)
    # two joints over the same place: the longer one stays
    J = sorted([u for u in more if u[0] in (4, 7)], key=lambda u: (u[0] != 4, -u[5] - u[6])); held = []; bin_ = defaultdict(list)
    for u in J:
        d = np.array([math.cos(u[4]), -math.sin(u[4])]); c = np.array([u[1], u[3]]) + d * (u[5] - u[6]) / 2; h = (u[5] + u[6]) / 2; dup = False
        for g in (bin_[(int(c[0] // 30) + i, int(c[1] // 30) + j)] for i in (-1, 0, 1) for j in (-1, 0, 1)):
            for c2, d2, h2, y2 in g:
                r = c - c2; al = abs(r[0] * -d2[1] + r[1] * d2[0]); ac = abs(r @ d2)
                if abs(y2 - u[2]) < 1 and al < 3.5 and ac < h2 + h * .5: dup = True
        if u[0] == 4 or not dup: held.append(u); bin_[(int(c[0] // 30), int(c[1] // 30))].append((c, d, h, u[2]))
    log('lamps in the middle', n0, 'without a barrier, left out', gone, 'joints', len(J), '->', len(held)); U = [u for u in more if u[0] not in (4, 7)] + held
    # ends of parapets and barriers, posts
    first, last = {}, {}
    for q, k in zip(out, kind):
        if k: first[tuple(np.round(q[[0, 2]], 2))] = (q, k); last[tuple(np.round(q[[3, 5]], 2))] = (q, k)
    for mine, other, sg in ((first, last, -1), (last, first, 1)):
        for c, (q, k) in mine.items():
            d = (q[3:] - q[:3])[[0, 2]] * sg; d /= np.hypot(*d) + 1e-9; e = q[:3] if sg < 0 else q[3:]
            if c in other:
                if sg < 0 and {int(k), int(other[c][1])} == {1, 2}: U.append((9, *e, yaw(d), 0, 0))
                continue
            U.append((3 if k == 3 else 5, *e, yaw(d), sg, k))
    PK = np.zeros(len(P), 'u1')
    for n, (i, x) in enumerate(who): PK[n] = 1 if S[i].x else 0
    G, U = (np.array(q, 'f4').ravel() for q in (G, U)); log('girders', len(G) // 6, 'things on the deck', np.bincount(U[::7].astype(int)).tolist()); return G, U, PK

def mitres(out, kind):
    """Per edge two numbers: tangent of half the bend at its beginning and at its end (x 100), so that the parapets of neighbours meet without a gap. Positive: the outline turns towards the deck's outside."""
    key = lambda q: (round(float(q[0]), 2), round(float(q[1]), 2), round(float(q[2]), 1)); st, en = {}, {}; M = np.zeros((len(out), 2))
    for i, (q, k) in enumerate(zip(out, kind)):
        c = 'b' if k == 3 else 'e'; st[(c, key(q[:3]))] = i; en[(c, key(q[3:]))] = i
    u = out[:, [3, 5]] - out[:, [0, 2]]; u = u / (np.hypot(*u.T)[:, None] + 1e-9)
    for c, i in st.items():
        j = en.get(c)
        if j is None or j == i: continue
        a, b = u[j], u[i]; g = math.atan2(a[0] * b[1] - a[1] * b[0], a @ b); v = float(np.clip(math.tan(np.clip(g, -2.2, 2.2) / 2), -1.25, 1.25)); M[j, 1] = v; M[i, 0] = v
    return np.round(M * 100).astype('i1').ravel()

# ---- the box girders: one closed skin under the deck
WING = ((0., .42), (1.5, .78), (2.1, 1.75))  # metres from the free edge, metres below the surface
def belly(S, F, face, V, free, old_poly, log):
    """Under every slab of a box girder: a thin wing along the free edges, then the web, then the flat bottom, all measured from the free edge of the whole deck. So two decks that join have one skin, whatever their shape.
    dBV dBI: corners and triangles. dIK per triangle of the deck: 1 = its flat underside is hidden by the skin."""
    from mapbox_earcut import triangulate_float64
    C, cur = [], []  # the free edges without the many corners in between that do not matter (2.5 cm)
    for i, (a, b) in enumerate(free):
        cur = cur or [a]; cur.append(b)
        if i + 1 == len(free) or free[i + 1][0] != b or abs(V[b, 1] - V[cur[0], 1]) > .5 and len(cur) > 2: C.append(cur); cur = []
    P, Q = [], []
    for c in C:
        c = V[c]; k = [0]; i = 0
        while i < len(c) - 1:
            j = i + 1
            while j + 1 < len(c):
                w = c[i:j + 2]; d = w[-1] - w[0]; l = math.hypot(d[0], d[2])
                if l < 1e-6 or l > 30 or np.abs((w[:, 0] - w[0, 0]) * d[2] - (w[:, 2] - w[0, 2]) * d[0]).max() / l > .025 or ((w[1:] - w[:-1])[:, [0, 2]] @ d[[0, 2]]).min() < 0: break
                j += 1
            k.append(j); i = j
        P.append(c[k[:-1]]); Q.append(c[k[1:]])
    P, Q = np.concatenate(P), np.concatenate(Q); seg = shapely.linestrings(np.stack([P[:, [0, 2]], Q[:, [0, 2]]], 1)); sy = (P[:, 1] + Q[:, 1]) / 2; T = STRtree(seg); old = shapely.points((P + Q)[:, [0, 2]] / 2)
    own = np.zeros(len(seg), bool) if old_poly is None else shapely.contains(old_poly.buffer(.4), old)
    prof = lambda d: np.interp(d, [q[0] for q in WING], [q[1] for q in WING]); B, Y0, IK = [], [], []
    def surf(tri, p):
        a, b, c = tri[:, 0], tri[:, 1], tri[:, 2]; de = (b[:, 2] - c[:, 2]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 2] - c[:, 2]); de = np.where(np.abs(de) < 1e-7, np.nan, de)
        u = ((b[:, 2] - c[:, 2]) * (p[0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (p[1] - c[:, 2])) / de; v = ((c[:, 2] - a[:, 2]) * (p[0] - c[:, 0]) + (a[:, 0] - c[:, 0]) * (p[1] - c[:, 2])) / de; m = np.nan_to_num(np.minimum(np.minimum(u, v), 1 - u - v), nan=-9); i = m.argmax(); return u[i] * a[i, 1] + v[i] * b[i, 1] + (1 - u[i] - v[i]) * c[i, 1]
    for m, f in enumerate(F):
        if face[m] is None: continue
        ids, tri = face[m]; flag = np.zeros(len(tri), 'u1'); IK.append(flag); s = S[f['s']]; use = [(s, f.get('x'))]
        if f.get('fill') and not s.box: o = S[f['o']]; c = np.array(f['poly'].representative_point().coords[0]); x = float(np.interp(project(o, c, h=[f['h']])[0][0], np.arange(len(o.p)), o.s)); use = [(o, (x - 12, x + 12))]
        R = [V[r][:, [0, 2]] for r in ids]; g0 = Polygon(R[0], R[1:])
        if not g0.is_valid: g0 = g0.buffer(0)
        for st, x in use:
            if x is None: x = (0., float(st.s[-1]))
            for a, b, va, vb in st.box:
                if x[1] <= a or x[0] >= b: continue
                g = g0
                for e, v, sg in ((a, va, 1), (b, vb, -1)):
                    if v is None or not x[0] < e < x[1] or e < .01 or e > st.s[-1] - .01: continue  # (a rounded corner reaches beyond the end of its slip road: the skin goes on there)
                    c = np.array([np.interp(e, st.s, st.p[:, 0]), np.interp(e, st.s, st.p[:, 1])]); d = st.t[int(round(np.interp(e, st.s, np.arange(len(st.p)))))] * sg; n = v / np.hypot(*v); d = d - n * (d @ n); d /= np.hypot(*d); g = g.intersection(Polygon([c + n * 40, c - n * 40, c - n * 40 + d * 80, c + n * 40 + d * 80]))
                if g.is_empty or g.area < .01: continue
                if g.area > g0.area * .995: flag[:] = 1
                near = [i for i in T.query(g.buffer(2.3), predicate='intersects') if abs(sy[i] - f['h']) < 1.6 and not own[i]]; E_ = seg[near]; t3 = V[tri]
                if len(near): b1, b2 = (unary_union(shapely.buffer(E_, w, quad_segs=4)) for w in (WING[1][0], WING[2][0])); Z = [g.intersection(b1), g.intersection(b2).difference(b1), g.difference(b2)]; U = unary_union(list(E_))
                else: Z = [g]; U = None
                for z in Z:
                    for q in shapely.get_parts(z):
                        if q.geom_type != 'Polygon' or q.area < 1e-4: continue
                        rr = [shapely.get_coordinates(r)[:-1] for r in (q.exterior, *q.interiors)]; p = np.concatenate(rr); k = triangulate_float64(p, np.cumsum([len(r) for r in rr]).astype(np.uint32)).reshape(-1, 3)
                        if not len(k): continue
                        dist = shapely.distance(U, shapely.points(p)) if U is not None else np.full(len(p), 9.); y = np.array([surf(t3, w) for w in p]); B.append(np.c_[p[:, 0], y - prof(dist), p[:, 1], y][k])
    B = np.concatenate(B); W = B.reshape(-1, 4); K = cKDTree(W[:, :3]); par = np.arange(len(W))  # corners closer than 1.2 cm are one
    import scipy.sparse.csgraph as cg; pr = K.query_pairs(.012, output_type='ndarray'); n, lab = cg.connected_components(sparse.coo_matrix((np.ones(len(pr)), (pr[:, 0], pr[:, 1])), shape=(len(W), len(W))), directed=False)
    N = np.zeros((n, 4)); np.add.at(N, lab, W); N /= np.bincount(lab)[:, None]; I = lab.reshape(-1, 3); I = I[(I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2])]
    p, q, r = (N[I[:, i]] for i in range(3)); up = (q[:, 0] - p[:, 0]) * (r[:, 2] - p[:, 2]) - (r[:, 0] - p[:, 0]) * (q[:, 2] - p[:, 2]); I[up < 0] = I[up < 0][:, [0, 2, 1]]  # all the same way round, seen from below
    # corners that lie on an edge of a neighbour, then the open ends: a wall up to the slab
    e = np.concatenate([I[:, [0, 1]], I[:, [1, 2]], I[:, [2, 0]]]); key = e.min(1).astype(np.int64) * len(N) + e.max(1); u, first, c = np.unique(key, return_index=True, return_counts=True); lone = e[first[c == 1]]; deep = (N[lone, 3] - N[lone, 1]).max(1) > .45
    cov = STRtree(shapely.linestrings(N[lone][:, :, [0, 2]])); ls = shapely.linestrings(N[lone][:, :, [0, 2]]); wall = []; tn = len(N); top = {}
    def up_(v):
        if v not in top: top[v] = tn + len(top)
        return top[v]
    for i, (a, b) in enumerate(lone):
        if not deep[i]: continue
        mid = N[[a, b]].mean(0); hit = [j for j in cov.query(ls[i].buffer(.03), predicate='intersects') if j != i and ls[j].distance(ls[i].interpolate(.5, True)) < .02 and abs(N[lone[j]].mean(0)[1] - mid[1]) < .6 and lone[j][0] != a]
        if hit: continue  # the same edge in other pieces
        wall += [(b, a, up_(a)), (b, up_(a), up_(b))]
    if top: k = np.array(list(top)); N = np.r_[N, np.c_[N[k][:, 0], N[k][:, 3] - .41, N[k][:, 2:]]]; I = np.r_[I, np.array(wall)]
    log('box girders: triangles', len(I), 'corners', len(N), 'end walls', len(wall) // 2, 'deck triangles covered', int(np.concatenate(IK).sum())); return N[:, :3].astype('f4').ravel(), I.astype('u4').ravel(), np.concatenate(IK)

# ---- houses
def built_(A, slot, CH):
    """Houses in the squares near a raised way: a pier that can stand elsewhere does not stand in one."""
    O = np.r_[0, np.cumsum(np.asarray(A['eN']).astype(int))]; X = np.asarray(A['eXZ'], float).reshape(-1, 2); Q = set(); bO = np.r_[0, np.cumsum(A['bN'].astype(int))]; B = []
    for e in np.where(np.asarray(A['eF']) & 2)[0]: Q |= {(int(a), int(b)) for d in ((-30, -30), (30, 30), (-30, 30), (30, -30)) for a, b in np.floor((X[O[e]:O[e + 1]] + d) / CH)}
    for c in Q:
        k = slot.get(c)
        if k is None or k + 1 >= len(A['bStart']): continue
        for b in range(A['bStart'][k], A['bStart'][k + 1]): B.append(Polygon(A['bXZ'][bO[b] * 2:bO[b + 1] * 2].reshape(-1, 2) / 32 + np.array(c) * CH).buffer(0))
    g = unary_union(B); shapely.prepare(g); return g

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
