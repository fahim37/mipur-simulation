"""The iconic buildings of Sony circle and Mirpur 1, modelled as shells round the houses of the map (wall face = d 0, floors 3.2 m). Run inside Blender: exec with KIT = folder of this file. Own proportions from looking, invented names."""
import sys, importlib, random as R
sys.path.insert(0, KIT) if KIT not in sys.path else None
import icons_kit; importlib.reload(icons_kit); from icons_kit import *
BLACK, DARK, BROWN, STEEL = M('smooth', '#1d1d1f', .7, .1, .12), M('smooth', '#2a2c2f', .8, 0, .25), M('metal', '#6a4630', .75, .1, .2), M('metal', '#8b9094', .5, .6, .25, 1)
GREY, PALE, WHITE, RED = M('smooth', '#8f9291', .9, 0, .35), M('plaster', '#d2cfc7', 1, 0, .3), M('smooth', '#e4e5e1', .8, 0, .3), M('smooth', '#b3161d', .45, .1, .12)
RIB, GOLD, ORANGE, CONC = M('rib', '#9a9ea1', .6, .5, .25), M('metal', '#c99a3e', .35, .7, .1), M('smooth', '#e06a18', .5, .1, .12), M('smooth', '#a3a29b', 1, 0, .6)
FINE = lambda q: setattr(q, 'hi', True)
BASE = lambda q: setattr(q, 'hi', False)
def slats(q, f, s0, s1, y0, y1, d, back, mat, step=.34, w=.14, dep=.18):
    """Panel with upright slats in front (slats on high only)."""
    h = q.hi; q.quad(f, [(s0, y0, d), (s1, y0, d), (s1, y1, d), (s0, y1, d)], back); q.hi = True; n = int((s1 - s0) / step)
    for i in range(n + 1): s = s0 + (s1 - s0 - w) * i / max(1, n); q.box(f, s, s + w, y0, y1, d, d + dep, mat, 'lrf')
    q.hi = h
def shaft(q, f, s0, s1, y1, d, y0=0.0, mat=BLACK):
    """Slim slatted corner tower, standing higher than the roof."""
    q.box(f, s0, s1, y0, y1, -.6, d - .16, M('smooth', '#141416', .8, .1, .1), 'lrtb'); slats(q, f, s0, s1, y0, y1, d - .16, M('smooth', '#141416', .8, .1, .1), mat, .3, .12, .16)
def shops(q, f, s0, s1, y0, y1, d, cell, glow, n, tint='#ffffff', pier=DARK, pw=.3, parts=4):
    """A row of n shop windows between piers; every one shows another part of its cell."""
    w = (s1 - s0) / n
    for i in range(n): k = i % parts; q.sign(f, s0 + i * w, s0 + (i + 1) * w, y0, y1, d, cell, glow, tint, (k / parts, 0, (k + 1) / parts, 1))
    for i in range(n + 1): s = min(max(s0 + i * w - pw / 2, s0), s1 - pw); q.box(f, s, s + pw, y0, y1, 0, d + .22, pier, 'lrf')
def board(q, f, s0, s1, y0, y1, d, cell, glow=1.0, frame=BLACK, back=None):
    """Lit board as a box on the wall."""
    b = d - .3 if back is None else back; q.box(f, s0, s1, y0, y1, b, d, frame, 'lrtd'); q.sign(f, s0, s1, y0, y1, d, cell, glow)
def aircon(q, f, s, y, d=0.0): q.box(f, s, s + .85, y, y + .6, d, d + .34, M('metal', '#d2d2cb', .8, .1, .45, 1), 'lrtf'); q.quad(f, [(s + .1, y + .08, d + .35), (s + .56, y + .08, d + .35), (s + .56, y + .52, d + .35), (s + .1, y + .52, d + .35)], M('metal', '#3a3c3e', .8, .1, .3, 1))
def wiretree(q, x, z, y, r=1.5):
    """Round "tree" of wire hoops on a white post (roof garden)."""
    W = M('smooth', '#e9ebe8', .5, .1, .1); q.rod((x, y, z), (x, y + 1.5, z), .07, W); c = y + 1.4 + r; n = 10
    for k in range(4):
        a = math.pi * k / 4; P = [(x + math.cos(a) * math.sin(t) * r, c + math.cos(t) * r, z + math.sin(a) * math.sin(t) * r) for t in (2 * math.pi * i / n for i in range(n))]; q.hi = k > 1
        for u, v in zip(P, P[1:] + P[:1]): q.rod(u, v, .04, W, 3)
    q.hi = False; P = [(x + math.cos(t) * r, c, z + math.sin(t) * r) for t in (2 * math.pi * i / n for i in range(n))]
    for u, v in zip(P, P[1:] + P[:1]): q.rod(u, v, .04, W, 3)
def cap(q, ring, H, mat=None):
    """Cover of the parapet the map gives every house, over a ring in map order."""
    for a, b in zip(ring, ring[1:] + ring[:1]): f = Front(b, a); q.box(f, -.1, f.l + .1, H - .1, H + 1.05, -.3, .14, mat or WHITE, 'tfbd')
def sony():
    q = Site('sony', -1355, 708); A, B, C, D, E = (-1393.88, 690.84), (-1351.88, 664.91), (-1317.84, 719.78), (-1342.84, 736.75), (-1369.88, 729.38); H = 19.2
    # Zoo Road front
    f = Front(A, E); q.box(f, 0, 43.2, 3.5, 4.0, 0, .95, GREY); shops(q, f, .3, 43, .15, 3.5, .06, 'shopin', .55, 9)
    shops(q, f, 2.4, 31.4, 4.0, 7.5, .08, 'show', 1.0, 6, pier=BROWN, pw=.2)
    for i in range(7): s = 2.4 + i * 29 / 6; slats(q, f, max(.3, s - .75), min(31.6, s + .75), 4.0, 7.6, .3, M('metal', '#38251a', .8, .1, .2), BROWN, .25, .11, .26)
    q.quad(f, [(31.6, 4, .1), (43.2, 4, .1), (43.2, 7.6, .1), (31.6, 7.6, .1)], DARK)
    for i in range(4): board(q, f, 32.3 + i * 2.7, 34.2 + i * 2.7, 4.3, 7.3, .3, f'film{i + 1}', .9, back=.1)
    q.box(f, 6.4, 43.2, 7.65, 10.1, 0, .95, RED); board(q, f, .3, 6.4, 7.65, 10.4, .8, 'lounge', 1.0, back=0)
    for i, c in enumerate(('red1', 'red2', 'red3')): q.sign(f, 6.9 + i * 12.1, 18.7 + i * 12.1, 7.7, 10.05, .97, c, 1.15)
    q.box(f, .3, 43.2, 10.1, 13.4, 0, .55, RIB, 'lrtf'); q.box(f, .3, 43.2, 13.4, 13.8, 0, 1.25, GREY); q.box(f, .3, 43.2, 17.3, 17.65, 0, 1.25, GREY)
    q.quad(f, [(.3, 13.8, .04), (43.2, 13.8, .04), (43.2, 17.3, .04), (.3, 17.3, .04)], M('smooth', '#33363a', .9, 0, .3))
    for i in range(9): s = .5 + i * 5.3; q.box(f, s, s + .28, 13.8, 17.3, .85, 1.13, GREY, 'lrf')
    FINE(q)
    for i in range(8): s = .5 + i * 5.3; q.rod(f.p(s + .2, 17.4, 1.2), f.p(s + 2.6, 13.8, 1.2), .025, STEEL, 3); q.rod(f.p(s + 2.6, 17.4, 1.2), f.p(s + 5, 13.8, 1.2), .025, STEEL, 3)
    for i in range(8): aircon(q, f, 1.6 + i * 5.3, 14.1, .05)
    for i in range(16): q.plant(*f.p(1.5 + i * 2.7, 17.25, 1.15), 1.5, 1.1, 1)
    BASE(q); q.box(f, 0, 43.2, 19.2, 20.25, -.25, .1, GREY, 'tfb')
    for i in range(14): q.plant(*f.p(2 + i * 3, 20.1, -.35), 2.6, 1.3, 0)
    shaft(q, f, 43.2, 45.7, 21.8, .95)
    # front to the circle
    g = Front(E, D); shaft(q, g, -.3, 1.3, 21.8, .85); shaft(q, g, 26.4, 28.3, 21.8, .85)
    q.box(g, 1.3, 7.0, 0, 7.6, 0, .5, ORANGE, 'lrt'); q.sign(g, 1.5, 6.8, .2, 5.7, .4, 'show', .9, '#ffffff', (0, 0, .25, 1)); board(q, g, 1.3, 7.0, 5.7, 7.6, .75, 'orange', 1.05, ORANGE, 0)
    board(q, g, 1.7, 6.9, 10.7, 14.6, .7, 'screen', 1.5); shops(q, g, 7.0, 26.4, 5.6, 8.6, .07, 'cafe', .95, 6, pier=WHITE, pw=.14); shops(q, g, 7.0, 19.0, 10.3, 13.0, .07, 'cafe', .85, 4, pier=WHITE, pw=.14)
    q.box(g, 1.3, 26.4, 8.7, 10.1, 0, 1.0, BLACK)
    for i in range(2): q.sign(g, 7.4 + i * 9.4, 15.6 + i * 9.4, 8.85, 9.95, 1.02, 'pink', 1.2)
    board(q, g, 19.4, 26.2, 10.6, 14.6, .8, 'pizza', 1.05); q.box(g, 1.3, 26.4, 13.2 + 3.0, 16.6, 0, .5, WHITE); q.box(g, 7, 19.2, 13.1, 13.45, 0, .45, WHITE)
    FINE(q)
    for i in range(15): s = 7.2 + i * .85; q.box(g, s, s + .06, 13.45, 16.2, 0, .14, WHITE, 'lrf')
    BASE(q)
    # cinema entrance: black, gold doorway, posters, lights
    q.box(g, 10.6, 20.4, 0, 5.6, 0, .42, BLACK, 'lrtf'); q.box(g, 10.2, 20.8, 4.0, 5.7, .42, 1.7, BLACK); q.sign(g, 10.3, 20.7, 4.1, 5.6, 1.72, 'marquee', 1.3)
    q.sign(g, 13.4, 17.6, .1, 3.5, .45, 'hall', 1.2); q.box(g, 13.0, 13.4, 0, 3.9, .42, .75, GOLD, 'lrf'); q.box(g, 17.6, 18.0, 0, 3.9, .42, .75, GOLD, 'lrf'); q.box(g, 13.0, 18.0, 3.5, 3.9, .42, .76, GOLD)
    q.sign(g, 11.0, 12.7, .8, 3.3, .46, 'film1', 1.0); q.sign(g, 18.3, 20.0, .8, 3.3, .46, 'film3', 1.0); FINE(q)
    for i in range(12): q.sign(g, 10.7 + i * .83, 10.86 + i * .83, 3.99, 3.999, 1.6, 'dot', 1.6)
    BASE(q); shops(q, g, 7.1, 10.5, .15, 4.6, .08, 'show', .9, 1); shops(q, g, 20.6, 26.3, .15, 4.6, .08, 'show', .9, 2); q.box(g, 7, 10.6, 4.6, 5.5, 0, .5, DARK); q.box(g, 20.4, 26.4, 4.6, 5.5, 0, .5, DARK); q.sign(g, 21, 26, 4.65, 5.45, .52, 'cake', 1.0)
    # roof beam with the letters
    q.box(g, -.4, 28.4, 19.3, 21.3, .3, 2.0, BLACK, 'lrtdfb'); q.sign(g, 6.0, 22.0, 21.35, 23.9, 1.6, 'cine', 1.5); q.sign(g, 2.0, 11.0, 19.6, 21.0, 2.02, 'mall', 1.2); q.sign(g, 17.0, 26.0, 19.6, 21.0, 2.02, 'mall', 1.2); q.quad(g, [(22, 21.35, 1.5), (6, 21.35, 1.5), (6, 21.6, 1.5), (22, 21.6, 1.5)], BLACK, (0, 0, -1)); FINE(q)
    for i in range(6): s = 6.4 + i * 3; q.rod(g.p(s, 21.3, .5), g.p(s, 23.4, 1.5), .05, STEEL); q.rod(g.p(s, 21.3, 1.5), g.p(s, 23.7, 1.5), .05, STEEL)
    BASE(q)
    # corner D, dark with light diamonds; front to the south-east
    h = Front(D, C); q.box(h, -.2, 2.4, 0, 21.3, 0, .5, M('metal', '#17181b', .5, .3, .1), 'lrtf')
    for k in range(6): q.sign(h, 0, 2.2, .6 + k * 3.4, 4.0 + k * 3.4, .52, 'diam', 1.0)
    for y in (11.3, 14.5, 17.7): q.box(h, 2.4, 28, y, y + .55, 0, .9, GREY)
    q.box(h, 2.4, 28, 7.9, 10.1, 0, 1.0, RED); q.sign(h, 13.5, 27, 8.0, 10.0, 1.02, 'chicken', 1.15); q.box(h, 2.4, 12.6, 9.0, 11.3, 0, 1.15, BLACK); q.sign(h, 3.2, 11.8, 9.4, 10.9, 1.17, 'pink', 1.2)
    shops(q, h, 2.4, 28, 4.5, 7.9, .07, 'cafe', .95, 6, pier=WHITE, pw=.16); q.box(h, 2.4, 28, 3.3, 4.5, 0, .8, GREY); q.sign(h, 8, 17.6, 3.4, 4.4, .82, 'grey', 1.0); q.sign(h, 19.5, 26.5, 3.4, 4.4, .82, 'cake', 1.0); shops(q, h, 2.4, 28, .15, 3.3, .07, 'show', .9, 5)
    FINE(q)
    for y in (11.85, 15.05): 
        for i in range(18): s = 3 + i * 1.42; q.box(h, s, s + .06, y, y + 2.6, 0, .16, WHITE, 'lrf')
    BASE(q); shaft(q, h, 28, 30.4, 21.8, .95, 4.4); q.box(h, 27.8, 30.4, 0, 4.4, -.3, 1.05, RED, 'lrtf'); q.sign(h, 28.3, 30.0, .1, 3.5, 1.07, 'hall', 1.0); q.box(h, 0, 30.2, 19.2, 20.25, -.25, .12, GREY, 'tfb')
    # lane side: plain wall with window strips left free
    k = Front(C, B); q.box(k, 0, 64.6, 0, 3.6, 0, .12, PALE, 'f'); w = 64.6 / 9
    for i in range(9): q.box(k, i * w, i * w + w * .6, 3.6, 19.2, 0, .12, PALE, 'lrf')
    for y in (3.6, 6.8, 10, 13.2, 16.4): q.box(k, 0, 64.6, y - .2, y + .1, 0, .3, GREY)
    FINE(q)
    for i in range(12): aircon(q, k, 4 + i * 5, 4.2 + (i * 7 % 4) * 3.2, .12)
    BASE(q)
    cap(q, [A, B, C], H, GREY)
    # roof: two long metal halls, garden along Zoo Road
    ax = Front(B, C)
    def hall(s0, s1, d0, d1, y0, y1, y2):
        m = (d0 + d1) / 2; T = M('tin', '#9ba1a3', .7, .4, .35)
        for a, b, n in ((d0, m, -1), (m, d1, 1)): q.quad(ax, [(s0, y1 if a == d0 else y2, a), (s1, y1 if a == d0 else y2, a), (s1, y2 if b == m else y1, b), (s0, y2 if b == m else y1, b)], T, (0, m - d0, n * (y2 - y1)))
        q.box(ax, s0, s1, y0, y1, d0 + .3, d1 - .3, PALE, 'lrfb')
        for s, n in ((s0, -1), (s1, 1)): q.quad(ax, [(s, y1, d0), (s, y1, d1), (s, y2, m)], PALE, (n, 0, 0))
    hall(8, 34, 8, 22, H, 22, 23.6); hall(36, 58, 6, 18, H, 21.6, 23)
    for i in range(3): wiretree(q, *(lambda p: (p[0], p[2]))(f.p(8 + i * 6.5, 0, -4)), H)
    for i in range(5): a = f.p(28 + i * 2.6, 0, -2.2); b = f.p(28 + i * 2.6, 0, -6.2); [q.rod((p[0], H, p[2]), (p[0], H + 2.7, p[2]), .06, BROWN) for p in (a, b)]; q.rod((a[0], H + 2.75, a[2]), (b[0], H + 2.75, b[2]), .07, BROWN)
    for d in (-2.2, -3.2, -4.2, -5.2, -6.2): a, b = f.p(27.4, H + 2.85, d), f.p(39, H + 2.85, d); q.rod(a, b, .06, BROWN)
    for i in range(6): q.plant(*f.p(29 + i * 1.8, H + 2.9, -4), 2.4, .9, 1)
    q.solid = dict(H=H, halls=[[ax.p(s0, 0, d0), ax.p(s1, 0, d0), ax.p(s1, 0, d1), ax.p(s0, 0, d1), y] for s0, s1, d0, d1, y in ((8, 34, 8, 22, 23), (36, 58, 6, 18, 22.4))])
    # neighbour on Zoo Road: concrete piers with cloth banners, dark glass with lattice
    n = Front((-1401.53, 678.84), (-1394.28, 689.84)); T = 22.4
    q.box(n, -.1, 6.3, 0, 3.4, 0, .3, CONC, 'lrtf'); q.sign(n, .3, 6.1, .2, 2.6, .32, 'shopin', .7, '#ffffff', (.25, 0, .5, 1)); q.sign(n, .2, 6.2, 2.6, 3.4, .5, 'grey', .8)
    for s in (-.1, 1.95, 4.0, 5.9): q.box(n, s, s + .5, 3.4, T + 1, 0, .75, CONC, 'lrtf')
    q.box(n, -.1, 6.4, T, T + 1.2, 0, .85, CONC)
    for y in (6.6, 9.8, 13, 16.2, 19.4): q.box(n, .4, 5.9, y, y + .35, 0, .4, CONC, 'dtf')
    q.sign(n, .55, 1.85, 5.2, 15.8, .8, 'cloth1', .5); q.sign(n, 4.6, 5.8, 7, 17.4, .8, 'cloth2', .5); q.box(n, 6.6, 13.2, 0, T + .4, 0, .12, M('metal', '#1d2529', .2, .5, .1), 'lrtf'); q.sign(n, 6.8, 13, .2, 3.2, .16, 'show', .8, '#ffffff', (.5, 0, .75, 1)); slats(q, n, 6.6, 13.2, 3.3, 5.0, .5, M('metal', '#4a3020', .8, .1, .2), BROWN, .3); q.sign(n, 7.6, 12.2, 3.6, 4.7, .72, 'lounge', 1)
    for a in range(5):
        for b in range(2): q.sign(n, 6.7 + b * 3.2, 9.9 + b * 3.2, 5.4 + a * 3.4, 8.8 + a * 3.4, .16, 'diam', .55, '#9fb6bd')
    for i in range(3): q.plant(*n.p(6.4, 6 + i * 5, .5), 1.1, 1.6, 1)
    return q
ZED = lambda l, k: [(0, .5), (l * .22, 1.7), (l * .4, .5), (l * .66, 1.6), (l, .5)] if k % 2 else [(0, 1.5), (l * .3, .5), (l * .52, 1.7), (l * .78, .5), (l, 1.3)]
def blue():
    q = Site('blue', -1410, 765); H = 38.4; a = Front((-1407.81, 775.44), (-1396.84, 758.75)); b = Front((-1396.84, 758.75), (-1410.97, 736.91)); c = Front((-1422.91, 791.34), (-1409.97, 783.53)); d = Front((-1409.97, 783.53), (-1413.63, 776.34)); WALL = M('plaster', '#e2dfd6', 1, 0, .22)
    for i in range(1, 13):
        y = i * 3.2 + (.6 if i == 1 else 0)
        for j, (f, l0, l1) in enumerate(((a, 0, 14.4), (b, .4, b.l), (c, 1.8, c.l))): q.slab(f, [(l0 + s * (l1 - l0) / 10, dd) for s, dd in ZED(10, j)], y - .14, y + .14, WHITE)
    q.box(a, 14.4, 20.4, 0, 46, -.7, .9, WALL, 'lrtfb'); q.box(b, -.5, .4, 0, 46, -.2, .9, WALL, 'lrtfb')
    q.box(c, 0, 1.7, 0, H + 1.6, 0, 1.0, WHITE, 'lrtf'); q.quad(c, [(.35, 4.4, 1.02), (1.35, 4.4, 1.02), (1.35, H, 1.02), (.35, H, 1.02)], M('metal', '#24527c', .15, .6, .05))
    cap(q, [(-1430.78, 775.94), (-1423.19, 771.34), (-1422.5, 772.66), (-1415.81, 768.63), (-1412.28, 775.53), (-1413.63, 776.34), (-1409.97, 783.53), (-1422.91, 791.34)], H); cap(q, [(-1423.34, 752.19), (-1410.97, 736.91), (-1396.84, 758.75), (-1407.81, 775.44)], H)
    FINE(q)
    for f, l0, l1, m in ((a, 0, 14.4, 9), (b, 1, b.l, 16), (c, 1.8, c.l, 8)):
        for i in range(m + 1): s = l0 + (l1 - l0) * i / m; q.box(f, s - .03, s + .03, 4.2, H, 0, .1, WHITE, 'lrf')
    BASE(q)
    for f, l0, l1, m in ((a, .6, 14, 3), (b, .8, b.l - .3, 5), (c, 1.9, c.l - .2, 3)): shops(q, f, l0, l1, .15, 3.4, .06, 'show', .9, m, pier=WHITE, pw=.2)
    q.box(a, 1, 12.4, 3.4, 4.5, 0, 1.5, WHITE); q.sign(a, 3.2, 10.6, 3.5, 4.4, 1.52, 'blue', 1.1); q.box(d, 0, d.l, 3.2, 38.2, 0, .05, M('metal', '#2a5f92', .15, .6, .05), 'f')
    q.solid = dict(H=H, slab=[a.p(14.4, 0, -.7), a.p(20.4, 0, -.7), a.p(20.4, 0, .9), a.p(14.4, 0, .9), 46])
    return q
def fins():
    """Mirpur 1, south-east corner: concrete fins and the blue hotel beside it."""
    q = Site('fins', -1524, 918); P = [(-1523.72, 912.75), (-1532.31, 921.38), (-1535.84, 925.91), (-1538.22, 931.06), (-1525.69, 936.94)]; H = 28.8; SILL, RC = M('smooth', '#94402f', .9, 0, .35), M('smooth', '#c9c5ba', 1, 0, .5)
    for k, (l, r) in enumerate(zip(P, P[1:])):
        f = Front(l, r); shops(q, f, .1, f.l - .1, .15, 3.3, .06, 'shopin', .75, max(1, round(f.l / 3.6)), parts=4)
        for i in range(1, 10): y = i * 3.2 + .3 * (i == 1); q.box(f, -.02, f.l + .02, y - .11, y + .11, 0, .85, RC, 'dtf')
        for i in range(1, 9): y = i * 3.2; q.box(f, 0, f.l, y + .11, y + 1.08, 0, .3, SILL, 'tf')  # red-brown panels under the windows, what one knows the house by
        n = round(f.l / 1.1)
        for i in range(n):
            s = (i + .5) * f.l / n; q.box(f, s - .07, s + .07, 3.9, H, .1, .55, RC, 'lrf'); FINE(q)
            for j in range(2, 10): y = j * 3.2 - .11; q.quad(f, [(s - .07, y - .5, .55), (s + .07, y - .5, .55), (s + .07, y, .84), (s - .07, y, .84)], RC, (0, -.4, 1)); [q.quad(f, [(s + e, y - .5, .55), (s + e, y, .84), (s + e, y, .55)], RC, (e, 0, 0)) for e in (-.07, .07)]
            BASE(q)
        q.box(f, -.02, f.l + .02, H, H + 1.0, 0, .8, RC, 'tfb')
    f = Front(P[0], P[1]); q.box(f, .4, 11.8, 3.55, 4.8, .3, 1.15, BLACK); q.sign(f, .5, 11.7, 3.6, 4.75, 1.17, 'bank', 1.1); x, z = -1526.5, 926; c = Front((x + 2.5, z - 4.5), (x - 4.5, z + 2.5)); q.box(c, 0, c.l, H, H + 3.4, -5, 0, RC, 'lrtfb'); q.box(c, 1.5, 4, H + .1, H + 2.2, 0, .04, DARK, 'f'); q.drum(x + 5, z + 2, 1.1, H + .4, H + 2.2, M('smooth', '#20262b', .6, 0, .3), 12, top=M('smooth', '#20262b', .6, 0, .3))
    q.solid = dict(H=H, box=[c.p(0, 0, -5), c.p(c.l, 0, -5), c.p(c.l, 0, 0), c.p(0, 0, 0), H + 3.4])
    # hotel
    T = 25.6; g = Front((-1516.03, 899.47), (-1523.69, 904.94)); e = Front((-1502.97, 916.09), (-1516.03, 899.47)); w = Front((-1523.69, 904.94), (-1509.72, 920.75))
    for f in (g, e, w):
        q.box(f, -.1, f.l + .1, T - 1.2, T + 1.4, -.2, .35, WHITE, 'lrdtfb'); FINE(q)
        for i in range(1, 7): q.box(f, 0, f.l, i * 3.2 + .7, i * 3.2 + .84, 0, .1, WHITE, 'dtf')
        BASE(q)
        for s in (0, f.l - .5): q.box(f, s, s + .5, 0, T, 0, .25, WHITE, 'lrf')
    q.sign(g, -.6, 10, T + 1.5, T + 3.1, .3, 'hotel', 1.6); FINE(q); [q.rod(g.p(s, T + 1.3, .1), g.p(s, T + 2.9, .1), .04, STEEL) for s in (.5, 3, 6, 8.8)]; BASE(q)
    q.box(g, .4, g.l - .4, 3.3, 4.5, 0, 1.5, WHITE); q.sign(g, .8, 8.6, 3.5, 4.4, 1.52, 'hotelb', 1.1); shops(q, g, .5, g.l - .5, .15, 3.2, .06, 'hall', .9, 2, pier=WHITE, parts=1); shops(q, e, .5, e.l - .5, .15, 3.2, .06, 'shopin', .7, 5)
    return q
def green():
    """Mirpur 1, south-west corner: green glass, rounded corner, white floor bands."""
    q = Site('green', -1599, 970); P = [(-1590.38, 983.63), (-1593, 960.72), (-1594.41, 959.47), (-1596.44, 958.59), (-1598.41, 958.94), (-1600.38, 959.75), (-1601.97, 960.16), (-1608.41, 963.22)]; H = 19.2
    for k, (l, r) in enumerate(zip(P, P[1:])):
        f = Front(l, r); n = max(1, round(f.l / 3.8)); shops(q, f, 0, f.l, .15, 3.2, .1, 'show' if k == 0 else 'shopin', .8, n, pier=WHITE, pw=.12)
        for i in range(1, 7): q.box(f, -.1, f.l + .1, i * 3.2 - .3 + .3 * (i == 1), i * 3.2 + .35 + .5 * (i == 1), 0, .55, WHITE, 'dtf')
        q.box(f, -.1, f.l + .1, H, H + 1.5, -.1, .55, WHITE, 'tfb'); FINE(q)
        for i in range(max(1, round(f.l / 1.1))): s = (i + .5) * f.l / max(1, round(f.l / 1.1)); q.box(f, s - .03, s + .03, 4, H, 0, .1, M('metal', '#c9d2cc', .4, .5, .1), 'lrf')
        BASE(q)
    f = Front(P[0], P[1]); board(q, f, 11, 22, 3.3, 4.9, .85, 'green', 1.1, WHITE, .5); board(q, f, 1, 9, 3.3, 4.9, .85, 'chicken', 1.1, RED, .5); q.sign(f, 7, 21, H + 1.55, H + 3.2, .4, 'greenr', 1.4); FINE(q); [q.rod(f.p(s, H + 1.4, .2), f.p(s, H + 3, .2), .05, STEEL) for s in (8, 12, 16, 20)]; BASE(q)
    return q
def roundt():
    """South of Mirpur 1: round dark blue glass tower with an opening of three floors near the top, second shaft beside it."""
    q = Site('round', -1514, 1181); x, z, r = -1525.2, 1180.4, 10.4; P0 = 12.8; NAVY, SLAB = '#3f648f', M('smooth', '#c9ced1', .7, 0, .25); CORE = M('smooth', '#a7adb0', .8, 0, .3); rnd = R.Random(5)
    def glass(cx, cz, rr, y0, y1, n, a0=0, a1=360, tint=NAVY):
        k = round(n * (a1 - a0) / 360)
        for i in range(k):
            a, b = (math.radians(a0 + (a1 - a0) * (i + e) / k) for e in (0, 1)); u = rnd.randrange(4) / 4; pt = lambda t, y: (cx + math.cos(t) * rr, y, cz + math.sin(t) * rr); nn = lambda t: (math.cos(t), 0, math.sin(t))
            q.face([pt(b, y0), pt(a, y0), pt(a, y1), pt(b, y1)], nn((a + b) / 2), S('panes', tint, .75), [(u, 0), (u + .25, 0), (u + .25, 1), (u, 1)], [nn(b), nn(a), nn(a), nn(b)])
    fl = 3.2; top = 48.0; lo = 28.8; hi = 38.4
    y = P0
    while y < top - .1:
        if lo - .1 < y < hi - .1: y += fl; continue
        glass(x, z, r, y, y + fl, 28); q.ring(x, z, r - .1, r + .35, y - .12, y + .12, SLAB, 28); y += fl
    q.drum(x, z, r + .1, lo - .15, lo + .15, SLAB, 28, top=SLAB); q.drum(x, z, r + .1, hi - .3, hi, SLAB, 28, under=SLAB); q.drum(x + 1.5, z + 1, 2.2, lo, hi, CORE, 12); q.rod((x - 7.6, lo, z - 3), (x - 7.6, hi, z - 3), .55, CORE, 10); q.drum(x, z, r + .35, top, top + 1.3, SLAB, 28, top=None); q.drum(x, z, r - .1, top, top + 1.3, SLAB, 28, inner=True); q.drum(x, z, r + .3, top - .1, top + .02, SLAB, 28, top=M('roof', '#8d8f8e', 1, 0, .4))
    x2, z2, r2, t2 = -1510.4, 1187.2, 6.2, 41.6; y = P0
    while y < t2 - .1: glass(x2, z2, r2, y, y + fl, 18); q.ring(x2, z2, r2 - .1, r2 + .25, y - .1, y + .1, SLAB, 18); y += fl
    q.drum(x2, z2, r2 + .25, t2 - .1, t2 + 1.0, SLAB, 18, top=M('roof', '#8d8f8e', 1, 0, .4)); q.box(Front((-1516.6, 1181.5), (-1516.6, 1185.5)), 0, 4, P0, t2 - 3, -4, 1, CORE, 'lrtfb')
    cap(q, [(-1537.28, 1166.69), (-1491.28, 1167.31), (-1490.47, 1195.41), (-1534.84, 1196)], P0, SLAB)
    # podium, road on the west side
    f = Front((-1537.28, 1166.69), (-1534.84, 1196)); g = Front((-1491.28, 1167.31), (-1537.28, 1166.69)); shops(q, f, .2, f.l - .2, .15, 3.4, .06, 'show', .9, 7, pier=SLAB, pw=.25); shops(q, g, .2, g.l - .2, .15, 3.4, .06, 'shopin', .6, 9, pier=SLAB, pw=.25)
    for h in (f, g): 
        for y in (3.7, 6.6, 9.8): q.box(h, 0, h.l, y - .25, y + .25, 0, .5, SLAB, 'lrdtf')
        q.box(h, -.1, h.l + .1, P0 - .5, P0 + 1.1, -.2, .6, SLAB, 'lrdtfb')
    q.box(f, 9, 20, 3.4, 5.0, 0, 1.4, BLACK); q.sign(f, 9.3, 19.7, 3.5, 4.9, 1.42, 'golgal', 1.2); q.solid = dict(H=P0, drums=[[x, z, r + .2, P0, lo], [x, z, r + .2, hi, top], [x + 1.5, z + 1, 2.2, lo, hi], [x2, z2, r2 + .2, P0, t2]])
    return q
ALL = dict(sony=sony, blue=blue, fins=fins, green=green, round=roundt)
def build(names=None):
    for n in names or ALL: SITES[n] = q = ALL[n](); print(n, 'triangles all tiers / high only', *make(q))
SITES = {}
def table(path):
    """Everything solid beyond the houses of the map -> src/world/icon_solid.js (roofs as in roof_extra.js, walls as [x0, z0, x1, z1, y0, y1])."""
    roofs, walls = [], []; r2 = lambda v: round(v, 2)
    def flat(P, y, a=0, b=0): x, z = sum(p[0] for p in P) / len(P), sum(p[-1] for p in P) / len(P); roofs.append([r2(y), r2(x), r2(z), round(a, 3), round(b, 3)] + [r2(c) for p in P for c in (p[0], p[-1])])
    def fence(P, y0, y1): [walls.append([r2(p[0]), r2(p[-1]), r2(q[0]), r2(q[-1]), r2(y0), r2(y1)]) for p, q in zip(P, P[1:] + P[:1])]
    disc = lambda x, z, r, n=16: [(x + math.cos(2 * math.pi * i / n) * r, z + math.sin(2 * math.pi * i / n) * r) for i in range(n)]
    for q in SITES.values():
        s = q.solid
        if not s: continue
        for a, b, c, d, y in s.get('halls', []): # two slopes each: a b = one eave, d c = the other
            m0, m1 = [((p[0] + r[0]) / 2, 0, (p[2] + r[2]) / 2) for p, r in ((a, d), (b, c))]; l = math.dist((a[0], a[2]), (d[0], d[2])) / 2; k = 1.5 / l; ux, uz = (d[0] - a[0]) / (2 * l), (d[2] - a[2]) / (2 * l); flat([a, b, m1, m0], y - .15, ux * k, uz * k); flat([m0, m1, c, d], y - .15, -ux * k, -uz * k); fence([a, b, c, d], s['H'], y - 1)
        for k in ('slab', 'box'):
            if k in s: P = s[k][:4]; flat(P, s[k][4]); fence(P, s['H'], s[k][4] - .4)
        for x, z, r, y0, y1 in s.get('drums', []): D = disc(x, z, r); flat(D, y1 + .03); fence(D, y0, y1 - .3)
        if 'drums' in s: x, z, r, _, lo = s['drums'][0]
    open(path, 'w', newline='\n').write('// Made by tools/landmarks/icons.py: roofs and walls of the iconic buildings that stand on the houses of the map. ROOFS as in roof_extra.js, WALLS [x0, z0, x1, z1, from, to].\nexport const ICON_ROOFS = ' + json.dumps(roofs, separators=(',', ':')) + ';\nexport const ICON_WALLS = ' + json.dumps(walls, separators=(',', ':')) + ';\n'); print('roofs', len(roofs), 'walls', len(walls))
def out(root):
    export(list(SITES.values()), root + '/assets/models/icons.dhk'); table(root + '/src/world/icon_solid.js')
