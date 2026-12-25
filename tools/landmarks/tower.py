"""The laboratory on the corner of Road 8 (the year 2077 in Mirpur): modelled here, baked here, read by src/world/tower_model.js.
In Blender (5.x):  exec(compile(open(path).read(), path, 'exec'), {'HERE': folder of this file, 'OUT': folder})  makes the scene, bakes and writes <folder>/tower.dhk
or without a window:  blender -b --python tools/landmarks/tower.py -- <folder>
Metres, z up. The corner at the crossing is 0, 0; the house reaches to x -4.82 (west) and y -14.7 (south). u runs along a front away from the corner, d is the distance in front of the wall."""
import math, sys, json, random
import numpy as np
W, LEN, FL, ROOF, R0 = 4.82, 14.7, 3.2, 19.2, 1.5
random.seed(2077)
sin, cos, pi = math.sin, math.cos, math.pi
def hexc(h): return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))
B1, B2, B3, TRIM, BLACK, STEEL = map(hexc, ('#1d3f4e', '#16494a', '#28586a', '#477986', '#0c1418', '#8aa2a8'))
CY, GR, AM, WH = map(hexc, ('#22d8ff', '#35ff9c', '#ffb340', '#d8fbff'))
PLAIN, LINE, RACK, SCREEN, SIGN, GLASS, FAN, CORE, SPIN, SPUN, LEAF, CLOTH, BEAM, HRING, GLOBE = range(15)
ATLAS = {'board': [0, 0, 1024, 232], 'tick': [0, 232, 1024, 64], 'ring': [0, 296, 1024, 64], 'term': [0, 360, 474, 664], 'shutA': [474, 360, 275, 300], 'shutB': [749, 360, 275, 300], 'tea': [474, 660, 550, 98], 'menu': [474, 758, 200, 266], 'door': [674, 758, 150, 266], 'blade': [824, 758, 80, 266], 'note': [904, 758, 120, 266]}
BOTH, HI, LO, FAR, HOLO = 0, 1, 2, 3, 4   # which level of detail a face belongs to
F = []            # faces: points, texture places, normal hint or smooth normals, colour, kind, strength, phase, rough, metal, level, part name
PART = ['body']
class St:         # what the next faces look like
    c = B1; k = PLAIN; s = 0; ph = 0; ro = 0.45; me = 0.6; lv = BOTH
def look(c=B1, k=PLAIN, s=0, ph=0, ro=0.45, me=0.6): St.c, St.k, St.s, St.ph, St.ro, St.me = c, k, s, ph, ro, me
def part(n): PART[0] = n
def vsub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def norm(a):
    l = math.sqrt(dot(a, a)) or 1; return (a[0] / l, a[1] / l, a[2] / l)
def face(P, hint=None, uv=None, N=None):
    """hint: the side it is seen from. N: normals of the corners for round things."""
    n = (0, 0, 0)
    for i in range(1, len(P) - 1):
        c = cross(vsub(P[i], P[0]), vsub(P[i + 1], P[0])); n = (n[0] + c[0], n[1] + c[1], n[2] + c[2])
    if dot(n, n) < 1e-14: return
    n = norm(n)
    if hint is None and N: hint = N[0]
    if hint is not None and dot(n, hint) < 0:
        P = P[::-1]; n = (-n[0], -n[1], -n[2]); uv = uv[::-1] if uv else uv; N = N[::-1] if N else N
    F.append((P, uv or [(0, 0)] * len(P), N or [n] * len(P), St.c, St.k, St.s, St.ph, St.ro, St.me, St.lv, PART[0]))
# ---- fronts: a point at u along, z up, d out
def E(u, z, d=0): return (d, -u, z)
def N_(u, z, d=0): return (-u, d, z)
def S_(u, z, d=0): return (-u, -LEN - d, z)
def W_(u, z, d=0): return (-W - d, -u, z)
OUTW = {E: (1, 0, 0), N_: (0, 1, 0), S_: (0, -1, 0), W_: (-1, 0, 0)}
MIRR = {E: 1, N_: 0, S_: 1, W_: 0}      # does u run to the left for somebody looking at it?
def along(f, u): return norm(vsub(f(u + 1, 0), f(u, 0)))
def rect(f, u0, u1, z0, z1, d=0.0, tex=None, uv=None):
    P = [f(u0, z0, d), f(u1, z0, d), f(u1, z1, d), f(u0, z1, d)]
    if tex:
        x, y, w, h = ATLAS[tex]; e = 1; a, b = (x + e) / 1024, (x + w - e) / 1024; t, q = 1 - (y + e) / 1024, 1 - (y + h - e) / 1024
        if MIRR[f]: a, b = b, a
        uv = [(a, q), (b, q), (b, t), (a, t)]
    face(P, OUTW[f], uv or [(u0, z0), (u1, z0), (u1, z1), (u0, z1)])
def plate(f, u0, u1, z0, z1, d=0.0, t=0.04, c=0.035, uv=None):
    """A panel with sloping edges: 10 triangles on high, one flat square on low."""
    lv = St.lv; o = OUTW[f]; U = along(f, 0)
    if lv == BOTH: St.lv = LO; rect(f, u0, u1, z0, z1, d + t * 0.5, None, uv); St.lv = HI
    I = [(u0 + c, z0 + c), (u1 - c, z0 + c), (u1 - c, z1 - c), (u0 + c, z1 - c)]; O = [(u0, z0), (u1, z0), (u1, z1), (u0, z1)]
    face([f(a, b, d + t) for a, b in I], o, uv or I)
    for i in range(4):
        j = (i + 1) % 4; h = [(0, 0, -1), U, (0, 0, 1), (-U[0], -U[1], 0)][i]
        face([f(*O[i], d - 0.01), f(*O[j], d - 0.01), f(*I[j], d + t), f(*I[i], d + t)], (o[0] + h[0], o[1] + h[1], h[2]))
    St.lv = lv
def box(f, u0, u1, z0, z1, d0, d1, c=0.0, skip=''):
    """A box on a front, its edges cut by c. skip: sides nobody sees (b back, t top, d bottom, l, r)."""
    lv = St.lv; o = OUTW[f]; U = along(f, 0); V = (0, 0, 1)
    def side(a, b, h): face([f(*p) for p in a + b], h)
    def plain():
        rect(f, u0, u1, z0, z1, d1)
        if 'l' not in skip: face([f(u0, z0, d0), f(u0, z1, d0), f(u0, z1, d1), f(u0, z0, d1)], (-U[0], -U[1], 0))
        if 'r' not in skip: face([f(u1, z0, d0), f(u1, z1, d0), f(u1, z1, d1), f(u1, z0, d1)], U)
        if 't' not in skip: face([f(u0, z1, d0), f(u1, z1, d0), f(u1, z1, d1), f(u0, z1, d1)], V)
        if 'd' not in skip: face([f(u0, z0, d0), f(u1, z0, d0), f(u1, z0, d1), f(u0, z0, d1)], (0, 0, -1))
        if 'b' not in skip: face([f(u0, z0, d0), f(u1, z0, d0), f(u1, z1, d0), f(u0, z1, d0)], (-o[0], -o[1], 0))
    if not c or lv in (LO, FAR): plain(); return
    if lv == BOTH: St.lv = LO; plain(); St.lv = HI
    a0, a1, b0, b1 = u0 + c, u1 - c, z0 + c, z1 - c; e = d1 - c
    rect(f, a0, a1, b0, b1, d1)
    for (p, q, h) in (((a0, b0), (a1, b0), (0, 0, -1)), ((a1, b0), (a1, b1), U), ((a1, b1), (a0, b1), V), ((a0, b1), (a0, b0), (-U[0], -U[1], 0))):
        x = lambda s: (u0 if s[0] == a0 else u1, z0 if s[1] == b0 else z1)
        if h[2]: P2 = [(p[0], z0 if h[2] < 0 else z1), (q[0], z0 if h[2] < 0 else z1)]
        else: P2 = [(u1 if p[0] == a1 else u0, p[1]), (u1 if q[0] == a1 else u0, q[1])]
        face([f(*p, d1), f(*q, d1), f(*P2[1], e), f(*P2[0], e)], (o[0] + h[0], o[1] + h[1], h[2])); face([f(*P2[0], e), f(*P2[1], e), f(*P2[1], d0), f(*P2[0], d0)], h)
    for (p, sx, sz) in (((a0, b0), -1, -1), ((a1, b0), 1, -1), ((a1, b1), 1, 1), ((a0, b1), -1, 1)):
        X = u0 if sx < 0 else u1; Z = z0 if sz < 0 else z1; h = (o[0] + U[0] * sx, o[1] + U[1] * sx, sz)
        face([f(*p, d1), f(X, p[1], e), f(p[0], Z, e)], h); face([f(X, p[1], e), f(p[0], Z, e), f(p[0], Z, d0), f(X, p[1], d0)], (U[0] * sx, U[1] * sx, sz))
    St.lv = lv
def tube(P, r, n=6, close=False, lown=0, cap=False):
    """A pipe along points. lown: sides on low (0 = leave it out there)."""
    lv = St.lv; passes = [(n, HI), (lown, LO)] if lv == BOTH and lown != n else [(n, lv)]
    m = len(P); Q = []; up0 = (0, 0, 1)
    for i in range(m):
        a = P[(i - 1) % m] if close or i else P[0]; b = P[(i + 1) % m] if close or i < m - 1 else P[-1]; t = norm(vsub(b, a)); s = cross(t, up0)
        if dot(s, s) < 0.02: s = cross(t, (0, 1, 0.01))
        s = norm(s); Q.append((s, norm(cross(s, t)))); 
    L = [0]
    for i in range(m): q = vsub(P[(i + 1) % m], P[i]); L.append(L[-1] + math.sqrt(dot(q, q)))
    for k, l in passes:
        if not k: continue
        St.lv = l
        def ring(i): s, u = Q[i]; return [tuple(P[i][q] + r * (cos(a) * s[q] + sin(a) * u[q]) for q in range(3)) for a in (2 * pi * (j + 0.5) / k for j in range(k))], [tuple(cos(a) * s[q] + sin(a) * u[q] for q in range(3)) for a in (2 * pi * (j + 0.5) / k for j in range(k))]
        R = [ring(i) for i in range(m)]
        for i in range(m if close else m - 1):
            (p, a), (q, b) = R[i], R[(i + 1) % m]
            for j in range(k):
                h = (j + 1) % k; face([p[j], p[h], q[h], q[j]], None, [(L[i], 0), (L[i], 1), (L[i + 1], 1), (L[i + 1], 0)], [a[j], a[h], b[h], b[j]])
        if cap: face(R[0][0], vsub(P[0], P[1])); face(R[-1][0], vsub(P[-1], P[-2]))
    St.lv = lv
def lathe(c, prof, n=12, a0=0.0, a1=2 * pi, tilt=None, hintout=1, uvs=None):
    """prof: [(radius, height), ...] turned round the vertical through c. tilt: function that moves points."""
    T = tilt or (lambda p: p); L = 0
    for i in range(len(prof) - 1):
        (r, z), (q, w) = prof[i], prof[i + 1]; dl = math.hypot(q - r, w - z)
        if dl < 1e-6: continue
        nr, nz = (w - z) / dl * hintout, -(q - r) / dl * hintout
        for j in range(n):
            a, b = a0 + (a1 - a0) * j / n, a0 + (a1 - a0) * (j + 1) / n
            p = lambda R, Z, t: (c[0] + R * cos(t), c[1] + R * sin(t), c[2] + Z); nn = lambda t: (nr * cos(t), nr * sin(t), nz)
            O = T((c[0], c[1], c[2])); tn = lambda v: norm(vsub(T((c[0] + v[0], c[1] + v[1], c[2] + v[2])), O))
            PP = [T(p(r, z, a)), T(p(r, z, b)), T(p(q, w, b)), T(p(q, w, a))]; NN = [tn(nn(a)), tn(nn(b)), tn(nn(b)), tn(nn(a))]; UV = [(a * 1.5, z), (b * 1.5, z), (b * 1.5, w), (a * 1.5, w)] if not uvs else [uvs(a, z), uvs(b, z), uvs(b, w), uvs(a, w)]
            if r < 1e-5: PP, NN, UV = PP[1:], NN[1:], UV[1:]
            elif q < 1e-5: PP, NN, UV = PP[:3], NN[:3], UV[:3]
            face(PP, None, UV, NN)
        L += dl
# ---- curved fronts: outlines seen from above as [x, y, nx, ny, length so far]
def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
ARM = 2.95        # how far the corner balcony runs along each street
def corner_path(k=1.0, bulge=0.78, base=0.0, arm=ARM):
    """Round the corner from the north front to the east front."""
    ns, na = max(2, round(6 * k)), max(3, round(10 * k)); L = []
    for i in range(ns): L.append((-R0 - arm + arm * i / ns, 0.0, 0.0, 1.0))
    for i in range(na + 1): a = pi / 2 * (1 - i / na); L.append((-R0 + R0 * cos(a), -R0 + R0 * sin(a), cos(a), sin(a)))
    for i in range(1, ns + 1): L.append((0.0, -R0 - arm * i / ns, 1.0, 0.0))
    s = [0.0]
    for a, b in zip(L, L[1:]): s.append(s[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    T = s[-1]; o = [base + bulge * ease(q / 2.1) * ease((T - q) / 2.1) for q in s]; return finish([(p[0] + p[2] * d, p[1] + p[3] * d) for p, d in zip(L, o)])
def finish(P):
    O = []; s = 0.0
    for i, p in enumerate(P):
        a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; tx, ty = b[0] - a[0], b[1] - a[1]; l = math.hypot(tx, ty) or 1
        if i: s += math.hypot(p[0] - P[i - 1][0], p[1] - P[i - 1][1])
        O.append((p[0], p[1], -ty / l, tx / l, s))
    return O
def belly_path(u0, u1, d, n, base=0.0): return finish([(base + d * sin(pi * i / n) ** 0.75 if 0 < i < n else base, -(u0 + (u1 - u0) * i / n)) for i in range(n + 1)])
def shift(P, d): return [(p[0] + p[2] * d, p[1] + p[3] * d, p[2], p[3], p[4]) for p in P]
def band(P, z0, z1, d0=0.0, d1=None, fz0=None, fz1=None, uv=None, flat=False):
    """A strip along an outline from height z0 to z1, d0 out at the bottom, d1 at the top."""
    d1 = d0 if d1 is None else d1; A = shift(P, d0); B = shift(P, d1)
    for i in range(len(P) - 1):
        a, b, c, e = A[i], A[i + 1], B[i + 1], B[i]; y0, y1 = (fz0(P[i]), fz0(P[i + 1])) if fz0 else (z0, z0); y2, y3 = (fz1(P[i + 1]), fz1(P[i])) if fz1 else (z1, z1); k = (d0 - d1); h = z1 - z0 or 1e-3
        n1, n2 = norm((a[2] * abs(h), a[3] * abs(h), k)), norm((b[2] * abs(h), b[3] * abs(h), k)); PP = [(a[0], a[1], y0), (b[0], b[1], y1), (c[0], c[1], y2), (e[0], e[1], y3)]
        U = uv(P[i][4], P[i + 1][4]) if uv else [(P[i][4], y0), (P[i + 1][4], y1), (P[i + 1][4], y2), (P[i][4], y3)]
        face(PP, n1, U, None if flat else [n1, n2, n2, n1])
def deck(P, z, d0, d1, up=1):
    A, B = shift(P, d0), shift(P, d1)
    for i in range(len(P) - 1): face([(A[i][0], A[i][1], z), (A[i + 1][0], A[i + 1][1], z), (B[i + 1][0], B[i + 1][1], z), (B[i][0], B[i][1], z)], (0, 0, up), [(P[i][4], 0), (P[i + 1][4], 0), (P[i + 1][4], 1), (P[i][4], 1)])
def atz(P, z, d=0.0): return [(p[0], p[1], z) for p in shift(P, d)]
def trace(f, pts, w=0.055, c=CY, s=200, d=0.062, pads='', ph=None):
    """A line of the circuit board: corners at 45 degrees, mitred, a little proud of the wall. pads: 'a' at the start, 'b' at the end."""
    k = (St.c, St.k, St.s, St.ph, St.ro, St.me, St.lv); look(c, LINE, s, random.random() if ph is None else ph, 0.4, 0); n = len(pts); L = 0.0; side = []
    for i, p in enumerate(pts):
        a = pts[max(0, i - 1)]; b = pts[min(n - 1, i + 1)]; t0 = (p[0] - a[0], p[1] - a[1]); t1 = (b[0] - p[0], b[1] - p[1]); l0, l1 = math.hypot(*t0) or 1, math.hypot(*t1) or 1; t0 = (t0[0] / l0, t0[1] / l0) if i else (t1[0] / l1, t1[1] / l1); t1 = (t1[0] / l1, t1[1] / l1) if i < n - 1 else t0
        m = (-(t0[1] + t1[1]), t0[0] + t1[0]); q = math.hypot(*m) or 1; m = (m[0] / q, m[1] / q); k2 = w / 2 / max(0.5, m[0] * -t0[1] + m[1] * t0[0]); side.append((m[0] * k2, m[1] * k2))
    for i in range(n - 1):
        p, q, a, b = pts[i], pts[i + 1], side[i], side[i + 1]; l = math.hypot(q[0] - p[0], q[1] - p[1]); face([f(p[0] - a[0], p[1] - a[1], d), f(p[0] + a[0], p[1] + a[1], d), f(q[0] + b[0], q[1] + b[1], d), f(q[0] - b[0], q[1] - b[1], d)], OUTW[f], [(L, 0), (L, 1), (L + l, 1), (L + l, 0)]); L += l
    for q, i in (('a', 0), ('b', n - 1)):
        if q in pads:
            for j in range(8):
                a, b = pi / 4 * j, pi / 4 * (j + 1); r, R = w * 0.9, w * 2.1; face([f(pts[i][0] + r * cos(a), pts[i][1] + r * sin(a), d + 0.006), f(pts[i][0] + R * cos(a), pts[i][1] + R * sin(a), d + 0.006), f(pts[i][0] + R * cos(b), pts[i][1] + R * sin(b), d + 0.006), f(pts[i][0] + r * cos(b), pts[i][1] + r * sin(b), d + 0.006)], OUTW[f], [(L * (q == 'b'), 0.5)] * 4)
    St.c, St.k, St.s, St.ph, St.ro, St.me, St.lv = k
def fan(f, u, z, r, d, ring=True):
    """A cooling fan: the blades are drawn by the shader on a disc set back into its ring."""
    look(BLACK, FAN, 120, random.random(), 0.5, 0.3); n = 12; P = [f(u + r * cos(2 * pi * i / n), z + r * sin(2 * pi * i / n), d) for i in range(n)]; face(P, OUTW[f], [(cos(2 * pi * i / n), sin(2 * pi * i / n)) for i in range(n)])
    if not ring: return
    k = 20; o = OUTW[f]; lv = St.lv
    for (r0, d0, r1, d1, c, kd, s) in ((1.0, 0, 1.0, 0.16, BLACK, PLAIN, 0), (1.0, 0.16, 1.05, 0.17, CY, LINE, 170), (1.05, 0.17, 1.17, 0.13, TRIM, PLAIN, 0), (1.17, 0.13, 1.2, -0.03, TRIM, PLAIN, 0)):
        look(c, kd, s, 0.2, 0.35, 0.7)
        for l, m in (((HI, k), (LO, 10)) if lv == BOTH else ((lv, k),)):
            St.lv = l
            for i in range(m):
                a, b = 2 * pi * i / m, 2 * pi * (i + 1) / m; p = lambda R, D, t: f(u + r * R * cos(t), z + r * R * sin(t), d + D); h = (o if r1 > 1.0 and d1 >= 0 else None); mid = vsub(f(u, z, 0), f(u + cos((a + b) / 2), z + sin((a + b) / 2), 0)); h = h or (mid if r1 <= 1.0 else tuple(-q for q in mid)); face([p(r0, d0, a), p(r0, d0, b), p(r1, d1, b), p(r1, d1, a)], h, [(a * r, 0), (b * r, 0), (b * r, 1), (a * r, 1)])
    St.lv = lv
def fill(f, u0, u1, z0, z1, holes=(), size=1.55, d=0.0, tone=(B1, B2, B3), t=0.045):
    """Panels over a wall, cut round the holes [u0, u1, z0, z1]."""
    us = sorted({u0, u1, *(q for h in holes for q in h[:2] if u0 < q < u1)}); zs = sorted({z0, z1, *(q for h in holes for q in h[2:] if z0 < q < z1)})
    def cut(a): 
        o = []
        for p, q in zip(a, a[1:]): n = max(1, math.ceil((q - p) / size - 0.2)); o += [(p + (q - p) * i / n, p + (q - p) * (i + 1) / n) for i in range(n)]
        return o
    for a, b in cut(us):
        for c, e in cut(zs):
            m, w = (a + b) / 2, (c + e) / 2
            if any(h[0] < m < h[1] and h[2] < w < h[3] for h in holes): continue
            look(random.choice(tone), PLAIN, 0, 0, random.uniform(0.28, 0.5), 0.7); j = 0.012; plate(f, a + j, b - j, c + j, e - j, d, t + random.choice((0, 0, 0.02)))
HERE = globals().get('HERE') or __file__.replace('\\', '/').rsplit('/', 1)[0]
for _f in ('tower_parts.py', 'tower_bake.py', *(('tower_scene.py',) if globals().get('SCENE') else ())): exec(compile(open(HERE + '/' + _f, encoding='utf8').read(), _f, 'exec'))
