"""Clothes: a starting shape around the body, then a cloth simulation that lets it hang. Each returns dict(r = rest position, p = draped position, t, half)."""
from meshkit import *
from skel import *
from body import *
AX = lambda m: (m[..., 0] - SH[0]) * AD[0] + (m[..., 1] - SH[1]) * AD[1] + (m[..., 2] - SH[2]) * AD[2]
UL, FL = float(np.linalg.norm(EL - SH)), float(np.linalg.norm(WR - EL)); BEND = norm(AD + HD)
def along(p):
    """Distance down the arm from the shoulder joint (0) over the elbow to the wrist, on |x|."""
    m = np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1); e = (m - EL) @ BEND; return np.where(e < 0, (m - SH) @ AD, UL + (m - EL) @ HD)
def on_arm(p): m = np.stack([np.abs(p[..., 0]), p[..., 1], p[..., 2]], -1); return ((m - SH) @ AD > .02) & (np.minimum(seg(m, SH, EL), seg(m, EL, WR + HD * .1)) < .118) & (m[..., 0] > .16)
def collider(S, fn=None, h=.008, legs=True, foot=None):
    G = Grid((-.66, -.02, -.30), (.66, 1.62, .30), h)
    def f(P):
        d = f_collide(P, S)
        if foot: d = np.minimum(d, foot(P))
        return d if fn is None else fn(P, d)
    return G.eval(f), G

def mesh_field(g, G, out=.004):
    """Distance to a draped garment, so that the next layer lies on top of it."""
    from scipy.spatial import cKDTree
    g = mirror(g) if g['half'] else g; n = vnormals(g['p'], g['t']); X = np.stack([np.broadcast_to(a, tuple(G.n)).ravel() for a in G.P], 1); lo, hi = g['p'].min(0) - .05, g['p'].max(0) + .05; m = ((X > lo) & (X < hi)).all(1); d, i = cKDTree(g['p']).query(X[m], distance_upper_bound=.05); o = np.full(len(X), .05, f32); k = np.isfinite(d); q = np.flatnonzero(m)[k]; i = i[k]; o[q] = ((X[q] - g['p'][i]) * n[i]).sum(1) - out; return o.reshape(tuple(G.n))
def over(body, *gs):
    A, G = body
    for g in gs: A = np.minimum(A, mesh_field(g, G))
    return A, G
def hang(field, lo, hi, keep, body, scale, h=.0085, half=False, pin=None, sm=2, **kw):
    G = Grid(lo, hi, h)
    if half: # keep the middle plane on grid points so that both halves meet exactly
        n = int(np.ceil(hi[0] / h)); G = Grid((-n * h - h / 2, lo[1], lo[2]), (n * h + h / 2, hi[1], hi[2]), h)
    A = G.eval(field); p, t = nets(A, G); q = p - grad(A, G, p) * sample(A, G, p)[:, None]; p = np.where(np.abs(p[:, :1]) < h * .4, q * [0, 1, 1], q) if half else q
    p, t = cut(p, t, keep)
    if half: m = (p[t][:, :, 0] > -1e-6).all(1); p, t = compact(p, t[m]); p[np.abs(p[:, 0]) < 1e-5, 0] = 0
    x = drape(p, t, body, scale, pin=pin, half=1 if half else 0, **kw); return dict(r=p, p=smooth(x, t, sm, .5, np.abs(p[:, 0]) < 1e-6 if half else None) if sm else x, t=t, half=half)
def mirror(g):
    """Second half of a half garment."""
    p, r, t = g['p'], g['r'], g['t']; mid = np.abs(r[:, 0]) < 1e-6; n = len(p); idx = np.arange(n); idx[~mid] = n + np.arange((~mid).sum()); f = V(-1, 1, 1); return dict(p=np.concatenate([p, p[~mid] * f]), r=np.concatenate([r, r[~mid] * f]), t=np.concatenate([t, idx[t][:, ::-1]]), half=True)
def aniso(sh, sv, arm=None, legs=None):
    """Cloth length against the starting shape: sh around the body, sv down it; arm = (around, along). Numbers or functions of y."""
    ev = lambda f, y: f(y) if callable(f) else np.full(len(y), float(f))
    def s(m, d):
        a, b = ev(sh, m[:, 1]), ev(sv, m[:, 1]); v = d[:, 1] ** 2; k = np.sqrt(a * a * (1 - v) + b * b * v)
        if arm: o = on_arm(m); al = np.where(along(m) < UL, np.abs((d * [1, 1, 1]) @ AD), np.abs(d @ HD)); al = np.where(m[:, 0] < 0, np.where(along(m) < UL, np.abs(d @ (AD * [-1, 1, 1])), np.abs(d @ (HD * [-1, 1, 1]))), al) ** 2; k = np.where(o, np.sqrt(ev(arm[0], along(m)) ** 2 * (1 - al) + ev(arm[1], along(m)) ** 2 * al), k)
        return k
    return s
def neck_open(p, r, y0=1.36, tilt=.20, front=0., cz=.022): c = p[:, 2] - cz - (p[:, 1] - y0) * -tilt; return np.where(p[:, 1] < y0, .05, np.hypot(p[:, 0] / 1.02, c) - r - front * np.maximum(-c, 0))

# ---------------------------------------------------------------- upper body
def top(S, body, ease=.016, hem=.86, slv=.62, sr=(.056, .066, .070), flare=0., neck=.072, ntilt=.25, nfront=0., sh=1.05, sv=1.03, arm=(1.04, 1.05), half=False, tuck=None, curve=0., cuff=None, h=.0085, name='', **kw):
    """Shirt, tee, panjabi, kameez, gown. slv: sleeve length in upper arms (1 = elbow, 1.86 = wrist). tuck: height where it goes into the trousers."""
    L = slv * UL if slv <= 1 else UL + (slv - 1) * UL; end = SH + AD * min(L + .03, UL) if L < UL else EL + HD * (L - UL + .03)
    def f(P):
        y = P[1]; d = f_torso((P[0], np.maximum(y, .90), P[2]) if hem < .82 else P, S) - ease; M = mir(P)
        if flare or hem < .82: d = d - flare * np.maximum(1.0 - y, 0); d = np.maximum(d, hem - .04 - y)
        r = np.array(sr); s = limb(M, SH + AD * .022, SH + AD * min(L + .03, UL), r if L < UL else r[:max(2, len(r) // 2 + 1)]); 
        if L >= UL: s = smin(s, limb(M, EL, end, r[len(r) // 2:]), .02)
        return smin(d, s, .030)
    def keep(p):
        hm = hem + curve * (1 - np.clip(np.abs(p[:, 0]) / .16, 0, 1) ** 2) * -1; k = np.minimum(p[:, 1] - hm, neck_open(p, neck, tilt=ntilt, front=nfront)); return np.where(on_arm(p), L - along(p), k)
    def pin(p):
        w = (neck_open(p, neck, tilt=ntilt, front=nfront) < .012) & (p[:, 1] > 1.36)
        if tuck: w |= p[:, 1] < hem + .010
        if cuff: w |= (L - along(p) < .010) & on_arm(p)
        return w
    lo = (-.66, hem - .06, -.32 - flare * .5) if slv > 1 else (-.44, hem - .06, -.32); hi = (.66 if slv > 1 else .44, 1.56, .32); arm = (arm[0], (lambda a, k=arm[1]: 1 + (k - 1) * sst(L - .03, L - .12, a)) if slv > 1 else arm[1]); return hang(f, lo, hi, keep, body, aniso(lambda y: 1 + (sh - 1) * sst(1.38, 1.22, y), sv, arm), h=h, half=half, pin=pin, **kw)

# ---------------------------------------------------------------- lower body
def legs(S, body, ease=(.010, .012, .016, .020), hem=.055, waist=1.005, sh=1.03, sv=1.045, half=False, h=.0085, rise=.006, **kw):
    def f(P):
        y = P[1]; e = cint(y, [.05, .30, .55, .85, 1.02], [ease[3], ease[2], ease[1], ease[0], rise]); M = mir(P); q = f_torso(P, S) - rise - .002; q = np.maximum(q, .80 - y); c = np.minimum(f_legs(P, S), limb(M, AN + V(0, .10, 0), AN + V(0, -.06, 0), [.040, .040])) - e; return smin(q, c, .022)
    def keep(p): return np.minimum(p[:, 1] - hem, waist - p[:, 1])
    return hang(f, (-.27, hem - .05, -.20), (.27, waist + .05, .24), keep, body, aniso(sh, lambda y: 1 + (sv - 1) * (1 + .8 * sst(.40, .10, y) - .6 * sst(.6, .9, y))), h=h, half=half, pin=lambda p: p[:, 1] > waist - .012, **kw)
def skirt(S, body, hem=.16, waist=1.0, rx=.205, rz=.170, sh=1.30, half=False, h=.0095, front=0., **kw):
    """Lungi, sari skirt, long gown bottom: a tube with more cloth than the body needs, which falls into folds."""
    ys = [hem - .05, hem, .45, .75, .92, waist + .04]; 
    def f(P): d = f_torso((P[0], np.maximum(P[1], .86), P[2]), S) - .010; k = sst(.92, .70, P[1]); l = loft(P, ys, [rx, rx, rx * .96, rx * .94, rx * .86, .14], [rz, rz, rz * .95, rz * .88, rz * .74, .10], cz=[.0, .0, .004, .010, .012, .008], n=2.2, cap=False); return np.maximum(d * (1 - k) + np.minimum(d, l) * k, hem - .04 - P[1])
    return hang(f, (-.32, hem - .06, -.30), (.32, waist + .05, .30), lambda p: np.minimum(p[:, 1] - hem, waist - p[:, 1]), body, aniso(lambda y: 1 + (sh - 1) * sst(waist + .02, waist - .16, y), 1.01), h=h, half=half, pin=lambda p: p[:, 1] > waist - .012, **kw)
def sheet(base, keep, lo, hi, body, sh=1.03, sv=1.02, h=.009, pin=None, **kw):
    """Loose cloth lying on something: the part of a field's surface where keep(p) > 0."""
    return hang(base, lo, hi, keep, body, aniso(sh, sv), h=h, pin=pin, **kw)

def roll(path, body, wid, thick, lift=.006, h=.0040, seed=3):
    """A folded strip (gamcha) laid along a path on the body: half of it, for x >= 0. wid and thick are per path point."""
    A, G = body; Q = []; path = np.array(path, float); t0 = np.linspace(0, 1, len(path)); ts = np.linspace(0, 1, 26); C = np.stack([cint(ts, t0, path[:, i]) for i in range(3)], 1).astype(float); W = np.interp(ts, t0, wid); T = np.interp(ts, t0, thick)
    for _ in range(30): d = sample(A, G, C) - (T + lift); C -= grad(A, G, C) * d[:, None] * .8; C[0, 0] = 0
    for _ in range(3): C[1:-1] = (C[:-2] + C[2:] + 2 * C[1:-1]) / 4
    N = grad(A, G, C, .02); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))])
    def f(P):
        X = np.stack([np.broadcast_to(a, np.broadcast_shapes(*[b.shape for b in P])).ravel() for a in P], 1).astype(float); best = np.full(len(X), 9.); bb = (X > C.min(0) - .08).all(1) & (X < C.max(0) + .08).all(1); Y = X[bb]; o = np.full(len(Y), .05)
        for i in range(len(C) - 1):
            a, b = C[i], C[i + 1]; w = b - a; l2 = w @ w; t = np.clip((Y - a) @ w / l2, 0, 1); q = Y - a - t[:, None] * w; n = norm(N[i] + (N[i + 1] - N[i]) * .5); w1 = w / np.sqrt(l2); n = norm(n - w1 * (n @ w1)); s = np.cross(w1, n); u, v = q @ s, q @ n; ww = W[i] + (W[i + 1] - W[i]) * t; th = T[i] + (T[i + 1] - T[i]) * t; sl = L[i] + t * np.sqrt(l2); e = q @ w1
            fold = .30 * np.sin(u * 330 + 2.4 * np.sin(sl * 17 + seed)) + .16 * np.sin(u * 610 + 3 * np.sin(sl * 11)); th = th * (1 + fold); d = (np.sqrt((u / ww) ** 4 + (v / th) ** 2 + 1e-9) ** .75 - 1) * th * .8; o = np.minimum(o, np.maximum(d, np.abs(e) - .001))
        best[bb] = o; return best.reshape(np.broadcast_shapes(*[b.shape for b in P]))
    n = int(np.ceil(.16 / h)); G2 = Grid((-n * h - h / 2, 1.0, -.22), (n * h + h / 2, 1.54, .20), h); B = G2.eval(lambda P: f((np.abs(P[0]), P[1], P[2]))); p, t = nets(B, G2); m = (p[t][:, :, 0] > -h * .4).all(1); p, t = compact(p, t[m]); p[np.abs(p[:, 0]) < h * .4, 0] = 0; p = smooth(p, t, 2, .5, np.abs(p[:, 0]) < 1e-9); return dict(r=p, p=p.copy(), t=t, half=True)

# ---------------------------------------------------------------- texture charts for clothes (metres; the scale is the same on every garment so patterns match)
def ch_tube(name, dens, R, y0, y1, half=False, cz=.012, pad=.07):
    def fn(p, n): th = np.arctan2(p[:, 0], -(p[:, 2] - cz)); return (np.abs(th) if half else th + np.pi) * R, y1 - p[:, 1]
    from bake import Chart
    return Chart(name, np.pi * R * (1 if half else 2), y1 - y0, dens, fn, None if half else 2 * np.pi * R, .004 if half else pad)
OUT = norm(np.cross(AD, V(0, 0, 1))); OUT = OUT if OUT[1] > 0 else -OUT
def ch_sleeve(name, dens, R, L, pad=.05, a0=-.03):
    """Tube along the arm, seam underneath. Left arm mirrored."""
    def fn(p, n):
        m = np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1); a = along(p); c = np.where((a < UL)[:, None], SH + AD * np.clip(a, -.1, UL)[:, None], EL + HD * np.maximum(a - UL, 0)[:, None]); q = m - c; ph = np.arctan2(-q[:, 2], q @ OUT); return (ph + np.pi) * R, np.maximum(a - a0, 0)
    from bake import Chart
    return Chart(name, 2 * np.pi * R, L - a0 + .02, dens, fn, 2 * np.pi * R, pad)
def ch_leg(name, dens, R, y0, y1=.84, pad=.05):
    def fn(p, n):
        y = p[:, 1]; cx = np.interp(y, [.09, .495, .905], [.096, .094, .088]); cz = np.interp(y, [.09, .495, .905], [.018, -.004, .008]); ph = np.arctan2(-(p[:, 2] - cz), np.abs(p[:, 0]) - cx); return (ph + np.pi) * R, y1 - y
    from bake import Chart
    return Chart(name, 2 * np.pi * R, y1 - y0, dens, fn, 2 * np.pi * R, pad)
