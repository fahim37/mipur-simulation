"""Bits every vehicle shares: wheels, seats, steering wheels, wheel wells, plates, mirrors, wipers, small lamps."""
from kit import *
BLACK, DARK, GREY, STEEL, RUB, SEAT, LINER = '#101112', '#1a1b1d', '#3a3c3e', '#c8cacc', '#1c1c1d', '#4a4238', '#8b867b'
PLV = [.09375, 0, 4, 1]  # variant 1 is always the number plate


def bump_lines(crease=(.745, .03, .012), hollow=(.55, .10, .010), arches=(), Ra=.365, flare=.016, zs=(-1.75, -1.2, 1.7, 2.1), hz=(-1.0, -.7, .7, 1.0)):
    """Side sculpting: a waist crease, a hollow in the doors, flared arches."""
    def d(x, y, z, u):
        o = crease[2] * np.exp(-((y - (crease[0] + crease[1] * (z + .2) / 2)) / .035) ** 2) * sstep(zs[0], zs[1], z) * (1 - sstep(zs[2], zs[3], z)) - hollow[2] * np.exp(-((y - hollow[0]) / hollow[1]) ** 2) * sstep(hz[0], hz[1], z) * (1 - sstep(hz[2], hz[3], z))
        for zc, yc in arches: o = o + flare * np.exp(-((np.hypot(z - zc, y - yc) - Ra - .02) / .055) ** 2) * (y > .1)
        return o
    return d
def loop(p): return np.concatenate([p, p[:1]])
def boxuv(k, name, g, fx=False, fy=False, pad=0):
    """uv function: the bounds of region g in (u, v) filled with an atlas picture."""
    a, b, c, d = g.bounds
    def f(P, V): st = np.stack([(V[:, 0] - a) / (c - a), (V[:, 1] - b) / (d - b)], 1); st = pad + st * (1 - 2 * pad); st[:, 0] = 1 - st[:, 0] if fx else st[:, 0]; st[:, 1] = 1 - st[:, 1] if fy else st[:, 1]; return k.rect(name, np.clip(st, 0, 1))
    return f
def tyre(k, R, rr, w, n, tread=True):
    h = w / 2; hi = k.lod == 0; s = min(.03, w * .16)
    if k.lod == 0: side = [(rr - .004, h - .012), (rr + .012, h - .002), (R - s * 1.1, h), (R - s * .3, h - s * .5)]
    else: side = [(rr - .004, h - .012), (R - s * .6, h - .002)]
    k.lathe(side + [(R, h - s)], n, mat=RUBBER, col=RUB, deg=70)
    if k.lod == 0 or R > .15: k.lathe([(R, -h + s), (R - s * .9, -h + .004), (rr - .03, -h + .02)][::k.q(1, 2)], n, mat=RUBBER, col='#141415', deg=70)
    a = np.arange(n) * 2 * np.pi / n; b = a + 2 * np.pi / n; x0, x1 = -h + s, h - s; P = []; N = []; T = []; U = []
    for i in range(n):
        o = len(P)
        for x, t, st in ((x0, a[i], (0, 0)), (x1, a[i], (1, 0)), (x1, b[i], (1, 1)), (x0, b[i], (0, 1))): P.append((x, R * np.cos(t), R * np.sin(t))); N.append((0, np.cos(t), np.sin(t))); U.append(st)
        T += [(o, o + 1, o + 2), (o, o + 2, o + 3)]
    k.emit(np.array(P), np.array(N), np.array(T), RUBBER, '#ffffff' if tread and k.lod == 0 else RUB, uv=k.rect('tread', np.array(U)) if tread and k.lod == 0 else None)
def wheel(k, geo, R, rr, w, style='alloy', n=None, col='#c9cccf'):
    n = n or k.q(26 if style == 'alloy' else 22, 12, 7); h = w / 2
    with k.on(to=geo, sym=False, part=0):
        if k.lod == 2:
            a = np.arange(n) * 2 * np.pi / n; P = np.concatenate([[(h, R * np.cos(t), R * np.sin(t)) for t in a], [(-h, R * np.cos(t), R * np.sin(t)) for t in a]]); e = np.arange(n); f = (e + 1) % n; k.emit(P, P * A(.3, 1, 1), np.concatenate([np.stack([e, f, f + n], 1), np.stack([e, f + n, e + n], 1)]), RUBBER, RUB); k.emit(P[:n], np.tile((1, 0, 0), (n, 1)), [(0, i, i + 1) for i in range(1, n - 1)], RUBBER, RUB); m = 5; b = np.arange(m) * 2 * np.pi / m; k.emit(np.stack([np.full(m, h + .004), rr * np.cos(b), rr * np.sin(b)], 1), np.tile((1, 0, 0), (m, 1)), [(0, i, i + 1) for i in range(1, m - 1)], CHROME if style != 'steel' else MATTE, '#8d9092'); return
        tyre(k, R, rr, w, n)
        if k.lod == 1 and style != 'alloy': k.lathe([(0, h * .3 if style == 'steel' else h * .8), (rr * .5, h * .45), (rr, h - .012)], n, mat=MATTE if style == 'steel' else CHROME, col=col if style == 'steel' else '#ffffff', uvs='wheel', deg=70); return
        if style == 'alloy':
            if k.lod == 1: k.lathe([(0, h * .6), (rr * .3, h * .62), (rr * .9, h * .5), (rr, h - .012)], n, mat=CHROME, col='#ffffff', uvs='wheel'); return
            k.lathe([(rr - .02, h - .075), (rr - .014, h - .03), (rr - .004, h - .012), (rr, h - .010)], n, mat=CHROME, col=col, deg=60); k.lathe([(0, h - .085), (rr - .018, h - .08)], 16, mat=MATTE, col='#222325'); k.lathe([(.05, h - .08), (.13, h - .078), (.132, h - .085)], 18, mat=CHROME, col='#6f6f70')
            for i in range(5):
                a = i * 2 * np.pi / 5 + .3; c, s = np.cos(a), np.sin(a); P = []
                for r, q, x in ((.03, .030, h - .022), (rr * .55, .021, h - .020), (rr - .010, .030, h - .032)):
                    for sg, dx in ((-1.35, -.045), (-1, 0), (1, 0), (1.35, -.045)): P.append((x + dx, c * r - s * q * sg, s * r + c * q * sg))
                k.emit(np.array(P), None, quads(3, 4, False), CHROME, col)
            k.lathe([(0, h - .008), (.028, h - .010), (.04, h - .022), (.042, h - .05)], 14, mat=CHROME, col=col)
        elif style == 'cap': k.lathe([(0, h - .012), (rr * .32, h - .014), (rr * .4, h - .024), (rr * .9, h - .010), (rr, h - .012)], n, mat=CHROME, col='#ffffff', uvs='wheel', deg=60)
        else:  # painted steel disc with a deep dish and hub
            d = .055 if style == 'steel' else -.0; k.lathe([(rr, h - .012), (rr - .012, h - .014), (rr - .022, h - .04), (rr * .72, h - .045 - d * .3), (rr * .45, h - .02 - d * .5), (rr * .40, h - .035 - d)][::-1], n, mat=MATTE, col=col, deg=30); k.lathe([(0, h + .012 - d), (rr * .20, h + .012 - d), (rr * .24, h - .01 - d), (rr * .42, h - .034 - d)], k.q(16, 8, 4), mat=MATTE, col=np.asarray(L(col)) * .6, deg=30)
            for i in range(k.q(6, 0, 0)): a = i * np.pi / 3; k.lathe([(0, .016), (.011, 0)], 5, c=(h - .035 - d * .8, rr * .33 * np.cos(a), rr * .33 * np.sin(a)), mat=CHROME, col='#777777')
def well(k, sh, zc, yc, Ra, inner, n=None):
    """Dark tub behind a wheel arch."""
    if k.lod == 2: return
    n = n or k.q(14, 7, 4); a = np.linspace(-.12, np.pi + .12, n); R = Ra + .012; y, z = yc + R * np.sin(a), zc + R * np.cos(a); q = sh.sz(z, np.maximum(y, float(sh.y0(zc)) + .03)); x1 = sh.S(q[:, 0], q[:, 1])[:, 0] - .022; P = np.stack([np.stack([x, y, z], 1) for x in (x1, np.full(n, inner))]); N = np.stack([np.zeros(n), -np.sin(a), -np.cos(a)], 1); k.emit(P.reshape(-1, 3), np.concatenate([N, N]), quads(2, n, False), MATTE, '#0c0c0d')
    c = np.concatenate([[(inner, yc, zc)], P[1]]); k.emit(c, np.tile((1, 0, 0), (n + 1, 1)), [(0, i, i + 1) for i in range(1, n)], MATTE, '#0c0c0d')
def arch(zc, yc, Ra, n=22, low=0.0):
    """Outline (z, y) of a wheel cut-out, open at the bottom."""
    a = np.linspace(-.05, np.pi + .05, n); p = np.stack([zc + Ra * np.cos(a), yc + Ra * np.sin(a)], 1); return np.concatenate([[(zc + Ra, low - .3)], p, [(zc - Ra, low - .3)]])
def seat(k, x, y, z, w=.50, d=.50, hb=.60, col=SEAT, lean=.22, head=True, mat=INNER):
    """Car seat: y is the cushion top, z the middle of the cushion."""
    if k.lod == 2 or (k.lod and k.cabin): return
    k.pillow((x, y - .075, z), (w, .17, d), .42, k.q(12, 6), k.q(6, 4), mat, col, rx=-.06); by = y - .06; k.pillow((x, by + np.cos(lean) * hb / 2, z + d / 2 + .02 + np.sin(lean) * hb / 2), (w * .96, hb, .15), .42, k.q(12, 6), k.q(7, 4), mat, col, rx=lean)
    if head and k.lod == 0: k.pillow((x, by + np.cos(lean) * (hb + .09), z + d / 2 + .02 + np.sin(lean) * (hb + .09)), (w * .52, .17, .10), .5, n=8, m=4, mat=mat, col=col, rx=lean)
def bench(k, y, z, w, d=.46, hb=.55, col=SEAT, lean=.2, x=0, mat=INNER, **kw):
    if k.lod == 2 or (k.lod and k.cabin): return
    with k.on(sym=False): k.pillow((x, y - .075, z), (w, .17, d), .22, n=k.q(12, 8), m=k.q(6, 4), mat=mat, col=col, rx=-.05, **kw); k.pillow((x, y - .06 + np.cos(lean) * hb / 2, z + d / 2 + .02 + np.sin(lean) * hb / 2), (w, hb, .14), .22, n=k.q(12, 8), m=k.q(6, 4), mat=mat, col=col, rx=lean, **kw)
def steer_wheel(k, x, y, z, R=.185, tilt=.45, col='#141414', spokes=3, rim=.014):
    """Steering wheel, tilt 0 = upright facing back, pi/2 = lying flat."""
    if k.lod == 2 or (k.lod and k.cabin): return
    with k.on(sym=False), k.at((x, y, z), rx=-tilt):
        a = np.linspace(0, 2 * np.pi, k.q(22, 10) + 1)[:-1]; k.tube(np.stack([R * np.cos(a), R * np.sin(a), 0 * a], 1), rim, k.q(6, 3), closed=True, mat=INNER, col=col)
        for i in range(spokes): t = -np.pi / 2 + i * 2 * np.pi / spokes; k.box((np.cos(t) * R * .5, np.sin(t) * R * .5, -.012), (R * .96, .032, .012), .003, mat=INNER, col=col, rz=t)
        k.lathe([(0, .012), (.05, .006), (.058, -.02)], k.q(12, 6), axis='z', mat=INNER, col=col); k.bar((0, 0, -.02), (0, -.02, -.32), .024, k.q(8, 4), mat=INNER, col='#1b1b1b')
def plate(k, x, y, z, rx=0, green=False, w=.40, h=.20, back=True, ry=None):
    ry = (0 if back else np.pi) if ry is None else ry
    if k.lod == 2: return
    with k.on(sym=False), k.at((x, y, z), rx=0, ry=ry), k.at((0, 0, 0), rx=rx):
        k.box((0, 0, -.006), (w, h, .010), 0, mat=MATTE, col='#dddddd') if k.lod == 0 else None; k.quad((-w / 2 + .004, -h / 2 + .004, .001), (w / 2 - .004, -h / 2 + .004, .001), (w / 2 - .004, h / 2 - .004, .001), (-w / 2 + .004, h / 2 - .004, .001), TEX, '#ffffff', 'plateg' if green else 'plate', var=1)
def lamp_round(k, c, r, mat=HEAD, tex='lampround', depth=.05, bezel=CHROME, bcol='#ffffff', facing=-1, n=None, dome=.35, shell=None, shellcol='#202020'):
    """Round lamp looking along -z (facing -1) or +z."""
    n = n or k.q(20, 10, 6); f = facing
    fl = lambda q: q if f > 0 else q[::-1]
    if k.lod == 2: k.lathe(fl([(0, f * depth * .3), (r, 0)]), n, c, 'z', mat, '#ffffff' if tex else '#a01010', uvs=tex); return
    pr = [(0, f * r * dome), (r * .45, f * r * dome * .82), (r * .8, f * r * dome * .40), (r * .93, 0)] if k.lod == 0 else [(0, f * r * dome), (r * .93, 0)]; k.lathe(fl(pr), n, c, 'z', mat, '#ffffff' if tex else '#b01515', uvs=tex)
    k.lathe(fl([(r * .92, 0), (r, f * .008), (r * 1.08, f * -.004), (r * 1.08, -f * depth)]), n, c, 'z', bezel, bcol, deg=50)
    if shell: k.lathe(fl([(r * 1.06, -f * depth * .6), (r * 1.02, -f * (depth + r * .5)), (r * .7, -f * (depth + r * 1.1)), (0, -f * (depth + r * 1.35))]), n, c, 'z', PAINT if shell == 'paint' else MATTE, shellcol, deg=60)
def mirror_car(k, p, size=(.19, .125, .09), col='#ffffff', mat=PAINT, arm=None, door=False):
    if door and k.lod == 0:
        with k.on(part=10): mirror_car(k, p, size, col, mat, arm)
        return
    """Door mirror at p (right side), mirror glass facing back."""
    if k.lod == 2: return
    x, y, z = p; k.pillow((x, y, z), size, .62, n=k.q(12, 6), m=k.q(7, 4), mat=mat, col=col); w, h, d = size
    if k.lod == 0: k.lathe([(0, d * .42), (.5, d * .42)], 14, (x, y, z), 'z', CHROME, '#9aa0a4', scale=(w * .86, h * .80))
    if arm: k.bar(arm, (x - w * .3, y - h * .3, z), .014, k.q(6, 4), mat=MATTE, col=BLACK, flat=1.6)
def wiper(k, a, b, lift=.012, h=None):
    """Arm from pivot a to blade centre, blade along b[0]..b[1]."""
    if k.lod: return
    with k.on(sym=False): k.tube([a, A(*b[0]) * .5 + A(*b[1]) * .5 + A(0, .012, -.012)], [.007, .004], 4, mat=MATTE, col=BLACK); k.tube([b[0], b[1]], .006, 4, mat=MATTE, col=BLACK)
def skin(k, sh, g, us, vs, *a, door=None, jamb=0, **kw):
    """sh.fill, but what lies inside one of the doors moves with it. door: [(region, moving part)], both sides; the loader gives the mirrored left copy its own part (10 -> 13, 14 -> 15). Part 15 written here is a door of the left side only."""
    door = [d for d in door or [] if d[0] is not None]
    if not door or k.lod or g.is_empty: return sh.fill(k, g, us, vs, *a, **kw)
    kw2 = {x: v for x, v in kw.items() if x != 'rim'}; rim = kw.get('rim'); rim = [] if rim is None else rim if isinstance(rim, list) else [rim]; m, t = (a + (PAINT, '#ffffff')[len(a):])[:2]; both = [d for d, p in door if p != 15]; left = [d for d, p in door if p == 15]; al = lambda L: [(d, jamb, PAINT, '#d0d0d0') for d in L] if jamb else []; inn = lambda r, L: any(r[0].buffer(-1e-4).within(d) for d in L)
    if left: sh.fill(k, g.difference(unary_union(both)), us, vs, m, t, side=1, rim=[r for r in rim if not inn(r, both)] + al(both) or None, **kw2); sh.fill(k, g.difference(unary_union(both + left)), us, vs, m, t, side=-1, rim=[r for r in rim if not inn(r, both + left)] + al(both + left) or None, **kw2)
    else: sh.fill(k, g.difference(unary_union(both)), us, vs, m, t, rim=[r for r in rim if not inn(r, both)] + al(both) or None, **kw2)
    for d, p in door:
        i = g.intersection(d)
        if not i.is_empty:
            with k.on(part=p): sh.fill(k, i, us, vs, m, t, side=-1 if p == 15 else 0, rim=([r for r in rim if r[0].intersects(d)] + ([(d, .03, PAINT, '#d0d0d0')] if jamb else [])) or None, **kw2)
def leaf(k, sh, i, z1, handles, yref, a=1.1):
    """Hinge and handle of door i (0 front, 1 rear) for the game: h x z angle, l length back from the hinge, p handle. z1: (front, rear) edge at the sill."""
    P = lambda z, y: sh.S(*sh.sz(z, y)[0][:, None])[0]; h = [x for x in handles if z1[0] < x[0] < z1[1] + .3] or [((z1[0] + z1[1]) / 2, yref)]; hz = z1[0] + .02; p = P(*h[-1 if i == 0 else 0]); r = lambda *v: [round(float(x), 3) for x in v]
    k.doors = getattr(k, 'doors', []) + [dict(h=r(P(hz, yref)[0] - .03, hz, a), l=round(z1[1] - hz, 3), p=r(*p))]
def in_door(door, sh, z, y):
    pt = Point(*sh.sz(z, y)[0]); return next((p for d, p in door or [] if d is not None and d.contains(pt)), 0)
def handle(k, sh, z, y, w=.20, mat=PAINT, col='#ffffff', side=0):
    if k.lod: return
    (u, v), = sh.sz(z, y); R, p = sh.frame(u, v)
    with k.on(sym=side == 0), k.at(p, R=R): k.quad((-w * .47, -.022, .002), (w * .47, -.022, .002), (w * .47, .022, .002), (-w * .47, .022, .002), MATTE, '#0d0d0e'); k.prism([(-w / 2, 0), (-w * .42, .030), (w * .42, .030), (w / 2, 0), (w * .40, .017), (-w * .40, .017)], 'y', -.007, .015, mat, col)
def person_meta(x, y, z, yaw=0, pose='sitpass'): return dict(x=round(x, 3), y=round(y, 3), z=round(z, 3), yaw=yaw, pose=pose)


def body_loft(k, rows, n=None, mat=PAINT, col='#ffffff', caps=(1, 1), rx=0, c=(0, 0, 0), **kw):
    """Smooth body through superellipse rings: rows of (z, y centre, half width, height above, height below, exponent)."""
    n = n or k.q(16, 8, 6); a = np.arange(n) * 2 * np.pi / n; f = lambda v, e: np.sign(v) * np.abs(v) ** e; P = np.array([[(w * f(np.cos(t), e), y + (hu if np.sin(t) >= 0 else hd) * f(np.sin(t), e), z) for t in a] for z, y, w, hu, hd, e in rows]); R = rotm(rx); P = P @ R.T + A(*c); m = len(P)
    with k.on(sym=False):
        k.grid(P, mat, col, wrap=True, flip=True, **kw)
        for i, on in ((0, caps[0]), (m - 1, caps[1])):
            if on: q = P[i]; nn = nz(np.cross(q[n // 4] - q[0], q[n // 2] - q[0])); nn = nn if (nn @ (P[i].mean(0) - P[1 if i == 0 else m - 2].mean(0))) > 0 else -nn; k.emit(np.concatenate([[q.mean(0)], q]), np.tile(nn, (n + 1, 1)), [(0, j + 1, (j + 1) % n + 1) for j in range(n)], mat, col, **kw)
def decal(k, sh, g, us, vs, name, off=.004, side=0, mat=PAINT, rear=False, front=False, var=0, door=None):
    """Lettering lying on a panel, readable from outside on both sides."""
    for sd in ((1, -1) if side == 0 else (side,)):
        def f(P, V):
            a, b, c, d = g.bounds; x = P[:, 0] * (1 if rear else -1) if (rear or front) else P[:, 2] * -sd; return k.rect(name, np.clip(np.stack([(x - x0) / (x1 - x0), (V[:, 1] - b) / (d - b)], 1), 0, 1))
        V, _ = cells(g, us, vs); Q = sh.S(V[:, 0], V[:, 1]); 
        if rear or front: x1 = Q[:, 0].max(); x0 = -x1
        else: q = Q[:, 2] * -sd; x0, x1 = q.min(), q.max()
        dl = door if door and k.lod == 0 else []; sh.fill(k, g.difference(unary_union([d for d, p in dl])) if dl else g, us, vs, mat, '#ffffff', off=off, side=sd, uvf=f, var=var)
        for d, p in dl:
            with k.on(part=p if sd > 0 else {10: 13, 14: 15}[p]): sh.fill(k, g.intersection(d), us, vs, mat, '#ffffff', off=off, side=sd, uvf=f, var=var)
def lightbar(k, y, z, w=1.05, x=0):
    with k.on(sym=False):
        k.box((x, y + .02, z), (w, .035, .24), .008, MATTE, '#1a1b1c')
        for s, m in ((-1, RED), (1, BLUE)): k.box((x + s * w * .30, y + .085, z), (w * .38, .10, .26), .025, m, '#ffffff')
        k.box((x, y + .080, z), (w * .20, .085, .22), .015, MATTE, '#d8dadb')
def rim_moto(k, geo, R, rr, w, n=None, spokes=5, disc=True, col='#26282a'):
    """Motorbike wheel with a cast rim."""
    n = n or k.q(30, 14, 9); h = w / 2
    with k.on(to=geo, sym=False, part=0):
        if k.lod == 2: k.lathe([(rr, h * .6), (R, h * .3)], n, mat=RUBBER, col=RUB); k.lathe([(R, h * .3), (R, -h * .3), (rr, -h * .6)], n, mat=RUBBER, col=RUB, deg=80); return
        k.lathe([(rr, h * .72), (rr + (R - rr) * .45, h), (R - .012, h * .62), (R, h * .22), (R, -h * .22), (R - .012, -h * .62), (rr + (R - rr) * .45, -h), (rr, -h * .72)] if k.lod == 0 else [(rr, h * .8), (R - .015, h * .8), (R, 0), (R - .015, -h * .8), (rr, -h * .8)], n, mat=RUBBER, col=RUB, deg=75)
        k.lathe([(rr - .022, h * .30), (rr - .012, h * .66), (rr + .004, h * .74)], n, mat=GLOSS_, col=col, deg=30); k.lathe([(rr + .004, -h * .74), (rr - .012, -h * .66), (rr - .022, -h * .30), (rr - .022, h * .30)][:4], n, mat=GLOSS_, col=col, deg=30)
        for i in range(spokes):
            a = i * 2 * np.pi / spokes; c, s = np.cos(a), np.sin(a); u = A(0, c, s); v = A(0, -s, c); P = []
            for r, q in ((.03, .020), (rr - .018, .013)):
                for sg, x in ((-1, -.012), (-1, .012), (1, .012), (1, -.012)): P.append(u * r + v * q * sg + A(x, 0, 0))
            T = []
            for j in range(4): e = (j + 1) % 4; T += [(j, e, 4 + e), (j, 4 + e, 4 + j)]
            T = np.array(T); P = np.array(P); k.emit(P, None, outward(P, T), GLOSS_, col)
        k.lathe([(0, h * .9), (.030, h * .9), (.036, h * .5), (.036, -h * .5), (.030, -h * .9), (0, -h * .9)], k.q(12, 6), mat=GLOSS_, col=col, deg=40)
        if disc and k.lod == 0: k.lathe([(.07, h * .80), (.125, h * .80), (.125, h * .72), (.07, h * .72)], 22, mat=CHROME, col='#a9acae', deg=30)
GLOSS_ = TEX
