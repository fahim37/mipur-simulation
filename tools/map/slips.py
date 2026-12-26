"""Slip roads beside a raised main road. In OpenStreetMap the lines part slowly; with their true widths a slip road would lie half on the main deck while it already falls or climbs, and half of it had to be cut away.
Here it leaves the main road at a lane change (about 1 : 4.5), stays level with it until the two decks lie side by side, and only then goes its own way."""
import heapq, math
from collections import defaultdict, deque
import numpy as np
from shapely.geometry import LineString, Point
from shapely.strtree import STRtree
LEAVE = .22; GAP = .12

def beside(F, ground, H):
    """After the first heights H: moves the slip roads out. Returns what level() needs. Node numbers are kept, shared points move together."""
    M = [r for r in F if not r['link']]; L = [r for r in F if r['link']]
    if not M or not L: return []
    T = STRtree([r['line'] for r in M]); mn = {n for r in M for n in r['nodes']}; pos, deck, adj = {}, {}, defaultdict(list)
    for r in L:
        for n, p in zip(r['nodes'], r['p']): pos[n] = np.asarray(p, float); deck[n] = max(deck.get(n, 0), r['deck'])
        for a, b, u, v in zip(r['nodes'], r['nodes'][1:], r['p'], r['p'][1:]): l = math.dist(u, v); adj[a].append((b, l)); adj[b].append((a, l))
    cum = [np.r_[0, np.cumsum(np.hypot(*np.diff(np.asarray(r['p'], float), axis=0).T))] for r in M]; hh = [np.array([H[n] for n in r['nodes']]) for r in M]
    def main_at(p, h, reach=11.):  # main decks beside p at about height h, the nearest first
        out = []
        for j in T.query(Point(*p).buffer(reach)):
            l = M[j]['line']; s = l.project(Point(*p)); y = float(np.interp(s, cum[j], hh[j]))
            if abs(y - h) > 1.6: continue
            q = np.array(l.interpolate(s).coords[0]); out.append((math.dist(p, q), j, s, q, y))
        return sorted(out, key=lambda o: o[0])
    runs, moved = [], {}
    for n0 in [n for n in pos if n in mn and n not in ground]:
        Q, seen, best = deque([(n0, 0., None, H[n0])]), {n0}, {}
        while Q:
            n, s, side, h = Q.popleft()
            for m, l in adj[n]:
                if m in seen or m in mn: continue
                seen.add(m); at = main_at(pos[m], h)
                if not at: continue
                d, j, t, q, y = at[0]; need = deck[m] + M[j]['deck'] + GAP
                if d >= need: continue
                u = (pos[m] - q) / d if d > .9 else side
                if u is None: ln = M[j]['line']; w = np.array(ln.interpolate(min(ln.length, t + 1)).coords[0]) - np.array(ln.interpolate(max(0, t - 1)).coords[0]); w /= np.hypot(*w) + 1e-9; e = np.array([-w[1], w[0]]); f = [pos[k] for k, _ in adj[m] if k != n]; u = e if not f or (f[0] - q) @ e > 0 else -e
                new = max(d, min(need, (s + l) * LEAVE)); 
                if m in ground: continue
                best[m] = y; p = q + u * new
                if m not in moved or math.dist(p, pos[m]) > math.dist(moved[m], pos[m]): moved[m] = p
                Q.append((m, s + l, u, y))
        if best: runs.append((n0, best))
    for r in L:
        if any(n in moved for n in r['nodes']): r['p'] = np.array([moved.get(n, p) for n, p in zip(r['nodes'], r['p'])], float); r['line'] = LineString(r['p'])
    # what still lies on the main deck after the move, joined to the place where it leaves
    held = {}
    for n0, best in runs:
        for n, y in best.items():
            p = moved[n]; at = main_at(p, y, 10.)
            if not at: continue
            d, j, t = at[0][:3]
            if d < deck[n] + M[j]['deck'] - .25 and (n not in held or d < held[n][0]): held[n] = (d, M[j], t)
    return [held, L, {n: float(math.dist(moved[n], pos[n])) for n in moved}]

def level(plan, H, hold, slope, steep, log=print):
    """Heights of the slip roads anew: held where they lie on the main deck, between the fixed points as they were, never steeper than needed."""
    if not plan: return
    held, L, moved = plan; mainh = {}
    for n, (d, r, t) in held.items(): c = np.r_[0, np.cumsum(np.hypot(*np.diff(np.asarray(r['p'], float), axis=0).T))]; mainh[n] = float(np.interp(t, c, [H[k] for k in r['nodes']]))
    H.update(mainh); inL = defaultdict(int); adj = defaultdict(list)
    for r in L:
        for a, b, u, v in zip(r['nodes'], r['nodes'][1:], r['p'], r['p'][1:]): l = math.dist(u, v); g = steep.get(r['way'], slope); adj[a].append((b, l, g)); adj[b].append((a, l, g))
    others = {n for n in adj if n in level.main}; fix = {n for n in adj if n in hold or n in mainh or n in others}; free = {n for n in adj if n not in fix}; done = set(); worst = []
    for n0 in list(free):
        if n0 in done: continue
        comp, st, rim = {n0}, [n0], set()
        while st:
            for m, _, _ in adj[st.pop()]:
                if m in free: 
                    if m not in comp: comp.add(m); st.append(m)
                else: rim.add(m)
        done |= comp
        if not rim & set(mainh): continue
        D = {}
        for a in rim:
            d, pq = {a: 0.}, [(0., a)]
            while pq:
                x, n = heapq.heappop(pq)
                if x > d[n]: continue
                if n != a and n not in comp: continue
                for m, l, _ in adj[n]:
                    if (m in comp or m in rim) and x + l < d.get(m, 1e9): d[m] = x + l; heapq.heappush(pq, (x + l, m))
            D[a] = d
        g = max([slope] + [k for n in comp for _, _, k in adj[n]] + [abs(H[a] - H[b]) / max(1, D[a][b]) * 1.12 for a in rim for b in rim if a != b and b in D[a]])
        for n in comp: up = min(H[a] + g * D[a][n] for a in rim if n in D[a]); lo = max(H[a] - g * D[a][n] for a in rim if n in D[a]); H[n] = min(max(H[n], lo), up)
        for _ in range(12): H.update({n: .5 * H[n] + .5 * sum(H[m] / max(l, 1) for m, l, _ in adj[n]) / sum(1 / max(l, 1) for _, l, _ in adj[n]) for n in comp})
        s = max(abs(H[n] - H[m]) / max(l, 1) for n in comp for m, l, _ in adj[n]); n = max(comp, key=lambda n: H[n]); worst.append((round(s * 100, 1), n))
    P = {n: p for r in L for n, p in zip(r['nodes'], r['p'])}; log('slip roads: points moved', sum(v > .05 for v in moved.values()), 'at most', round(max(moved.values(), default=0), 1), 'm, held level', len(mainh), '; steepest after it', [(s, *np.round(P[n]).astype(int).tolist()) for s, n in sorted(worst, reverse=True)[:9]])
