"""Sculpting and garment kit for people: distance fields, surface nets, cloth simulation, decimation, texture baking. numpy + numba, no Blender.
Space: metres, y up, the person faces -z, their right hand is +x."""
import heapq
import numpy as np
from numba import njit, prange
from scipy import ndimage

f32 = np.float32
def V(*a): return np.array(a, dtype=np.float64)
def clamp(x, a, b): return np.minimum(np.maximum(x, a), b)
def sst(a, b, x): t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def smin(a, b, k): h = clamp(0.5 + 0.5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def smax(a, b, k): return -smin(-a, -b, k)
def rot(ax, deg):
    a = np.radians(deg); c, s = np.cos(a), np.sin(a); return np.array({'x': [[1, 0, 0], [0, c, -s], [0, s, c]], 'y': [[c, 0, s], [0, 1, 0], [-s, 0, c]], 'z': [[c, -s, 0], [s, c, 0], [0, 0, 1]]}[ax])
def norm(v): return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)

# ---------------------------------------------------------------- fields: P is a tuple of coordinate arrays
class Grid:
    def __init__(s, lo, hi, h):
        s.h = float(h); s.lo = np.array(lo, float); s.n = np.ceil((np.array(hi) - s.lo) / h).astype(int) + 1
        ax = [(s.lo[i] + np.arange(s.n[i]) * h).astype(f32) for i in range(3)]; s.P = (ax[0][:, None, None], ax[1][None, :, None], ax[2][None, None, :])
    def eval(s, fn): return np.ascontiguousarray(np.broadcast_to(fn(s.P), tuple(s.n)).astype(f32))
def mir(P): return (np.abs(P[0]), P[1], P[2])
def pts(p): return (p[:, 0], p[:, 1], p[:, 2])
def sphere(P, c, r): return np.sqrt((P[0] - c[0]) ** 2 + (P[1] - c[1]) ** 2 + (P[2] - c[2]) ** 2) - r
def _loc(P, c, R):
    x, y, z = P[0] - c[0], P[1] - c[1], P[2] - c[2]
    return (x, y, z) if R is None else tuple(R[0][i] * x + R[1][i] * y + R[2][i] * z for i in range(3))
def ell(P, c, r, R=None):
    x, y, z = _loc(P, c, R); k0 = np.sqrt((x / r[0]) ** 2 + (y / r[1]) ** 2 + (z / r[2]) ** 2) + 1e-6; k1 = np.sqrt((x / r[0] ** 2) ** 2 + (y / r[1] ** 2) ** 2 + (z / r[2] ** 2) ** 2) + 1e-6; return k0 * (k0 - 1) / k1
def rbox(P, c, b, r, R=None):
    x, y, z = _loc(P, c, R); q = [np.abs(v) - b[i] + r for i, v in enumerate((x, y, z))]; return np.sqrt(np.maximum(q[0], 0) ** 2 + np.maximum(q[1], 0) ** 2 + np.maximum(q[2], 0) ** 2) + np.minimum(np.maximum(q[0], np.maximum(q[1], q[2])), 0) - r
def cint(t, ts, vs):
    """Monotone-ish smooth interpolation of a small table."""
    ts, vs = np.asarray(ts, float), np.asarray(vs, float); m = np.gradient(vs, ts); i = np.clip(np.searchsorted(ts, t) - 1, 0, len(ts) - 2); h = ts[i + 1] - ts[i]; u = clamp((t - ts[i]) / h, 0, 1); u2, u3 = u * u, u * u * u
    return ((2 * u3 - 3 * u2 + 1) * vs[i] + (u3 - 2 * u2 + u) * h * m[i] + (-2 * u3 + 3 * u2) * vs[i + 1] + (u3 - u2) * h * m[i + 1]).astype(f32)
def limb(P, a, b, rs, side=None, flat=1.0, bow=None):
    """Tube from a to b with a radius profile; side + flat squash it along one direction, bow bends it."""
    a, b = np.asarray(a, float), np.asarray(b, float); w = b - a; L = float(np.linalg.norm(w)); w = w / L; x, y, z = P[0] - a[0], P[1] - a[1], P[2] - a[2]; t = clamp((x * w[0] + y * w[1] + z * w[2]) / L, 0, 1)
    if bow is not None: k = 4 * t * (1 - t); x, y, z = x - bow[0] * k, y - bow[1] * k, z - bow[2] * k
    qx, qy, qz = x - w[0] * t * L, y - w[1] * t * L, z - w[2] * t * L; r = cint(t, np.linspace(0, 1, len(rs)), rs)
    if side is not None and flat != 1.0: s = np.asarray(side, float); s = s - w * float(s @ w); s /= np.linalg.norm(s); d = qx * s[0] + qy * s[1] + qz * s[2]; k = 1 / flat - 1; qx, qy, qz = qx + s[0] * d * k, qy + s[1] * d * k, qz + s[2] * d * k
    return np.sqrt(qx * qx + qy * qy + qz * qz) - r
def loft(P, ys, rx, rz, cx=None, cz=None, n=2.0, cap=True):
    """Vertical stack of superellipses."""
    x, y, z = P; a, b = cint(y, ys, rx), cint(y, ys, rz)
    if cx is not None: x = x - cint(y, ys, cx)
    if cz is not None: z = z - cint(y, ys, cz)
    q = np.sqrt((x / a) ** 2 + (z / b) ** 2) if n == 2.0 else (np.abs(x / a) ** n + np.abs(z / b) ** n) ** (1 / n); d = (q - 1) * np.minimum(a, b) * .92; return np.maximum(d, np.maximum(ys[0] - y, y - ys[-1])) if cap else d
@njit(cache=True)
def _h(ix, iy, iz, s):
    h = (ix * 374761393 + iy * 668265263 + iz * 2147483647 + s * 1274126177) & 0xffffffff; h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff; return ((h ^ (h >> 16)) & 0xffff) / 65535.0
@njit(cache=True, parallel=True)
def _vn(x, y, z, s):
    o = np.empty(x.size, np.float32)
    for i in prange(x.size):
        a, b, c = np.floor(x[i]), np.floor(y[i]), np.floor(z[i]); u, v, w = x[i] - a, y[i] - b, z[i] - c; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); w = w * w * (3 - 2 * w); a, b, c = int(a), int(b), int(c); r = 0.0
        for dx in range(2):
            for dy in range(2):
                for dz in range(2): r += _h(a + dx, b + dy, c + dz, s) * (u if dx else 1 - u) * (v if dy else 1 - v) * (w if dz else 1 - w)
        o[i] = r * 2 - 1
    return o
def vnoise(x, y, z, s=0): x, y, z = np.broadcast_arrays(x, y, z); return _vn(x.ravel().astype(np.float64), y.ravel().astype(np.float64), z.ravel().astype(np.float64), s).reshape(x.shape)
def fbm(x, y, z, s=0, o=4): return sum(vnoise(x * 2 ** i, y * 2 ** i, z * 2 ** i, s + i * 7) * .5 ** i for i in range(o)) / (2 - 2 ** (1 - o))

@njit(cache=True)
def _smp(A, lo, h, p, o):
    n0, n1, n2 = A.shape
    for i in range(len(p)):
        q0 = min(max((p[i, 0] - lo[0]) / h, 0.0), n0 - 1.001); q1 = min(max((p[i, 1] - lo[1]) / h, 0.0), n1 - 1.001); q2 = min(max((p[i, 2] - lo[2]) / h, 0.0), n2 - 1.001); a, b, c = int(q0), int(q1), int(q2); u, v, w = q0 - a, q1 - b, q2 - c
        o[i] = ((A[a, b, c] * (1 - u) + A[a + 1, b, c] * u) * (1 - v) + (A[a, b + 1, c] * (1 - u) + A[a + 1, b + 1, c] * u) * v) * (1 - w) + ((A[a, b, c + 1] * (1 - u) + A[a + 1, b, c + 1] * u) * (1 - v) + (A[a, b + 1, c + 1] * (1 - u) + A[a + 1, b + 1, c + 1] * u) * v) * w
def sample(A, G, p): o = np.empty(len(p), f32); _smp(A, G.lo, G.h, np.asarray(p, np.float64), o); return o
def grad(A, G, p, e=None):
    e = e or G.h * 1.1; p = np.asarray(p, np.float64); return norm(np.stack([sample(A, G, p + d) - sample(A, G, p - d) for d in np.eye(3) * e], 1).astype(np.float64))

# ---------------------------------------------------------------- surface nets
def nets(A, G):
    """Isosurface at 0 as evenly spaced vertices and triangles."""
    s = A < 0; n = np.array(A.shape); c = np.zeros(n - 1, np.uint8)
    for i in range(8): c += s[i & 1:n[0] - 1 + (i & 1), (i >> 1) & 1:n[1] - 1 + ((i >> 1) & 1), i >> 2:n[2] - 1 + (i >> 2)]
    cell = np.argwhere((c > 0) & (c < 8)); idx = np.full(n - 1, -1, np.int64); idx[tuple(cell.T)] = np.arange(len(cell)); P = np.zeros((len(cell), 3)); W = np.zeros(len(cell)); C = np.array([[i & 1, (i >> 1) & 1, i >> 2] for i in range(8)])
    v = np.stack([A[cell[:, 0] + a, cell[:, 1] + b, cell[:, 2] + d] for a, b, d in C], 1).astype(np.float64)
    for i in range(8):
        for j in (i | 1, i | 2, i | 4):
            if j == i: continue
            m = (v[:, i] < 0) != (v[:, j] < 0); t = v[m, i] / (v[m, i] - v[m, j]); P[m] += C[i] + (C[j] - C[i]) * t[:, None]; W[m] += 1
    P = G.lo + (cell + P / W[:, None]) * G.h; T = []
    for ax in range(3):
        o = [slice(None)] * 3; o2 = [slice(None)] * 3; o[ax] = slice(0, -1); o2[ax] = slice(1, None); a, b = s[tuple(o)], s[tuple(o2)]; e = np.argwhere(a != b); u, w = (ax + 1) % 3, (ax + 2) % 3; e = e[(e[:, u] > 0) & (e[:, w] > 0) & (e[:, u] < n[u] - 1) & (e[:, w] < n[w] - 1)]
        q = []
        for du, dw in ((1, 1), (0, 1), (0, 0), (1, 0)): f = e.copy(); f[:, u] -= du; f[:, w] -= dw; q.append(idx[tuple(f.T)])
        q = np.stack(q, 1); fl = a[tuple(e.T)]; q[~fl] = q[~fl][:, ::-1]; alt = (e.sum(1) & 1).astype(bool); T += [np.where(alt[:, None], q[:, [0, 1, 2]], q[:, [0, 1, 3]]), np.where(alt[:, None], q[:, [0, 2, 3]], q[:, [1, 2, 3]])]
    return P, np.concatenate(T)
def compact(p, t, *at):
    u, inv = np.unique(t, return_inverse=True); return (p[u], inv.reshape(-1, 3)) + tuple(a[u] for a in at)
def cut(p, t, f):
    """Keep the part of a mesh where f(p) > 0 and pull its new border onto f = 0."""
    d = f(p); keep = (d[t] > 0).all(1); q = t[keep]; p, q2 = compact(p, q)
    for _ in range(3):
        e, b = border(q2); 
        if not len(b): break
        d = f(p[b]); g = np.stack([(f(p[b] + h) - f(p[b] - h)) / 2e-3 for h in np.eye(3) * 1e-3], 1); v = g * (d / ((g * g).sum(1) + 1e-2))[:, None]; p[b] -= v * np.minimum(1, .02 / (np.linalg.norm(v, axis=1) + 1e-9))[:, None]
    return p, q2
def border(t):
    e = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), axis=1); u, c = np.unique(e, axis=0, return_counts=True); b = u[c == 1]; return b, np.unique(b)
def edges(t): return np.unique(np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), axis=1), axis=0)
def vnormals(p, t):
    a, b, c = p[t[:, 0]], p[t[:, 1]], p[t[:, 2]]; fn = np.cross(b - a, c - a); n = np.zeros_like(p)
    for i in range(3):
        u = norm(p[t[:, (i + 1) % 3]] - p[t[:, i]]); v = norm(p[t[:, (i + 2) % 3]] - p[t[:, i]]); w = np.arccos(np.clip((u * v).sum(1), -1, 1)); np.add.at(n, t[:, i], norm(fn) * w[:, None])
    return norm(n)
def smooth(p, t, it=1, k=.5, fix=None):
    e = edges(t); n = len(p); deg = np.bincount(e.ravel(), minlength=n)[:, None]; m = np.ones(n, bool); m[border(t)[1]] = False
    if fix is not None: m[fix] = False
    for i in range(it):
        for s in (k, -k * 1.03): q = np.zeros_like(p); np.add.at(q, e[:, 0], p[e[:, 1]]); np.add.at(q, e[:, 1], p[e[:, 0]]); q /= deg; p = np.where(m[:, None], p + (q - p) * s, p)
    return p

# ---------------------------------------------------------------- cloth
@njit(cache=True)
def _cloth(X, w, E, L, ce, B, LB, cb, S, LS, cs, A, lo, h, margin, mu, half, steps, sub, damp, wind, gy, mid):
    n = len(X); O = X.copy(); U = np.zeros_like(X); dt = 1 / 60 / sub; n0, n1, n2 = A.shape; ce = ce / dt ** 2; cb = cb / dt ** 2; cs = cs / dt ** 2
    for st in range(steps):
        for sb in range(sub):
            for i in range(n):
                if w[i] == 0: O[i] = X[i]; continue
                U[i, 1] -= gy * dt; U[i, 2] += wind * dt
                for k in range(3): U[i, k] *= damp; O[i, k] = X[i, k]; X[i, k] += U[i, k] * dt
            for (C, LL, cc) in ((E, L, ce), (B, LB, cb)):
                for q in range(len(C)):
                    i, j = C[q, 0], C[q, 1]; ww = w[i] + w[j]
                    if ww == 0: continue
                    dx, dy, dz = X[i, 0] - X[j, 0], X[i, 1] - X[j, 1], X[i, 2] - X[j, 2]; d = np.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9; s = -(d - LL[q]) / (ww + cc) / d; a, b = s * w[i], s * w[j]
                    X[i, 0] += dx * a; X[i, 1] += dy * a; X[i, 2] += dz * a; X[j, 0] -= dx * b; X[j, 1] -= dy * b; X[j, 2] -= dz * b
            for q in range(len(S)): # stiffness against tight folds: points a few centimetres apart do not come much closer
                i, j = S[q, 0], S[q, 1]; ww = w[i] + w[j]
                if ww == 0: continue
                dx, dy, dz = X[i, 0] - X[j, 0], X[i, 1] - X[j, 1], X[i, 2] - X[j, 2]; d = np.sqrt(dx * dx + dy * dy + dz * dz) + 1e-9
                if d < LS[q]:
                    s = -(d - LS[q]) / (ww + cs) / d; a, b = s * w[i], s * w[j]; X[i, 0] += dx * a; X[i, 1] += dy * a; X[i, 2] += dz * a; X[j, 0] -= dx * b; X[j, 1] -= dy * b; X[j, 2] -= dz * b
            for i in range(n):
                if w[i] == 0: continue
                if half == 1 and (mid[i] == 1 or X[i, 0] < 0): X[i, 0] = 0
                q0 = (X[i, 0] - lo[0]) / h; q1 = (X[i, 1] - lo[1]) / h; q2 = (X[i, 2] - lo[2]) / h
                if q0 > 1 and q1 > 1 and q2 > 1 and q0 < n0 - 3 and q1 < n1 - 3 and q2 < n2 - 3:
                    a, b, c = int(q0), int(q1), int(q2); u, v, z = q0 - a, q1 - b, q2 - c; d = 0.0; gx = 0.0; g1 = 0.0; gz = 0.0
                    for ia in range(2):
                        for ib in range(2):
                            for ic in range(2):
                                f = A[a + ia, b + ib, c + ic]; wu = u if ia else 1 - u; wv = v if ib else 1 - v; wz = z if ic else 1 - z; d += f * wu * wv * wz; gx += f * (1 if ia else -1) * wv * wz; g1 += f * (1 if ib else -1) * wu * wz; gz += f * (1 if ic else -1) * wu * wv
                    if d < margin[i]:
                        l = np.sqrt(gx * gx + g1 * g1 + gz * gz) + 1e-9; gx /= l; g1 /= l; gz /= l; s = margin[i] - d; X[i, 0] += gx * s; X[i, 1] += g1 * s; X[i, 2] += gz * s
                        dx, dy, dz = X[i, 0] - O[i, 0], X[i, 1] - O[i, 1], X[i, 2] - O[i, 2]; dn = dx * gx + dy * g1 + dz * gz; X[i, 0] -= (dx - dn * gx) * mu; X[i, 1] -= (dy - dn * g1) * mu; X[i, 2] -= (dz - dn * gz) * mu
                for k in range(3): U[i, k] = (X[i, k] - O[i, k]) / dt
    return X
def drape(p, t, body, scale, pin=None, bend=.0006, stretch=2e-8, margin=.004, mu=.35, half=0, steps=110, sub=10, damp=.992, wind=0., seed=1, gy=9.8, jitter=.0012, start=None, stiff=(.034, .955, 1e-6)):
    """Let a garment hang on the body field. scale(mid points, unit directions) gives the cloth's length compared with the starting shape."""
    A, G = body; e = edges(t); m = (p[e[:, 0]] + p[e[:, 1]]) / 2; d = p[e[:, 0]] - p[e[:, 1]]; L = np.linalg.norm(d, axis=1); L = L * scale(m, d / L[:, None]); k = {}
    f = np.concatenate([t[:, [0, 1, 2]], t[:, [1, 2, 0]], t[:, [2, 0, 1]]]); key = np.sort(f[:, :2], axis=1); o = np.lexsort((key[:, 1], key[:, 0])); key, f = key[o], f[o]; same = (key[1:] == key[:-1]).all(1); B = np.stack([f[:-1, 2][same], f[1:, 2][same]], 1); db = p[B[:, 0]] - p[B[:, 1]]; LB = np.linalg.norm(db, axis=1); mb = (p[B[:, 0]] + p[B[:, 1]]) / 2; LB = LB * scale(mb, db / (LB[:, None] + 1e-9))
    w = np.ones(len(p)); 
    if pin is not None: w[pin(p)] = 0
    rng = np.random.default_rng(seed); X = (p if start is None else start) + rng.normal(0, jitter, p.shape) * w[:, None]
    from scipy.spatial import cKDTree
    r, kk, cs = stiff; pr = cKDTree(p).query_pairs(r * 1.08, output_type='ndarray'); dl = p[pr[:, 0]] - p[pr[:, 1]]; ln = np.linalg.norm(dl, axis=1); nn = vnormals(p, t); ok = (ln > r * .92) & ((nn[pr[:, 0]] * nn[pr[:, 1]]).sum(1) > .3); pr, dl, ln = pr[ok], dl[ok], ln[ok]; o = rng.permutation(len(pr))[:len(p) * 4]; pr, dl, ln = pr[o], dl[o], ln[o]; LS = ln * scale((p[pr[:, 0]] + p[pr[:, 1]]) / 2, dl / ln[:, None]) * kk
    if half: mid = np.abs(p[:, 0]) < 1e-6; X[mid, 0] = 0; w3 = mid.astype(np.int64)
    else: w3 = np.zeros(len(p), np.int64)
    mg = margin(p) if callable(margin) else np.full(len(p), margin); rng.shuffle(e2 := np.arange(len(e))); rng.shuffle(b2 := np.arange(len(B)))
    X = _cloth(X.astype(np.float64), w, e[e2], L[e2], stretch, B[b2], LB[b2], bend * 1e-3, pr.astype(np.int64), LS, cs, A.astype(np.float64), G.lo, G.h, mg.astype(np.float64), mu, half, steps, sub, damp, wind, gy, w3)
    if half: X[mid, 0] = 0
    return X

# ---------------------------------------------------------------- decimation (quadric error, attributes carried along)
@njit(cache=True)
def _dec(P, T, At, imp, target, bw, planar, ED, BE, sub, lock):
    n, m = len(P), len(T); Q = np.zeros((n, 10)); alive = np.ones(m, np.bool_); head = np.full(n, -1, np.int64); nxt = np.full(m * 3, -1, np.int64); stamp = np.zeros(n, np.int64); dead = np.zeros(n, np.bool_); bd = np.zeros(n, np.bool_)
    def addp(v, a, b, c, d, w): q = Q[v]; q[0] += w * a * a; q[1] += w * a * b; q[2] += w * a * c; q[3] += w * a * d; q[4] += w * b * b; q[5] += w * b * c; q[6] += w * b * d; q[7] += w * c * c; q[8] += w * c * d; q[9] += w * d * d
    for t in range(m):
        i, j, k = T[t]; u = P[j] - P[i]; v = P[k] - P[i]; nx = u[1] * v[2] - u[2] * v[1]; ny = u[2] * v[0] - u[0] * v[2]; nz = u[0] * v[1] - u[1] * v[0]; l = np.sqrt(nx * nx + ny * ny + nz * nz) + 1e-15; nx /= l; ny /= l; nz /= l
        for s in range(3):
            a = T[t, s]; addp(a, nx, ny, nz, -(nx * P[i, 0] + ny * P[i, 1] + nz * P[i, 2]), l); c = t * 3 + s; nxt[c] = head[a]; head[a] = c
    for r in range(len(BE)): # border edges get a wall so that hems and openings stay put
                t, s = BE[r]; a, b = T[t, s], T[t, (s + 1) % 3]
                bd[a] = True; bd[b] = True; i, j, k = T[t]; u = P[j] - P[i]; v = P[k] - P[i]; fx = u[1] * v[2] - u[2] * v[1]; fy = u[2] * v[0] - u[0] * v[2]; fz = u[0] * v[1] - u[1] * v[0]; e = P[b] - P[a]; le = (e * e).sum(); wx = fy * e[2] - fz * e[1]; wy = fz * e[0] - fx * e[2]; wz = fx * e[1] - fy * e[0]; l = np.sqrt(wx * wx + wy * wy + wz * wz) + 1e-15; wx /= l; wy /= l; wz /= l; d = -(wx * P[a, 0] + wy * P[a, 1] + wz * P[a, 2]); addp(a, wx, wy, wz, d, le * bw); addp(b, wx, wy, wz, d, le * bw)
    def err(q, x, y, z): return q[0] * x * x + 2 * q[1] * x * y + 2 * q[2] * x * z + 2 * q[3] * x + q[4] * y * y + 2 * q[5] * y * z + 2 * q[6] * y + q[7] * z * z + 2 * q[8] * z + q[9]
    def best(i, j):
        q = Q[i] + Q[j]; a, b = P[i], P[j]; ea, eb = err(q, a[0], a[1], a[2]), err(q, b[0], b[1], b[2]); mx = (a + b) / 2; em = err(q, mx[0], mx[1], mx[2]); A2 = 2 * (ea + eb - 2 * em); B2 = eb - ea - A2; tt = 0.5
        if A2 > 1e-18: tt = min(max(-B2 / (2 * A2), 0.0), 1.0)
        elif ea <= eb: tt = 0.0
        else: tt = 1.0
        if bd[i] and not bd[j]: tt = 0.0
        elif bd[j] and not bd[i]: tt = 1.0
        if sub: tt = 0.0 if tt < .5 else 1.0
        if lock[i] and not lock[j]: tt = 0.0
        elif lock[j] and not lock[i]: tt = 1.0
        if planar:
            if abs(P[i, 0]) < 1e-6 and abs(P[j, 0]) > 1e-6: tt = 0.0
            elif abs(P[j, 0]) < 1e-6 and abs(P[i, 0]) > 1e-6: tt = 1.0
        x = a + (b - a) * tt; L = ((a - b) ** 2).sum(); return (max(err(q, x[0], x[1], x[2]), 0.0) + 1e-5 * L * L + 1e-12 * L) * max(imp[i], imp[j]), tt
    heap = [(0.0, np.int64(0), np.int64(0), np.int64(0), np.int64(0))]; heap.pop()
    for r in range(len(ED)):
        a, b = ED[r]; c, _ = best(a, b); heap.append((c, np.int64(a), np.int64(b), np.int64(0), np.int64(0)))
    heapq.heapify(heap); cnt = m
    while cnt > target and len(heap):
        c, i, j, si, sj = heapq.heappop(heap)
        if dead[i] or dead[j] or stamp[i] != si or stamp[j] != sj: continue
        if lock[i] and lock[j]: continue
        ni = set([np.int64(-1)]); nj = set([np.int64(-1)]); both = 0; k = head[i]
        while k >= 0:
            t = k // 3
            if alive[t]:
                ni.add(T[t, 0]); ni.add(T[t, 1]); ni.add(T[t, 2])
            k = nxt[k]
        k = head[j]
        while k >= 0:
            t = k // 3
            if alive[t]:
                nj.add(T[t, 0]); nj.add(T[t, 1]); nj.add(T[t, 2])
                if T[t, 0] == i or T[t, 1] == i or T[t, 2] == i: both += 1
            k = nxt[k]
        com = 0
        for x in ni:
            if x >= 0 and x != i and x != j and x in nj: com += 1
        if com != both or both == 0 or (bd[i] and bd[j] and both == 2): continue
        _, tt = best(i, j); X = P[i] + (P[j] - P[i]) * tt; ok = True
        for (s, o) in ((i, j), (j, i)):
            k = head[s]
            while k >= 0 and ok:
                t = k // 3
                if alive[t] and not (T[t, 0] == o or T[t, 1] == o or T[t, 2] == o):
                    q = k % 3; a, b = P[T[t, (q + 1) % 3]], P[T[t, (q + 2) % 3]]; p0 = P[s]; u = a - p0; v = b - p0; n0 = np.array((u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])); u = a - X; v = b - X; n1 = np.array((u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])); l0 = np.sqrt((n0 * n0).sum()); l1 = np.sqrt((n1 * n1).sum()); lm = max((u * u).sum(), (v * v).sum(), ((a - b) ** 2).sum())
                    if (n0 * n1).sum() < 0.35 * l0 * l1 or l1 < 0.04 * lm: ok = False
                k = nxt[k]
            if not ok: break
        if not ok: continue
        P[i] = X; At[i] += (At[j] - At[i]) * tt; Q[i] += Q[j]; imp[i] = max(imp[i], imp[j]); dead[j] = True; bd[i] = bd[i] or bd[j]; lock[i] = lock[i] or lock[j]; stamp[i] += 1; k = head[j]; last = -1
        while k >= 0:
            t = k // 3; T[t, k % 3] = i
            if alive[t] and (T[t, 0] == T[t, 1] or T[t, 1] == T[t, 2] or T[t, 2] == T[t, 0]): alive[t] = False; cnt -= 1
            last = k; k = nxt[k]
        if last >= 0: nxt[last] = head[i]; head[i] = head[j]
        nb = set([np.int64(-1)]); k = head[i]
        while k >= 0:
            t = k // 3
            if alive[t]:
                nb.add(T[t, 0]); nb.add(T[t, 1]); nb.add(T[t, 2])
            k = nxt[k]
        for x in nb:
            if x >= 0 and x != i: c, _ = best(i, x); heapq.heappush(heap, (c, np.int64(i), np.int64(x), stamp[i], stamp[x]))
    return P, T[alive], At
def _bedges(t):
    m = len(t); f = np.arange(m); e = np.concatenate([np.stack([t[:, i], t[:, (i + 1) % 3]], 1) for i in range(3)]); w = np.concatenate([np.stack([f, 0 * f + i], 1) for i in range(3)]); _, inv, c = np.unique(np.sort(e, axis=1), axis=0, return_inverse=True, return_counts=True); return w[c[inv.ravel()] == 1].astype(np.int64)
def decimate(p, t, target, at=None, imp=None, border_w=4.0, planar=False, sub=False, lock=None):
    """Fewer triangles. at: per vertex numbers carried along. Returns p, t, at."""
    at = p.copy() if at is None else at; P, T, A = _dec(p.astype(np.float64).copy(), t.astype(np.int64).copy(), at.astype(np.float64).copy(), np.ones(len(p)) if imp is None else imp.astype(np.float64).copy(), int(target), border_w, planar, edges(t).astype(np.int64), _bedges(t), sub, np.zeros(len(p), np.bool_) if lock is None else lock.copy()); return compact(P, T, A)

# ---------------------------------------------------------------- baking
@njit(cache=True)
def _ras(uv, t, W, H, ID, BC):
    for f in range(len(t)):
        a, b, c = uv[t[f, 0]], uv[t[f, 1]], uv[t[f, 2]]; d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(d) < 1e-9: continue
        x0, x1 = max(int(np.floor(min(a[0], b[0], c[0]) - .5)), 0), min(int(np.ceil(max(a[0], b[0], c[0]) + .5)), W - 1); y0, y1 = max(int(np.floor(min(a[1], b[1], c[1]) - .5)), 0), min(int(np.ceil(max(a[1], b[1], c[1]) + .5)), H - 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                px, py = x + .5, y + .5; v = ((px - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (py - a[1])) / d; w = ((b[0] - a[0]) * (py - a[1]) - (px - a[0]) * (b[1] - a[1])) / d; u = 1 - v - w; m = min(u, v, w)
                if m > -.02 and (ID[y, x] < 0 or m > 0): ID[y, x] = f; BC[y, x, 0] = u; BC[y, x, 1] = v; BC[y, x, 2] = w
def raster(uv, t, W, H): ID = np.full((H, W), -1, np.int64); BC = np.zeros((H, W, 3), f32); _ras(uv.astype(np.float64), t.astype(np.int64), W, H, ID, BC); return ID, BC
def lerp_at(ID, BC, t, a): m = ID >= 0; o = np.zeros(ID.shape + a.shape[1:], f32); o[m] = np.einsum('ij,ij...->i...', BC[m], a[t[ID[m]]].astype(f32)); return o
def spread(img, m):
    """Fill the holes outside m from the nearest filled pixel."""
    i = ndimage.distance_transform_edt(~m, return_distances=False, return_indices=True); return img[tuple(i)]
def uvgrad(p, uv, t):
    """Unit directions on the surface in which u and v grow, per triangle."""
    e1, e2 = p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]; d1, d2 = uv[t[:, 1]] - uv[t[:, 0]], uv[t[:, 2]] - uv[t[:, 0]]; n = norm(np.cross(e1, e2)); r = 1 / (np.where(np.abs(q := d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]) < 1e-12, 1e-12, q)); P1, P2 = np.cross(e2, n), np.cross(n, e1); return norm((P1 * d1[:, :1] + P2 * d2[:, :1]) * np.sign(r)[:, None] * 1.0), norm((P1 * d1[:, 1:] + P2 * d2[:, 1:]) * np.sign(r)[:, None])
def ao_fields(fields, p, n, dist=(.012, .03, .06, .11), k=1.0):
    occ = np.zeros(len(p)); w = 1.0
    for d in dist:
        q = p + n * d; m = np.full(len(p), d)
        for A, G in fields: ins = np.all((q > G.lo) & (q < G.lo + (np.array(A.shape) - 1) * G.h), axis=1); s = np.full(len(p), d); s[ins] = sample(A, G, q[ins]); m = np.minimum(m, s)
        occ += w * np.clip((d - m) / d, 0, 1); w *= .72
    return np.clip(1 - k * occ / 2.6, 0, 1)
