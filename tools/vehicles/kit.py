"""Panel-and-tube modelling kit for the vehicles. Metres, front is -z, +x is the vehicle's right side.
Everything is emitted into a Kit as chunks: 'half' chunks are mirrored at load, 'full' ones are not, 'wheel' ones are placed several times."""
import json, os, sys
import numpy as np, shapely, mapbox_earcut as earcut
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
f64 = np.float64
PAINT, MATTE, CHROME, RUBBER, GLASS, HEAD, TAIL, IND, TEX, INNER, BLUE, RED, REV, LIV, DECAL = range(15)  # material ids, 12 = reversing lamp, 13 = painted livery (uv 0..1 on one scheme of vehicles_livery.webp), 14 = atlas picture with its clear parts cut out (only types with a livery)
HERE = os.path.dirname(os.path.abspath(__file__))
ATLAS = {k: v for k, v in json.load(open(os.path.join(HERE, 'atlas.json'), encoding='utf8')).items() if not k.startswith('_')}; ASZ = 2048.0


def L(h):
    if not isinstance(h, str): return np.asarray(h, f64)
    c = np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]); return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def A(*a): return np.asarray(a, f64)
def nz(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def sstep(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def curve(*pts):
    """Smooth monotone-ish curve through (x, y) points, as a function of x."""
    from scipy.interpolate import PchipInterpolator
    p = np.array(sorted(pts), f64); f = PchipInterpolator(p[:, 0], p[:, 1]); a, b = p[0, 0], p[-1, 0]
    return lambda x: f(np.clip(x, a, b))
def const(c): return lambda x: np.zeros_like(np.asarray(x, f64)) + c
def rotm(rx=0, ry=0, rz=0):
    cx, sx, cy, sy, cz, sz = np.cos(rx), np.sin(rx), np.cos(ry), np.sin(ry), np.cos(rz), np.sin(rz)
    return A([cy, 0, sy], [0, 1, 0], [-sy, 0, cy]) @ A([1, 0, 0], [0, cx, -sx], [0, sx, cx]) @ A([cz, -sz, 0], [sz, cz, 0], [0, 0, 1])
def lines(*a):
    """Grid lines: numbers and (from, to, n) spans merged and sorted."""
    o = []
    for q in a: o += list(np.linspace(*q)) if isinstance(q, tuple) else [q]
    o = np.unique(np.round(np.array(o, f64), 6)); return o[np.r_[True, np.diff(o) > 1e-4]]


def crease_normals(P, T, deg=38):
    """Split vertices so faces meeting at less than deg are smooth and sharper ones are hard."""
    P = np.asarray(P, f64); T = np.asarray(T, np.int64); fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); ar = np.linalg.norm(fn, axis=1); ok = ar > 1e-12; T = T[ok]; fn = fn[ok]; ar = ar[ok]; un = fn / ar[:, None]
    _, w = np.unique(np.round(P * 2e4).astype(np.int64), axis=0, return_inverse=True); w = w.ravel()
    c = T.ravel(); f = np.repeat(np.arange(len(T)), 3); g = w[c]; o = np.argsort(g, kind='stable'); gs = g[o]; st = np.r_[0, np.nonzero(np.diff(gs))[0] + 1, len(gs)]; cos = np.cos(np.radians(deg)); N = np.zeros((len(c), 3))
    v0 = P[T]; e1 = nz(v0[:, [1, 2, 0]] - v0); e2 = nz(v0[:, [2, 0, 1]] - v0); ang = np.arccos(np.clip((e1 * e2).sum(2), -1, 1)).ravel()
    for a, b in zip(st[:-1], st[1:]):
        k = o[a:b]; F = f[k]; U_ = un[F]; m = (U_ @ U_.T) >= cos; N[k] = m @ (U_ * (ang[k] * np.minimum(ar[F], .02) ** .5)[:, None])
    N = nz(N); key = np.concatenate([g[:, None], np.round(N * 60).astype(np.int64)], 1); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
    return P[c[first]], N[first], inv.ravel().reshape(-1, 3), c[first]
def orient(P, N, T):
    fn = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); ok = np.linalg.norm(fn, axis=1) > 1e-11; T = T[ok]; fn = fn[ok]; m = (fn * N[T].sum(1)).sum(1) < 0; T = T.copy(); T[m] = T[m][:, ::-1]; return T
def outward(P, T):
    c = P.mean(0); v = np.einsum('ij,ij->i', P[T[:, 0]] - c, np.cross(P[T[:, 1]] - c, P[T[:, 2]] - c)).sum(); return T if v > 0 else T[:, ::-1]


def cells(poly, us, vs):
    """Triangulate a 2D region cut by grid lines so it can follow a curved surface."""
    us, vs = np.asarray(us, f64), np.asarray(vs, f64); b = poly.bounds; us = np.r_[b[0] - 1 if b[0] < us[0] - 1e-9 else [], us, b[2] + 1 if b[2] > us[-1] + 1e-9 else []]; vs = np.r_[b[1] - 1 if b[1] < vs[0] - 1e-9 else [], vs, b[3] + 1 if b[3] > vs[-1] + 1e-9 else []]
    i, j = np.meshgrid(np.arange(len(us) - 1), np.arange(len(vs) - 1), indexing='ij'); i, j = i.ravel(), j.ravel(); bx = shapely.box(us[i], vs[j], us[i + 1], vs[j + 1]); shapely.prepare(poly); bx = bx[shapely.intersects(poly, bx)]; V = []; T = []; n = 0
    for g in shapely.intersection(poly, bx):
        for p in (g.geoms if hasattr(g, 'geoms') else [g]):
            if p.geom_type != 'Polygon' or p.area < 1e-7: continue
            rings = [np.array(p.exterior.coords)[:-1]] + [np.array(r.coords)[:-1] for r in p.interiors]; v = np.concatenate(rings); t = earcut.triangulate_float64(v, np.cumsum([len(r) for r in rings]).astype(np.uint32)).reshape(-1, 3).astype(np.int64)
            V.append(v); T.append(t + n); n += len(v)
    if not V: return np.zeros((0, 2)), np.zeros((0, 3), np.int64)
    V = np.concatenate(V); T = np.concatenate(T); _, fi, inv = np.unique(np.round(V * 1e5).astype(np.int64), axis=0, return_index=True, return_inverse=True); T = inv.ravel()[T]; T = T[(T[:, 0] != T[:, 1]) & (T[:, 1] != T[:, 2]) & (T[:, 0] != T[:, 2])]; return V[fi], T
def dens(pts, step, closed=True):
    p = np.asarray(pts, f64); q = np.roll(p, -1, 0) if closed else p[1:]; o = []
    for a, b in zip(p, q): n = max(1, int(np.ceil(np.linalg.norm(b - a) / step))); o += [a + (b - a) * k / n for k in range(n)]
    return np.array(o + ([] if closed else [p[-1]]))
def rounded(pts, r, n=4):
    """Polygon points with rounded corners (r number or list)."""
    p = np.asarray(pts, f64); m = len(p); o = []
    for i in range(m):
        ri = r[i] if hasattr(r, '__len__') else r; a, b, c = p[i - 1], p[i], p[(i + 1) % m]
        if ri <= 0: o.append(b); continue
        u, v = (a - b), (c - b); lu, lv = np.linalg.norm(u), np.linalg.norm(v); d = min(ri, lu * .49, lv * .49); s, e = b + u / lu * d, b + v / lv * d
        for t in np.linspace(0, 1, n + 1): o.append((1 - t) ** 2 * s + 2 * t * (1 - t) * b + t * t * e)
    return np.array(o)
def circ(x, y, r, n=24, a0=0): a = a0 + np.arange(n) * 2 * np.pi / n; return np.stack([x + r * np.cos(a), y + r * np.sin(a)], 1)
def poly(p): g = Polygon(np.asarray(p)); return g if g.is_valid else g.buffer(0)


class Kit:
    def __init__(s, name, lod): s.name, s.lod = name, lod; s.chunks = []; s.wheels = []; s.sym = False; s.part = 0; s.var = 0; s.tf = None; s.to = None; s.occ = True; s.cabin = False
    def q(s, *a): return a[min(s.lod, len(a) - 1)]
    @property
    def hi(s): return s.lod == 0
    # -------- output
    def emit(s, P, N, T, mat=PAINT, col='#ffffff', uv=None, var=None, sym=None, ao=1.0):
        P = np.asarray(P, f64); T = np.asarray(T, np.int64)
        if not len(T): return
        if N is None: P, N, T, src = crease_normals(P, T); uv = uv[src] if uv is not None else None; col = col[src] if isinstance(col, np.ndarray) and col.ndim == 2 else col
        else: N = nz(np.asarray(N, f64)); T = orient(P, N, T)
        if s.tf is not None:
            R, t = s.tf; P = P @ R.T + t; N = N @ R.T
            if np.linalg.det(R) < 0: T = T[:, ::-1]
        c = np.broadcast_to(L(col), P.shape).copy(); uv = np.full((len(P), 2), -1.0) if uv is None else np.asarray(uv, f64)
        f = sys._getframe(1)
        while f.f_code.co_filename.endswith('kit.py') and f.f_back: f = f.f_back
        s.chunks.append(dict(src=f'{os.path.basename(f.f_code.co_filename)}:{f.f_lineno} {f.f_code.co_name}', P=P, N=N, T=T, C=c, M=np.full(len(P), mat), UV=uv, part=s.part, var=s.var if var is None else var, sym=s.sym if sym is None else sym, to=s.to, ao=ao, occ=s.occ and mat != GLASS))
    def at(s, pos=(0, 0, 0), rx=0, ry=0, rz=0, R=None):
        """Context: everything inside is placed with this rotation and offset."""
        return _Push(s, (rotm(rx, ry, rz) if R is None else R, A(*pos)))
    def mirror(s, on=True): return _Set(s, sym=on)
    def on(s, **kw): return _Set(s, **kw)
    # -------- solids
    def box(s, c, size, bevel=.008, mat=MATTE, col='#202020', rx=0, ry=0, rz=0, uv=None, faces=None, **k):
        h = A(*size) / 2; b = 0 if s.lod == 2 else min(bevel, *(h * .98)); P = []; N = []; T = []; Uv = []; axes = np.eye(3); R = rotm(rx, ry, rz); idx = {}
        for ax in range(3):
            for sg in (-1, 1):
                n = axes[ax] * sg; a1, a2 = axes[(ax + 1) % 3], axes[(ax + 2) % 3]; o = len(P)
                for i, (p, q) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1))):
                    v = n * h[ax] + a1 * p * (h[(ax + 1) % 3] - b) + a2 * q * (h[(ax + 2) % 3] - b); P.append(v); N.append(n); sgv = [0, 0, 0]; sgv[ax] = sg; sgv[(ax + 1) % 3] = p; sgv[(ax + 2) % 3] = q; idx[(ax, tuple(sgv))] = o + i; Uv.append(((p + 1) / 2, (q + 1) / 2))
                if faces is None or (ax, sg) in faces: T += [(o, o + 1, o + 2), (o, o + 2, o + 3)]
        if b > 0 and faces is None:
            for ax in range(3):
                a1, a2 = (ax + 1) % 3, (ax + 2) % 3
                for p in (-1, 1):
                    for q in (-1, 1):
                        def sg_(e): v = [0, 0, 0]; v[ax] = e; v[a1] = p; v[a2] = q; return tuple(v)
                        a, b_, c_, d = idx[(a1, sg_(-1))], idx[(a1, sg_(1))], idx[(a2, sg_(1))], idx[(a2, sg_(-1))]; T += [(a, b_, c_), (a, c_, d)]
            if s.lod == 0 and b > .006:
                for x in (-1, 1):
                    for y in (-1, 1):
                        for z in (-1, 1): T.append((idx[(0, (x, y, z))], idx[(1, (x, y, z))], idx[(2, (x, y, z))]))
        P = np.array(P) @ R.T + A(*c); N = np.array(N) @ R.T; s.emit(P, N, np.array(T), mat, col, uv=None if uv is None else s.rect(uv, np.array(Uv)), **k)
    def rect(s, name, st):
        """Unit square (0..1, y up) to atlas uv."""
        x, y, w, h = ATLAS[name] if isinstance(name, str) else name; st = np.asarray(st, f64); return np.stack([(x + 1 + st[:, 0] * (w - 2)) / ASZ, (y + 1 + (1 - st[:, 1]) * (h - 2)) / ASZ], 1)
    def tube(s, path, r, n=None, closed=False, caps=True, mat=CHROME, col='#ffffff', flat=1.0, up=None, **k):
        """Round (or flattened) bar along a path. r may be a list."""
        p = np.asarray(path, f64); m = len(p); n = n or s.q(8, 5, 3); r = np.broadcast_to(np.asarray(r, f64), (m,)); d = np.roll(p, -1, 0) - np.roll(p, 1, 0) if closed else np.gradient(p, axis=0); d = nz(d); u = A(*(up or (0, 1, 0))); u = u if abs(d[0] @ u) < .95 else A(0, 0, 1.0); U_ = []
        for i in range(m): u = nz(u - d[i] * (u @ d[i])); U_.append(u)
        U_ = np.array(U_); W = np.cross(d, U_); a = np.arange(n) * 2 * np.pi / n + np.pi / n; ca, sa = np.cos(a), np.sin(a); N = (U_[:, None] * ca[None, :, None] / flat + W[:, None] * sa[None, :, None]); P = p[:, None] + (U_[:, None] * ca[None, :, None] * flat + W[:, None] * sa[None, :, None]) * r[:, None, None]; T = []
        for i in range(m if closed else m - 1):
            j = (i + 1) % m; a0 = np.arange(n); a1 = (a0 + 1) % n; T += [np.stack([i * n + a0, i * n + a1, j * n + a1], 1), np.stack([i * n + a0, j * n + a1, j * n + a0], 1)]
        P = P.reshape(-1, 3); N = N.reshape(-1, 3); T = np.concatenate(T); s.emit(P, N, T, mat, col, **k)
        if caps and not closed and s.lod < 2:
            for e, sg in ((0, -1), (m - 1, 1)):
                q = P[e * n:e * n + n]; s.emit(q, np.tile(d[e] * sg, (n, 1)), np.stack([np.zeros(n - 2, int), np.arange(1, n - 1), np.arange(2, n)], 1), mat, col, **k)
    def bar(s, a, b, r, n=None, **k): s.tube([a, b], r, n, **k)
    def bent(s, pts, rad, r, n=None, seg=None, closed=False, **k): s.tube(fillet(pts, rad, seg or s.q(5, 2, 1), closed), r, n, closed=closed, **k)
    def lathe(s, prof, n, c=(0, 0, 0), axis='x', mat=MATTE, col='#202020', uvs=None, deg=38, a0=0, a1=2 * np.pi, scale=(1, 1), **k):
        """Revolve (radius, along) points around an axis through c. Going outwards the face looks along +axis. uvs: atlas name, polar mapped (face) or ('wrap', name, repeat)."""
        pr = np.asarray(prof, f64); m = len(pr); full = abs(a1 - a0 - 2 * np.pi) < 1e-6; ang = a0 + np.arange(n if full else n + 1) * (a1 - a0) / n; ca, sa = np.cos(ang), np.sin(ang); na = len(ang)
        r = pr[:, 0][:, None]; h = np.repeat(pr[:, 1][:, None], na, 1); X = {'x': (h, r * ca * scale[0], r * sa * scale[1]), 'y': (r * sa * scale[0], h, r * ca * scale[1]), 'z': (r * ca * scale[0], r * sa * scale[1], h)}[axis]; P = np.stack(X, -1)
        dr, dh = np.diff(pr[:, 0]), np.diff(pr[:, 1]); sn = nz(np.stack([-dh, dr], 1)); T = []; Ps = []; Ns = []; Uv = []; o = 0; cs = np.cos(np.radians(deg)); vn = np.zeros((m, 2, 2))
        for i in range(m - 1):
            for e, j in ((0, i - 1), (1, i + 1)): vn[i, e] = nz(sn[i] + sn[j]) if 0 <= j < m - 1 and sn[i] @ sn[j] > cs else sn[i]
        L_ = np.r_[0, np.cumsum(np.hypot(dr, dh))]; rm = max(pr[:, 0].max(), 1e-6)
        for i in range(m - 1):
            if np.hypot(dr[i], dh[i]) < 1e-9: continue
            for e, j in ((0, i), (1, i + 1)):
                nr, nh = vn[i, e]; hh = np.full(na, nh); Ns.append(np.stack({'x': (hh, nr * ca / scale[0], nr * sa / scale[1]), 'y': (nr * sa / scale[0], hh, nr * ca / scale[1]), 'z': (nr * ca / scale[0], nr * sa / scale[1], hh)}[axis], -1)); Ps.append(P[j])
                if uvs is not None:
                    if isinstance(uvs, tuple): Uv.append(np.stack([ang / (2 * np.pi) * uvs[2], np.full(na, L_[j] / L_[-1])], 1))
                    else: Uv.append(np.stack([.5 + pr[j, 0] / rm * ca * .5, .5 + pr[j, 0] / rm * sa * .5], 1))
            a_ = np.arange(na if full else na - 1); b_ = (a_ + 1) % na; T += [np.stack([o + a_, o + b_, o + na + b_], 1), np.stack([o + a_, o + na + b_, o + na + a_], 1)]; o += 2 * na
        P = np.concatenate(Ps) + A(*c); uv = None
        if uvs is not None: uv = s.rect(uvs if isinstance(uvs, str) else uvs[1], np.concatenate(Uv))
        s.emit(P, np.concatenate(Ns), np.concatenate(T), mat, col, uv=uv, **k)
    def ball(s, c, r, n=None, m=None, mat=MATTE, col='#202020', top=1, bot=-1, **k):
        n = n or s.q(12, 7, 4); m = m or s.q(7, 4, 2); r = A(*r) if hasattr(r, '__len__') else A(r, r, r); a = np.linspace(np.arcsin(bot), np.arcsin(top), m); t = np.arange(n) * 2 * np.pi / n
        U_ = np.stack([np.cos(a)[:, None] * np.cos(t), np.repeat(np.sin(a)[:, None], n, 1), np.cos(a)[:, None] * np.sin(t)], -1); s.emit((U_ * r + A(*c)).reshape(-1, 3), (U_ / r).reshape(-1, 3), quads(m, n, True), mat, col, **k)
    def grid(s, P, mat=MATTE, col='#808080', uv=None, wrap=False, deg=None, flip=False, two=0, col2=None, mat2=None, **k):
        """Surface through a grid of points [m, n, 3], smooth normals. two > 0 adds a back face that far behind."""
        P = np.asarray(P, f64); m, n = P.shape[:2]; du = np.gradient(P, axis=0); dv = (np.roll(P, -1, 1) - np.roll(P, 1, 1)) if wrap else np.gradient(P, axis=1); N = nz(np.cross(du, dv)) * (-1 if flip else 1); T = quads(m, n, wrap); Q = P.reshape(-1, 3); uv = None if uv is None else np.asarray(uv).reshape(-1, 2); s.emit(Q, N.reshape(-1, 3), T, mat, col, uv=uv, **k)
        if two: s.emit(Q - N.reshape(-1, 3) * two, -N.reshape(-1, 3), T, mat if mat2 is None else mat2, col if col2 is None else col2, uv=uv if col2 is None else None, **k)
    def quad(s, a, b, c, d, mat=TEX, col='#ffffff', uv=None, **k):
        """Flat card: a bottom left, b bottom right, c top right, d top left, seen from outside."""
        P = A(a, b, c, d); n = np.cross(P[1] - P[0], P[3] - P[0]); s.emit(P, np.tile(n, (4, 1)), [(0, 1, 2), (0, 2, 3)], mat, col, uv=None if uv is None else s.rect(uv, [(0, 0), (1, 0), (1, 1), (0, 1)]), **k)
    def prism(s, pts, axis, a, b, mat=MATTE, col='#202020', bevel=0, caps=(1, 1), **k):
        """Extrude a 2D outline along an axis from a to b. Points are (z, y) for x, (x, z) for y, (x, y) for z."""
        p = np.asarray(pts, f64); n = len(p); place = {'x': lambda q, h: np.stack([h, q[:, 1], q[:, 0]], 1), 'y': lambda q, h: np.stack([q[:, 0], h, q[:, 1]], 1), 'z': lambda q, h: np.stack([q[:, 0], q[:, 1], h], 1)}[axis]; layers = [(p, a), (p, b)]
        if bevel and s.lod < 2: g = Polygon(p); sm = np.asarray(inset(p, bevel)); sg = 1 if b > a else -1; layers = [(sm, a), (p, a + bevel * sg), (p, b - bevel * sg), (sm, b)]
        P = np.concatenate([place(q, np.full(n, h)) for q, h in layers]); T = []
        for i in range(len(layers) - 1): e = np.arange(n); f = (e + 1) % n; T += [np.stack([i * n + e, i * n + f, (i + 1) * n + f], 1), np.stack([i * n + e, (i + 1) * n + f, (i + 1) * n + e], 1)]
        cap = earcut.triangulate_float64(layers[0][0], np.array([n], np.uint32)).reshape(-1, 3).astype(np.int64)
        T = np.concatenate(T + [cap[:, ::-1], cap + (len(layers) - 1) * n]); T = outward(P, T); nc = len(cap)
        if not caps[0]: T = np.delete(T, np.s_[len(T) - 2 * nc:len(T) - nc], 0)
        if not caps[1]: T = T[:len(T) - nc]
        s.emit(P, None, T, mat, col, **k)
    def pillow(s, c, size, e=.45, n=None, m=None, mat=INNER, col='#303030', rx=0, ry=0, rz=0, **k):
        """Superellipsoid cushion."""
        n = n or s.q(14, 8, 6); m = m or s.q(8, 5, 3); h = A(*size) / 2; a = np.linspace(-np.pi / 2, np.pi / 2, m); t = np.arange(n) * 2 * np.pi / n; f = lambda v, p: np.sign(v) * np.abs(v) ** p; ca, sa = np.cos(a)[:, None], np.sin(a)[:, None]; X = np.stack([f(ca, e) * f(np.cos(t), e), np.repeat(f(sa, e), n, 1), f(ca, e) * f(np.sin(t), e)], -1); g = 2 - e; N = np.stack([f(ca, g) * f(np.cos(t), g), np.repeat(f(sa, g), n, 1), f(ca, g) * f(np.sin(t), g)], -1) / h; R = rotm(rx, ry, rz)
        s.emit((X * h).reshape(-1, 3) @ R.T + A(*c), N.reshape(-1, 3) @ R.T, quads(m, n, True), mat, col, **k)


class _Push:
    def __init__(s, k, tf): s.k, s.new = k, tf
    def __enter__(s):
        s.old = s.k.tf
        if s.old is not None: s.new = (s.old[0] @ s.new[0], s.old[0] @ s.new[1] + s.old[1])
        s.k.tf = s.new; return s.k
    def __exit__(s, *a): s.k.tf = s.old
class _Set:
    def __init__(s, k, **kw): s.k, s.kw = k, kw
    def __enter__(s): s.old = {a: getattr(s.k, a) for a in s.kw}; [setattr(s.k, a, v) for a, v in s.kw.items()]; return s.k
    def __exit__(s, *a): [setattr(s.k, k, v) for k, v in s.old.items()]
def quads(m, n, wrap):
    i, j = np.meshgrid(np.arange(m - 1), np.arange(n if wrap else n - 1), indexing='ij'); i, j = i.ravel(), j.ravel(); j2 = (j + 1) % n; a, b, c, d = i * n + j, (i + 1) * n + j, (i + 1) * n + j2, i * n + j2; return np.concatenate([np.stack([a, b, c], 1), np.stack([a, c, d], 1)])
def inset(p, d):
    p = np.asarray(p, f64); a = np.roll(p, 1, 0); b = np.roll(p, -1, 0); area = np.sum(p[:, 0] * b[:, 1] - b[:, 0] * p[:, 1]); sg = 1 if area > 0 else -1; n1 = nz(np.stack([-(p - a)[:, 1], (p - a)[:, 0]], 1)) * sg; n2 = nz(np.stack([-(b - p)[:, 1], (b - p)[:, 0]], 1)) * sg; m = n1 + n2; return p + m / np.maximum((m * m).sum(1, keepdims=True), .3) * 2 * d
def fillet(pts, rad, seg=4, closed=False):
    p = np.asarray(pts, f64); m = len(p); o = []
    for i in range(m):
        if not closed and i in (0, m - 1): o.append(p[i]); continue
        a, b, c = p[i - 1], p[i], p[(i + 1) % m]; u, v = a - b, c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); r = rad[i] if hasattr(rad, '__len__') else rad; d = min(r, lu * .49, lv * .49); q, e = b + u / lu * d, b + v / lv * d
        if d < 1e-6 or seg < 1: o.append(b); continue
        for t in np.linspace(0, 1, seg + 1): o.append((1 - t) ** 2 * q + 2 * t * (1 - t) * b + t * t * e)
    return np.array(o)


class Shell:
    """Half of a car-like body side: a wall that wraps from the front centre line round the corner, down the side and round the back,
    with a rolled-over top edge. (u, v): u is unrolled length, v 0..1 climbs from the bottom to the roll, 1..2 goes over it."""
    def __init__(s, W, zf, zr, y0, y1, rf=.25, rr=.25, bowf=0.0, bowr=0.0, roll=.05, disp=None, depth=.9, tap=None, yref=None):
        F = lambda f: f if callable(f) else const(f)
        s.W, s.zf, s.zr, s.y0, s.y1, s.rf, s.rr, s.bf, s.br, s.roll, s.disp, s.depth = F(W), F(zf), F(zr), F(y0), F(y1), F(rf), F(rr), F(bowf), F(bowr), F(roll), disp, depth; s.tap = tap
        y = yref if yref is not None else .5 * (float(s.y0(0.)) + float(s.y1(0.))); s.yref = y; w, a, b, r, q = [float(f(y)) for f in (s.W, s.zf, s.zr, s.rf, s.rr)]; s.k = np.cumsum([0, w - r, r * np.pi / 2, (b - q) - (a + r), q * np.pi / 2, w - q]); s.U = s.k[-1]
        g = np.linspace(0, s.U, 240); s._zn = (g, s.contour(g, np.full(240, y))[1])
    def contour(s, u, y):
        w, a, b, r, q = s.W(y), s.zf(y), s.zr(y), s.rf(y), s.rr(y); k = s.k; f = lambda i: np.clip((u - k[i]) / (k[i + 1] - k[i]), 0, 1); t0, t1, t2, t3, t4 = [f(i) for i in range(5)]; h = np.pi / 2
        x = t0 * (w - r) + r * np.sin(t1 * h) - q * (1 - np.cos(t3 * h)) - t4 * (w - q); z = a + r * (1 - np.cos(t1 * h)) + t2 * ((b - q) - (a + r)) + q * np.sin(t3 * h)
        d = s.depth; e = np.clip(np.abs(x) / w, 0, 1) ** 2; z = z + s.bf(y) * e * (1 - sstep(a, a + d, z)) - s.br(y) * e * sstep(b - d, b, z); return (x if s.tap is None else x * s.tap(z, y)), z
    def zn(s, u): return np.interp(u, *s._zn)
    def S(s, u, v, off=0.0):
        u = np.clip(np.asarray(u, f64), 0, s.U); v = np.asarray(v, f64); z = s.zn(u); b, t, r = s.y0(z), s.y1(z), s.roll(z); ph = np.clip(v - 1, 0, 1.15) * np.pi / 2; y = np.where(v <= 1, b + (t - r - b) * v, t - r + r * np.sin(ph)); ins = r * (1 - np.cos(ph)); x, zz = s.contour(u, y)
        e = 2e-3; x1, z1 = s.contour(np.clip(u + e, 0, s.U), y); x0, z0 = s.contour(np.clip(u - e, 0, s.U), y); tx, tz = x1 - x0, z1 - z0; n = np.maximum(np.hypot(tx, tz), 1e-12); nx, nz_ = tz / n, -tx / n
        if s.disp is not None: d = s.disp(x, y, zz, u) * (1 - np.clip(ph / (np.pi / 2), 0, 1)); x, zz = x + nx * d, zz + nz_ * d
        P = np.stack([x - nx * ins, y, zz - nz_ * ins], -1)
        if np.any(off): P = P + s.N(u, v) * np.broadcast_to(np.asarray(off, f64), u.shape)[..., None]
        P[..., 0] = np.maximum(P[..., 0], 0); return P
    def lin(s, u, v, us, vs, off=0.0):
        """The skin as the coarse grid (us, vs) shows it, so far-LOD overlays lie on the far-LOD panels."""
        us, vs = np.asarray(us, f64), np.asarray(vs, f64); g = s.S(*np.meshgrid(us, vs, indexing='ij')); i = np.clip(np.searchsorted(us, u, 'right') - 1, 0, len(us) - 2); j = np.clip(np.searchsorted(vs, v, 'right') - 1, 0, len(vs) - 2); a = np.clip((u - us[i]) / (us[i + 1] - us[i]), 0, 1)[:, None]; b = np.clip((v - vs[j]) / (vs[j + 1] - vs[j]), 0, 1)[:, None]
        return (g[i, j] * (1 - a) + g[i + 1, j] * a) * (1 - b) + (g[i, j + 1] * (1 - a) + g[i + 1, j + 1] * a) * b + s.N(u, v) * off
    def N(s, u, v):
        e = 1.5e-3; u = np.asarray(u, f64); v = np.asarray(v, f64); du = s.S(np.clip(u + e, 0, s.U), v) - s.S(np.clip(u - e, 0, s.U), v); dv = s.S(u, np.minimum(v + e, 2)) - s.S(u, np.maximum(v - e, 0)); n = nz(np.cross(dv, du)); c = (u < 1e-6) | (u > s.U - 1e-6); n[..., 0] = np.where(c, 0, n[..., 0]); return nz(n)
    # -------- real coordinates to (u, v)
    def _v(s, u, y): z = s.zn(u); b = s.y0(z); return (y - b) / (s.y1(z) - s.roll(z) - b)
    def _solve(s, lo, hi, f, target):
        a = np.full(target.shape, lo, f64); b = np.full(target.shape, hi, f64)
        for _ in range(34): m = (a + b) / 2; g = f(m) < target; a = np.where(g, m, a); b = np.where(g, b, m)
        return (a + b) / 2
    def fx(s, x, y): x, y = np.atleast_1d(np.asarray(x, f64)), np.atleast_1d(np.asarray(y, f64)); u = s._solve(0, s.k[2], lambda u: s.contour(u, y)[0], x); return np.stack([u, s._v(u, y)], -1)
    def sz(s, z, y): z, y = np.atleast_1d(np.asarray(z, f64)), np.atleast_1d(np.asarray(y, f64)); u = s._solve(0, s.U, lambda u: s.contour(u, y)[1], z); return np.stack([u, s._v(u, y)], -1)
    def rx(s, x, y): x, y = np.atleast_1d(np.asarray(x, f64)), np.atleast_1d(np.asarray(y, f64)); u = s._solve(s.k[3], s.U, lambda u: -s.contour(u, y)[0], -x); return np.stack([u, s._v(u, y)], -1)
    def side(s, pts, step=.07): p = dens(pts, step); return poly(s.sz(p[:, 0], p[:, 1]))
    def front(s, pts, step=.07): p = dens(pts, step); return poly(s.fx(p[:, 0], p[:, 1]))
    def rear(s, pts, step=.07): p = dens(pts, step); return poly(s.rx(p[:, 0], p[:, 1]))
    def mix(s, pts):
        """Outline from ('f', x, y), ('s', z, y), ('r', x, y) points joined straight in (u, v)."""
        return poly([dict(f=s.fx, s=s.sz, r=s.rx)[k](a, b)[0] for k, a, b in pts])
    def sline(s, pts, w=.0035, step=.07): p = dens(pts, step, False); q = s.sz(p[:, 0], p[:, 1]); return s._line(q, w)
    def fline(s, pts, w=.0035, step=.07): p = dens(pts, step, False); return s._line(s.fx(p[:, 0], p[:, 1]), w)
    def rline(s, pts, w=.0035, step=.07): p = dens(pts, step, False); return s._line(s.rx(p[:, 0], p[:, 1]), w)
    def _h(s): return float(s.y1(0.) - s.roll(0.) - s.y0(0.))
    def _line(s, q, w): h = s._h(); g = LineString(q * A(1, h)).buffer(w, cap_style='flat', join_style='mitre'); return shapely.transform(g, lambda c: c * A(1, 1 / h))
    def grow(s, g, d, join='mitre'): h = s._h(); return shapely.transform(shapely.transform(g, lambda c: c * A(1, h)).buffer(d, join_style=join, quad_segs=2).simplify(.0012), lambda c: c * A(1, 1 / h))
    def band(s, v0=0, v1=2, u0=0, u1=None): return shapely.box(u0, v0, s.U if u1 is None else u1, v1)
    # -------- panels
    def fill(s, k, g, us, vs, mat=PAINT, col='#ffffff', off=0.0, flip=False, uvf=None, side=0, rim=None, **kw):
        """Skin the region g. side 0 = mirrored pair, +1 / -1 = one side only. rim = (region, depth, mat, colour) folds its edge inwards."""
        V, T = cells(g.intersection(shapely.box(0, -1, s.U, 2.2)), us, vs)
        if not len(T): return
        P = s.lin(V[:, 0], V[:, 1], us, vs, off) if k.lod == 2 else s.S(V[:, 0], V[:, 1], off); N = s.N(V[:, 0], V[:, 1]) * (-1 if flip else 1); sg = 1 if side >= 0 else -1
        if side < 0: P = P * A(-1, 1, 1); N = N * A(-1, 1, 1)
        uv = None if uvf is None else uvf(P, V); k.emit(P, N, T, mat, col, uv=uv, sym=side == 0, **kw)
        for rr in ([] if rim is None else rim if isinstance(rim, list) else [rim]):
            rg, dep, rm, rc = rr; E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); key = np.sort(E, 1); _, ix, ct = np.unique(key, axis=0, return_index=True, return_counts=True); E = E[ix[ct == 1]]; mid = (V[E[:, 0]] + V[E[:, 1]]) / 2; bd = rg.boundary; ok = (shapely.distance(shapely.points(mid), bd) < 2e-3) & (mid[:, 0] > 1e-5) & (mid[:, 0] < s.U - 1e-5); E = E[ok]
            if not len(E): continue
            v = np.unique(E); m = -np.ones(len(V), int); m[v] = np.arange(len(v)); Q0 = P[v]; Q1 = s.S(V[v, 0], V[v, 1], off - dep); Q1 = Q1 * A(sg, 1, 1); n = len(v); a, b = m[E[:, 0]], m[E[:, 1]]; TT = np.concatenate([np.stack([a, b, b + n], 1), np.stack([a, b + n, a + n], 1)]); PP = np.concatenate([Q0, Q1])
            c3 = shapely.points(mid[ok]); cen = np.array([rg.centroid.x, rg.centroid.y]); cp = s.S(cen[None, 0], cen[None, 1], off - dep / 2)[0] * A(sg, 1, 1); fn = np.cross(PP[TT[:, 1]] - PP[TT[:, 0]], PP[TT[:, 2]] - PP[TT[:, 0]]); fl = (fn * (cp - PP[TT].mean(1))).sum(1) < 0; TT[fl] = TT[fl][:, ::-1]; k.emit(PP, None, TT, rm, rc, sym=side == 0)
    def frame(s, u, v, off=0.0):
        """Placement on the skin: (R, position) with local x along +u, y up the wall, z outwards."""
        u, v = A(u), A(v); n = s.N(u, v)[0]; e = 2e-3; t = nz(s.S(u + e, v)[0] - s.S(u - e, v)[0]); y = nz(np.cross(n, t));
        if y[1] < 0: y = -y; t = -t
        t = np.cross(y, n); return np.stack([t, y, n], 1), s.S(u, v, off)[0]
    def ring(s, us, v=2.0, off=0.0): us = np.asarray(us, f64); return s.S(us, np.full(us.shape, v), off)


def lid(k, ring, H, xs, zs, mat=PAINT, col='#ffffff', clip=None, holes=None, flip=False, off=0.0, uvf=None, rim=None, **kw):
    """Hood, roof or boot: the area inside a shell's rolled top edge (right half), as a height field H(x, z)."""
    r = np.asarray(ring); g = Polygon(np.concatenate([[(0, r[0, 2])], r[:, [0, 2]], [(0, r[-1, 2])]])); g = g if g.is_valid else g.buffer(0)
    if clip is not None: g = g.intersection(shapely.box(-1, clip[0], 9, clip[1]))
    if holes is not None: g = g.difference(holes)
    V, T = cells(g, xs, zs); x, z = V[:, 0], V[:, 1]; e = 2e-3; y = H(x, z); hx = (H(x + e, z) - H(np.maximum(x - e, 0), z)) / (x + e - np.maximum(x - e, 0)); hz = (H(x, z + e) - H(x, z - e)) / (2 * e); hx = np.where(x < 1e-6, 0, hx); N = nz(np.stack([-hx, np.ones_like(x), -hz], 1)) * (-1 if flip else 1); P = np.stack([x, y, z], 1) + N * (-off if flip else off); k.emit(P, N, T, mat, col, uv=None if uvf is None else uvf(P, V), sym=True, **kw); return g
def under(k, shell, n=24, col='#0a0a0a', y=.004):
    """Flat dark floor pan closing the bottom of a shell."""
    r = shell.S(np.linspace(0, shell.U, n), np.zeros(n)); g = np.concatenate([[(0, r[0, 1], r[0, 2])], r, [(0, r[-1, 1], r[-1, 2])]]); p = g[:, [0, 2]] * A(.985, 1); t = earcut.triangulate_float64(p, np.array([len(p)], np.uint32)).reshape(-1, 3).astype(np.int64); k.emit(np.stack([p[:, 0], g[:, 1] + y, p[:, 1]], 1), np.tile((0, -1, 0), (len(p), 1)), t, MATTE, col, sym=True)
def crown(shell, us, c, front=None):
    """Height field that meets a shell's top edge and rises by c(z) on the centre line."""
    r = shell.ring(us); o = np.argsort(r[:, 2]); z, x, y = r[o, 2], np.maximum.accumulate(np.where(np.arange(len(o)) < len(o) // 2, r[o, 0], 0)), r[o, 1]; x = np.interp(z, z, r[o, 0]); C = c if callable(c) else const(c)
    X = lambda q: np.maximum(np.interp(q, z, x), 1e-3); Y = lambda q: np.interp(q, z, y); mx = r[:, 0].max()
    return lambda a, q: Y(q) + C(q) * np.clip(1 - (a / mx) ** 2, 0, 1) - C(q) * np.clip(1 - (X(q) / mx) ** 2, 0, 1)


# ================================================================ ambient occlusion on a voxel grid
def voxels(P, T, h, lo, dim):
    G = np.zeros(dim, bool); a, b, c = P[T[:, 0]], P[T[:, 1]], P[T[:, 2]]; ar = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2; n = np.maximum(3, np.ceil(ar / (h * h) * 3.2 + np.maximum(np.linalg.norm(b - a, axis=1), np.linalg.norm(c - a, axis=1)) / h * 2)).astype(int); r = np.random.default_rng(1)
    for s in range(0, len(T), 4000):
        k = np.repeat(np.arange(s, min(s + 4000, len(T))), n[s:s + 4000]); u, v = r.random(len(k)), r.random(len(k)); m = u + v > 1; u[m], v[m] = 1 - u[m], 1 - v[m]; q = a[k] + (b[k] - a[k]) * u[:, None] + (c[k] - a[k]) * v[:, None]; i = ((q - lo) / h).astype(int); i = np.clip(i, 0, A(*dim).astype(int) - 1); G[i[:, 0], i[:, 1], i[:, 2]] = True
    return G
def bake_ao(oP, oT, P, N, h=.03, reach=.75, rays=40, ground=True):
    lo = oP.min(0) - .3; hi = oP.max(0) + .3; dim = tuple(np.ceil((hi - lo) / h).astype(int)); G = voxels(oP, oT, h, lo, dim); D = A(*dim); i = np.arange(rays) + .5; phi = np.pi * (1 + 5 ** .5) * i; z = np.sqrt(1 - i / rays * .97); rr = np.sqrt(1 - z * z); dl = np.stack([rr * np.cos(phi), rr * np.sin(phi), z], 1)
    up = np.where(np.abs(N[:, 1:2]) < .9, A(0, 1, 0)[None], A(1, 0, 0)[None]); t = nz(np.cross(up, N)); b = np.cross(N, t); acc = np.zeros(len(P)); O = P + N * h * 1.75; steps = []; q = h * .6
    while q < reach: steps.append(q); q += h * (.9 + q / reach * 1.6)
    for d in dl:
        w = t * d[0] + b * d[1] + N * d[2]; hit = np.zeros(len(P)); live = np.ones(len(P), bool)
        for q in steps:
            p = O + w * q; j = (p - lo) / h; ok = live & np.all((j >= 0) & (j < D), 1); jj = j[ok].astype(int); s = np.zeros(len(P), bool); s[ok] = G[jj[:, 0], jj[:, 1], jj[:, 2]]
            if ground: s |= live & (p[:, 1] < 0) & (w[:, 1] < 0)
            hit[s] = (1 - q / reach) ** .6; live &= ~s
        acc += hit
    return np.clip(1 - acc / rays, 0, 1)
def smooth_ao(P, N, ao):
    k = np.concatenate([np.round(P * 500), np.round(N * 3)], 1).astype(np.int64); _, i = np.unique(k, axis=0, return_inverse=True); i = i.ravel(); return (np.bincount(i, ao) / np.bincount(i))[i]


# ================================================================ packing
def pack(kit, ao_h=.03, rays=40, reach=.75):
    """Bake AO and turn the kit into chunk records: half, full and per-wheel, each with quantised arrays."""
    ch = kit.chunks; oP = []; oT = []; o = 0
    def add(P, T):
        nonlocal o
        oP.append(P); oT.append(T + o); o += len(P)
    for c in ch:
        if not c['occ']: continue
        if c['to'] is not None:
            for w in kit.wheels:
                if w['geo'] == c['to']: s = -1 if w['x'] < 0 else 1; add(c['P'] * A(s, 1, 1) + A(w['x'], w['y'], w['z']), c['T'])
        else:
            add(c['P'], c['T'])
            if c['sym']: add(c['P'] * A(-1, 1, 1), c['T'])
    oP, oT = np.concatenate(oP), np.concatenate(oT); groups = {}
    for c in ch: groups.setdefault(('w:' + c['to'] if c['to'] is not None else 'half' if c['sym'] else 'full', bool((c['M'][0] == GLASS) and kit.lod == 0)), []).append(c)
    out = []
    for (kind, glass), cs in groups.items():
        P = np.concatenate([c['P'] for c in cs]); N = np.concatenate([c['N'] for c in cs]); C = np.concatenate([c['C'] for c in cs]); M = np.concatenate([c['M'] for c in cs]); UV = np.concatenate([c['UV'] for c in cs]); part = np.concatenate([np.full(len(c['P']), c['part']) for c in cs]); var = np.concatenate([np.full(len(c['P']), c['var']) for c in cs]); T = []; o = 0
        for c in cs: T.append(c['T'] + o); o += len(c['P'])
        T = np.concatenate(T); W = P
        if kind[:2] == 'w:': w = [w for w in kit.wheels if w['geo'] == kind[2:]][-1]; W = P * A(-1 if w['x'] < 0 else 1, 1, 1) + A(w['x'], w['y'], w['z']); NN = N * A(-1 if w['x'] < 0 else 1, 1, 1)
        else: NN = N
        ao = np.ones(len(P)) if glass else smooth_ao(W, NN, bake_ao(oP, oT, W, NN, ao_h, reach, rays)); mul = np.concatenate([np.full(len(c['P']), c['ao']) for c in cs]); ao = np.clip(ao * mul, 0, 1) ** .9
        out.append(dict(kind=kind, glass=glass, P=P, N=N, C=C, M=M, UV=UV, part=part, var=var, T=T, ao=ao))
    return out
