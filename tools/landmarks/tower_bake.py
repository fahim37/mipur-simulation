# From faces to corners, occlusion, light of the glowing parts on what is round them, and the file. Runs inside tower.py.
import os, time
_t = time.time()
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def corners(want):
    """Triangles and shared corners of all faces whose level is in want; order: low only, both, high only."""
    V = {}; X = []; T = []; order = {LO: 0, BOTH: 1, HI: 2, FAR: 0, HOLO: 0}; cnt = {}
    for f in sorted((f for f in F if f[9] in want), key=lambda f: order[f[9]]):
        P, uv, N, c, k, s, ph, ro, me, lv, name = f; ids = []
        for p, t, n in zip(P, uv, N):
            key = (tuple(round(q * 1000) for q in p), tuple(round(q * 60) for q in n), (round(t[0] * 1024), round(t[1] * 1024)) if k else 0, c, k, s, round(ph * 255), round(ro * 15), round(me * 15), lv == HOLO)
            i = V.get(key)
            if i is None: i = V[key] = len(X); X.append((p, n, t if k else (0, 0), c, k, s, ph, ro, me))
            ids.append(i)
        for i in range(1, len(ids) - 1): T.append((ids[0], ids[i], ids[i + 1]))
        cnt[lv] = cnt.get(lv, 0) + len(ids) - 2
    return X, np.array(T, dtype=np.uint32), cnt
def shade(X, solid, rays=28, reach=2.6):
    """Occlusion per corner (1 = open) and the light that glowing faces throw on it."""
    P = []; I = []
    for f in F:
        if f[9] in solid and f[4] not in (BEAM, HRING, GLOBE, SPIN, SPUN): b = len(P); P += f[0]; I += [(b, b + i, b + i + 1) for i in range(1, len(f[0]) - 1)]
    def slab_(x0, x1, y0, y1, h): b = len(P); P.extend([(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0), (x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h)]); I.extend([(b + a, b + c, b + d) for q in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)) for a, c, d in ((q[0], q[1], q[2]), (q[0], q[2], q[3]))])
    slab_(-10, -W - 0.02, -LEN, 0, 16); slab_(-6, 1, -29, -LEN - 1.05, 19.2); b = len(P); P.extend([(-40, -40, 0), (40, -40, 0), (40, 40, 0), (-40, 40, 0)]); I.extend([(b, b + 1, b + 2), (b, b + 2, b + 3)])
    tree = BVHTree.FromPolygons(P, I); rng = np.random.default_rng(5); H = []
    for i in range(rays): a = 2.399963 * i; r = math.sqrt((i + 0.5) / rays); H.append((r * cos(a), r * sin(a), math.sqrt(1 - r * r)))
    memo = {}; ao = np.ones(len(X))
    for i, x in enumerate(X):
        k = (tuple(round(q * 200) for q in x[0]), tuple(round(q * 8) for q in x[1])); v = memo.get(k)
        if v is None:
            n = Vector(x[1]).normalized(); t = n.orthogonal().normalized(); b = n.cross(t); o = Vector(x[0]) + n * 0.02; s = 0.0
            for h in H:
                hit = tree.ray_cast(o, t * h[0] + b * h[1] + n * h[2], reach)
                if hit[0] is not None: s += 1 - (hit[3] / reach) ** 0.8
            v = memo[k] = max(0.12, 1 - s / rays * 1.05)
        ao[i] = v
    S = []                                                          # glowing spots: place, normal, colour times area
    tint = {'board': (60, 190, 230), 'term': (40, 150, 120), 'tea': (230, 170, 80), 'menu': (90, 200, 150), 'door': (60, 180, 200)}
    for f in F:
        if f[9] not in solid or f[4] not in (LINE, CORE, SCREEN, RACK): continue
        A = np.array(f[0], float); n = np.array(f[2][0], float); c = np.array(f[3], float) / 255 if f[4] not in (SCREEN, RACK) else np.array((0.25, 0.75, 0.8)) * (0.5 if f[4] == SCREEN else 0.10)
        ar = 0.5 * np.linalg.norm(np.cross(A[2] - A[0], A[-1 if len(A) > 3 else 1] - A[0])) * (2 if len(A) == 4 else 1) if len(A) > 2 else 0; m = max(1, min(24, int(max(np.linalg.norm(A[1] - A[0]), np.linalg.norm(A[2] - A[1])) / 0.7)))
        if ar < 1e-4: continue
        a, b = (A[0] + A[3]) / 2 if len(A) == 4 else A[0], (A[1] + A[2]) / 2 if len(A) == 4 else A[1]; e, g = (A[0] + A[1]) / 2, (A[2] + A[3]) / 2 if len(A) == 4 else A[2]
        if np.linalg.norm(e - g) > np.linalg.norm(a - b): a, b = e, g
        for i in range(m): S.append((*(a + (b - a) * (i + 0.5) / m), *n, *(c ** 2.2 * ar / m * f[5] / 255)))
    S = np.array(S); G = np.zeros((len(X), 3)); XP = np.array([x[0] for x in X]); XN = np.array([x[1] for x in X])
    for q in range(0, len(X), 1500):
        d = S[None, :, :3] - XP[q:q + 1500, None, :]; r2 = (d * d).sum(-1) + 0.03; r = np.sqrt(r2); cs = np.clip((d * XN[q:q + 1500, None, :]).sum(-1) / r + 0.15, 0, 1); ce = 0.35 + 0.65 * np.clip(-(d * S[None, :, 3:6]).sum(-1) / r, 0, 1); w = cs * ce / r2 * np.exp(-r * 0.35); G[q:q + 1500] = w @ S[:, 6:9]
    return ao, G
def pack(X, T, ao, G, tag):
    n = len(X); P = np.array([(x[0][0], x[0][2], -x[0][1]) for x in X]); N = np.array([(x[1][0], x[1][2], -x[1][1]) for x in X]); C = np.array([x[3] for x in X]); k = np.array([x[4] for x in X]); m = np.array([round(x[7] * 15) * 16 + round(x[8] * 15) for x in X])
    return {tag + 'P': np.round(P * 1024).astype(np.int16).reshape(-1), tag + 'N': np.round(N * 127).astype(np.int8).reshape(-1), tag + 'T': np.clip(np.round(np.array([x[2] for x in X]) * 1024), -32767, 32767).astype(np.int16).reshape(-1), tag + 'C': np.concatenate([C, (np.round(ao * 31) * 255 // 31)[:, None]], 1).astype(np.uint8).reshape(-1), tag + 'E': np.stack([k, [x[5] for x in X], [round(x[6] % 1 * 255) for x in X], m], 1).astype(np.uint8).reshape(-1), tag + 'G': (np.round(np.clip(G / 1.6, 0, 1) ** (1 / 2.2) * 31) * 255 // 31).astype(np.uint8).reshape(-1), tag + 'I': (T.astype(np.uint16) if n < 65536 else T).reshape(-1)}
def optimise(T, X):
    """Corners in the order they are first used: small steps, so the file packs well."""
    seq = np.full(len(X), -1, np.int64); o = []
    for i in T.reshape(-1):
        if seq[i] < 0: seq[i] = len(o); o.append(i)
    return [X[i] for i in o], seq[T].astype(np.uint32)
if globals().get('BAKE', True):
    sys.path.insert(0, HERE + '/..')
    from dhk import write_dhk
    arrays = {}; info = {}
    for tag, want, solid in (('n', (LO, BOTH, HI), (BOTH, HI)), ('f', (FAR,), (FAR,)), ('h', (HOLO,), None)):
        X, T, cnt = corners(want); X, T = optimise(T, X); ao, G = shade(X, solid) if solid else (np.ones(len(X)), np.zeros((len(X), 3))); arrays.update(pack(X, T, ao, G, tag)); info[tag] = [len(X), len(T)]
        if tag == 'n': lo, bo, hi = (cnt.get(q, 0) for q in (LO, BOTH, HI)); info['low'] = [0, (lo + bo) * 3, int(T[:lo + bo].max()) + 1]; info['high'] = [lo * 3, (bo + hi) * 3]
    OUTF = globals().get('OUT') or sys.argv[-1]; size = write_dhk(OUTF + '/tower.dhk', arrays, {'atlas': ATLAS, 'info': info, 'core': [CC[0], CC[2], -CC[1]], 'v': 1}); print('tower.dhk', size, info, round(time.time() - _t, 1), 's')
