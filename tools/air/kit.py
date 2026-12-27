# Tools for modelling aircraft skins in numbers: smooth bodies from cross sections, wings with a real profile, turned parts, tubes; paint borders cut exactly into the skin.
# Game axes: x right, y up, nose to -z. Only the right half (x >= 0) is modelled, the game mirrors it. Used by aircraft.py inside Blender.
import math
TAU = math.pi * 2
def add(a, b): return [a[0]+b[0], a[1]+b[1], a[2]+b[2]]
def sub(a, b): return [a[0]-b[0], a[1]-b[1], a[2]-b[2]]
def mul(a, k): return [a[0]*k, a[1]*k, a[2]*k]
def dot(a, b): return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def cross(a, b): return [a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0]]
def norm(a):
    l = math.sqrt(dot(a, a)) or 1; return [a[0]/l, a[1]/l, a[2]/l]
def mix(a, b, t): return [x+(y-x)*t for x, y in zip(a, b)]
def pchip(X, Y):
    """Smooth curve through points that never swings past them."""
    n = len(X); h = [X[i+1]-X[i] for i in range(n-1)]; d = [(Y[i+1]-Y[i])/h[i] for i in range(n-1)]; m = [0]*n
    m[0] = d[0]; m[-1] = d[-1]
    for i in range(1, n-1):
        if d[i-1]*d[i] > 0:
            a, b = 2*h[i]+h[i-1], h[i]+2*h[i-1]; m[i] = (a+b)/(a/d[i-1]+b/d[i])
    def f(x):
        x = min(max(x, X[0]), X[-1]); i = 0
        while i < n-2 and x > X[i+1]: i += 1
        t = (x-X[i])/h[i]; t2 = t*t; t3 = t2*t
        return (2*t3-3*t2+1)*Y[i]+(t3-2*t2+t)*h[i]*m[i]+(-2*t3+3*t2)*Y[i+1]+(t3-t2)*h[i]*m[i+1]
    return f
class V:
    """A corner: place, normal, place on the skin (for paint)."""
    __slots__ = ('p', 'n', 'u')
    def __init__(s, p, n, u=None): s.p, s.n, s.u = p, n, u
def lerpv(a, b, t): return V(mix(a.p, b.p, t), norm(mix(a.n, b.n, t)), mix(a.u, b.u, t) if a.u and b.u else None)
class Shape:
    def __init__(s): s.T = []; s.mats = []; s.half = True
    def m(s, name):
        if name not in s.mats: s.mats.append(name)
        return s.mats.index(name)
    def tri(s, a, b, c, mat):
        g = cross(sub(b.p, a.p), sub(c.p, a.p))
        if dot(g, g) < 1e-14: return
        if dot(g, add(add(a.n, b.n), c.n)) < 0: b, c = c, b
        s.T.append((s.m(mat), a, b, c))
    def quad(s, a, b, c, d, mat): s.tri(a, b, c, mat); s.tri(a, c, d, mat)
    def grid(s, G, mat):
        """G[i][j] of V; mat: name or function(i, j) -> name or None"""
        for i in range(len(G)-1):
            for j in range(len(G[0])-1):
                k = mat(i, j) if callable(mat) else mat
                if k: s.quad(G[i][j], G[i+1][j], G[i+1][j+1], G[i][j+1], k)
    # ---- paint
    def split(s, f, new, only=None):
        """Everything with f(vertex) > 0 gets the paint new(old) or new."""
        out = []
        for t in s.T:
            m, vs = t[0], t[1:]
            if vs[0].u is None or (only and s.mats[m] not in only): out.append(t); continue
            k = s.m(new); F = [f(v) for v in vs]
            if all(x <= 1e-9 for x in F): out.append(t); continue
            if all(x >= -1e-9 for x in F): out.append((k, *vs)); continue
            for P, q in ((clip(vs, F, 1), k), (clip(vs, F, -1), m)):
                for i in range(1, len(P)-1): out.append((q, P[0], P[i], P[i+1]))
        s.T = out
    def patch(s, poly, new, only=None):
        """The convex outline poly [(u0, u1)...] on the skin gets the paint new. The rest of the skin stays whole."""
        n = len(poly); area = sum(poly[i][0]*poly[(i+1) % n][1]-poly[(i+1) % n][0]*poly[i][1] for i in range(n)); q = 1 if area > 0 else -1; out = []
        u0, u1, v0, v1 = min(p[0] for p in poly), max(p[0] for p in poly), min(p[1] for p in poly), max(p[1] for p in poly)
        for t in s.T:
            m, vs = t[0], t[1:]
            if vs[0].u is None or (only and s.mats[m] not in only) or max(v.u[0] for v in vs) <= u0 or min(v.u[0] for v in vs) >= u1 or max(v.u[1] for v in vs) <= v0 or min(v.u[1] for v in vs) >= v1: out.append(t); continue
            rest = list(vs); off = []
            for i in range(n):
                a, b = poly[i], poly[(i+1) % n]; f = lambda v: q*((b[0]-a[0])*(v.u[1]-a[1])-(b[1]-a[1])*(v.u[0]-a[0])); F = [f(v) for v in rest]
                if all(x >= -1e-9 for x in F): continue
                o = clip(rest, F, -1)
                if len(o) > 2: off.append(o)
                rest = clip(rest, F, 1)
                if len(rest) < 3: break
            if len(rest) < 3: out.append(t); continue
            for P in off:
                for i in range(1, len(P)-1): out.append((m, P[0], P[i], P[i+1]))
            if new:
                for i in range(1, len(rest)-1): out.append((s.m(new), rest[0], rest[i], rest[i+1]))
        s.T = out
    # ---- parts
    def box(s, x0, y0, z0, x1, y1, z1, mat, skip=''):
        for ax, lo, hi, nm in ((0, x0, x1, 'x'), (1, y0, y1, 'y'), (2, z0, z1, 'z')):
            for sg, val in ((-1, lo), (1, hi)):
                if (nm if sg < 0 else nm.upper()) in skip: continue
                o = [i for i in range(3) if i != ax]; lim = [(x0, x1), (y0, y1), (z0, z1)]; n = [0, 0, 0]; n[ax] = sg; c = []
                for a, b in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    p = [0, 0, 0]; p[ax] = val; p[o[0]] = lim[o[0]][a]; p[o[1]] = lim[o[1]][b]; c.append(V(p, n))
                s.quad(*c, mat)
    def tube(s, pts, r, seg, mat, caps=True):
        """Round bar through points; r number or list."""
        R = r if isinstance(r, (list, tuple)) else [r]*len(pts); G = []; last = None
        for i, p in enumerate(pts):
            d = norm(sub(pts[min(i+1, len(pts)-1)], pts[max(i-1, 0)]))
            if last is None: q = [1, 0, 0] if abs(d[1]) > .9 else [0, 1, 0]
            else: q = last
            w = norm(cross(d, q)); u = norm(cross(w, d)); last = u
            G.append([V(add(p, add(mul(u, math.cos(a)*R[i]), mul(w, math.sin(a)*R[i]))), add(mul(u, math.cos(a)), mul(w, math.sin(a)))) for a in [k/seg*TAU for k in range(seg+1)]])
            if caps and i in (0, len(pts)-1):
                n = mul(d, -1 if i == 0 else 1); ring = [V(v.p, n) for v in G[-1]]; c = V(p, n)
                for k in range(seg): s.tri(c, ring[k], ring[k+1], mat)
        s.grid(G, mat)
    def lathe(s, o, ax, prof, seg, mat, a0=0, a1=TAU, crease=()):
        """Turned round the axis ax ('x' or 'z') through o. prof: [(radius, along)...]; mat: name or function(ring); crease: ring numbers with a hard edge."""
        n = len(prof); N = []
        for i in range(n):
            a, b = prof[max(0, i-1)], prof[min(n-1, i+1)]; N.append((b[1]-a[1], -(b[0]-a[0])))
        def P(i, a, nn):
            r, h = prof[i]; c, e = math.cos(a), math.sin(a); l = math.hypot(*nn) or 1; nr, nh = nn[0]/l, nn[1]/l
            return V([o[0]+h, o[1]+e*r, o[2]+c*r], [nh, e*nr, c*nr]) if ax == 'x' else V([o[0]+c*r, o[1]+e*r, o[2]+h], [c*nr, e*nr, nh])
        for i in range(n-1):
            f = (prof[i+1][1]-prof[i][1], -(prof[i+1][0]-prof[i][0])); na = f if i in crease or i == 0 else N[i]; nb = f if i+1 in crease or i+1 == n-1 else N[i+1]; k = mat(i) if callable(mat) else mat
            if not k: continue
            for j in range(seg):
                u, v = a0+(a1-a0)*j/seg, a0+(a1-a0)*(j+1)/seg; T = len(s.T); A, B, C, D = P(i, u, na), P(i, v, na), P(i+1, v, nb), P(i+1, u, nb)
                if f[0]*f[0]+f[1]*f[1] > 1e-10: s.quad(A, B, C, D, k)
    def wheel(s, x, y, z, R, w, seg, fine, cap=0):
        """Tyre with round shoulders and a hub. cap: 1 = only the half x > 0 of a wheel in the middle."""
        p = [(R*.55, -w), (R*.88, -w), (R*.99, -w*.5), (R*.99, w*.5), (R*.88, w), (R*.55, w)] if fine else [(R*.55, -w), (R*.93, -w), (R, 0), (R*.93, w), (R*.55, w)]
        s.lathe((x, y, z), 'x', p, seg, 'tyre'); 
        for e in (-1, 1):
            h = [(R*.56, e*w*.98), (R*.48, e*w*.7), (0, e*w*.95)] if fine else [(R*.56, e*w*.98), (0, e*w*.98)]
            if e < 0: h = h[::-1]
            s.lathe((x, y, z), 'x', h, seg, 'steel' if fine else 'steel')
def clip(P, F, q):
    o = []
    for i in range(len(P)):
        a, b, fa, fb = P[i], P[(i+1) % len(P)], F[i]*q, F[(i+1) % len(P)]*q
        if fa >= -1e-9: o.append(a)
        if (fa > 1e-9 and fb < -1e-9) or (fa < -1e-9 and fb > 1e-9): o.append(lerpv(a, b, fa/(fa-fb)))
    return o
def sg(v, p): return math.copysign(abs(v)**p, v)
class Body:
    """Skin round the z axis through sections [z, half width, bottom, top, middle height, squareness]. at(z, a) -> place; a from -90 (belly) to 90 degrees (ridge)."""
    def __init__(b, S, round_nose=True):
        b.z0, b.z1 = S[0][0], S[-1][0]; f = (lambda z: math.sqrt(max(0, z-b.z0))) if round_nose else (lambda z: z); X = [f(q[0]) for q in S]
        b.f = f; b.w = pchip(X, [q[1] for q in S]); b.lo = pchip(X, [q[4]-q[2] for q in S]); b.up = pchip(X, [q[3]-q[4] for q in S]); b.mid = pchip(X, [q[4] for q in S]); b.sq = pchip(X, [q[5] for q in S])
    def at(b, z, a, off=0):
        z = min(max(z, b.z0), b.z1); x = b.f(z); e = 2/b.sq(x); r = math.radians(a); c, s = max(0, math.cos(r)), math.sin(r); p = [sg(c, e)*b.w(x), b.mid(x)+(sg(s, e)*(b.up(x) if s > 0 else b.lo(x))), z]
        return add(p, mul(b.n(z, a), off)) if off else p
    def n(b, z, a):
        if z < b.z0+1e-4: return [0, 0, -1]
        h = min(.02, (z-b.z0)*.5) or .001; A = sub(b.at(min(z+h, b.z1), a), b.at(z-h, a)); d = 2; B = sub(b.at(z, min(90, a+d)), b.at(z, max(-90, a-d))); n = cross(B, A)
        if a > 89 or a < -89: n[0] = 0
        c = [0, b.mid(b.f(z)), z]; p = b.at(z, a); o = sub(p, c)
        if dot(n, n) < 1e-14: return norm(o)
        return norm(n if n[0]*o[0]+n[1]*o[1] >= 0 else mul(n, -1))
    def v(b, z, a, off=0): return V(b.at(z, a, off), b.n(z, a), [z, a])
    def skin(b, s, Z, A, mat): s.grid([[b.v(z, a) for a in A] for z in Z], mat)
    def ribbon(b, s, path, w, mat, off=.003, closed=False, step=.18):
        """A thin painted line along places (z, a) of the skin, w metres wide."""
        P = []; q = path+[path[0]] if closed else path
        for (z0, a0), (z1, a1) in zip(q, q[1:]):
            l = math.dist(b.at(z0, a0), b.at(z1, a1)); k = max(1, math.ceil(l/step)); P += [(z0+(z1-z0)*i/k, a0+(a1-a0)*i/k) for i in range(k)]
        P.append(q[-1]); G = []
        for i, (z, a) in enumerate(P):
            i0, i1 = ((i-1) % (len(P)-1), (i+1) % (len(P)-1)) if closed else (max(0, i-1), min(len(P)-1, i+1)); n = b.n(z, a); d = norm(sub(b.at(*P[i1]), b.at(*P[i0]))); e = norm(cross(d, n)); p = b.at(z, a, off); G.append([V(add(p, mul(e, -w/2)), n), V(add(p, mul(e, w/2)), n)])
        s.grid(G, mat)
    def oval(b, s, z, a, rz, ra, n, mat, off=.004, ring=None, rw=.02, sq=2.4):
        """A window laid on the skin: rz metres half long, ra metres half high."""
        k = max(.05, math.dist(b.at(z, a-4), b.at(z, a+4)))/8; pts = lambda g: [(z+sg(math.cos(i/n*TAU), 2/sq)*(rz+g), a+sg(math.sin(i/n*TAU), 2/sq)*(ra+g)/k) for i in range(n)]
        c = b.v(z, a, off); O = [b.v(*q, off) for q in pts(0)]
        for q in [c]+O: q.u = None
        for i in range(n): s.tri(c, O[i], O[(i+1) % n], mat)
        if ring:
            I = [b.v(*q, off) for q in pts(rw)]
            for q in I: q.u = None
            for i in range(n): s.quad(O[i], I[i], I[(i+1) % n], O[(i+1) % n], ring)
def naca(n):
    """Places (x 0..1, thickness -1..1 of half the thickness) round a profile from the back edge over the top to the back edge."""
    X = [.5*(1+math.cos(math.pi*i/n)) for i in range(n+1)]; y = lambda x: 5*(.2969*math.sqrt(x)-.1260*x-.3516*x*x+.2843*x**3-.1036*x**4)
    return [(x, 2*y(x)) for x in X], [(x, -2*y(x)) for x in X[::-1][1:]]
class Wing:
    """sections [x, y, front z, chord, thickness as share of the chord]; the span may bend up. up: a standing fin, only its right side. cam: how much it is bent."""
    def __init__(w, S, up=False, cam=.02, even=False):
        t = [0]
        for a, b in zip(S, S[1:]): t.append(t[-1]+math.hypot(b[0]-a[0], b[1]-a[1]))
        w.L = t[-1]; w.up = up; w.cam = cam; w.c = [pchip(t, [q[k] for q in S]) for k in range(5)] if not even else [(lambda k: (lambda x: lin(t, [q[k] for q in S], x)))(k) for k in range(5)]
    def frame(w, t):
        h = .01; a, b = max(0, t-h), min(w.L, t+h); d = norm([w.c[0](b)-w.c[0](a), w.c[1](b)-w.c[1](a), 0]); return [-d[1], d[0], 0] if not w.up else [1, 0, 0]
    def at(w, t, x, y):
        u = w.frame(t); c = w.c[3](t); q = c*w.c[4](t)/2*y+w.cam*c*4*x*(1-x)*(0 if w.up else 1); return [w.c[0](t)+u[0]*q, w.c[1](t)+u[1]*q, w.c[2](t)+c*x]
    def skin(w, s, n, T, mat, tip=True):
        """n: points along one side of the profile; T: list of 0..1 along the span; mat: name or f(i, x, top)"""
        hi, lo = naca(n); 
        for side, prof in ((1, hi), (-1, [hi and (0, 0)]+lo)):
            if w.up and side < 0: continue
            if side > 0: prof = hi[:]
            G = []
            for t in T:
                l = t*w.L; row = []
                for k, (x, y) in enumerate(prof):
                    e = .004; h = .004; xa, xb = max(0, x-e), min(1, x+e); f = lambda q: 2*5*(.2969*math.sqrt(q)-.1260*q-.3516*q*q+.2843*q**3-.1036*q**4)*side; dx = sub(w.at(l, xb, f(xb)), w.at(l, xa, f(xa))); la, lb = max(0, l-h), min(w.L, l+h); dt = sub(w.at(lb, x, y), w.at(la, x, y)); nn = norm(cross(dx, dt)); u = w.frame(l)
                    if x < .002: nn = norm([0, 0, -1])
                    elif dot(nn, u)*side < 0: nn = mul(nn, -1)
                    row.append(V(w.at(l, x, y), nn, [l, x]))
                G.append(row)
            s.grid(G, (lambda i, j: mat(T[i], (prof[j][0]+prof[j+1][0])/2, side > 0)) if callable(mat) else mat)
        if tip: # rounded end
            l = w.L; u = w.frame(l); d = norm([w.c[0](l)-w.c[0](l-.02), w.c[1](l)-w.c[1](l-.02), 0]) if not w.up else [0, 1, 0]; k = mat(1, .5, True) if callable(mat) else mat; R = []
            for x, y in hi:
                h = abs(y)*w.c[3](l)*w.c[4](l)/2; m = w.at(l, x, 0); R.append([V(add(add(m, mul(u, math.cos(a)*h)), mul(d, math.sin(a)*h)), norm(add(mul(u, math.cos(a)), mul(d, math.sin(a))))) for a in ([0, math.pi/4, math.pi/2] if w.up else [0, math.pi/4, math.pi/2, 3*math.pi/4, math.pi])])
            s.grid(R, k)
    def line(w, s, pts, wd, mat, side=1, off=.003):
        """A thin line on the wing through (t 0..1, x 0..1)."""
        f = lambda q: 2*5*(.2969*math.sqrt(q)-.1260*q-.3516*q*q+.2843*q**3-.1036*q**4)*side; Q = []
        for (t0, x0), (t1, x1) in zip(pts, pts[1:]): Q += [(t0+(t1-t0)*i/4, x0+(x1-x0)*i/4) for i in range(4)]
        Q.append(pts[-1]); P = [w.at(t*w.L, x, f(x)) for t, x in Q]; G = []
        for i, (t, x) in enumerate(Q):
            n = mul(w.frame(t*w.L), side); d = norm(sub(P[min(i+1, len(P)-1)], P[max(0, i-1)])); e = norm(cross(d, n)); p = add(P[i], mul(n, off)); G.append([V(add(p, mul(e, -wd/2)), n), V(add(p, mul(e, wd/2)), n)])
        s.grid(G, mat)
def lin(X, Y, x):
    for i in range(len(X)-1):
        if x <= X[i+1]: return Y[i]+(Y[i+1]-Y[i])*(x-X[i])/(X[i+1]-X[i])
    return Y[-1]
def soft(P, n=1):
    """Rounds the corners of an outline."""
    for _ in range(n): P = [q for i in range(len(P)) for q in (tuple(mix(P[i], P[(i+1) % len(P)], .22)), tuple(mix(P[i], P[(i+1) % len(P)], .78)))]
    return P
