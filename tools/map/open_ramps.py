# Opens the edges of a deck that stand across a drivable road at the foot of a ramp (deck under 1 m; higher ones stay shut, there may be air behind them). Called by join_map.py on the joined arrays
import numpy as np
STEPS = ()  # places for a wedge up to the deck; none is left since slips.py keeps a slip road level with the deck until it lies beside it
def open_ramps(o, bounds, log=print):
    S = np.asarray(o['dS'], float).reshape(-1, 6); F = o['dSF'].copy(); X = np.asarray(o['eXZ'], float).reshape(-1, 2); H = np.asarray(o['eH'], float); O = np.r_[0, np.cumsum(np.asarray(o['eN']).astype(int))]; n = 0; at = []
    mid = (S[:, [0, 2]] + S[:, [3, 5]]) / 2; y = (S[:, 1] + S[:, 4]) / 2; d = S[:, [3, 5]] - S[:, [0, 2]]; dl = np.hypot(*d.T) + 1e-9
    for e in range(len(O) - 1):
        if o['eK'][e] > 7: continue
        w = o['eW'][e] / 20 * .85; el = bool(o['eF'][e] & 2)
        for i in range(O[e], O[e + 1] - 1):
            a, b = X[i], X[i + 1]; t = b - a; L = np.hypot(*t)
            if L < .1: continue
            t /= L; near = np.where((F > 0) & (y < 1) & (np.abs(mid - (a + b) / 2) < L / 2 + 14).all(1))[0]
            for s in near:
                q = mid[s] - a; u = q @ t; v = abs(-q[0] * t[1] + q[1] * t[0]); hr = H[i] + (H[i + 1] - H[i]) * np.clip(u / L, 0, 1) if el else 0
                if -1 < u < L + 1 and v < w and abs(hr - y[s]) < 1.2 and abs(d[s] @ t) / dl[s] < .6 and min(mid[s][0] - bounds[0], mid[s][1] - bounds[1], bounds[2] - mid[s][0], bounds[3] - mid[s][1]) > 12: F[s] = 0; n += 1; at.append(tuple(np.round(mid[s] / 20).astype(int) * 20))
    # what crosses the very middle of the way at a ramp's foot goes, whatever its angle
    def inside(P, w, y0, y1):  # edges that stand within the carriageway itself, at any angle
        k = 0
        for a, b in zip(P[:-1], P[1:]):
            t = b - a; L = np.hypot(*t)
            if L < .05: continue
            t = t / L; q = mid - a; u = q @ t; v = np.abs(q @ np.array([-t[1], t[0]])); g = (F > 0) & (y > y0) & (y < y1) & (u > -.5) & (u < L + .5) & (v < w * .62); k += int(g.sum()); F[g] = 0
        return k
    def cross(P, y0, y1):
        k = 0
        for a, b in zip(P[:-1], P[1:]):
            t = b - a
            for s in np.where((F > 0) & (y > y0) & (y < y1) & (np.abs(mid - (a + b) / 2) < np.hypot(*t) / 2 + 8).all(1))[0]:
                c, r = S[s, [0, 2]], d[s]; D = t[0] * r[1] - t[1] * r[0]
                if abs(D) < 1e-6: continue
                q = c - a; u = (q[0] * r[1] - q[1] * r[0]) / D; v = (q[0] * t[1] - q[1] * t[0]) / D
                if 0 <= u <= 1 and 0 <= v <= 1: F[s] = 0; k += 1
        return k
    for e in range(len(O) - 1):
        if o['eK'][e] <= 7 and o['eF'][e] & 2:
            i = np.arange(O[e], O[e + 1]); low = H[i] < .9
            if low.any() and not low.all():
                P = X[i][low]; one = np.where(low)[0]; Q = [P]
                if one[0] == 0: t = X[i[0]] - X[i[1]]; Q.insert(0, (X[i[0]] + t / (np.hypot(*t) + 1e-9) * 4)[None])
                if one[-1] == len(i) - 1: t = X[i[-1]] - X[i[-2]]; Q.append((X[i[-1]] + t / (np.hypot(*t) + 1e-9) * 4)[None])
                Q = np.concatenate(Q); n += cross(Q, -1, 1) + inside(Q, o['eW'][e] / 20, -1, 1)
    # slip roads that meet the expressway lower than its deck: a wedge on the slip road up to the deck. (x, z, height of the slip road there, height of the deck). (2806, 4117) has a real hole beside the deck and stays shut.
    V, I = [np.asarray(o['dV'], np.float32)], [np.asarray(o['dI'])]; nv = len(V[0]) // 3
    for jx, jz, lo, hi in STEPS:
        best = None
        for e in np.where((np.asarray(o['eF']) & 34) == 34)[0]:
            P = X[O[e]:O[e + 1]]; hh = H[O[e]:O[e + 1]]; L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; s = np.arange(0, L[-1], .5); Q = np.c_[np.interp(s, L, P[:, 0]), np.interp(s, L, P[:, 1])]; h = np.interp(s, L, hh); k = np.hypot(*(Q - (jx, jz)).T).argmin(); m = np.hypot(*(Q[k] - (jx, jz)))
            if m < 2.5 and abs(h[k] - lo) < .9 and (best is None or m < best[0]): best = (m, k, Q, h, o['eW'][e] / 20)
        if best is None: log('no slip road at', jx, jz); continue
        _, k, Q, h, w = best; ln = int(max(8, (hi - lo) * 8) * 2); a, b = h[max(0, k - 30)], h[min(len(h) - 1, k + 30)]; g = 1 if b < a else -1  # towards the low side
        ids = [i for i in (k - 3 * g + g * j for j in range(0, ln + 4, 2)) if 0 <= i < len(Q)]; vs = []
        for i in ids:
            j = (i - k) * g; t = Q[min(len(Q) - 1, i + 1)] - Q[max(0, i - 1)]; t /= np.hypot(*t); f = 1 - max(0, j) / ln; base = h[i] if j >= 0 else hi; yy = max(base + .03, hi + .02 - (hi - h[min(max(k + ln * g, 0), len(h) - 1)]) * (1 - f)) if j >= 0 else hi + .02
            for e_ in (-1, 1): vs.append((Q[i][0] - t[1] * (w + .35) * e_, yy, Q[i][1] + t[0] * (w + .35) * e_))
        tri = []
        for i in range(len(ids) - 1):
            q = [i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 3]
            for T in ((q[0], q[1], q[2]), (q[1], q[3], q[2])):
                A_, B_, C_ = (np.array(vs[v]) for v in T); tri += T if np.cross(B_ - A_, C_ - A_)[1] > 0 else (T[0], T[2], T[1])
        V.append(np.array(vs, np.float32).ravel()); I.append(np.array(tri, I[0].dtype) + nv); nv += len(vs)
        for off in (-.7, -.35, 0, .35, .7):
            i = np.arange(max(0, k - 12), min(len(Q), k + 13)); t = Q[i[-1]] - Q[i[0]]; t /= np.hypot(*t); n += cross(Q[i] + np.array([-t[1], t[0]]) * w * off, lo - 1.6, hi + .5)
        i = np.arange(max(0, k - 40), min(len(Q), k + 41), 2); n += inside(Q[i], w, lo - 1.6, hi + .5)
        log('wedge at', jx, jz, 'length', ln / 2, 'm, slope', round((hi - lo) / (ln / 2) * 100), '%')
    o['dV'] = np.concatenate(V); o['dI'] = np.concatenate(I)
    # garden walls that stand across a road or the foot of a ramp: the piece in the carriageway goes
    W = np.asarray(o['wXZ'], float).reshape(-1, 2); wo = np.r_[0, np.cumsum(np.asarray(o['wN']).astype(int))]; a0 = np.repeat(np.arange(len(o['wN'])), o['wN']); ia = np.array([i for i in range(len(W) - 1) if a0[i] == a0[i + 1]]); PA, PB = W[ia], W[ia + 1]; bad = {}
    for e in range(len(O) - 1):
        if o['eK'][e] > 8: continue
        for i in range(O[e], O[e + 1] - 1):
            if o['eF'][e] & 2 and min(H[i], H[i + 1]) > 1.5: continue
            a, b = X[i], X[i + 1]; t = b - a; m = np.where(((np.minimum(PA, PB) <= np.maximum(a, b)) & (np.maximum(PA, PB) >= np.minimum(a, b))).all(1))[0]
            for j in m:
                r = PB[j] - PA[j]; D = t[0] * r[1] - t[1] * r[0]
                if abs(D) < 1e-9: continue
                q = PA[j] - a; u = (q[0] * r[1] - q[1] * r[0]) / D; v = (q[0] * t[1] - q[1] * t[0]) / D
                if 0 <= u <= 1 and 0 <= v <= 1: g = (o['eW'][e] / 20 + .3) / max(.3, abs(D) / (np.hypot(*t) * np.hypot(*r))) / np.hypot(*r); bad.setdefault(int(ia[j]), []).append((v - g, v + g))
    if bad:
        from collections import defaultdict
        nw, nk = [], []
        for w in range(len(wo) - 1):
            cur = [W[wo[w]]]
            for i in range(wo[w], wo[w + 1] - 1):
                p, q = W[i], W[i + 1]
                for v0, v1 in sorted(bad.get(i, [])):
                    if v0 > 0: cur.append(p + (q - p) * v0)
                    if len(cur) > 1: nw.append(cur); nk.append(o['wK'][w])
                    cur = [p + (q - p) * v1] if v1 < 1 else []
                cur.append(q)
            if len(cur) > 1: nw.append(cur); nk.append(o['wK'][w])
        o['wXZ'] = np.concatenate([np.array(c) for c in nw]).astype('f4').ravel(); o['wN'] = np.array([len(c) for c in nw], 'u2'); o['wK'] = np.array(nk, 'u1'); log('garden walls cut at roads', sum(map(len, bad.values())))
    # what the openings leave of a low wall at the very foot (all of it under 40 cm, joined to nothing) goes too, with its striped end: a stump in the mouth of the ramp, in the way of who turns in
    key = lambda s, k: (round(float(s[k]), 2), round(float(s[k + 2]), 2)); on = np.where((F == 1) | (F == 2))[0]; st, en = {key(S[s], 0) for s in on}, {key(S[s], 3) for s in on}
    alone = [s for s in on if max(S[s, 1], S[s, 4]) < .4 and key(S[s], 0) not in en and key(S[s], 3) not in st]; F[alone] = 0
    if len(alone) and 'dF' in o: T = np.asarray(o['dF']).reshape(-1, 7); E = S[alone][:, [0, 2, 3, 5]].reshape(-1, 2); o['dF'] = T[~((T[:, 0] == 5) & (np.hypot(T[:, 1, None] - E[:, 0], T[:, 3, None] - E[:, 1]).min(1) < .05))].ravel()
    log('stumps of wall at a foot taken away', [tuple(mid[s].round(1).tolist()) for s in alone])
    o['dSF'] = F; log('edges across a road opened', n, 'at', sorted(set((int(x), int(z)) for x, z in at))); return o
