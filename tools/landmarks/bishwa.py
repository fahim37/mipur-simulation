"""The known places of Airport Road (Bishwa Road): hospital, its gate, the hotel with the pond, the railway station, the rail crossing at Kuril, shelters, LED boards, graveyard gate. Outlines from OpenStreetMap, floors 3.2 m as in the map; the houses themselves are map houses (tools/map/add_places.py), this is what stands round them.
Run inside Blender: KIT = folder of this file, OUT = path of bishwa_model.js, then exec. Works only in the scene BISHWA8. lod: 0 always, 2 to the middle distance, 1 near, 3 near and only on High."""
import sys, importlib
sys.path.insert(0, KIT) if KIT not in sys.path else None
import bishwa_kit; importlib.reload(bishwa_kit); from bishwa_kit import *
F = 3.2
WHITE, CREAM, BRICK, RED = M('smooth', '#e9e6dc', .9, 0, .3), M('plaster', '#dccfb2', 1, 0, .4), M('smooth', '#9a4a36', 1, 0, .35), M('smooth', '#b3221f', .7, .05, .15)
GLASS, DARK, STEEL, CONC = M('smooth', '#28506a', .22, .3, .06), M('smooth', '#25292c', .8, .1, .2), M('metal', '#a9aeae', .7, .5, .25), M('smooth', '#a8a399', 1.6, 0, .5)
BLUE, GREEN, YEL, ROOFR = M('smooth', '#1d5aa6', .7, .05, .15), M('smooth', '#1f7a4c', .8, .05, .2), M('smooth', '#e0a91c', .8, .05, .25), M('tin', '#7a3526', .9, 0, .35)
TIN, WATER, PINK, TILE, BLACK, WOOD = M('tin', '#a8b2b4', .9, .3, .4), M('smooth', '#2b5f66', .12, .3, .02), M('smooth', '#d9b9a6', 1, 0, .3), M('statile', '#e8e4da', 1, 0, .25), M('smooth', '#1b1c1e', .9, 0, .25), M('planks', '#9a7a58', 1, 0, .5)

PALE, PALE2, BROWN, BLUEG = M('smooth', '#c3cbc6', .8, .05, .2), M('smooth', '#dfe2dd', .9, 0, .2), M('smooth', '#97663f', .9, 0, .25), M('smooth', '#1b3fae', .2, .3, .05)
CREAMH, MAROON, GOLD, TILER, ROCK = M('smooth', '#e2d3b2', 1, 0, .3), M('smooth', '#561b19', .8, 0, .2), M('smooth', '#c99a3c', .5, .2, .15), M('tin', '#b8402e', .9, 0, .15), M('cast', '#8a6a4c', 1, 0, .5)

def hospital():
    """Origin (4149.5,-1372). As it stands on the Airport Road: two wings whose south ends bow outwards, open below, plain blue glass, then five ribbons between pale bands; brown towers; a round middle with brown galleries; one flat canopy across the court."""
    q = Site('hosp'); H = 11 * F; L0, L1 = 4.2, 5.5; M0, M1 = 18.2, 20.0; TOP = H + 3.3
    for x0, x1, z1 in ((-50.9, -19.9, 38.7), (19.2, 50.8, 37.8)):
        s = -1 if x0 < 0 else 1; xo, xi = (x0, x1) if s < 0 else (x1, x0); mid = (x0 + x1) / 2; W = 2.7; b = Bow(q, x0 + W, x1 - W, z1 + .7, 4.4, 10)
        q.lod = 0; b.band(PALE, 1.0, L0, L1, 0); b.glass('glass', 0, L1, 11.85); b.glass('glass', 0, 11.85, M0); b.band(PALE, .75, M0, M1, 0)
        for k in range(5): b.glass('glass', 0, M1 + F * k, M1 + F * k + 1.75, .25 * (k % 4), .25 * (k % 4) + .25)
        b.band(PALE, .5, M1 + 1.75, M1 + F, 0, [(4, 0, F, 0)]); y = M1 + 4 * F + 1.75; b.band(PALE, .55, y, TOP, 0); b.back(PALE, 0, H, TOP); b.sign('hosp', .62, y + .75, y + 3.15, 1, 9, 1.3)
        b.cap(M('roof', '#a8a399', 1, 0, .6), .3, H + .06, z1 - .3); b.solid(.7, L0, TOP); q.lod = 2
        for i in range(b.n): p, r = b.at(i, 1, L0 + .02), b.at(i + 1, 1, L0 + .02); q.quad(PALE2, [r, p, (p[0], L0 + .02, z1), (r[0], L0 + .02, z1)])  # the ceiling over the open ground floor
        # the straight ends beside the bow, brown below and pale above
        q.lod = 0
        for a in (x0, x1 - W): a0 = a - (.55 if a == x0 else 0); a1 = a + W + (.55 if a != x0 else 0); q.box(BROWN, a0, a1, 0, M0, z1 - 5, z1 + .9, 'xXZ'); q.box(PALE2, a0 - .02, a1 + .02, M0, TOP, z1 - 5, z1 + 1, 'xXyYzZ')
        # long sides: glass of the house below, pale bands above, a low pale band over the ground floor
        for x, d, za in ((xo, s, -38.2), (xi, -s, 6)):
            a, c = (x, x + .55 * d) if d > 0 else (x + .55 * d, x); f = ('X' if d > 0 else 'x') + 'yY'; q.box(PALE, a, c, L0, L1, za, z1 - 5, f); q.box(PALE2, a, c, M0, M1, za, z1 - 5, f); q.box(PALE2, a, c, M1 + 1.75, M1 + F, za, z1 - 5, f, [(4, 0, F, 0)]); q.box(PALE2, a, c, H - .1, TOP - 1.2, za, z1 - 5, f); q.lod = 2; q.box(PALE2, a, c, M1, H, za + 7, za + 7.7, ('X' if d > 0 else 'x') + 'zZ', [(4 if d == -s else 6, 0, 0, 6.4)]); q.lod = 0
        # ground floor behind the posts, doors, posts
        q.box(TILE, x0 + W, x1 - W, 0, L0, z1 - .2, z1 + .25, 'Z'); q.cyl(PALE2, 0, 0, 0, L0, .42, seg=8, caps='') if 0 else None
        for i in (2, 4, 6, 8): p = b.at(i, .35, 0); q.cyl(PALE2, p[0], p[2], 0, L0, .42, seg=8, caps=''); q.ring(p[0] - .3, p[2] - .3, p[0] + .3, p[2] + .3, 0, L0)
        q.front('doors', mid - 6.6, mid + 6.6, .12, 2.95, z1 + .34, glow=.9); q.front('ward', x0 + W + .3, mid - 7.4, .9, 2.8, z1 + .32, glow=.8); q.front('ward', mid + 7.4, x1 - W - .3, .9, 2.8, z1 + .32, glow=.8); q.box(CONC, mid - 6.6, mid + 6.6, 0, .12, z1 + .2, z1 + 4.6, 'xXYZ'); q.floor([(mid - 6.6, .12, z1), (mid + 6.6, .12, z1), (mid + 6.6, .12, z1 + 4.6), (mid - 6.6, .12, z1 + 4.6)])
        b.sign('er' if s > 0 else 'opd', 1.07, L0 + .08, L1 - .08, 3, 7, 1.1)
        # stair head and lift room
        q.box(PALE2, mid - 4, mid + 4, H, H + 4.6, -4, 6, 'xXzZ'); q.box(PALE, mid - 4.4, mid + 4.4, H + 4.6, H + 4.95, -4.4, 6.4, 'xXyYzZ'); q.ring(mid - 4, -4, mid + 4, 6, H, H + 4.7); q.floor([(mid - 4.4, H + 4.95, -4.4), (mid + 4.4, H + 4.95, -4.4), (mid + 4.4, H + 4.95, 6.4), (mid - 4.4, H + 4.95, 6.4)]); q.lod = 2; q.box(DARK, mid - 3, mid + 3, H + 2.2, H + 3.6, 5.9, 6.05, 'Z')
    # back of the house: the same bands
    q.lod = 0; q.box(PALE2, -51.4, 51.3, M0, M1, -39.1, -38.3, 'yYz'); q.box(PALE2, -51.4, 51.3, M1 + 1.75, M1 + F, -39.1, -38.3, 'yYz', [(4, 0, F, 0)]); q.box(PALE2, -51.4, 51.3, H - .1, TOP - 1.2, -39.1, -38.3, 'xXyYz'); q.box(BROWN, -8, 8, 0, H + 3, -39.6, -38, 'xXYz')
    # ---- brown towers beside the middle, each with a round strip of blue glass on the wing's side
    for s, xa, xb in ((-1, -19.9, -13.2), (1, 12.4, 19.2)):
        T = H + 4.4; q.lod = 0; q.box(BROWN, xa, xb, 0, T, -8, 5.5, 'xXYzZ'); q.ring(xa, -8, xb, 5.5, H, T); q.ring(xa, 0, xb, 5.5, 0, H); q.floor([(xa, T, -8), (xb, T, -8), (xb, T, 5.5), (xa, T, 5.5)]); xs = xa + 1.9 if s < 0 else xb - 1.9; b = Bow(q, xs - 1.7, xs + 1.7, 5.5, 1.5, 4)
        for k in range(5): b.glass('glass', 0, L1 + 6.3 * k, L1 + 6.3 * (k + 1), 0, 1)
        b.cap(BROWN, .1, L1 + 31.5, 5.4, False); q.lod = 2; xw = xb - 1.5 if s < 0 else xa + .5; q.box(BLUEG, xw, xw + 1, 5.6, 7.3, 5.5, 5.56, 'Z', [(10, 0, F, 0)])
    # ---- the round middle: six floors of glass and pale bands, brown galleries, a pale crown
    b = Bow(q, -11.4, 10.6, 5.2, 8.2, 10); q.lod = 0; b.band(PALE, .45, L0, 6.6, 0)
    for k in range(6): b.glass('glass', 0, 6.6 + F * k, 6.6 + F * k + 1.8, .25 * (k % 4), .25 * (k % 4) + .25)
    b.band(PALE, .45, 8.4, 6.6 + F, 0, [(6, 0, F, 0)]); G = 6.6 + 6 * F  # 25.8
    b.band(BROWN, .3, G + 2.6, G + 3.9, -2.2, [(3, 0, F, 0)]); b.band(BROWN, .3, G - .2, G + .9, -2.2)
    for i in (1, 3, 5, 7, 9): p = b.at(i, -.1, 0); q.box(BROWN, p[0] - .4, p[0] + .4, G, H + .6, p[2] - .4, p[2] + .4, 'xXZ')
    b.band(PALE, .9, H + 1, H + 3.6, 0); b.back(PALE, 0, H + .1, H + 3.6); b.cap(M('roof', '#a8a399', 1, 0, .6), .2, H + .08, 1.5); b.solid(.5, 0, H + 3.6)
    q.front('lobby', -9.4, 8.6, 0, L0, 13.95, glow=1.1) if 0 else b.sign('lobby', .1, 0, L0, 2, 8, 1.1); q.lod = 2; b.band(PALE2, .05, 0, L0)
    # lift room and tanks behind the crown
    q.lod = 0; q.box(BROWN, -9, 8, H, H + 5.2, -24, -10, 'xXzZ'); q.box(PALE, -9.5, 8.5, H + 5.2, H + 5.6, -24.5, -9.5, 'xXyYzZ'); q.ring(-9, -24, 8, -10, H, H + 5.3); q.floor([(-9.5, H + 5.6, -24.5), (8.5, H + 5.6, -24.5), (8.5, H + 5.6, -9.5), (-9.5, H + 5.6, -9.5)]); q.cyl(BLACK, -5, -17, H + 5.6, 2.4, 1.5, 1.3, 10, 't', [(3, 4.6, 0, 0)]); q.lod = 2; q.box(DARK, -8, 7, H + 1.4, H + 3.8, -10.1, -9.9, 'Z')
    # ---- the flat canopy over the drive, from wing to wing
    q.lod = 0; q.box(PALE, -19.7, 19, 4.35, 5.6, 13.9, 47.6, 'xXyYzZ'); q.floor([(-19.7, 5.6, 9), (19, 5.6, 9), (19, 5.6, 47.6), (-19.7, 5.6, 47.6)]); q.wall(-19.7, 47.6, 19, 47.6, 4.35, 5.5); q.cyl(PALE2, -18.6, 17, 0, 4.35, .36, seg=8, caps='', rep=[(6, 7.3, 0, 0), (2, 0, 0, 10)]); q.cyl(PALE2, -18.6, 37, 0, 4.35, .36, seg=8, caps='', rep=[(6, 7.3, 0, 0), (2, 0, 0, 9.7)])
    for i in range(6):
        for z in (17, 27, 37, 46.7): x = -18.6 + 7.3 * i; q.ring(x - .27, z - .27, x + .27, z + .27, 0, 4.35)
    q.front('entry', -7.9, 7.9, 4.45, 5.5, 47.66, glow=1.1); q.lod = 2; q.box(BLACK, -18.6, 18, 4.32, 4.34, 39, 45, 'y'); q.box(PALE2, -19.8, 19.1, 5.6, 5.75, 47.4, 47.7, 'yYzZ')
    q.lod = 1; q.front('nohorn', 24.6, 26, 1.5, 2.9, 50.5, glow=.5); q.rod(STEEL, (25.3, 0, 50.4), (25.3, 2.9, 50.4), .05, 5)
    # ---- the round island before it: black and white kerb, hedge, a fountain of rocks
    cx, cz, n = 4.5, 66, 28; q.lod = 0; P = lambda r, i: (cx + r * math.cos(i / n * 6.28318), cz + r * math.sin(i / n * 6.28318))
    for i in range(n): (a, c), (d, e) = P(8, i), P(8, i + 1); q.quad(BLACK if i % 2 else WHITE, toward([(a, 0, c), (d, 0, e), (d, .24, e), (a, .24, c)], (a - cx, 0, c - cz)))
    q.cyl(M('smooth', '#6b8a44', 1.4, 0, .5), cx, cz, .16, .07, 8, 7.9, n, 't'); q.cyl(CONC, cx, cz, .2, .55, 4.6, 4.6, 18, ''); q.cyl(WATER, cx, cz, .3, .35, 4.5, 4.5, 18, 't'); q.cyl(ROCK, cx, cz, .3, 1.3, 2.1, 1.3, 7, 't'); q.cyl(ROCK, cx + .2, cz, 1.6, 1.0, 1.7, .8, 6, 'tb'); q.cyl(ROCK, cx - .1, cz + .1, 2.6, 1.1, 1.1, .5, 6, 'tb'); q.cyl(ROCK, cx, cz, 3.7, .8, .7, .15, 5, 'b'); q.lod = 2; J = M('smooth', '#dfeef0', .3, 0, 0)
    for i in range(8): a = i / 8 * 6.28318; c, s = math.cos(a), math.sin(a); q.rod(J, (cx + c * .9, 3.4, cz + s * .9), (cx + c * 1.9, 3.1, cz + s * 1.9), .05, 4); q.rod(J, (cx + c * 1.9, 3.1, cz + s * 1.9), (cx + c * 3.2, .7, cz + s * 3.2), .05, 4)
    HEDGE = M('smooth', '#3c5a2a', 1.6, 0, .6); q.lod = 0
    for i in range(0, n, 2): (a, c), (d, e) = P(7.3, i), P(7.3, i + 1.5); (g, h), (k, l) = P(6.5, i), P(6.5, i + 1.5); out = (a - cx, 0, c - cz); q.quad(HEDGE, toward([(a, .2, c), (d, .2, e), (d, .85, e), (a, .85, c)], out)); q.quad(HEDGE, toward([(a, .85, c), (d, .85, e), (k, .85, l), (g, .85, h)], (0, 1, 0))); q.quad(HEDGE, toward([(g, .2, h), (k, .2, l), (k, .85, l), (g, .85, h)], (-out[0], 0, -out[2])))
    for a0, a1, r in ((-7.4, 7.4, 3.1), (-5.7, 5.7, 5.6)): q.floor([(cx + a0, .2, cz - r), (cx + a1, .2, cz - r), (cx + a1, .2, cz + r), (cx + a0, .2, cz + r)])
    # queue rails before the tickets, a stretcher by the door of the emergency
    q.lod = 3; q.rod(STEEL, (-46, .9, 40.8), (-41.5, .9, 40.8), .03, 5, [(3, 0, 0, 1.1)]); q.rod(STEEL, (-46, 0, 40.8), (-46, .9, 40.8), .03, 5, [(4, 1.5, 0, 0), (3, 0, 0, 1.1)])
    q.lod = 1; q.box(STEEL, 41.6, 43.5, .62, .68, 39.6, 40.25, 'xXyYzZ'); q.box(WHITE, 41.65, 43.45, .68, .8, 39.63, 40.22, 'xXYzZ'); q.lod = 3; q.rod(STEEL, (41.7, .1, 39.7), (41.7, .62, 39.7), .025, 4, [(2, 1.7, 0, 0), (2, 0, 0, .5)]); q.cyl(BLACK, 41.7, 39.7, 0, .12, .07, seg=6, rep=[(2, 1.7, 0, 0), (2, 0, 0, .5)])

def gate():
    """Origin (4247,-1122), the road is at +z. Arch with the name, guard hut, a row of medicine shops to the east."""
    q = Site('hgate'); q.box(CREAM, -7.6, -6.2, 0, 7.6, -.7, .7, 'xXYzZ', [(2, 13.8, 0, 0)]); q.box(BRICK, -7.7, -6.1, 0, 1.1, -.8, .8, 'xXYzZ', [(2, 13.8, 0, 0)]); q.box(WHITE, -7.9, 7.9, 5.6, 7.9, -.5, .5, 'xXyYzZ'); q.box(GREEN, -8.1, 8.1, 7.9, 8.15, -.75, .75, 'xXyYzZ'); q.front('gate', -7.7, 7.7, 5.7, 7.8, .54, glow=1.1); q.back('gate', -7.7, 7.7, 5.7, 7.8, -.54, glow=1.1)
    q.lod = 2; q.box(DARK, -6.15, -6.07, .1, 2.3, -5.4, -.8, 'xXY', [(2, 12.2, 0, 0)]); q.lod = 1; q.box(STEEL, -6.22, -6.0, .3, .38, -5.4, -.8, 'xXyY', [(2, 12.22, 0, 0), (4, 0, .62, 0)])
    q.lod = 0; q.box(CREAM, 7.9, 10.3, 0, 2.7, -4.6, -2, 'xXzZ'); q.box(GREEN, 7.6, 10.6, 2.7, 2.9, -4.9, -1.7, 'xXyYzZ'); q.lod = 2; q.box(GLASS, 8.3, 9.9, 1.1, 2.1, -2.02, -1.96, 'Z'); q.box(GLASS, 7.84, 7.9, 1.1, 2.1, -4.2, -2.4, 'x')
    q.lod = 0; n = 5; w = 4.5; X = 11.6; L = n * w  # medicine shops, open to the road; the wall behind keeps them apart from the lake ground
    q.box(CREAM, X, X + L, 0, 3.7, -9.5, -9.3, 'zZ'); q.box(CREAM, X - .1, X + .1, 0, 3.7, -9.4, -4, 'xXZ', [(n + 1, w, 0, 0)]); q.box(CONC, X - .4, X + L + .4, 3.55, 3.8, -9.7, -2.6, 'xXyYzZ'); q.box(CONC, X - .3, X + L + .3, 0, .22, -9.4, -2.9, 'xXYZ')
    for i in range(n): q.front('meds', X + i * w + .1, X + (i + 1) * w - .1, .22, 3.5, -7.9, glow=1.1, uv=((i % 2) * .5, 0, (i % 2) * .5 + .5, 1)); q.front('ph%d' % (i + 1), X + i * w + .08, X + (i + 1) * w - .08, 3.3, 4.55, -2.5, glow=1); q.box(DARK, X + i * w + .06, X + (i + 1) * w - .06, 3.28, 4.57, -2.75, -2.52, 'xXyYz')
    q.lod = 2; q.box(GLASS, X + .4, X + 3.0, .22, 1.1, -4.4, -3.8, 'xXYZ', [(n, w, 0, 0)]); q.box(WHITE, X + .4, X + 3.0, 1.1, 1.16, -4.45, -3.75, 'xXyYZ', [(n, w, 0, 0)])
    q.lod = 1; q.box(RED, X + 3.4, X + 3.9, .22, .72, -3.6, -3.1, 'xXYzZ', [(n, w, 0, 0)]); q.box(WHITE, X + .5, X + 2.8, 1.16, 1.42, -4.3, -4.0, 'xXYZ', [(n, w, 0, 0)])
    q.lod = 0; q.front('warn', -13.6, -9, .5, 2.9, .5, glow=.6); q.lod = 2; q.box(STEEL, -13.7, -8.9, .4, 3.0, .34, .46, 'xXYz'); q.rod(STEEL, (-13.4, 0, .4), (-13.4, .6, .4), .06, 5, [(2, 4.2, 0, 0)])

GLAMP = ((4056.5, -1070), (4066, -1070), (4020, -1057.5), (4040, -1056), (4095, -1055.5), (4000, -1036), (4030, -1030.6), (4098, -1041), (4120, -990), (4092, -963.5), (4064, -963.5), (4038, -987), (4020.5, -1006))  # garden lamps of the hotel, world metres; lights of the same places in bishwa_places.js
def hotel():
    """Origin (4081,-1010); the road is at -z. An eight-sided middle with a red roof in two steps, two long wings with red hipped roofs, cream walls with single deep windows, a dark red end wall with a golden half column."""
    q = Site('hotel'); H = 7 * F; W = [(4027.2, -1005.4), (4054.0, -998.3), (4062.3, -983.2), (4079.0, -978.0), (4095.5, -986.5), (4100.5, -1000.0), (4140.5, -1020.5), (4138.2, -1024.5), (4141.3, -1035.9), (4131.4, -1039.2), (4092.6, -1020.5), (4075.3, -1026.4), (4058.9, -1017.9), (4033.6, -1025.3), (4021.8, -1019.5)]; r = Round(q, [(x - 4081, z + 1010) for x, z in W]); FR = range(8, 14)
    # deep grid of cream: bands at the floors, piers between the windows; the glass is that of the house behind
    q.lod = 0; r.band(CREAMH, .35, 2 * F - .55, 2 * F + .85, rep=[(5, 0, F, 0)]); r.band(CREAMH, .5, F - .45, F + .85); r.band(CREAMH, .5, H - .6, H + .5)
    for i in range(r.n):
        l = r.len(i); m = max(1, round(l / 4.1))
        if i == 7: continue
        for k in range(m + 1): s = min(max(k * l / m, .55), l - .55); r.pier(CREAMH, i, s, 1.5 if 0 < k < m else 1.1, .45, F, H)
    r.ring(CREAMH, .3, 0, .3, F - .4, FR); q.lod = 2; r.ring(BRICK, .36, 0, .36, .8, FR); q.lod = 0
    for i in FR:  # tall windows of the halls on the front
        l = r.len(i); m = int(l // 5)
        for k in range(m): r.sign('hall', i, (k + .16) * l / m, (k + .84) * l / m, .36, .7, 2.7, glow=1.1)
    # end wall of the west wing: dark red with a half column of gold
    l = r.len(7); r.pier(MAROON, 7, l / 2, l - 1, .5, 0, H - .6); a, b = r.spot(7, l / 2, .4), r.N[7]; q.cyl(GOLD, a[0], a[2], 0, H - .6, 1.7, seg=12, caps=''); q.wall(*[r.spot(7, l / 2 + t, 1.6)[k] for t in (-1.6, 1.6) for k in (0, 2)], 0, H)
    # ---- roofs: tiles, eaves 1.3 m out
    def roof(P): P = toward(P, (0, 1, 0)); q.quad(TILER, P); q.floor(P)
    E = lambda i, y=H + .45: (lambda p: (p[0], y, p[1]))(r.off(i, 1.3)); r.ring(WHITE, .3, H + .3, 1.3, H + .3, look=(0, -1, 0)); r.ring(TILER, 1.3, H + .3, 1.3, H + .47)
    A, B, C, D = (-21, H + 7, 2.8), (-44.5, H + 7, -3.6), (13, H + 7, -.5), (45.5, H + 7, -16.6)
    for P in ([E(0), E(1), A, B], [E(12), E(13), B, A], [E(13), E(14), B], [E(14), E(0), B], [E(5), E(6), D, C], [E(6), E(7), D], [E(7), E(8), D], [E(8), E(9), D], [E(9), E(10), C, D]): roof(P)
    O = [1, 2, 3, 4, 5, 10, 11, 12]; cx, cz = -3.4, 8.2; ph = [math.atan2(r.R[i][1] - cz, r.R[i][0] - cx) for i in O]; P = lambda k, d, y: (cx + d * math.cos(ph[k % 8]), y, cz + d * math.sin(ph[k % 8])); h1 = H + 1.6
    for k in range(8):
        o = (math.cos((ph[k])) + math.cos(ph[(k + 1) % 8]), .01, math.sin(ph[k]) + math.sin(ph[(k + 1) % 8])); q.quad(CREAMH, toward([P(k, 25, H - .6), P(k + 1, 25, H - .6), P(k + 1, 25, h1), P(k, 25, h1)], o)); q.quad(WHITE, toward([P(k, 25, h1 - .1), P(k + 1, 25, h1 - .1), P(k + 1, 26.6, h1 - .1), P(k, 26.6, h1 - .1)], (0, -1, 0))); q.quad(TILER, toward([P(k, 26.6, h1 - .1), P(k + 1, 26.6, h1 - .1), P(k + 1, 26.6, h1 + .1), P(k, 26.6, h1 + .1)], o))
        roof([P(k, 26.6, h1 + .1), P(k + 1, 26.6, h1 + .1), P(k + 1, 9.6, h1 + 9), P(k, 9.6, h1 + 9)]); q.quad(CREAMH, toward([P(k, 9.6, h1 + 8.8), P(k + 1, 9.6, h1 + 8.8), P(k + 1, 9.6, h1 + 10.6), P(k, 9.6, h1 + 10.6)], o)); q.wall(P(k, 9.6, 0)[0], P(k, 9.6, 0)[2], P(k + 1, 9.6, 0)[0], P(k + 1, 9.6, 0)[2], h1 + 8.9, h1 + 10.2); q.quad(WHITE, toward([P(k, 9.6, h1 + 10.5), P(k + 1, 9.6, h1 + 10.5), P(k + 1, 11.6, h1 + 10.5), P(k, 11.6, h1 + 10.5)], (0, -1, 0))); roof([P(k, 11.6, h1 + 10.55), P(k + 1, 11.6, h1 + 10.55), (cx, h1 + 16.4, cz)])
        q.lod = 2; q.quad(DARK, toward([P(k, 9.64, h1 + 9.3), P(k + 1, 9.64, h1 + 9.3), P(k + 1, 9.64, h1 + 10.1), P(k, 9.64, h1 + 10.1)], o)); q.lod = 0
    # porch over the drive: pale, flat, on thick posts
    q.box(CREAMH, -17, 5.6, 4.9, 6.1, -22.4, -10.5, 'xXyYzZ'); q.box(WHITE, -17.3, 5.9, 6.1, 6.3, -22.7, -10.2, 'xXyYzZ'); q.back('hotel', -10.4, -1, 4.95, 6.05, -22.46, glow=1.3)
    for x, z in ((-16, -20.7), (-9.2, -20.7), (-2.4, -20.9), (4.7, -21.9)): q.lod = 0; q.box(CREAMH, x - .5, x + .5, 0, 4.9, z - .5, z + .5, 'xXzZ'); q.lod = 2; q.box(BRICK, x - .56, x + .56, 0, .7, z - .56, z + .56, 'xXzZY')
    q.lod = 0; r.sign('lobby', 10, r.len(10) * .5, r.len(10) * .97, .6, .1, 4.8, glow=1.2); r.sign('lobby', 11, r.len(11) * .03, r.len(11) * .5, .6, .1, 4.8, glow=1.2)
    # the round pond in the turning circle, jets
    q.lod = 0; cx, cz = -15.6, -34.4; q.cyl(CONC, cx, cz, 0, .55, 6.4, 6.4, 20, 't'); q.cyl(WATER, cx, cz, .3, .28, 5.9, 5.9, 20, 't'); q.cyl(CONC, cx, cz, .3, 1.4, .9, .5, 10, ''); q.cyl(CONC, cx, cz, 1.7, .3, .5, 2.2, 14, 't'); q.cyl(WATER, cx, cz, 1.8, .22, 2.0, 2.0, 14, 't'); q.lod = 2
    for i in range(8): a = i / 8 * 6.28318; c, s = math.cos(a), math.sin(a); q.rod(M('smooth', '#dfeef0', .3, 0, 0), (cx + c * 1.7, 2, cz + s * 1.7), (cx + c * 2.6, 2.9, cz + s * 2.6), .05, 4); q.rod(M('smooth', '#dfeef0', .3, 0, 0), (cx + c * 2.6, 2.9, cz + s * 2.6), (cx + c * 4.2, .6, cz + s * 4.2), .06, 4)
    q.rod(M('smooth', '#dfeef0', .3, 0, 0), (cx, 2, cz), (cx, 4.6, cz), .1, 5)
    # clipped hedges along the drive and between the parking rows
    HEDGE = M('smooth', '#3c5a2a', 1.6, 0, .6); q.lod = 0
    for x0, x1, z0, z1 in ((-52, -28, -47, -45.6), (-52, -28, -61, -59.6), (-52, -28, -75, -73.6), (6, 30, -47, -45.6), (6, 30, -61, -59.6), (6, 30, -75, -73.6)): q.box(HEDGE, x0, x1, 0, .7, z0, z1, 'xXYzZ'); q.ring(x0, z0, x1, z1, 0, .7)
    # wall round the plot: cream with a brick foot and a pale coping; openings with posts at the side drive and the service drive, the way in from the road between two big posts
    def fence(P, h=2.2):
        for (a, b), (c, e) in zip(P, P[1:]):
            l = math.dist((a, b), (c, e)); nx, nz = (e - b) / l * .14, -(c - a) / l * .14; q.lod = 0
            for s in (1, -1):
                f = lambda x, z, y, k=1: (x + nx * s * k, y, z + nz * s * k); q.quad(CREAMH, toward([f(a, b, .5), f(c, e, .5), f(c, e, h), f(a, b, h)], (nx * s, 0, nz * s))); q.quad(BRICK, toward([f(a, b, 0, 1.3), f(c, e, 0, 1.3), f(c, e, .5, 1.3), f(a, b, .5, 1.3)], (nx * s, 0, nz * s)))
            q.quad(WHITE, toward([(a + nx, h, b + nz), (c + nx, h, e + nz), (c - nx, h, e - nz), (a - nx, h, b - nz)], (0, 1, 0))); q.wall(a, b, c, e, 0, h)
    def post(x, z, h=2.9, w=.45): q.lod = 0; q.box(CREAMH, x - w, x + w, 0, h, z - w, z + w, 'xXzZ'); q.box(TILER, x - w - .12, x + w + .12, h, h + .22, z - w - .12, z + w + .12, 'xXyYzZ'); q.ring(x - w, z - w, x + w, z + w, 0, h)
    G = lambda x, z: (x - 4081, z + 1010); fence([G(4109.5, -1092.4), G(4123.6, -1063.8)]); fence([G(4127.4, -1055.6), G(4133.4, -1040)]); fence([G(4140.6, -1020.2), G(4144.4, -1016)]); fence([G(4149, -1008.6), G(4143, -984), G(4108, -960), G(4101.4, -937.6), G(4031, -935)])
    for x, z in ((4123.6, -1063.8), (4127.4, -1055.6), (4144.4, -1016), (4149, -1008.6)): post(*G(x, z))
    for x in (4056.6, 4065.5): post(*G(x, -1096.2), 4.2, .7)
    # round beds of flowers in the lawns, garden lamps along the drives
    for x, z in ((4035, -1071.5), (4090, -1068), (4079, -942)):
        x, z = G(x, z); q.lod = 0; q.cyl(HEDGE, x, z, 0, .35, 3.0, 2.8, 12, 't'); q.lod = 2; q.cyl(M('smooth', '#b8385e', 1.3, 0, .3), x, z, .35, .16, 2.3, 2.1, 12, 't'); q.cyl(YEL, x, z, .5, .2, 1.1, .9, 8, 't')
    for x, z in GLAMP: x, z = G(x, z); q.lod = 2; q.cyl(DARK, x, z, 0, 3.2, .06, .05, 5, ''); q.cyl(WHITE, x, z, 3.2, .36, .2, .2, 6, 't')
    # name stone at the way in from the road
    q.lod = 0; q.box(CREAMH, -13.8, -4.6, 0, 4.0, -82.4, -81.6, 'xXYzZ'); q.box(TILER, -14.1, -4.3, 4.0, 4.25, -82.7, -81.3, 'xXyYzZ'); q.back('hotel', -13.5, -4.9, 2.6, 3.6, -82.45, glow=1.1)

def station():
    """Origin: a point of the northern track (4255.4,-969.2), x along the rails to the north-east, +z over the rails, the house at z -11 and further."""
    # west of x 0 the track bends towards the house: that half of the platform ('stnw') has the same origin, but is turned along the track (bishwa_places.js), so the edge stays 2.3 m from its middle
    e = Site('stn'); w9 = Site('stnw'); PAV = M('paving', '#c9beb0', 1, 0, .5)
    for q, x0, x1, ends in ((e, 0, 148, 'XZ'), (w9, -100, 0, 'xZ')): q.box(CONC, x0, x1, 0, .78, -10.2, -2.3, ends); q.box(PAV, x0, x1, .7, .8, -10.2, -2.4, 'Y'); q.box(YEL, x0, x1, .8, .815, -3.3, -3.0, 'Y'); q.box(WHITE, x0, x1, .8, .81, -2.7, -2.4, 'Y')
    w9.quad(CONC, [(-106, 0, -2.4), (-100, .8, -2.4), (-100, .8, -10.2), (-106, 0, -10.2)]); e.quad(CONC, [(148, .8, -2.4), (154, 0, -2.4), (154, 0, -10.2), (148, .8, -10.2)])
    for q, x in ((w9, -17), (e, 49)):  # three steps at the back, beside the house
        for i in range(3): q.box(CONC, x, x + 4, 0, .2 * (i + 1), -11.8 + .5 * i, -11.3 + .5 * i if i < 2 else -10.2, 'xXYz')
    for q, x0, x1 in ((w9, -66, -18), (e, -10, 46), (e, 56, 104)):  # sheds: tin roofs turned up at both edges, on a middle row of posts
        q.lod = 0; a = 5.0; q.quad(TIN, [(x0, a + .55, -1.9), (x1, a + .55, -1.9), (x1, a, -6.4), (x0, a, -6.4)], two=True); q.quad(TIN, [(x0, a, -6.4), (x1, a, -6.4), (x1, a + .55, -10.3), (x0, a + .55, -10.3)], two=True); q.box(BLUE, x0, x1, a + .3, a + .62, -1.92, -1.84, 'yYzZ'); m = int((x1 - x0) // 8); q.box(STEEL, x0 + 1.5, x0 + 1.72, .8, a, -6.52, -6.28, 'xXzZ', [(m, (x1 - x0 - 3.2) / (m - 1), 0, 0)])
        q.lod = 2; w = (x1 - x0 - 3.2) / (m - 1); q.rod(STEEL, (x0 + 1.6, 3.6, -6.4), (x0 + 1.6, a + .3, -3.2), .05, 4, [(m, w, 0, 0)]); q.rod(STEEL, (x0 + 1.6, 3.6, -6.4), (x0 + 1.6, a + .3, -9.6), .05, 4, [(m, w, 0, 0)]); q.lod = 1; k = max(2, m // 2); q.box(WOOD, x0 + 3, x0 + 5.2, 1.2, 1.26, -6.9, -5.9, 'xXyYzZ', [(k, 2 * w, 0, 0)]); q.box(STEEL, x0 + 3.2, x0 + 3.3, .8, 1.2, -6.8, -6.0, 'xXzZ', [(2, 1.7, 0, 0), (k, 2 * w, 0, 0)])
    w9.lod = e.lod = 0
    for q, x in ((w9, -84), (e, 128)): q.box(YEL, x - 2.6, x + 2.6, 2.3, 3.7, -8.2, -8.05, 'xXyYzZ'); q.front('stn', x - 2.5, x + 2.5, 2.35, 3.65, -8.0, glow=.5); q.rod(STEEL, (x - 2.2, .8, -8.12), (x - 2.2, 2.4, -8.12), .07, 5, [(2, 4.4, 0, 0)])
    # the house: one storey, cream with a maroon foot; over the hall a small upper storey under a wide flat roof
    r = Round(q, [(-10.3, -17.9), (5.8, -18.5), (6.0, -24.0), (13.9, -24.4), (13.6, -34.8), (24.2, -34.5), (24.5, -25.3), (36.1, -24.7), (37.0, -18.4), (45.5, -17.5), (45.0, -10.5), (-9.4, -11.3)]); r.ring(MAROON, .06, 0, .06, 1.75); r.band(CREAMH, .55, 3.0, 3.35)
    q.box(CREAMH, 7, 31, 3.2, 7.1, -18.2, -11.6, 'xXzZ'); q.ring(7, -18.2, 31, -11.6, 3.2, 7.1); q.box(CREAMH, 5.2, 32.8, 7.1, 7.55, -20.4, -9.4, 'xXyYzZ'); q.floor([(5.2, 7.55, -20.4), (32.8, 7.55, -20.4), (32.8, 7.55, -9.4), (5.2, 7.55, -9.4)]); q.front('hall', 8, 30, 4.4, 6.5, -11.55, glow=.8, uv=(.2, .3, .8, .9)); q.back('hall', 8, 30, 4.4, 6.5, -18.25, glow=.8, uv=(.2, .3, .8, .9)); q.lod = 2; q.box(CREAMH, 8, 8.5, 4.3, 6.6, -18.4, -11.4, 'xXzZ', [(8, 3.07, 0, 0)]); q.lod = 0
    q.box(WHITE, 5, 33, 7.55, 9.45, -9.75, -9.5, 'xXyYzZ'); q.front('stnb', 5.2, 32.8, 7.62, 9.4, -9.45, glow=1.1); q.box(WHITE, 11.4, 26.2, 4.3, 5.9, -34.95, -34.65, 'xXyYzZ'); q.back('stnb', 11.6, 26, 4.4, 5.8, -35.0, glow=1.1)
    q.box(CREAMH, 9.6, 28, 3.7, 4.2, -40.4, -34.2, 'xXyYzZ'); q.floor([(9.6, 4.2, -40.4), (28, 4.2, -40.4), (28, 4.2, -34.2), (9.6, 4.2, -34.2)]); q.cyl(CREAMH, 11.6, -38.9, 0, 3.7, .3, seg=8, caps='', rep=[(4, 4.8, 0, 0)]); q.back('ticket', 13.9, 23.9, .15, 3.0, -35, glow=1); q.lod = 2; q.cyl(MAROON, 11.6, -38.9, 0, 1.2, .33, seg=8, caps='', rep=[(4, 4.8, 0, 0)]); q.box(CONC, 10.6, 27, 0, .15, -39.6, -34.6, 'xXYz')
    q.lod = 0; q.front('ticket', 8, 18, .85, 2.95, -10.35, glow=1); q.front('ticket', 21, 31, .85, 2.95, -10.35, glow=1)

def barriers():
    """NOT built (not in the list below): planks between the rails and two open arms for the same frame as crossing(); for whoever makes the railway. Things to bump into: posts (4.3,-8.6) (-4.3,8.2) r .4 h 1.2, (-5,-8.6) (5,8.2) r .1 h 3."""
    q = Site('rbar'); PLK = M('planks', '#7a6a58', 1, 0, .7); STR = M('asphalt', '#8a8580', 1, 0, .5)
    for t in (-3.6, 2.9): q.box(PLK, -3.4, 3.4, .02, .23, t - .42, t + .42, 'xXYzZ'); q.box(PLK, -3.4, 3.4, .02, .23, t - 1.35, t - .6, 'xXYzZ'); q.box(PLK, -3.4, 3.4, .02, .23, t + .6, t + 1.35, 'xXYzZ')
    for z0, z1, y0, y1 in ((-7, -4.95, 0, .22), (4.25, 6.3, .22, 0)): q.quad(STR, [(-3.4, y0 + .01, z0), (-3.4, y1 + .01, z1), (3.4, y1 + .01, z1), (3.4, y0 + .01, z0)])
    q.quad(STR, [(-3.4, .22, -2.25), (-3.4, .22, 1.55), (3.4, .22, 1.55), (3.4, .22, -2.25)])
    for z, s in ((-8.6, 1), (8.2, -1)):  # arms stand open
        x = 4.3 * s; q.lod = 0; q.box(DARK, x - .3, x + .3, 0, 1.15, z - .3, z + .3, 'xXYzZ'); d = (-s * math.cos(1.2), math.sin(1.2)); q.lod = 0
        for i in range(7): a = (x + d[0] * i, 1.05 + d[1] * i, z); b = (x + d[0] * (i + 1), 1.05 + d[1] * (i + 1), z); q.rod(RED if i % 2 else WHITE, a, b, .075, 5)
        q.lod = 2; q.box(CONC, x + s * .25 - .25, x + s * .25 + .25, .7, 1.3, z - .5, z + .5, 'xXyYzZ'); X = -5 * s; q.rod(WHITE, (X, 0, z), (X, 3.3, z), .06, 5); q.rod(RED, (X - .75, 2.35, z + .09 * -s), (X + .75, 3.25, z + .09 * -s), .09, 4); q.rod(RED, (X - .75, 3.25, z + .09 * -s), (X + .75, 2.35, z + .09 * -s), .09, 4); q.box(BLACK, X - .5, X + .5, 1.65, 2.0, z - .08, z + .08, 'xXyYzZ')

def crossing():
    """Origin between the two tracks (5137,-1597), x along the rails, +z towards Kuril: the paths up to the line, the gatekeeper's hut; a small mosque in the plot behind. The line itself stays free (barriers() below)."""
    q = Site('rgate'); STR = M('asphalt', '#8a8580', 1, 0, .5)
    q.quad(STR, [(-3.2, .04, -17), (-3.2, .04, -7), (3.2, .04, -7), (3.2, .04, -17)]); q.quad(STR, [(-3.2, .04, 6.3), (-3.2, .04, 17), (3.2, .04, 17), (3.2, .04, 6.3)])
    q.lod = 0; q.box(CREAM, 6.6, 9.8, 0, 2.7, 7.6, 10.8, 'xXzZ'); q.box(ROOFR, 6.2, 10.2, 2.7, 2.95, 7.2, 11.2, 'xXyYzZ'); q.box(GREEN, 6.56, 9.84, 0, .9, 7.56, 10.84, 'xXzZ'); q.lod = 2; q.box(GLASS, 6.5, 6.58, 1.2, 2.1, 8.2, 10.2, 'x'); q.box(GLASS, 7.1, 9.3, 1.2, 2.1, 7.5, 7.58, 'z'); q.back('rail', 6.4, 10.0, 2.98, 4.0, 7.5, glow=.6); q.box(WHITE, 6.4, 10, 2.96, 4.02, 7.54, 7.64, 'xXYZ')
    # mosque: white and green, one storey and a half, a dome, one slim tower. Its own axes = the plot's = the rails'.
    q.lod = 0; X, Z = 9.5, 17.8; W2, D2 = 5.4, 4.2; q.box(WHITE, X - W2, X + W2, 0, 5.2, Z - D2, Z + D2, 'xXzZY'); q.box(GREEN, X - W2 - .2, X + W2 + .2, 5.2, 5.5, Z - D2 - .2, Z + D2 + .2, 'xXyYzZ'); q.box(WHITE, X - W2, X - W2 + .5, 5.5, 6.3, Z - D2, Z - D2 + .5, 'xXzZY', [(2, 2 * W2 - .5, 0, 0), (2, 0, 0, 2 * D2 - .5)])
    q.floor([(X - W2, 5.5, Z - D2), (X + W2, 5.5, Z - D2), (X + W2, 5.5, Z + D2), (X - W2, 5.5, Z + D2)])
    P = [(2.5, 0), (2.6, .5), (2.35, 1.3), (1.7, 2.1), (.8, 2.7), (.05, 3.1)]
    for (a, y0), (b, y1) in zip(P, P[1:]): q.cyl(GREEN, X, Z, 5.5 + y0, y1 - y0, a, b, 12, '')
    q.cyl(YEL, X, Z, 8.5, 1.0, .07, .02, 5, ''); q.cyl(WHITE, X - W2 + .2, Z - D2 + .2, 0, 11.2, .75, .62, 8, ''); q.cyl(GREEN, X - W2 + .2, Z - D2 + .2, 11.2, .3, 1.05, 1.05, 8, 'tb'); q.cyl(WHITE, X - W2 + .2, Z - D2 + .2, 11.5, 1.4, .5, .5, 8, ''); q.cyl(GREEN, X - W2 + .2, Z - D2 + .2, 12.9, 1.3, .7, .02, 8, 'b')
    q.back('mosq', X - 3.4, X + 3.4, 3.7, 4.9, Z - D2 - .05, glow=.7); q.lod = 2
    for i in (-1, 0, 1): q.box(M('smooth', '#17352a', .5, .1, .1), X + i * 3 - .85, X + i * 3 + .85, .15 if not i else 1.0, 3.1, Z - D2 - .04, Z - D2, 'z'); q.box(GREEN, X + i * 3 - 1.05, X + i * 3 + 1.05, 3.1, 3.3, Z - D2 - .25, Z - D2, 'xXyYz')
    for s in (-1, 1): q.box(M('smooth', '#17352a', .5, .1, .1), X + s * (W2 + .03) - .02, X + s * (W2 + .03) + .02, 1, 3.1, Z - 2.6, Z - 1, 'xX', [(2, 0, 0, 3.4)])

def shelter():
    """Bus shelter with a screen: origin on the kerb side of the footpath, the road is at +z. 7.4 x 1.9 m."""
    q = Site('shel'); q.box(M('smooth', '#5a6468', .6, .5, .2), -3.6, -3.48, 0, 2.75, -1.6, -1.48, 'xXzZ', [(4, 2.36, 0, 0)]); seg = 5; P = [(-1.75, 2.55), (-1.3, 2.75), (-.6, 2.88), (.1, 2.9), (.7, 2.8)]
    for (a, y0), (b, y1) in zip(P, P[1:]): q.quad(BLUE, [(-3.9, y0, a), (-3.9, y1, b), (3.9, y1, b), (3.9, y0, a)], two=True)
    q.floor([(-3.9, 2.88, -1.75), (3.9, 2.88, -1.75), (3.9, 2.88, .7), (-3.9, 2.88, .7)])
    q.box(WHITE, -3.95, 3.95, 2.72, 2.95, .62, .74, 'xXyYzZ'); q.lod = 2; q.box(M('smooth', '#9fc0c8', .2, .2, .05), -3.5, 1.1, .5, 2.2, -1.58, -1.52, 'zZ'); q.box(STEEL, -3.2, .9, .45, .52, -1.35, -.85, 'xXyYzZ'); q.lod = 1; q.box(STEEL, -2.9, -2.82, 0, .45, -1.2, -1.0, 'xXzZ', [(3, 1.7, 0, 0)])
    q.lod = 0; q.box(DARK, 1.45, 3.55, .35, 2.5, -1.62, -1.42, 'xXyYzZ'); q.front('ad1', 1.55, 3.45, .45, 2.4, -1.4, glow=2.0); q.back('ad2', 1.55, 3.45, .45, 2.4, -1.64, glow=2.0); q.front('stop', -3.8, .6, 2.98, 3.5, .7, glow=1.1); q.box(BLUE, -3.86, .66, 2.95, 3.53, .6, .68, 'xXYz')
def led():
    """LED wall on two legs, 10 x 5.6 m, the lower edge 6.5 m up; looks to +z and to -z."""
    q = Site('led'); q.cyl(STEEL, -3, 0, 0, 6.5, .32, seg=8, caps='', rep=[(2, 6, 0, 0)]); q.box(DARK, -5.2, 5.2, 6.5, 12.3, -.55, .55, 'xXyYzZ'); q.front('ad3', -5, 5, 6.7, 12.1, .6, glow=2.2); q.back('ad4', -5, 5, 6.7, 12.1, -.6, glow=2.2); q.lod = 2; q.box(CONC, -3.6, -2.4, 0, .6, -.6, .6, 'xXYzZ', [(2, 6, 0, 0)]); q.box(STEEL, -5, 5, 6.1, 6.2, .55, 1.3, 'xXyYzZ')
def grave():
    """Gate of the graveyard: white, plain, a pointed arch; the road is at +z."""
    q = Site('grave'); q.box(WHITE, -5.2, -3.4, 0, 6, -.9, .9, 'xXzZY', [(2, 8.6, 0, 0)]); q.box(WHITE, -5.5, 5.5, 6, 7.4, -1, 1, 'xXyYzZ'); q.box(GREEN, -5.7, 5.7, 7.4, 7.65, -1.2, 1.2, 'xXyYzZ'); q.front('grave', -4.6, 4.6, 6.1, 7.3, 1.04, glow=.6); n = 5
    for s in (-1, 1):
        for i in range(n): a, b = i / n, (i + 1) / n; f = lambda t: (s * 3.4 * (1 - t), 4 + 1.9 * math.sin(t * math.pi / 2)); (x0, y0), (x1, y1) = f(a), f(b); P = [(x0, y0, .85), (x1, y1, .85), (x1, 6, .85), (x0, 6, .85)]; q.quad(WHITE, P if s < 0 else P[::-1]); P = [(x, y, -.85) for x, y, z in P]; q.quad(WHITE, P[::-1] if s < 0 else P); q.quad(WHITE, [(x0, y0, -.85), (x1, y1, -.85), (x1, y1, .85), (x0, y0, .85)], two=True)
    q.lod = 2; q.cyl(GREEN, -4.3, 0, 7.65, 1.2, .75, .05, 8, '', [(2, 8.6, 0, 0)]); q.box(DARK, -3.4, -3.3, .1, 2.6, -3.9, -.9, 'xX', [(2, 6.7, 0, 0)])
def banani():
    """Sign and canopy of the small station house at (3278,1230); x along its eastern wall, +z to the road."""
    q = Site('bst'); r = Round(q, [(-11.1, -.1), (-11.8, -7.0), (8.5, -8.0), (11.1, -.1)]); BR = M('brick', '#a8523c', 1, 0, .4); r.ring(BR, .08, 0, .08, 4.1); r.band(WHITE, 1.6, 4.05, 4.5); o = [r.off(i, 1.6) for i in range(4)]; P = toward([(x, 4.5, z) for x, z in o], (0, 1, 0)); q.quad(WHITE, P); q.floor(P); q.box(WHITE, -9, 9, 4.5, 6.3, .4, .7, 'xXyYzZ'); q.front('bst', -8.8, 8.8, 4.6, 6.2, .74, glow=1.1)
    q.box(WHITE, -8, 8, 4.05, 4.5, 1.5, 3.6, 'xXyYZ'); q.box(MAROON, -8.05, 8.05, 4.1, 4.45, 3.55, 3.7, 'xXyYzZ'); q.floor([(-8, 4.5, 1.4), (8, 4.5, 1.4), (8, 4.5, 3.6), (-8, 4.5, 3.6)]); q.cyl(WHITE, -7.4, 2.8, 0, 4.05, .16, seg=7, caps='', rep=[(4, 4.93, 0, 0)]); q.front('ticket', -6, 6, .15, 3.2, .12, glow=1)
    for i in range(4): q.ring(-7.4 + 4.93 * i - .12, 2.68, -7.4 + 4.93 * i + .12, 2.92, 0, 4)
    for i in (0, 2): r.sign('ward', i, 1.2, r.len(i) - 1.2, .12, 1, 2.8, glow=.7)

if __name__ == '__main__' or True:
    old = bpy.context.window.scene; Site.n = 0; wipe()
    for f in (hospital, gate, hotel, station, crossing, shelter, led, grave, banani): f()
    scene().view_layers[0].update(); export(OUT); assert bpy.context.window.scene == old
