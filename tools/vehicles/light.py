"""Pedal and three-wheeled types: rickshaw, flatbed rickshaw van, bicycle, motorbike, CNG, battery rickshaw."""
from parts import *
GLOSS = TEX; FRAME = '#1d5c3a'; NICKEL = '#d4d6d8'; TASS = ['#ffd21a', '#e2145a', '#ffffff', '#12a34a', '#ff7a1c']


def spoked(k, geo, R, w=.036, spokes=36, hub=.055, rimcol='#d4d6d8', tyre_col='#1c1c1d', cross=.42):
    """Bicycle wheel: tyre, box rim, hub and laced spokes."""
    q = k.q; n = q(32, 13, 8); h = w / 2
    with k.on(to=geo, sym=False, part=0):
        if k.lod == 2:
            a = np.arange(n) * 2 * np.pi / n; c, s = np.cos(a), np.sin(a); o = np.stack([0 * a, R * c, R * s], 1); i = o * .90; e = np.arange(n); f = (e + 1) % n; T = np.concatenate([np.stack([e, f, f + n], 1), np.stack([e, f + n, e + n], 1)]); P = np.concatenate([o + A(.012, 0, 0), i + A(.012, 0, 0)]); k.emit(P, np.tile((1, 0, 0), (2 * n, 1)), T, RUBBER, tyre_col); k.emit(P * A(-1, 1, 1), np.tile((-1, 0, 0), (2 * n, 1)), T, RUBBER, tyre_col); return
        t = np.linspace(0, 2 * np.pi, q(7, 4) + 1)[:-1] + np.pi / 6; m = len(t); rc = R - h; a = np.arange(n) * 2 * np.pi / n; ring = lambda r0, rr, hh: np.stack([np.stack([np.sin(t) * hh, (r0 + np.cos(t) * rr) * np.cos(x), (r0 + np.cos(t) * rr) * np.sin(x)], 1) for x in a])
        P = ring(rc, h, h); N = np.stack([np.stack([np.sin(t), np.cos(t) * np.cos(x), np.cos(t) * np.sin(x)], 1) for x in a]); i, j = np.meshgrid(np.arange(n), np.arange(m), indexing='ij'); i, j = i.ravel(), j.ravel(); i2, j2 = (i + 1) % n, (j + 1) % m; T = np.concatenate([np.stack([i * m + j, i2 * m + j, i2 * m + j2], 1), np.stack([i * m + j, i2 * m + j2, i * m + j2], 1)]); k.emit(P.reshape(-1, 3), N.reshape(-1, 3), T, RUBBER, tyre_col)
        rr = R - w * .82; k.lod == 0 and k.lathe([(rr - .016, -h * .55), (rr - .020, 0), (rr - .016, h * .55), (rr + .004, h * .82)][::-1], n, mat=CHROME, col=rimcol, deg=60)
        if k.lod == 0: k.lathe([(rr + .004, -h * .82), (rr - .016, -h * .55)], n, mat=CHROME, col=rimcol)
        else:
            for s in (1, -1): k.emit(np.concatenate([[(s * h * .7, (rr + .006) * np.cos(x), (rr + .006) * np.sin(x)) for x in a], [(s * h * .5, (rr - .02) * np.cos(x), (rr - .02) * np.sin(x)) for x in a]]), np.tile((s, 0, 0), (2 * n, 1)), np.concatenate([np.stack([np.arange(n), (np.arange(n) + 1) % n, np.arange(n) + n], 1), np.stack([(np.arange(n) + 1) % n, (np.arange(n) + 1) % n + n, np.arange(n) + n], 1)]), CHROME, rimcol)
        k.lathe([(0, hub), (.011, hub), (.012, hub * .72), (.026, hub * .68), (.026, hub * .60), (.014, hub * .5), (.014, -hub * .5), (.026, -hub * .60), (.026, -hub * .68), (.012, -hub * .72), (.011, -hub), (0, -hub)] if k.lod == 0 else [(0, hub), (.02, hub * .8), (.02, -hub * .8), (0, -hub)], q(10, 5), mat=CHROME, col='#a9acae', deg=35)
        ns = q(spokes, 10); r1 = rr - .010
        for i in range(ns):
            b = i * 2 * np.pi / ns; sd = 1 if i % 2 else -1; tw = cross * (1 if (i // 2) % 2 else -1); p0 = A(sd * hub * .64, .025 * np.cos(b + tw * 1.6), .025 * np.sin(b + tw * 1.6)); p1 = A(sd * .003, r1 * np.cos(b), r1 * np.sin(b)); r = q(.0021, .0032)
            if k.lod == 0: k.tube([p0, p1], r, 3, caps=False, mat=CHROME, col='#d9dbdd')
            else: d = nz(p1 - p0); u = nz(np.cross(d, A(1, 0, 0))) * r * 1.4; k.emit(A(p0 - u, p0 + u, p1 + u, p1 - u, p0 - u, p0 + u, p1 + u, p1 - u), np.concatenate([np.tile((1, 0, 0), (4, 1)), np.tile((-1, 0, 0), (4, 1))]), [(0, 1, 2), (0, 2, 3), (4, 5, 6), (4, 6, 7)], CHROME, '#c4c6c8')
def guard(k, zc, yc, R, x, w, a0, a1, mat=GLOSS, col='#ffffff', uv='fender', n=None, lip=.012):
    """Curved mudguard over a wheel, angles from the back (0 = +z) over the top (90)."""
    n = n or k.q(14, 6, 3); a = np.radians(np.linspace(a0, a1, n)); y, z = np.sin(a), np.cos(a); prof = [(-w / 2, -lip), (-w * .38, 0), (0, .006), (w * .38, 0), (w / 2, -lip)] if k.lod == 0 else [(-w / 2, 0), (w / 2, 0)]; P = np.array([[(x + px, yc + (R + pr) * yy, zc + (R + pr) * zz) for px, pr in prof] for yy, zz in zip(y, z)]); m = len(prof); U_ = np.array([[(((i * .5) % 1.0) if False else i / (n - 1), j / (m - 1)) for j in range(m)] for i in range(n)]); k.grid(P, mat, col, uv=k.rect(uv, U_.reshape(-1, 2)) if uv else None, two=.002, col2='#3a3a3a', mat2=MATTE, flip=True)
def tassel(k, p, l=.07, r=.010, col='#ffd21a', d=(0, -1, 0)):
    if k.lod: return
    p = A(*p); d = nz(A(*d)); k.tube([p, p + d * l * .25, p + d * l], [r * .35, r * .8, r], 4, caps=False, mat=MATTE, col=col)
def bush(k, c, r, n=9, seed=1):
    """Bunch of plastic flowers: open cups with a yellow eye round a leafy core."""
    if k.lod: return
    g = np.random.default_rng(seed); k.ball(A(*c), r * .55, 6, 4, MATTE, '#1a7a34')
    for i in range(n):
        d = nz(g.normal(size=3)); d[1] = abs(d[1]) * .9 + .1; d = nz(d); t = nz(np.cross(d, A(.3, .1, 1.))); R = np.stack([t, np.cross(d, t), d], 1); s = r * g.uniform(.50, .68); a = np.arange(10) * 2 * np.pi / 10; rr = np.where(np.arange(10) % 2, s * .62, s); P = np.concatenate([[(0, 0, 0)], np.stack([rr * np.cos(a), rr * np.sin(a), np.full(10, s * .34)], 1)]); N = np.concatenate([[(0, 0, 1)], np.stack([-np.cos(a) * .5, -np.sin(a) * .5, np.ones(10)], 1)]); T = [(0, 1 + e, 1 + (e + 1) % 10) for e in range(10)]; col = ['#ff3f7f', '#ffd21a', '#ffffff', '#e2145a', '#ff7a1c'][i % 5]
        with k.at(A(*c) + d * r * .55, R=R): k.emit(P, N, np.array(T), MATTE, col); k.emit(P - A(0, 0, .001), -N, np.array(T), MATTE, col); k.ball((0, 0, s * .12), s * .20, 5, 3, MATTE, '#f2a30c' if i % 5 != 1 else '#7a3a0c')
def saddle(k, y, z, col='#2a1a12', cover=None):
    """Broad sprung saddle."""
    n = k.q(11, 6, 4); u = np.linspace(0, 1, n); w = .036 + (.115 - .036) * sstep(.25, .85, u) - .03 * sstep(.92, 1, u); zz = z - .17 + .30 * u; yy = y - .004 + .010 * np.cos(u * np.pi * 2) + .010 * sstep(.6, 1, u); m = k.q(7, 4, 3); t = np.linspace(-1, 1, m); P = np.array([[(a * b, c - .062 * (b / .115) * abs(a) ** 2.6, d) for a in t] for b, c, d in zip(w, yy, zz)]); k.grid(P, MATTE if cover is None else GLOSS, cover or col, two=.012, col2='#15100c', mat2=MATTE, flip=True)
    if k.lod == 0:
        for x in (-.07, .07): k.tube([(x, y - .10 + .012 * i, z + .085 + .012 * np.cos(i * 2.2)) for i in range(7)], .010, 5, mat=CHROME, col='#8f9294')
        k.box((0, y - .075, z), (.05, .03, .16), .008, CHROME, '#77797b')
        if cover:
            for i in range(13): a = np.pi * (.02 + .96 * i / 12); tassel(k, (.112 * np.cos(a), y - .045, z + .02 + .11 * np.sin(a)), .055, .008, TASS[i % 5])
def chain_loop(k, z0, y0, r0, z1, y1, r1, x, w=.009):
    if k.lod: return
    A0, A1 = A(0, y0, z0), A(0, y1, z1); d = nz(A1 - A0); n = A(0, d[2], -d[1]); L_ = np.linalg.norm(A1 - A0); m = int(round(L_ / .135)); h = .013
    for s, sg in ((r0, 1), (r0, -1)):
        r1_ = r1; pts = [(A0 + n * sg * (r0 + (r1_ - r0) * i / m) + d * L_ * i / m + A(0, -.012 * np.sin(np.pi * i / m) * (1 if sg < 0 else .4), 0)) for i in range(m + 1)]
        for a, b in zip(pts[:-1], pts[1:]): u = n * h / 2; k.quad(a - u + A(x + w / 2, 0, 0), a + u + A(x + w / 2, 0, 0), b + u + A(x + w / 2, 0, 0), b - u + A(x + w / 2, 0, 0), GLOSS, '#ffffff', None); q = k.chunks[-1]; q['UV'] = k.rect('chain', [(0, 0), (0, 1), (1, 1), (1, 0)]); k.emit(q['P'] - A(w, 0, 0), -q['N'], q['T'], GLOSS, '#ffffff', q['UV']); k.quad(a + n * sg * h / 2 + A(x - w / 2, 0, 0), a + n * sg * h / 2 + A(x + w / 2, 0, 0), b + n * sg * h / 2 + A(x + w / 2, 0, 0), b + n * sg * h / 2 + A(x - w / 2, 0, 0), MATTE, '#4a463e')
def cranks(k, y, z, r=.092, x=.055, L=.17, px=.10, col='#c4c6c8'):
    """Chainring, crank arms (part 9) and pedals that stay level (part 11 right, 12 left)."""
    with k.on(part=9, sym=False):
        if k.lod == 0:
            k.lathe([(r * .80, .003), (r, .003), (r, -.003), (r * .80, -.003), (r * .80, .003)][::-1], 24, (x, y, z), mat=CHROME, col='#8f9294', deg=30)
            for i in range(5): a = i * 2 * np.pi / 5; k.box((x, y + np.cos(a) * r * .5, z + np.sin(a) * r * .5), (.005, r * .75, .014), .001, CHROME, '#a4a6a8', rx=a)
            k.lathe([(0, .02), (.016, .02), (.018, -.02), (0, -.02)], 8, (x + .012, y, z), mat=CHROME, col=col)
        elif k.lod == 1: k.lathe([(r * .7, .002), (r, .002)], 10, (x, y, z), mat=CHROME, col='#8f9294')
        if k.lod < 2:
            for s in (1, -1): k.tube([(s * (x + .02), y, z), (s * (x + .032), y - s * L, z)], [.013, .010], k.q(6, 4), mat=CHROME, col=col, flat=.75)
    if k.lod < 2:
        for s, p in ((1, 11), (-1, 12)):
            with k.on(part=p, sym=False): k.box((s * (x + .085), y - s * L, z), (.095, .022, .062), .005, RUBBER, '#1a1a1b'); 
            if k.lod == 0:
                with k.on(part=p, sym=False): k.bar((s * (x + .03), y - s * L, z), (s * (x + .135), y - s * L, z), .006, 6, mat=CHROME, col=col)


def roadster_front(k, zf, R, col=FRAME, bar_y=1.02, deco=True, stays=True):
    """Steering half: fork, stem, wide bar with rod brakes, bell, mudguard. Everything here turns with part 8."""
    ax = nz(A(0, .927, .375)); hb = A(0, .74, zf + .195); ht = hb + ax * .235; q = k.q
    with k.on(part=8, sym=True):
        k.tube(fillet([(.052, R, zf), (.050, R + .09, zf + .012), (.046, .70, zf + .175), (.030, .755, zf + .19)], .08, q(3, 1, 0)), [.010, .012, .014, .014, .015, .016, .016, .016, .016, .016][:len(fillet([(.052, R, zf), (.050, R + .09, zf + .012), (.046, .70, zf + .175), (.030, .755, zf + .19)], .08, q(3, 1, 0)))], q(7, 4, 3), mat=GLOSS, col=col)
        if stays and k.lod < 2: k.tube([(.066, R, zf), (.060, .80, zf + .12), (.075, bar_y - .02, zf + .20)], .006, q(6, 3), mat=CHROME, col=NICKEL)
        by = bar_y; bz = ht[2] - .02; bar = fillet([(0, by, bz), (.10, by + .012, bz - .035), (.255, by + .005, bz + .02), (.285, by - .035, bz + .20)], .07, q(4, 2, 0)); k.tube(bar, .0115, q(8, 4, 3), mat=CHROME, col=NICKEL)
        e, d = bar[-1], nz(bar[-1] - bar[-2]); k.tube([e - d * .10, e + d * .012], .0165, q(8, 4, 3), mat=RUBBER, col='#a3142a' if deco else '#1a1a1b')
        if k.lod == 0:
            k.tube(fillet([(.05, by - .045, bz - .02), (.23, by - .04, bz + .02), (.262, by - .062, bz + .16)], .05, 3), .0045, 5, mat=CHROME, col=NICKEL); k.bar((.045, by - .045, bz - .02), (.040, R + .40, zf + .13), .004, 5, mat=CHROME, col=NICKEL); k.ball((.108, by + .035, bz - .01), (.028, .020, .028), 10, 5, CHROME, '#ffffff', sym=False)
            if deco:
                for i in range(6): tassel(k, e + d * .012 + A(.004 * np.cos(i), .004 * np.sin(i), 0), .15, .0055, TASS[i % 5], (.25 * np.cos(i * 1.05), -1, .35 + .25 * np.sin(i * 1.05)))
    with k.on(part=8, sym=False):
        k.tube([hb - ax * .02, ht + ax * .03, A(0, by, bz)], [.020, .017, .015], q(8, 4, 3), mat=CHROME, col=NICKEL); 
        if k.lod < 2: k.box(hb + A(0, .0, -.0), (.115, .030, .045), .006, CHROME, NICKEL, rx=-.38)
        guard(k, zf, R, R + .022, 0, .060, 18, 158, col='#ffffff' if deco else col, uv='fender' if deco else None)
        if k.lod == 0:
            for s in (1, -1): k.bar((s * .056, R, zf), (s * .03, R + (R + .022) * np.sin(np.radians(28)), zf + (R + .022) * np.cos(np.radians(28))), .003, 4, mat=CHROME, col=NICKEL)
            if deco: bush(k, (0, by + .055, bz - .05), .062, 10, 3); k.box((0, .90, zf + .150), (.085, .085, .012), .003, CHROME, '#ffffff', rx=-.35); k.ball((0, .90, zf + .142), (.030, .030, .012), 9, 4, TAIL, '#c4141f')
    return hb, ht, ax


def trike_frame(k, zf, R, rear_z, seat_y, seat_z, bb, col=FRAME, double=True):
    """Fixed front half: head tube, twin top bars, down tube, seat tube and the pair running back to the chassis."""
    hb = A(0, .74, zf + .195); ax = nz(A(0, .927, .375)); n = k.q(8, 4, 3); kw = dict(mat=GLOSS, col=col); sc = A(0, seat_y - .16, seat_z - .025)
    with k.on(sym=False):
        k.tube([hb + ax * .012, hb + ax * .215], .024, n, **kw); k.bar(hb + ax * .04, bb, .017, n, **kw); k.bar(bb, A(0, seat_y - .06, seat_z), .016, n, **kw)
        if k.lod == 0: k.lathe([(0, .04), (.024, .04), (.024, -.04), (0, -.04)], 10, bb, **kw)
    with k.mirror():
        k.tube([hb + ax * .185 + A(.012, 0, 0), sc + A(.014, 0, 0)], .0135, n, **kw)
        if double and k.lod == 0: k.tube([hb + ax * .10 + A(.012, 0, 0), sc + A(.014, -.12, -.01)], .0125, n, **kw)


def castwheel(k, geo, R, rr, w, hub='#d8581a'):
    """Black cast wheel with five spokes and a coloured hub cap, fat tyre."""
    if k.lod == 2: wheel(k, geo, R, rr, w, 'steel', None, '#2a2c2e'); return
    n = k.q(20, 11); h = w / 2
    with k.on(to=geo, sym=False, part=0):
        tyre(k, R, rr, w, n)
        if k.lod == 1: k.lathe([(0, h * .75), (rr * .30, h * .72)], 7, mat=MATTE, col=hub); k.lathe([(rr * .30, h * .5), (rr * .72, h * .15), (rr, h - .012)], n, mat=MATTE, col='#232527'); return
        k.lathe([(rr * .74, h * .10), (rr * .80, h * .62), (rr * .96, h * .70), (rr, h - .012)], n, mat=MATTE, col='#1d1f21', deg=40); k.lathe([(0, -h * .30), (rr * .80, -h * .30)], 10, mat=MATTE, col='#0b0b0c')
        for i in range(5): t = i * 2 * np.pi / 5; k.box((h * .30, np.cos(t) * rr * .52, np.sin(t) * rr * .52), (h * .5, rr * .56, .030), 0, MATTE, '#26282a', rx=t)
        k.lathe([(0, h * .92), (.026, h * .88), (.034, h * .60), (.052, h * .52), (.056, 0)], 12, mat=MATTE, col=hub, deg=45)


def rickshaw(k):
    """Battery rickshaw: motorbike front, step-through floor, driver's seat on the battery box, bench under a folding hood of tarpaulin."""
    R, zF, zR = .25, -.97, .97; q = k.q; RED = '#b81420'; P0 = dict(mat=PAINT, col='#ffffff'); DK = '#1b1c1e'; hd = A(0, .92, -.66); ax = nz(hd - A(0, R, zF + .10)); n = q(6, 4, 3)
    for x, z, s in ((0, zF, 2), (-.46, zR, 0), (.46, zR, 0)): k.wheels.append(dict(geo='w', x=x, y=R, z=z, steer=s))
    castwheel(k, 'w', R, .165, .088)
    # ---- everything that turns with the handlebar
    with k.on(part=8, sym=False):
        guard(k, zF, R, R + .030, 0, .12, 28, 168, CHROME, '#e8eaec', uv=None, n=q(10, 5, 3), lip=.035)
        for s in (-1, 1):
            a, b = A(s * .078, R, zF), A(s * .078, .82, -.735)
            if k.lod == 2: k.bar(a, b, .022, 3, mat=MATTE, col='#8a1a20'); continue
            k.bar(a, b, q(.013, .016), q(6, 4), caps=False, mat=CHROME, col='#d0d2d4'); k.bar(a - A(0, .02, 0), a + (b - a) * .36, .021, q(7, 4), mat=MATTE, col=DK)
            if k.lod == 0: u = np.linspace(0, 1, 41); c = a + (b - a) * (.36 + .50 * u[:, None]); f = nz(b - a); e1 = A(1, 0, 0); e2 = np.cross(f, e1); k.tube(c + .027 * (np.cos(u * 14 * np.pi)[:, None] * e1 + np.sin(u * 14 * np.pi)[:, None] * e2), .0062, 3, caps=False, mat=MATTE, col='#d01822')
            else: k.bar(a + (b - a) * .36, a + (b - a) * .86, .030, 5, caps=False, mat=MATTE, col='#b01620')
        k.box((0, .81, -.735), (.21, .035, .07), q(.008, 0, 0), MATTE, DK); k.bar(hd - ax * .16, hd + ax * .03, .024, q(8, 5, 3), mat=MATTE, col=DK)
        bar = [(-.42, 1.018, -.492), (-.28, 1.047, -.600), (-.13, 1.030, -.700), (0, .955, -.715), (.13, 1.030, -.700), (.28, 1.047, -.600), (.42, 1.018, -.492)]; k.tube(fillet(bar, .06, q(3, 1, 0)), .0125, q(6, 4, 3), mat=CHROME, col='#d4d6d8')
        lamp_round(k, (0, .865, -.845), .082, bezel=CHROME, bcol='#ffffff', depth=.05, n=q(16, 9, 6), shell='black', shellcol=DK)
        if k.lod < 2:
            k.box((0, .745, -.812), (.19, .07, .075), q(.018, 0), MATTE, DK, rx=.35)
            for s in (-1, 1):
                k.pillow((s * .165, .845, -.80), (.115, .050, .052), .7, q(8, 5), q(5, 3), IND, '#ff9a1a'); k.bar((s * .05, .845, -.79), (s * .12, .845, -.80), .012, 4, caps=False, mat=MATTE, col=DK); k.tube([(s * .275, 1.046, -.603), (s * .425, 1.017, -.488)], .0185, q(7, 4), mat=RUBBER, col='#141415')
                k.tube(fillet([(s * .205, 1.042, -.650), (s * .235, 1.13, -.67), (s * .345, 1.225, -.665)], .04, q(3, 1)), .0065, q(5, 3), caps=False, mat=CHROME, col='#c8cacc')
                with k.at((s * .375, 1.275, -.668), rz=-s * .16, rx=-.06): k.box((0, 0, 0), (.098, .165, .022), q(.012, 0), MATTE, DK); k.quad((-.040, -.070, .0125), (.040, -.070, .0125), (.040, .070, .0125), (-.040, .070, .0125), CHROME, '#aeb4b8')
        if k.lod == 0:
            for s in (-1, 1):
                with k.at((s * .047, .985, -.735), rx=-.95): k.lathe([(.040, -.05), (.043, .012), (.036, .018)], 12, axis='z', mat=MATTE, col=DK); k.lathe([(0, .014), (.036, .014)], 12, axis='z', mat=TEX, col='#ffffff', uvs='gauge')
                k.box((s * .235, 1.046, -.632), (.05, .034, .034), .006, MATTE, '#26282a', ry=-s * .60); k.tube([(s * .24, 1.030, -.650), (s * .31, 1.022, -.628), (s * .425, 1.004, -.545)], .0055, 4, caps=False, mat=CHROME, col='#c0c2c4'); k.tube([(s * .26, 1.03, -.62), (s * .12, .98, -.76), (s * .03, .88, -.74)], .005, 3, caps=False, mat=MATTE, col='#111214')
            k.lathe([(0, .055), (.060, .052), (.066, .030)], 12, (0, R, zF), mat=MATTE, col='#8d9194'); k.bar((-.09, R, zF), (.09, R, zF), .010, 6, mat=CHROME, col='#a0a2a4'); k.quad((-.045, .40, zF + .285), (.045, .40, zF + .285), (.055, .24, zF + .325), (-.055, .24, zF + .325), RUBBER, '#141415'); k.quad((.045, .40, zF + .283), (-.045, .40, zF + .283), (-.055, .24, zF + .323), (.055, .24, zF + .323), RUBBER, '#141415')
    # ---- body: shield, side rails, mudguards
    zs0 = lambda y: -.545 - .06 * (y - .36) / .42
    with k.mirror():
        u = np.linspace(0, 1, q(5, 3, 2)); v = np.linspace(.36, .79, q(4, 2, 2)); S_ = np.stack([np.stack([.375 * u, np.full(len(u), y) + .02 * (1 - u ** 2) * (y > .7), zs0(y) + .11 * u ** 2.2], 1) for y in v]); k.grid(S_, PAINT, '#ffffff'); k.grid(S_ + A(0, 0, .012), PAINT, '#ffffff', flip=True)
        k.tube(fillet([(.375, .80, -.49), (.378, .47, -.45), (.392, .335, -.30), (.392, .335, 1.16)], .10, q(4, 1, 0)), .028, q(7, 4, 3), **P0)
        guard(k, zR, R, R + .038, .46, .135, -8, 168, CHROME, '#e8eaec', uv=None, n=q(11, 6, 3), lip=.022); k.bar((0, R, zR), (.44, R, zR), .022, q(6, 4, 3), mat=MATTE, col=DK)
        if k.lod < 2: k.bar((.395, .40, zR), (.46, .515, zR), .010, 4, caps=False, mat=MATTE, col=DK); k.tube(fillet([(.455, .74, .60), (.462, .955, .64), (.462, .965, 1.08)], .05, q(3, 1)), .0125, q(6, 3), mat=CHROME, col='#d4d6d8')
        if k.lod == 0: u = np.linspace(-1, 1, 7); [k.tube(np.stack([np.full(7, .335), .300 + .045 * u ** 2 - .010 * i, zR + u * (.30 - .07 * i)], 1), .020, 4, mat=MATTE, col='#26282a', flat=.22) for i in range(2)]; k.tube([(.46, .50, 1.20), (.46, .40, 1.245)], .045, 4, mat=RUBBER, col='#141415', flat=.16, up=(0, 0, 1))
    boxart = lambda sg, x, z0, z1, y0, y1: k.quad(*[(sg * x, y, z) for y, z in (((y0, z1), (y0, z0), (y1, z0), (y1, z1)) if sg > 0 else ((y0, z0), (y0, z1), (y1, z1), (y1, z0)))], PAINT, '#ffffff', 'boxart', var=4)
    with k.on(sym=False):
        k.box((0, .348, .32), (.76, .022, 1.70), 0, MATTE, '#34383b')
        if k.lod < 2: [k.quad((-.355, .3605, b_), (.355, .3605, b_), (.355, .3605, a_), (-.355, .3605, a_), MATTE, '#7f868a', 'footboard') for a_, b_ in ((.21, .53), (-.50, -.25))]
        bv = q(.010, 0, 0); k.box((0, .528, -.02), (.72, .345, .45), bv, PAINT, '#ffffff'); k.box((0, .538, .845), (.78, .365, .60), bv, PAINT, '#ffffff')
        if k.lod < 2: [boxart(sg, .3615, -.215, .175, .39, .67) for sg in (1, -1)]
        if k.lod == 0: k.box((0, .703, -.02), (.75, .014, .48), 0, PAINT, '#c8c8c8'); k.box((0, .722, .845), (.90, .014, .62), 0, PAINT, '#c8c8c8'); k.box((.18, .56, -.250), (.10, .05, .012), .003, MATTE, DK)
        if k.lod < 2: sm = dict(n=q(14, 8), m=q(6, 4), mat=MATTE, col=RED); k.pillow((0, .752, -.03), (.75, .10, .48), .30, **sm); k.pillow((0, 1.105, .245), (.70, .255, .065), .30, rx=.06, **sm); k.pillow((0, .775, .845), (.93, .11, .60), .28, **sm); k.pillow((0, 1.035, 1.095), (.90, .38, .085), .28, rx=.14, **sm)
        else: k.box((0, .75, -.03), (.74, .09, .46), 0, MATTE, RED); k.box((0, 1.105, .245), (.70, .25, .05), 0, MATTE, RED); k.box((0, .775, .845), (.92, .10, .58), 0, MATTE, RED); k.box((0, 1.03, 1.09), (.90, .38, .07), 0, MATTE, RED)
        k.tube(fillet([(-.355, .64, .235), (-.350, 1.31, .275), (.350, 1.31, .275), (.355, .64, .235)], .09, q(4, 1, 0)), .0145, q(6, 4, 3), caps=False, **P0)
        if k.lod < 2: k.bar((-.352, .955, .255), (.352, .955, .255), .011, q(6, 3), caps=False, **P0)
        # painted rear, lamps, plate, bumper
        k.quad((-.385, .37, 1.150), (.385, .37, 1.150), (.385, .715, 1.150), (-.385, .715, 1.150), GLOSS, '#ffffff', 'rickback', var=2)
        if k.lod < 2: [k.box((s * .425, .655, 1.150), (.055, .115, .035), 0, TAIL, '#ffffff', uv='tailbus') for s in (-1, 1)]; k.tube(fillet([(-.36, .335, 1.10), (-.36, .285, 1.20), (.36, .285, 1.20), (.36, .335, 1.10)], .05, q(3, 1)), .014, q(6, 3), mat=CHROME, col='#c8cacc'); plate(k, 0, .305, 1.218, green=True, w=.30, h=.085)
        if k.lod == 0: k.ball((0, R, zR), (.085, .085, .085), 10, 6, MATTE, '#3a3d40'); k.bar((-.10, R, zR - .02), (-.10, .33, .62), .018, 5, mat=MATTE, col=DK); [k.box((0, .27, z), (.60, .05, .04), 0, MATTE, DK) for z in (.32, -.10)]
    # ---- the hood: steel hoops fan out from the arm rests, tarpaulin sags between them, open to the front
    py, pz = .90, .80; hp = [(130, .985), (111, .945), (92, .905), (71, .84), (46, .60)]; hoops = np.radians([a for a, _ in hp]); rad = curve(*[(np.radians(a), r) for a, r in hp]); nf = q(11, 6, 4); th = np.linspace(hoops[0], hoops[-1], q(17, 9, 5)); E = 2 / 4.6; W = .505
    def sag(t): i = np.clip(np.searchsorted(-hoops, -t, 'right') - 1, 0, 3); f = (hoops[i] - t) / (hoops[i] - hoops[i + 1]); return 1 - (.030 if k.lod < 2 else 0) * np.sin(np.pi * np.clip(f, 0, 1)) ** 1.5
    def hoop(t, f, grow=0.0): x = (W + grow) * np.sin(f) ** E; r = (rad(t) * sag(t) + grow) * np.cos(f) ** E; return np.stack([x, py + r * np.sin(t), pz + r * np.cos(t)], -1)
    ff = np.linspace(0, np.pi / 2, 200); dd = np.linalg.norm(np.diff(hoop(np.full(200, np.radians(95)), ff), axis=0), axis=1); arc = np.r_[0, np.cumsum(dd)] / dd.sum(); fs = np.interp(np.linspace(0, 1, nf) if k.lod else [0, .14, .26, .33, .38, .43, .48, .55, .68, .84, 1.0], arc, ff); TT, FF = np.meshgrid(th, fs, indexing='ij'); uv = k.rect('hood', np.stack([np.interp(FF, ff, arc).ravel(), 1 - .80 * ((hoops[0] - TT) / (hoops[0] - hoops[-1])).ravel()], 1))
    with k.mirror():
        k.grid(hoop(TT, FF), PAINT, '#ffffff', uv=uv, var=3); k.grid(hoop(TT, FF, -.006), INNER, '#7f8aa0', flip=True)
        top = hoop(np.full(nf, th[-1]), fs); bot = np.stack([top[:, 0] * .97, .80 + .10 * np.linspace(0, 1, nf) ** 3, np.full(nf, 1.205)], 1); m = q(4, 2, 2); w_ = np.linspace(0, 1, m)[:, None, None]; C = top[None] * (1 - w_) + bot[None] * w_ + A(0, 0, .02) * np.sin(np.pi * w_); st = np.stack([np.tile(np.interp(fs, ff, arc), m), np.repeat(np.linspace(.20, .005, m), nf)], 1); k.grid(C, PAINT, '#ffffff', uv=k.rect('hood', st), var=3); k.grid(C - A(0, 0, .006), INNER, '#7f8aa0', flip=True)
        if k.lod < 2:
            fh = np.interp(np.linspace(0, 1, q(9, 5)), arc, ff)
            for i, t in enumerate(hoops if k.lod == 0 else hoops[:1]): k.tube(hoop(np.full(len(fh), t), fh, .008 if i == 0 else -.013), .0105 if i == 0 else .008, q(5, 3), caps=False, mat=CHROME, col='#c4c8cc')
        if k.lod == 0: k.lathe([(0, .018), (.030, .014), (.034, -.02)], 10, (W + .006, py, pz), mat=CHROME, col='#b8bcc0'); k.bar((W - .01, py, pz), (.455, .74, .72), .011, 6, mat=CHROME, col='#b8bcc0'); k.bar((W - .01, py + .02, pz), (.455, .74, 1.02), .011, 6, mat=CHROME, col='#b8bcc0')
    return dict(len=2.72, wid=1.10, hei=1.85, cz=.13, wheelbase=1.94, track=.92, wheelR=R, mass=330, **{'class': 'ebike'}, seats=[person_meta(0, .80, -.02, pose='erick'), person_meta(-.215, .83, .85, pose='sitbox'), person_meta(.215, .83, .85, pose='sitbox')], doors=[dict(x=-.62, z=-.35), dict(x=.75, z=.40), dict(x=-.75, z=.40)], head=[[0, .865, -.90]], tail=[[.425, .655, 1.18], [-.425, .655, 1.18]], exhaust=None, cam=dict(dist=4.6, h=1.8), horn='easy',
                steer=dict(p=[0, .92, -.66], a=[float(v) for v in ax]), grips=[[.33, 1.036, -.560], [-.33, 1.036, -.560]], vars=[PLV, [.25, 0, 4, 1], [.125, 0, 4, 7.3], [.125, 0, 3, 5.1]], paints=[0x1560b8, 0x1560b8, 0x17753c, 0x1560b8, 0xb01c26, 0xe0a816, 0x1560b8, 0x0f6a72, 0xb01c26], dirt=-.05)


def cage(k, x, z0, z1, y0, y1, n=6, r=.0075, col='#0f6b3c', cross=2, tilt=0.0):
    """Barred door: a tube frame with uprights and two cross bars."""
    kw = dict(mat=GLOSS, col=col); X = lambda y: x + tilt * (y - y0)
    if k.lod == 2: return
    k.tube(rounded([(z0, y0), (z1, y0), (z1, y1), (z0, y1)], .03, k.q(2, 1)) @ A([0, 0, 1], [0, 1, 0]) + A(x, 0, 0) if not tilt else np.array([(X(b), b, a) for a, b in rounded([(z0, y0), (z1, y0), (z1, y1), (z0, y1)], .03, k.q(2, 1))]), r * 1.6, k.q(6, 3), closed=True, **kw)
    if k.lod == 0:
        for i in range(1, n): z = z0 + (z1 - z0) * i / n; k.bar((X(y0), y0, z), (X(y1), y1, z), r, 4, caps=False, **kw)
        for i in range(1, cross + 1): y = y0 + (y1 - y0) * i / (cross + 1); k.bar((X(y) + .006, y, z0), (X(y) + .006, y, z1), r * 1.1, 4, caps=False, **kw)
    else:
        for i in range(1, 4): z = z0 + (z1 - z0) * i / 4; k.bar((X(y0), y0, z), (X(y1), y1, z), r * 1.3, 3, caps=False, **kw)


def scooter_front(k, zf, R, pv, hy, hz, paint=PAINT, col='#ffffff', w=.26, guardw=.15, tw=.10):
    """Steered half of a three-wheeler: leading arm, mudguard, column and bar."""
    ax = nz(A(0, hy - R, hz - zf))
    with k.on(part=8, sym=False):
        guard(k, zf, R, R + .045, 0, guardw, 8, 172, paint, col, uv=None, lip=.05)
        k.tube(fillet([(tw * .5 + .045, R, zf), (tw * .5 + .05, R + .12, zf + .10), (.02, R + .30, zf + .07)], .05, k.q(3, 1, 0)), .022, k.q(7, 4, 3), mat=MATTE, col='#1c1d1e'); k.bar(A(0, R, zf) + ax * .28, (0, hy - .02, hz), .024, k.q(8, 4, 3), mat=MATTE, col='#1c1d1e')
        if k.lod == 0: k.lathe([(0, .02), (.028, .02), (.028, -.02), (0, -.02)], 8, (tw * .5 + .045, R, zf), mat=CHROME, col='#8a8c8e'); k.tube([(-.07, R + .02, zf + .05), (-.05, R + .26, zf + .10)], .026, 8, mat=MATTE, col='#c9a81c')
        if k.lod < 2:
            k.tube(fillet([(-w, hy + .03, hz + .10), (-w * .55, hy + .04, hz + .02), (0, hy, hz - .01), (w * .55, hy + .04, hz + .02), (w, hy + .03, hz + .10)], .06, k.q(3, 1)), .013, k.q(7, 4), mat=CHROME, col='#9a9c9e'); k.box((0, hy + .035, hz - .01), (.17, .09, .10), .02, MATTE, '#1b1c1d', rx=-.4)
            for s in (-1, 1): k.tube([(s * w * .72, hy + .034, hz + .052), (s * w * 1.02, hy + .03, hz + .104)], .018, k.q(8, 4), mat=RUBBER, col='#141415')
        if k.lod == 0: k.quad((-.05, hy + .062, hz + .040), (.05, hy + .062, hz + .040), (.05, hy + .105, hz - .025), (-.05, hy + .105, hz - .025), GLOSS, '#ffffff', 'gauge')
    return ax


def cng(k):
    R, zF, zR, tw = .212, -1.0, 1.0, .10; q = k.q; GR = '#0f6b3c'; HOOD = '#123d28'; hy, hz = .99, -.75
    for x, z, s in ((0, zF, 2), (-.56, zR, 0), (.56, zR, 0)): k.wheels.append(dict(geo='w', x=x, y=R, z=z, steer=s))
    wheel(k, 'w', R, .115, tw, 'steel', q(20, 10, 7), '#c9ccce'); ax = scooter_front(k, zF, R, None, hy, hz)
    # front cowl
    f = Shell(curve((.28, .40), (.50, .445), (.80, .455), (1.0, .45)), curve((.28, -1.06), (.42, -1.135), (.60, -1.135), (.78, -1.07), (.98, -.93)), .3, .30, .965, rf=.20, rr=.05, bowf=.10, bowr=0, roll=.025, depth=.6, yref=.6)
    fu = q(lines((0, f.k[1], 4), (f.k[1], f.k[2], 6), *f.sz([-.70, -.50], [.6, .6])[:, 0]), lines((0, f.k[1], 2), (f.k[1], f.k[2], 3), f.sz(-.5, .6)[0, 0]), [0, f.k[1], f.k[2], f.sz(-.5, .6)[0, 0]]); fv = q(lines((0, 1, 6), 1.5, 2), lines(0, .5, 1, 2), [0, .5, 1, 2])
    edge = f.side([(-3, .2), (-.50, .2), (-.50, .38), (-.62, .62), (-.60, .80), (-.52, 1.2), (-3, 1.2)], .05 if k.lod < 2 else 9); mouth = f.front(rounded([(-.001, .295), (.13, .295), (.13, .46), (.07, .52), (-.001, .53)], [0, 0, .04, .04, 0], 3)) if k.lod < 2 else None
    ind = f.front(rounded([(.345, .69), (.405, .70), (.400, .775), (.340, .765)], .015, 2)) if k.lod == 0 else None; cw = f.band().intersection(edge); regs = [r for r in (mouth, ind) if r is not None]; stripe = f.front([(-.001, .84), (.6, .84), (.6, .875), (-.001, .875)]).union(f.side([(-1.2, .84), (-.3, .84), (-.3, .875), (-1.2, .875)])).intersection(cw) if k.lod < 2 else None
    # rear tub
    b = Shell(curve((.30, .60), (.42, .645), (.62, .655), (.95, .65)), -.02, curve((.28, 1.33), (.40, 1.395), (.62, 1.405), (.93, 1.375)), .30, .93, rf=.02, rr=.13, bowr=.03, roll=.018, disp=bump_lines((.80, 0, .008), (.55, .1, .0), [(zR, R)], .27, .012, (-9, -8, 8, 9)) if k.lod < 2 else None, yref=.6, depth=.4)
    ub = b.sz(.41, .6)[0, 0]; bu = q(lines(ub, (ub, b.k[3], 7), (b.k[3], b.k[4], 5), (b.k[4], b.U, 4))[1:], lines(ub, b.sz(.8, .6)[0, 0], b.k[3], (b.k[3], b.k[4], 3), b.U), [ub, b.k[3], b.k[4], b.U]); bv = q(lines((0, 1, 5), 1.5, 2), [0, .5, 1, 2], [0, 1, 2]); bu = np.asarray(bu); bu = bu[bu >= ub - 1e-6]
    ar = b.side(arch(zR, R + .01, .275, q(18, 8, 4), .3), .2); body = b.band(0, 2, ub); door = b.rear(rounded([(-.001, .40), (.36, .40), (.36, .80), (-.001, .80)], [0, .03, .03, 0], 3)); tl = b.rear(rounded([(.47, .60), (.545, .60), (.545, .80), (.47, .80)], .012, 1)); lv = [b.rear([(.05, y), (.31, y), (.31, y + .016), (.05, y + .016)]) for y in (.44, .475, .51, .545)] if k.lod == 0 else []
    # canopy and glass
    h = Shell(curve((.90, .640), (1.30, .640), (1.55, .615), (1.8, .57)), curve((.90, -.965), (1.30, -.80), (1.62, -.665), (1.8, -.60)), curve((.90, 1.375), (1.3, 1.365), (1.6, 1.33), (1.8, 1.28)), .92, curve((-.8, 1.62), (-.4, 1.70), (.3, 1.745), (.9, 1.735), (1.4, 1.66)), rf=.17, rr=.16, bowf=.07, bowr=.04, roll=curve((-.8, .06), (0, .14), (1.0, .15), (1.4, .13)), depth=.6, yref=1.3, tap=lambda z, y: 1 - (1 - sstep(-1.0, -.30, z)) * (.29 - .17 * sstep(.92, 1.6, y)))
    hu = q(lines((0, h.k[1], 4), (h.k[1], h.k[2], 5), (h.k[2], h.k[3], 9), (h.k[3], h.k[4], 5), (h.k[4], h.U, 4)), lines((0, h.k[1], 2), h.k[2], (h.k[2], h.k[3], 4), (h.k[3], h.k[4], 2), h.U), [0, h.k[1], h.k[2], h.k[3], h.k[4], h.U]); hv = q(lines((0, 1, 4), (1, 2, 5)), [0, 1, 1.5, 2], [0, 1, 2])
    ws = h.front(rounded([(-.001, .985), (.395, .985), (.455, 1.585), (-.001, 1.60)], [0, .05, .06, 0], q(3, 1, 0)) if k.lod < 2 else [(-.001, .985), (.395, .985), (.455, 1.585), (-.001, 1.60)], q(.07, .3, 9)); op = h.side(rounded([(-.72, .86), (.60, .86), (.60, 1.50), (-.60, 1.50)], [0, 0, .06, .05], q(3, 1, 0)) if k.lod < 2 else [(-.72, .86), (.60, .86), (.60, 1.50), (-.60, 1.50)], q(.07, .3, 9)); front = h.band(-.1, 2.1, 0, h.sz(-.60, 1.3)[0, 0]); rw = h.rear(rounded([(-.001, 1.10), (.30, 1.10), (.30, 1.36), (-.001, 1.36)], [0, .05, .05, 0], 3), .1) if k.lod < 2 else None
    skin = h.band().difference(unary_union([ws, op, front.intersection(h.band(-.1, 1.0))] + ([rw] if rw is not None else []))); posts = h.band().intersection(front.intersection(h.band(-.1, 1.0))).difference(ws).difference(op)
    with k.mirror():
        f.fill(k, cw.difference(unary_union(regs + ([stripe] if stripe is not None else []))) if k.lod < 2 else cw, fu, fv, rim=[(cw, .03, PAINT, '#ffffff')] if k.lod == 0 else None)
        if k.lod < 2: f.fill(k, stripe, fu, fv, GLOSS, '#e9b51e'); f.fill(k, f.band(0, 1).intersection(edge), fu[::2], [0, 1], MATTE, '#0d2a1a', off=-.02, flip=True)
        if ind is not None: f.fill(k, ind, fu, fv, IND, '#f59a1c', off=.008, rim=(ind, .01, MATTE, '#111111'))
        two = b.side([(-.5, .30), (3, .30), (3, .455), (-.5, .455)], 9).union(b.band(0, .25)) if k.lod < 2 else None
        cut = unary_union([ar, tl] + lv + [b._line(np.array(door.exterior.coords), .003)]) if k.lod == 0 else unary_union([ar, tl]) if k.lod == 1 else None
        b.fill(k, body if cut is None else body.difference(cut), bu, bv, rim=[(ar, .05, PAINT, '#ffffff')] if k.lod == 0 else None)
        if k.lod == 0: b.fill(k, b._line(np.array(door.exterior.coords), .003).intersection(body), bu, bv, MATTE, '#050505', off=-.006); [b.fill(k, g, bu, bv, MATTE, '#040404', off=-.02, rim=(g, .02, PAINT, '#ffffff')) for g in lv]
        b.fill(k, tl, bu, bv, TAIL, '#ffffff', off=q(.012, .004, .02), uvf=boxuv(k, 'tailbus', tl), rim=(tl, .014, MATTE, '#141414') if k.lod == 0 else None)
        if k.lod < 2: b.fill(k, b.band(0, 1, ub), bu[::2] if k.lod == 0 else bu, [0, 1], MATTE, '#0d2a1a', off=-.03, flip=True); well(k, b, zR, R + .01, .275, .42)
        h.fill(k, skin, hu, hv, MATTE, HOOD, rim=[(op, .02, MATTE, HOOD)] if k.lod == 0 else None); h.fill(k, posts, hu, hv, PAINT); h.fill(k, posts, hu, hv, MATTE, '#0d2a1a', off=-.02, flip=True) if k.lod < 2 else None; lid(k, h.ring(np.linspace(0, h.U, q(50, 20, 8))), crown(h, np.linspace(0, h.U, 100), .035), q(lines((0, .5, 3)), [0, .5], [0, .5]), q(lines((-.7, 1.35, 8)), [-.7, 0, .7, 1.35], [-9, 9]), MATTE, HOOD)
        if k.lod < 2: h.fill(k, skin.intersection(h.band(0, 1.9)), hu[::2] if k.lod == 0 else hu, q([0, 1, 1.5, 2], [0, 1, 2]), MATTE, '#3d4a42', off=-.014, flip=True); lid(k, h.ring(np.linspace(0, h.U, 20)), crown(h, np.linspace(0, h.U, 100), .035), [0, .5], [-.7, .3, 1.35], MATTE, '#3d4a42', flip=True, off=-.014)
        h.fill(k, ws, hu, hv, GLASS, '#ffffff', off=q(-.004, -.004, .02))
        if k.lod < 2: h.fill(k, h.grow(ws, .016).difference(ws), hu, hv, MATTE, '#0b0b0c', off=.006)
        if rw is not None: h.fill(k, rw, hu, hv, GLASS, '#ffffff', off=-.004); h.fill(k, h.grow(rw, .014).difference(rw), hu, hv, MATTE, '#0b0b0c', off=.004)
        if k.lod == 0:  # seams over the bows
            for z in (-.30, .16, .62, 1.05): h.fill(k, h.sline([(z, 1.51 if z < .60 else .95), (z, 1.58)], .008), hu, hv, MATTE, '#0c2b1b', off=.005); r = h.S(np.full(9, h.sz(z, 1.55)[0, 0]), np.linspace(1, 2, 9), .004); G = crown(h, np.linspace(0, h.U, 60), .035); xs = np.linspace(r[-1, 0], 0, 6)[1:]; k.tube(np.concatenate([r, np.stack([xs, G(xs, np.full(5, r[-1, 2])) + .004, np.full(5, r[-1, 2])], 1)]), .011, 4, caps=False, mat=MATTE, col='#0c2b1b', flat=.45)
        # frame posts and cages
        kw = dict(mat=GLOSS, col=GR); k.tube([(.600, .33, -.06), (.620, .92, -.06), (.600, 1.50, -.09)], .016, q(7, 4, 3), **kw); k.bar((.640, .34, .425), (.625, 1.52, .425), .016, q(7, 4, 3), **kw)
        with k.on(part=14): cage(k, .645, -.03, .405, .37, 1.47, 5, col=GR); k.lod == 0 and k.box((.662, .93, .36), (.018, .10, .035), .004, MATTE, '#20302a') # passenger doors, hinged at the middle post
        with k.on(part=10): cage(k, .600, -.545, -.10, .42, .98, 4, col=GR, cross=1); k.lod == 0 and k.box((.618, .90, -.135), (.018, .035, .08), .004, MATTE, '#20302a')
        k.quad((.56, .32, -.04), (.56, .32, .10), (.56, .33, .10), (.56, .33, -.04), GLOSS, GR) if False else None
        if k.lod < 2: k.tube(fillet([(.44, .33, -.86), (.60, .33, -.50), (.655, .335, -.05), (.655, .335, .70)], .1, q(3, 1)), .017, q(6, 3), mat=GLOSS, col=GR)
        if k.lod == 0: mirror_car(k, (.70, 1.24, -.86), (.13, .10, .045), '#151515', MATTE, (.50, 1.12, -.80)); k.bent([(0, .36, 1.47), (.30, .36, 1.47), (.56, .36, 1.44), (.60, .36, 1.28)], .08, .017, 7, 2, mat=GLOSS, col=GR); k.bent([(0, .47, 1.47), (.24, .47, 1.47), (.26, .36, 1.47)], .05, .013, 6, 2, mat=GLOSS, col=GR); k.bent([(0, .34, -1.21), (.26, .34, -1.19), (.42, .34, -1.05), (.46, .34, -.90)], .1, .016, 7, 2, mat=GLOSS, col=GR)
    with k.on(sym=False):
        lamp_round(k, (0, .705, -1.150), .088, depth=.09, shell=None, n=q(20, 10, 6)); 
        if k.lod == 0: k.lathe([(.098, -.02), (.112, .02), (.128, .10)][::-1], 20, (0, .705, -1.148), 'z', PAINT, '#ffffff', deg=60); k.box((0, .535, -1.232), (.16, .02, .012), .003, CHROME, '#ffffff'); wiper(k, (.12, .965, -.955), ((.02, 1.03, -.945), (.13, 1.50, -.735)))
        # floor, bulkhead, seats
        k.prism([(-.40, -1.0), (.40, -1.0), (.60, -.45), (.62, .10), (.62, .70), (.44, .72), (.44, 1.32), (-.44, 1.32), (-.44, .72), (-.62, .70), (-.62, .10), (-.60, -.45)], 'y', .285, .325, MATTE, '#17201b'); k.quad((-.62, .325, .43), (.62, .325, .43), (.62, .64, .43), (-.62, .64, .43), GLOSS, GR); q_ = k.chunks[-1]; q_['N'] = -q_['N']; q_['T'] = q_['T'][:, ::-1]
        if k.lod < 2:
            k.pillow((0, .665, .70), (1.18, .13, .58), .22, q(16, 8), q(6, 4), MATTE, '#1b1b1d'); k.pillow((0, .98, 1.06), (1.18, .60, .12), .22, q(16, 8), q(6, 4), MATTE, '#1b1b1d', rx=.18); k.box((0, .47, -.28), (.34, .30, .30), .02, GLOSS, GR); k.pillow((0, .640, -.28), (.50, .11, .36), .3, q(12, 6), q(6, 4), MATTE, '#1b1b1d'); k.pillow((0, .87, -.06), (.44, .26, .06), .35, q(12, 6), q(6, 4), MATTE, '#1b1b1d')
            for y in (1.06, 1.60): k.bar((-.61, y, .01), (.61, y, .01), .012, q(6, 3), mat=GLOSS, col=GR)
            for i in range(q(11, 4)): x = -.55 + i * 1.10 / (q(11, 4) - 1); k.bar((x, 1.06, .01), (x, 1.60, .01), .006, q(4, 3), caps=False, mat=GLOSS, col=GR)
        plate(k, 0, .87, 1.408, green=True, w=.34, h=.09); 
        if k.lod < 2: k.quad((-.42, 1.40, 1.366), (.42, 1.40, 1.366), (.42, 1.585, 1.338), (-.42, 1.585, 1.338), PAINT, '#ffffff', 'cngtext') if False else None; k.quad((-.33, .58, 1.412), (.33, .58, 1.412), (.33, .80, 1.408), (-.33, .80, 1.408), PAINT, '#ffffff', 'cngtext')
    k.doors = [dict(h=[.60, -.545, 1.25], l=.445, p=[.62, .90, -.14]), dict(h=[.645, -.03, 1.25], l=.435, p=[.665, .93, .36])]
    return dict(len=2.70, wid=1.32, hei=1.80, wheelbase=2.0, track=1.12, wheelR=R, mass=420, **{'class': 'cng'}, seats=[person_meta(0, .69, -.27, pose='drive'), person_meta(-.36, .72, .72), person_meta(.0, .72, .72), person_meta(.36, .72, .72)], doors=[dict(x=.75, z=-.32), dict(x=-.75, z=.18), dict(x=.75, z=.18)], head=[[0, .705, -1.2]], tail=[[.51, .70, 1.42], [-.51, .70, 1.42]], exhaust=[-.35, .27, 1.40], cam=dict(dist=4.6, h=1.75), horn='cng',
                steer=dict(p=[0, hy, hz], a=[float(v) for v in ax]), grips=[[.26, hy + .03, hz + .10], [-.26, hy + .03, hz + .10]], vars=[PLV], paints=[0x0f7a42, 0x0f7a42, 0x116b3c, 0x0e8046, 0x146f41])


def bike(k):
    R, zF, zR = .302, -.665, .665; q = k.q; SM = '#8a8d90'; BK = '#17181a'; hb = A(0, .70, -.455); ax = nz(A(0, .899, .438)); n = q(7, 4, 3)
    k.wheels += [dict(geo='f', x=0, y=R, z=zF, steer=2), dict(geo='r', x=0, y=R, z=zR, steer=0)]; rim_moto(k, 'f', R, .222, .088); rim_moto(k, 'r', R, .222, .108)
    # ---- fork, bar, lamp: turns
    with k.on(part=8, sym=True):
        lo, hi = A(.088, R, zF + .02), A(.088, .905, -.375); m = lo + (hi - lo) * .48; k.bar(lo - A(0, .03, .01), m, .027, q(8, 5, 3), mat=GLOSS, col='#2c2e30'); k.bar(m, hi, .0185, q(8, 4, 3), mat=CHROME, col='#d8dadb')
        if k.lod < 2:
            bar = fillet([(0, .965, -.350), (.10, .985, -.355), (.24, 1.065, -.345), (.36, 1.055, -.245)], .06, q(3, 1)); k.tube(bar, .012, q(7, 4), mat=CHROME, col='#3a3c3e'); e = bar[-1]; d = nz(bar[-1] - bar[-2]); k.tube([e - d * .125, e + d * .004], .0185, q(8, 4), mat=RUBBER, col='#131314')
        if k.lod == 0:
            k.box(tuple(e - d * .155), (.05, .042, .045), .008, MATTE, BK); k.tube(fillet([tuple(e - d * .15 + A(0, -.01, -.03)), tuple(e - d * .10 + A(.03, -.012, -.062)), tuple(e + d * .0 + A(.0, -.02, -.070))], .03, 3), .0055, 5, mat=CHROME, col=SM)
            k.tube(fillet([tuple(e - d * .15 + A(0, .02, 0)), (.265, 1.16, -.31), (.315, 1.205, -.325)], .03, 3), .006, 5, mat=MATTE, col=BK); k.pillow((.33, 1.225, -.325), (.135, .088, .035), .6, 10, 5, MATTE, BK); k.lathe([(0, .016), (.5, .016)], 12, (.33, 1.225, -.325), 'z', CHROME, '#9aa0a4', scale=(.118, .072))
            k.tube([(.09, .80, -.475), (.165, .80, -.485)], .008, 5, mat=MATTE, col=BK); k.pillow((.185, .80, -.490), (.055, .045, .075), .8, 8, 5, IND, '#f59a1c')
    with k.on(part=8, sym=False):
        if k.lod < 2:
            k.box((0, .725, -.462), (.21, .032, .06), .008, GLOSS, BK, rx=-.45); k.box((0, .880, -.385), (.22, .030, .06), .008, GLOSS, BK, rx=-.45); k.lathe([(0, .02), (.05, .016), (.055, -.03), (0, -.035)], q(14, 7), (-.055, .955, -.44), 'z', MATTE, BK) if False else None
        body_loft(k, [(-.60, .795, .055, .050, .055, .7), (-.575, .80, .092, .090, .080, .75), (-.52, .815, .108, .120, .090, .75), (-.45, .845, .100, .110, .085, .8), (-.40, .865, .07, .07, .06, .9)][::q(1, 2, 2)]); lamp_round(k, (0, .800, -.612), .076, depth=.05, n=q(18, 9, 6), bezel=MATTE, bcol=BK)
        if k.lod == 0: k.pillow((0, .955, -.405), (.20, .035, .11), .45, 12, 5, MATTE, BK, rx=.55); k.quad((-.085, .938, -.372), (.085, .938, -.372), (.085, .985, -.445), (-.085, .985, -.445), GLOSS, '#ffffff', 'gauge')
        guard(k, zF, R, R + .030, 0, .125, 20, 146, PAINT, '#ffffff', uv=None, lip=.030)
        if k.lod == 0: k.box((.075, R + .09, zF + .10), (.035, .10, .055), .010, MATTE, '#b3401c', rx=.4); [k.bar((s * .085, R + .15, zF + .055), (s * .058, R + .315, zF + .05), .007, 5, mat=MATTE, col=BK) for s in (1, -1)]
    # ---- tank, seat, tail
    body_loft(k, [(-.43, .80, .075, .06, .07, .75), (-.38, .81, .125, .105, .09, .72), (-.28, .815, .155, .135, .10, .70), (-.15, .81, .150, .130, .09, .72), (-.03, .80, .118, .085, .07, .75), (.05, .79, .085, .045, .05, .8)] if k.lod < 2 else [(-.43, .80, .09, .06, .07, .75), (-.25, .815, .15, .13, .10, .7), (.05, .79, .085, .045, .05, .8)])
    body_loft(k, [(-.06, .815, .075, .035, .04, .6), (.05, .805, .100, .030, .04, .5), (.20, .800, .128, .030, .05, .45), (.36, .815, .130, .040, .05, .45), (.42, .845, .122, .045, .06, .45), (.60, .865, .105, .040, .05, .5), (.74, .885, .070, .025, .04, .6)] if k.lod < 2 else [(-.06, .815, .075, .035, .04, .6), (.30, .81, .13, .035, .05, .45), (.74, .885, .07, .03, .04, .6)], mat=MATTE, col='#141416')
    body_loft(k, [(.22, .745, .105, .045, .07, .6), (.45, .775, .110, .055, .07, .55), (.70, .835, .085, .045, .05, .6), (.86, .875, .050, .025, .03, .7)] if k.lod < 2 else [(.2, .745, .105, .05, .07, .6), (.86, .875, .05, .025, .03, .7)])
    kw = dict(mat=GLOSS, col='#1b1c1e')
    with k.mirror():
        if k.lod < 2:
            k.prism([(-.40, .80), (-.30, .70), (-.10, .60), (.02, .66), (-.02, .74), (-.24, .82)], 'x', .125, .168, PAINT, '#ffffff', bevel=.012 if k.lod == 0 else 0)
            k.prism([(.03, .68), (.30, .66), (.38, .73), (.22, .755), (.06, .75)], 'x', .085, .118, PAINT, '#e4e4e4', bevel=.01 if k.lod == 0 else 0)
            k.quad((.1695, .635, -.02), (.1695, .665, -.34), (.1695, .79, -.34), (.1695, .76, -.02), PAINT, '#ffffff', 'stickers') if k.lod == 0 else None
            k.bar((.098, .36, .62), (.105, .70, .50), .030, q(9, 5), mat=MATTE, col='#c4182a') if False else None
            k.tube([(.075, R, zR), (.085, .40, .12)], .020, q(6, 4), **kw); k.tube([(.105, R + .03, zR - .02), (.112, .66, zR - .14)], .009, 5, mat=CHROME, col=SM)
            if k.lod == 0: k.lathe([(.020, 0), (.030, .01), (.030, .20), (.020, .21)][::-1], 9, (.110, .37, .585), 'y', CHROME, '#c9402a') if False else [k.lathe([(.017, -.008), (.030, 0), (.017, .008)][::-1], 9, tuple(A(.107, .40, .62) + A(.004, .19, -.10) * i / 7), 'y', CHROME, '#c4242a') for i in range(8)]
            k.tube(fillet([(.06, .74, .30), (.12, .84, .50), (.115, .90, .78), (.0, .915, .86)], .06, q(3, 1)), .011, q(6, 4), mat=CHROME, col='#d0d2d4')
            k.bar((.06, .35, .02), (.20, .365, .03), .010, 5, mat=CHROME, col=SM); k.box((.215, .368, .03), (.075, .022, .035), .005, RUBBER, '#141415')
        if k.lod == 0:
            k.bar((.07, .40, .52), (.155, .42, .52), .008, 5, mat=CHROME, col=SM); k.box((.165, .43, .52), (.06, .018, .03), .004, RUBBER, '#141415'); k.tube([(.05, .775, .86), (.115, .775, .885)], .007, 5, mat=MATTE, col=BK); k.pillow((.135, .775, .890), (.05, .042, .07), .8, 8, 5, IND, '#f59a1c')
            k.tube(fillet([(.0, .30, -.30), (.20, .33, -.27), (.235, .50, -.24), (.20, .66, -.26), (.03, .71, -.30)], .07, 3), .011, 6, mat=CHROME, col='#d0d2d4')
    with k.on(sym=False):
        k.tube([hb - ax * .03, hb + ax * .19], .032, q(9, 5, 3), **kw); k.tube(fillet([tuple(hb + ax * .10), (0, .73, -.02), (0, .72, .30), (0, .80, .74)], .08, q(2, 1, 0)), .022, n, **kw); k.tube(fillet([tuple(hb + ax * .0), (0, .42, -.30), (0, .30, -.12)], .08, q(2, 1, 0)), .024, n, **kw)
        # engine: cases, finned barrel, head, pipe
        k.box((0, .345, -.01), (.20, .19, .32), .035, MATTE, '#5d6164'); k.box((0, .43, .08), (.17, .12, .16), .03, MATTE, '#4a4d50')
        if k.lod == 0:
            for s in (1, -1): k.lathe([(0, .022), (.062, .018), (.078, 0), (.078, -.02)], 16, (0, .335, -.03), 'x', MATTE, '#74787b') if s > 0 else None; k.lathe([(0, .016), (.05, .014), (.066, -.004), (.066, -.02)], 14, (s * .108, .335, -.055 if s > 0 else -.02), 'x', MATTE, '#7d8184') if s > 0 else None
            for i in range(7): k.box((0, .435 + i * .021, -.125 - i * .009), (.155, .008, .135), .0, MATTE, '#33363a', rx=-.4)
            k.box((0, .49, -.14), (.10, .17, .09), .01, MATTE, '#2b2d30', rx=-.4); k.box((0, .605, -.185), (.13, .06, .13), .012, MATTE, '#44484b', rx=-.4); k.box((-.02, .60, .02), (.08, .09, .16), .02, MATTE, BK); k.box((0, .60, .18), (.13, .16, .15), .02, MATTE, BK)
        elif k.lod == 1: k.box((0, .52, -.15), (.15, .22, .14), .01, MATTE, '#33363a', rx=-.4)
        else: k.box((0, .52, -.05), (.14, .24, .34), 0, MATTE, '#2b2d30')
        k.tube(fillet([(.03, .57, -.25), (.05, .48, -.34), (.07, .25, -.24), (.115, .23, .05), (.135, .27, .26)], .08, q(4, 1, 0)), .019, q(8, 4, 3), mat=CHROME, col='#8a8078'); k.tube([(.135, .27, .24), (.145, .30, .34), (.155, .36, .74), (.156, .368, .78)], [.026, .044, .050, .030], q(12, 6, 4), mat=GLOSS, col='#1b1c1e'); 
        if k.lod == 0: k.tube([(.158, .345, .44), (.166, .372, .70)], [.040, .044], 10, mat=CHROME, col='#c4c6c8', flat=.9) if False else None; k.lathe([(0, .0), (.020, .0), (.022, -.01)], 8, (.156, .368, .784), 'z', MATTE, '#050505'); k.box((-.098, .345, .40), (.012, .05, .50), .004, MATTE, BK, rx=-.08); k.tube([(-.08, .27, .10), (-.17, .06, .02)], .009, 5, mat=CHROME, col=SM)
        # rear mudguard, lamp, plate
        k.prism([(.70, .845), (.90, .835), (1.02, .60), (1.005, .595), (.88, .79), (.70, .80)], 'x', -.055, .055, MATTE, BK); k.pillow((0, .845, .905), (.12, .065, .06), .55, q(12, 6, 4), q(6, 4, 3), TAIL, '#c4141f'); plate(k, 0, .705, 1.012, rx=.40, w=.21, h=.12)
        guard(k, zR, R, R + .035, 0, .13, 60, 128, MATTE, BK, uv=None, lip=.025) if k.lod < 2 else None
    return dict(len=2.02, wid=.80, hei=1.12, wheelbase=1.33, track=0, wheelR=R, mass=135, **{'class': 'moto'}, seats=[person_meta(0, .84, .16, pose='moto'), person_meta(0, .905, .52)], doors=[dict(x=-.55, z=.10)], head=[[0, .80, -.62]], tail=[[0, .845, .94]], exhaust=[.156, .368, .80], cam=dict(dist=3.9, h=1.5), horn='moto', steer=dict(p=[0, .70, -.455], a=[float(v) for v in ax]), grips=[[.33, 1.057, -.27], [-.33, 1.057, -.27]], pegs=[[.215, .38, .03], [-.215, .38, .03]], vars=[PLV], paints=[0xa3141f, 0x16181b, 0x1c3f8a, 0x2a2d30, 0xa3141f, 0x5a5e62])


def bicycle(k):
    R, zF, zR = .345, -.555, .555; bb = A(0, .285, -.03); sy, sz = .885, .335; q = k.q; col = '#1c2430'
    k.wheels += [dict(geo='w', x=0, y=R, z=zF, steer=2), dict(geo='w', x=0, y=R, z=zR, steer=0)]; spoked(k, 'w', R); roadster_front(k, zF, R, col, 1.12, deco=False); trike_frame(k, zF, R, zR, sy, sz, bb, col, double=False); saddle(k, sy, sz); cranks(k, bb[1], bb[2]); chain_loop(k, bb[2], bb[1], .092, zR, R, .04, .055); n = q(6, 4, 3)
    with k.mirror(): k.tube([(.02, .285, .0), (.055, R, zR)], .010, n, mat=GLOSS, col=col); k.tube([(.02, .75, sz - .04), (.055, R, zR)], .0085, n, mat=GLOSS, col=col); k.tube([(.055, R, zR), (.065, .72, zR + .06)], .005, q(5, 3, 3), mat=CHROME, col=NICKEL); k.tube([(.065, .74, .37), (.065, .735, .82)], .006, q(5, 3, 3), mat=CHROME, col=NICKEL)
    with k.on(sym=False):
        guard(k, zR, R, R + .024, 0, .060, -8, 150, uv=None, mat=GLOSS, col=col); [k.bar((-.065, .738, z), (.065, .738, z), .005, 4, mat=CHROME, col=NICKEL) for z in np.linspace(.40, .80, q(4, 2, 1))]; k.ball((0, .46, zR + .362), (.024, .024, .014), q(8, 5, 4), q(4, 3, 3), TAIL, '#c4141f')
        if k.lod == 0: k.box((-.095, .30, .13), (.05, .02, .06), .004, MATTE, '#111111') if False else None; k.tube([(-.05, .30, .50), (-.062, .345, .775)], .008, 5, mat=CHROME, col=NICKEL)  # stand, folded up along the wheel
    return dict(len=1.80, wid=.60, hei=1.08, wheelbase=1.11, track=0, wheelR=R, mass=18, **{'class': 'pedal'}, seats=[person_meta(0, .885, .355, pose='pedal')], doors=[dict(x=-.5, z=.2)], head=[[0, .90, -.45]], tail=[[0, .46, .93]], exhaust=None, cam=dict(dist=3.7, h=1.5), horn='bell', steer=dict(p=[0, .74, zF + .195], a=[0, .927, .375]), crank=dict(y=float(bb[1]), z=float(bb[2]), r=.17, ratio=.42), grips=[[.285, 1.09, -.115], [-.285, 1.09, -.115]], vars=[PLV], paints=[0x1c2430])


def vanrick(k):
    """Flatbed rickshaw van: a rickshaw front pulling a plank bed."""
    R, zF, zR = .355, -.80, .80; q = k.q; bb = A(0, .30, -.27); sy, sz = .90, .115; col = '#5a2a1c'; n = q(6, 4, 3); kw = dict(mat=GLOSS, col=col)
    for x, z, s in ((0, zF, 2), (-.42, zR, 0), (.42, zR, 0)): k.wheels.append(dict(geo='w', x=x, y=R, z=z, steer=s))
    spoked(k, 'w', R); roadster_front(k, zF, R, col, 1.12, deco=False); trike_frame(k, zF, R, zR, sy, sz, bb, col); saddle(k, sy, sz); cranks(k, bb[1], bb[2]); chain_loop(k, bb[2], bb[1], .092, zR, R, .042, .055)
    with k.mirror():
        k.bar(bb + A(.03, .02, .02), (.10, R + .02, zR), .015, n, **kw); k.tube(fillet([(.014, .73, .08), (.05, .68, .10), (.26, .62, .20), (.26, .62, 1.55)], .06, q(3, 1, 0)), .017, n, **kw); k.bar((0, R, zR), (.48, R, zR), .016, n, mat=CHROME, col='#7d8082')
        if k.lod < 2: k.bar((.26, .62, zR - .20), (.24, R, zR), .013, n, **kw); k.bar((.26, .62, zR + .20), (.24, R, zR), .013, n, **kw)
        k.box((.49, .765, .87), (.045, .075, 1.46), .006, MATTE, '#6b4a2a')
        if k.lod == 0: k.bar((.505, .70, .30), (.505, .70, 1.45), .012, 6, **kw); [k.bar((.505, .70, z), (.505, .80, z), .010, 5, **kw) for z in (.30, .87, 1.45)]; k.lathe([(0, .010), (.022, .008), (.026, -.004)], 10, (.40, .70, 1.612), 'z', TAIL, '#c4141f')
    with k.on(sym=False):
        for i in range(q(8, 1)): w = .96 / q(8, 1); k.box((-.48 + w * (i + .5), .745, .87), (w - .008, .026, 1.44), .003 if k.lod == 0 else 0, TEX, '#ffffff'); c = k.chunks[-1]; t = (c['P'][:, 2] - .15) / 1.44; x = (c['P'][:, 0] + .48) / .96; c['UV'] = k.rect('wood', np.clip(np.stack([t, x], 1), 0, 1))
        for z in (.18, .62, 1.10, 1.56)[::q(1, 3)]: k.box((0, .70, z), (.92, .06, .05), 0, MATTE, '#5a3c22')
        k.box((0, .765, 1.595), (1.02, .075, .035), .006, MATTE, '#6b4a2a')
        if k.lod == 0: g = np.random.default_rng(3); [k.pillow((x, .83 + .13 * (i > 2), z), (.44, .20, .62), .42, 10, 6, MATTE, c, ry=g.uniform(-.1, .1)) for i, (x, z, c) in enumerate(((-.24, .62, '#b7a27a'), (.24, .60, '#a8946c'), (-.22, 1.24, '#c0ad86'), (0, .72, '#b09a70')))]
        elif k.lod == 1: k.pillow((0, .86, .80), (.92, .26, 1.0), .3, 8, 4, MATTE, '#b09a70')
        else: k.box((0, .86, .80), (.90, .22, 1.0), 0, MATTE, '#b09a70')
    return dict(len=2.75, wid=1.04, hei=1.05, cz=.1, wheelbase=1.60, track=.84, wheelR=R, mass=80, **{'class': 'pedal'}, seats=[person_meta(0, .90, .13, pose='pedal'), person_meta(-.32, .78, 1.40, 3.14)], doors=[dict(x=-.55, z=-.05)], head=[[0, .90, -.66]], tail=[[.40, .70, 1.62], [-.40, .70, 1.62]], exhaust=None, cam=dict(dist=4.4, h=1.6), horn='bell', steer=dict(p=[0, .74, zF + .195], a=[0, .927, .375]), crank=dict(y=float(bb[1]), z=float(bb[2]), r=.17, ratio=.45), grips=[[.285, 1.09, -.36], [-.285, 1.09, -.36]], vars=[PLV], paints=[0x7a5430], dirt=.1)


def easybike(k):
    """Battery rickshaw: fibre nose, wide windscreen, flat roof on posts, two benches face to face."""
    R, zF, zR = .235, -1.02, 1.02; q = k.q; hy, hz = .98, -.77; FR = '#c9ccce'
    for x, z, s in ((0, zF, 2), (-.44, zR, 0), (.44, zR, 0)): k.wheels.append(dict(geo='w', x=x, y=R, z=z, steer=s))
    wheel(k, 'w', R, .13, .09, 'steel', q(20, 10, 7), '#d3d5d6'); ax = scooter_front(k, zF, R, None, hy, hz, w=.27)
    f = Shell(curve((.30, .33), (.50, .42), (.80, .455), (1.02, .45)), curve((.30, -1.10), (.45, -1.24), (.62, -1.27), (.80, -1.17), (1.02, -.95)), .3, .32, 1.0, rf=.26, rr=.05, bowf=.14, roll=.03, depth=.7, yref=.65)
    fe = f.sz(-.52, .65)[0, 0]; fu = q(lines((0, f.k[1], 4), (f.k[1], f.k[2], 6), f.sz(-.70, .65)[0, 0], fe), lines((0, f.k[1], 2), (f.k[1], f.k[2], 3), fe), [0, f.k[1], f.k[2], fe]); fv = q(lines((0, 1, 6), 1.5, 2), lines(0, .5, 1, 2), [0, .5, 1, 2]); edge = f.side([(-3, .2), (-.52, .2), (-.52, .40), (-.60, .62), (-.58, .84), (-.52, 1.2), (-3, 1.2)], q(.05, .2, 9))
    lamp = f.mix([('f', .20, .66), ('f', .34, .645), ('s', -.92, .70), ('s', -.84, .80), ('f', .36, .80), ('f', .22, .755)]); lamp = f.grow(f.grow(lamp, -.012), .012) if k.lod == 0 else lamp; mouth = f.front(rounded([(-.001, .32), (.10, .32), (.10, .50), (.05, .56), (-.001, .57)], [0, 0, .03, .03, 0], 3)) if k.lod < 2 else Polygon(); gr = f.front(rounded([(-.001, .70), (.13, .70), (.11, .755), (-.001, .76)], [0, .01, .01, 0], 2)) if k.lod == 0 else Polygon(); cw = f.band().intersection(edge)
    b = Shell(curve((.30, .47), (.42, .50), (.62, .51), (.86, .505)), .40, curve((.28, 1.44), (.42, 1.50), (.62, 1.505), (.86, 1.47)), .31, .84, rf=.02, rr=.12, bowr=.03, roll=.018, yref=.6, depth=.4); ub = b.sz(.50, .6)[0, 0]; bu = q(lines((ub, b.k[3], 6), (b.k[3], b.k[4], 5), (b.k[4], b.U, 3)), lines((ub, b.k[3], 2), (b.k[3], b.k[4], 3), b.U), [ub, b.k[3], b.k[4], b.U]); bv = q(lines((0, 1, 5), 1.5, 2), [0, .5, 1, 2], [0, 1, 2]); ar = b.side(arch(zR, R + .01, .295, q(18, 8, 4), .3), .2); tl = b.rear(rounded([(.36, .56), (.42, .56), (.42, .76), (.36, .76)], .01, 1)); body = b.band(0, 2, ub)
    with k.mirror():
        f.fill(k, cw.difference(unary_union([lamp, mouth, gr])) if k.lod < 2 else cw, fu, fv, rim=[(cw, .03, PAINT, '#ffffff')] if k.lod == 0 else None); f.fill(k, lamp, fu, fv, HEAD, off=q(-.003, -.003, .02), uvf=boxuv(k, 'lampcar', lamp))
        if k.lod < 2: f.fill(k, f.band(0, 1).intersection(edge), fu[::2], [0, 1], MATTE, '#20201f', off=-.02, flip=True)
        if k.lod == 0: f.fill(k, gr, fu, fv, MATTE, '#0a0a0a', off=-.012, rim=(gr, .015, CHROME, '#ffffff')); f.fill(k, f.grow(lamp, .008).difference(lamp), fu, fv, MATTE, '#111111', off=.002, rim=(lamp, .008, MATTE, '#111111')); st = f.front([(-.001, .885), (.6, .885), (.6, .915), (-.001, .915)]).union(f.side([(-1.2, .885), (-.3, .885), (-.3, .915), (-1.2, .915)])).intersection(cw); f.fill(k, st, fu, fv, GLOSS, '#f2f2ee', off=.002)
        b.fill(k, body.difference(unary_union([ar, tl])) if k.lod < 2 else body, bu, bv, rim=[(ar, .04, PAINT, '#ffffff')] if k.lod == 0 else None); b.fill(k, tl, bu, bv, TAIL, off=q(.012, .004, .02), uvf=boxuv(k, 'tailbus', tl), rim=(tl, .014, MATTE, '#141414') if k.lod == 0 else None)
        if k.lod < 2: b.fill(k, body.intersection(b.band(0, 1)), bu[::2] if k.lod == 0 else bu, [0, 1], MATTE, '#20201f', off=-.025, flip=True); well(k, b, zR, R + .01, .295, .30)
        if k.lod == 0: b.fill(k, b.side([(.42, .66), (1.42, .66), (1.42, .70), (.42, .70)]), bu, bv, GLOSS, '#f2f2ee', off=.002)
        # posts, roof, rails
        P = dict(mat=CHROME, col=FR); k.tube([(.43, 1.0, -.92), (.47, 1.72, -.72)], .018, q(8, 4, 3), **P); k.tube([(.50, .34, -.10), (.50, 1.70, -.10)], .016, q(8, 4, 3), **P); k.tube([(.50, .82, .50), (.50, 1.70, .50)], .015, q(7, 4, 3), **P); k.tube([(.47, .82, 1.44), (.47, 1.70, 1.40)], .016, q(8, 4, 3), **P)
        rf = rounded([(.0, -.90), (.40, -.88), (.545, -.70), (.555, 1.40), (.48, 1.55), (0, 1.58)], [0, .10, .12, .12, .08, 0], q(4, 1, 0)) if k.lod < 2 else A([0, -.90], [.52, -.86], [.55, 1.52], [0, 1.58]); g = Polygon(np.concatenate([rf, [(0, 0)]]) if False else rf); H = lambda x, z: 1.765 - .055 * (np.abs(x) / .55) ** 2.4 - .035 * ((z - .3) / 1.2) ** 4; xs, zs = q(lines((0, .56, 4)), [0, .4, .6], [0, .6]), q(lines((-.92, 1.6, 6)), lines((-.92, 1.6, 2)), [-9, 9]); V, T = cells(g, xs, zs); e = 2e-3; N = nz(np.stack([-(H(V[:, 0] + e, V[:, 1]) - H(V[:, 0], V[:, 1])) / e * (V[:, 0] > 1e-6), np.ones(len(V)), -(H(V[:, 0], V[:, 1] + e) - H(V[:, 0], V[:, 1] - e)) / (2 * e)], 1)); Q = np.stack([V[:, 0], H(V[:, 0], V[:, 1]), V[:, 1]], 1); k.emit(Q, N, T, PAINT); k.emit(Q - A(0, .035, 0), -N, T, MATTE, '#b9b4a4') if k.lod < 2 else None
        r = np.stack([rf[:, 0], H(rf[:, 0], rf[:, 1]), rf[:, 1]], 1); k.grid(np.stack([r + A(0, .002, 0), r - A(0, .05, 0)]), PAINT, '#e0e0e0', flip=True); 
        if k.lod == 0: k.bar((.50, 1.22, .50), (.47, 1.22, 1.42), .010, 6, **P); k.bar((.50, 1.05, .50), (.47, 1.05, 1.42), .010, 6, **P); [tassel(k, (.555, 1.70, z), .06, .010, TASS[i % 5]) for i, z in enumerate(np.linspace(-.6, 1.4, 24))]; k.tube([(.50, 1.60, -.10), (.50, 1.60, .50)], .010, 6, **P); mirror_car(k, (.60, 1.22, -.90), (.12, .10, .04), '#151515', MATTE, (.44, 1.12, -.87))
        # glass
        ws = [(0, 1.00, -1.00), (.415, 1.00, -.935), (.455, 1.66, -.755), (0, 1.67, -.815)]; k.quad(ws[1], ws[0], ws[3], ws[2], GLASS)
        if k.lod < 2: k.tube([ws[1], ws[2], ws[3]], .016, q(6, 3), mat=MATTE, col='#101011'); k.tube([ws[0], ws[1]], .016, q(6, 3), mat=MATTE, col='#101011')
    with k.on(sym=False):
        k.prism([(-.36, -1.0), (.36, -1.0), (.50, -.50), (.505, .50), (.505, .72), (.33, .74), (.33, 1.44), (-.33, 1.44), (-.33, .74), (-.505, .72), (-.505, .50), (-.50, -.50)], 'y', .285, .325, MATTE, '#2b2c2d')
        sc = '#1c3f7a'; lo = k.lod
        if lo < 2:
            k.box((0, .49, -.38), (.36, .33, .32), .02, PAINT, '#dddddd'); k.pillow((0, .685, -.38), (.52, .11, .38), .28, q(12, 6), q(6, 4), MATTE, sc); k.box((0, .52, -.02), (.98, .38, .28), .015, PAINT, '#dddddd'); k.pillow((0, .745, .03), (.98, .11, .38), .22, q(14, 8), q(6, 4), MATTE, sc); k.pillow((0, 1.02, -.18), (.98, .42, .09), .22, q(14, 8), q(6, 4), MATTE, sc); k.box((0, .52, 1.10), (.60, .38, .44), .015, PAINT, '#dddddd'); k.pillow((0, .745, 1.08), (.98, .11, .46), .22, q(14, 8), q(6, 4), MATTE, sc); k.pillow((0, 1.04, 1.36), (.96, .48, .09), .22, q(14, 8), q(6, 4), MATTE, sc, rx=.10)
        else: k.box((0, .75, .55), (.96, .10, 1.7), 0, MATTE, sc); k.box((0, 1.02, 1.36), (.96, .44, .08), 0, MATTE, sc)
        plate(k, 0, .47, 1.525, green=True, w=.30, h=.11)
        if lo == 0: wiper(k, (.10, .985, -1.02), ((.0, 1.06, -1.0), (.12, 1.48, -.88))); k.bar((-.46, .36, 1.53), (.46, .36, 1.53), .016, 6, mat=CHROME, col=FR); [k.bar((s * .30, .36, 1.40), (s * .30, .36, 1.53), .012, 5, mat=CHROME, col=FR) for s in (-1, 1)]
        k.box((0, 1.40 if False else 1.74, -.93), (.70, .13, .03), .006 if lo == 0 else 0, PAINT, '#ffffff', rx=.25) if lo < 2 else None
    return dict(len=2.85, wid=1.12, hei=1.78, wheelbase=2.04, track=.88, wheelR=R, mass=280, **{'class': 'cng'}, seats=[person_meta(0, .735, -.37, pose='drive'), person_meta(-.25, .80, 1.08), person_meta(.25, .80, 1.08), person_meta(-.25, .80, .05, 3.14), person_meta(.25, .80, .05, 3.14)], doors=[dict(x=.70, z=-.45), dict(x=-.70, z=.45), dict(x=.70, z=.45)], head=[[.33, .73, -1.16], [-.33, .73, -1.16]], tail=[[.39, .66, 1.51], [-.39, .66, 1.51]], exhaust=None, cam=dict(dist=4.7, h=1.75), horn='easy', steer=dict(p=[0, hy, hz], a=[float(v) for v in ax]), grips=[[.27, hy + .03, hz + .10], [-.27, hy + .03, hz + .10]], vars=[PLV], paints=[0xb01c24, 0x1c4fa0, 0x0f7a5a, 0xb01c24, 0xc98a12, 0x1c4fa0])


TYPES = dict(rickshaw=rickshaw, cng=cng, motorbike=bike, bicycle=bicycle, van=vanrick, easybike=easybike)
