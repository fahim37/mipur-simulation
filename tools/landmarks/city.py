"""Known places in the city: the domed mall at Karwan Bazar and what follows it. The houses themselves are map houses (tools/map/add_places.py); this is what stands round and on them.
Run inside Blender: KIT = folder of this file, OUT = path of city_model.js, then exec. Works only in the scene CITY9. lod: 0 always, 2 to the middle distance, 1 near, 3 near and only on High."""
import sys, importlib, json, os
sys.path.insert(0, KIT) if KIT not in sys.path else None
import bishwa_kit; importlib.reload(bishwa_kit); from bishwa_kit import *
bishwa_kit.SCENE = 'CITY9'; bishwa_kit.NOTE = '// Made by tools/landmarks/city.py in Blender (scene CITY9): known places in the city as boxes, quads, cylinders, rods and boards, in centimetres. Read by city_places.js. Do not edit by hand.'
F = 3.2; UP, DOWN = (0, 1, 0), (0, -1, 0)
WHITE, CREAM, DARK, STEEL, CONC = M('smooth', '#e9e8e2', .8, 0, .25), M('smooth', '#e2d3b2', 1, 0, .3), M('smooth', '#25292c', .8, .1, .2), M('metal', '#c4c9ca', .6, .5, .2), M('smooth', '#a8a399', 1.6, 0, .5)
TILEG, TILEG2, TILEW, REDF, VAULT, AQUA = M('smooth', '#a9b0b0', .7, 0, .2), M('smooth', '#8f989b', .7, 0, .25), M('smooth', '#dcdedb', .7, 0, .2), M('smooth', '#a2322a', .8, 0, .2), M('tin', '#d3cab4', .9, .1, .25), M('smooth', '#3f9fae', .18, .3, .04)
HEDGE = M('smooth', '#3c5a2a', 1.6, 0, .6)

def frame(X, Z, yaw):
    """World -> the place's own metres, as Lm.at() turns them."""
    c, s = math.cos(yaw), math.sin(yaw); return lambda x, z: ((x - X) * c - (z - Z) * s, (x - X) * s + (z - Z) * c)

def mall():
    """Origin (2231,6222), turned -.2201: x along the street to the east, +z to the street. Grey tiles in bands over eight floors, a deep entrance under a vault of steel lattice, a barrel roof with a red edge in the west, a wavy white canopy in the east; over it the tower: a tiled frame round a drum of blue glass. A glass dome over the hall."""
    q = Site('mall'); H, TH, GH = 9 * F, 22 * F, 20 * F; L = frame(2231, 6222, -.2201)
    RG = [(2179.5, 6127.7), (2181.6, 6124.2), (2184.0, 6121.2), (2188.4, 6118.3), (2198.4, 6113.9), (2199.5, 6109.2), (2207.9, 6109.1), (2225.6, 6112.2), (2232.2, 6110.3), (2242.3, 6110.6), (2251.8, 6112.8), (2258.8, 6116.6), (2281.8, 6121.2), (2293.8, 6126.0), (2303.0, 6136.2), (2301.3, 6145.1), (2309.1, 6146.6), (2307.1, 6161.8), (2307.5, 6184.4), (2305.7, 6206.8), (2298.7, 6241.7), (2244.9, 6229.0), (2246.7, 6220.0), (2217.8, 6214.4), (2215.9, 6222.7), (2209.0, 6220.9), (2168.4, 6214.4), (2169.1, 6211.5), (2156.1, 6209.0), (2163.8, 6165.3), (2168.6, 6166.0), (2174.4, 6131.7), (2178.7, 6132.2)]
    r = Round(q, [L(*p) for p in RG]); FR = [20, 24, 25]; SIDE = [17, 18, 19, 26, 27, 28]
    # bands of tiles, the ribbon windows of the house behind lie between them
    r.band(TILEG, .6, F - .35, F + 1.0, FR, [(8, 0, F, 0)]); r.ring(TILEG, .3, F - .35, .3, F + 1.0, SIDE + [21, 23], [(8, 0, F, 0)]); r.band(WHITE, .75, H - .1, H + .9, FR + SIDE)
    # blank walls of tiles, dark joints
    for i, s, w, d, y0, y1 in ((25, 30.6, 20.8, 1.1, F + 1, H + 1.2), (25, 4.6, 6.4, 1.1, F + 1, H + 1.2), (20, 50.5, 9.2, 1.1, F + 1, H - 2.6), (20, 3.4, 6.4, 1.1, F + 1, H - 2.6), (28, 9, 14, .8, 0, H + 1.2)):
        q.lod = 0; r.pier(TILEG2, i, s, w, d, y0, y1); a, b = r.spot(i, s - w / 2, 0), r.spot(i, s + w / 2, 0); A, B = r.spot(i, s - w / 2, d), r.spot(i, s + w / 2, d); q.quad(TILEG2, toward([(A[0], y1, A[2]), (B[0], y1, B[2]), (b[0], y1, b[2]), (a[0], y1, a[2])], UP)); q.quad(DARK, toward([(A[0], y0, A[2]), (B[0], y0, B[2]), (b[0], y0, b[2]), (a[0], y0, a[2])], DOWN))
        q.lod = 2
        q.lod = 0
        for k in range(1 + (y0 > 1), 9): P = [(*r.spot(i, u, d + .14, k * F + v),) for u, v in ((s - w / 2, 0), (s + w / 2, 0), (s + w / 2, 1.25), (s - w / 2, 1.25))]; q.quad(TILEW, toward(P, (r.N[i][0], 0, r.N[i][1])))  # pale band in every floor
    q.lod = 0; r.sign('mall', 25, 21.6, 39.6, 1.18, 21.4, 24.5, glow=1.5)
    for k, c in enumerate(('ban1', 'ban2', 'ban3')): r.sign(c, 20, 47.0 + 2.45 * k, 49.2 + 2.45 * k, 1.18, 11.5, 16.0, glow=1.2)
    r.sign('ban2', 25, 2.4, 6.8, 1.18, 9.5, 18.5, glow=1.2)
    # shop windows at the street
    for i, n in ((20, 8), (25, 6)):
        l = r.len(i)
        for k in range(n): r.sign('shopw', i, (k + .05) * l / n, (k + .95) * l / n, .35, .25, 2.75, glow=1.6)
    # ---- entrance between the wings: glass wall, doors, a white canopy, the name, columns
    for a in range(2):
        for b in range(2): l = r.len(22); r.sign('atr', 22, a * l / 2, (a + 1) * l / 2, .25, 4.6 + b * 10.2, 14.8 + b * 10.2, glow=1.1)
    r.sign('doors', 22, 5, 14.7, .3, .1, 3.7, glow=1.7); r.sign('doors', 22, 14.7, 24.4, .3, .1, 3.7, glow=1.7)
    q.box(WHITE, -13.6, 14.0, 4.1, 4.8, -4.6, 5.4, 'xXyYzZ'); q.floor([(-13.6, 4.8, -4.6), (14, 4.8, -4.6), (14, 4.8, 5.4), (-13.6, 4.8, 5.4)]); q.box(DARK, -8.8, 9.2, 4.8, 8.1, 4.7, 5.1, 'xXYz'); q.front('mall', -8.8, 9.2, 4.85, 8.0, 5.12, glow=1.8)
    q.cyl(WHITE, -12.4, 4.2, 0, 4.1, .38, seg=9, caps='', rep=[(4, 8.4, 0, 0)])
    for i in range(4): x = -12.4 + 8.4 * i; q.ring(x - .3, 3.9, x + .3, 4.5, 0, 4.1)
    # the vault of steel lattice over it: arches from wing to wing, the outer ones sink towards the street
    n = 10; hw = 14.6; cx = .2; A = lambda k, i: (cx - hw * math.cos(i / n * math.pi), H - 3.2 - .5 * k * k + (7.2 - .3 * k) * math.sin(i / n * math.pi), -5 + 2.9 * k)
    for k in range(5):
        q.lod = 0 if k in (0, 2, 4) else 2
        for i in range(n): q.rod(STEEL, A(k, i), A(k, i + 1), .13, 4)
    for i in range(n + 1):
        q.lod = 0 if i % 2 == 0 else 2
        for k in range(0, 4, 2 if i % 2 == 0 else 1): q.rod(STEEL, A(k, i), A(k + (2 if i % 2 == 0 else 1), i), .09, 4)
    q.lod = 1
    for k in range(4):
        for i in range(n): q.rod(STEEL, A(k, i + (k + i) % 2), A(k + 1, i + 1 - (k + i) % 2), .06, 3)
    # ---- wavy white canopy on the roof edge of the east wing
    q.lod = 0; n = 18; X = lambda i: 12.6 + 59.4 * i / n; Zf = lambda i: 7.4 + 1.5 * math.sin(i / n * 8.2 + .8); Y = lambda i: H + .5 + 1.35 * math.sin(i / n * 8.2)
    for i in range(n):
        a, b = X(i), X(i + 1); P = [(a, Y(i), Zf(i)), (b, Y(i + 1), Zf(i + 1)), (b, Y(i + 1) + .5, 1.6), (a, Y(i) + .5, 1.6)]; q.quad(WHITE, toward(P, UP)); q.floor(toward(P, UP)); q.quad(WHITE, toward([(x, y - 1.1, z) for x, y, z in P], DOWN)); q.quad(WHITE, toward([(a, Y(i) - 1.1, Zf(i)), (b, Y(i + 1) - 1.1, Zf(i + 1)), (b, Y(i + 1), Zf(i + 1)), (a, Y(i), Zf(i))], (0, 0, 1)))
        q.quad(WHITE, toward([(a, Y(i) - .6, 1.6), (b, Y(i + 1) - .6, 1.6), (b, Y(i + 1) + .5, 1.6), (a, Y(i) + .5, 1.6)], (0, 0, -1)))
    for i, s in ((0, -1), (n, 1)): q.quad(WHITE, toward([(X(i), Y(i) - 1.1, Zf(i)), (X(i), Y(i), Zf(i)), (X(i), Y(i) + .5, 1.6), (X(i), Y(i) - .6, 1.6)], (s, 0, 0)))
    # ---- barrel roof of the west wing: gable of tiles, red edge
    n = 10; x0, x1, z0, z1, yb, up = -62, -17, -26, 4.6, H + .3, 6.2; V = lambda i, d=0: (x0 + (x1 - x0) * i / n, yb + 1.2 + (up + d) * math.sin(math.pi * (.08 + .84 * i / n)) - up * math.sin(math.pi * .08))
    for i in range(n):
        (a, ya), (b, yb2) = V(i), V(i + 1); P = [(a, ya, z1 + .5), (b, yb2, z1 + .5), (b, yb2, z0 - .5), (a, ya, z0 - .5)]; q.quad(VAULT, toward(P, UP)); q.floor(toward(P, UP))
        for z, s in ((z1, 1), (z0, -1)): q.quad(TILEG, toward([(a, yb - .6, z), (b, yb - .6, z), (b, yb2 - .1, z), (a, ya - .1, z)], (0, 0, s))); q.quad(REDF, toward([(a, ya - 1.1, z + .55 * s), (b, yb2 - 1.1, z + .55 * s), (b, yb2 + .06, z + .55 * s), (a, ya + .06, z + .55 * s)], (0, 0, s))); q.quad(REDF, toward([(a, ya - 1.1, z + .55 * s), (b, yb2 - 1.1, z + .55 * s), (b, yb2 - 1.1, z), (a, ya - 1.1, z)], DOWN))
    for x, s in ((x0, -1), (x1, 1)): q.quad(TILEG, toward([(x, yb - .6, z0), (x, yb - .6, z1), (x, yb + 1.2, z1), (x, yb + 1.2, z0)], (s, 0, 0)))
    q.ring(x0, z0, x1, z1, H - .5, H + 2.4)
    # ---- glass dome over the hall
    cx, cz, R0 = 0, -52, 15.5; n = 14; pt = lambda k, a: (cx + R0 * math.cos(k * math.pi / 8) * math.cos(a / n * 2 * math.pi), H + 1.8 + 10 * math.sin(k * math.pi / 8), cz + R0 * math.cos(k * math.pi / 8) * math.sin(a / n * 2 * math.pi))
    q.cyl(WHITE, cx, cz, H, 1.9, R0 + .8, R0 + .8, n, 't')
    for a in range(n):
        for k in range(4):
            P = [pt(k, a), pt(k, a + 1), pt(k + 1, a + 1), pt(k + 1, a)] if k < 3 else [pt(3, a), pt(3, a + 1), (cx, H + 11.8, cz)]; o = (math.cos((a + .5) / n * 6.28318), .6, math.sin((a + .5) / n * 6.28318)); P = toward(P, o); q.quad(AQUA, P); q.floor(P)
            if k < 3: q.lod = 2; q.rod(WHITE, pt(k, a), pt(k + 1, a), .1, 3); q.rod(WHITE, pt(k + 1, a), pt(k + 1, a + 1), .07, 3) if k < 2 else None; q.lod = 0
        w0, w1 = pt(0, a), pt(0, a + 1); q.wall(w0[0], w0[2], w1[0], w1[2], H, H + 3)
    # ---- tower: frame of tiles, open in the middle where the drum of glass stands
    T0, T1 = 74.2, 66.2
    for x0, x1, z1 in ((29.4, 42.6, -3.6), (67.6, 70.4, -4.2)): q.box(TILEG, x0, x1, H, T1, -31.6, z1, 'xXzZ'); q.ring(x0, -31.6, x1, z1, H, T1)
    q.box(TILEG, 29.4, 70.4, T1, T0, -31.6, -3.6, 'xXyYzZ'); q.floor([(29.4, T0, -31.6), (70.4, T0, -31.6), (70.4, T0, -3.6), (29.4, T0, -3.6)]); q.box(DARK, 42.6, 67.6, T1 - 3.4, T1, -7.6, -7.0, 'Z')
    q.lod = 2
    q.box(TILEW, 29.27, 42.73, H + 3.2, H + 4.5, -31.73, -3.47, 'xZ', rep=[(7, 0, 6.4, 0)]); q.box(TILEW, 67.47, 70.53, H + 3.2, H + 4.5, -31.73, -4.07, 'XZ', rep=[(7, 0, 6.4, 0)])  # pale bands
    q.lod = 0; q.cyl(WHITE, 56.8, -11.1, GH - .2, .9, 13.4, 13.4, 18, 't'); q.cyl(WHITE, 56.8, -11.1, H - .4, 1.0, 13.5, 13.5, 18, '')
    # masts on the frame
    q.rod(STEEL, (33, T0, -8), (33, T0 + 9, -8), .14, 4); q.box(CONC, 47, 60, T0, T0 + 2.6, -26, -16, 'xXYzZ'); q.ring(47, -26, 60, -16, T0, T0 + 2.6)
    # forecourt: low hedges between the drive and the wings, steel bollards
    for x0, x1 in ((-58, -36), (-32, -17), (18, 40), (44, 66)): q.box(CONC, x0, x1, 0, .45, 9.0, 10.6, 'xXYzZ'); q.box(HEDGE, x0 + .2, x1 - .2, .45, 1.0, 9.2, 10.4, 'xXYzZ'); q.ring(x0, 9, x1, 10.6, 0, 1.0)

# ------------------------------------------------------------------ parliament
CONCP, MARB, REVEAL, BLACK = M('smooth', '#9b978b', 1.3, 0, .45), M('smooth', '#d9d5c8', .8, 0, .2), M('smooth', '#6f6b61', 1.3, 0, .4), M('smooth', '#16181a', 1, 0, .1)
BRICKR, PAVER, STEP, GLAZE = M('brick', '#a4b4ac', 1, 0, .3), M('brick', '#c4c2ba', 1, 0, .35), M('smooth', '#87584a', 1.4, 0, .45), M('smooth', '#cfe2ea', .3, .1, .05)

class Face:
    """A wall frame: p(x, y, d): x to the right as one looks at the wall, d metres outside. a = way it looks (0 = +z), (cx, cz) = middle of its foot."""
    def __init__(f, q, cx, cz, a): f.q, f.cx, f.cz, f.a = q, cx, cz, a
    def p(f, x, y, d=0): return (f.cx + math.sin(f.a) * d + math.cos(f.a) * x, y, f.cz + math.cos(f.a) * d - math.sin(f.a) * x)
    def poly(f, mat, P, d): f.q.quad(mat, [f.p(x, y, d) for x, y in P])
    def conc(f, x0, x1, y0, y1, d=0, solid=True, cell='pcon'):
        """Concrete cast in lifts of 1.52 m with a line of marble between them (cell pcon = 12.2 x 12.2 m)."""
        T = 12.2; n = max(1, math.ceil((x1 - x0) / T - .02)); w = (x1 - x0) / n; ys = [y0]
        while ys[-1] < y1 - .01: ys.append(min(y1, (math.floor(ys[-1] / T + 1e-6) + 1) * T))
        for i in range(n):
            for a, b in zip(ys, ys[1:]): v = a / T - math.floor(a / T + 1e-6); f.q.sign(cell, [f.p(x0 + i * w, a, d), f.p(x0 + i * w + w, a, d), f.p(x0 + i * w + w, b, d), f.p(x0 + i * w, b, d)], glow=0, uv=(0, v, w / T, v + (b - a) / T))
        if solid: a, b = f.p(x0, 0, d), f.p(x1, 0, d); f.q.wall(a[0], a[2], b[0], b[2], y0, y1)
    def cut(f, P, s=.7):
        """Opening in a thick wall: the lit side of the cut first, the dark behind it moved to the left and up."""
        cx, cy = sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P); f.poly(REVEAL, P, .07); k = .9; f.poly(BLACK, [(cx + (x - cx) * k - s * .4, cy + (y - cy) * k + s * .3) for x, y in P], .13)
    def disc(f, x, y, r, n=18): f.cut([(x + math.cos(i / n * 2 * math.pi) * r, y + math.sin(i / n * 2 * math.pi) * r) for i in range(n)])
    def tri(f, x, y0, y1, w): f.cut([(x - w, y0), (x + w, y0), (x, y1)], .5)
    def slot(f, x0, x1, y0, y1): f.cut([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], .5)

def drum(q, cx, cz, r, y0, y1, n, a0=0., a1=2 * math.pi, roof=None, solid=True):
    """Round wall of cast concrete from angle a0 to a1 (0 = +z, turning to +x)."""
    s = 2 * r * math.sin((a1 - a0) / n / 2); d = r * math.cos((a1 - a0) / n / 2)
    for i in range(n): Face(q, cx + math.sin(a0 + (a1 - a0) * (i + .5) / n) * d, cz + math.cos(a0 + (a1 - a0) * (i + .5) / n) * d, a0 + (a1 - a0) * (i + .5) / n).conc(-s / 2, s / 2, y0, y1, 0, solid)
    if roof is not None: disc_roof(q, CONCP, [(cx + math.sin(a0 + (a1 - a0) * i / n) * r, cz + math.cos(a0 + (a1 - a0) * i / n) * r) for i in range(n + 1)], roof)

def disc_roof(q, mat, R, y, walk=True, mid=None):
    c = mid or (sum(p[0] for p in R) / len(R), sum(p[1] for p in R) / len(R))
    for a, b in zip(R, R[1:]):
        P = toward([(c[0], y, c[1]), (a[0], y, a[1]), (b[0], y, b[1])], (0, 1, 0)); q.quad(mat, P)
        if walk: q.floor(P)

def flat(q, mat, x0, x1, z0, z1, y, walk=True):
    P = [(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)]; q.quad(mat, P)
    if walk: q.floor(P)

def area(q, mat, R, y, walk=True, down=False):
    """A flat piece with any outline [(x, z)], cut into triangles; y a height or a function of (x, z)."""
    from mathutils.geometry import tessellate_polygon; h = y if callable(y) else (lambda x, z: y)
    for t in tessellate_polygon([[Vector((a, b, 0)) for a, b in R]]):
        P = toward([(R[i][0], h(*R[i]), R[i][1]) for i in t], DOWN if down else UP)
        if mat: q.quad(mat, P)
        if walk and not down: q.floor(P)

def novo():
    """Planetarium at Bijoy Sarani. Origin (1891.8,4784.25) between the two round towers, +z to the street (north). A dome of blue glass triangles, two white colonnades that open to the street and rise to a point, tiled halls behind, round towers with a slanting wheel."""
    q = Site('novo'); L = frame(1891.8, 4784.25, math.pi + .0603); H, R0, TOP = 11.0, 20.0, 19.0
    # ---- halls: tiles with a band of blue glass
    HALL = [(1851.8, 4759.2), (1852.4, 4781.5), (1853.4, 4791), (1854.4, 4812.5), (1859.5, 4816.1), (1876.2, 4814.6), (1911.2, 4813.3), (1928.1, 4812.2), (1932.7, 4808.5), (1931.4, 4786.8), (1930.8, 4777), (1930, 4754.9)]
    BACK = [(1876.2, 4814.6), (1860.7, 4831.5), (1871.1, 4840.3), (1919.5, 4837.8), (1928.4, 4828.7), (1911.2, 4813.3)]
    P = [L(*p) for p in HALL]; W, E = P[0], P[-1]  # the two points at the street (W is the western one: +x)
    iw, ie = L(1872.5, 4776.7), L(1912.2, 4774.3); up = lambda x, z: H + 4.2 * max(0, min(1, (z - 3.5) / (W[1] - 3.5)))
    def tiles(a, b, y1, cell='novo'):
        n = max(1, round(math.dist(a, b) / 18)); at = lambda t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t); w = min(1, math.dist(a, b) / n / 18)
        for i in range(n): c, d = at(i / n), at((i + 1) / n); q.sign(cell, [(c[0], 0, c[1]), (d[0], 0, d[1]), (d[0], up(*d) if y1 is None else y1, d[1]), (c[0], up(*c) if y1 is None else y1, c[1])], glow=.6, uv=(0, 0, w, 1))
        q.wall(*a, *b, 0, y1 or H)
    n = len(P)
    for i in range(n - 1): tiles(P[i], P[i + 1], None)
    B2 = [L(*p) for p in BACK]
    for i in range(len(B2) - 1): tiles(B2[i], B2[i + 1], 9.0)
    r = Round(q, B2); r.band(WHITE, .25, 8.7, 9.5, range(5)); area(q, CONC, B2, 9.0)
    body = [iw, *P[1:-1], ie]; area(q, CONC, body, H); rb = Round(q, P); rb.ring(WHITE, .25, H - .4, .25, H + .7, range(1, n - 2)); rb.ring(WHITE, .25, H + .7, -.3, H + .7, range(1, n - 2), look=UP); rb.ring(WHITE, -.3, H, -.3, H + .7, range(1, n - 2), look=None)
    # ---- colonnades: a slab that rises to the point, a high beam on pairs of columns, cross beams under it
    for tip, inner, out in ((W, iw, P[1]), (E, ie, P[-2])):
        s = 1 if tip is W else -1; T = [tip, out, inner]; area(q, None, T, up); hu = lambda p, d=0: (p[0], up(*p) + d, p[1])
        q.sign('louv', toward([hu(inner, .02), hu(out, .02), hu(tip, .02), hu(tip, .02)], UP), glow=0); area(q, TILEG, T, lambda x, z: up(x, z) - .5, down=True)
        at = lambda t, d=0: (inner[0] + (tip[0] - inner[0]) * t - s * d * .75, inner[1] + (tip[1] - inner[1]) * t + d * .66)
        for d, side in ((.35, 1), (-.75, -1)):
            a, b = at(0, d), at(1.0, d); q.quad(WHITE, toward([(a[0], up(*a) - 1.9, a[1]), (b[0], up(*b) - 1.9, b[1]), (b[0], up(*b) + .5, b[1]), (a[0], up(*a) + .5, a[1])], (-s * side, 0, side)))
        a, b, c, d = at(0, .35), at(1, .35), at(1, -.75), at(0, -.75); q.quad(WHITE, toward([hu(a, .5), hu(b, .5), hu(c, .5), hu(d, .5)], UP)); q.quad(WHITE, toward([hu(a, -1.9), hu(b, -1.9), hu(c, -1.9), hu(d, -1.9)], DOWN)); q.quad(WHITE, toward([(b[0], 0, b[1]), (c[0], 0, c[1]), hu(c, .5), hu(b, .5)], (0, 0, 1))); q.quad(WHITE, toward([(tip[0], 0, tip[1]), (b[0], 0, b[1]), hu(b, .5), hu(tip, .5)], (0, 0, 1)))
        for k in range(7):
            x, z = at((k + .35) / 7.2, -.2); h = up(x, z) - 1.8
            for e in (-.62, .62): u, v = x + e * .66 * s, z + e * .75; q.cyl(WHITE, u, v, 0, h, .42, .42, 6, '')
            q.ring(x - .8, z - .8, x + .8, z + .8, 0, h)
            if k: X = tip[0] + (out[0] - tip[0]) * (1 - (z - out[1]) / (tip[1] - out[1])); q.box(WHITE, min(x, X), max(x, X), h - .1, h + 1.2, z - .2, z + .2, 'zZy')
        q.lod = 2
        for k in range(3):  # little pyramids of glass on the roof beside the colonnade
            c = (inner[0] + (out[0] - inner[0]) * (.2 + .3 * k), min(inner[1], out[1]) - 1 - 2.4 * k); Q = [(c[0] - 2.6, c[1] - 2.6), (c[0] + 2.6, c[1] - 2.6), (c[0] + 2.6, c[1] + 2.6), (c[0] - 2.6, c[1] + 2.6)]
            for i in range(4): a, b = Q[i], Q[(i + 1) % 4]; q.quad(CREAM, toward([(a[0], H, a[1]), (b[0], H, b[1]), (c[0], H + 2.4, c[1])], ((a[0] + b[0]) / 2 - c[0], 1, (a[1] + b[1]) / 2 - c[1])))
        q.lod = 0
    # ---- round towers with the slanting wheel
    for x, s in ((39.0, 1), (-39.0, -1)):
        m = 14; rr = 4.7; top = lambda a, k=1, d=0: (x + math.cos(a) * rr * k, 14.6 + d - 1.9 * math.sin(a) * k + s * math.cos(a) * -.9 * k, math.sin(a) * rr * k); A = [i / m * 2 * math.pi for i in range(m + 1)]
        for i in range(m):
            a, b = A[i], A[i + 1]; o = (math.cos((a + b) / 2), 0, math.sin((a + b) / 2)); p0, p1 = top(a), top(b); q.quad(TILEG, toward([(p0[0], 0, p0[2]), (p1[0], 0, p1[2]), p1, p0], o)); q.quad(WHITE, toward([top(a, 1.1, -.5), top(b, 1.1, -.5), top(b, 1.1, .5), top(a, 1.1, .5)], o)); q.quad(WHITE, toward([top(a, 1.1, .5), top(b, 1.1, .5), top(b, .8, .5), top(a, .8, .5)], UP)); q.quad(WHITE, toward([top(a, 1.1, -.5), top(b, 1.1, -.5), top(b, .95, -.5), top(a, .95, -.5)], DOWN)); q.wall(p0[0], p0[2], p1[0], p1[2], 0, 16.5)
            P3 = toward([top(a, .82, .2), top(b, .82, .2), top(0, 0, .2)], UP); q.quad(DARK, P3); q.floor(toward([top(a, 1.1, .5), top(b, 1.1, .5), top(0, 0, .5)], UP))
        for i in range(10):
            a = i / 10 * 2 * math.pi; c, d = math.cos(a + 1.57) * .16, math.sin(a + 1.57) * .16; p0, p1 = top(a, .2, .45), top(a, .84, .45); q.quad(WHITE, toward([(p0[0] - c, p0[1], p0[2] - d), (p1[0] - c, p1[1], p1[2] - d), (p1[0] + c, p1[1], p1[2] + d), (p0[0] + c, p0[1], p0[2] + d)], UP))
        q.cyl(WHITE, x, 0, 14.4, .9, 1.0, .9, 8)
    # ---- the dome
    n, K = 28, 6; pt = lambda k, i, d=0: ((R0 + d) * math.cos(k / K * math.pi / 2) * math.cos(i / n * 2 * math.pi), 1.2 + (TOP + d) * math.sin(k / K * math.pi / 2), (R0 + d) * math.cos(k / K * math.pi / 2) * math.sin(i / n * 2 * math.pi))
    for i in range(n):
        front = 0 < i % n < n // 2; o = (math.cos((i + .5) / n * 6.28318), .5, math.sin((i + .5) / n * 6.28318))
        for k in range(0 if front or i in (0, n // 2) else 1, K):
            P = [pt(k, i + 1), pt(k, i), pt(k + 1, i), pt(k + 1, i + 1)]; P = P if toward(P, o) is P else [P[1], P[0], P[3], P[2]]; q.sign('geo', P, glow=.7, uv=(0, (k % 2) * .5, .25, .5 + (k % 2) * .5))
            if k > 1: q.floor(P if k < K - 1 else P[:3])
        a, b = pt(0, i), pt(0, i + 1); q.wall(a[0], a[2], b[0], b[2], 0, 11)
        if front: a2, b2 = pt(0, i, .5), pt(0, i + 1, .5); q.quad(WHITE, toward([(a2[0], 0, a2[2]), (b2[0], 0, b2[2]), (b2[0], 1.5, b2[2]), (a2[0], 1.5, a2[2])], o)); q.quad(WHITE, toward([(a2[0], 1.5, a2[2]), (b2[0], 1.5, b2[2]), (b[0], 1.5, b[2]), (a[0], 1.5, a[2])], UP))
    q.sign('doors', [(-6, .6, 20.4), (6, .6, 20.4), (6, 3.9, 20.0), (-6, 3.9, 20.0)], glow=1.5); q.box(WHITE, -7, 7, 3.9, 4.5, 15.5, 23.5, 'xXyYZ')
    for x in (-6.2, 6.2): q.cyl(WHITE, x, 22.8, 0, 3.9, .3, .3, 7, '')
    # ---- fan of steps before it, from colonnade to colonnade
    m = 9; an = lambda i: math.radians(90 - 42 + 84 * i / m); pp = lambda i, R, y: (math.cos(an(i)) * R, y, math.sin(an(i)) * R)
    for i in range(m):
        o = (math.cos(an(i + .5)), 0, math.sin(an(i + .5))); P = toward([pp(i, 20.3, .6), pp(i + 1, 20.3, .6), pp(i + 1, 29, .6), pp(i, 29, .6)], UP); q.quad(PAVER, P); q.floor(P); q.floor(toward([pp(i, 29, .6), pp(i + 1, 29, .6), pp(i + 1, 31, 0), pp(i, 31, 0)], UP))
        for k in range(4):
            R1, y = 29 + .5 * k, .6 - .15 * k; q.lod = 0 if k == 0 else 2; q.quad(WHITE, toward([pp(i, R1, y - .15), pp(i + 1, R1, y - .15), pp(i + 1, R1, y), pp(i, R1, y)], o))
            if k: q.quad(PAVER, toward([pp(i, R1 - .5, y), pp(i + 1, R1 - .5, y), pp(i + 1, R1, y), pp(i, R1, y)], UP))
        q.lod = 0
    # name wall at the street, flag
    q.box(BRICKR, -7, 7, 0, 1.9, 66.2, 66.9); q.front('tara', -6.6, 6.6, .3, 1.75, 66.93, glow=1.4); q.ring(-7, 66.2, 7, 66.9, 0, 1.9); q.cyl(STEEL, 12, 44, 0, 14, .09, .05, 5, '')

PINK, PINK2, TERRA = M('smooth', '#e2c8b8', 1, 0, .25), M('smooth', '#d2b2a0', 1.1, 0, .3), M('smooth', '#a8675a', 1.2, 0, .35)
def hotel():
    """Hotel at the fountain of Karwan Bazar: a slab of eight floors, all rooms behind deep loggias, over a base of two floors with arches round a court of water; a pavilion with pointed arches in it. Origin (2636.5,6374.7), +z to the lake (south)."""
    q = Site('hotel'); L = frame(2636.5, 6374.7, .3641); H = 8 * F; X, Z = 54.9, 10.65; n = 26; w = 2 * X / n
    BASE = [(2565.5, 6342.1), (2581.4, 6384.3), (2589.0, 6404.2), (2691.6, 6365.1), (2704.1, 6360.8), (2681.0, 6299.9), (2621.6, 6322.3), (2634.3, 6355.9), (2602.7, 6367.8), (2589.5, 6333.1)]
    b = Round(q, [L(*p) for p in BASE]); b.band(PINK, .5, 4.3, 7.5, [0, 3, 4, 5, 6, 7, 8, 9]); b.band(PINK, .5, 4.3, 7.0, [1, 2])
    for i in (0, 4, 5, 6, 7, 8, 9):  # arches of the ground floor
        l = b.len(i); m = max(1, round(l / 4.2)); q.lod = 0
        for k in range(m): b.sign('arch', i, k * l / m, (k + 1) * l / m, .3, .05, 4.35, glow=1.4)
    # loggias
    for s in (-1, 1):
        z0, z1 = sorted((s * Z, s * (Z + 1.5))); o = 'Z' if s > 0 else 'z'; q.lod = 0
        q.box(PINK, -X, X, 2 * F + .9, 2 * F + 1.8, z0, z1, o + 'yYxX', [(6, 0, F, 0)]); q.box(PINK, -X - .3, X + .3, H - .5, H + 1.6, z0 - (s < 0) * .3, z1 + (s > 0) * .3, o + 'yYxX')
        q.box(PINK2, -X, -X + .32, 2 * F + .9, H - .4, z0 + (s < 0) * .12, z1 - (s > 0) * .12, o + 'xX', [(n + 1, (2 * X - .32) / n, 0, 0)])
        for a in (6, 16): q.box(PINK2, -X + a * w, -X + (a + 2) * w, 2 * F + 1, H - .4, z0 + (s < 0) * .55, z1 - (s > 0) * .55, o)  # closed fields between the rooms
    # ends: blank wall with the shaft of the stairs, name at the top
    for s in (-1, 1):
        x0, x1 = sorted((s * X, s * (X + .5))); o = 'X' if s > 0 else 'x'; q.box(PINK, x0, x1, 2 * F, H + 1.6, -Z - 1.5, Z + 1.5, o + 'zZY'); x0, x1 = sorted((s * X, s * (X + 1.9))); q.box(PINK, x0, x1, 0, H + 3.2, -3.4, 3.4, 'xXzZY'); q.ring(x0, -3.4, x1, 3.4, 0, H + 3.2)
        x = s * (X + 1.94); q.sign('neel', [(x, H - 1.6, -3.2 * s * -1), (x, H - 1.6, 3.2 * s * -1), (x, H - .5, 3.2 * s * -1), (x, H - .5, -3.2 * s * -1)], glow=1.8)
        for z in (-1.2, 1.2): xx = s * (X + 1.93); q.quad(PINK2, toward([(xx, 1, z - .35), (xx, 1, z + .35), (xx, H - 2.4, z + .35), (xx, H - 2.4, z - .35)], (s, 0, 0)))
    q.back('neel', -31, -13, H + 1.7, H + 4.6, -Z - 1.45, glow=1.9); q.box(STEEL, -31, -13, H + 1.6, H + 1.7, -Z - 1.45, -Z - 1.2, 'zZY')
    # roof: machine house, screen, dishes, landing place
    q.box(PINK, -9, 30, H, H + 4.6, -5, 6, 'xXzZY'); q.ring(-9, -5, 30, 6, H, H + 4.6); q.floor([(-9, H + 4.6, -5), (30, H + 4.6, -5), (30, H + 4.6, 6), (-9, H + 4.6, 6)]); q.lod = 2
    q.box(CREAM, -4, -3.7, H + 1.2, H + 5.6, -5.9, -5.6, 'xXz', [(16, 1.7, 0, 0)]); q.box(CREAM, -4.4, 22.4, H + 5.2, H + 5.7, -6, -5.5, 'zYZy'); q.lod = 0
    for x, z, R in ((-13.5, 1, 2.4), (-18.5, -3, 1.9), (35, 0, 2.0)): q.cyl(STEEL, x, z, H, 2.2, .16, .16, 5, ''); q.cyl(DARK, x, z, H + 2, 1.0, .3, R, 10, 't')
    q.sign('heli', [(-49, H + 1.02, 7.5), (-34, H + 1.02, 7.5), (-34, H + 1.02, -7.5), (-49, H + 1.02, -7.5)], glow=.3)
    # garden on the lake side: pool with a pale rim, umbrellas; the low garden wall towards the avenue and the fountain
    for c, w2, d2 in ((-13.5, 6.5, 14), (1, 6, 7)): [q.box(WHITE, *b, 'xXzZY') for b in ((c - w2 - .9, c - w2, 0, .14, 33.1, 34.9 + d2), (c + w2, c + w2 + .9, 0, .14, 33.1, 34.9 + d2), (c - w2, c + w2, 0, .14, 33.1, 34), (c - w2, c + w2, 0, .14, 34 + d2, 34.9 + d2))]; None
    q.lod = 2; q.cyl(CREAM, -22, 31, 2.1, .8, 1.7, .05, 8, '', rep=[(6, 6, 0, 0)]); q.cyl(STEEL, -22, 31, 0, 2.2, .04, .04, 4, '', rep=[(6, 6, 0, 0)]); q.lod = 0
    def garden(a, b, h=1.7, t=.25):
        d = math.dist(a, b); nx, nz = (b[1] - a[1]) / d * t / 2, -(b[0] - a[0]) / d * t / 2
        for s in (1, -1): q.quad(PINK2, toward([(a[0] + s * nx, 0, a[1] + s * nz), (b[0] + s * nx, 0, b[1] + s * nz), (b[0] + s * nx, h, b[1] + s * nz), (a[0] + s * nx, h, a[1] + s * nz)], (s * nx, 0, s * nz)))
        q.quad(PINK, toward([(a[0] + nx * 1.4, h, a[1] + nz * 1.4), (b[0] + nx * 1.4, h, b[1] + nz * 1.4), (b[0] - nx * 1.4, h, b[1] - nz * 1.4), (a[0] - nx * 1.4, h, a[1] - nz * 1.4)], UP)); q.wall(*a, *b, 0, h)
        for e in (a, b): q.box(PINK, e[0] - .35, e[0] + .35, 0, h + .5, e[1] - .35, e[1] + .35, 'xXzZY')
    for a, b in (((2538.5, 6344), (2558.5, 6399)), ((2549.5, 6315), (2552, 6322)), ((2552, 6311), (2624.5, 6288))): garden(L(*a), L(*b))
    # pavilion in the water court, steps to it, porch towards the avenue
    p = [L(*v) for v in ((2602.2, 6343.5), (2607.4, 6357.3), (2621.0, 6352.2), (2615.8, 6338.4))]; r = Round(q, p); r.band(PINK, .7, 3.7, 5.2); r.band(TERRA, 1.0, 5.2, 5.45)
    for i in range(4):
        l = r.len(i)
        for k in range(4): r.sign('arch', i, k * l / 4, (k + 1) * l / 4, .25, .05, 3.75, glow=1.8)
    c = (sum(v[0] for v in p) / 4, sum(v[1] for v in p) / 4)
    for i in range(4): a, e = r.off(i, .9), r.off(i + 1, .9); P = toward([(a[0], 5.45, a[1]), (e[0], 5.45, e[1]), (c[0], 7.6, c[1])], UP); q.quad(TERRA, P); q.floor(P)

def agar():
    """Tower of the computer market at Agargaon station: pale concrete, on every side a deep dark field of glass between slim piers under pointed arches; beside it the market block with its board. Origin (1101.3,3178), turned .2662; +z south."""
    q = Site('agar'); X, Z, H = 16.0, 15.65, 20 * F
    for s, a, b, ax in ((1, X, Z, 'z'), (-1, X, Z, 'z'), (1, Z, X, 'x'), (-1, Z, X, 'x')):  # sides: z = +-Z over x, then x = +-X over z
        P = (lambda u, y, d=0: (u, y, s * (b + d))) if ax == 'z' else (lambda u, y, d=0: (s * (b + d), y, u)); o = (0, 0, s) if ax == 'z' else (s, 0, 0); w = 6.4
        for e in (-1, 1):  # solid corners with one small window in every floor
            u0, u1 = sorted((e * (a + .9), e * (a - w))); q.lod = 0; c = [P(u0, F, .9), P(u1, F, .9), P(u1, 3 * F, .9), P(u0, 3 * F, .9)]; c = c if toward(c, o) is c else [c[1], c[0], c[3], c[2]]; q.sign('idbw', c, glow=.5, rep=[(9, 0, 2 * F, 0)])
            q.quad(CONC2, toward([P(e * (a - w), F, .9), P(e * (a - w), F, 0), P(e * (a - w), 19 * F, 0), P(e * (a - w), 19 * F, .9)], (-e, 0, 0) if ax == 'z' else (0, 0, -e)))
        g = 2 * (a - w)
        for k in range(1, 5): u = -g / 2 + k * g / 5; q.lod = 0; q.quad(CONC2, toward([P(u - .35, F, .7), P(u + .35, F, .7), P(u + .35, 17.6 * F, .7), P(u - .35, 17.6 * F, .7)], o)); q.lod = 2; [q.quad(CONC2, toward([P(u + t, F, .7), P(u + t, F, 0), P(u + t, 17.6 * F, 0), P(u + t, 17.6 * F, .7)], (t, 0, 0) if ax == 'z' else (0, 0, t))) for t in (-.35, .35)]
        q.lod = 0; c = [P(-g / 2, 17 * F, .75), P(g / 2, 17 * F, .75), P(g / 2, 19 * F, .75), P(-g / 2, 19 * F, .75)]; c = c if toward(c, o) is c else [c[1], c[0], c[3], c[2]]; q.sign('idba', c, glow=.4)
        c = [P(-6.5, 19.35 * F, 1.0), P(6.5, 19.35 * F, 1.0), P(6.5, 20.05 * F, 1.0), P(-6.5, 20.05 * F, 1.0)]; c = c if toward(c, o) is c else [c[1], c[0], c[3], c[2]]; q.sign('tott', c, glow=1.7)
    q.box(CONC2, -X - .95, X + .95, 19 * F, H + 1.6, -Z - .95, Z + .95, 'xXzZy'); q.box(CONC2, -X - .95, X + .95, H + 1.6, H + 1.7, -Z - .95, -Z, 'Yz'); q.box(CONC2, -X - .95, X + .95, H + 1.6, H + 1.7, Z, Z + .95, 'YZ'); q.box(CONC2, -X - .95, X + .95, F - .5, F + .1, -Z - .95, Z + .95, 'xXzZy')
    q.box(CONC2, -7, 6, H, H + 4.4, -6, 6, 'xXzZY'); q.floor([(-7, H + 4.4, -6), (6, H + 4.4, -6), (6, H + 4.4, 6), (-7, H + 4.4, 6)]); q.ring(-7, -6, 6, 6, H, H + 4.4); q.cyl(WHITE, 0, 0, H + 4.4, 1.6, .5, .5, 6, ''); q.cyl(WHITE, 0, 0, H + 6, 1.7, 1.9, 1.2, 9)
    # the market: name along the street, a band over the shops, wide steps under a barrel porch
    L = frame(1101.3, 3178, .2662); R = [(1051.5, 3101.4), (1061.3, 3098.8), (1080.0, 3094.5), (1082.6, 3094.3), (1085.5, 3105.2), (1098.2, 3101.8), (1113.1, 3157.6), (1069.7, 3169.1)]; r = Round(q, [L(*p) for p in R]); r.band(CONC2, .7, F - .2, F + .9, [4, 5, 7]); r.band(CONC2, .7, 4 * F - .6, 4 * F + 1.2)
    for k in range(3): r.sign('chip', 5, 3 + k * 18, 19 + k * 18, .85, 4 * F - 2.2 + .9, 4 * F + 1.0, glow=1.7) if k == 1 else None
    for k in range(9): r.sign('shopw', 5, k * 6.4 + .3, k * 6.4 + 6.2, .3, .2, 2.9, glow=1.6)
    r.pier(CONC2, 5, 28.8, 14, 4.5, 3.6, 4.6)
    for s in (22.4, 35.2): a = r.spot(5, s, 4.1); q.cyl(CONC2, a[0], a[2], 0, 3.7, .4, .4, 7, '')

CONC2, BRICKD = M('smooth', '#c9c4b6', 1.2, 0, .4), M('brick', '#8f948c', 1.1, 0, .4)
def conf():
    """Conference centre on Rokeya Sarani: one huge flat roof of steel on slim columns, over a hall of glass and brown brick; a round hall comes up through it. Origin (1291.1,4178.8), turned .085; the front looks north."""
    q = Site('conf'); X, Z = 60.0, 69.0; y = lambda z: 15.2 + 3.6 * max(0, (-z - 10) / (Z - 10)); T = 1.3; hx, hz0, hz1 = 47.0, -50.0, 56.0
    RO = [(-Z, -10), (-10, Z)]
    for z0, z1 in RO:
        for a, b in ((-X, 0), (0, X)): P = [(a, y(z0) + T, z0), (a, y(z1) + T, z1), (b, y(z1) + T, z1), (b, y(z0) + T, z0)]; q.quad(ROOFM, toward(P, UP)); q.floor(P); q.quad(DARK2, toward([(p[0], p[1] - T, p[2]) for p in P], DOWN))
        for s in (-1, 1): q.quad(WHITE, toward([(s * X, y(z0), z0), (s * X, y(z1), z1), (s * X, y(z1) + T, z1), (s * X, y(z0) + T, z0)], (s, 0, 0)))
    for z, s in ((-Z, -1), (Z, 1)): q.quad(WHITE, toward([(-X, y(z), z), (X, y(z), z), (X, y(z) + T, z), (-X, y(z) + T, z)], (0, 0, s)))
    # raised seams of the roof, light shafts
    q.lod = 2
    for k in range(1, 8): x = -X + k * 15; q.quad(STEEL, [(x - .2, y(-Z) + T + .12, -Z), (x - .2, y(-10) + T + .12, -10), (x + .2, y(-10) + T + .12, -10), (x + .2, y(-Z) + T + .12, -Z)]); q.quad(STEEL, [(x - .2, 16.62, -10), (x - .2, 16.62, Z), (x + .2, 16.62, Z), (x + .2, 16.62, -10)])
    q.lod = 0; q.box(WHITE, -41, -35, 16.5, 18, -26, -20, 'xXzZY', [(5, 1.2, 0, 15.5)])
    # the hall
    wall = lambda a, b, n: [q.sign('conf', [(a[0] + (b[0] - a[0]) * i / n, 0, a[1] + (b[1] - a[1]) * i / n), (a[0] + (b[0] - a[0]) * (i + 1) / n, 0, a[1] + (b[1] - a[1]) * (i + 1) / n), (a[0] + (b[0] - a[0]) * (i + 1) / n, y(a[1] + (b[1] - a[1]) * (i + 1) / n), a[1] + (b[1] - a[1]) * (i + 1) / n), (a[0] + (b[0] - a[0]) * i / n, y(a[1] + (b[1] - a[1]) * i / n), a[1] + (b[1] - a[1]) * i / n)], glow=1.0) for i in range(n)]
    wall((hx, hz0), (-hx, hz0), 3); wall((-hx, hz0), (-hx, hz1), 3); wall((-hx, hz1), (hx, hz1), 3); wall((hx, hz1), (hx, hz0), 3); q.ring(-hx, hz0, hx, hz1, 0, 15.2)
    for z, s in ((-Z, -1),):  # steel edge over the front with a lattice under it
        for k in range(8): x0, x1 = -X + 15 * k, -X + 15 * (k + 1); q.lod = 2; q.rod(STEEL, (x0, 14.2 + 3.2, z + 1), (x1, 17.4, z + 1), .14, 4); q.rod(STEEL, (x0, 17.4, z + 1), ((x0 + x1) / 2, 18.8, z + 1), .1, 3); q.rod(STEEL, ((x0 + x1) / 2, 18.8, z + 1), (x1, 17.4, z + 1), .1, 3)
    q.lod = 0  # columns with four arms, as trees
    C = [(-52.5 + 15 * k, -Z + 7) for k in range(8)] + [(s * 53.5, z) for s in (-1, 1) for z in (-44, -26, -8, 10, 28, 46, 62)]
    for x, z in C:
        h = y(z); q.cyl(STEEL, x, z, 0, h - 5, .38, .32, 7, ''); q.ring(x - .35, z - .35, x + .35, z + .35, 0, h)
        for a, b in ((4, 0), (-4, 0), (0, 4), (0, -4)): q.lod = 0 if a else 2; q.rod(STEEL, (x, h - 5, z), (x + a, y(z + b), z + b), .15, 4)
    q.lod = 0  # the round hall, the sunk court beside it
    cx, cz, R, n = 17.0, -15.0, 25.0, 24
    for i in range(n):
        a, b = i / n * 6.28318, (i + 1) / n * 6.28318; p = lambda t, r, h: (cx + math.cos(t) * r, h, cz + math.sin(t) * r); o = (math.cos((a + b) / 2), 0, math.sin((a + b) / 2)); q.quad(WHITE, toward([p(a, R, 16), p(b, R, 16), p(b, R, 20.2), p(a, R, 20.2)], o)); q.wall(*p(a, R, 0)[::2], *p(b, R, 0)[::2], 14, 20.2)
        for r0, h0, r1, h1 in ((R, 20.2, R * .55, 22.4), (R * .55, 22.4, 0, 23.4)): P = toward([p(a, r0, h0), p(b, r0, h0), p(b, r1, h1), p(a, r1, h1)] if r1 else [p(a, r0, h0), p(b, r0, h0), (cx, h1, cz)], UP); q.quad(VAULT, P); q.floor(P)
    q.quad(DARK, [(6, 16.56, 42), (36, 16.56, 42), (36, 16.56, 12), (6, 16.56, 12)])
    # doors to the north, name, flags
    for k in range(3): q.back('doors', -15 + 10 * k, -5 + 10 * k, .1, 4.2, hz0 - .15, glow=1.5)
    q.box(WHITE, -17, 17, 4.4, 5.0, hz0 - 6, hz0, 'xXyYz'); q.back('mila', -13, 13, 5.0, 8.4, hz0 - .3, glow=1.7); q.cyl(STEEL, -15, hz0 - 5.4, 0, 4.4, .22, .22, 6, '', rep=[(5, 7.5, 0, 0)]); q.cyl(STEEL, -36, -84, 0, 11, .07, .05, 4, '', rep=[(9, 9, 0, 0)])

def ekat():
    """Museum of the war of 1971 at Agargaon: a great block of raw concrete hangs over an open hall; black beams stick out of its walls and roof. Origin (74.3,3470.4), turned .2806: x across, +z south."""
    q = Site('ekat'); L = frame(74.3, 3470.4, .2806); a, b = 9.35, 31.4; H = 17.0
    def con(P, l=None): q.sign('pcon', P, glow=0, uv=(0, 0, min(1, math.dist(P[0], P[1]) / 12.2), min(1, abs(P[2][1] - P[1][1]) / 12.2)))
    def side(p, r, y0, y1):
        n = max(1, round(math.dist(p, r) / 11)); f = lambda t: (p[0] + (r[0] - p[0]) * t, p[1] + (r[1] - p[1]) * t)
        for i in range(n): c, d = f(i / n), f((i + 1) / n); con([(c[0], y0, c[1]), (d[0], y0, d[1]), (d[0], y1, d[1]), (c[0], y1, c[1])])
    def block(x0, x1, z0, z1, y0, y1): side((x0, z1), (x1, z1), y0, y1); side((x1, z1), (x1, z0), y0, y1); side((x1, z0), (x0, z0), y0, y1); side((x0, z0), (x0, z1), y0, y1); q.quad(CONC, [(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)]); q.floor([(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)]); q.quad(CONC, [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)]); q.ring(x0, z0, x1, z1, y0, y1)
    block(-a - 3, a + 7, -b, b - 20, 5.4, H); block(-a - 1, a + 3, b - 20, b, 4.6, H - 4); block(-a, a - 2, -b + 5, b - 3, 0, 5.4)
    for x, z in ((a + 5, -b + 3), (a + 5, -8), (a + 5, b - 23), (a + 1, b - 3)): q.box(CONC, x - .45, x + .45, 0, 5.4, z - .45, z + .45, 'xXzZ'); q.ring(x - .45, z - .45, x + .45, z + .45, 0, 5.4)
    for x, z, h in ((-6, -26, 6), (-2, -20, 8), (3, -25, 7), (8, -14, 9), (12, -27, 6), (0, -8, 7), (10, -4, 6), (-8, -12, 8), (5, 4, 7), (-5, 6, 6)): q.rod(DARK, (x, H, z), (x + .6, H + h, z + .3), .11, 4)
    for z, y in ((-27, 14), (-22, 9.5), (-15, 12.6), (-9, 8), (-3, 14.4), (3, 10.5), (8, 13)): q.rod(DARK, (a + 7, y, z), (a + 10.4, y + .5, z - .8), .16, 4)
    for x, y in ((-8, 12), (-1, 8.5), (7, 14), (13, 10)): q.rod(DARK, (x, y, -b), (x + .8, y + .5, -b - 3.2), .16, 4)
    for x in (a - 2 + .06,): q.sign('doors', [(x, .1, 2), (x, .1, -10), (x, 4.6, -10), (x, 4.6, 2)], glow=1.3)
    q.sign('ekat', [(a + 7.08, 13.6, 10.5), (a + 7.08, 13.6, -4.5), (a + 7.08, 16.2, -4.5), (a + 7.08, 16.2, 10.5)], glow=.8); q.sign('ekat', [(a + 3.08, 9.4, b - 2), (a + 3.08, 9.4, b - 15), (a + 3.08, 11.6, b - 15), (a + 3.08, 11.6, b - 2)], glow=.8)
    for k in range(4): q.box(CONC, a + 9 + k * 1.2, a + 22, 0, .75 - k * .18, -20 + k, 8 - k, 'xXzZY') if k == 0 else None  # terrace before it
    q.floor([(a + 9, .75, 8), (a + 22, .75, 8), (a + 22, .75, -20), (a + 9, .75, -20)]); q.floor([(a + 9, .75, -20), (a + 22, .75, -20), (a + 22, 0, -22), (a + 9, 0, -22)]); q.floor([(a + 9, 0, 10), (a + 22, 0, 10), (a + 22, .75, 8), (a + 9, .75, 8)]); q.floor([(a + 22, .75, 8), (a + 24, 0, 8), (a + 24, 0, -20), (a + 22, .75, -20)]); q.floor([(a + 7, 0, 8), (a + 9, .75, 8), (a + 9, .75, -20), (a + 7, 0, -20)])

def libr():
    """National library at Agargaon: a red brick building of tall blind piers of different height, dark slots between them. Origin (542,3440.6), not turned."""
    q = Site('libr'); R = [(507.2, 3426.6), (514.5, 3416.2), (522.8, 3421.9), (556.0, 3411.9), (560.9, 3404.2), (563.5, 3409.6), (577.6, 3455.9), (521.3, 3472.9)]; r = Round(q, [(x - 542, z - 3440.6) for x, z in R]); H = 4 * F
    for i in range(r.n):
        l = r.len(i); n = max(1, round(l / 5.6))
        for k in range(n):
            w = l / n - (1.5 if n > 1 else .4); d = 1.7 if k % 3 == 1 else 1.0; h = H + (3.2 if k % 3 == 1 else 1.7 if k % 3 else 2.3); s = (k + .5) * l / n; r.pier(BRICKR, i, s, w, d, 0, h)
            a, b, c, e = r.spot(i, s - w / 2, d, h), r.spot(i, s + w / 2, d, h), r.spot(i, s + w / 2, -.5, h), r.spot(i, s - w / 2, -.5, h); q.quad(BRICKR, toward([a, b, c, e], UP)); q.quad(BRICKR, toward([(*c[:1], H, c[2]), (*e[:1], H, e[2]), e, c], (-r.N[i][0], 0, -r.N[i][1])))
    m = r.len(6) / 2; r.pier(BRICKR, 6, m, 8.5, 5.5, 3.4, 4.6); P = [r.spot(6, m + u, v, 4.6) for u, v in ((-4.25, 0), (4.25, 0), (4.25, 5.5), (-4.25, 5.5))]; q.quad(CONC, toward(P, UP)); q.floor(toward(P, UP)); r.sign('libr', 6, m - 3.9, m + 3.9, 5.56, 3.45, 4.55, glow=1.2); r.sign('doors', 6, m - 1.6, m + 1.6, 1.1, .1, 3.3, glow=1.4)
    for u in (-3.7, 3.7): a = r.spot(6, m + u, 5); q.cyl(CONC, a[0], a[2], 0, 3.4, .3, .3, 6, '')

ROOFM, DARK2 = M('smooth', '#b9b4a6', .9, 0, .3), M('smooth', '#6a6d6e', .9, .1, .2)
BGLASS, SKYM, ORNG, GREEN, MARB = M('smooth', '#2f6fa8', .2, .3, .05), M('tin', '#a9c3d2', .7, .2, .2), M('smooth', '#d98a35', .9, 0, .25), M('smooth', '#2f7d5a', .8, 0, .25), M('smooth', '#1c1d20', .25, .1, .05)
def slab(q, mat, a, b, h0, h1, t, walk=True):
    """A wall from a to b [(x, z)], t thick, its top rising from h0 to h1; five faces."""
    d = math.dist(a, b); nx, nz = (b[1] - a[1]) / d * t / 2, -(b[0] - a[0]) / d * t / 2; ex, ez = (b[0] - a[0]) / d, (b[1] - a[1]) / d
    for s in (1, -1): q.quad(mat, toward([(a[0] + s * nx, 0, a[1] + s * nz), (b[0] + s * nx, 0, b[1] + s * nz), (b[0] + s * nx, h1, b[1] + s * nz), (a[0] + s * nx, h0, a[1] + s * nz)], (s * nx, 0, s * nz))); q.wall(a[0] + s * nx, a[1] + s * nz, b[0] + s * nx, b[1] + s * nz, 0, max(h0, h1))
    q.quad(mat, toward([(a[0] + nx, h0, a[1] + nz), (b[0] + nx, h1, b[1] + nz), (b[0] - nx, h1, b[1] - nz), (a[0] - nx, h0, a[1] - nz)], UP))
    for p, h, s in ((a, h0, -1), (b, h1, 1)):
        if h > .1: q.quad(mat, toward([(p[0] + nx, 0, p[1] + nz), (p[0] - nx, 0, p[1] - nz), (p[0] - nx, h, p[1] - nz), (p[0] + nx, h, p[1] + nz)], (s * ex, 0, s * ez)))
def onion(q, mat, x, z, y, r, n=12, finial=STEEL):
    """Dome of a mosque: a little wider than its foot, pointed."""
    P = [(1.0, 0), (1.08, .28), (.98, .62), (.70, .95), (.34, 1.18), (0, 1.36)]
    for (r0, h0), (r1, h1) in zip(P, P[1:]):
        for i in range(n):
            a, b = i / n * 6.28318, (i + 1) / n * 6.28318; f = lambda t, k, h: (x + math.cos(t) * r * k, y + r * h, z + math.sin(t) * r * k); R = [f(a, r0, h0), f(b, r0, h0), f(b, r1, h1), f(a, r1, h1)] if r1 else [f(a, r0, h0), f(b, r0, h0), f(0, 0, h1)]; q.quad(mat, toward(R, (math.cos((a + b) / 2), .5, math.sin((a + b) / 2))))
    q.rod(finial, (x, y + 1.3 * r, z), (x, y + 1.3 * r + .5 + .25 * r, z), .05 + r * .012, 4)

def heart():
    """Heart hospital in Mirpur 2: a cream tower of twelve floors with stepped shoulders, blue glass in its low front building. Origin (-687.3,354.1), turned .5957; the main road lies at -z."""
    q = Site('heart'); a = 16.3; H = 12 * F; HP = 4 * F; z0 = -a - 6.5
    q.box(CREAM, -a - 2, a + 2, HP, HP + 1.0, z0, -a + .1, 'xXzY'); q.box(CREAM, -a - 2, a + 2, F + .1, F + 1.0, z0 - .25, z0 + .3, 'xXzYy')
    for s in (-1, 1): x0, x1 = sorted((s * (a + 2), s * (a - 3))); q.box(CREAM, x0, x1, 0, HP, z0, -a, 'xXz'); q.box(CREAM, *sorted((s * (a + 2), s * (a + .02))), 0, HP, -a, -a + 7, 'xXZz' ); q.box(CREAM, *sorted((s * (a + 2), s * (a + .02))), HP, HP + .5, -a, -a + 7, 'Yy')
    for k in range(4): w = (2 * a - 6) / 4; q.back('bgl', -a + 3 + k * w, -a + 3 + (k + 1) * w, F + 1, HP, z0 + .35, glow=.9)
    for k in range(5): x = -a + 3 + k * (2 * a - 6) / 4; q.box(WHITE, x - .22, x + .22, F + 1, HP, z0 - .1, z0 + .4, 'xXz')
    q.box(DARK, -a + 3, a - 3, 0, F + .1, z0 + 2.6, z0 + 2.7, 'z'); q.back('doors', -6, 6, .05, 3.1, z0 + 2.55, glow=1.6); q.cyl(CREAM, -10.5, z0 + .5, 0, F + .1, .35, .35, 8, '', rep=[(4, 7, 0, 0)])
    q.ring(-a - 2, z0 + 2.6, a + 2, -a, 0, HP); q.floor([(-a - 2, HP + 1, z0), (a + 2, HP + 1, z0), (a + 2, HP + 1, -a), (-a - 2, HP + 1, -a)]); q.back('heart', -11, 11, HP - .1, HP + 3.4, z0 + .1, glow=1.7); q.box(STEEL, -11, 11, HP + .9, HP + 3.3, z0 + .15, z0 + .3, 'xXZY')
    # porch for ambulances
    q.box(WHITE, -7.5, 7.5, 3.6, 4.2, z0 - 7, z0, 'xXzyY'); q.floor([(-7.5, 4.2, z0 - 7), (7.5, 4.2, z0 - 7), (7.5, 4.2, z0), (-7.5, 4.2, z0)]); q.box(REDF, -7.55, 7.55, 3.75, 4.05, z0 - 7.06, z0 - 6.9, 'xXz')
    for x in (-6.6, 6.6): q.cyl(WHITE, x, z0 - 6.2, 0, 3.6, .3, .3, 8, ''); q.ring(x - .3, z0 - 6.5, x + .3, z0 - 5.9, 0, 3.6)
    # the tower: piers and bands on all sides, a deep frame at the top, shoulders
    for s, f in ((-1, 'z'), (1, 'Z')):
        z = sorted((s * a, s * (a + .7))); q.box(CREAM, -a, -a + .55, HP if s < 0 else 0, H - F, *z, f + 'xX', [(8, (2 * a - .55) / 7, 0, 0)]); q.box(CREAM, -a - .7, a + .7, H - F, H - F + .9, *sorted((s * a, s * (a + 1.2))), f + 'yYxX')
        x = sorted((s * a, s * (a + .7))); g = 'X' if s > 0 else 'x'; q.box(CREAM, *x, 0, H - F, -a, -a + .55, g + 'zZ', [(8, 0, 0, (2 * a - .55) / 7)]); q.box(CREAM, *sorted((s * a, s * (a + 1.2))), H - F, H - F + .9, -a - 1.2, a + 1.2, g + 'yYzZ')
    q.box(CREAM, -a - .4, a + .4, H - .2, H + 1.3, -a - .4, a + .4, 'xXzZ'); q.box(CREAM, -a - .4, a + .4, H + 1.29, H + 1.3, -a - .4, -a, 'Y'); q.box(CREAM, -a - .4, a + .4, H + 1.29, H + 1.3, a, a + .4, 'Y')
    for x0, x1, h in ((-9.5, 9.5, 4.4), (-5, 5, 7.6)): q.box(CREAM, x0, x1, H, H + h, -a + 3, 6, 'xXzZY'); q.floor([(x0, H + h, -a + 3), (x1, H + h, -a + 3), (x1, H + h, 6), (x0, H + h, 6)]); q.ring(x0, -a + 3, x1, 6, H, H + h)
    q.back('bgl', -3.6, 3.6, H + .8, H + 6.8, -a + 2.95, glow=.8); q.back('heart', -8.5, 8.5, H - F + 1.1, H - .5, -a - .75, glow=1.6)

def indoor():
    """Indoor stadium in Mirpur: white walls between slim ribs, a broad barrel roof of pale blue metal, a glass porch. Origin (-232.8,-524.5), turned .2257; the avenue lies at +x."""
    q = Site('indoor'); X, Z = 35.7, 39.9; H, U = 9.6, 6.4; n = 12; V = lambda i: (-X - .9 + (2 * X + 1.8) * i / n, H + U * math.sin(math.pi * (.10 + .80 * i / n)) - U * math.sin(math.pi * .10))
    for i in range(n):
        (a, ya), (b, yb) = V(i), V(i + 1); P = toward([(a, ya, Z + 1), (b, yb, Z + 1), (b, yb, -Z - 1), (a, ya, -Z - 1)], UP); q.quad(SKYM, P); q.floor(P); q.quad(WHITE, toward([(x, y - .7, z) for x, y, z in P], DOWN)) if i in (0, n - 1) else None
        for z, s in ((Z, 1), (-Z, -1)): q.quad(WHITE, toward([(a, H - .5, z), (b, H - .5, z), (b, yb, z), (a, ya, z)], (0, 0, s))); q.quad(BGLASS if 2 < i < n - 3 else WHITE, toward([(a, H + .5, z + .06 * s), (b, H + .5, z + .06 * s), (b, max(H + .5, yb - .9), z + .06 * s), (a, max(H + .5, ya - .9), z + .06 * s)], (0, 0, s))) if 0 < i < n - 1 else None; q.quad(BGLASS, toward([(a, ya - .8, z + s * 1.02), (b, yb - .8, z + s * 1.02), (b, yb + .05, z + s * 1.02), (a, ya + .05, z + s * 1.02)], (0, 0, s)))
    q.lod = 2
    for i in range(1, n): x, y = V(i); q.box(STEEL, x - .12, x + .12, y - .05, y + .22, -Z - 1, Z + 1, 'xXY')
    q.lod = 0
    for s, f in ((1, 'X'), (-1, 'x')): q.box(WHITE, *sorted((s * X, s * (X - .1))), 0, H, -Z, Z, f); q.box(TILEG, *sorted((s * X, s * (X + .9))), 0, H + .1, -Z, -Z + .8, f + 'zZ', [(13, 0, 0, (2 * Z - .8) / 12)]); q.box(BGLASS, *sorted((s * X, s * (X + .1))), 5.6, 8.2, -Z + .8, Z - .8, f); q.box(WHITE, *sorted((s * (X + .8), s * (X + 1.0))), H - .1, H + .5, -Z - 1, Z + 1, f + 'yY')
    for s, f in ((1, 'Z'), (-1, 'z')): q.box(WHITE, -X, X, 0, H, *sorted((s * Z, s * (Z - .1))), f); q.box(TILEG, -X, -X + .8, 0, H, *sorted((s * Z, s * (Z + .9))), f + 'xX', [(11, (2 * X - .8) / 10, 0, 0)]); q.box(BGLASS, -X + .8, X - .8, 5.6, 8.2, *sorted((s * Z, s * (Z + .1))), f)
    q.ring(-X, -Z, X, Z, 0, H + 1)
    # porch and name towards the avenue
    x = X + 7; q.box(WHITE, X, x, 5.2, 6.1, -13, 13, 'XyYzZ'); q.floor([(X, 6.1, 13), (x, 6.1, 13), (x, 6.1, -13), (X, 6.1, -13)]); q.cyl(WHITE, x - .7, -12, 0, 5.2, .3, .3, 8, '', rep=[(5, 0, 0, 6)])
    for k in range(3): q.sign('doors', [(X + .12, .05, 7.5 - 5 * k), (X + .12, .05, 2.5 - 5 * k), (X + .12, 4.6, 2.5 - 5 * k), (X + .12, 4.6, 7.5 - 5 * k)], glow=1.5)
    q.sign('indr', [(x + .05, 6.0, 11), (x + .05, 6.0, -11), (x + .05, 9.2, -11), (x + .05, 9.2, 11)], glow=1.7); q.box(STEEL, x - .2, x, 6.1, 9.1, -11, 11, 'xzZY')
    q.box(CONC, X + .9, x + 1, 0, .15, -13, 13, 'XzZY')

def swim():
    """Swimming complex beside the cricket ground: a racing pool of 50 m, a diving pool with its tower, a small pool; along the big one a stand with a wavy white roof. Origin (-336.5,-26.1), turned .519; pools are water of the map (add_places.py)."""
    q = Site('swim')
    def rim(cx, cz, w, d):
        for x0, x1, z0, z1, f in ((cx - w - 1.1, cx - w, cz - d - 1.1, cz + d + 1.1, 'xXzZY'), (cx + w, cx + w + 1.1, cz - d - 1.1, cz + d + 1.1, 'xXzZY'), (cx - w, cx + w, cz - d - 1.1, cz - d, 'zZY'), (cx - w, cx + w, cz + d, cz + d + 1.1, 'zZY')): q.box(WHITE, x0, x1, 0, .16, z0, z1, f)
    rim(0, 0, 12.5, 25); rim(-3.3, 37.7, 10.8, 7.5); rim(55.4, 14.9, 7.2, 12.8)
    q.box(BGLASS, -11.6, -10.8, .16, .75, -26.0, -25.1, 'xXzZY', [(8, 3.2, 0, 0)]); q.lod = 2; q.box(WHITE, -11.7, -10.7, .75, .85, -26.1, -25.0, 'xXzZY', [(8, 3.2, 0, 0)])
    for k in range(7): q.box(REDF if k % 2 else M('smooth', '#e8c33a', .8, 0, .1), -9.42 + 3.14 * k, -9.30 + 3.14 * k, -.62, -.52, -25, 25, 'xXY')
    q.lod = 0
    # diving tower at the end of the second pool
    q.box(WHITE, -5, -1.6, 0, 8.6, 47.6, 48.2, 'xXzZY'); q.ring(-5, 47.6, -1.6, 48.2, 0, 8.6)
    for y, l in ((3.0, 3.6), (5.4, 4.2), (8.4, 5.4)): q.box(WHITE, -5, -1.6, y, y + .3, 48.2 - l - 1.6, 48.2, 'xXzyYZ'); q.floor([(-5, y + .3, 48.2 - l - 1.6), (-1.6, y + .3, 48.2 - l - 1.6), (-1.6, y + .3, 48.2), (-5, y + .3, 48.2)]); q.lod = 2; q.box(STEEL, -5, -4.95, y + 1.2, y + 1.26, 48.2 - l - .6, 48.2, 'xXY', [(2, 3.35, 0, 0)]); q.lod = 0
    q.box(CONC, 1, 2.6, 0, .01, 47, 48.2, 'Y'); n = 1; q.quad(WHITE, [(-1.6, 0, 56), (-1.6, 8.7, 48.2), (-3.2, 8.7, 48.2), (-3.2, 0, 56)], two=True); q.floor([(-3.2, 0, 56), (-1.6, 0, 56), (-1.6, 8.7, 48.2), (-3.2, 8.7, 48.2)])
    # the stand
    n = 9; xs = lambda i: -17.5 - 1.75 * i; ys = lambda i: 1.0 + .85 * i
    for i in range(n): q.sign('seat', [(xs(i) - .95, ys(i) + .02, 28), (xs(i) - .95, ys(i) + .02, -28), (xs(i) - .95, ys(i) + .85, -28), (xs(i) - .95, ys(i) + .85, 28)], glow=0, uv=(0, 0, 1, 1)); q.quad(CONC, toward([(xs(i), ys(i), -28), (xs(i), ys(i), 28), (xs(i + 1), ys(i), 28), (xs(i + 1), ys(i), -28)], UP))
    q.quad(WHITE, toward([(xs(0), 0, -28), (xs(0), 0, 28), (xs(0), ys(0), 28), (xs(0), ys(0), -28)], (1, 0, 0))); q.wall(xs(0), -28, xs(0), 28, 0, 1); xb, yb = xs(n), ys(n)
    for z, s in ((-28, -1), (28, 1)): q.quad(CREAM, toward([(xs(0), 0, z), (xb, 0, z), (xb, yb, z), (xs(0), ys(0), z)], (0, 0, s))); q.wall(xs(0), z, xb, z, 0, yb); q.quad(CONC, toward([(xs(0), 0, z), (xs(0), 1, z), (xs(0) + 2.6, 0, z)], (0, 0, s)))
    q.floor([(xs(0), 1, -28), (xs(0), 1, 28), (xb, yb, 28), (xb, yb, -28)]); q.box(CREAM, xb - .3, xb, 0, yb + 1.1, -28, 28, 'xXzZY'); q.wall(xb, -28, xb, 28, 0, yb + 1.1); q.box(BGLASS, xb - .36, xb - .3, 3.2, 5.6, -26, 26, 'x')
    for z in (-24, 0, 24): q.floor([(xs(0) + 2.6, 0, z - 2), (xs(0) + 2.6, 0, z + 2), (xs(0), 1, z + 2), (xs(0), 1, z - 2)]); q.quad(CONC, toward([(xs(0) + 2.6, 0, z - 2), (xs(0) + 2.6, 0, z + 2), (xs(0), 1, z + 2), (xs(0), 1, z - 2)], UP))
    m = 16; Y = lambda i: 13.4 + .9 * math.sin(i / m * 4 * 6.28318)
    for i in range(m):
        z0, z1 = -29 + 58 * i / m, -29 + 58 * (i + 1) / m; P = [(xb - 2.4, Y(i) - 1.6, z0), (xb - 2.4, Y(i + 1) - 1.6, z1), (-19, Y(i + 1) + 1.6, z1), (-19, Y(i) + 1.6, z0)]; q.quad(WHITE, toward(P, UP)); q.floor(P); q.quad(TILEG, toward([(x, y - .3, z) for x, y, z in P], DOWN)); q.quad(BGLASS, toward([(-19, Y(i) + 1.3, z0), (-19, Y(i + 1) + 1.3, z1), (-19, Y(i + 1) + 1.62, z1), (-19, Y(i) + 1.62, z0)], (1, 0, 0)))
    for k in range(6): z = -26 + 10.4 * k; q.box(WHITE, xb - .9, xb - .3, 0, 11.6, z - .25, z + .25, 'xXzZ'); q.rod(WHITE, (xb - .6, 10.2, z), (-22, 13.6, z), .14, 5)
    q.sign('swmn', [(xb - .95, 9.0, -10), (xb - .95, 9.0, 10), (xb - .95, 11.6, 10), (xb - .95, 11.6, -10)], glow=1.5); q.box(WHITE, xb - .94, xb - .8, 9, 11.5, -10, 10, 'zZYyX')

def memo():
    """Memorial of the martyred intellectuals in Mirpur: on a broad stepped floor of brick two long walls rise towards each other; between them a grey slab with a square eye, before it a black tablet. Origin (-2337.8,1522), not turned; one comes from the north."""
    q = Site('memo'); X, Z = 62.0, 19.0
    for k, (x, z) in enumerate(((X, Z), (X - 1.2, Z - 1.2), (X - 2.4, Z - 1.6 - .8))): q.box(BRICKR, -x, x, .28 * k, .28 * k + .28, -z, z, 'xXzZ'); X2, Z2 = x, z
    q.quad(PAVER, [(-X2, .84, Z2), (X2, .84, Z2), (X2, .84, -Z2), (-X2, .84, -Z2)]); q.floor([(-X2, .84, Z2), (X2, .84, Z2), (X2, .84, -Z2), (-X2, .84, -Z2)])
    for k in range(2): x, z, y = X - 1.2 * k, Z - 1.2 * k, .28 * (k + 1); x1, z1 = X - 1.2 * (k + 1), Z - 1.2 * (k + 1); [q.quad(PAVER, toward(P, UP)) for P in ([(-x, y, z), (x, y, z), (x, y, z1), (-x, y, z1)], [(-x, y, -z), (x, y, -z), (x, y, -z1), (-x, y, -z1)], [(-x, y, -z1), (-x1, y, -z1), (-x1, y, z1), (-x, y, z1)], [(x, y, -z1), (x1, y, -z1), (x1, y, z1), (x, y, z1)])]
    for P in ([(-X - .6, 0, Z + .6), (X + .6, 0, Z + .6), (X2, .84, Z2), (-X2, .84, Z2)], [(-X - .6, 0, -Z - .6), (X + .6, 0, -Z - .6), (X2, .84, -Z2), (-X2, .84, -Z2)], [(X + .6, 0, -Z - .6), (X + .6, 0, Z + .6), (X2, .84, Z2), (X2, .84, -Z2)], [(-X - .6, 0, -Z - .6), (-X - .6, 0, Z + .6), (-X2, .84, Z2), (-X2, .84, -Z2)]): q.floor(P)
    # walls: each a long triangle bent once, thick at the foot of the middle
    for s in (-1, 1): slab(q, BRICKR, (s * 46, 9.5), (s * 24, 4.6), .9, 6.4, .9); slab(q, BRICKR, (s * 24, 4.6), (s * 5.2, 2.6), 6.4, 13.5, 1.1); slab(q, BRICKR, (s * 34, -8), (s * 13, -3.4), .9, 5.2, .8)
    # the slab with the eye
    for x0, x1, y0, y1 in ((-3.4, -1.25, 0, 17), (1.25, 3.4, 0, 17), (-1.25, 1.25, 0, 9.6), (-1.25, 1.25, 12.1, 17)): q.box(CONC, x0, x1, y0, y1, 2.4, 3.9, 'xXzZyY')
    q.ring(-3.4, 2.4, 3.4, 3.9, 0, 17); q.box(MARB, -2.8, 2.8, .84, 2.2, -5.2, -3.6, 'xXzZY'); q.quad(MARB, [(-2.8, 2.2, -5.2), (2.8, 2.2, -5.2), (2.8, 4.1, -3.2), (-2.8, 4.1, -3.2)], two=True); q.back('memt', -2.6, 2.6, .9, 2.15, -5.24, glow=.5); q.ring(-2.8, -5.2, 2.8, -3.4, 0, 4)
    q.box(CONC, -20, 20, .84, 1.35, 10.2, 12.4, 'xXzZY'); q.box(CONC, -44, -40, .84, 1.35, -13, -9, 'xXzZY', [(2, 84, 0, 0), (2, 0, 0, 18)]); q.box(HEDGE, -43.7, -40.3, 1.35, 1.9, -12.7, -9.3, 'xXzZY', [(2, 84, 0, 0), (2, 0, 0, 18)]); q.cyl(STEEL, 22, -12, .84, 13, .09, .05, 5, '')

def mazar():
    """Shrine gate in Mirpur 1: a broad gate in orange and white with a pointed arch and a small pale dome over it; behind it the red court. Origin (-1997,1147.5), turned .4225, +z to the road."""
    q = Site('mazar'); w, h = 8.2, 8.4
    for s in (-1, 1): q.box(ORNG, *sorted((s * 4.1, s * w)), 0, h, -1.6, 1.6, 'xXzZ'); q.ring(min(s * 4.1, s * w), -1.6, max(s * 4.1, s * w), 1.6, 0, h); q.box(WHITE, *sorted((s * 4.9, s * 7.4)), .8, 6.0, -1.68, 1.68, 'zZ')
    q.box(ORNG, -4.1, 4.1, 6.0, h, -1.6, 1.6, 'yzZ'); q.box(ORNG, -w - .5, w + .5, h, h + .9, -2.1, 2.1, 'xXzZyY'); q.floor([(-w - .5, h + .9, 2.1), (w + .5, h + .9, 2.1), (w + .5, h + .9, -2.1), (-w - .5, h + .9, -2.1)])
    n = 5; A = [(-4.1, 3.2), (-3.7, 4.4), (-2.7, 5.2), (-1.4, 5.7), (0, 6.5)]; A += [(-x, y) for x, y in A[-2::-1]]
    for (x0, y0), (x1, y1) in zip(A, A[1:]):
        for z, s in ((1.66, 1), (-1.66, -1)): q.quad(WHITE, toward([(x0, y0, z), (x1, y1, z), (x1, 7.0, z), (x0, 7.0, z)], (0, 0, s)))
        q.quad(CREAM, toward([(x0, y0, 1.66), (x1, y1, 1.66), (x1, y1, -1.66), (x0, y0, -1.66)], DOWN))
    q.front('mazt', -7.8, 7.8, 7.05, 8.35, 1.7, glow=1.5); q.back('mazt', -7.8, 7.8, 7.05, 8.35, -1.7, glow=1.2); q.lod = 2; q.box(WHITE, -w - .4, -w + .3, h + .9, h + 1.7, 1.5, 2.0, 'xXzZY', [(12, 1.51, 0, 0)]); q.lod = 0
    q.cyl(WHITE, 0, 0, h + .9, 1.0, 2.0, 2.0, 12, ''); onion(q, CREAM, 0, 0, h + 1.9, 1.95, 12)
    for s in (-1, 1): q.cyl(ORNG, s * (w - .3), 1.2, h + .9, 1.6, .5, .45, 8, ''); onion(q, GREEN, s * (w - .3), 1.2, h + 2.5, .55, 8)

def masjid():
    """Mosque of the shrine: cream walls with green arches, a big green dome between four small ones, a tall minaret. Origin (-2025.8,1059.4), turned -.06. The body is a house of the map."""
    q = Site('masjid'); X, Z, H = 19.6, 16.6, 3 * F
    for s in (-1, 1):
        for k in range(8): x0 = -X + k * 2 * X / 8; P = [(x0, .1, s * (Z + .15)), (x0 + X / 4, .1, s * (Z + .15)), (x0 + X / 4, 6.2, s * (Z + .15)), (x0, 6.2, s * (Z + .15))]; q.sign('garch', P if s > 0 else [P[1], P[0], P[3], P[2]], glow=.8)
        for k in range(7): z0 = -Z + k * 2 * Z / 7; P = [(s * (X + .15), .1, z0), (s * (X + .15), .1, z0 + 2 * Z / 7), (s * (X + .15), 6.2, z0 + 2 * Z / 7), (s * (X + .15), 6.2, z0)]; q.sign('garch', P if s < 0 else [P[1], P[0], P[3], P[2]], glow=.8)
    q.box(CREAM, -X - .5, X + .5, 6.2, 7.0, -Z - .5, Z + .5, 'xXzZyY'); q.box(GREEN, -X - .4, X + .4, H - .1, H + .9, -Z - .4, Z + .4, 'xXzZ'); q.lod = 2; q.box(CREAM, -X - .35, -X + .5, H + .9, H + 1.7, -Z - .35, -Z, 'xXzZY', [(20, 2.02, 0, 0), (2, 0, 0, 2 * Z + .35)]); q.lod = 0
    q.cyl(CREAM, 0, 0, H, 2.6, 6.2, 6.0, 16, ''); onion(q, GREEN, 0, 0, H + 2.6, 5.8, 16)
    for sx in (-1, 1):
        for sz in (-1, 1): q.cyl(CREAM, sx * 13.5, sz * 11, H, 1.6, 2.1, 2.0, 10, ''); onion(q, GREEN, sx * 13.5, sz * 11, H + 1.6, 2.0, 10)
    x, z = X + 3.4, Z - 2.5; q.box(CREAM, x - 2, x + 2, 0, 6, z - 2, z + 2, 'xXzZY'); q.cyl(CREAM, x, z, 6, 16, 1.55, 1.3, 10, ''); q.cyl(GREEN, x, z, 13.6, .7, 2.1, 2.1, 10, 't'); q.cyl(GREEN, x, z, 21.6, .8, 2.2, 2.2, 10, 't'); q.cyl(CREAM, x, z, 22.4, 3.2, 1.05, 1.0, 8, ''); onion(q, GREEN, x, z, 25.6, 1.25, 10); q.ring(x - 2, z - 2, x + 2, z + 2, 0, 24)

CHBLUE, CHWHITE, REDL = M('smooth', '#8fc3e2', .9, 0, .25), M('smooth', '#f2f1ea', .9, 0, .2), M('smooth', '#c02a24', .6, 0, .1)
def cross(q, x, y, z, h, mat=None):
    mat = mat or REDL; q.box(mat, x - h * .06, x + h * .06, y, y + h, z - h * .05, z + h * .05, 'xXzZY'); q.box(mat, x - h * .3, x + h * .3, y + h * .58, y + h * .7, z - h * .05, z + h * .05, 'xXzZyY')
def church():
    """The old church at Tejgaon, white and sky blue: a long low nave with a pitched roof, buttresses between tall windows, a front with a stepped gable, four round corner posts and crosses. Origin (2378.5,5267.9), turned 1.677, front at +z."""
    q = Site('church'); X, Z, H, T = 6.2, 13.6, 6.6, 9.6
    for s, f in ((1, 'X'), (-1, 'x')):
        q.box(CHWHITE, *sorted((s * X, s * (X - .1))), 0, H, -Z, Z, f); q.box(CHBLUE, *sorted((s * X, s * (X + .7))), 0, H - .8, -Z + .1, -Z + .9, f + 'zZY', [(6, 0, 0, (2 * Z - 1) / 5)]); q.box(CHWHITE, *sorted((s * X, s * (X + .75))), H - .55, H - .1, -Z, Z, f + 'yY')
        P = lambda k: [(s * (X + .06), 1.4, -Z + 1.5 + k * 5.22 + (0 if s < 0 else 3.4)), (s * (X + .06), 1.4, -Z + 1.5 + k * 5.22 + (3.4 if s < 0 else 0)), (s * (X + .06), 5.6, -Z + 1.5 + k * 5.22 + (3.4 if s < 0 else 0)), (s * (X + .06), 5.6, -Z + 1.5 + k * 5.22 + (0 if s < 0 else 3.4))]
        for k in range(5): q.sign('chwin', [(x, y, z + .2) for x, y, z in P(k)], glow=1.2)
        R = toward([(s * (X + .6), H - .1, Z), (0, T, Z), (0, T, -Z), (s * (X + .6), H - .1, -Z)], UP); q.quad(M('tin', '#a5553c', .9, 0, .4), R); q.floor(R); q.quad(CHWHITE, toward([(s * X, H - .2, -Z), (0, H - .2, -Z), (0, T, -Z)], (0, 0, -1)))
    q.box(CHWHITE, -X, X, 0, H, -Z, -Z + .1, 'z'); q.ring(-X - .5, -Z, X + .5, Z + .4, 0, T)
    q.box(CHWHITE, -4, 4, 0, 5.2, -Z - 11, -Z, 'xXzY'); q.floor([(-4, 5.2, -Z), (4, 5.2, -Z), (4, 5.2, -Z - 11), (-4, 5.2, -Z - 11)]); q.ring(-4, -Z - 11, 4, -Z, 0, 5.2); q.box(CHBLUE, -4.15, 4.15, 5.0, 5.5, -Z - 11.15, -Z, 'xXzyY')
    # the front: steps of the gable, blue field, white edges
    G = [(-7, 0), (7, 0), (7, 8.0), (5.3, 8.0), (4.4, 9.6), (2.6, 10.0), (1.7, 11.6), (-1.7, 11.6), (-2.6, 10.0), (-4.4, 9.6), (-5.3, 8.0), (-7, 8.0)]; z = Z + .7
    q.quad(CHBLUE, [(x, y, z) for x, y in G[:3] + G[-1:]]); q.quad(CHBLUE, [(x, y, z) for x, y in (G[-2], G[3], G[4], G[-3])]); q.quad(CHBLUE, [(x, y, z) for x, y in (G[-4], G[5], G[6], G[-5])])
    q.quad(CHWHITE, toward([(x, y, Z - .1) for x, y in (G[-1], G[2], G[4], G[-3])], (0, 0, -1))); q.quad(CHWHITE, toward([(x, y, Z - .1) for x, y in (G[-4], G[5], G[6], G[-5])], (0, 0, -1)))
    for a, b in zip(G[2:], G[3:]):
        mx = (a[0] + b[0]) / 2; q.quad(CHWHITE, toward([(a[0], a[1], Z - .1), (b[0], b[1], Z - .1), (b[0], b[1], z + .25), (a[0], a[1], z + .25)], (mx * .3, 1, 0))); q.quad(CHWHITE, toward([(a[0], a[1], z + .25), (b[0], b[1], z + .25), (b[0], b[1] - .4, z + .25), (a[0], a[1] - .4, z + .25)], (0, 0, 1)))
    for s in (-1, 1): q.box(CHBLUE, *sorted((s * 7, s * 6.9)), 0, 8, Z - .1, z, 'xX'); q.cyl(CHWHITE, s * 6.8, z, 0, 9.2, .62, .55, 9, ''); q.cyl(CHBLUE, s * 6.8, z, 9.2, 1.2, .8, .05, 9, ''); cross(q, s * 6.8, 10.3, z, 1.4); q.cyl(CHWHITE, s * 3.3, z + .1, 0, 8.6, .42, .38, 8, ''); q.front('chwin', *sorted((s * 4.2, s * 6.0)), 2.2, 5.0, z + .06, glow=1.2)
    for y in (5.7, 7.7): q.box(CHWHITE, -7, 7, y, y + .35, z, z + .28, 'yYZ')
    cross(q, 0, 11.6, Z + .3, 2.6); q.front('chdoor', -1.7, 1.7, .3, 4.9, z + .1, glow=1.3); q.cyl(CHWHITE, 0, z - .12, 8.0, .01, .01, .01, 3, ''); q.front('churt', -3.0, 3.0, 6.15, 7.45, z + .3, glow=1.4); q.box(CONC, -4, 4, 0, .15, z, z + 2.6, 'xXZY'); q.box(CONC, -3, 3, .15, .3, z, z + 1.8, 'xXZY')

FAN = [(2415.9, 5280.7), (2417.6, 5309.6), (2417.6, 5317.9), (2419.5, 5321.6), (2419.2, 5326.2), (2416.1, 5329.3), (2411.5, 5330.8), (2394.9, 5331.5), (2372.7, 5329.3), (2377.3, 5305.3), (2391.4, 5288.8)]
def fanch():
    """The new church beside it: a broad low roof on posts round a glass hall, stepped up to a tall curved shell of concrete with a cross in it. Origin (2398,5309), not turned."""
    q = Site('fanch'); R = [(x - 2398, z - 5309) for x, z in FAN]; g = lambda k: [(x * k + 1.5 * (1 - k), z * k + 6 * (1 - k)) for x, z in R]; TILE = M('tin', '#8f4a34', .9, 0, .35)
    def band(A, ya, B, yb, mat):
        n = len(A)
        for i in range(n): (a, b), (c, d) = A[i], A[(i + 1) % n]; (e, f), (h, j) = B[i], B[(i + 1) % n]; q.quad(mat, toward([(a, ya, b), (c, ya, d), (h, yb, j), (e, yb, f)], ((a + c) / 2 - 1.5, .2 if abs(ya - yb) > .01 else 9, (b + d) / 2 - 6)))
    A, B, C, D = g(1), g(.80), g(.46), g(.44); band(A, 3.6, A, 4.2, CHWHITE); band(A, 4.2, C, 6.6, TILE); band(g(.99), 3.62, B, 3.62, CHWHITE) if False else None
    n = len(R)
    for i in range(n): a, b, c, d = A[i], A[(i + 1) % n], C[(i + 1) % n], C[i]; q.floor(toward([(a[0], 4.2, a[1]), (b[0], 4.2, b[1]), (c[0], 6.6, c[1]), (d[0], 6.6, d[1])], UP))
    band(C, 6.6, C, 8.0, BGLASS); band(g(.50), 8.0, g(.50), 8.4, CHWHITE); band(g(.50), 8.4, g(.16), 9.6, TILE)
    for i in range(n):
        (a, b), (c, d) = B[i], B[(i + 1) % n]; l = math.dist((a, b), (c, d)); q.quad(CREAM, toward([(a, 0, b), (c, 0, d), (c, 1.1, d), (a, 1.1, b)], ((a + c) / 2 - 1.5, 0, (b + d) / 2 - 6))); q.quad(BGLASS, toward([(a, 1.1, b), (c, 1.1, d), (c, 4.6, d), (a, 4.6, b)], ((a + c) / 2 - 1.5, 0, (b + d) / 2 - 6))); q.wall(a, b, c, d, 0, 4.6)
        for t in ([0, .5] if l > 9 else [0]): e = g(.95); x, z = e[i][0] + (e[(i + 1) % n][0] - e[i][0]) * t, e[i][1] + (e[(i + 1) % n][1] - e[i][1]) * t; q.cyl(CHWHITE, x, z, 0, 3.7, .24, .24, 6, '')
    m = 9; S = [(1.5 + math.cos(math.pi * i / m) * 2.6, 6 + math.sin(math.pi * i / m) * 2.6) for i in range(m + 1)]
    for (a, b), (c, d) in zip(S, S[1:]):
        o = ((a + c) / 2 - 1.5, 0, (b + d) / 2 - 6); W = [(a, 9, b), (c, 9, d), (c, 15.5 + 1.6 * math.sin(math.pi * (S.index((c, d)) / m)), d), (a, 15.5 + 1.6 * math.sin(math.pi * (S.index((a, b)) / m)), b)]; q.quad(CONC, toward(W, o)); q.quad(CHWHITE, toward(W, (-o[0], 0, -o[2])))
    cross(q, 1.5, 16.9, 8.4, 2.6)

BUSC = [M('smooth', c, .6, 0, .3) for c in ('#b3322b', '#2a6f9e', '#e0b53a', '#2f7d5a', '#e9e6da')]
def term():
    """Bus terminal at Mohakhali: open halls under rows of small barrel vaults, ticket windows inside, the long front with the name towards the road; behind it the yard full of buses. Origin (3314.7,3765.2), turned .3699; the road lies at -x."""
    q = Site('term'); H = 5.0; W = 5.85; VAULT = M('smooth', '#c9c3b2', .9, 0, .45); IN = M('smooth', '#e6dfc9', .9, 0, .3); K = 5
    blocks = [(-24.4, 30.6, -48.8, 9.7), (-24.4, -10.6, 9.7, 59.4), (-24.4, 30.1, 59.4, 71.1)]
    for a, b, c, d in blocks:
        n = round((d - c) / W); w = (d - c) / n
        for i in range(n):
            z0 = c + i * w; P = [(z0 + w * k / K, H + .5 + 1.9 * math.sin(math.pi * k / K)) for k in range(K + 1)]
            for (za, ya), (zb, yb) in zip(P, P[1:]):
                R = toward([(a - 1.2, ya, za), (b + 1.2, ya, za), (b + 1.2, yb, zb), (a - 1.2, yb, zb)], UP); q.quad(VAULT, R); q.floor(R)
                for x, s in ((a - 1.2, -1), (b + 1.2, 1)): q.quad(IN, toward([(x, ya, za), (x, yb, zb), (x, yb - .45, zb), (x, ya - .45, za)], (s, 0, 0)))
            for x, s in ((a + .6, -1), (b - .6, 1)): q.quad(IN, toward([(x, H + .3, z0)] + [(x, y, z) for z, y in P] + [(x, H + .3, z0 + w)], (s, 0, 0)))
        q.box(IN, a - 1.0, b + 1.0, H, H + .5, c, d, 'xXzZy')
        for x in (a - .4, b + .4): q.cyl(IN, x, c + w * .5 - w / 2 + .4, 0, H, .3, .3, 7, '', rep=[(n, 0, 0, w)])
        for x in (a - .4, b + .4):
            for i in range(n): q.ring(x - .3, c + i * w + .1, x + .3, c + i * w + .7, 0, H)
        e = 4.2 if b - a > 20 else 3.6; q.box(IN, a + e, b - e, 0, H, c + (4 if c < -40 else 0), d - (4 if d > 70 else 0), 'xXzZ'); q.ring(a + e, c + (4 if c < -40 else 0), b - e, d - (4 if d > 70 else 0), 0, H); q.box(CONC, a - 1, b + 1, 0, .16, c, d, 'xXzZY')
        l = d - c - 8 if c < 0 or d > 70 else d - c; m = max(1, round(l / 22))
        for i in range(m):
            z0 = c + (4 if c < -40 else 0) + i * (d - c - (4 if c < -40 or d > 70 else 0)) / m; z1 = z0 + min(21, (d - c - 4) / m - .6)
            q.sign('count', [(a + e - .06, .3, z0), (a + e - .06, .3, z1), (a + e - .06, 3.9, z1), (a + e - .06, 3.9, z0)], glow=1.4, uv=(0, 0, min(1, (z1 - z0) / 21), 1)); q.sign('count', [(b - e + .06, .3, z1), (b - e + .06, .3, z0), (b - e + .06, 3.9, z0), (b - e + .06, 3.9, z1)], glow=1.4, uv=(0, 0, min(1, (z1 - z0) / 21), 1))
    q.box(STEEL, -26.5, -26.2, 5.2, 8.3, -17, 17, 'XzZY'); q.sign('term', [(-26.56, 5.3, -17), (-26.56, 5.3, 17), (-26.56, 8.3, 17), (-26.56, 8.3, -17)], glow=1.8)
    # buses side by side, noses out
    k = 0
    for row, (x, s) in enumerate(((44, 1), (56.5, -1), (72, 1))):
        for i in range(24):
            z = -46 + i * 4.4; k += 1
            if (i * 7 + row * 5) % 6 == 0 or row == 2 and i < 5: continue
            L, B, c = 4.15, 1.2, BUSC[(i * 3 + row) % 5]; q.box(c, x - L, x + L, .45, 1.55, z - B, z + B, 'xXzZ'); q.box(MARB, x - L + .02, x + L - .02, 1.55, 2.45, z - B + .03, z + B - .03, 'xXzZ'); q.box(c if i % 2 else BUSC[4], x - L, x + L, 2.45, 2.95, z - B, z + B, 'xXzZY'); q.box(DARK2, x - L + .9, x + L - .9, 0, .45, z - B + .05, z + B - .05, 'zZ'); q.ring(x - L, z - B, x + L, z + B, 0, 2.95); q.floor([(x - L, 2.95, z + B), (x + L, 2.95, z + B), (x + L, 2.95, z - B), (x - L, 2.95, z - B)])

def cine():
    """The old cinema at Farmgate: a white front with a huge painted film board, red letters on the roof, a low canopy over the ticket windows. Origin (2184,5535.4), turned 3.0339, front at +z. The body is a house of the map."""
    q = Site('cine'); H = 5 * F
    q.box(CREAM, -13, 13, 4.2, H + .9, 0, .35, 'xXZY'); q.box(CHWHITE, -9.4, 9.4, 5.2, 14.6, .35, .7, 'xXyYZ'); q.front('film1', -8.9, .1, 5.6, 14.2, .78, glow=1.5); q.front('film2', .3, 8.9, 5.6, 14.2, .78, glow=1.5); q.box(CHWHITE, -12.4, -10.2, 5.2, 14.6, .35, .6, 'xXyYZ', [(2, 22.6, 0, 0)])
    q.box(CREAM, -13.3, 13.3, 3.7, 4.25, 0, 3.4, 'xXyYZ'); q.floor([(-13.3, 4.25, 3.4), (13.3, 4.25, 3.4), (13.3, 4.25, 0), (-13.3, 4.25, 0)]); q.front('cinet', -5, 5, 3.0, 4.9, 3.46, glow=1.9); q.cyl(CREAM, -12.6, 3.0, 0, 3.7, .25, .25, 7, '', rep=[(2, 25.2, 0, 0)]); q.front('doors', -6, 6, .1, 3.3, .42, glow=1.6)
    for x in (-7, -2.4, 2.4, 7): q.rod(STEEL, (x, H, -.6), (x, H + 4.2, .1), .07, 4)
    q.front('cinet', -7.5, 7.5, H + 1.3, H + 4.3, .2, glow=2.0); q.back('cinet', -7.5, 7.5, H + 1.3, H + 4.3, .1, glow=.6)

def kbaz():
    """Vegetable market at Karwan Bazar: the two storeys of the market hall (a map house) with tin awnings and its name, stalls under tarpaulins in rows before it, baskets, sacks and two lorries. Origin (2567,5940), turned .3444; the yard lies at -z, the lane at -x."""
    q = Site('kbaz'); TARP = [M('smooth', c, .8, 0, .35) for c in ('#2f6fb0', '#d8632c', '#3f8f56', '#d9d3c2', '#2f6fb0', '#c23b34', '#e0b13a')]; TIN = M('tin', '#a9aba6', .8, .3, .6); WOOD = M('smooth', '#7a5a3c', 1.2, 0, .5); POLE = M('smooth', '#8a7a5c', 1.2, 0, .5); SACK = M('smooth', '#c3a876', 1.4, 0, .4)
    HX, HZ = 37.1, 18.2
    # awnings along the front and round to the lane
    q.quad(TIN, toward([(-HX, 3.5, -HZ), (HX, 3.5, -HZ), (HX, 2.75, -HZ - 2.6), (-HX, 2.75, -HZ - 2.6)], UP), two=True); q.quad(TIN, toward([(-HX, 3.5, -HZ), (-HX, 3.5, HZ), (-HX - 2.6, 2.75, HZ), (-HX - 2.6, 2.75, -HZ)], UP), two=True)
    for i in range(5): x = -HX + 1.4 + i * 14.6; q.sign('veg', [(x, .45, -HZ - 2.2), (x + 12.4, .45, -HZ - 2.2), (x + 12.4, 1.15, -HZ - .5), (x, 1.15, -HZ - .5)], glow=.6); q.box(WOOD, x, x + 12.4, 0, .45, -HZ - 2.2, -HZ - .4, 'zxX'); q.ring(x, -HZ - 2.2, x + 12.4, -HZ, 0, 1)
    for i in range(2): z = -15.6 + i * 16; q.sign('veg', [(-HX - 2.2, .45, z + 13.6), (-HX - 2.2, .45, z), (-HX - .5, 1.15, z), (-HX - .5, 1.15, z + 13.6)], glow=.6); q.box(WOOD, -HX - 2.2, -HX - .4, 0, .45, z, z + 13.6, 'xzZ'); q.ring(-HX - 2.2, z, -HX, z + 13.6, 0, 1)
    q.back('kbz', -11, 11, 3.75, 6.95, -HZ - .12, glow=1.6); q.sign('kbz', [(-HX - .12, 3.75, -9), (-HX - .12, 3.75, 9), (-HX - .12, 6.4, 9), (-HX - .12, 6.4, -9)], glow=1.6)
    # stalls
    def stall(x, z, w, d, k, s):
        """w along x, d along z, buyers stand at s*z"""
        T = TARP[k % 7]; y0, y1 = 2.35 + (k % 3) * .12, 2.9 + (k % 3) * .12; q.lod = 0
        for e in (-1, 1): q.quad(T, toward([(x - w / 2 - .3, y1, z), (x + w / 2 + .3, y1, z), (x + w / 2 + .3, y0, z + e * (d / 2 + .7)), (x - w / 2 - .3, y0, z + e * (d / 2 + .7))], UP), two=True)
        a, b = z - s * d / 2, z + s * d / 2; P = [(x - w / 2, .4, b), (x + w / 2, .4, b), (x + w / 2, 1.05, a), (x - w / 2, 1.05, a)]; P = P if s > 0 else [P[1], P[0], P[3], P[2]]; u = (k % 3) * .25; q.sign('veg', P, glow=.6, uv=(u, 0, u + .5, 1)); q.lod = 2; q.box(WOOD, x - w / 2, x + w / 2, 0, .4, min(a, b), max(a, b), 'xXzZ'); q.lod = 1
        for i in (-1, 1):
            for j in (-1, 1): q.rod(POLE, (x + i * w / 2, 0, z + j * (d / 2 + .5)), (x + i * w / 2, y0 + .1, z + j * (d / 2 + .5)), .045, 3)
        q.lod = 0; q.ring(x - w / 2, min(a, b), x + w / 2, max(a, b), 0, 1)
    k = 0
    for z, s, xs in ((-25.4, -1, range(-33, 32, 8)), (-32.4, 1, range(-30, 34, 8))):
        for x in xs: k += 1; stall(x + (k * 7 % 5) * .3, z, 5.6 - (k % 3) * .5, 2.2, k, s)
    for i, z in enumerate((-13, -4.5, 4, 12.5)): k += 1; T = TARP[(k + 2) % 7]; q.cyl(T, -46, z, 2.35, .75, 2.0, .05, 8, ''); q.cyl(POLE, -46, z, 0, 2.9, .04, .04, 4, ''); q.cyl(SACK, -46, z, 0, .7, 1.15, 1.15, 8, ''); q.sign('veg', [(-47, .72, z + .8), (-45, .72, z + .8), (-45, .72, z - .8), (-47, .72, z - .8)], glow=.6, uv=(.5, 0, .75, 1)); q.ring(-47, z - 1, -45, z + 1, 0, 1)
    # baskets and sacks
    q.lod = 1
    for i, (c, x, z) in enumerate((('#c8391f', -31, -28.4), ('#5d8f2c', -27.6, -28.9), ('#6b3f78', -11.4, -28.6), ('#e08a24', -3.2, -29.1), ('#e6e2cf', 9, -28.5), ('#5d8f2c', 13.4, -29.2), ('#d9c23a', 21, -28.6), ('#c8391f', 28.6, -28.9))): q.cyl(WOOD, x, z, 0, .42, .5, .62, 7, ''); q.cyl(M('smooth', c, 1, 0, .3), x, z, .38, .26, .58, .2, 7, 't')
    for x, z in ((-37, -23), (33.5, -24), (34, -31), (-37.5, -31)):
        for i in range(3): q.box(SACK, x + i * .75 - .3, x + i * .75 + .32, 0, .8 + (i == 1) * .45, z - .45, z + .45, 'xXYzZ')
    # two lorries full of cauliflower
    for x, s, c in ((-17, 1, '#d8a21e'), (9, -1, '#2f7d5a')):
        z, C = -37.6, M('smooth', c, .5, .1, .3); q.lod = 0; q.box(C, *sorted((x + s * 2.3, x + s * 4.1)), .6, 2.7, z - 1.1, z + 1.1, 'xXYzZ'); q.box(C, *sorted((x + s * 2.2, x - s * 3.9)), .95, 1.9, z - 1.15, z + 1.15, 'xXzZ'); q.lod = 2; q.box(DARK, *sorted((x + s * 2.6, x + s * 4.13)), 1.75, 2.45, z - 1.12, z + 1.12, 'xXzZ'); q.lod = 0
        q.sign('veg', [(x - 3.8, 1.85, z + 1.1), (x + 2.2, 1.85, z + 1.1), (x + 2.2, 2.25, z), (x - 3.8, 2.25, z)], glow=.5, uv=(.375, 0, .5, 1)); q.sign('veg', [(x + 2.2, 1.85, z - 1.1), (x - 3.8, 1.85, z - 1.1), (x - 3.8, 2.25, z), (x + 2.2, 2.25, z)], glow=.5, uv=(.375, 0, .5, 1)); q.ring(x - 4, z - 1.15, x + 4.1, z + 1.15, 0, 2.3)
        q.lod = 1
        for i in (-2.7, 3.0): q.rod(DARK, (x + s * i, .48, z - 1.12), (x + s * i, .48, z + 1.12), .48, 9)

def dheu():
    """White tower at Karwan Bazar whose floors run round it like waves. The dark house behind is a map house of 15 floors. Origin (2638.4,6202.2), not turned."""
    q = Site('dheu'); P = [(2612, 6181.9), (2632.2, 6176.4), (2646.8, 6180.9), (2650.1, 6191.6), (2656.8, 6204.4), (2664.6, 6227.7), (2647.6, 6235.7), (2644.4, 6233.4), (2638.7, 6216.5), (2624.4, 6208.2), (2618.5, 6200.5)]; r = Round(q, [(x - 2638.4, z - 6202.2) for x, z in P])
    for k in range(1, 16):
        y = k * F; d = .75 + .42 * math.sin(k * .85); e = .75 + .42 * math.sin(k * .85 + .9); q.lod = 0; r.ring(WHITE, d, y - .75, e, y + .8); q.lod = 2; r.ring(WHITE, .02, y - .75, d, y - .75, None, (), (0, -1, 0)); r.ring(WHITE, e, y + .8, .02, y + .8, None, (), (0, 1, 0))
    q.lod = 0; r.sign('dheu', 0, 4, 17, .95, 4.3, 6.6, glow=1.6)

def fold():
    """Blue tower of folded glass on the avenue in Banani: a skin of big mirrors round four map houses of 20 floors. Origin (3751,1482), turned -.1071; the avenue lies at -z."""
    q = Site('fold'); X = [-31.7, -16, 0, 16, 31.4]; Y = [8.2, 22, 37, 52, 67]; BL = [M('smooth', c, .16, .35, .03) for c in ('#2f6fae', '#3b86c4', '#1f5690', '#5a9fd0', '#28659f')]; LINE = M('metal', '#16324c', .5, .4, .2); ZF, ZB = -14.5, 14.6
    d = lambda i, j: ZF - (4.1 if (i + j) % 2 else .5); p = lambda i, j: (X[i], Y[j], d(i, j)); n = 0
    def face(P, look, step=6.4):
        """one mirror with the dark joints of every second floor on it"""
        nonlocal n; q.lod = 0; q.quad(BL[(n * 3 + n // 4) % 5], toward(P, look)); n += 1; q.lod = 2
        m = len(P); a, b, c = (Vector(v) for v in P[:3]); N = (b - a).cross(c - a).normalized(); N = N if N.dot(Vector(look)) > 0 else -N; lo, hi = min(v[1] for v in P), max(v[1] for v in P); k = math.ceil((lo + .3) / step)
        while k * step < hi - .3:
            S = []
            for i in range(m):
                u, v = Vector(P[i]), Vector(P[(i + 1) % m])
                if (u.y - k * step) * (v.y - k * step) < 0: S.append(u.lerp(v, (k * step - u.y) / (v.y - u.y)))
            if len(S) == 2 and (S[0] - S[1]).length > 1: h = Vector((0, .09, 0)); o = N * .035; q.quad(LINE, toward([tuple(S[0] + o - h), tuple(S[1] + o - h), tuple(S[1] + o + h), tuple(S[0] + o + h)], look))
            k += 1
    for j in range(4):
        for i in range(4):
            if (i + j) % 2: face([p(i, j), p(i + 1, j), p(i, j + 1)], (0, 0, -1)); face([p(i + 1, j), p(i + 1, j + 1), p(i, j + 1)], (0, 0, -1))
            else: face([p(i, j), p(i + 1, j), p(i + 1, j + 1)], (0, 0, -1)); face([p(i, j), p(i + 1, j + 1), p(i, j + 1)], (0, 0, -1))
        for i, s in ((0, -1), (4, 1)): face([p(i, j), (X[i], Y[j], 0), (X[i], Y[j + 1], 0), p(i, j + 1)], (s, 0, 0)); face([(X[i], Y[j], 0), (X[i], Y[j], ZB), (X[i], Y[j + 1], ZB), (X[i], Y[j + 1], 0)], (s, 0, 0))
        for a, b in ((0, 2), (2, 4)): face([(X[a], Y[j], ZB), (X[b], Y[j], ZB), (X[b], Y[j + 1], ZB), (X[a], Y[j + 1], ZB)], (0, 0, 1))
    q.lod = 0
    for i in range(4):  # underside of the folds, roof with its edge
        q.quad(WHITE, toward([p(i, 0), p(i + 1, 0), (X[i + 1], Y[0], ZF + 1), (X[i], Y[0], ZF + 1)], DOWN)); q.quad(CONC, toward([p(i, 4), p(i + 1, 4), (X[i + 1], Y[4], ZB), (X[i], Y[4], ZB)], UP)); q.floor(toward([p(i, 4), p(i + 1, 4), (X[i + 1], Y[4], ZB), (X[i], Y[4], ZB)], UP))
    for x in (X[0], X[4]): q.box(CONC, x - .4, x + .4, 0, Y[0], ZF - .3, ZF + 1, 'xXzZ'); q.quad(WHITE, toward([(x, Y[0], ZF + 1), (x, Y[0], ZB), (x * .97, Y[0], ZB), (x * .97, Y[0], ZF + 1)], DOWN))
    q.box(WHITE, X[0], X[4], 7.4, 8.25, ZF - .55, ZF - .1, 'yzxX'); q.back('atr', -30.6, 30.6, 0, 7.4, ZF - .12, glow=1); q.box(DARK, -9, 9, 3.6, 3.95, ZF - 3.4, ZF - .1, 'xXyYz'); q.back('fold', -8, 8, 4.1, 6.7, ZF - .5, glow=1.8)
    for x in (-8.4, 8.4): q.rod(STEEL, (x, 0, ZF - 3.1), (x, 3.6, ZF - 3.1), .14, 6)
    q.lod = 1
    for x in (-20, 20): q.cyl(STEEL, x, 4, Y[4], 2.2, 1.9, 1.9, 10, 't')

def hplaza():
    """Big shop house at the lake's south end: a wide podium of five floors with two towers on it (map houses); bands, shop windows and boards. Origin (4833,3763), not turned."""
    q = Site('hplaza'); O = (4833, 3763); R = [(x - O[0], z - O[1]) for x, z in [(4801.3, 3752.9), (4803.2, 3746.6), (4806.6, 3739.6), (4810.6, 3733.4), (4817.1, 3730.0), (4870.7, 3740.1), (4852.9, 3801.8), (4850.8, 3801.5), (4800.7, 3784.4), (4799.3, 3776.0), (4799.3, 3768.1), (4799.9, 3760.5)]]; r = Round(q, R); PINK = M('smooth', '#dcc3ad', .9, 0, .3)
    q.lod = 0; r.band(PINK, .55, 3.9, 5.0); r.band(PINK, .4, 8.9, 9.7); r.band(WHITE, .7, 15.4, 16.9)
    q.lod = 2; r.band(PINK, .3, 12.3, 12.9); q.lod = 0
    for i, m in ((4, 5), (5, 6), (7, 5)):
        l = r.len(i)
        for k in range(m): a = 1 + k * (l - 2) / m; r.sign('shopw', i, a, a + (l - 2) / m - .5, .1, .15, 3.8, glow=1.3)
    for i, a, b in ((4, 9, 45), (7, 9, 44), (5, 16, 48)): r.sign('hplz', i, a, b, .62, 9.9, 15.2, glow=1.8)
    for i, a in ((4, 2.2), (4, 47), (7, 2.5), (7, 46)): r.sign('ban1' if a < 9 else 'ban2', i, a, a + 5.2, .5, 5.2, 15.2, glow=1.2)
    r.sign('atr', 5, 26, 38, .2, 5.2, 9, glow=1); r.sign('atr', 0, .2, r.len(0) - .2, .1, 5.1, 15.3, glow=.8); r.sign('atr', 10, .2, r.len(10) - .2, .1, 5.1, 15.3, glow=.8)
    c = lambda u, v: (1 + u * .97 - v * .24, 3 + u * .24 + v * .97); t = Round(q, [c(*p) for p in HPT]); q.lod = 0; t.band(WHITE, .7, 49.4, 51.2); t.band(PINK, .45, 33, 33.9); q.lod = 2
    for k in range(7, 15):
        if k != 10: t.ring(PINK, .16, k * F - .32, .16, k * F + .32)
    q.lod = 0
    for u in (-12, 12):
        P = [c(u - 5, -5), c(u + 5, -5), c(u + 5, 5), c(u - 5, 5)]; w = Round(q, P); w.ring(PINK, 0, 51, 0, 55.5); q.quad(CONC, toward([(x, 55.5, z) for x, z in P], UP)); q.quad(REDF, toward([(x * 1, 55.6, z) for x, z in [c(u - 5.6, -5.6), c(u + 5.6, -5.6), c(u + 5.6, 5.6), c(u - 5.6, 5.6)]], UP), two=True)
HPT = [(-22, -20), (-2.5, -20), (-2.5, -13), (2.5, -13), (2.5, -20), (22, -20), (22, 20), (2.5, 20), (2.5, 13), (-2.5, 13), (-2.5, 20), (-22, 20)]

def pinkm():
    """Pink shop house at Gulshan 2: bands of pink stone between bands of glass, a slanting board. Origin (4792,1614.3), not turned."""
    q = Site('pinkm'); r = Round(q, [(x - 4792, z - 1614.3) for x, z in [(4807.7, 1591.3), (4821.0, 1626.8), (4772.0, 1633.3), (4762.7, 1606.7)]]); PK, PD = M('smooth', '#d79a94', .8, 0, .25), M('smooth', '#b96e6c', .8, 0, .25)
    for k in range(1, 8): q.lod = 0 if k % 2 else 2; r.band(PK, .55, k * F - .55, k * F + .75)
    q.lod = 0; r.sign('shopw', 2, .6, 9.6, .08, .1, 2.6, glow=1.3); r.sign('doors', 2, 10, 18, .08, .1, 2.6, glow=1.2); r.sign('shopw', 2, 18.4, 27.6, .08, .1, 2.6, glow=1.3)
    for a in (1, 17, 33): r.sign('shopw', 1, a, a + 15, .08, .1, 2.6, glow=1.2)
    r.pier(PD, 2, 4.6, 2.4, 1.1, 4, 25.4); r.pier(PD, 2, 23.6, 2.4, 1.1, 4, 25.4); r.pier(PD, 1, 46.5, 3, 1.1, 0, 25.4); a, b = r.spot(2, 6.2, .62, 10.4), r.spot(2, 22, .62, 13.2); q.sign('pinkm', (lambda P: P if toward(P, (r.N[2][0], 0, r.N[2][1])) is P else [P[1], P[0], P[3], P[2]])([a, b, (b[0], b[1] + 4, b[2]), (a[0], a[1] + 4, a[2])]), glow=1.8)
    r.sign('pinkm', 1, 8, 38, .62, 16.6, 21.8, glow=1.8); r.sign('ban2', 1, 39.6, 44, .62, 6, 15, glow=1.2)

def banb():
    """Market house in Banani: small shops on three floors, every one with its own board, galleries before them. Origin (3814.6,1518.2), not turned."""
    q = Site('banb'); r = Round(q, [(x - 3814.6, z - 1518.2) for x, z in [(3786.2, 1507.6), (3789.3, 1488.2), (3830.8, 1494.9), (3848.4, 1499.4), (3840.7, 1547.0), (3813.0, 1543.9), (3781.1, 1538.8)]]); RB = M('smooth', '#b5392f', .9, 0, .3)
    for i, m in ((1, 3), (2, 1), (3, 3)):
        l = r.len(i)
        for k in range(m):
            a, b = .4 + k * (l - .8) / m, .4 + (k + 1) * (l - .8) / m; r.sign('shopw', i, a, b - .3, .08, .1, 2.5, glow=1.3)
            for f in range(3): h = ((k * 3 + f * 5 + i) % 4) / 8; q.lod = 0; r.sign('shops', i, a, b - .3, .5, f * F + 2.55, f * F + 3.75, glow=1.4, uv=(h, 0, h + .5, 1))
    q.lod = 0; r.ring(RB, .42, 12.5, .42, 16.9, (0, 1, 2, 3)); r.ring(WHITE, .5, 2.4, .5, 2.52, (1, 2, 3)); r.sign('banb', 1, 6, 36, .55, 12.9, 16.5, glow=1.8); r.sign('banb', 3, 9, 39, .55, 12.9, 16.5, glow=1.8)
    q.lod = 2
    for i in (1, 3):
        for k in range(1, 6): r.pier(WHITE, i, k * r.len(i) / 6, .35, .48, 0, 12.5)

def chst():
    """Gate and board of the chest hospital at Mohakhali. Origin (4209,3278.4), turned -.03 + pi; the lane lies at +z."""
    q = Site('chst'); q.box(WHITE, -9, 9, 3.7, 4.3, 0, 3, 'xXyYZ'); q.floor([(-9, 4.3, 0), (-9, 4.3, 3), (9, 4.3, 3), (9, 4.3, 0)])
    for x in (-8.4, 0, 8.4): q.box(WHITE, x - .22, x + .22, 0, 3.7, 2.4, 2.84, 'xXzZ')
    q.front('chst', -8.6, 8.6, 4.5, 7.1, .3, glow=1.6); q.box(CREAM, -8.8, 8.8, 4.3, 7.3, 0, .28, 'xXY'); q.front('doors', -4, 4, .1, 3.1, .1, glow=1.2)

NMR = [[(1545.0, 8249.4), (1629.1, 8244.8), (1646.6, 8219.7), (1642.7, 8204.5), (1638.0, 8205.7), (1625.6, 8157.1), (1618.1, 8159.0), (1633.3, 8218.3), (1625.4, 8229.0), (1622.9, 8231.1), (1544.2, 8235.4)], [(1536.0, 8249.0), (1524.5, 8249.8), (1523.6, 8247.2), (1447.8, 8252.6), (1448.0, 8255.0), (1424.0, 8256.7), (1410.5, 8229.0), (1448.6, 8189.7), (1487.7, 8149.3), (1495.8, 8157.0), (1425.6, 8229.3), (1433.8, 8246.2)], [(1625.0, 8145.1), (1613.0, 8148.3), (1594.9, 8081.1), (1597.5, 8078.2), (1595.0, 8070.3), (1581.6, 8067.7), (1572.6, 8076.9), (1573.7, 8078.1), (1501.6, 8151.0), (1492.8, 8143.9), (1578.6, 8055.2), (1602.0, 8059.7)]]
NMI = [[(1513.4, 8159.6), (1521.6, 8168.0), (1525.5, 8164.2), (1527.0, 8165.6), (1574.4, 8119.6), (1598.2, 8199.7), (1595.1, 8203.7), (1547.1, 8207.1)], [(1499.6, 8167.0), (1452.5, 8217.0), (1450.8, 8223.4), (1452.6, 8228.3), (1456.3, 8231.3), (1460.8, 8233.1), (1525.8, 8230.0)]]  # the outer sides of the two inner rows
def nmkt():
    """The old market in its triangle: three white arches, small shops along the rows. Origin (1540,8170), not turned."""
    q = Site('nmkt'); O = (1540, 8170); GOLD = M('smooth', '#b8472f', .9, 0, .3); W = M('smooth', '#efeee8', .9, 0, .35)
    def gate(cx, cz, yaw, w=6.6, W2=6.3, H=12.6):
        """arch, mouth along +z of its own; 5 m deep, opening w wide"""
        f = Face(q, cx - O[0], cz - O[1], yaw); D = 2.4; h = w / 2; n = 5; A = [(-h, 0), (-h, 5.2)] + [(-h * math.cos(t) if t < 9 else 0, 5.2 + 4.6 * math.sin(t) ** .8) for t in [i / n * math.pi / 2 for i in range(1, n + 1)]]; A += [(-x, y) for x, y in A[-2::-1]]; dirz = lambda s: (math.sin(yaw) * s, 0, math.cos(yaw) * s); dirx = lambda s: (math.cos(yaw) * s, 0, -math.sin(yaw) * s); q.lod = 0
        for s in (1, -1):
            for x0, x1 in ((-W2, -h), (h, W2)): q.quad(W, toward([f.p(x0, 0, s * D), f.p(x1, 0, s * D), f.p(x1, H, s * D), f.p(x0, H, s * D)], dirz(s)))
            for (a, b), (c, d) in zip(A[1:], A[2:-1]): q.quad(W, toward([f.p(a, b, s * D), f.p(c, d, s * D), f.p(c, H, s * D), f.p(a, H, s * D)], dirz(s)))
            for i in range(1, len(A) - 2):  # raised rim of the arch
                (a, b), (c, d) = A[i], A[i + 1]; e = lambda x, y: (x * 1.13, 5.2 + (y - 5.2) * 1.13); (g, k), (l, m) = e(a, b), e(c, d); q.lod = 2; q.quad(GOLD, toward([f.p(a, b, s * (D + .06)), f.p(c, d, s * (D + .06)), f.p(l, m, s * (D + .06)), f.p(g, k, s * (D + .06))], dirz(s))); q.lod = 0
            P = [f.p(-s * 3, 10.55, s * (D + .1)), f.p(s * 3, 10.55, s * (D + .1)), f.p(s * 3, 12.3, s * (D + .1)), f.p(-s * 3, 12.3, s * (D + .1))]; q.sign('nmkt', P, glow=1.8)
            for x in (-4.85, 4.85): P = [f.p(x - s * 1.1, 3.4, s * (D + .08)), f.p(x + s * 1.1, 3.4, s * (D + .08)), f.p(x + s * 1.1, 8.8, s * (D + .08)), f.p(x - s * 1.1, 8.8, s * (D + .08))]; q.sign('nmv', P, glow=1.4)
        for s in (1, -1): q.quad(W, toward([f.p(s * W2, 0, -D), f.p(s * W2, 0, D), f.p(s * W2, H, D), f.p(s * W2, H, -D)], dirx(s))); q.quad(CREAM, toward([f.p(s * h, 0, -D), f.p(s * h, 0, D), f.p(s * h, 5.2, D), f.p(s * h, 5.2, -D)], dirx(-s)))
        for (a, b), (c, d) in zip(A[1:], A[2:-1]): q.quad(CREAM, toward([f.p(a, b, -D), f.p(c, d, -D), f.p(c, d, D), f.p(a, b, D)], (-(a + c) * .3 * math.cos(yaw), -1, (a + c) * .3 * math.sin(yaw))))
        q.quad(W, toward([f.p(-W2, H, -D), f.p(W2, H, -D), f.p(W2, H, D), f.p(-W2, H, D)], UP))
        for s in (1, -1): q.quad(W, toward([f.p(-2.2, H, s * D), f.p(2.2, H, s * D), f.p(0, H + 1.9, s * D)], dirz(s)), two=True)
        for x0, x1 in ((-W2, -h), (h, W2)):
            C = [f.p(x0, 0, D), f.p(x1, 0, D), f.p(x1, 0, -D), f.p(x0, 0, -D)]
            for a, b in zip(C, C[1:] + C[:1]): q.wall(a[0], a[2], b[0], b[2], 0, H)
    gate(1623.5, 8151, 1.774); gate(1540.5, 8246.6, .05); gate(1489.6, 8145.9, -2.335)
    n = 0
    for R in NMR + NMI:
        r = Round(q, [(x - O[0], z - O[1]) for x, z in R])
        for i in range(r.n - (R in NMI)):
            l = r.len(i); m = int(l // 13)
            if l < 24: continue
            for k in range(m): a = .5 + k * (l - 1) / m; b = a + (l - 1) / m - .5; n += 1; q.lod = 2; r.sign('shopw', i, a, b, .09, .1, 2.35, glow=1.2); q.lod = 0; h = (n * 3 % 4) / 8; r.sign('shops', i, a, b, .5, 2.4, 3.5, glow=1.3, uv=(h, 0, h + .5, 1))

def votb():
    """Round white office house at Agargaon, 14 floors (a map house) with white ribbons and a tall blue bay to the street. Origin (601.8,3204.3), not turned."""
    q = Site('votb'); r = Round(q, [(x - 601.8, z - 3204.3) for x, z in [(585.6, 3226.6), (579.3, 3219.7), (575.3, 3212.3), (574.6, 3201.7), (576.0, 3192.7), (581.2, 3184.9), (589.0, 3179.1), (599.1, 3175.8), (609.6, 3177.5), (617.8, 3182.4), (625.2, 3190.4), (629.2, 3200.0), (629.2, 3210.3), (625.4, 3219.8), (618.4, 3227.1), (609.2, 3231.4), (601.2, 3232.5), (593.7, 3231.1)]]); BL = M('smooth', '#2f7fb8', .16, .3, .04); BAY = (10, 11, 12); REST = [i for i in range(18) if i not in BAY]
    for k in range(1, 15): q.lod = 0 if k % 2 == 0 else 2; r.ring(WHITE, .45, k * F - .7, .45, k * F + .75, REST); q.lod = 2; r.ring(WHITE, .45, k * F + .75, .02, k * F + .75, REST, (), (0, 1, 0)); r.ring(WHITE, .02, k * F - .7, .45, k * F - .7, REST, (), (0, -1, 0))
    q.lod = 0; r.ring(BL, .7, 5.4, .7, 42.5, BAY); r.ring(WHITE, .75, 42.5, .75, 46.6, BAY); r.ring(WHITE, .45, 44, .45, 46.4, REST); r.ring(WHITE, .75, 46.6, 0, 46.6, BAY, (), (0, 1, 0))
    for i, s in ((10, .5), (12, r.len(12) - .5)): r.pier(WHITE, i, s, 1.9, 2.2, 0, 50)
    for k in range(3, 14): q.lod = 2; r.ring(WHITE, .78, k * F - .12, .78, k * F + .12, BAY)
    q.lod = 0; r.sign('votb', 11, .3, r.len(11) - .3, .85, 43, 45.8, glow=1.8); r.sign('doors', 11, 1.4, 9, .2, .1, 3.3, glow=1.2); a, b = r.spot(11, 0, 0), r.spot(11, r.len(11), 0); q.box(WHITE, a[0], a[0] + 6.5, 3.9, 4.6, min(a[2], b[2]), max(a[2], b[2]), 'XyYzZ')
    for z in (a[2] + .5, b[2] - .5): q.cyl(WHITE, a[0] + 6, z, 0, 3.9, .3, .3, 8, ''); q.ring(a[0] + 5.7, z - .3, a[0] + 6.3, z + .3, 0, 3.9)

def sci():
    """Before the science museum at Agargaon: board, a rocket and a globe on their feet. Origin (244.4,3100.7), turned -2.142; the street lies at +z."""
    q = Site('sci'); RED, BLU = M('smooth', '#c23b34', .5, .1, .2), M('smooth', '#2f6fae', .4, .1, .15); q.front('sci', -9, 9, 5.3, 7.8, .35, glow=1.7); q.box(WHITE, -7, 7, 3.7, 4.2, 0, 3.2, 'xXyYZ'); q.front('doors', -4, 4, .1, 3.2, .1, glow=1.2)
    for x in (-6.5, 6.5): q.cyl(WHITE, x, 2.8, 0, 3.7, .25, .25, 7, '')
    x, z = -11.5, 6; q.cyl(CONC, x, z, 0, .5, 2.2, 2.2, 10, 't'); q.cyl(WHITE, x, z, 1.5, 7.5, .95, .95, 10, ''); q.cyl(RED, x, z, 9, 2.6, .95, .05, 10, ''); q.cyl(RED, x, z, 4.6, .7, .98, .98, 10, ''); q.cyl(DARK, x, z, .5, 1, .5, .8, 8, '')
    for i in range(4): a = i * math.pi / 2 + .5; c, s = math.cos(a), math.sin(a); q.quad(RED, [(x + c * .9, 1.5, z + s * .9), (x + c * 2, .5, z + s * 2), (x + c * 2, 1.6, z + s * 2), (x + c * .9, 4, z + s * .9)], two=True)
    q.ring(x - 1.6, z - 1.6, x + 1.6, z + 1.6, 0, 9)
    x, z, R = 11, 5.5, 2.1; q.cyl(CONC, x, z, 0, 1, 1.3, .8, 8, 't'); n = 5
    for i in range(n): a, b = -math.pi / 2 + i * math.pi / n, -math.pi / 2 + (i + 1) * math.pi / n; q.cyl(BLU if i % 2 == 0 else M('smooth', '#4f9a5a', .8, 0, .3), x, z, 3 + R * math.sin(a), R * (math.sin(b) - math.sin(a)), max(.02, R * math.cos(a)), max(.02, R * math.cos(b)), 12, '')
    q.rod(STEEL, (x - 2.7, 1.4, z), (x + 2.7, 4.6, z), .06, 4); q.ring(x - 1.4, z - 1.4, x + 1.4, z + 1.4, 0, 5)

def purb():
    """Old picture house in Mirpur: painted boards of the running films over the doors. Origin (-383.8,-1405.9), turned 1.844; the road lies at +z."""
    q = Site('purb'); YE = M('smooth', '#d9a93a', .9, 0, .4); RE = M('smooth', '#8e2f2a', .9, 0, .4); q.box(YE, -10, 10, 4.2, 14.6, 0, .5, 'xXYZ'); q.box(RE, -10.2, 10.2, 13.6, 15.2, 0, .8, 'xXYyZ'); q.front('film1', -9.2, -.4, 4.8, 11.2, .56, glow=1.3); q.front('film2', .8, 5.6, 4.8, 11.2, .56, glow=1.3); q.front('ban3', 6.4, 9.4, 4.8, 11.2, .56, glow=1.2); q.front('purb', -9.4, 9.4, 11.5, 13.5, .56, glow=1.8)
    q.box(RE, -10, 10, 3.5, 4.1, 0, 3, 'xXyYZ'); q.front('doors', -6, 6, .1, 3.2, .1, glow=1.2)
    for x in (-9.4, -3.2, 3.2, 9.4): q.cyl(CREAM, x, 2.6, 0, 3.5, .22, .22, 7, ''); q.ring(x - .25, 2.35, x + .25, 2.85, 0, 3.5)

def gul2():
    """City market at the circle of Gulshan 2: shops with boards along the side to the circle. Origin (4702.8,1229.1), not turned."""
    q = Site('gul2'); r = Round(q, [(x - 4702.8, z - 1229.1) for x, z in [(4668.8, 1196.2), (4724.8, 1187.1), (4741.4, 1254.4), (4705.5, 1275.1), (4694.9, 1265.4), (4682.2, 1256.2), (4667.5, 1250.3)]]); GR = M('smooth', '#2f7d5a', .8, 0, .3); q.lod = 0
    for i, m in ((0, 4), (1, 5), (2, 3), (3, 1), (4, 1), (5, 1)):
        l = r.len(i)
        for k in range(m):
            a, b = .4 + k * (l - .8) / m, .4 + (k + 1) * (l - .8) / m - .3; r.sign('shopw', i, a, b, .08, .1, 2.5, glow=1.3)
            for f in range(2): h = ((k * 3 + f * 5 + i) % 4) / 8; r.sign('shops', i, a, b, .5, f * F + 2.55, f * F + 3.75, glow=1.4, uv=(h, 0, h + .5, 1))
    r.band(GR, .6, 12.3, 14.2); r.sign('gul2', 2, 8, 34, .66, 8.6, 12.1, glow=1.8); r.sign('gul2', 1, 20, 46, .66, 8.6, 12.1, glow=1.8); r.band(WHITE, .5, 6.9, 7.3); q.lod = 2
    for i in (1, 2):
        for k in range(7): r.pier(GR, i, 2 + k * (r.len(i) - 4) / 6, .5, .5, 7.3, 12.3)

def phb():
    """House of a telephone company near Bashundhara: two wings of glass round a court with a pond, sun slats on them, one flat roof far out over all. Origin (5839.7,-585.1), not turned; the street lies at -z."""
    q = Site('phb'); r = Round(q, [(x - 5839.7, z + 585.1) for x, z in [(5822.3, -592.7), (5856.4, -598.1), (5851.1, -631.9), (5865.3, -633.2), (5869.2, -608.7), (5867.9, -608.1), (5867.4, -607.4), (5867.2, -606.5), (5867.9, -604.8), (5868.6, -604.3), (5869.9, -604.1), (5877.3, -557.3), (5848.6, -552.8), (5845.8, -569.8), (5840.6, -568.9), (5842.5, -556.5), (5829.0, -554.3), (5828.8, -555.3), (5828.3, -556.1), (5827.6, -556.6), (5826.7, -556.8), (5825.0, -556.1), (5824.5, -555.3), (5824.3, -553.6), (5810.8, -551.5), (5800.0, -619.2), (5817.7, -622.0)]]); SL = M('smooth', '#a3764a', .9, 0, .45); TOPY = 7 * F; q.lod = 0
    big = [i for i in range(r.n) if r.len(i) > 12]
    for k in range(1, 8): q.lod = 0 if k % 2 else 2; r.ring(WHITE, .35, k * F - .35, .35, k * F + .3)
    for k in range(1, 7):
        for t in (.3, .5, .7): q.lod = 0 if t == .5 and k % 2 else 2; r.ring(SL, .85, (k + t) * F - .14, .95, (k + t) * F + .14, big)
    q.lod = 0; r.ring(WHITE, 2.6, TOPY + 2.4, 2.6, TOPY + 3.2); r.ring(WHITE, .02, TOPY + 2.4, 2.6, TOPY + 2.4, None, (), (0, -1, 0)); r.ring(CONC, 2.6, TOPY + 3.2, .02, TOPY + 3.2, None, (), (0, 1, 0))
    q.lod = 2
    for i in big:
        m = max(2, int(r.len(i) // 8))
        for k in range(m + 1): r.pier(STEEL, i, .5 + k * (r.len(i) - 1) / m, .3, 1.1, 0, TOPY + 2.4)
    q.lod = 0; c = frame(5839.7, -585.1, 0); W2 = [(5824.5, -611), (5847.5, -614.6), (5849.5, -602), (5826.5, -598.4)]; q.quad(AQUA, toward([(c(x, z)[0], .12, c(x, z)[1]) for x, z in W2], UP)); Round(q, [c(x, z) for x, z in W2]).band(WHITE, .5, 0, .32)
    r.sign('phb', 2, 1, 13.4, 1.15, 5, 8.2, glow=1.8); i = 25; r.sign('phb', i, 1.6, 16.4, 1.15, 5, 8.4, glow=1.8); r.sign('doors', 0, 12, 22, .12, .1, 3, glow=1.2)

def farm():
    """The market corner of Farmgate: two houses full of shop boards, big painted advertisements on them. Origin (2148.8,5446), not turned."""
    q = Site('farm'); O = (2148.8, 5446); n = 0; YE = M('smooth', '#d8b13a', .9, 0, .35)
    for R, E, name in (([(2171.3, 5420.8), (2155.2, 5478.6), (2126.0, 5471.1), (2142.6, 5413.3)], ((0, 5), (3, 2)), 'farm'), ([(2118.9, 5387.5), (2135.9, 5386.8), (2140.9, 5411.5), (2129.7, 5444.4), (2114.6, 5442.8)], ((0, 1), (1, 2), (2, 3)), 'sej')):
        r = Round(q, [(x - O[0], z - O[1]) for x, z in R]); q.lod = 0
        for i, m in E:
            l = r.len(i)
            for k in range(m):
                a, b = .4 + k * (l - .8) / m, .4 + (k + 1) * (l - .8) / m - .3; n += 1; r.sign('shopw', i, a, b, .08, .1, 2.5, glow=1.3)
                for f in range(3): h = ((n * 3 + f * 5) % 4) / 8; r.sign('shops', i, a, b, .5 + .12 * (f % 2), f * F + 2.55, f * F + 3.8, glow=1.5, uv=(h, 0, h + .5, 1))
            r.ring(YE, .5, 10.4, .5, 10.7, (i,))
        if name == 'farm': r.sign('farm', 0, 14, 46, .7, 14.2, 19.4, glow=1.9); r.sign('ad1', 0, 2, 13, .7, 11.2, 18.6, glow=1.4); r.sign('ad1', 0, 47.4, 58.4, .7, 11.2, 18.6, glow=1.4); r.sign('farm', 3, 3, 27, .7, 14.4, 18.4, glow=1.9)
        else: r.sign('ad1', 2, 8, 26, .6, 10.8, 16.8, glow=1.4); r.sign('ban2', 1, 3, 7, .6, 8, 15, glow=1.2); r.sign('ban1', 1, 17, 21, .6, 8, 15, glow=1.2)

JFP = [(5527.8, -810.1), (5717.5, -856.1), (5725.2, -856.2), (5727.2, -853.9), (5741.2, -799.0), (5771.8, -652.2), (5674.3, -629.6), (5578.8, -606.6), (5559.6, -637.3), (5545.6, -669.0), (5533.9, -684.3), (5518.1, -770.8)]; SOUTH, EAST = 5, 4; GLT = M('smooth', '#5f7d8a', .22, .25, .05)
def jfp():
    """The large mall beside Pragati Sarani (its west front is in src/world/kuril_places.js): white panels and blue glass on the other sides, a glass prow in the south, five eight-sided glass tents on the roof with low glass ridges between them. Origin (5644,-731), not turned."""
    O = (5644, -731); q = Site('jfp'); r = Round(q, [(x - O[0], z - O[1]) for x, z in JFP]); H = 9 * F; PAN, JNT, BL, LV, RF = M('smooth', '#e4e2da', 1, 0, .2), M('smooth', '#9aa2a4', 1.2, 0, .2), M('smooth', '#35586c', .2, .3, .05), M('smooth', '#7a4436', .9, 0, .3), M('smooth', '#8d8a82', 1.6, 0, .5)
    side = [i for i in range(r.n) if r.len(i) > 50 and r.N[i][0] > -.5]; q.lod = 0
    r.ring(PAN, 1.25, H - .4, 1.25, H + 1.5, side); r.ring(PAN, 1.25, H + 1.5, .0, H + 1.5, side, (), UP); r.ring(PAN, 0, H - .4, 1.25, H - .4, side, (), DOWN); r.ring(LV, .5, 0, .5, 1.2, side)
    for i in side:
        l = r.len(i); n = max(1, round(l / 33)); w = l / n
        for k in range(n):
            s = (k + .5) * w; q.lod = 0; south = i == SOUTH and k == n - 1
            if south: continue  # the prow stands here
            r.pier(PAN, i, s - w * .3, w * .34, 1.6, 4.6, H + 2.4 + 1.4 * ((k + i) % 2)); r.pier(BL, i, s + w * .14, w * .48, .7, 5.4, H - 1.2); Y = H + 2.4 + 1.4 * ((k + i) % 2); p, e = s - w * .47, s - w * .13; q.quad(PAN, toward([r.spot(i, p, 0, H), r.spot(i, e, 0, H), r.spot(i, e, 0, Y), r.spot(i, p, 0, Y)], (-r.N[i][0], 0, -r.N[i][1]))); q.quad(PAN, toward([r.spot(i, p, 0, Y), r.spot(i, e, 0, Y), r.spot(i, e, 1.6, Y), r.spot(i, p, 1.6, Y)], UP)); q.lod = 2
            for j in range(1, 7): y = 4.6 + j * 3.5; P = [r.spot(i, u, 1.63, y + v) for u, v in ((s - w * .47, 0), (s - w * .13, 0), (s - w * .13, .1), (s - w * .47, .1))]; q.quad(JNT, toward(P, (r.N[i][0], 0, r.N[i][1])))
            for j in range(1, 8): y = 5.4 + j * 2.7; P = [r.spot(i, u, .74, y + v) for u, v in ((s - w * .1, 0), (s + w * .38, 0), (s + w * .38, .12), (s - w * .1, .12))]; q.quad(PAN, toward(P, (r.N[i][0], 0, r.N[i][1])))
            for j in range(1, 5): u = s - w * .1 + j * w * .096; P = [r.spot(i, a, .76, y) for a, y in ((u - .07, 5.4), (u + .07, 5.4), (u + .07, H - 1.2), (u - .07, H - 1.2))]; q.quad(PAN, toward(P, (r.N[i][0], 0, r.N[i][1])))
            q.lod = 0
            if k % 2 == 0: r.sign('ad1' if (k + i) % 4 else 'ban2', i, s - w * .44, s - w * .16, 1.7, 9, 9 + w * .28 * (.75 if (k + i) % 4 else 1.7), glow=1.3)
            r.sign('shopw', i, s - w * .1, s + w * .38, .55, .1, 3.2, glow=1.3)
    # canopy over the pavement on the street side, the prow of glass over the way in
    a = r.R[SOUTH]; b = r.R[(SOUTH + 1) % r.n]; N = r.N[SOUTH]; l = r.len(SOUTH); sp = lambda s, d, y: r.spot(SOUTH, s, d, y)
    m = l - 16.7; W = 13; A, B_, T, D_ = sp(m - W, 1.7, 4.4), sp(m + W, 1.7, 4.4), sp(m, 1.7, H + 9), sp(m, 8.5, 4.4)
    A2, B2 = sp(m - W, 1.7, H - 1), sp(m + W, 1.7, H - 1); D2 = sp(m, 8.5, H - 1); I = sp(m, -26, H + .2)
    q.quad(BL, toward([A, D_, D2, A2], (N[0], .1, N[1]))); q.quad(BL, toward([B_, D_, D2, B2], (N[0], .1, N[1]))); tip = sp(m, 0, H + 8); L_, R_ = sp(m - W - 3, -24, H), sp(m + W + 3, -24, H)
    for P in ((A2, D2, tip), (B2, D2, tip), (A2, tip, L_), (B2, tip, R_), (L_, tip, R_)): P = list(P); c = sum(p[0] for p in P) / 3, sum(p[2] for p in P) / 3; q.quad(BL, toward(P, (.01, 1, .01))); q.floor(toward(P, UP))
    q.lod = 2; [q.rod(STEEL, p, tip, .16, 4) for p in (A2, B2, D2, L_, R_)]; [q.rod(STEEL, p, s, .16, 4) for p, s in ((A, A2), (B_, B2), (D_, D2), (A2, D2), (B2, D2))]
    for f in range(1, 6):
        y = 4.4 + f * (H - 5.4) / 6; q.rod(STEEL, (A[0], y, A[2]), (D_[0], y, D_[2]), .07, 3); q.rod(STEEL, (B_[0], y, B_[2]), (D_[0], y, D_[2]), .07, 3)
    q.lod = 0; q.wall(A[0], A[2], D_[0], D_[2], 4.4, H); q.wall(D_[0], D_[2], B_[0], B_[2], 4.4, H); P = [sp(m - W - 5, 0, 4.2), sp(m + W + 5, 0, 4.2), sp(m + W + 5, 9.5, 4.2), sp(m - W - 5, 9.5, 4.2)]; q.quad(PAN, toward(P, DOWN)); P = [(x, 4.75, z) for x, y, z in P]; q.quad(PAN, toward(P, UP)); q.floor(toward(P, UP))
    for i, j in ((1, 2), (2, 3), (3, 0)): q.quad(PAN, [(P[i][0], 4.2, P[i][2]), (P[j][0], 4.2, P[j][2]), P[j], P[i]], two=True)
    for s in (m - W - 4, m + W + 4): p = sp(s, 8.8, 0); q.cyl(PAN, p[0], p[2], 0, 4.2, .45, seg=8, caps=''); q.ring(p[0] - .4, p[2] - .4, p[0] + .4, p[2] + .4, 0, 4.2)
    r.sign('jfp', SOUTH, m - W - 1, m + W + 1, 9.6, 4.9, 7.9, glow=2)
    r.sign('jfp', EAST, r.len(EAST) / 2 - 15, r.len(EAST) / 2 + 15, 1.9, H + 1.9, H + 5.3, glow=1.8)
    # the roof: tents of glass over the five courts, ridges between them, a pool, houses for the machines
    C = [(x - O[0], z - O[1]) for x, z in ((5655, -744.6), (5596.6, -777.6), (5689, -800.7), (5711, -705), (5616, -682))]
    for n, (x, z) in enumerate(C):
        R = 15.5 if n else 12.5; h0, h1 = H + 1.8, H + (10.5 if n else 8.5); V = [(x + math.cos((k + .5) * math.pi / 4) * R, z + math.sin((k + .5) * math.pi / 4) * R) for k in range(9)]; q.lod = 0
        for k in range(8):
            (a, b), (c, d) = V[k], V[k + 1]; m1 = ((a + c) / 2 - x, 0, (b + d) / 2 - z); q.quad(PAN, toward([(a, H - .1, b), (c, H - .1, d), (c, h0, d), (a, h0, b)], m1)); P = toward([(a, h0, b), (c, h0, d), (x, h1, z)], (m1[0], 9, m1[2])); q.quad(BL if k % 2 else GLT, P); q.floor(P); q.wall(a, b, c, d, H - .1, h0)
        q.lod = 2; [q.rod(PAN, (a, h0, b), (x, h1, z), .14, 4) for a, b in V[:8]]
    q.lod = 0
    for x, z in C[1:]:
        (X, Z) = C[0]; l = math.dist((x, z), (X, Z)); ux, uz = (x - X) / l, (z - Z) / l; g = lambda s, o, y: (X + ux * s - uz * o, y, Z + uz * s + ux * o)
        for o in (-1, 1): P = toward([g(12, o * 3, H + .9), g(l - 14.6, o * 3, H + .9), g(l - 14.6, 0, H + 2.6), g(12, 0, H + 2.6)], (-uz * o, 1, ux * o)); q.quad(GLT, P); q.floor(P); q.quad(PAN, toward([g(12, o * 3, H - .1), g(l - 14.6, o * 3, H - .1), g(l - 14.6, o * 3, H + .9), g(12, o * 3, H + .9)], (-uz * o, 0, ux * o))); p, s = g(12, o * 3, 0), g(l - 14.6, o * 3, 0); q.wall(p[0], p[2], s[0], s[2], H - .1, H + .9)
    t = .235; c, s = math.cos(t), math.sin(t); rot = lambda x, z, a, b: (x - O[0] + a * c + b * s, z - O[1] - a * s + b * c)
    for x, z, w, d, h, mt in ((5679, -768, 14, 10, 4.6, CREAM), (5649, -825, 7, 12, 3, AQUA), (5562, -735, 9, 14, 3.4, PAN), (5738, -752, 8, 16, 3.8, CREAM), (5655, -700, 12, 5, 3, PAN), (5568, -795, 12, 6, 3, CREAM)):
        V = [rot(x, z, a * w, b * d) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for k in range(4): (a, b), (e, f) = V[k], V[(k + 1) % 4]; mx = (a + e) / 2 - (x - O[0]), 0, (b + f) / 2 - (z - O[1]); q.quad(mt, toward([(a, H - .1, b), (e, H - .1, f), (e, H + h, f), (a, H + h, b)], mx)); q.wall(a, b, e, f, H - .1, H + h)
        P = toward([(a, H + h, b) for a, b in V], UP); q.quad(mt, P); q.floor(P)
    V = [rot(5716, -822, a * 9, b * 6) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; q.quad(AQUA, toward([(a, H + .55, b) for a, b in V], UP)); Round(q, V).band(PAN, .8, H - .1, H + .75)
    for x, z, w, d in ((5628, -762, 13, 9), (5712, -760, 12, 8), (5640, -716, 9, 7), (5680, -712, 10, 7), (5588, -720, 13, 9), (5640, -800, 14, 8), (5735, -690, 14, 9), (5590, -815, 22, 6)):
        q.quad(RF, toward([(a, H + .16, b) for a, b in (rot(x, z, a * w, b * d) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)))], UP))
    q.lod = 2
    for x, z, n in ((5735, -676, 5), (5560, -760, 4), (5605, -822, 6), (5668, -824, 4), (5600, -655, 4)):
        for k in range(n): a, b = rot(x, z, k * 4.4 - n * 2.2, 0); q.box(STEEL, a - 1.5, a + 1.5, H, H + 1.7, b - 1.1, b + 1.1, 'xXzZY'); q.ring(a - 1.5, b - 1.1, a + 1.5, b + 1.1, H, H + 1.7)

def arch(w, y0, y1): return [(-w, y0), (w, y0), (w, y1 - w * .75), (w * .55, y1 - w * .2), (0, y1), (-w * .55, y1 - w * .2), (-w, y1 - w * .75)]
def court():
    """The highest court: a long white house with pointed arches on three floors, a tall block in the middle of the east front with a stepped crown and one large white dome; a round hall in the yard behind, a fountain before the steps. Origin (3540.3,8390.2), turned 1.7224: +z to the east, to the garden, +x to the north. The wings are houses of the map."""
    q = Site('court'); L = frame(3540.3, 8390.2, 1.7224); f = Face(q, 0, 0, 0); H = 3 * F; T = H + 1.5; X0, X1 = -62.6, 62.6; WD = M('smooth', '#2a2f33', .5, .1, .15); WH2 = M('smooth', '#d9d8d2', 1, 0, .3)
    for s in (-1, 1):
        a, b = (14, X1) if s > 0 else (X0, -14); f.poly(WHITE, [(a, 0), (b, 0), (b, T), (a, T)], 1.1); q.quad(WHITE, [f.p(a, T, 1.1), f.p(b, T, 1.1), f.p(b, T, -.2), f.p(a, T, -.2)]); q.quad(WHITE, [f.p(b, H, -.2), f.p(a, H, -.2), f.p(a, T, -.2), f.p(b, T, -.2)])
        for y, d in ((3.25, 1.35), (6.45, 1.35), (H + .35, 1.6)): q.lod = 0 if y > 9 else 2; q.box(WH2, a, b, y, y + .28, 1, d, 'zZyY')
        q.lod = 0; n = 9
        for k in range(n):
            x = s * (17.4 + k * 4.3)
            for y in (.35, 3.75, 6.95): f.poly(WD, [(x + u, v) for u, v in arch(1.45, y, y + 2.55)], 1.24)
        q.lod = 0; c = s * 58.2; q.box(WHITE, c - 4.4, c + 4.4, 0, T + 1.6, .5, 2.8, 'xXZYz'); [f.poly(WD, [(c + u, v) for u, v in arch(1.5, y, y + 2.6)], 2.94) for y in (.35, 3.75, 6.95)]; onion(q, WHITE, c, .6, T + 1.6, 1.5, 8); q.wall(a, 1.1, b, 1.1, 0, T); q.ring(c - 4.4, 0, c + 4.4, 2.8, 0, T + 1.6)
    # the middle: steps, three tall portals, the stepped crown, the drum with its lights, the dome
    q.box(WHITE, -14, 14, 0, 13.4, -1, 7, 'xXZ'); flat(q, WH2, -14, 14, -12, 7, 13.4); q.box(WHITE, -14, 14, H, 13.4, -12, -11.9, 'z'); q.box(WHITE, -14, -13.9, H, 13.4, -12, -1, 'x'); q.box(WHITE, 13.9, 14, H, 13.4, -12, -1, 'X'); q.ring(-14, -12, 14, 7, H if False else 0, 13.4)
    for y0, y1, e in ((12.7, 13.1, .4), (13.4, 14.3, .1)): q.box(WH2 if e > .2 else WHITE, -14 - e, 14 + e, y0, y1, 7 - .3, 7 + e, 'zZyY'); [q.box(WH2 if e > .2 else WHITE, min(s * (14 - .3), s * (14 + e)), max(s * (14 - .3), s * (14 + e)), y0, y1, -12, 7 + e, 'xXyY') for s in (-1, 1)]
    for x, w, h in ((0, 2.5, 10.6), (-6.6, 1.9, 8.6), (6.6, 1.9, 8.6), (-11.4, 1.1, 6.4), (11.4, 1.1, 6.4)): P = [(x + u, v) for u, v in arch(w, 1.05, h)]; f.poly(CREAM, [(x + (u - x) * 1.2, 1.05 + (v - 1.05) * 1.05) for u, v in P], 7.1); f.poly(WD, P, 7.25)
    for k in range(6): q.box(WH2, -10 - (5 - k) * .4, 10 + (5 - k) * .4, 0 if k == 0 else k * .175, (k + 1) * .175, 7, 7 + (6 - k) * .42, 'ZYxX')
    q.floor([(-12, 0, 9.6), (12, 0, 9.6), (12, 1.05, 7), (-12, 1.05, 7)])
    q.box(WHITE, -9.4, 9.4, 13.4, 17.4, -10.6, 5, 'xXzZ'); flat(q, WH2, -9.4, 9.4, -10.6, 5, 17.4); q.ring(-9.4, -10.6, 9.4, 5, 13.4, 17.4)
    for x in (-6.4, -3.2, 0, 3.2, 6.4): f.poly(WD, [(x + u, v) for u, v in arch(.95, 14, 16.8)], 5.16)
    for a, r, cx, cz in ((math.pi / 2, 9.4, 0, -2.8), (-math.pi / 2, 9.4, 0, -2.8)): g = Face(q, r * math.sin(a), -2.8, a); [g.poly(WD, [(x + u, v) for u, v in arch(.95, 14, 16.8)], .16) for x in (-4.8, -1.6, 1.6, 4.8)]
    cz = -2.8; R = 6.7; V = [(math.sin((k + .5) * math.pi / 4) * R, cz + math.cos((k + .5) * math.pi / 4) * R) for k in range(9)]
    for k in range(8):
        a = (k + 1) * math.pi / 4; g = Face(q, math.sin(a) * R * .9239, cz + math.cos(a) * R * .9239, a); w = R * math.sin(math.pi / 8); g.poly(WHITE, [(-w, 17.4), (w, 17.4), (w, 21.2), (-w, 21.2)], 0); g.poly(WD, [(u, v) for u, v in arch(1.05, 18, 20.7)], .16); g.poly(WH2, [(-w - .2, 20.9), (w + .2, 20.9), (w + .2, 21.5), (-w - .2, 21.5)], .3); q.wall(*V[k], *V[k + 1], 17.4, 21.4)
    disc_roof(q, WH2, V, 21.35); onion(q, WHITE, 0, cz, 21.3, 6.2, 14); q.ring(-4.4, cz - 4.4, 4.4, cz + 4.4, 21.4, 27)
    for x, z in ((-11.8, 4.6), (11.8, 4.6), (-11.8, -9.6), (11.8, -9.6)): q.box(WHITE, x - 1.3, x + 1.3, 13.4, 16, z - 1.3, z + 1.3, 'xXzZ'); q.ring(x - 1.3, z - 1.3, x + 1.3, z + 1.3, 13.4, 16); onion(q, WHITE, x, z, 16, 1.55, 8)
    # the other sides, plainer
    r = Round(q, [L(*p) for p in [(3530.8, 8328.1), (3549.8, 8452.3), (3529.1, 8450.6), (3476.8, 8459.3), (3463, 8471), (3446, 8468.5), (3441.3, 8450.3), (3432.8, 8452.2), (3425, 8354), (3434, 8341.5), (3449.6, 8346.4), (3508.7, 8336.6)]]); O_ = [i for i in range(1, r.n) if r.len(i) > 20]; q.lod = 0; r.ring(WHITE, .3, H - .2, .3, H + 1, range(1, r.n)); q.lod = 2
    for y in (3.2, 6.4): r.ring(WH2, .25, y - .1, .25, y + .25, range(1, r.n))
    for i in O_:
        n = int(r.len(i) // 4.6)
        for k in range(n):
            for y in (.35, 3.7, 6.9): P = [r.spot(i, (k + .5) * r.len(i) / n + u, .5, v) for u, v in arch(1.35, y, y + 2.45)]; q.quad(WD, toward(P, (r.N[i][0], 0, r.N[i][1])))
    # the round hall in the yard
    x, z = L(3506.5, 8395.5); q.lod = 0; q.cyl(WHITE, x, z, 0, 12.6, 10.8, seg=20, caps=''); C = [(x + math.sin(k * math.pi / 10) * 11.3, z + math.cos(k * math.pi / 10) * 11.3) for k in range(21)]; disc_roof(q, WH2, C, 12.6); [q.wall(*C[k], *C[k + 1], 0, 12.6) for k in range(20)]; q.lod = 2
    for k in range(20): a = (k + .5) * math.pi / 10; g = Face(q, x + math.sin(a) * 10.72, z + math.cos(a) * 10.72, a); g.poly(WD, [(-1, .8), (1, .8), (1, 11.6), (-1, 11.6)], .03)
    # the fountain in the garden
    x, z = L(3578, 8384); q.lod = 0; q.cyl(WHITE, x, z, 0, .7, 7.6, seg=20, caps=''); q.cyl(WHITE, x, z, .02, .7, 7.0, seg=20, caps=''); q.cyl(AQUA, x, z, .1, .5, 7.02, seg=20, caps='t'); A = [(x + math.sin(k * math.pi / 10), z + math.cos(k * math.pi / 10)) for k in range(21)]
    for k in range(20): (a, b), (c, d) = [((p[0] - x), (p[1] - z)) for p in (A[k], A[k + 1])]; q.quad(WHITE, toward([(x + a * 7, .7, z + b * 7), (x + c * 7, .7, z + d * 7), (x + c * 7.6, .7, z + d * 7.6), (x + a * 7.6, .7, z + b * 7.6)], UP)); q.wall(x + a * 7.6, z + b * 7.6, x + c * 7.6, z + d * 7.6, 0, .7)
    q.cyl(WHITE, x, z, .4, 1.5, .6, .4, seg=8, caps=''); q.cyl(WHITE, x, z, 1.5, 1.9, .5, 1.9, seg=12, caps='t'); q.lod = 2; J = M('smooth', '#e3f3f8', .3, 0, 0)
    for k in range(10): a = k * math.pi / 5; p = lambda t, y: (x + math.sin(a) * t, y, z + math.cos(a) * t); q.rod(J, p(5.6, .5), p(4.4, 2.6), .05, 3); q.rod(J, p(4.4, 2.6), p(3.2, 2.9), .05, 3); q.rod(J, p(3.2, 2.9), p(2, .6), .05, 3)

def stamb():
    """The tower of light in the old race course: a thin square tower of stacked glass, 43 m, at the end of a long white terrace in the lake; a round pit with a ring of water, a wall of burnt clay. Origin (3038.2,8133.5), not turned."""
    q = Site('stamb'); O = (3038.2, 8133.5); R = [(x - O[0], z - O[1]) for x, z in [(2993.1, 7996.4), (3023.2, 8156.8), (3061.5, 8149.6), (3031.5, 7989.3)]]; MB = M('smooth', '#c9c6bd', 1.4, 0, .45); area(q, MB, R, .3); r = Round(q, R); r.ring(CONC, 0, -.4, 0, .3)
    q.lod = 2; J = M('smooth', '#b9b7b0', 1.4, 0, .4); ux, uz = (3023.2 - 2993.1) / 163.2, (8156.8 - 7996.4) / 163.2; P = lambda a, b, y: (2993.1 - O[0] + ux * a + uz * b, y, 7996.4 - O[1] + uz * a - ux * b)
    for k in range(1, 20): q.quad(J, toward([P(k * 8.15 - .06, .4, .33), P(k * 8.15 + .06, .4, .33), P(k * 8.15 + .06, 38.6, .33), P(k * 8.15 - .06, 38.6, .33)], UP))
    q.lod = 0; w = 2.6; n = 8; h = 43 / n
    for a in range(4):
        f = Face(q, math.sin(a * math.pi / 2) * w, math.cos(a * math.pi / 2) * w, a * math.pi / 2)
        for k in range(n): q.sign('beam', [f.p(-w, .3 + k * h), f.p(w, .3 + k * h), f.p(w, .3 + k * h + h), f.p(-w, .3 + k * h + h)], glow=1.5)
    q.ring(-w, -w, w, w, 0, 43.3); q.box(STEEL, -w, w, 43.2, 43.4, -w, w, 'Y'); q.lod = 2; [q.rod(STEEL, (x, .3, z), (x, 43.6, z), .09, 4) for x in (-w, w) for z in (-w, w)]
    q.lod = 0; q.box(MB, -5, 5, .3, .75, -5, 5, 'xXzZY'); q.floor([(-5, .75, 5), (5, .75, 5), (5, .75, -5), (-5, .75, -5)])
    x, _, z = P(88, 19.5, 0); q.cyl(MB, x, z, .3, 1.1, 8.4, seg=20, caps=''); q.cyl(MB, x, z, .32, 1.1, 7.8, seg=20, caps=''); q.cyl(AQUA, x, z, .3, .62, 7.82, seg=20, caps='t'); V = [(math.sin(k * math.pi / 10), math.cos(k * math.pi / 10)) for k in range(21)]
    for (a, b), (c, d) in zip(V, V[1:]): q.quad(MB, toward([(x + a * 7.8, 1.1, z + b * 7.8), (x + c * 7.8, 1.1, z + d * 7.8), (x + c * 8.4, 1.1, z + d * 8.4), (x + a * 8.4, 1.1, z + b * 8.4)], UP)); q.wall(x + a * 8.4, z + b * 8.4, x + c * 8.4, z + d * 8.4, .3, 1.1)
    CL = M('smooth', '#b5623f', 1.4, 0, .6); A, B, C, D = [P(a, b, 0) for a, b in ((10, 1), (62, 1), (62, 1.7), (10, 1.7))]
    for (a, _, b), (c, _, d) in ((A, B), (B, C), (C, D), (D, A)): m = ((a + c) / 2 - (A[0] + C[0]) / 2, 0, (b + d) / 2 - (A[2] + C[2]) / 2); q.quad(CL, toward([(a, .3, b), (c, .3, d), (c, 3.9, d), (a, 3.9, b)], m)); q.wall(a, b, c, d, .3, 3.9)
    q.quad(MB, toward([(v[0], 3.9, v[2]) for v in (A, B, C, D)], UP))

def doyel():
    """The two magpie robins on the crossing in front of the round-arched red college hall: black and white birds with raised wings on a white foot in a round basin. Origin (3218,8738), not turned."""
    q = Site('doyel'); BK, WT, TQ = M('smooth', '#1f2226', .5, .05, .15), M('smooth', '#efeee9', .8, 0, .15), M('smooth', '#4fb3b0', .7, 0, .25); q.cyl(TQ, 0, 0, 0, .75, 8.2, seg=20, caps=''); q.cyl(WT, 0, 0, .75, 1.0, 8.35, seg=20, caps=''); q.cyl(WT, 0, 0, .3, 1.0, 7.7, seg=20, caps=''); q.cyl(AQUA, 0, 0, .1, .72, 7.72, seg=20, caps='t'); V = [(math.sin(k * math.pi / 10), math.cos(k * math.pi / 10)) for k in range(21)]
    for (a, b), (c, d) in zip(V, V[1:]): q.quad(WT, toward([(a * 7.7, 1, b * 7.7), (c * 7.7, 1, d * 7.7), (c * 8.35, 1, d * 8.35), (a * 8.35, 1, b * 8.35)], UP)); q.wall(a * 8.35, b * 8.35, c * 8.35, d * 8.35, 0, 1)
    q.cyl(WT, 0, 0, .5, 1.5, 2.6, 3.4, seg=12, caps='t'); q.cyl(WT, 0, 0, 1.5, 2.5, 1.7, 1.3, seg=10, caps='t'); q.ring(-2.2, -2.2, 2.2, 2.2, .5, 5)
    def tube(mat, P, n=7):
        """Rounded body through points (x, y, z, radius)."""
        V, G = [], []
        for x, y, z, r, tx, tz in P: V += [(x - tz * math.cos(k / n * 6.28318) * r, y + math.sin(k / n * 6.28318) * r, z + tx * math.cos(k / n * 6.28318) * r) for k in range(n)]
        for i in range(len(P) - 1): G += [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for k in range(n)]
        c = P[len(P) // 2]
        for g in G: m = [sum(V[i][j] for i in g) / 4 for j in range(3)]; a = P[min(range(len(P)), key=lambda i: math.dist(P[i][:3], m))]; q.quad(mat, toward([V[i] for i in g], (m[0] - a[0], m[1] - a[1], m[2] - a[2])))
    def blade(mat, P, W, o=(0, 0, 0)):
        for (a, u), (b, v) in zip(zip(P, W), zip(P[1:], W[1:])): q.quad(mat, [(a[0] - u[0] + o[0], a[1] - u[1] + o[1], a[2] - u[2] + o[2]), (a[0] + u[0] + o[0], a[1] + u[1] + o[1], a[2] + u[2] + o[2]), (b[0] + v[0] + o[0], b[1] + v[1] + o[1], b[2] + v[2] + o[2]), (b[0] - v[0] + o[0], b[1] - v[1] + o[1], b[2] - v[2] + o[2])], two=True)
    for t, ox, oz in ((.35, .2, 1.05), (3.6, -.2, -1.05)):
        c, s = math.cos(t), math.sin(t); g = lambda a, y, b: (ox + a * c - b * s, y, oz + a * s + b * c)
        tube(BK, [(*g(a, y, 0), r, c, s) for a, y, r in ((-2.0, 3.3, .3), (-1.1, 3.0, .72), (0, 2.95, .92), (1.1, 3.35, .72), (1.8, 3.95, .5), (2.25, 4.1, .3), (2.9, 4.0, .03))]); tube(WT, [(*g(a, y, 0), r, c, s) for a, y, r in ((-1.3, 2.62, .3), (-.2, 2.45, .7), (.9, 2.85, .5), (1.2, 3.1, .1))])
        blade(BK, [g(-1.7, 3.2, 0), g(-2.7, 4.1, 0), g(-3.3, 5.3, 0), g(-3.5, 6.4, 0)], [(s * -k, 0, c * k) for k in (.35, .5, .42, .1)]); blade(WT, [g(-1.75, 3.35, 0), g(-2.62, 4.15, 0), g(-3.2, 5.3, 0)], [(s * -k, 0, c * k) for k in (.12, .2, .12)], (0, .06, 0))
        for e in (-1, 1): Q = [g(.1, 3.2, e * .7), g(-.1, 4.5, e * 1.5), g(-.5, 5.9, e * 2.1), g(-1.2, 7.3, e * 2.3)]; blade(BK, Q, [(c * k, 0, s * k) for k in (.8, 1.0, .75, .08)]); blade(WT, Q[:3], [(c * k, 0, s * k) for k in (.2, .3, .18)], (e * -s * -.05, 0, e * c * -.05)); blade(WT, Q[:3], [(c * k, 0, s * k) for k in (.2, .3, .18)], (e * -s * .05, 0, e * c * .05))

def stad():
    """The stadium at the airport road in Banani: an oval bowl of seven steps with painted seats, a red track round the pitch, a long house with the seats of honour in the west with a passage through it, two gates at the ends, four masts of light. Origin (3614.9,146.9), turned -.1535; -x is the road, +z the south."""
    q = Site('stad'); K = 7; Y0, DY = .9, .84; GR, GR2 = M('smooth', '#b3aea2', 1.4, 0, .5), M('smooth', '#8e897e', 1.5, 0, .5); SEAT = [M('smooth', c, .8, 0, .4) for c in ('#3b6ea6', '#c9a03a', '#a8463a', '#4b8a5c')]; TR = M('smooth', '#7f3f30', 1.8, 0, .5); LINE = M('smooth', '#e6e2d8', 1.2, 0, .3); OCH, BRO = M('smooth', '#d6b67c', 1, 0, .35), M('smooth', '#7d4a34', 1, 0, .4)
    ZW = [-62, -46.5, -31, -5, 5, 31, 46.5, 62]; ZE = [62 - 15.5 * i for i in range(9)]; N = 11
    def oval(w, l):  # west side down, south end, east side up, north end
        e = l - 62; return [(-w, z) for z in ZW] + [(-math.cos(i * math.pi / N) * w, 62 + math.sin(i * math.pi / N) * e) for i in range(1, N)] + [(w, z) for z in ZE] + [(math.cos(i * math.pi / N) * w, -62 - math.sin(i * math.pi / N) * e) for i in range(1, N)]
    I, O = oval(55, 93), oval(69, 106); n = len(I); mid = 7 + N // 2; mid2 = 7 + N + 8 + N // 2; GAP = {3, mid, mid2}; at = lambda k, u: (I[k % n][0] + (O[k % n][0] - I[k % n][0]) * u, I[k % n][1] + (O[k % n][1] - I[k % n][1]) * u); TOP = Y0 + DY * (K - 1)
    for k in range(n):
        if k in GAP: continue
        c = SEAT[(k // 3) % 4]
        for j in range(K):
            a, b, d, e = at(k, j / K), at(k + 1, j / K), at(k + 1, (j + 1) / K), at(k, (j + 1) / K); y = Y0 + DY * j; m = (-(a[0] + b[0]) / 2, 0, -(a[1] + b[1]) / 2)
            q.lod = 0; q.quad(c if j else GR, toward([(a[0], y - (DY if j else Y0), a[1]), (b[0], y - (DY if j else Y0), b[1]), (b[0], y, b[1]), (a[0], y, a[1])], m)); q.quad(c if j else GR, toward([(a[0], y, a[1]), (b[0], y, b[1]), (d[0], y, d[1]), (e[0], y, e[1])], UP))
        a, b, d, e = at(k, 0), at(k + 1, 0), at(k + 1, 1), at(k, 1); q.floor([(a[0], Y0, a[1]), (b[0], Y0, b[1]), (d[0], TOP + .1, d[1]), (e[0], TOP + .1, e[1])])
        o = lambda P, y0, y1: toward([(P[0][0], y0, P[0][1]), (P[1][0], y0, P[1][1]), (P[1][0], y1, P[1][1]), (P[0][0], y1, P[0][1])], ((P[0][0] + P[1][0]) / 2, 0, (P[0][1] + P[1][1]) / 2)); q.quad(OCH, o((e, d), 0, TOP + 1.2)); q.quad(GR, [*reversed(o((e, d), TOP - .1, TOP + 1.2))]); q.wall(*e, *d, 0, TOP + 1.2); q.wall(*a, *b, 0, Y0 - .15)
        q.lod = 2; f1, f2 = at(k, 1.02), at(k + 1, 1.02); q.quad(BRO, o((f1, f2), 2.7, 3.3)); q.quad(BRO, o((f1, f2), TOP + .7, TOP + 1.25)); q.lod = 0
        l = math.dist(e, d); m = max(2, round(l / 5)); an = math.atan2((e[0] + d[0]) / 2, (e[1] + d[1]) / 2)
        for i in range(m): t = i / m; x, z = e[0] + (d[0] - e[0]) * t, e[1] + (d[1] - e[1]) * t; r = math.hypot(x, z); x2, z2 = x + x / r * .7, z + z / r * .7; ux, uz = (d[0] - e[0]) / l * .25, (d[1] - e[1]) / l * .25; q.lod = 2; q.quad(GR, toward([(x2 - ux, 0, z2 - uz), (x2 + ux, 0, z2 + uz), (x2 + ux, TOP + .6, z2 + uz), (x2 - ux, TOP + .6, z2 - uz)], (x, 0, z))); q.lod = 0
    for g in GAP:  # cheeks of the gaps, posts and a board over the two gates
        for k, w in ((g, 1), (g + 1, -1)):
            a, b = at(k, 0), at(k, 1); u = at(g + (w > 0), .5); m = (u[0] - (a[0] + b[0]) / 2, 0, u[1] - (a[1] + b[1]) / 2); q.quad(OCH, toward([(a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], TOP, b[1]), (a[0], Y0, a[1])], m)); q.wall(*a, *b, 0, TOP + 1.2)
            if g != 3: x, z = at(k, 1.03); q.box(OCH, x - .9, x + .9, 0, 9, z - .9, z + .9, 'xXzZY'); q.box(BRO, x - 1, x + 1, 7.8, 8.3, z - 1, z + 1, 'xXzZyY'); q.ring(x - .9, z - .9, x + .9, z + .9, 0, 9)
        if g != 3: (x0, z0), (x1, z1) = at(g, 1.03), at(g + 1, 1.03); a, b = min(x0, x1), max(x0, x1); s = 1 if z0 > 0 else -1; q.box(OCH, a, b, 5.6, 7.7, z0 - .3, z0 + .3, 'zZyY'); (q.front if s > 0 else q.back)('stad', a + 2.6, b - 2.6, 5.65, 7.65, z0 + s * .34, glow=1.4)
    # track, pitch and their lines
    A, B = oval(48, 88), oval(39.5, 79.5)
    for k in range(n): a, b, c, d = A[k], A[(k + 1) % n], B[(k + 1) % n], B[k]; q.quad(TR, toward([(a[0], .07, a[1]), (b[0], .07, b[1]), (c[0], .07, c[1]), (d[0], .07, d[1])], UP))
    q.lod = 2
    for i in range(1, 7):
        w = 48 - 8.5 * i / 7; U, V = oval(w + .06, 40 + w + .06), oval(w - .06, 40 + w - .06)
        for k in range(n): a, b, c, d = U[k], U[(k + 1) % n], V[(k + 1) % n], V[k]; q.quad(LINE, toward([(a[0], .1, a[1]), (b[0], .1, b[1]), (c[0], .1, c[1]), (d[0], .1, d[1])], UP))
    def ln(x0, z0, x1, z1): q.box(LINE, min(x0, x1) - .07, max(x0, x1) + .07, .03, .05, min(z0, z1) - .07, max(z0, z1) + .07, 'Y')
    W, L_ = 32, 50
    for s in (-1, 1):
        ln(s * W, -L_, s * W, L_); ln(-W, s * L_, W, s * L_); ln(-20, s * (L_ - 16.5), 20, s * (L_ - 16.5)); ln(-9, s * (L_ - 5.5), 9, s * (L_ - 5.5)); [ln(t * 20, s * (L_ - 16.5), t * 20, s * L_) for t in (-1, 1)]; [ln(t * 9, s * (L_ - 5.5), t * 9, s * L_) for t in (-1, 1)]
        for t in (-1, 1): q.rod(WHITE, (t * 3.66, 0, s * L_), (t * 3.66, 2.5, s * L_), .07, 5); q.rod(WHITE, (t * 3.66, 2.5, s * L_), (t * 3.66, .05, s * (L_ + 2)), .04, 3)
        q.rod(WHITE, (-3.66, 2.5, s * L_), (3.66, 2.5, s * L_), .07, 5); q.rod(WHITE, (-3.66, .05, s * (L_ + 2)), (3.66, .05, s * (L_ + 2)), .04, 3)
    ln(-W, 0, W, 0); C = [(math.sin(i * math.pi / 12), math.cos(i * math.pi / 12)) for i in range(25)]
    for (a, b), (c, d) in zip(C, C[1:]): q.quad(LINE, toward([(a * 9.2, .05, b * 9.2), (c * 9.2, .05, d * 9.2), (c * 9.05, .05, d * 9.05), (a * 9.05, .05, b * 9.05)], UP))
    q.lod = 0
    # the house in the west: three floors, a deep roof over the seats of honour, a passage in the middle
    X0, X1, HB = -80, -69, 10.8
    for z0, z1, y0 in ((-34, -5, 0), (5, 34, 0), (-5, 5, 5.2)):
        q.quad(OCH, [(X0, y0, z0), (X0, y0, z1), (X0, HB, z1), (X0, HB, z0)]); q.quad(OCH, [(X1, max(y0, TOP), z1), (X1, max(y0, TOP), z0), (X1, HB, z0), (X1, HB, z1)]); q.wall(X0, z0, X0, z1, y0, HB); q.wall(X1, z0, X1, z1, y0, HB)
        for z, w in ((z0, -1), (z1, 1)):
            if y0 == 0: q.quad(OCH, toward([(X0, 0, z), (X1, 0, z), (X1, HB, z), (X0, HB, z)], (0, 0, w))); q.wall(X0, z, X1, z, 0, HB)
        if y0: q.quad(GR2, toward([(X0, y0, z0), (X1, y0, z0), (X1, y0, z1), (X0, y0, z1)], DOWN))
    q.quad(GR2, [(X0, HB, 34), (X1, HB, 34), (X1, HB, -34), (X0, HB, -34)]); q.floor([(X0, HB, 34), (X1, HB, 34), (X1, HB, -34), (X0, HB, -34)])
    for y in (3.3, 6.9): q.box(CREAM, X0 - .5, X0, y, y + .5, -34, 34, 'xyYzZ')
    q.box(BRO, X0 - .7, X0, HB - .5, HB + .8, -34.4, 34.4, 'xyYzZ'); q.quad(BRO, [(X0, HB, 34.4), (X0, HB, -34.4), (X0, HB + .8, -34.4), (X0, HB + .8, 34.4)])
    for i in range(10):
        for s in (-1, 1):
            z = s * (6.3 + i * 2.85)
            for y in (.9, 4.3, 7.8): q.quad(DARK, [(X0 - .06, y, z - 1.05), (X0 - .06, y, z + 1.05), (X0 - .06, y + 1.9, z + 1.05), (X0 - .06, y + 1.9, z - 1.05)])
    q.sign('stad', [(X0 - .75, HB + .9, -9), (X0 - .75, HB + .9, 9), (X0 - .75, HB + 4.1, 9), (X0 - .75, HB + 4.1, -9)], glow=1.7); q.quad(GR2, [(X0 - .6, HB + .9, 9), (X0 - .6, HB + .9, -9), (X0 - .6, HB + 4.1, -9), (X0 - .6, HB + 4.1, 9)])
    RT = M('tin', '#dfe2e0', .7, .1, .3); q.quad(RT, [(-71, 11.6, 33), (-56.5, 13.2, 33), (-56.5, 13.2, -33), (-71, 11.6, -33)]); q.quad(GR, [(-56.5, 13.1, 33), (-71, 11.5, 33), (-71, 11.5, -33), (-56.5, 13.1, -33)]); q.box(BRO, -56.6, -56.3, 12.7, 13.4, -33, 33, 'xXyYzZ'); q.floor([(-71, 11.6, 33), (-56.5, 13.2, 33), (-56.5, 13.2, -33), (-71, 11.6, -33)])
    for i in range(8): z = -32 + i * 64 / 7; q.rod(STEEL, (-69.4, HB, z), (-69.4, 11.8, z), .12, 4); q.lod = 2; q.rod(STEEL, (-69.4, TOP + 1.5, z), (-57.5, 12.9, z), .09, 4); q.lod = 0
    # masts of light
    for sx in (-1, 1):
        for sz in (-1, 1):
            x, z = sx * 70, sz * 84; q.box(GR, x - 1.6, x + 1.6, 0, .8, z - 1.6, z + 1.6, 'xXzZY'); q.ring(x - 1.2, z - 1.2, x + 1.2, z + 1.2, 0, 30)
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): q.rod(STEEL, (x + a * 1.2, .8, z + b * 1.2), (x + a * .55, 32, z + b * .55), .11, 4)
            q.lod = 2
            for i in range(9):
                y, w, w2 = .8 + i * 3.46, 1.2 - i * .072, 1.2 - (i + 1) * .072
                for a, b, c, d in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)): q.rod(STEEL, (x + a * w, y, z + b * w), (x + c * w2, y + 3.46, z + d * w2), .05, 3)
            q.lod = 0; f = Face(q, x, z, math.atan2(-sx * 70, -sz * 60)); f.poly(DARK, [(3.6, 31.6), (-3.6, 31.6), (-3.6, 37), (3.6, 37)], .5); f.poly(M('smooth', '#f4f3e6', .3, 0, 0), [(-3.6, 31.6), (3.6, 31.6), (3.6, 37), (-3.6, 37)], .7); q.lod = 2; [f.poly(DARK, [(-3.6, y), (3.6, y), (3.6, y + .16), (-3.6, y + .16)], .74) for y in (32.6, 33.7, 34.8, 35.9)]; [f.poly(DARK, [(u - .08, 31.6), (u + .08, 31.6), (u + .08, 37), (u - .08, 37)], .74) for u in (-2.4, -1.2, 0, 1.2, 2.4)]; q.lod = 0

def gaus():
    """The brick mosque at Mohakhali: tall pointed arches on every side with cream edges, a cream dome and a tall square minaret of brick. Origin (4113,2892), not turned. The body is a house of the map."""
    q = Site('gaus'); BR, IN, CR = M('brick', '#b06a55', 1.1, 0, .35), M('smooth', '#4b2a22', 1.2, 0, .4), M('smooth', '#e9dfc9', 1, 0, .3); O = (4113, 2892); r = Round(q, [(x - O[0], z - O[1]) for x, z in [(4082.7, 2874.1), (4145.1, 2874.6), (4144.9, 2908.8), (4118.5, 2908.6), (4118.5, 2916.6), (4094.3, 2916.5), (4092.2, 2910.5), (4082.4, 2910.5)]]); H = 3 * F
    r.ring(BR, .35, -.2, .35, H + .9); r.band(CR, .6, H - .5, H + .5); r.ring(BR, -.05, H, -.05, H + .9, look=None); r.ring(BR, .35, H + .9, -.05, H + .9, look=UP)
    for i in range(r.n):
        l = r.len(i)
        if l < 7: continue
        n = max(1, round(l / 5.4)); N = (r.N[i][0], 0, r.N[i][1])
        for k in range(n):
            s = (k + .5) * l / n
            for mt, d, w, y0, y1 in ((CR, .42, 1.95, .05, H - 1.05), (IN, .5, 1.65, .05, H - 1.45)): q.quad(mt, toward([r.spot(i, s + u, d, v) for u, v in arch(w, y0, y1)], N))
            q.lod = 2; q.sign('garch', P if (P := [r.spot(i, s - 1.2, .56, .1), r.spot(i, s + 1.2, .56, .1), r.spot(i, s + 1.2, .56, 5.2), r.spot(i, s - 1.2, .56, 5.2)]) is toward(P, N) else [P[1], P[0], P[3], P[2]], glow=.9); q.lod = 0
            if k: r.pier(BR, i, k * l / n, .8, .75, 0, H - .5)
    # steps before the front in the south
    for k in range(4): q.box(CR, 4094.3 - O[0], 4118.5 - O[0], 0, .17 * (4 - k), 24.8, 25.3 + .45 * k, 'xXZY')
    # courtyard dome, the small ones, the minaret
    q.cyl(CR, 10, -1, H, 3.2, 8.6, 8.4, 20, ''); q.cyl(BR, 10, -1, H, 1.2, 9.3, 9.3, 20, 't'); onion(q, CR, 10, -1, H + 3.2, 8.2, 18)
    for x, z in ((25, -11), (25, 10), (-5, -11), (-5, 10)): q.cyl(BR, x, z, H, 1.5, 2.4, 2.4, 10, 't'); onion(q, CR, x, z, H + 1.5, 2.1, 10)
    q.ring(3, -8, 17, 6, H, H + 10)
    x, z = -26.5, -13.5; w = 2.1; q.box(BR, x - w, x + w, H, 31, z - w, z + w, 'xXzZ')
    for y in (15.5, 23, 30.4): q.box(CR, x - w - .5, x + w + .5, y, y + .7, z - w - .5, z + w + .5, 'xXzZyY')
    for a in range(4):
        f = Face(q, x + math.sin(a * math.pi / 2) * w, z + math.cos(a * math.pi / 2) * w, a * math.pi / 2)
        for y in (11, 17.2, 24.7): f.poly(IN, [(u, v) for u, v in arch(.75, y, y + 3.8)], .06)
    for a in (-1, 1):
        for b in (-1, 1): q.box(CR, x + a * 1.7 - .3, x + a * 1.7 + .3, 31.1, 34.4, z + b * 1.7 - .3, z + b * 1.7 + .3, 'xXzZ')
    q.box(CR, x - w - .4, x + w + .4, 34.4, 35, z - w - .4, z + w + .4, 'xXzZyY'); onion(q, CR, x, z, 35, 1.9, 12); q.ring(x - w, z - w, x + w, z + w, H, 36)
    q.front('gaus', -10.5, -2.5, H - .55, H + 1.0, 25.45, glow=1.3)

def uhos():
    """The large hospital at the lake of Gulshan: two wings of rose brown stone with small windows, between them a bent wall of green glass, a wide glass roof over the drive. Origin (4775.8,232.2), not turned; the drive lies in the west. The body is a house of the map."""
    q = Site('uhos'); RS, RS2, FR = M('smooth', '#c79a84', 1.1, 0, .35), M('smooth', '#a87664', 1.1, 0, .35), M('metal', '#dfe4e2', .5, .3, .15); O = (4775.8, 232.2); W = [(4765.7, 220.0), (4741.9, 202.4), (4756.9, 182.3), (4774.1, 180.8), (4775.8, 180.3), (4776.8, 179.6), (4796.9, 194.4), (4781.7, 214.8), (4783.9, 228.7), (4809.8, 247.2), (4811.9, 252.5), (4785.7, 288.5), (4746.7, 260.4), (4767.5, 231.8)]; r = Round(q, [(x - O[0], z - O[1]) for x, z in W]); H = 7 * F
    r.band(RS2, .7, H - .3, H + .5); r.ring(RS, .1, H, .1, H + 1.4); r.ring(RS, -.3, H, -.3, H + 1.4); r.ring(RS, .1, H + 1.4, -.3, H + 1.4, look=UP); r.band(RS2, .35, 2 * F - .2, 2 * F + .3); r.ring(RS2, .25, 0, .25, 1.0)
    # bent glass between the wings: from (4754,211.4) round to (4756.5,247)
    A, C, m = (4753.0 - O[0], 211.2 - O[1]), (4755.6 - O[0], 247.6 - O[1]), (4761.5 - O[0], 228.6 - O[1]); n = 8; V = []
    for k in range(n + 1): t = k / n; V.append(tuple((1 - t) ** 2 * A[i] + 2 * t * (1 - t) * (2 * m[i] - (A[i] + C[i]) / 2) + t * t * C[i] for i in (0, 1)))
    for k in range(n):
        a, b = V[k], V[k + 1]; N = (-1, 0, 0)
        for y0, y1, v0, v1 in ((4.6, 12.4, 0, 1), (12.4, 20.2, 0, 1)): P = [(a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])]; q.sign('bgl2', P if toward(P, N) is P else [P[1], P[0], P[3], P[2]], glow=.7, uv=(.5 * (k % 2), v0, .5 * (k % 2) + .5, v1))
        for y in (4.5, 8.4, 12.3, 16.2, 20.1): q.lod = 0 if y in (4.5, 20.1) else 2; q.quad(FR, toward([(a[0] - .12, y, a[1]), (b[0] - .12, y, b[1]), (b[0] - .12, y + .35, b[1]), (a[0] - .12, y + .35, a[1])], N))
        q.lod = 0; q.quad(DARK, toward([(a[0] + 1.5, 0, a[1]), (b[0] + 1.5, 0, b[1]), (b[0] + 1.5, 4.6, b[1]), (a[0] + 1.5, 4.6, a[1])], N)); q.quad(FR, toward([(a[0], 4.55, a[1]), (b[0], 4.55, b[1]), (b[0] + 1.6, 4.55, b[1]), (a[0] + 1.6, 4.55, a[1])], DOWN)); q.quad(FR, toward([(a[0], 20.45, a[1]), (b[0], 20.45, b[1]), (r.R[0][0], 20.45, (r.R[0][1] + r.R[13][1]) / 2)], UP)); q.floor(toward([(a[0], 20.45, a[1]), (b[0], 20.45, b[1]), (r.R[0][0], 20.45, (r.R[0][1] + r.R[13][1]) / 2)], UP)); q.wall(a[0] + 1.4, a[1], b[0] + 1.4, b[1], 0, 4.6); q.wall(*a, *b, 4.6, 20.4)
    P = [(V[3][0] + 1.4, .05, V[3][1]), (V[5][0] + 1.4, .05, V[5][1])]; q.sign('doors', [P[0], P[1], (P[1][0], 3.2, P[1][2]), (P[0][0], 3.2, P[0][2])], glow=1.7)
    # the roof over the drive on four white legs, letters on its edge
    x1, z0, z1 = V[4][0] + .3, V[4][1] - 9, V[4][1] + 9; x0 = x1 - 13; q.box(FR, x0, x1, 4.9, 5.25, z0, z1, 'xXzZyY'); q.floor([(x0, 5.25, z1), (x1, 5.25, z1), (x1, 5.25, z0), (x0, 5.25, z0)]); q.quad(M('smooth', '#5fa395', .2, .2, .05), [(x0 + .5, 5.3, z1 - .5), (x1 - .5, 5.3, z1 - .5), (x1 - .5, 5.3, z0 + .5), (x0 + .5, 5.3, z0 + .5)])
    for x in (x0 + 1, x0 + 8):
        for z in (z0 + 1, z1 - 1): q.cyl(WHITE, x, z, 0, 4.9, .22, .22, 8, ''); q.ring(x - .2, z - .2, x + .2, z + .2, 0, 4.9)
    q.sign('uhos', [(x0 - .05, 5.3, z0 + 1), (x0 - .05, 5.3, z1 - 1), (x0 - .05, 7.7, z1 - 1), (x0 - .05, 7.7, z0 + 1)], glow=1.8); q.box(DARK, x0, x0 + .15, 5.3, 7.7, z0 + 1, z1 - 1, 'XYzZ'); r.sign('uhos', 12, 6, 24, .75, H - 3.0, H - .5, glow=1.6)
    # rooms for the machines on the roof
    for x, z, a, b, h in ((-22, -34, 6, 4, 3.4), (3, 28, 7, 6, 3.6), (0, -36, 3.5, 5, 2.6)): q.box(RS2, x - a, x + a, H, H + h, z - b, z + b, 'xXzZY'); q.ring(x - a, z - b, x + a, z + b, H, H + h); q.floor([(x - a, H + h, z + b), (x + a, H + h, z + b), (x + a, H + h, z - b), (x - a, H + h, z - b)])

def gul1():
    """The long market of Gulshan 1: three floors with open galleries, boards of the shops on every floor, a wide board over the car park. Origin (4782.3,3018.1), not turned; the crossing lies in the north east. The body is a house of the map."""
    q = Site('gul1'); O = (4782.3, 3018.1); r = Round(q, [(x - O[0], z - O[1]) for x, z in [(4717.9, 2995.7), (4803.1, 2997.8), (4805.3, 2994.8), (4845.9, 2995.8), (4844.8, 3041.5), (4716.8, 3038.3)]]); PL, RD, TN = M('smooth', '#d9d5c8', 1.1, 0, .5), M('smooth', '#9c2f2a', .9, 0, .35), M('tin', '#6f8fa3', .8, .1, .45); H = 3 * F; E = (0, 2, 3)
    for y in (F, 2 * F, H):
        r.ring(PL, 2.2, y - .3, 2.2, y + .15, E); r.ring(PL, 0, y - .3, 2.2, y - .3, E, (), DOWN); r.ring(PL, 2.2, y + .15, 0, y + .15, E, (), UP)
    for i in E: a, b = r.R[i], r.R[(i + 1) % 6]; c, d = r.off(i, 2.2), r.off(i + 1, 2.2); [q.floor(toward([(a[0], y + .15, a[1]), (b[0], y + .15, b[1]), (d[0], y + .15, d[1]), (c[0], y + .15, c[1])], UP)) for y in (F, 2 * F, H)]
    for i in E:
        l = r.len(i); n = max(1, round(l / 5.4)); m = max(1, round(l / 12.6))
        for k in range(n + 1):
            x, _, z = r.spot(i, max(.3, min(l - .3, k * l / n)), 1.95); q.box(PL, x - .22, x + .22, 0, H - .3, z - .22, z + .22, 'xXzZ'); q.ring(x - .22, z - .22, x + .22, z + .22, 0, H)
        for y in (F, 2 * F, H):
            for k in range(m): u = ((k * 5 + int(y)) % 4) / 8; r.sign('shops', i, k * l / m + .1, (k + 1) * l / m - .1, 2.26, y - .95, y + .15, glow=1.0, uv=(u * 0, 0, 1, 1))
        for y in (F, 2 * F): q.lod = 2; r.ring(STEEL, 2.15, y + .95, 2.15, y + 1.02, (i,)); r.ring(DARK2, 2.13, y + .5, 2.13, y + .54, (i,)); q.lod = 0
    r.ring(RD, 2.3, H + .1, 2.3, H + 1.0, E); r.ring(PL, 2.1, H + .1, 2.1, H + 1.0, E, (), None); r.ring(RD, 2.3, H + 1.0, 2.1, H + 1.0, E, (), UP); r.band(RD, .3, H - .2, H + .8, (1, 4, 5))
    SH = [M('tin', c, .8, .1, .4) for c in ('#4f7d8c', '#7d8a8f', '#8a4a3a', '#4d7a55')]
    for i in E:  # shops on the street: lit windows and closed shutters in turn
        l = r.len(i); n = max(1, round(l / 3.6)); w = l / n
        for k in range(n):
            a, b = k * w + .25, (k + 1) * w - .25; t = (k * 7 + i * 3) % 5
            if t in (0, 2, 3): r.sign('shopw', i, a, b, .14, .15, 2.55, glow=1.5)
            else: r.pier(SH[(k + i) % 4], i, (a + b) / 2, b - a, .12, .1, 2.6)
    # tin roof over the pavement, two boards
    for i in E: r.ring(TN, 5.0, 2.55, 2.2, 3.0, (i,), (), UP); r.ring(TN, 5.0, 2.5, 5.0, 2.62, (i,)); l = r.len(i); n = round(l / 8); [q.rod(STEEL, r.spot(i, (k + .5) * l / n, 4.8, 0), r.spot(i, (k + .5) * l / n, 4.8, 2.55), .05, 4) for k in range(n)]
    r.sign('gul1', 0, 30, 56, 2.5, H + 1.0, H + 5.4, glow=1.7); r.sign('gul1', 3, 10, 34, 2.5, H + 1.0, H + 5.2, glow=1.7); r.sign('ad1', 2, 12, 27, 2.5, H + 1.0, H + 5.6, glow=1.4)
    for i, s0, s1 in ((0, 30, 56), (3, 10, 34), (2, 12, 27)):
        a, b = r.spot(i, s0, 2.4, 0), r.spot(i, s1, 2.4, 0); q.quad(DARK2, toward([(a[0], H + 1, a[2]), (b[0], H + 1, b[2]), (b[0], H + 5.6, b[2]), (a[0], H + 5.6, a[2])], (-r.N[i][0], 0, -r.N[i][1]))); [q.rod(STEEL, r.spot(i, s0 + (s1 - s0) * t, 2.3, H + 5), r.spot(i, s0 + (s1 - s0) * t, -.6, H), .07, 4) for t in (.08, .5, .92)]
    # prayer room and stairs on the roof
    for x, z, w, d, h in ((-40, 6, 7, 6, 3.4), (20, 8, 5, 5, 3.0), (45, -6, 4, 5, 3.0)): q.box(PL, x - w, x + w, H, H + h, z - d, z + d, 'xXzZY'); q.ring(x - w, z - d, x + w, z + d, H, H + h); q.floor([(x - w, H + h, z + d), (x + w, H + h, z + d), (x + w, H + h, z - d), (x - w, H + h, z - d)])
    onion(q, M('smooth', '#3f8f6a', .8, 0, .25), -40, 6, H + 3.4, 2.4, 10); q.cyl(PL, -31, 2, H, 9.5, .9, .75, 8, ''); q.cyl(PL, -31, 2, H + 9.5, .4, 1.3, 1.3, 8, 't'); onion(q, M('smooth', '#3f8f6a', .8, 0, .25), -31, 2, H + 9.9, .95, 8)

def gsc():
    """The shopping centre at the corner of the crossing Gulshan 1: cream, tall fins before the windows, a round corner with the board. Origin (4852.9,2989.8), not turned. The body is a house of the map."""
    q = Site('gsc'); O = (4852.9, 2989.8); r = Round(q, [(x - O[0], z - O[1]) for x, z in [(4799.5, 2987.4), (4802.1, 2955.4), (4863.3, 2957.6), (4869.4, 2959.6), (4874.9, 2963.1), (4881.3, 2967.8), (4886.8, 2975.2), (4889.3, 2981.5), (4888.9, 2988.9), (4882.9, 3040.5), (4849.6, 3040.2), (4855.9, 2987.8)]]); CR, CR2, MR = M('smooth', '#e6dcc6', 1, 0, .35), M('smooth', '#c9b995', 1, 0, .4), M('smooth', '#7c2f3c', .8, 0, .25); H = 4 * F; E = tuple(range(1, 9))
    r.ring(CR, 1.1, F, 1.1, F + 1.5, E); r.ring(CR, 0, F, 1.1, F, E, (), DOWN); r.ring(CR, 1.1, F + 1.5, 0, F + 1.5, E, (), UP); r.band(CR, 1.3, H - .7, H + 1.2); r.ring(MR, 1.36, H - .1, 1.36, H + .5)
    for i in E:
        l = r.len(i); n = max(2, round(l / 2.9)); q.lod = 0 if l < 12 else 2
        for k in range(n): r.pier(CR if k % 2 else CR2, i, (k + .5) * l / n, .42, 1.0, F + 1.5, H - .7)
        q.lod = 0; m = max(1, round(l / 14)); [r.sign('shops', i, k * l / m + .1, (k + 1) * l / m - .1, 1.16, F + .15, F + 1.35, glow=1.1, uv=(0, 0, min(1, l / 12.6), 1)) for k in range(m)]
    SH = [M('tin', c, .8, .1, .4) for c in ('#4f7d8c', '#7d8a8f', '#8a4a3a', '#4d7a55')]; AW = [M('tin', c, .8, .05, .4) for c in ('#b5392f', '#2f6fa8', '#d9a52e', '#3f8f5f')]
    for i in E:  # shops on the street: lit windows and closed shutters in turn
        l = r.len(i); n = max(1, round(l / 3.6)); w = l / n
        for k in range(n):
            a, b = k * w + .25, (k + 1) * w - .25; t = (k * 7 + i * 3) % 5
            if t in (0, 2, 3): r.sign('shopw', i, a, b, .14, .15, 2.55, glow=1.5)
            else: r.pier(SH[(k + i) % 4], i, (a + b) / 2, b - a, .12, .1, 2.6)
    for i in E: r.ring(AW[i % 4], 1.9, 2.55, .1, 3.0, (i,), (), UP); r.ring(DARK, 1.9, 2.5, 1.9, 2.6, (i,))
    # the corner: a drum of dark red with the name round it, a mast
    r.ring(MR, 1.7, H + 1.2, 1.7, H + 4.6, (3, 4, 5, 6)); r.ring(MR, 1.3, H + 1.2, 1.3, H + 4.6, (3, 4, 5, 6), (), (-1, 0, 1)); r.ring(CR, 1.7, H + 4.6, 1.3, H + 4.6, (3, 4, 5, 6), (), UP)
    l4, l5 = [math.dist(r.off(i, 1.78), r.off(i + 1, 1.78)) for i in (4, 5)]; t = l4 / (l4 + l5)
    for i in (4, 5): a, b = r.off(i, 1.78), r.off(i + 1, 1.78); P = [(a[0], H + 1.5, a[1]), (b[0], H + 1.5, b[1]), (b[0], H + 4.3, b[1]), (a[0], H + 4.3, a[1])]; f = toward(P, (r.N[i][0], 0, r.N[i][1])) is P; u = ((0, t), (t, 1))[i - 4] if f else ((1 - t, 1), (0, 1 - t))[i - 4]; q.sign('gsc', P if f else [P[1], P[0], P[3], P[2]], glow=1.7, uv=(u[0], 0, u[1], 1))
    r.sign('gsc', 1, 16, 34, 1.42, H - .6, H + 3.4, glow=1.6); r.sign('ban1', 1, 42, 46, 1.2, F + 1.8, H - 1, glow=1.2); r.sign('ban2', 8, 10, 14, 1.2, F + 1.8, H - 1, glow=1.2); r.sign('gsc', 8, 24, 42, 1.42, H - .6, H + 3.4, glow=1.6)
    for x, z in ((-30, -20), (20, 20), (16, -14)): q.box(CR2, x - 4, x + 4, H, H + 3, z - 4, z + 4, 'xXzZY'); q.ring(x - 4, z - 4, x + 4, z + 4, H, H + 3); q.floor([(x - 4, H + 3, z + 4), (x + 4, H + 3, z + 4), (x + 4, H + 3, z - 4), (x - 4, H + 3, z - 4)])

def gram():
    """The grey office tower at the road from Mohakhali to Gulshan 1: twenty floors, a deep edge at every floor, strong corners, a stepped head with a pink sign. Origin (4216.1,2999.4), not turned. The body is a house of the map."""
    q = Site('gram'); O = (4216.1, 2999.4); r = Round(q, [(x - O[0], z - O[1]) for x, z in [(4198.9, 2980.8), (4215.6, 2980.1), (4216.5, 2987.7), (4229.7, 2991.9), (4231.5, 3014.6), (4209.8, 3018.3), (4206.0, 3002.9)]]); G1, G2, PK = M('smooth', '#a3a59e', 1.1, 0, .4), M('smooth', '#83867f', 1.1, 0, .4), M('smooth', '#c2307a', .6, 0, .1); H = 20 * F
    q.lod = 2; R = [(19, 0, F, 0)]; r.ring(G1, .8, F - .1, .8, F + .55, None, R); r.ring(G2, 0, F - .1, .8, F - .1, None, R, DOWN); q.lod = 0
    for i in (0, 2, 3, 4, 5, 6): l = r.len(i); [r.pier(G1, i, s, 1.5, 1.1, 0, H + .6) for s in (.8, l - .8)]
    r.band(G1, 1.2, H - .6, H + 1.4); q.box(G1, -9, 9, H, H + 5.4, -4, 12, 'xXzZY'); q.ring(-9, -4, 9, 12, H, H + 5.4); q.floor([(-9, H + 5.4, 12), (9, H + 5.4, 12), (9, H + 5.4, -4), (-9, H + 5.4, -4)]); q.box(G2, -6, 6, H + 5.4, H + 8.2, -1, 9, 'xXzZY'); q.ring(-6, -1, 6, 9, H + 5.4, H + 8.2)
    q.back('gram', -7.4, 7.4, H + .9, H + 5, -4.08, glow=1.9); q.sign('gram', [(-9.08, H + .9, -3), (-9.08, H + .9, 11), (-9.08, H + 4.9, 11), (-9.08, H + 4.9, -3)], glow=1.9)
    # entrance in the north under a heavy slab
    a = r.spot(0, 1.5, 0, 0); b = r.spot(0, 15.2, 5.5, 0); x0, x1, z0, z1 = a[0], b[0], b[2], a[2]; q.box(G1, x0, x1, 4.1, 5.0, z0, z1, 'xXzyY'); q.floor([(x0, 5, z1), (x1, 5, z1), (x1, 5, z0), (x0, 5, z0)]); [(q.box(G2, x - .4, x + .4, 0, 4.1, z0 + .5, z0 + 1.3, 'xXzZ'), q.ring(x - .4, z0 + .5, x + .4, z0 + 1.3, 0, 4.1)) for x in (x0 + 1, x1 - 1)]; r.sign('doors', 0, 4.5, 12.5, .12, .05, 3.1, glow=1.6); q.back('gram', x0 + 3, x1 - 3, 4.15, 6.3, z0 - .06, glow=1.5)

def skst():
    """The shopping tower at the rail crossing of Mohakhali: white panels, a prow of blue glass leaning out over the entrance, round pillars, a tower behind. Origin (2853.6,3153.7), not turned. Body and tower are houses of the map."""
    q = Site('skst'); O = (2853.6, 3153.7); r = Round(q, [(x - O[0], z - O[1]) for x, z in [(2846.5, 3103.5), (2848.3, 3142.7), (2945.6, 3144.8), (2943.8, 3154.0), (2826.8, 3208.3), (2795.9, 3103.2), (2821.2, 3101.2)]]); W1, BL, LN = M('smooth', '#e8eaea', .6, .05, .2), M('smooth', '#2560a8', .16, .35, .04), M('metal', '#b9c9d6', .5, .3, .1); H = 7 * F; N = (r.N[3][0], 0, r.N[3][1])
    r.band(W1, .6, H - .9, H + 1.6); r.band(W1, .5, 2 * F - .3, 2 * F + .5, (0, 1, 2, 4, 5, 6))
    for i in (2, 4): l = r.len(i); n = max(1, round(l / 11)); [r.pier(W1, i, (k + .5) * l / n, 1.6, .7, 0, H - .9) for k in range(n)]
    Q = lambda s, d, y: r.spot(3, s, d, y); l = r.len(3)
    # white frame left and right of the prow, slab under it, pillars
    for s0, s1 in ((0, 16), (100, 129)):
        q.quad(W1, toward([Q(s0, .5, 2 * F), Q(s1, .5, 2 * F), Q(s1, .5, 2 * F + 1.2), Q(s0, .5, 2 * F + 1.2)], N)); n = round((s1 - s0) / 4.8); [r.pier(W1, 3, s0 + (k + .5) * (s1 - s0) / n, .9, .7, 0, H - .9) for k in range(n)]
    P = lambda s, t: Q(s, .5 + 2.3 * t, 2 * F + .6 + (H + 2.6 - 2 * F - .6) * t); S0, S1 = 16, 100; q.quad(W1, toward([Q(S0, 2.0, 2 * F - .5), Q(S1, 2.0, 2 * F - .5), Q(S1, 2.0, 2 * F + .6), Q(S0, 2.0, 2 * F + .6)], N)); q.quad(W1, toward([Q(S0, 0, 2 * F - .5), Q(S1, 0, 2 * F - .5), Q(S1, 2, 2 * F - .5), Q(S0, 2, 2 * F - .5)], DOWN)); q.quad(W1, toward([Q(S0, 0, 2 * F + .6), Q(S1, 0, 2 * F + .6), Q(S1, 2, 2 * F + .6), Q(S0, 2, 2 * F + .6)], UP))
    q.quad(BL, toward([P(S0, 0), P(S1, 0), P(S1, 1), P(S0, 1)], N)); T = (r.R[4][0] - r.R[3][0], 0, r.R[4][1] - r.R[3][1])
    for s, w in ((S0, -1), (S1, 1)): q.quad(BL, toward([Q(s, 0, 2 * F + .6), P(s, 0), P(s, 1), Q(s, 0, H + 2.6)], tuple(w * v for v in T)))
    q.quad(W1, toward([Q(S0, -1, H + 2.6), Q(S1, -1, H + 2.6), P(S1, 1), P(S0, 1)], UP)); q.quad(W1, toward([Q(S0, -1, H), Q(S1, -1, H), Q(S1, -1, H + 2.6), Q(S0, -1, H + 2.6)], (-N[0], 0, -N[2]))); q.wall(*[Q(S0, 1.6, 0)[k] for k in (0, 2)], *[Q(S1, 1.6, 0)[k] for k in (0, 2)], 2 * F, H + 2.6)
    q.lod = 2
    for k in range(1, 21): s = S0 + k * 4; e = lambda t, u: (P(s + u, t)[0] + N[0] * .06, P(s + u, t)[1], P(s + u, t)[2] + N[2] * .06); q.quad(LN, toward([e(0, -.07), e(0, .07), e(1, .07), e(1, -.07)], N))
    for k in range(1, 9): t = k / 9; e = lambda s, u: (P(s, t + u)[0] + N[0] * .06, P(s, t + u)[1], P(s, t + u)[2] + N[2] * .06); q.quad(LN, toward([e(S0, -.004), e(S1, -.004), e(S1, .004), e(S0, .004)], N))
    q.lod = 0
    for k in range(11): x, _, z = Q(S0 + 2 + k * 8, 1.35, 0); q.cyl(W1, x, z, 0, 2 * F - .5, .45, .45, 10, ''); q.cyl(BL, x, z, 2.2, .7, .5, .5, 10, ''); q.ring(x - .4, z - .4, x + .4, z + .4, 0, 2 * F)
    e = lambda s, t: (P(s, t)[0] + N[0] * .16, P(s, t)[1], P(s, t)[2] + N[2] * .16); V = [e(62, .62), e(94, .62), e(94, .97), e(62, .97)]; q.sign('skst', V if toward(V, N) is V else [V[1], V[0], V[3], V[2]], glow=1.8)
    for s in (24, 48, 72): V = [Q(s, .1, .05), Q(s + 9, .1, .05), Q(s + 9, .1, 3.1), Q(s, .1, 3.1)]; q.sign('doors', V if toward(V, N) is V else [V[1], V[0], V[3], V[2]], glow=1.5)
    for s, c in ((104, 'ban1'), (111, 'ban2'), (118, 'ban3')): r.sign(c, 3, s, s + 4.4, .78, 2 * F + 1.8, 2 * F + 10.6, glow=1.2)
    r.sign('film1', 2, 1.5, 7.8, .75, 9, 16, glow=1.2)

def titu():
    """Gate of the college at Mohakhali: two brick pylons, a heavy beam with the name, a low wall with railings. Origin (3611,2869), not turned; the road lies at +z."""
    q = Site('titu'); BR, CP = M('brick', '#b8604a', 1.1, 0, .35), M('smooth', '#d8cbb4', 1.1, 0, .4)
    for s in (-1, 1):
        x = s * 4.6; q.box(BR, x - 1.3, x + 1.3, 0, 8.2, -.9, .9, 'xXzZY'); q.box(CP, x - 1.5, x + 1.5, 8.2, 8.5, -1.1, 1.1, 'xXzZyY'); q.ring(x - 1.3, -.9, x + 1.3, .9, 0, 8.5); q.box(CP, x - .8, x + .8, 1.2, 4.2, .9, .97, 'xXYyZ'); x = s * 7.6; q.box(BR, min(s * 5.9, s * 9.6), max(s * 5.9, s * 9.6), 0, 1.1, -.2, .2, 'xXzZY'); q.ring(min(s * 5.9, s * 9.6), -.2, max(s * 5.9, s * 9.6), .2, 0, 2.6); q.lod = 2; [q.rod(DARK, (s * (6.2 + k * .42), 1.1, 0), (s * (6.2 + k * .42), 2.6, 0), .03, 4) for k in range(8)]; q.lod = 0; q.rod(DARK, (s * 5.9, 2.4, 0), (s * 9.6, 2.4, 0), .04, 4); q.box(BR, x + s * 2 - .5, x + s * 2 + .5, 0, 3, -.5, .5, 'xXzZY')
    q.box(BR, -3.3, 3.3, 5.6, 7.9, -.7, .7, 'zZyY'); q.box(CP, -3.3, 3.3, 5.3, 5.6, -.8, .8, 'zZyY'); q.front('titu', -5.6, 5.6, 5.75, 7.75, .98, glow=1.4); q.box(BR, -5.7, 5.7, 5.7, 7.8, .85, .95, 'xXyYZ'); q.back('titu', -5.6, 5.6, 5.75, 7.75, -.96, glow=1.2)

FRM = M('metal', '#8b9294', .6, .4, .15)
GSOC, GFRONT = [(4794.7, 3373.4), (4822.3, 3375.5), (4819.8, 3399.5), (4793.1, 3397.2)], (1,)
def azad():
    """The white central mosque of Gulshan: a low round arcade all the way round, above it deep white folds with leaf shaped openings and pointed tops, a minaret of stacked galleries. Origin (4672.7,1860), not turned. The body is a house of the map."""
    q = Site('azad'); WH, WG, IN, A2 = M('smooth', '#efeee8', .9, 0, .3), M('smooth', '#d3d2ca', 1, 0, .35), M('smooth', '#39474b', .4, .1, .1), M('smooth', '#e4e2d9', .9, 0, .35); r = Round(q, [(x - 4672.7, z - 1860) for x, z in [(4652.8, 1841.0), (4692.4, 1840.7), (4692.7, 1878.9), (4653.1, 1879.2)]]); H = 3 * F; D = 4.2
    leaf = lambda w, y0, y1: [(0, y0), (w * .7, y0 + (y1 - y0) * .22), (w, y0 + (y1 - y0) * .5), (w * .7, y0 + (y1 - y0) * .78), (0, y1), (-w * .7, y0 + (y1 - y0) * .78), (-w, y0 + (y1 - y0) * .5), (-w * .7, y0 + (y1 - y0) * .22)]
    r.ring(WH, .5, F + .4, .5, H + 1.0); r.ring(WH, .5, H + 1.0, -.1, H + 1.0, look=UP); r.ring(A2, .06, 0, .06, F + .4); r.ring(WH, 1.0, F + .4, 1.0, H + 1.0); r.ring(WH, 1.0, H + 1.0, .4, H + 1.0, look=UP)
    for i in range(4):  # the arcade: roof, round openings in its front
        l = r.len(i); n = round(l / 3.6); N = (r.N[i][0], 0, r.N[i][1]); a, b, c, d = r.off(i, 0), r.off(i + 1, 0), r.off(i + 1, D), r.off(i, D); R = toward([(a[0], F + .4, a[1]), (b[0], F + .4, b[1]), (c[0], F + .4, c[1]), (d[0], F + .4, d[1])], UP); q.quad(WG, R); q.floor(R); q.quad(WG, toward([(a[0], F, a[1]), (b[0], F, b[1]), (c[0], F, c[1]), (d[0], F, d[1])], DOWN)); L = math.dist(c, d); s0 = -(L - l) / 2
        n = round(L / 3.6); w = L / n; q.quad(WH, toward([r.spot(i, s0, D, 2.55), r.spot(i, s0 + L, D, 2.55), r.spot(i, s0 + L, D, F + .75), r.spot(i, s0, D, F + .75)], N))
        for k in range(n + 1): r.pier(WH, i, s0 + min(L - .25, max(.25, k * w)), .5, D, 0, 2.6) if 0 else None; x, _, z = r.spot(i, s0 + min(L - .25, max(.25, k * w)), D - .25, 0); q.box(WH, x - .27, x + .27, 0, 2.6, z - .27, z + .27, 'xXzZ'); q.ring(x - .27, z - .27, x + .27, z + .27, 0, 2.6)
        q.lod = 2
        for k in range(n):  # round corners of the openings
            for e in (0, 1): t = s0 + k * w + (.25 if e == 0 else w - .25); g = 1 if e == 0 else -1; q.quad(WH, toward([r.spot(i, t, D - .02, 1.5), r.spot(i, t + g * .32, D - .02, 2.18), r.spot(i, t + g * 1.0, D - .02, 2.56), r.spot(i, t, D - .02, 2.56)], N))
        q.lod = 0
        # folds of the upper floors
        m = round(l / 3.3); w = l / m
        for k in range(m):
            s = (k + .5) * w; r.pier(WH, i, k * w if k else .3, .42, 1.75, F + .4, H + 1.2); q.quad(IN, toward([r.spot(i, s + u, 1.05, v) for u, v in leaf(1.05, F + 1.1, H + .3)], N)); q.quad(WH, toward([r.spot(i, s - w / 2, 1.0, H + .5), r.spot(i, s + w / 2, 1.0, H + .5), r.spot(i, s, 1.0, H + 2.5)], N)); q.quad(WH, toward([r.spot(i, s - w / 2, 1.0, H + .5), r.spot(i, s + w / 2, 1.0, H + .5), r.spot(i, s, 1.0, H + 2.5)], (-N[0], 0, -N[2])))
            q.lod = 2; q.quad(WG, toward([r.spot(i, s - w / 2, .5, H + .5), r.spot(i, s + w / 2, .5, H + .5), r.spot(i, s + w / 2, 1.5, H + .5), r.spot(i, s - w / 2, 1.5, H + .5)], DOWN)); q.lod = 0
        r.pier(WH, i, l - .3, .42, 1.75, F + .4, H + 1.2)
    # shallow dome and the minaret at the south west corner
    q.cyl(WH, 0, 0, H, 1.6, 8.6, 8.4, 20, ''); onion(q, WH, 0, 0, H + 1.6, 6.2, 18)
    x, z = -22.8, 23.5; q.cyl(WH, x, z, 0, 15, 2.0, 1.7, 12, ''); q.ring(x - 1.8, z - 1.8, x + 1.8, z + 1.8, 0, 34)
    for y, a, b in ((15, 1.6, 3.1), (20.4, 1.45, 2.7), (25.2, 1.3, 2.3)): q.cyl(WH, x, z, y, 1.3, a, b, 12, ''); q.cyl(WH, x, z, y + 1.3, .8, b, b, 12, 't'); q.cyl(WG, x, z, y + 2.1, 3.4, a * .8, a * .78, 10, ''); q.lod = 2; [q.rod(WH, (x + math.sin(k * math.pi / 4) * b * .82, y + 2.1, z + math.cos(k * math.pi / 4) * b * .82), (x + math.sin(k * math.pi / 4) * a * 1.02, y + 5.1, z + math.cos(k * math.pi / 4) * a * 1.02), .13, 4) for k in range(8)]; q.lod = 0
    q.cyl(WH, x, z, 30.2, 1.0, 1.2, 2.0, 12, 't'); onion(q, WH, x, z, 31.2, 1.35, 12)
    r.sign('gaus', 0, 14, 24, D + .05, F - .55, F + .72, glow=1.1); r.sign('gaus', 2, 15, 25, D + .05, F - .55, F + .72, glow=1.1)

def bmsq():
    """The new mosque of Banani: a tall plain block of pale concrete behind a pierced screen, a deep slanting porch in the east. Origin (3785.1,1573.5), not turned. The body is a house of the map."""
    q = Site('bmsq'); C1, C2, IN = M('smooth', '#c3c3bd', 1.1, 0, .3), M('smooth', '#a9aaa5', 1.1, 0, .35), M('smooth', '#2b2f30', .5, .1, .1); r = Round(q, [(x - 3785.1, z - 1573.5) for x, z in [(3773.1, 1554.0), (3798.0, 1554.6), (3797.0, 1593.1), (3772.2, 1592.4)]]); H = 7 * F; T = H + 1.4
    r.band(C1, 1.3, H - .4, T); r.ring(C1, 1.3, T, -.3, T, look=UP)
    for i in range(4):
        l = r.len(i); n = max(2, round(l / 6.3)); w = l / n
        for k in range(n):
            for j in range(3):
                if i == 1 and 0 < k < n - 1 and j == 0: continue
                y0 = 3.6 + j * 6.2; r.sign('jali', i, k * w + .06, (k + 1) * w - .06, 1.0, y0 + .05, y0 + 6.15, glow=.8)
        r.ring(C1, .98, 0, .98, 3.6, (i,)) if i != 1 else None
        for k in (0, n): r.pier(C1, i, min(l - .5, max(.5, k * w)), 1.2, 1.3, 0, H)
    # the porch: a slanting frame of plain concrete, glass far inside
    l = r.len(1); n = max(2, round(l / 6.3)); s0, s1 = l / n, l - l / n; N = (r.N[1][0], 0, r.N[1][1]); P = lambda s, d, y: r.spot(1, s, d, y); hi = 9.75
    for a, b, look in ((((s0, 2.2, 0), (s0 + 4, 1.0, 0), (s0 + 4, 1.0, hi - 2), (s0, 2.2, hi)), None, 1), (((s1, 2.2, 0), (s1 - 4, 1.0, 0), (s1 - 4, 1.0, hi - 2), (s1, 2.2, hi)), None, -1)): t = (r.R[2][0] - r.R[1][0], 0, r.R[2][1] - r.R[1][1]); q.quad(C1, toward([P(*p) for p in a], (t[0] * look + N[0], 0, t[2] * look + N[2])))
    q.quad(C2, toward([P(s0, 2.2, hi), P(s1, 2.2, hi), P(s1 - 4, 1.0, hi - 2), P(s0 + 4, 1.0, hi - 2)], (N[0], -1, N[2]))); q.quad(IN, toward([P(s0 + 4, 1.02, 0), P(s1 - 4, 1.02, 0), P(s1 - 4, 1.02, hi - 2), P(s0 + 4, 1.02, hi - 2)], N))
    for s, w in ((s0, -1), (s1, 1)): t = (r.R[2][0] - r.R[1][0], 0, r.R[2][1] - r.R[1][1]); q.quad(C1, toward([P(s, .6, 0), P(s, 2.2, 0), P(s, 2.2, hi), P(s, .6, hi)], (t[0] * w, 0, t[2] * w)))
    q.quad(C1, toward([P(s0, .6, hi), P(s1, .6, hi), P(s1, 2.2, hi), P(s0, 2.2, hi)], UP)); q.lod = 2
    for k in range(9): s = s0 + 4 + (s1 - s0 - 8) * k / 8; r.pier(FRM, 1, s, .1, 1.14, 0, hi - 2)
    q.lod = 0; m = (s0 + s1) / 2; r.sign('doors', 1, m - 5, m + 5, 1.08, .05, 3.2, glow=1.7); r.sign('gaus', 1, m - 5, m + 5, 2.28, hi + .15, hi + 2.1, glow=1.4); q.box(C1, -6, 6, H, H + 3.4, -8, 6, 'xXzZY'); q.ring(-6, -8, 6, 6, H, H + 3.4); onion(q, C1, 0, -1, H + 3.4, 3.4, 14)

def gsoc():
    """The mosque of tall white blades in the south of Gulshan: broken vertical louvres on every side, a slit that widens upwards over the door. Origin (4807.5,3386.3), not turned. The body is a house of the map."""
    q = Site('gsoc'); WH, WG, IN = M('smooth', '#e9e5da', 1, 0, .3), M('smooth', '#cfcabc', 1, 0, .35), M('smooth', '#4a4a45', .7, 0, .2); r = Round(q, [(x - 4807.5, z - 3386.3) for x, z in GSOC]); H = 8 * F; T = H + 1.5; big = max(range(r.n), key=lambda i: r.len(i) if i in GFRONT else 0)
    r.band(WH, 1.75, H - .3, T); r.band(WH, 1.75, F - .2, F + .4); r.ring(IN, 1.0, F + .4, 1.0, H - .3)
    for i in range(r.n):
        l = r.len(i)
        if l < 3: continue
        n = max(2, round(l / 1.55)); N = (r.N[i][0], 0, r.N[i][1]); w = l / n
        for k in range(n):
            s = (k + .5) * w
            for j, (y0, y1) in enumerate(((F + .4, F * 3), (F * 3, F * 5.4), (F * 5.4, H - .3))):
                g = (.34 if (k + j) % 2 else -.34) * w; ok = i != big or abs(s + g - l / 2) > .8 + (y1 / H) * 2.2
                if ok: q.lod = 0 if l > 9 or j == 1 else 2; r.pier(WH if (k + j) % 3 else WG, i, min(l - .3, max(.3, s + g)), .36, 1.6, y0, y1)
        q.lod = 0
        for y in (F * 3, F * 5.4): r.ring(WG, 1.3, y - .16, 1.3, y + .16, (i,))
    l = r.len(big); N = (r.N[big][0], 0, r.N[big][1]); q.quad(IN, toward([r.spot(big, l / 2 - .8, 1.62, F + .4), r.spot(big, l / 2 + .8, 1.62, F + .4), r.spot(big, l / 2 + 3, 1.62, H - .3), r.spot(big, l / 2 - 3, 1.62, H - .3)], N))
    for s in (-1, 1): q.quad(WH, toward([r.spot(big, l / 2 + s * .8, 1.62, F + .4), r.spot(big, l / 2 + s * 1.2, 2.0, F + .4), r.spot(big, l / 2 + s * 3.4, 2.0, H - .3), r.spot(big, l / 2 + s * 3, 1.62, H - .3)], N))
    r.sign('doors', big, l / 2 - 3.6, l / 2 + 3.6, .3, .05, 3, glow=1.6); r.sign('gaus', big, l / 2 - 3.2, l / 2 + 3.2, 2.05, F - .15, F + .38 + .7, glow=1.4)

def khbr():
    """The farm office of Farmgate: blue band and long board on the white house, a round gate with two sheaves of rice at the road. Origin (2054.1,5261.7), not turned. The body is a house of the map."""
    q = Site('khbr'); r = Round(q, [(x - 2054.1, z - 5261.7) for x, z in [(2019.0, 5254.0), (2088.1, 5249.9), (2089.2, 5269.4), (2020.1, 5273.6)]]); WH, BL, GD, GN = M('smooth', '#e4e5e0', 1, 0, .4), M('smooth', '#2f6f9c', .8, 0, .3), M('smooth', '#d2a53a', .8, 0, .25), M('smooth', '#2f7d4a', .9, 0, .3); H = 5 * F
    r.band(WH, .7, H - .3, H + 1.3); r.ring(BL, .76, H + .2, .76, H + .9)
    for i in (0, 2): l = r.len(i); n = round(l / 5.8); [r.pier(WH, i, min(l - .4, max(.4, k * l / n)), .6, .75, F, H) for k in range(n + 1)]; [r.ring(WH, .55, f * F - .15, .55, f * F + .3, (i,)) for f in range(1, 5)]
    r.sign('khbr', 2, 22, 47, .82, H + 1.3, H + 5.0, glow=1.6); a, b = r.spot(2, 22, .7, 0), r.spot(2, 47, .7, 0); q.quad(DARK2, toward([(a[0], H + 1.3, a[2]), (b[0], H + 1.3, b[2]), (b[0], H + 5, b[2]), (a[0], H + 5, a[2])], (-r.N[2][0], 0, -r.N[2][1])))
    l = r.len(2); x0, _, z0 = r.spot(2, 10, 3.6, 0); x1, _, z1 = r.spot(2, 10, .7, 0); q.box(WH, min(x0, x1) - 4, max(x0, x1) + 4, 3.5, 4.1, min(z0, z1), max(z0, z1), 'xXzZyY'); r.sign('doors', 2, 7, 13, .1, .05, 3.1, glow=1.5)
    for t in (-1, 1): x = (x0 + x1) / 2 + t * 3.6; q.cyl(GN, x, max(z0, z1) - .5, 0, 3.5, .28, .28, 8, ''); q.cyl(GD, x, max(z0, z1) - .5, 4.1, 2.2, .1, .55, 7, ''); q.cyl(GD, x, max(z0, z1) - .5, 6.3, 1.0, .55, .05, 7, ''); q.ring(x - .25, max(z0, z1) - .75, x + .25, max(z0, z1) - .25, 0, 3.5)

def sangsad():
    """Origin (1003.3, 4932), turned .06; +z = south, to the plaza and the avenue. Nine houses round one hall: four double office blocks across the corners, the hall of prayer on four round towers in the south, the way in from the north, two half-round lounges in the west, the dining block in the east, the hall itself in the middle, higher than all."""
    q = Site('sangsad'); H = 33.5; Q = math.pi / 4
    # ring of streets between hall and houses
    drum(q, 0, 0, 47.5, -2, 30.5, 16, Q / 4 - Q / 4, 2 * math.pi, solid=False); R = [(math.sin(i * Q / 2) * 47.5, math.cos(i * Q / 2) * 47.5) for i in range(17)]; disc_roof(q, CONCP, R, 30.5)
    # hall: two steps of eight sides, half-round and square lights, white shell in the crown
    for r, y0, y1 in ((28.5, 30.5, 40.5), (21, 40.5, 47.2)):
        s = 2 * r * math.tan(Q / 2)
        for i in range(8): Face(q, math.sin(i * Q) * r, math.cos(i * Q) * r, i * Q).conc(-s / 2, s / 2, y0, y1)
        R = [(math.sin((i + .5) * Q) * r / math.cos(Q / 2), math.cos((i + .5) * Q) * r / math.cos(Q / 2)) for i in range(9)]
        if y1 < 45: disc_roof(q, CONCP, R, y1)
    for i in range(8):
        f = Face(q, math.sin(i * Q) * 28.5, math.cos(i * Q) * 28.5, i * Q)
        if i % 2: f.cut([(math.cos(k / 8 * math.pi) * 5.4, 32.4 + math.sin(k / 8 * math.pi) * 5.4) for k in range(9)])
        else: f.slot(-4.2, -1, 32, 38.6); f.slot(1, 4.2, 32, 38.6)
        g = Face(q, math.sin(i * Q) * 21, math.cos(i * Q) * 21, i * Q); g.slot(-5.6, 5.6, 42, 45.2)
    n = 16; r0, y = 21.6, 46.6; pt = lambda i, t: (math.sin(i / n * 2 * math.pi) * r0 * t, y + (1 - t) * 3.4 + (.8 if i % 2 else 0) * t, math.cos(i / n * 2 * math.pi) * r0 * t)
    for i in range(n): P = [pt(i, 1), pt(i + 1, 1), (0, y + 3.4, 0)]; q.quad(GLAZE if i % 2 else MARB, toward(P, (0, 1, 0))); q.floor(toward(P, (0, 1, 0)))
    # office blocks across the corners, each of two halves with a round light well between
    for k in range(4):
        a = Q + k * 2 * Q; o = Face(q, 0, 0, a); IN, OUT, W0, W1 = 44., 64., 3.2, 21.7
        for s in (-1, 1):
            f = Face(q, *o.p(0, 0, OUT)[::2], a); x0, x1 = (W0, W1) if s > 0 else (-W1, -W0); f.conc(x0, x1, -2, H); x = s * (W0 + W1) / 2; f.tri(x, 17.2, 29.8, 3.9); f.slot(x - 3.6, x + 3.6, .4, 13.6)
            g = Face(q, *o.p(s * W1, 0, (IN + OUT) / 2)[::2], a + s * math.pi / 2); g.conc(-10, 10, -2, H); g.disc(-s * 2.2, 11, 5.2); g.tri(-s * 2.2, 19.5, 30, 2.7)
            g = Face(q, *o.p(s * W0, 0, OUT - 2.6)[::2], a - s * math.pi / 2); g.conc(-2.6, 2.6, -2, H, solid=False)
            b = Face(q, *o.p(0, 0, IN)[::2], a + math.pi); b.conc(min(-x0, -x1), max(-x0, -x1), 30.5, H)
            P = toward([o.p(x0, H, IN), o.p(x1, H, IN), o.p(x1, H, OUT), o.p(x0, H, OUT)], (0, 1, 0)); q.quad(CONCP, P); q.floor(P)
            for d in (50.5, 57.5): c0, c1 = o.p(s * 7, H, d), o.p(s * 18, H, d); q.rod(MARB, (c0[0], H + .5, c0[2]), (c1[0], H + .5, c1[2]), .7, 4)
        w = Face(q, *o.p(0, 0, OUT - 5.2)[::2], a); w.conc(-W0, W0, -2, H - 1.5); w.slot(-1.1, 1.1, 2, 29)
    # south: hall of prayer on four round towers, the tall slot of the way in
    for x, z in ((-10.7, 88), (10.3, 88)): drum(q, x, z, 7.6, -2, 31, 14, roof=31)
    for x, z in ((-10.8, 68), (10.6, 68)): drum(q, x, z, 7.3, -2, 31, 12, roof=31)
    drum(q, 0, 46, 17.5, -2, H, 10, -math.pi / 2, math.pi / 2, roof=H)
    f = Face(q, 0, 90.5, 0); f.conc(-4, 4, 5, 32); f.slot(-3, 3, 5.2, 29.5)
    for s in (-1, 1): Face(q, s * 10.8, 78, s * math.pi / 2).conc(-6, 6, -2, 32)
    flat(q, CONCP, -10.8, 10.8, 60, 90.5, 32)
    # north: the way in from the president's plaza
    for x0, x1 in ((-17.6, -5.2), (2, 14.4)): f = Face(q, (x0 + x1) / 2, -77.4, math.pi); w = (x1 - x0) / 2; f.conc(-w, w, -2, H); f.tri(0, 15.5, 29.5, 4.2); f.slot(-3.4, 3.4, 2.4, 12.4)
    f = Face(q, -1.6, -72, math.pi); f.conc(-3.7, 3.7, -2, H); f.slot(-2.4, 2.4, 2.4, 28)
    for x, s in ((-17.6, -1), (14.4, 1)): f = Face(q, x, -62, s * math.pi / 2); f.conc(-15.5, 15.5, -2, H); f.disc(0, 14, 6)
    for x, s in ((-5.2, 1), (2, -1)): Face(q, x, -74.7, s * math.pi / 2).conc(-2.7, 2.7, -2, H, solid=False)
    flat(q, CONCP, -17.6, 14.4, -72, -46, H); flat(q, CONCP, -17.6, -5.2, -77.4, -72, H); flat(q, CONCP, 2, 14.4, -77.4, -72, H)
    # west: two half-round lounges with a wide three-cornered opening each
    for z, a0 in ((3.2, -math.pi / 2), (-1, math.pi / 2)):
        s = 1 if z > 0 else -1; cz = z + s * 7.6; n = 10; r = 11.4; drum(q, -64.2, cz, r, -2, 31, n, a0, a0 + math.pi); X0, X1 = -64.2 - r, -64.2 + r
        Face(q, X0, (z + cz) / 2, -math.pi / 2).conc(-3.8, 3.8, -2, 31); Face(q, -64.2, z, math.pi if s > 0 else 0).conc(-r, r, -2, 31, solid=False); R = [(-64.2 + math.sin(a0 + math.pi * i / n) * r, cz + math.cos(a0 + math.pi * i / n) * r) for i in range(n + 1)]; disc_roof(q, CONCP, R, 31, mid=(-64.2, cz)); flat(q, CONCP, X0, X1, min(z, cz), max(z, cz), 31)
        for i in range(2, 8):  # the opening, bent with the wall
            h = lambda j: 8 + 15 * max(0, 1 - abs(j - 5) / 3.); A, B = [(-64.2 + math.sin(a0 + math.pi * j / n) * (r + .1), cz + math.cos(a0 + math.pi * j / n) * (r + .1)) for j in (i, i + 1)]; P = [(A[0], 8, A[1]), (B[0], 8, B[1]), (B[0], h(i + 1), B[1]), (A[0], h(i), A[1])]; P = [p for k, p in enumerate(P) if not (k > 1 and p[1] <= 8.01)]; q.quad(BLACK, toward(P, (math.sin(a0 + math.pi * (i + .5) / n), 0, math.cos(a0 + math.pi * (i + .5) / n))))
    f = Face(q, -56.5, 1.1, -math.pi / 2); f.conc(-2.2, 2.2, -2, 31); f.slot(-1.3, 1.3, 1, 27)
    # east: the dining block
    f = Face(q, 74, -2, math.pi / 2); f.conc(-15.8, 15.8, -2, H); f.disc(0, 18.5, 8.2, 24); f.slot(-3.4, 3.4, .5, 7.4)
    for z, a in ((13.8, 0), (-17.8, math.pi)): f = Face(q, 60, z, a); f.conc(-14, 14, -2, H); f.tri(4 if a == 0 else -4, 16, 29, 3.8); f.slot(.8 if a == 0 else -7.2, 7.2 if a == 0 else -.8, .5, 12.5)
    flat(q, CONCP, 46, 74, -17.8, 13.8, H)

def plaza():
    """South plaza, same frame as sangsad(): a hill of red brick, 166 m wide, that rises in broad steps from the lawn to the bridge into the hall of prayer; the north plaza."""
    q = Site('splaza'); h, n = 5.0, 25; X0, X1, A, B, Z0, Z1, ZS, ZE = -82, 84, -57, 62, 113, 217, 139, 214
    flat(q, PAVER, X0, X1, Z0, ZS, h); flat(q, PAVER, X0, A, ZS, Z1, h); flat(q, PAVER, B, X1, ZS, Z1, h)
    d = (ZE - ZS) / n; r = h / n; q.box(STEP, A, B, h - r, h, ZS - .01, ZS + d, 'Z', rep=[(n, 0, -r, d)])
    for i in range(n): y = h - r * (i + 1); z = ZS + d * (i + 1); q.lod = 0; q.quad(PAVER, [(A, y, z + d), (B, y, z + d), (B, y, z), (A, y, z)]) if i < n - 1 else None
    q.quad(PAVER, [(A, h - .0, ZS + d), (B, h - .0, ZS + d), (B, h, ZS), (A, h, ZS)]); q.floor([(A, 0, ZE + d), (B, 0, ZE + d), (B, h, ZS + d), (A, h, ZS + d)]); q.floor([(A, h, ZS + d), (B, h, ZS + d), (B, h, ZS), (A, h, ZS)])
    # walls of the hill, low brick rail round it
    q.box(BRICKR, X0, X1, -1.5, h + .9, Z0 - .4, Z0, 'zZY'); q.box(BRICKR, X0 - .4, X0, 0, h + .9, Z0 - .4, Z1 + .4, 'xXYzZ'); q.box(BRICKR, X1, X1 + .4, 0, h + .9, Z0 - .4, Z1 + .4, 'xXYzZ')
    for x0, x1 in ((X0, A), (B, X1)): q.box(BRICKR, x0, x1, 0, h + .9, Z1, Z1 + .4, 'zZYxX')
    for x, s in ((A, -1), (B, 1)):  # cheeks beside the steps
        a, b = (x - .4, x) if s < 0 else (x, x + .4); q.box(BRICKR, a, b, 0, h + .9, ZS, Z1 + .4, 'xXYZz')
    for a in ((X0, Z0, -9, Z0), (9, Z0, X1, Z0), (X0, Z0, X0, Z1), (X1, Z0, X1, Z1), (X0, Z1, A, Z1), (B, Z1, X1, Z1), (A, ZS, A, Z1), (B, ZS, B, Z1)): q.wall(*a, 0, h + 1)
    q.lod = 2
    for x in (-82, 84): f = Face(q, x + (-.4 if x < 0 else .4), 165, math.pi / 2 * (1 if x > 0 else -1)); [f.cut([(u + math.cos(k / 8 * math.pi) * 3, 1 + math.sin(k / 8 * math.pi) * 3) for k in range(9)]) for u in (-36, -12, 12, 36)]
    q.lod = 1; [q.box(MARB, A, B, h - r * i * 5 - .02, h - r * i * 5 + .03, ZS + d * i * 5 - .3, ZS + d * i * 5, 'YZ') for i in range(1, 5)]
    # bridge to the hall of prayer
    q.lod = 0; flat(q, PAVER, -9, 9, 90, Z0, h); q.box(BRICKR, -9.4, -9, h - 1.4, h + .9, 92, Z0, 'xXYy'); q.box(BRICKR, 9, 9.4, h - 1.4, h + .9, 92, Z0, 'xXYy'); q.quad(BRICKR, [(-9, h - 1.4, 92), (9, h - 1.4, 92), (9, h - 1.4, Z0), (-9, h - 1.4, Z0)]); q.wall(-9.2, 92, -9.2, Z0, -1, h + 1); q.wall(9.2, 92, 9.2, Z0, -1, h + 1)
    q.box(BRICKR, -9.4, -6.4, -2, h - 1.4, 100, 104, 'xXzZ', rep=[(2, 15.8, 0, 0)])
    # flag pole
    q.box(MARB, -1.6, 1.6, h, h + .5, 116, 119.2, 'xXYzZ'); q.rod(STEEL, (0, h, 117.6), (0, h + 16, 117.6), .09, 6); q.quad(M('fabric', '#0b6a4a', 1, 0, .05), [(.1, h + 13.2, 117.6), (4.3, h + 13, 117.9), (4.3, h + 15.6, 117.9), (.1, h + 15.8, 117.6)], two=True)
    q.quad(M('fabric', '#d8202c', 1, 0, .05), [(1.9 + math.cos(i / 10 * 6.2832) * .82, h + 14.45 + math.sin(i / 10 * 6.2832) * .82, 117.78) for i in range(10)], two=True)

def nplaza():
    """The president's plaza in the north, same frame: marble and brick, a bridge to the way in."""
    q = Site('nplaza'); h = 2.2; X0, X1, Z0, Z1 = -46, 40, -152, -84
    flat(q, PAVER, X0, X1, Z0 + 14, Z1, h); q.box(BRICKR, X0, X1, 0, h, Z0 + 14, Z1, 'xXZ'); n = 9; d = 14 / n
    q.box(STEP, X0, X1, 0, h / n, Z0, Z0 + d, 'z', rep=[(n, 0, h / n, d)]); q.box(PAVER, X0, X1, 0, h / n, Z0, Z0 + d, 'Y', rep=[(n, 0, h / n, d)]); q.floor([(X0, h, Z0 + 14), (X1, h, Z0 + 14), (X1, 0, Z0), (X0, 0, Z0)])
    flat(q, PAVER, -5.2, 2, Z1, -72, h); q.box(BRICKR, -5.6, -5.2, h - 1, h + .9, Z1, -77, 'xXY'); q.box(BRICKR, 2, 2.4, h - 1, h + .9, Z1, -77, 'xXY'); q.wall(-5.4, Z1, -5.4, -77, -1, h + 1); q.wall(2.2, Z1, 2.2, -77, -1, h + 1)
    q.wall(X0, Z1, -5.4, Z1, 0, h + 1); q.wall(2.2, Z1, X1, Z1, 0, h + 1)
    q.lod = 1; q.box(MARB, X0 + 2, X1 - 2, h, h + .03, Z0 + 20, Z0 + 20.4, 'Y', rep=[(7, 0, 0, 7)])

# ---------------------------------------------------------------- 27 Dec, evening: campuses, bank tower, hospital with the bridge, hall, theatre, gate, students' monument
def tiles(r, i, y0, y1, d, pick, w=12.8, h=12.8, gap=.35, s0=0, s1=None, glow=.3):
    """Panels of one board cell each over a wall: pick(column, row) names the cell or None."""
    l = (s1 if s1 is not None else r.len(i)) - s0; n = max(1, round(l / w)); m = max(1, round((y1 - y0) / h)); w, h = l / n, (y1 - y0) / m
    for k in range(n):
        for j in range(m):
            c = pick(k, j)
            if c: r.sign(c, i, s0 + k * w + gap, s0 + (k + 1) * w - gap, d, y0 + j * h + gap / 2, y0 + (j + 1) * h - gap / 2, glow=glow if c != 'gwal' else 0)

def bracu():
    """Campus over the old lake at Badda: two wings and a bar round a planted gap, screens of pale louvres and hanging green, one vast roof of solar panels far out over everything, a lawn under its open middle. Origin (5662,3718), not turned; it opens to +z. The body is a house of the map, 13 floors."""
    q = Site('bracu'); U = [(-54, -48), (54, -48), (54, 50), (14, 50), (14, -8), (-14, -8), (-14, 50), (-54, 50)]; r = Round(q, U); H = 13 * F; BR, SC, PVB = M('brick', '#a4583f', 1.1, 0, .35), M('smooth', '#c9c5b9', 1, 0, .35), M('smooth', '#3b4046', .8, .2, .2)
    for i in range(r.n):
        tiles(r, i, F, H, .75, lambda k, j, i=i: 'gwal' if i in (3, 5, 4) and j < 2 or (k * 3 + j + i) % 5 == 0 else 'louv2')
        for y in (F, F + 12.8, F + 25.6, H): r.ring(SC, 1.15, y - .35, 1.15, y + .35, (i,)); r.ring(SC, 1.15, y + .35, 0, y + .35, (i,), (), UP)
        r.ring(SC, 0, F - .35, 1.15, F - .35, (i,), (), DOWN); l = r.len(i); n = max(1, round(l / 6.4)); q.lod = 0; [r.pier(BR, i, (k + .5) * l / n, 1.1, .9, 0, F - .35) for k in range(n)]
    # terraces of brick with beds in the gap, each floor shorter
    for k, z in enumerate((40, 28, 16, 5)): y = (k + 1) * 3.2; q.box(BR, -13.9, 13.9, y - 1.5, y, -8, z, 'yYZ'); q.floor([(-13.9, y, z), (13.9, y, z), (13.9, y, -8), (-13.9, y, -8)]); q.wall(-13.9, z, 13.9, z, y - 1.5, y); q.box(HEDGE, -13.4, 13.4, y, y + .9, z - 1.1, z - .2, 'YZz'); [q.box(BR, x - .5, x + .5, y - 3.2, y - 1.5, z - 1.5, z - .5, 'xXZz') for x in (-9, 0, 9)]
    # the roof: panels on a steel frame, open over the lawn
    y = H + 7.2; P = [(-62, 62, -56, -40), (-62, 62, -12, 8), (-62, -30, -40, -12), (30, 62, -40, -12), (-62, -10, 8, 58), (10, 62, 8, 58)]
    for x0, x1, z0, z1 in P:
        nx, nz = max(1, round((x1 - x0) / 12.6)), max(1, round((z1 - z0) / 12.6)); a, b = (x1 - x0) / nx, (z1 - z0) / nz
        for i in range(nx):
            for j in range(nz): x, z = x0 + i * a, z0 + j * b; q.sign('pvc', [(x, y + .5, z + b), (x + a, y + .5, z + b), (x + a, y + .5, z), (x, y + .5, z)], glow=0)
        q.quad(PVB, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]); q.floor([(x0, y + .5, z1), (x1, y + .5, z1), (x1, y + .5, z0), (x0, y + .5, z0)])
    for a, b, c, d in ((-62, -56, 62, -56), (62, -56, 62, 58), (62, 58, 10, 58), (10, 58, 10, 8), (10, 8, -10, 8), (-10, 8, -10, 58), (-10, 58, -62, 58), (-62, 58, -62, -56)): q.quad(SC, [(a, y - .5, b), (c, y - .5, d), (c, y + .55, d), (a, y + .55, b)], two=True)
    for a, b, c, d in ((-30, -40, 30, -40), (30, -40, 30, -12), (30, -12, -30, -12), (-30, -12, -30, -40)): q.quad(SC, [(a, y - .5, b), (c, y - .5, d), (c, y + .55, d), (a, y + .55, b)], two=True)
    for x in (-52, -34, -16, 16, 34, 52):
        for z in (-46, -10, 20, 46):
            if abs(x) < 20 and z == 46: x = math.copysign(16, x)
            q.lod = 0; q.rod(PVB, (x, H, z), (x, y, z), .22, 5); q.lod = 2
            for e in (-1, 1): q.rod(PVB, (x, H + 2.4, z), (x + e * 6, y, z), .12, 4); q.rod(PVB, (x, H + 2.4, z), (x, y, z + e * 6), .12, 4)
    q.lod = 0; flat(q, M('leaf' if False else 'smooth', '#4f7a34', 1.6, 0, .5), -30, 30, -40, -12, H + .12)
    r.sign('bracu', 2, 5, 35, 1.3, H - 3.4, H + 1.4, glow=1.7); r.sign('bracu', 1, 30, 66, 1.3, H - 3.6, H + 1.6, glow=1.7); r.sign('doors', 2, 12, 22, .16, .05, 3.0, glow=1.5); r.sign('doors', 6, 12, 22, .16, .05, 3.0, glow=1.5)

NSU = [(5757.4, -921.0), (5757.2, -923.8), (5764.4, -924.5), (5763.5, -933.9), (5773.5, -934.8), (5772.7, -944.4), (5893.9, -955.2), (5896.3, -928.6), (5794.1, -919.4), (5795.7, -901.6), (5909.0, -911.8), (5907.5, -928.4), (5938.7, -931.2), (5939.2, -925.4), (5951.0, -926.5), (5954.4, -888.8), (5903.1, -883.5), (5778.5, -872.2), (5778.0, -877.4), (5768.9, -876.6), (5767.5, -892.2), (5748.6, -890.5), (5746.0, -920.0)]
def nsu():
    """The large university at Bashundhara: long tan houses with dark red window frames round a yard, bridges of glass over it, a portico of red columns under a heavy head. Origin (5845,-911), not turned. The body is a house of the map."""
    q = Site('nsu'); r = Round(q, [(x - 5845, z + 911) for x, z in NSU]); H = 8 * F; TN, CR, RD = M('smooth', '#c79f6c', 1.1, 0, .35), M('smooth', '#e4d3b0', 1, 0, .3), M('smooth', '#74312a', .8, 0, .25); r.band(CR, .7, H - .9, H + 1.3); r.band(CR, .45, 2 * F - .3, 2 * F + .35)
    for i in range(r.n):
        l = r.len(i)
        if l < 9: continue
        n = max(1, round(l / 6.4)); q.lod = 2
        for k in range(n): a = (k + .5) * l / n; r.pier(RD, i, a - 1.25, .3, .5, 2 * F + .4, H - .9); r.pier(RD, i, a + 1.25, .3, .5, 2 * F + .4, H - .9)
        for y in range(3, 8): r.ring(RD, .42, y * F - .28, .42, y * F + .28, (i,))
        q.lod = 0; m = max(1, round(l / 19)); [r.pier(TN, i, k * (l - 2) / m + 1, 1.6, .8, 0, H - .9) for k in range(m + 1)]
    # portico in the middle of the long south wall
    i = max((k for k in range(r.n) if r.N[k][1] > .9), key=r.len); l = r.len(i); c = l / 2
    for k in range(4): x, _, z = r.spot(i, c - 12 + k * 8, 6.2); q.cyl(RD, x, z, .9, 16.6, 1.15, 1.15, 14, ''); q.cyl(CR, x, z, 0, .9, 1.6, 1.6, 14, 't'); q.ring(x - 1.1, z - 1.1, x + 1.1, z + 1.1, 0, 17)
    def block(mat, s0, s1, d0, d1, y0, y1, walk=True):
        A = [r.spot(i, s0, d0, 0), r.spot(i, s1, d0, 0), r.spot(i, s1, d1, 0), r.spot(i, s0, d1, 0)]; N = (r.N[i][0], 0, r.N[i][1]); T = (A[1][0] - A[0][0], 0, A[1][2] - A[0][2]); v = lambda p, y: (p[0], y, p[2])
        q.quad(mat, toward([v(A[3], y0), v(A[2], y0), v(A[2], y1), v(A[3], y1)], N)); q.quad(mat, toward([v(A[0], y0), v(A[3], y0), v(A[3], y1), v(A[0], y1)], tuple(-t for t in T))); q.quad(mat, toward([v(A[1], y0), v(A[2], y0), v(A[2], y1), v(A[1], y1)], T)); q.quad(mat, toward([v(p, y1) for p in A], UP)); q.quad(mat, toward([v(p, y0) for p in A], DOWN))
        if walk: q.floor(toward([v(p, y1) for p in A], UP))
        for a, b in ((A[0], A[3]), (A[3], A[2]), (A[2], A[1])): q.wall(a[0], a[2], b[0], b[2], y0, y1)
    block(CR, c - 16, c + 16, 0, 8.4, 17.5, 23.4); block(TN, c - 17, c + 17, 0, 9.0, 23.4, 24.6); [block(CONC, c - 17 - k * .5, c + 17 + k * .5, 0, 8.6 + k * .6, 0, .54 - k * .18) for k in range(3)]
    r.sign('nsu', i, c - 14, c + 14, 8.5, 18.0, 22.8, glow=1.6); r.sign('doors', i, c - 10, c + 10, .2, .6, 5.4, glow=1.5); r.sign('atr', i, c - 11, c + 11, .2, 5.8, 17.2, glow=.7)
    # two bridges of glass over the yard
    for s in (62, 92):
        a = (5794.1 - 5845 + s * .996, -919.4 + 911 - s * .0897); b = (a[0] + 1.6, a[1] + 17.8); w = 2.2
        for y in (2, 5): f0, f1 = y * F, y * F + 3; q.box(CR, a[0] - w, a[0] + w + 1.6, f0 - .5, f0, a[1] - .6, b[1] + .6, 'xXyY'); q.box(CR, a[0] - w, a[0] + w + 1.6, f1, f1 + .4, a[1] - .6, b[1] + .6, 'xXyY'); q.box(AQUA, a[0] - w + .1, a[0] + w + 1.5, f0, f1, a[1] - .6, b[1] + .6, 'xX'); q.floor([(a[0] - w, f1 + .4, b[1]), (a[0] + w + 1.6, f1 + .4, b[1]), (a[0] + w + 1.6, f1 + .4, a[1]), (a[0] - w, f1 + .4, a[1])]); q.wall(a[0] - w, a[1], a[0] - w, b[1], f0 - .5, f1); q.wall(a[0] + w + 1.6, a[1], a[0] + w + 1.6, b[1], f0 - .5, f1)

def grab():
    """The bank tower of Mirpur 2: an eight-sided pale tower of 21 floors, a deep sill at every floor, dark strips of glass between, a closed stepped head with the bank's name, a low red wall round its foot. Origin (-782.4,481), not turned. The body is a house of the map."""
    q = Site('grab'); r = Round(q, [(x + 782.4, z - 481) for x, z in [(-801.4, 473.6), (-787.0, 464.0), (-767.6, 467.0), (-761.8, 473.9), (-763.0, 488.3), (-777.2, 497.5), (-797.6, 495.4), (-803.1, 488.2)]]); PL, P2 = M('smooth', '#ded8c8', 1.1, 0, .35), M('smooth', '#b9b1a0', 1.1, 0, .4); H = 21 * F; q.lod = 0
    r.ring(PL, .95, 2 * F - .25, .95, 2 * F + 1.05, None, [(19, 0, F, 0)]); r.ring(P2, 0, 2 * F - .25, .95, 2 * F - .25, None, [(19, 0, F, 0)], DOWN); q.lod = 2; r.ring(PL, .95, 2 * F + 1.05, .1, 2 * F + 1.2, None, [(19, 0, F, 0)], UP); q.lod = 0
    for i in range(r.n):
        l = r.len(i); [r.pier(PL, i, s, 1.7, 1.15, 0, H + 1) for s in (.85, l - .85)]
        if l > 15: r.pier(PL, i, l / 2, 1.3, 1.1, 0, H + 1)
    r.band(PL, 1.25, H - .6, H + 1.2); r.ring(DARK, .2, .6, .2, 2 * F - .5)
    R2 = Round(q, [(x * .84, z * .84) for x, z in r.R]); R3 = Round(q, [(x * .5, z * .5) for x, z in r.R])
    for S, y0, y1 in ((R2, H, H + 7.4), (R3, H + 7.4, H + 11)): S.ring(PL, 0, y0, 0, y1); area(q, P2, S.R, y1); [q.wall(*S.R[k], *S.R[(k + 1) % S.n], y0, y1) for k in range(S.n)]
    for i in (0, 1, 3, 4, 5, 7): l = R2.len(i); R2.sign('grab', i, max(.4, l / 2 - 7), min(l - .4, l / 2 + 7), .12, H + 2.2, H + 4.8, glow=1.8)
    q.rod(STEEL, (0, H + 11, 0), (0, H + 19, 0), .12, 5)
    a, b = r.spot(1, 4, 0), r.spot(1, 15, 7); q.box(PL, min(a[0], b[0]), max(a[0], b[0]), 4.3, 5.1, min(a[2], b[2]), max(a[2], b[2]), 'xXyYzZ'); [(q.cyl(P2, x, b[2] + .7, 0, 4.3, .4, .4, 10, ''), q.ring(x - .4, b[2] + .3, x + .4, b[2] + 1.1, 0, 4.3)) for x in (min(a[0], b[0]) + .8, max(a[0], b[0]) - .8)]; r.sign('doors', 1, 5, 14, .24, .05, 3.2, glow=1.6)

SQR = [(1304.1, 5992.1), (1293.1, 5992.8), (1290.0, 5944.4), (1342.7, 5941.2), (1344.6, 5971.5), (1339.0, 5977.5), (1311.5, 5984.1), (1306.0, 5991.6)]
def sqr():
    """The large white hospital on Panthapath: bands of white panels and blue glass, tall white blades at the corner, a landing place on the roof, and the closed footbridge over the road to its second house. Origin (1315.8,5963.7), not turned. The body is a house of the map, 15 floors."""
    q = Site('sqr'); r = Round(q, [(x - 1315.8, z - 5963.7) for x, z in SQR]); W, G, BL = M('smooth', '#e9ecee', .6, .05, .25), M('smooth', '#c3cbd0', .7, .05, .3), M('smooth', '#2c74b4', .18, .3, .04); H = 15 * F
    E = list(range(r.n)); r.ring(W, .55, 2 * F - .2, .55, 2 * F + 1.35, E, [(13, 0, F, 0)]); q.lod = 2; r.ring(G, 0, 2 * F - .2, .55, 2 * F - .2, E, [(13, 0, F, 0)], DOWN); r.ring(G, .55, 2 * F + 1.35, 0, 2 * F + 1.35, E, [(13, 0, F, 0)], UP); q.lod = 0; r.band(W, 1.1, H - .5, H + 1.5); r.band(W, 1.4, 2 * F - 1.3, 2 * F - .2)
    for i in E:
        l = r.len(i)
        if l > 20: r.pier(BL, i, l * .5, 5, .8, 2 * F, H); [r.pier(W, i, l * .5 + s * 3, .8, 1.3, 0, H + 1.5) for s in (-1, 1)]
    for i, s, h in ((0, 1, 7), (0, 10, 4), (6, 2, 9), (7, .6, 12), (5, 26, 6)): r.pier(W, i, min(s, r.len(i) - .6), 1.1, 2.4, 0, H + h)
    q.cyl(CONC, 4, -4, H + 3.4, .5, 10, 10, 20, 'tb'); q.sign('heli', [(-2.5, H + 3.94, 2.5), (10.5, H + 3.94, 2.5), (10.5, H + 3.94, -10.5), (-2.5, H + 3.94, -10.5)], glow=.4); [q.rod(STEEL, (4 + x * 7, H, -4 + z * 7), (4 + x * 7, H + 3.4, -4 + z * 7), .2, 5) for x in (-1, 1) for z in (-1, 1)]; q.floor([(-3, H + 3.92, 3), (11, H + 3.92, 3), (11, H + 3.92, -11), (-3, H + 3.92, -11)])
    r.sign('sqr', 5, 3, 25, 1.55, H - 4.2, H + 1, glow=1.8); r.sign('sqr', 2, 14, 40, 1.55, H - 4.6, H + 1.2, glow=1.8); r.sign('sqr', 1, 12, 38, 1.55, H - 4.6, H + 1.2, glow=1.8); r.sign('doors', 5, 9, 21, .2, .05, 3.6, glow=1.6)
    # the bridge over the road, x -24.6 .. -21 (west of the front), from the house's corner to the second house
    x0, x1, z0, z1, y0, y1 = -24.6, -21.0, 20.0, 74.0, 6.6, 10.4; q.box(W, x0, x1, y0 - .5, y0 + .9, z0, z1, 'xXyzZ'); q.box(BL, x0 + .12, x1 - .12, y0 + .9, y1 - .5, z0, z1, 'xXzZ'); q.box(W, x0 - .2, x1 + .2, y1 - .5, y1, z0 - .2, z1, 'xXyYzZ'); q.lod = 2; q.box(W, x0 + .02, x1 - .02, y0 + .9, y1 - .5, z0 + 9, z0 + 9.25, 'xXZz', rep=[(12, 0, 0, 3.8)]); q.lod = 0
    q.floor([(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)]); q.wall(x0, z0, x0, z1, y0 - .5, y1); q.wall(x1, z0, x1, z1, y0 - .5, y1); q.sign('sqr', [(x1 + .05, y0 - .4, z1 - 14), (x1 + .05, y0 - .4, z0 + 11), (x1 + .05, y1 - .1, z0 + 11), (x1 + .05, y1 - .1, z1 - 14)], glow=1.8); q.sign('sqr', [(x0 - .05, y0 - .4, z0 + 11), (x0 - .05, y0 - .4, z1 - 14), (x0 - .05, y1 - .1, z1 - 14), (x0 - .05, y1 - .1, z0 + 11)], glow=1.8)

def asadg():
    """The old gate at the west side of the parliament quarter: two tall tapering piers of worn plaster on stepped feet with plain brick reliefs, a globe of steel hoops between low walls. Made round its own middle; x along the footpath."""
    q = Site('asadg'); PL, BR = M('smooth', '#8d857a', 1.3, 0, .7), M('brick', '#9c5a44', 1.1, 0, .45)
    for s in (-1, 1):
        x = s * 3.4; q.box(PL, x - 1.7, x + 1.7, 0, .5, -1.2, 1.2, 'xXzZY'); q.box(PL, x - 1.35, x + 1.35, .5, 2.9, -.95, .95, 'xXzZY'); a, b, c, d, y0, y1 = 1.05, .72, .72, .5, 2.9, 11.5
        for N, P in (((0, 0, 1), [(-a, y0, b), (a, y0, b), (c, y1, d), (-c, y1, d)]), ((0, 0, -1), [(-a, y0, -b), (a, y0, -b), (c, y1, -d), (-c, y1, -d)]), ((1, 0, 0), [(a, y0, -b), (a, y0, b), (c, y1, d), (c, y1, -d)]), ((-1, 0, 0), [(-a, y0, -b), (-a, y0, b), (-c, y1, d), (-c, y1, -d)])): q.quad(PL, toward([(x + p[0], p[1], p[2]) for p in P], N))
        q.box(PL, x - .72, x + .72, y1 - .01, y1, -.5, .5, 'Y'); q.ring(x - 1.35, -.95, x + 1.35, .95, 0, 11.5)
        for z, w in ((.97, 1), (-.97, -1)): q.box(BR, x - .95, x + .95, .8, 2.6, min(z, z + w * .06), max(z, z + w * .06), 'xXyYzZ')
    q.box(PL, -1.7, 1.7, 0, 1.2, -.8, .8, 'xXzZY'); q.ring(-1.7, -.8, 1.7, .8, 0, 1.4); q.rod(STEEL, (0, 1.2, 0), (0, 3.0, 0), .08, 6)
    for k in range(6):
        t = k * math.pi / 6; P = [(math.cos(a) * math.cos(t) * 1.25, 4.2 + math.sin(a) * 1.25, math.cos(a) * math.sin(t) * 1.25) for a in [j * math.pi / 6 for j in range(13)]]; q.lod = 0 if k % 3 == 0 else 2; [q.rod(STEEL, a, b, .035, 4) for a, b in zip(P, P[1:])]
    for e in (-.6, 0, .6): R = math.sqrt(1.25 ** 2 - e * e); [q.rod(STEEL, (math.cos(j / 12 * 6.2832) * R, 4.2 + e, math.sin(j / 12 * 6.2832) * R), (math.cos((j + 1) / 12 * 6.2832) * R, 4.2 + e, math.sin((j + 1) / 12 * 6.2832) * R), .035, 4) for j in range(12)]

def person(q, mat, x, z, y, h, a, arms, skirt=False, lean=0):
    """A standing figure of cast concrete, h metres tall, looking along a (0 = +z); arms: two lists of points (right, up, forward) in body heights. No face."""
    c, s = math.cos(a), math.sin(a); p = lambda r, u, f: (x + (r * c + f * s) * h, y + u * h, z + (-r * s + f * c) * h)
    if skirt: q.cyl(mat, x, z, y, .5 * h, .135 * h, .095 * h, 9, '')
    else: [q.rod(mat, p(e * .055, .0, .05 * e), p(e * .05, .5, 0), .052 * h, 6) for e in (-1, 1)]; [q.rod(mat, p(e * .055, .02, .05 * e - .02), p(e * .06, .02, .05 * e + .09), .035 * h, 5) for e in (-1, 1)]
    q.cyl(mat, x, z, y + .47 * h, .2 * h, .092 * h, .112 * h, 9, ''); q.cyl(mat, x, z, y + .67 * h, .145 * h, .125 * h, .06 * h, 9, 't'); q.cyl(mat, x, z, y + .8 * h, .06 * h, .034 * h, .034 * h, 7, ''); t = p(0, .915, .008); q.cyl(mat, t[0], t[2], y + .85 * h, .055 * h, .042 * h, .062 * h, 9, ''); q.cyl(mat, t[0], t[2], y + .905 * h, .075 * h, .062 * h, .036 * h, 9, 't')
    for A in arms: [q.rod(mat, p(*u), p(*v), (.034 if k == 0 else .028) * h, 5) for k, (u, v) in enumerate(zip(A, A[1:]))]
def apar():
    """The monument of the three fighters before the arts building: two men with rifles and a woman with a first-aid bag, cast in grey stone chips, on a three-sided foot. Origin (2415,8097), not turned; they look to +z."""
    q = Site('apar'); G, G2 = M('smooth', '#99948a', 1.4, 0, .5), M('smooth', '#7c776d', 1.4, 0, .55); T = [(-3.4, -2.3), (3.4, -2.3), (3.4, 1.4), (0, 3.6), (-3.4, 1.4)]
    for k, (e, y0, y1) in enumerate(((1.35, 0, .4), (1, .4, 1.9))): R = Round(q, [(x * e, z * e) for x, z in T]); R.ring(G2 if k else CONC, 0, y0, 0, y1); area(q, G2 if k else CONC, R.R, y1); [q.wall(*R.R[i], *R.R[(i + 1) % 5], y0, y1) for i in range(5)]
    y = 1.9; J = json.load(open(os.path.join(KIT, 'figures.json')))  # the bodies: tools/landmarks/figures.py in Blender
    def body(n, x, z, a, mat):
        c, w = math.cos(a), math.sin(a); q.lod = 2
        for F_ in J[n]: q.quad(mat, [(x + (u * c + v * w) / 100, y + h / 100, z + (v * c - u * w) / 100) for u, h, v in F_])
        q.lod = 0
    body('f1', 0, .9, 0, G); body('f2', -1.9, -.3, -.25, G); body('f3', 1.9, -.3, .25, G); q.rod(G2, (-.62, y + 2.1, 1.0), (-.34, y + 4.5, .45), .07, 6); q.rod(G2, (-.62, y + 2.1, 1.0), (-.66, y + 1.65, 1.12), .11, 5)
    q.rod(G2, (-2.95, y + .05, .25), (-2.62, y + 2.95, .22), .06, 6); q.rod(G2, (-2.95, y + .05, .25), (-2.9, y + .6, .26), .11, 5); q.box(G2, 2.3, 2.72, y + 1.3, y + 1.75, -.7, -.35, 'xXyYzZ'); q.rod(G2, (2.5, y + 1.75, -.5), (1.62, y + 2.95, -.2), .035, 4); q.ring(-2.6, -1, 2.6, 1.4, 1.9, 6)

def shpil():
    """The round column of baked clay at the crossing of Shahbag, covered with rows of lettering (here the letters of the alphabet), on a round stepped foot. Made round its own middle."""
    q = Site('shpil'); T, T2 = M('smooth', '#a9573a', 1.2, 0, .35), M('smooth', '#8a4630', 1.2, 0, .4); q.cyl(CONC, 0, 0, 0, .35, 2.7, None, 16, 't'); q.cyl(CONC, 0, 0, .35, .35, 2.1, None, 16, 't'); q.cyl(T2, 0, 0, .7, .5, 1.42, None, 16, 't'); q.cyl(T, 0, 0, 1.2, 7.4, 1.25, None, 16, ''); q.cyl(T2, 0, 0, 8.6, .45, 1.38, None, 16, 'tb')
    n = 16
    for k in range(n):
        a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n; A = lambda t: (math.sin(t) * 1.275, math.cos(t) * 1.275); (x0, z0), (x1, z1) = A(a), A(b); u = k % 8 / 8
        for y0, y1, v in ((1.2, 4.9, 0), (4.9, 8.6, 0)): U = u if y0 < 2 else (u + .375) % 1; q.sign('abc', [(x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0)], glow=.25, uv=(U, 0, U + .125, 1))
    q.ring(-1.3, -1.3, 1.3, 1.3, 0, 8.6); q.floor([(-1.9, .35, -1.9), (-1.9, .35, 1.9), (1.9, .35, 1.9), (1.9, .35, -1.9)])

def gul2b():
    """The old corner house on the south side of the circle of Gulshan 2 behind stacked billboards, two more on its roof. Origin (4643.6,1391.9), not turned; the boards look to -z. House of the map, 5 floors, front 18 m, its neighbour in the west 9 m."""
    q = Site('gul2b'); BK = M('smooth', '#3a4046', .9, .2, .4); H = 5 * F
    def board(c, x0, x1, y0, y1, z, back=False): q.box(BK, x0 - .12, x1 + .12, y0 - .12, y1 + .12, z, z + .22, 'xXyYzZ' if back else 'xXyYz'); q.back(c, x0, x1, y0, y1, z - .02, glow=1.7)
    board('bb1', -8.6, 8.7, 11.1, H + .7, -1.9); board('bb2', -8.6, 8.7, 7.2, 10.8, -1.9); board('bb4', -8.6, .0, 3.9, 6.95, -1.9); board('bb3', .4, 8.7, 3.9, 6.95, -1.9)
    q.lod = 2; [q.rod(STEEL, (x, y, -1.75), (x, y, .5), .06, 4) for x in (-8.3, -2.8, 2.8, 8.4) for y in (4.2, 7.4, 11.4, 15.6)]; q.lod = 0
    y0, y1 = H + 2.2, H + 8.2; board('bb2', -7.5, 7.5, y0, y1 - 1.6, 1.2, True); [q.rod(STEEL, (x, H, 1.5), (x, y1 - 1.6, 1.5), .11, 5) for x in (-7, 0, 7)]; [q.rod(STEEL, (x, H, 5), (x, y1 - 2.4, 1.55), .07, 4) for x in (-7, 0, 7)]
    board('bb4', -20.0, -12.0, H + 1.4, H + 4.4, 2.2, True); [q.rod(STEEL, (x, H, 2.5), (x, H + 4.4, 2.5), .1, 5) for x in (-19.5, -12.5)]; board('bb1', -20.2, -11.6, 8.8, 11.8, -.5)

def tarps():
    """Food and tea stalls under tarpaulins on bamboo beside the road below the flyover at Mohakhali. Made round its own middle, x along the footpath, +z to the street, 15 m long."""
    q = Site('tarps'); TARP = [M('smooth', c, .8, 0, .4) for c in ('#2b66a8', '#d56a2c', '#9b958a', '#2b66a8')]; POLE, WOOD, RD, TB = M('smooth', '#9a8558', 1.2, 0, .5), M('smooth', '#7a5a3c', 1.2, 0, .5), M('smooth', '#b5302a', .8, 0, .35), M('smooth', '#2f6fae', .7, 0, .3)
    for k in range(4):
        x0 = -7.6 + 3.8 * k; x1 = x0 + 3.65; h = 2.45 + (.18, 0, .22, .08)[k]; m = (x0 + x1) / 2; P = [(x0, h, 1.7), (m, h - .18, 1.75), (x1, h, 1.7), (x1, h + .5, -1.5), (m, h + .3, -1.5), (x0, h + .5, -1.5)]
        q.quad(TARP[k], toward([P[0], P[1], P[4], P[5]], UP), two=True); q.quad(TARP[k], toward([P[1], P[2], P[3], P[4]], UP), two=True); q.quad(TARP[k], [(x0, h - .3, 1.72), (x1, h - .3, 1.72), (x1, h, 1.7), (x0, h, 1.7)], two=True)
        for x in (x0 + .05, x1 - .05): q.rod(POLE, (x, 0, 1.65), (x, h + .1, 1.65), .04, 5); q.rod(POLE, (x, 0, -1.45), (x, h + .55, -1.45), .04, 5)
        q.lod = 2; q.box(WOOD if k % 2 else TB, x0 + .4, x1 - .6, .42, .5, .95, 1.35, 'xXyYzZ'); q.box(WOOD, x0 + .5, x0 + .6, 0, .42, 1.0, 1.3, 'xXzZ', rep=[(2, 2.35, 0, 0)])
        if k in (0, 2): q.box(RD, m - 1.1, m + 1.1, .25, 1.05, -.9, .1, 'xXyYzZ'); q.box(M('smooth', '#e8e4d8', .6, 0, .3), m - 1.1, m + 1.1, 1.05, 1.5, -.9, -.82, 'xXYzZ'); q.cyl(STEEL, m - .6, -.3, 1.05, .3, .2, .22, 8, 't'); q.cyl(STEEL, m + .4, -.4, 1.05, .22, .26, .26, 8, 't')
        else: q.box(TB, m - 1.3, m + 1.3, .72, .78, -.7, .1, 'xXyYzZ'); q.box(WOOD, m - 1.2, m - 1.1, 0, .72, -.6, 0, 'xXzZ', rep=[(2, 2.3, 0, 0)]); q.box(WOOD, m - 1.2, m + 1.2, .4, .46, -1.25, -.95, 'xXyYzZ')
        q.lod = 0; q.ring(m - 1.2, -.9, m + 1.2, .1, 0, 1.1)

THE = [(3800.1, 8006.8), (3825.6, 8009.8), (3824.4, 8019.4), (3827.9, 8019.8), (3827.4, 8023.7), (3830.1, 8024.0), (3829.7, 8027.5), (3832.0, 8027.7), (3831.6, 8031.3), (3834.2, 8031.6), (3833.8, 8035.5), (3837.4, 8035.9), (3833.2, 8075.2), (3838.3, 8075.8), (3835.1, 8106.5), (3817.2, 8104.6), (3817.8, 8098.7), (3795.2, 8096.3), (3790.7, 8085.0)]
def naty():
    """The national theatre: closed cream walls, a fan of blue glass over broad steps, a canopy of steel tubes before it, a higher stage tower. Origin (3814.9,8058.4), not turned; the steps lie at -x. The body is a house of the map, 5 floors."""
    q = Site('naty'); R = [(x - 3814.9, z - 8058.4) for x, z in THE]; r = Round(q, R); H = 5 * F; CR, C2, BL = M('smooth', '#e6dcc4', 1.1, 0, .35), M('smooth', '#cbbd9e', 1.1, 0, .4), M('smooth', '#2f86c0', .16, .35, .04); r.ring(CR, .3, 1.2, .3, H + 1.2); r.ring(C2, .5, 0, .5, 1.2); r.ring(C2, .5, 1.2, .3, 1.2, None, (), UP); r.ring(CR, .3, H + 1.2, 0, H + 1.2, None, (), UP)
    q.box(CR, -4, 17, H, H + 9, 20, 40, 'xXzZY'); q.ring(-4, 20, 17, 40, H, H + 9); q.floor([(-4, H + 9, 40), (17, H + 9, 40), (17, H + 9, 20), (-4, H + 9, 20)])
    i = r.n - 1; l = r.len(i); Q = lambda s, d, y: r.spot(i, s, d, y); N = (r.N[i][0], 0, r.N[i][1])  # the long west wall
    for k in range(10):
        t0, t1 = k / 10, (k + 1) / 10; b = lambda t: 1 + 7 * math.sin(t * math.pi); s = lambda t: l * .22 + l * .56 * t; q.quad(BL, toward([Q(s(t0), b(t0), 4.4), Q(s(t1), b(t1), 4.4), Q(s(t1), b(t1) + 1.6, H - 2), Q(s(t0), b(t0) + 1.6, H - 2)], N))
        for y, w in ((4.4, 0), (H - 2, 1.6), (9.4, .75)): q.quad(CR, toward([Q(s(t0), b(t0) + w + .15, y - .3), Q(s(t1), b(t1) + w + .15, y - .3), Q(s(t1), b(t1) + w + .15, y + .5), Q(s(t0), b(t0) + w + .15, y + .5)], N))
        q.quad(CR, toward([Q(s(t0), 0, H - 1.5), Q(s(t1), 0, H - 1.5), Q(s(t1), b(t1) + 1.75, H - 1.5), Q(s(t0), b(t0) + 1.75, H - 1.5)], UP)); q.floor(toward([Q(s(t0), 0, H - 1.5), Q(s(t1), 0, H - 1.5), Q(s(t1), b(t1) + 1.75, H - 1.5), Q(s(t0), b(t0) + 1.75, H - 1.5)], UP)); a, c = Q(s(t0), b(t0), 0), Q(s(t1), b(t1), 0); q.wall(a[0], a[2], c[0], c[2], 0, H - 1.5)
        q.quad(C2, toward([Q(s(t0), b(t0), 0), Q(s(t1), b(t1), 0), Q(s(t1), b(t1), 4.2), Q(s(t0), b(t0), 4.2)], N))
    for k in (3, 5): r.sign('doors', i, l * .22 + l * .056 * k, l * .22 + l * .056 * (k + 1) + 1, 8.35, .1, 3.2, glow=1.5)
    # canopy of tubes on four masts
    S = [l * .3 + l * .4 * k / 6 for k in range(7)]; D = [10, 13, 16, 19]; q.lod = 2
    for k in range(7):
        for m in range(4):
            if k < 6: q.rod(STEEL, Q(S[k], D[m], 6.2), Q(S[k + 1], D[m], 6.2), .07, 4)
            if m < 3: q.rod(STEEL, Q(S[k], D[m], 6.2), Q(S[k], D[m + 1], 6.2), .07, 4)
            if k < 6 and m < 3: c = Q((S[k] + S[k + 1]) / 2, (D[m] + D[m + 1]) / 2, 7.6); [q.rod(STEEL, Q(S[k + a], D[m + b], 6.2), c, .05, 4) for a in (0, 1) for b in (0, 1)]
    q.lod = 0
    for k, m in ((1, 3), (5, 3), (1, 0), (5, 0)): a = Q(S[k], D[m], 0); q.rod(STEEL, a, Q(S[k], D[m], 6.2), .16, 6); q.ring(a[0] - .2, a[2] - .2, a[0] + .2, a[2] + .2, 0, 6)
    r.sign('naty', i, l * .36, l * .64, 1.0, H + .1, H + 4.4, glow=1.6)

SMHR = [[(2163.2, 8647.9), (2161.2, 8647.9), (2161.2, 8643.4), (2165.3, 8643.4), (2165.3, 8645.4), (2167.2, 8645.4), (2167.0, 8598.4), (2174.9, 8598.4), (2175.0, 8642.6), (2178.9, 8644.8), (2226.5, 8644.6), (2230.5, 8640.7), (2230.4, 8624.5), (2240.3, 8624.8), (2241.0, 8598.1), (2244.7, 8598.1), (2244.7, 8624.5), (2253.5, 8624.5), (2253.5, 8640.7), (2257.4, 8644.6), (2278.2, 8644.2), (2278.3, 8656.4), (2254.1, 8656.5), (2254.1, 8662.8), (2246.7, 8662.8), (2246.7, 8662.2), (2245.0, 8662.2), (2244.8, 8661.2), (2244.1, 8660.2), (2243.2, 8659.6), (2242.1, 8659.3), (2241.0, 8659.6), (2240.0, 8660.2), (2239.4, 8661.2), (2239.1, 8662.3), (2234.8, 8662.3), (2234.8, 8663.2), (2229.1, 8663.2), (2229.0, 8656.6), (2175.8, 8656.8), (2175.8, 8658.3), (2170.3, 8658.3), (2170.3, 8657.4), (2165.4, 8657.4), (2165.4, 8658.3), (2161.8, 8658.3), (2161.8, 8653.9), (2163.2, 8653.9)], [(2244.7, 8598.1), (2241.0, 8598.1), (2240.9, 8571.2), (2229.2, 8571.2), (2229.2, 8554.6), (2226.2, 8551.6), (2178.7, 8551.8), (2174.8, 8554.7), (2174.9, 8598.4), (2167.0, 8598.4), (2166.8, 8550.5), (2163.6, 8550.5), (2163.6, 8552.2), (2159.5, 8552.2), (2159.4, 8547.9), (2163.6, 8547.9), (2163.5, 8542.2), (2159.4, 8542.2), (2159.4, 8537.2), (2164.8, 8537.2), (2164.8, 8541.2), (2171.0, 8541.2), (2171.0, 8537.7), (2178.4, 8537.6), (2178.4, 8542.1), (2175.3, 8542.1), (2175.3, 8543.6), (2199.1, 8543.5), (2199.0, 8538.4), (2204.7, 8538.3), (2204.7, 8543.5), (2228.5, 8543.4), (2228.5, 8541.9), (2231.4, 8541.9), (2231.2, 8514.2), (2250.8, 8514.2), (2250.9, 8541.8), (2253.0, 8541.8), (2253.0, 8543.3), (2277.8, 8543.2), (2277.8, 8538.0), (2277.8, 8551.6), (2257.3, 8551.6), (2254.9, 8554.1), (2254.9, 8571.2), (2244.7, 8571.2)], [(2278.3, 8656.4), (2278.2, 8644.2), (2305.1, 8643.7), (2307.8, 8641.0), (2307.8, 8554.1), (2305.1, 8551.6), (2277.8, 8551.6), (2277.8, 8538.0), (2283.3, 8538.0), (2283.3, 8543.2), (2307.5, 8543.0), (2307.5, 8540.7), (2306.7, 8540.7), (2306.7, 8537.1), (2311.2, 8537.1), (2311.2, 8540.6), (2317.0, 8540.6), (2317.0, 8536.5), (2322.2, 8536.5), (2322.2, 8549.8), (2316.4, 8549.9), (2316.8, 8641.5), (2322.7, 8641.5), (2322.7, 8656.2), (2320.1, 8656.2), (2320.1, 8660.9), (2304.7, 8660.9), (2304.7, 8656.3)]]
def inside_(R, x, z): return sum((a[1] > z) != (b[1] > z) and x < a[0] + (z - a[1]) / (b[1] - a[1]) * (b[0] - a[0]) for a, b in zip(R, R[1:] + R[:1])) % 2 == 1
SMH = [[(2161.2, 8643.4), (2165.3, 8643.4), (2165.3, 8645.4), (2167.2, 8645.4), (2167.0, 8598.4), (2166.8, 8550.5), (2163.6, 8550.5)], [(2175.3, 8543.6), (2199.1, 8543.5), (2199.0, 8538.4), (2204.7, 8538.3), (2204.7, 8543.5), (2228.5, 8543.4)], [(2253.0, 8543.3), (2277.8, 8543.2), (2283.3, 8543.2), (2307.5, 8543.0)], [(2316.4, 8549.9), (2316.8, 8641.5)], [(2304.7, 8656.3), (2278.3, 8656.4), (2254.1, 8656.5)], [(2229.0, 8656.6), (2175.8, 8656.8)],
    [(2174.9, 8598.4), (2175.0, 8642.6)], [(2178.9, 8644.8), (2226.5, 8644.6)], [(2230.4, 8624.5), (2240.3, 8624.8), (2241.0, 8598.1), (2240.9, 8571.2), (2229.2, 8571.2)], [(2226.2, 8551.6), (2178.7, 8551.8)], [(2174.8, 8554.7), (2174.9, 8598.4)], [(2244.7, 8571.2), (2244.7, 8598.1), (2244.7, 8624.5)], [(2257.4, 8644.6), (2278.2, 8644.2), (2305.1, 8643.7)], [(2307.8, 8641.0), (2307.8, 8554.1)], [(2305.1, 8551.6), (2277.8, 8551.6), (2257.3, 8551.6)], [(2231.4, 8541.9), (2231.2, 8514.2), (2250.8, 8514.2), (2250.9, 8541.8)]]
def smh():
    """The old hall of residence with two yards: arcades of pointed arches on two floors, brown bands, small domes over the gate house and the four corners. Origin (2242,8598), not turned. The body: three houses of the map, 3 floors."""
    q = Site('smh'); CR, BN, DM = M('smooth', '#e8dabb', 1.1, 0, .4), M('smooth', '#b07a52', 1.1, 0, .4), M('smooth', '#d8cdb2', 1.2, 0, .45); H = 3 * F
    for L in SMH:
        for a, b in zip(L, L[1:]):
            l = math.hypot(b[0] - a[0], b[1] - a[1]); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); N = ((b[1] - a[1]) / l, -(b[0] - a[0]) / l)
            if any(inside_(R, m[0] + N[0] * .5, m[1] + N[1] * .5) for R in SMHR): N = (-N[0], -N[1])
            P = lambda t, d, y: (a[0] - 2242 + (b[0] - a[0]) * t + N[0] * d, y, a[1] - 8598 + (b[1] - a[1]) * t + N[1] * d); T3 = (N[0], 0, N[1]); n = max(1, round(l / 7.6)) if l > 5.5 else 0
            for y0, y1, d in ((H - .5, H + 1.1, .35), (4.75, 5.15, .3)): q.quad(BN if d < .33 else CR, toward([P(0, d, y0), P(1, d, y0), P(1, d, y1), P(0, d, y1)], T3)); q.quad(CR, toward([P(0, d, y1), P(1, d, y1), P(1, 0, y1), P(0, 0, y1)], UP))
            for k in range(n):
                for y0, y1 in ((.05, 4.75), (5.15, H - .5)):
                    c = [P(k / n, .2, y0), P((k + 1) / n, .2, y0), P((k + 1) / n, .2, y1), P(k / n, .2, y1)]; u = (c[1][0] - c[0][0], c[1][2] - c[0][2])
                    if u[0] * N[1] - u[1] * N[0] < 0: c = [c[1], c[0], c[3], c[2]]
                    q.sign('smha', c, glow=.25)
    for x, z, w, h in ((-8.6, -81.6, 1.9, 6.4), (6.6, -81.6, 1.9, 6.4), (-79.5, -58, 2.2, 4.6), (75.5, -57.6, 2.2, 4.6), (-79, 52, 2.2, 4.6), (73, 54, 2.2, 4.6), (0, 57, 2.6, 5.4)):
        q.box(CR, x - w, x + w, H, H + h - 2.4, z - w, z + w, 'xXzZY'); q.box(BN, x - w - .25, x + w + .25, H + h - 2.6, H + h - 2.2, z - w - .25, z + w + .25, 'xXzZYy'); q.ring(x - w, z - w, x + w, z + w, H, H + h - 2.2); onion(q, DM, x, z, H + h - 2.2, w * .95)
    q.sign('smhn', [(4.5, H - .3, -84.2), (-5.5, H - .3, -84.2), (-5.5, H + 1.6, -84.2), (4.5, H + 1.6, -84.2)], glow=1.4); q.sign('doors', [(3, .1, -84.12), (-4, .1, -84.12), (-4, 3.6, -84.12), (3, 3.6, -84.12)], glow=1.3)

EWU = [[(5768.7, 4256.0), (5775.6, 4243.3), (5772.1, 4241.4), (5778.2, 4230.1), (5812.2, 4248.4), (5810.8, 4250.8), (5818.1, 4254.7), (5805.5, 4277.9), (5801.5, 4275.7), (5799.4, 4279.4), (5782.2, 4270.1), (5785.0, 4264.9)], [(5780.9, 4211.4), (5790.8, 4192.0), (5831.4, 4212.5), (5821.5, 4231.9)]]
def ewu():
    """The brick university at Aftabnagar: dark red blocks with deep window rows round a yard, stepped heads, the name over the gate. Origin (5799,4235), not turned. The bodies are houses of the map."""
    q = Site('ewu'); BR, B2 = M('brick', '#a2523f', 1.1, 0, .3), M('smooth', '#d9cdb8', 1, 0, .3)
    for R, fl in zip(EWU, (8, 9)):
        r = Round(q, [(x - 5799, z - 4235) for x, z in R]); H = fl * F; r.band(BR, .8, H - 1, H + 1.5); r.band(B2, .6, F - .25, F + .3); q.lod = 2; r.ring(BR, .55, 2 * F - .5, .55, 2 * F + .55, None, [(fl - 2, 0, F, 0)]); q.lod = 0
        for i in range(r.n):
            l = r.len(i)
            if l > 12: n = max(1, round(l / 10)); [r.pier(BR, i, k * (l - 1.8) / n + .9, 1.8, 1.0, 0, H + 1.5) for k in range(n + 1)]
        i = max(range(r.n), key=r.len); l = r.len(i); r.sign('ewu', i, l / 2 - 9, l / 2 + 9, 1.05, H - 3.4, H - .1, glow=1.6); r.sign('doors', i, l / 2 - 4, l / 2 + 4, .25, .05, 3.1, glow=1.4)

HOSTEL = {  # brick houses of the members along the lake, outlines from the map data (world metres)
    'mpa': [(1103.3, 4985.5), (1104.4, 4998.5), (1109.4, 4998.1), (1110.7, 5013.4), (1105.7, 5013.8), (1106.8, 5027.1), (1150.8, 5023.4), (1149.6, 5009.5), (1145.2, 5009.9), (1143.9, 4994.9), (1149.0, 4994.5), (1148.0, 4981.7), (1128.6, 4983.3), (1129.7, 4996.3), (1133.7, 4996.0), (1134.9, 5010.9), (1119.1, 5012.2), (1117.9, 4997.1), (1122.5, 4996.7), (1121.4, 4984.0)],
    'mpb': [(792.4, 5018.3), (793.4, 5026.8), (798.0, 5034.0), (805.1, 5033.3), (809.2, 5026.1), (808.1, 5018.4), (826.8, 5017.0), (827.4, 5024.3), (831.6, 5029.4), (839.0, 5029.1), (843.0, 5023.8), (842.4, 5016.6), (862.6, 5015.4), (863.3, 5021.8), (866.7, 5026.2), (874.6, 5025.6), (878.1, 5020.4), (877.5, 5013.3), (895.8, 5010.9), (896.8, 5018.9), (901.0, 5024.2), (911.0, 5023.3), (912.2, 5017.4), (911.5, 5009.1), (921.8, 5008.0), (920.2, 4993.6), (907.8, 4995.1), (907.6, 4989.1), (896.9, 4989.5), (897.5, 4996.3), (874.0, 4998.1), (873.1, 4991.6), (862.5, 4992.4), (863, 4999.2), (842, 5001), (841.4, 4994.2), (827, 4995.4), (827.5, 5002), (791.5, 5004.6)],
    'mpc': [(1307.9, 4739.3), (1309.3, 4780.4), (1355.1, 4778.9), (1353.7, 4737.8)], 'mpd': [(1267.1, 4787.8), (1268.2, 4815.8), (1233.6, 4817.1), (1235.1, 4858.2), (1268.1, 4857.0), (1267.1, 4832.5), (1320.1, 4830.5), (1318.4, 4785.9)]}
LSHAPE = lambda x, z: [(x + a, z + b) for a, b in ((-17, -13), (1, -14.5), (2, -1), (4.5, -3), (18.5, -4), (19.5, 10), (15.5, 11), (16, 18.6), (7.6, 19.2), (7.9, 23.4), (-14, 24.6), (-15, 9.5), (-7, 9), (-7.8, -0.2), (-16, 0.4))]
MPOS = dict(mpe=(787, 4935), mpf=(740, 4895), mpg=(693, 4856), mph=(647, 4815))
def hostel(name, R, floors=3):
    cx, cz = sum(p[0] for p in R) / len(R), sum(p[1] for p in R) / len(R); q = Site(name); r = Round(q, [(x - cx, z - cz) for x, z in R]); h = floors * 3.6 + 1.1; print(name, round(cx, 1), round(cz, 1))
    from mathutils.geometry import tessellate_polygon
    V = [Vector((x, z, 0)) for x, z in r.R]
    for t in tessellate_polygon([V]): P = toward([(V[i].x, h - 1, V[i].y) for i in t], (0, 1, 0)); q.quad(PAVER, P); q.floor(P)
    for i in range(r.n):
        l = r.len(i); a, b = r.R[i], r.R[(i + 1) % r.n]; an = math.atan2(*r.N[i]); f = Face(q, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, an); q.lod = 0; f.poly(BRICKR, [(-l / 2, -1), (l / 2, -1), (l / 2, h), (-l / 2, h)], 0); f.poly(BRICKR, [(l / 2, h - 1), (-l / 2, h - 1), (-l / 2, h), (l / 2, h)][::1], -.3); q.wall(*a, *b, -1, h); q.lod = 2
        if l > 11:  # wide faces: big rounds, an eye below
            n = int(l // 11)
            for k in range(n): x = (k + .5) * l / n - l / 2; f.disc(x, h * .6, 3.1, 14); f.cut([(x - 2.6, 1.6), (x, .7), (x + 2.6, 1.6), (x, 2.7)], .3)
        elif l > 6: f.disc(0, h * .56, 2.1, 12)
        elif l > 4.5: f.slot(-.8, .8, 1, h - 2.2)

if __name__ == '__main__' or True:
    old = bpy.context.window.scene; Site.n = 0; wipe()
    for f in (mall, sangsad, plaza, nplaza, novo, hotel, agar, conf, ekat, libr, heart, indoor, swim, memo, mazar, masjid, church, fanch, term, cine, kbaz, dheu, fold, hplaza, pinkm, banb, chst, nmkt, votb, sci, purb, gul2, phb, farm, jfp, court, stamb, doyel, stad, gaus, uhos, gul1, gsc, gram, skst, titu, azad, bmsq, gsoc, khbr, bracu, nsu, grab, sqr, asadg, apar, naty, ewu, smh, shpil, gul2b, tarps): f()
    for k, R in HOSTEL.items(): hostel(k, R)
    for k, p in MPOS.items(): hostel(k, LSHAPE(*p))
    scene().view_layers[0].update(); export(OUT); assert bpy.context.window.scene == old
