"""Buses, trucks and vans."""
from parts import *
from light import guard, tassel
GLOSS = TEX
ALL = [-1, -1, ASZ + 2, ASZ + 2]  # the whole of one livery scheme


def dents(seed, amp=.007, n=7, zr=(-3.4, 4.6), yr=(.6, 1.35), deep=.035, top=1.42):
    """Panel ripple plus a few real dents, a function of the skin position."""
    g = np.random.default_rng(seed); ph = g.uniform(0, 6.28, 8); D = [(g.uniform(*zr), g.uniform(*yr), g.uniform(.14, .34), g.uniform(.10, .22), g.uniform(.3, 1) * deep) for _ in range(n)]
    def f(x, y, z, u):
        o = amp * (np.sin(z * 5.1 + ph[0]) * np.sin(y * 4.3 + ph[1]) + .6 * np.sin(z * 9.7 + ph[2] + y * 3) * np.sin(y * 8.1 + ph[3]) + .4 * np.sin(z * 2.3 + ph[4])) * (1 - sstep(top - .1, top, y))
        for dz, dy, a, b, c in D: o = o - c * np.exp(-((z - dz) / a) ** 2 - ((y - dy) / b) ** 2)
        return o
    return f


def busbody(k, S):
    """Box-bodied bus: S gives the shell, window rows, door and lettering."""
    q = k.q; lod = k.lod; R, zF, zR, Ra = S['R'], S['zF'], S['zR'], S['Ra']; k.cabin = False
    b = Shell(S['W'], S['zf'], S['zr'], S['y0'], S['y1'], rf=S.get('rf', .16), rr=S.get('rr', .12), bowf=S.get('bowf', .10), bowr=.03, roll=S.get('roll', .16), disp=S['disp'] if lod < 2 else None, yref=1.0, depth=.6); hy = lambda y: float(b._v(np.array([b.k[2] + 1.0]), np.array([y]))[0])
    zl = S['zlines']; us = q(lines((0, b.k[1], 4), (b.k[1], b.k[2], 5), *b.sz(zl, [1.0] * len(zl))[:, 0], b.k[3], (b.k[3], b.k[4], 5), (b.k[4], b.U, 4)), lines(0, b.k[1], (b.k[1], b.k[2], 2), (b.k[2], b.k[3], 5), (b.k[3], b.k[4], 2), b.U), lines(0, b.k[1], b.k[2], b.k[3], b.k[4], b.U)); vs = q(lines(0, *[hy(y) for y in S['ylines']], (1, 2, 3 if S.get('corner') else 4)), lines(0, hy(1.4), 1, 1.5, 2), [0, 1, 2])
    ar = unary_union([b.side(arch(z, R + .01, Ra, q(22, 8, 3), .4), .3) for z in (zF, zR)]); full = b.band(); F = {}; Ls = S['sheet']; z0, z1, ya, yb = Ls['z0'], Ls['z1'], Ls['y0'], Ls['y1']
    def sheet(name, sd, y_0, y_1, ends=None):
        sd = -1 if S.get('liv') else sd  # a livery runs from front to rear on both sides
        def f(P, V):
            t = (P[:, 2] - z0) / (z1 - z0); t = t if sd < 0 else 1 - t; m = np.abs(P[:, 0]) < float(b.W(1.0)) - .12; t = np.where(m & (P[:, 2] < 0), (.004 + .004 * np.abs(P[:, 0])) if sd < 0 else 1 - (.004 + .004 * np.abs(P[:, 0])), np.where(m, 1 - (.004 + .004 * np.abs(P[:, 0])) if sd < 0 else (.004 + .004 * np.abs(P[:, 0])), t)); return k.rect(name, np.clip(np.stack([t, (P[:, 1] - y_0) / (y_1 - y_0)], 1), 0, 1))
        return f
    wins = [[b.side(rounded([(a, y0), (c, y0), (c, y1), (a, y1)], .05, S.get('corner', 2) if lod == 0 else 1) if lod < 2 else [(a, y0), (c, y0), (c, y1), (a, y1)], .5) for a, c in row] for y0, y1, row in S['rows']]; allw = unary_union([w for r in wins for w in r]); strip = [b.side([(row[0][0], y0), (row[-1][1], y0), (row[-1][1], y1), (row[0][0], y1)], 9) for y0, y1, row in S['rows']]
    ws = [b.front(rounded(p, r, q(3, 1)) if lod < 2 else p, .2) for p, r in S['ws']]; rw = [b.rear(rounded(p, r, q(3, 1)) if lod < 2 else p, .2) for p, r in S.get('rw', [])]; lamp = b.front(S['lamp'], .2); gr = b.front(S['grille'], .2); tl = b.rear(S['tail'], .2); fr = unary_union(ws + rw + [lamp, gr, tl]); door = [b.side([(a, -.2), (c, -.2), (c, y), (a, y)], .4) for a, c, y in S['doors']]; dr = unary_union(door) if door else Polygon()
    low = b.band(-.01, hy(yb)); top = [(b.side([(-99, a), (99, a), (99, c), (-99, c)], 200).union(b.front([(-.01, a), (3, a), (3, c), (-.01, c)], 9)).union(b.rear([(-.01, a), (3, a), (3, c), (-.01, c)], 9)), n, a, c) for n, a, c in S.get('strips', [])] if False else [(b.band(hy(a), hy(c)), n, a, c) for n, a, c in S.get('strips', [])]; tops = unary_union([t[0] for t in top]) if top else Polygon()
    for sd in (1, -1):
        cut = unary_union([fr, allw if lod < 2 else Polygon(), ar if lod < 2 else Polygon()] + ([dr] if sd < 0 and lod < 2 else [])); skin = full.difference(cut) if lod < 2 else full; rim = [(ar, .06, PAINT, '#ffffff')] if lod == 0 else None
        if S.get('liv'): b.fill(k, skin, us, vs, LIV, uvf=sheet(ALL, sd, ya, yb), side=sd, rim=rim)
        else: b.fill(k, skin.intersection(low), us, vs, PAINT, uvf=sheet(Ls['name'], sd, ya, yb), var=S.get('var', 0), side=sd, rim=rim); b.fill(k, skin.difference(low).difference(tops), us, vs, S.get('upmat', PAINT), S.get('upcol', '#ffffff'), side=sd)
        for t, n, a, c in top: b.fill(k, skin.intersection(t), us, vs, PAINT, uvf=sheet(n, sd, a, c), var=S.get('var', 0), side=sd)
        off = q(-.022, -.004, .03); gm = dict(side=sd)
        if lod == 2: [b.fill(k, s_, us, vs, GLASS, '#ffffff', off=.03, side=sd) for s_ in strip]
        else:
            g = np.random.default_rng(5 + sd); uf, vf = [0, b.k[1], b.k[2], b.k[3], b.k[4], b.U], np.array([0, hy(S['rows'][0][0] + .35), 1, 2]) if len(S['rows']) == 1 else np.array([0, hy(1.65), hy(2.4), hy(3.25), 1, 2])
            for (y0, y1, row), wr in zip(S['rows'], wins):
                for (a, c), w in zip(row, wr):
                    if sd < 0 and w.intersects(dr) and w.difference(dr).area < .3 * w.area: continue
                    w = w.difference(dr) if sd < 0 else w
                    if lod == 1: b.fill(k, w, uf, vf, GLASS, '#ffffff', off=off, **gm); continue
                    m = (a + c) / 2; pane = [w.intersection(b.side([(a - .1, y0 - .1), (m, y0 - .1), (m, y1 + .1), (a - .1, y1 + .1)], .5)), w.intersection(b.side([(m, y0 - .1), (c + .1, y0 - .1), (c + .1, y1 + .1), (m, y1 + .1)], .5))]; opened = g.random() < S.get('open', .5); [b.fill(k, p, uf, vf, GLASS, '#ffffff', off=off - .008 * i, **gm) for i, p in enumerate(pane) if not (opened and i == g.integers(0, 2))]
                    b.fill(k, w.difference(b.grow(w, -.022)), uf, vf, CHROME, '#b9bcbe', off=-.003 if S.get('corner') else -.012, rim=None if S.get('corner') else (w, .018, MATTE, '#17181a'), **gm); b.fill(k, b.sline([(m, y0 + .02), (m, y1 - .02)], .014, .4), uf, vf, CHROME, '#a9acae', off=-.014, **gm)
                    if S.get('bars'): [k.bar((sd * float(b.S(*b.sz(m, y)[0][:, None], -.035)[0][0]), y, a + .02), (sd * float(b.S(*b.sz(m, y)[0][:, None], -.035)[0][0]), y, c - .02), .007, 4, caps=False, mat=MATTE, col='#6d7072', sym=False) for y in (y0 + .16, y0 + .30)]
        for p in ws + rw: b.fill(k, p, us, vs, GLASS, '#ffffff', off=off, **gm)
        if lod == 0: b.fill(k, unary_union([b.grow(p, .022).difference(p) for p in ws + rw]), us, vs, MATTE, '#101011', off=.004, rim=[(p, .03, MATTE, '#101011') for p in ws + rw], **gm)
        b.fill(k, lamp, us, vs, HEAD, off=q(.006, .004, .03), uvf=boxuv(k, 'lampbus', lamp), **gm); b.fill(k, gr, us, vs, TEX, off=q(-.012, -.004, .03), uvf=boxuv(k, 'grille2', gr), **gm); b.fill(k, tl, us, vs, TAIL, off=q(.008, .004, .03), uvf=boxuv(k, 'tailbus', tl), **gm)
        if lod == 0:
            for reg in (lamp, tl, gr): b.fill(k, b.grow(reg, .016).difference(reg), us, vs, MATTE, '#17181a', off=.010, rim=(reg, .024, MATTE, '#17181a'), **gm)
        if lod == 1 and sd < 0 and door: b.fill(k, dr.intersection(full), uf, [0, 1, 2], MATTE, '#0c0c0d', off=-.22, side=-1)
        if lod == 0:  # inside skin
            hole = unary_union([fr, allw] + ([dr] if sd < 0 else [])); b.fill(k, b.band(hy(.62), 2).difference(hole), us[::2], [0, hy(1.42), 1, 1.5, 2], INNER, S.get('incol', '#9aa38f'), off=-.055, flip=True, side=sd)
    gi = S.get('crown', .07); zs = q(lines((-4, 5.2, 14)), lines((-4, 5.2, 5)), [-9, 9])
    with k.mirror():
        H = crown(b, np.linspace(0, b.U, 100), gi); lid(k, b.ring(np.linspace(0, b.U, q(44, 24, 8))), H, q(lines((0, 1.1, 4)), [0, .6, 1.1], [0, 1.1]), zs, LIV if S.get('liv') else S.get('upmat') or PAINT, S.get('upcol', '#ffffff'), uvf=(lambda P, V: k.rect(ALL, np.full((len(P), 2), (.5, .985)))) if S.get('liv') else None)
        if lod == 0: lid(k, b.ring(np.linspace(0, b.U, 30)) + A(.03, 0, 0), H, [0, .6, 1.1], [-4, 0, 5], INNER, '#a8ad9c', flip=True, off=-.062)
        if lod < 2: under(k, b, 20); [well(k, b, z, R + .01, Ra, S.get('inner', .72)) for z in (zF, zR)]
        if lod == 0:
            for z in np.arange(z0 + .5, z1, .92): r = b.ring(np.array([b.sz(z, 1.2)[0, 0]]), 2.0)[0]; xs = np.linspace(r[0], 0, 6); k.tube(np.stack([xs, H(xs, np.full(6, r[2])) + .004, np.full(6, r[2])], 1), .016, 4, caps=False, mat=S.get('upmat') or PAINT, col=S.get('upcol', '#e4e4e4'), flat=.6)
    for sd in (1, -1):
        for z, s in ((zF, 1), (zR, 0)): k.wheels.append(dict(geo='w' if s else 'd', x=sd * (S['tx'] if s else S['tx'] - .02), y=R, z=z, steer=s))
    nw = q(18, 11, 7) if S.get('corner') else None; wheel(k, 'w', R, R * .56, .23, 'steel', nw, S.get('rimcol', '#b9bbb8')); wheel(k, 'd', R, R * .56, .23 if lod else .40, 'steel', nw, S.get('rimcol', '#b9bbb8')); return b, hy


def bus_seats(k, xs, zs, y, col='#5a2430', w=.80, frame='#8f9294', bars=True, tex=None):
    if k.lod: return
    with k.on(sym=False):
        for z in zs:
            for x in xs: k.box((x, y + .42, z), (w, .10, .40), 0, INNER, '#ffffff' if tex else col, uv=tex); k.box((x, y + .78, z + .24), (w, .66, .09), .02, INNER, '#ffffff' if tex else col, rx=.14, uv=tex); k.box((x, y + .20, z + .02), (w * .9, .34, .05), 0, MATTE, '#2c2d2e'); bars and k.tube([(x - w * .42, y + 1.09, z + .29), (x - w * .40, y + 1.17, z + .30), (x + w * .40, y + 1.17, z + .30), (x + w * .42, y + 1.09, z + .29)], .013, 4, caps=False, mat=CHROME, col=frame)


def liv(m, *c): return dict(m=m, c=[int(v, 16) for v in c])
# the colours of the buses: body paint, scheme of livery.js, colours of its four layers. The paint list and this list go together (same seed).
LIVBOX = [[4.45, 1.60, .95, 1.42], [4.49, .62, .70, 1.33], [4.25, 1.75, 1.03, 1.37], [4.45, 1.45, 1.00, 1.36], [4.45, 1.60, 1.06, 1.42]]  # per scheme: middle and half width (m from the front), heights of the name
LIVERY = [('1d62b8', liv(0, '143a80', '58b4e6', 'f2f4f2', 'f0c23a')), ('2456b5', liv(1, '16306e', '2f9b4a', 'd8262c', 'f4e9c8')), ('efb51c', liv(2, 'c9202a', '1f55a8', 'f4f2ea', 'b01820')), ('b81f2a', liv(3, '6e1420', '2c8a45', 'f2a0b8', 'f6e27a')), ('1f7d46', liv(4, 'f2efe2', 'e0b21c', 'c42a20', 'f8f4e6')),
    ('6a2f8c', liv(0, '3a1656', 'e06aa8', 'f6eee0', 'ffd23a')), ('c4262a', liv(1, '5c0f16', '3aa05a', 'f0b21c', 'fff2d0')), ('e4e2da', liv(2, '1f8a4c', 'c42a2e', 'f6f4ee', 'b01820')), ('1c8a86', liv(3, '0d4a4c', '7ac04a', 'f0643c', 'fbe9a8')), ('d8d5cb', liv(4, 'c42a2e', '1f55a8', '2f8a4a', 'a3141e')), ('2f8f4a', liv(1, '14502a', '9ad04a', 'd8262c', 'fff6d6')), ('5a3aa0', liv(3, '2c1a5e', '46a85a', 'f7c23a', 'ffffff'))]


def bus(k):
    """The Dhaka local: a long coachbuilt single-decker, door always open behind the front wheel, painted by hand (LIVERY)."""
    R, zF, zR, Ra = .43, -2.50, 2.50, .55; q = k.q; row = [(-3.36, -2.46), (-2.38, -1.93), (-1.85, -1.05), (-.97, -.10), (-.02, .85), (.93, 1.80), (1.88, 2.75), (2.83, 3.70), (3.78, 4.65), (4.73, 5.44)]
    S = dict(liv=True, corner=1, R=R, zF=zF, zR=zR, Ra=Ra, tx=1.04, W=curve((.40, 1.17), (.75, 1.215), (1.9, 1.215), (2.5, 1.19), (2.95, 1.13)), zf=curve((.40, -3.94), (.70, -4.01), (1.1, -4.01), (1.5, -3.98), (2.4, -3.88), (2.95, -3.78)), zr=curve((.40, 5.64), (.8, 5.70), (1.6, 5.70), (2.4, 5.66), (2.95, 5.58)), y0=curve((-4.1, .42), (5.8, .46)), y1=2.86, roll=.17, disp=dents(4, .007, 14, (-3.8, 5.5), deep=.05),
        zlines=[-3.5, -2.5, -1.95, -1.05, -.45, .1, .65, 1.2, 1.85, 2.5, 3.15, 3.75, 4.3, 5.0], ylines=[.62, .80, .98, 1.18, 1.42, 2.25], sheet=dict(name='', z0=-4.0, z1=5.70, y0=.42, y1=2.92), rows=[(1.46, 2.24, row)], ws=[([(.03, 1.48), (1.05, 1.48), (1.01, 2.30), (.03, 2.32)], [.03, .08, .08, .03])], rw=[([(.05, 1.58), (.92, 1.58), (.90, 2.22), (.05, 2.22)], .07)],
        lamp=[(.60, .74), (1.02, .74), (1.02, .98), (.60, .98)], grille=[(-.001, .72), (.52, .72), (.52, 1.00), (-.001, 1.00)], tail=[(.95, .66), (1.08, .66), (1.08, 1.00), (.95, 1.00)], doors=[(-1.85, -1.05, 2.26)], bars=False, crown=.09, open=.6, incol='#b4bca4')
    b, hy = busbody(k, S); us = [0, b.k[1], b.k[2], b.U]; fr = lambda n, w, y0, h: (lambda P, V: k.rect(n, np.stack([.5 - P[:, 0] / w, (P[:, 1] - y0) / h], 1).clip(0, 1))); rr = lambda n, w, y0, h: (lambda P, V: k.rect(n, np.stack([.5 + P[:, 0] / w, (P[:, 1] - y0) / h], 1).clip(0, 1))); X = 1.215
    if k.lod < 2:
        for sd in (1, -1):  # name and flowers under the windscreen, a sticker along its top edge, the painted rear
            nf = 3 if k.lod else 5; g = b.front([(-.01, 1.10), (.62, 1.10), (.62, 1.42), (-.01, 1.42)], .3); b.fill(k, g, np.linspace(0, .7, nf), [0, 1], DECAL, uvf=fr('busfront', 1.24, 1.10, .32), off=.006, side=sd, var=3)
            g = b.front([(.035, 2.14), (1.0, 2.14), (1.0, 2.285), (.035, 2.285)], .3); b.fill(k, g, np.linspace(0, 1.2, nf), [0, 1], DECAL, uvf=fr('wind', 2.02, 2.14, .145), off=q(.004, .010), side=sd, var=4)
            g = b.rear([(-.01, .92), (.60, .92), (.60, 1.52), (-.01, 1.52)], .3); b.fill(k, g, [b.U - 1.3, b.U], [0, 1], DECAL, uvf=rr('busrear', 1.20, .92, .60), off=.010, side=sd, var=4)
    with k.on(sym=False):
        with k.at((0, 2.475, -3.93), rx=.115): k.box((0, 0, 0), (1.76, .29, .05), .008, MATTE, '#222222'); k.quad((.85, -.13, -.028), (-.85, -.13, -.028), (-.85, .13, -.028), (.85, .13, -.028), TEX, '#ffffff', 'boards', var=2)
        if k.lod < 2:
            k.prism([(-1.22, -3.55), (-1.235, -3.96), (-.75, -4.12), (.75, -4.12), (1.235, -3.96), (1.22, -3.55), (1.16, -3.55), (1.16, -3.90), (-1.16, -3.90), (-1.16, -3.55)], 'y', .42, .64, MATTE, '#c9a21c', bevel=.02 if k.lod == 0 else 0); k.box((0, .53, 5.76), (2.38, .20, .09), .02 if k.lod == 0 else 0, MATTE, '#2b2c2e')
            plate(k, 0, .56, -4.14, back=False, green=True, w=.46, h=.16); plate(k, 0, .80, 5.735, green=True, w=.46, h=.16)
            for s, seg in ((1, [(-3.40, 5.40)]), (-1, [(-3.40, -1.93), (-.97, 5.40)])):
                for z0, z1 in seg: k.box((s * (X + .012), 1.425, (z0 + z1) / 2), (.03, .035, z1 - z0), 0, CHROME, '#a9adb0', faces=[(0, s), (1, 1), (1, -1)])
            if k.lod == 0: [k.box((s * (X + .008), .505, 4.6), (.03, .05, .9), 0, MATTE, '#2b2c2e', faces=[(0, s), (1, 1)]) for s in (1, -1)]
            # roof rack: stands inwards so that people can sit on the edge of the roof
            ry = 3.10; n = q(5, 3); xr = .80; za, zb = -2.7, 4.7
            for x in (-xr, xr): k.tube(fillet([(x, 2.92, za), (x, ry + .06, za), (x, ry + .06, zb), (x, 2.92, zb)], .08, q(2, 1)), .018, n, caps=False, mat=MATTE, col='#4a4c4e')
            for z in (za, zb): k.bar((-xr, ry + .06, z), (xr, ry + .06, z), .018, n, caps=False, mat=MATTE, col='#4a4c4e')
            for z in np.linspace(za + .4, zb - .4, q(8, 4)): k.bar((-xr, ry - .06, z), (xr, ry - .06, z), .014, q(4, 3), caps=False, mat=MATTE, col='#55585a')
            if k.lod == 0:
                for x in (-xr, xr): k.bar((x, ry - .06, za), (x, ry - .06, zb), .013, 4, caps=False, mat=MATTE, col='#4a4c4e'); [k.bar((x, 2.90, z), (x, ry + .06, z), .013, 4, caps=False, mat=MATTE, col='#4a4c4e') for z in np.linspace(za + 1.2, zb - 1.2, 4)]
                k.lathe([(.22, -.10), (.40, -.10), (.41, 0), (.40, .10), (.22, .10), (.20, 0), (.22, -.10)][::-1], 16, (.25, ry + .06, 3.4), 'y', RUBBER, RUB)
            k.box((-.30, ry + .10, 2.0), (.75, .30, .55), .03 if k.lod == 0 else 0, MATTE, '#8a7a55'); k.box((-.26, ry + .06, 1.2), (.6, .22, .42), .03 if k.lod == 0 else 0, MATTE, '#3d5a7a')
            for x in (.66, 1.0): k.tube(fillet([(x, .98, 5.81), (x, 2.75, 5.81), (x, 3.02, 5.46), (min(x, xr), 3.12, zb)], .1, q(2, 1)), .016, n, caps=False, mat=MATTE, col='#4a4c4e')
            for y in np.linspace(1.15, 2.7, q(5, 3)): k.bar((.66, y, 5.81), (1.0, y, 5.81), .012, q(4, 3), caps=False, mat=MATTE, col='#4a4c4e')
        for s in (-1, 1):  # wing mirrors on long arms
            if k.lod < 2: k.tube(fillet([(s * 1.03, 2.38, -3.82), (s * 1.38, 2.34, -4.04), (s * 1.42, 1.74, -4.06)], .08, q(2, 1)), .012, q(5, 3), caps=False, mat=MATTE, col='#1b1c1d'); k.box((s * 1.41, 1.88, -4.06), (.20, .36, .05), .02 if k.lod == 0 else 0, MATTE, '#1b1c1d'); k.quad((s * 1.41 - .085, 1.72, -4.032), (s * 1.41 + .085, 1.72, -4.032), (s * 1.41 + .085, 2.04, -4.032), (s * 1.41 - .085, 2.04, -4.032), CHROME, '#9aa0a4')
        if k.lod < 2:
            k.quad((-1.14, .93, 5.58), (1.14, .93, 5.58), (1.14, .93, -3.75), (-1.14, .93, -3.75), INNER, '#c4bcaa')
        if k.lod == 1:  # what one sees through the open door
            k.quad((-.72, .70, -1.05), (-.72, .70, -1.85), (-.72, .93, -1.85), (-.72, .93, -1.05), MATTE, '#55585a'); k.box((-.96, .46, -1.45), (.44, .03, .78), 0, MATTE, '#6a6d6e'); k.box((-1.02, 1.42, -1.82), (.32, 1.62, .03), 0, MATTE, '#8f938c')
        if k.lod == 0:
            wiper(k, (.75, 1.47, -3.995), ((.30, 1.58, -4.005), (.72, 2.12, -3.93))); wiper(k, (-.15, 1.47, -4.035), ((-.62, 1.58, -4.01), (-.20, 2.12, -3.965)))
            for z in (zF, zR): k.bar((-1.0, R, z), (1.0, R, z), .07, 5, mat=MATTE, col='#1a1a1b')
            k.lathe([(0, .5), (.20, .5), (.22, .46), (.22, -.46), (.20, -.5), (0, -.5)], 10, (.80, .48, .2), 'z', MATTE, '#2d2e30'); k.bar((-.55, .38, 3.6), (-.55, .38, 5.82), .045, 7, mat=MATTE, col='#4d3a2c')
            # doorway: steps, rails, folded door leaf with the notice, rails to hold on to
            zd0, zd1 = -1.85, -1.05; zm = (zd0 + zd1) / 2; k.box((-.95, .70, zm), (.46, .03, .78), 0, MATTE, '#8a8e90', uv='footboard'); k.quad((-.72, .70, zd1), (-.72, .70, zd0), (-.72, .93, zd0), (-.72, .93, zd1), MATTE, '#55585a'); k.box((-.96, .46, zm), (.44, .03, .78), 0, MATTE, '#8a8e90', uv='footboard')
            for z in (zd0 + .04, zd1 - .04): k.tube(fillet([(-1.19, .95, z), (-1.255, 1.0, z), (-1.255, 1.78, z), (-1.19, 1.83, z)], .04, 2), .014, 5, mat=CHROME, col='#d0d2d3')
            k.box((-1.02, 1.42, zd0 + .03), (.32, 1.62, .03), 0, MATTE, '#c4c8c0'); k.box((-1.02, 1.86, zd0 + .048), (.22, .56, .012), 0, MATTE, '#15181a')
            for z in (zd0 + .06, zd1 + .10, .9): k.bar((-.42 if z < 0 else .40, .93, z), (-.42 if z < 0 else .40, 2.90, z), .017, 6, caps=False, mat=CHROME, col='#d8b03a')
            # cab: engine cover with a cloth, dashboard, garland, partition behind the driver, his seat
            k.box((0, 1.12, -3.20), (.66, .40, 1.05), .06, INNER, '#4a4036'); k.box((0, 1.33, -3.20), (.60, .02, .80), 0, INNER, '#ffffff', uv='seatfab'); k.prism([(-3.88, 1.0), (-3.48, 1.0), (-3.46, 1.30), (-3.54, 1.40), (-3.92, 1.42)], 'x', -1.02, 1.02, INNER, '#3a352c', bevel=.015); steer_wheel(k, .66, 1.64, -3.26, R=.235, tilt=.95, rim=.016)
            with k.at((.66, 1.36, -3.475), rx=-.62): k.quad((.26, -.06, .0), (-.26, -.06, .0), (-.26, .10, .0), (.26, .10, .0), INNER, '#ffffff', 'dash')
            k.chunks[-1]['T'] = k.chunks[-1]['T'][:, ::-1]; k.chunks[-1]['N'] = -k.chunks[-1]['N']
            for f in (0, 1): k.quad(*[(x, y, -3.80 + .01 * f) for x, y in (((-1.0, 2.14), (1.0, 2.14), (1.0, 2.40), (-1.0, 2.40)) if f else ((1.0, 2.14), (-1.0, 2.14), (-1.0, 2.40), (1.0, 2.40)))], DECAL, '#ffffff', 'garland')
            k.box((.74, 1.55, -2.18), (.84, 1.22, .025), 0, INNER, '#c9ccc4'); k.quad((.38, 1.80, -2.162), (1.10, 1.80, -2.162), (1.10, 1.94, -2.162), (.38, 1.94, -2.162), INNER, '#ffffff', 'doorart')
            seat(k, .66, 1.42, -2.76, .48, .46, .56, '#3a3432', head=False); k.box((.66, 1.14, -2.76), (.40, .40, .40), 0, MATTE, '#2c2d2e')
            for x in (-.36, .36): k.tube([(x, 2.60, -1.9), (x, 2.60, 5.2)], .015, 5, caps=False, mat=CHROME, col='#d8b03a'); [k.bar((x, 2.60, z), (x, 2.90, z), .010, 3, caps=False, mat=CHROME, col='#c8cacb') for z in (-1.6, .6, 2.8, 5.0)]
            for z in (-.6, 1.6, 3.8): k.box((0, 2.885, z), (.10, .03, .60), 0, MATTE, '#eef2ec')
    zr = (-1.70, -.94, -.18, .58, 1.34, 2.10, 2.86, 3.62, 4.38); zl = (-.42, .34, 1.10, 1.86, 2.62, 3.38, 4.14); bus_seats(k, (.74,), zr, .93, tex='seatfab'); bus_seats(k, (-.74,), zl, .93, tex='seatfab'); bus_seats(k, (0,), (5.10,), .93, w=2.1, tex='seatfab', bars=False)
    P = lambda s, z, x: person_meta(s * x, 1.42, z); near = [P(1, z, x) for z in zr[::2] for x in (.94, .54)] + [P(-1, z, x) for z in zl[::2] for x in (.94, .54)]; rest = [P(1, z, x) for z in zr[1::2] for x in (.94, .54)] + [P(-1, z, x) for z in zl[1::2] for x in (.94, .54)] + [P(1, 5.10, x) for x in (-.8, -.27, .27, .8)]
    return dict(len=9.72, wid=2.45, hei=3.05, cz=.85, wheelbase=5.0, track=2.08, wheelR=R, mass=7600, **{'class': 'bus'}, seats=[person_meta(.66, 1.46, -2.74, pose='drive')] + near + rest, doors=[dict(x=1.36, z=-2.90), dict(x=-1.46, z=-1.45)], hang=dict(x=-1.13, y=.72, z=-1.45, yaw=1.57), floor=.95, rail=2.60, eye=[.66, 2.13, -2.86], stand=[dict(x=0, z=z, yaw=y) for z, y in ((-1.5, 0), (-.8, 1.57), (-.1, -1.57), (.6, 0), (1.3, 1.57), (2.0, -1.57), (2.7, 3.14), (3.4, 1.57), (4.1, -1.57))], roof=dict(y=2.93, x=1.02, z0=-2.6, z1=4.6),
                head=[[.81, .86, -4.03], [-.81, .86, -4.03]], tail=[[1.01, .83, 5.74], [-1.01, .83, 5.74]], exhaust=[-.55, .38, 5.85], cam=dict(dist=11.5, h=3.5), horn='bus', livbox=LIVBOX, hub=dict(x=.66, y=1.64, z=-3.26, r=.235, tilt=.95), vars=[PLV, [.25, 0, 4, 3.3], [.25, 0, 4, 5.7], [.25, 0, 4, 9.1]], paints=[int(p, 16) for p, _ in LIVERY], liv=[l for _, l in LIVERY], dirt=.30)


def onebox(k, S):
    """Van or truck cab: one shell from sill to roof, symmetrical, windows cut out of it."""
    q = k.q; lod = k.lod; k.cabin = S.get('cabin', True); R, Ra, arcs = S['R'], S['Ra'], S['arches']
    b = Shell(S['W'], S['zf'], S['zr'], S['y0'], S['y1'], disp=S.get('disp') if lod < 2 else None, yref=S.get('yref', .8), **S['b']); hy = lambda y: float(b._v(np.array([b.k[2] + .5 * (b.k[3] - b.k[2])]), np.array([y]))[0]); nr = q(4, 1, 0); rd = lambda p, r: rounded(p, r, nr) if nr else np.asarray(p, f64); st = q(.07, .3, 9)
    us = q(lines((0, b.k[1], 4), (b.k[1], b.k[2], 6), (b.k[2], b.k[3], S.get('nside', 14)), (b.k[3], b.k[4], 4), (b.k[4], b.U, 3)), lines((0, b.k[1], 2), (b.k[1], b.k[2], 3), (b.k[2], b.k[3], 4), (b.k[3], b.k[4], 2), b.U), lines(0, b.k[1], b.k[2], b.k[3], b.k[4], b.U)); vs = q(lines(0, *[hy(y) for y in S['ylines']], (1, 2, 3)), lines(0, *[hy(y) for y in S['ylines'][1::2]], 1, 1.5, 2), lines(0, hy(S['ylines'][len(S['ylines']) // 2]), 1, 2))
    ar = unary_union([b.side(arch(z, R + .005, Ra, q(24, 9, 4), .2), .2) for z in arcs]) if arcs else Polygon(); soft = lambda a, d: b.grow(b.grow(a, -d), d) if lod == 0 else a; ws = b.front(rd(*S['ws']), st); rw = b.rear(rd(*S['rw']), st) if 'rw' in S else Polygon(); sw = [b.side(rd(*w), st) for w in (S['wins'] if lod < 2 else S.get('wins2', S['wins']))]; swu = unary_union(sw); lamp = soft(b.mix(S['lamp']), .012); tail = soft(b.mix(S['tail']), .010) if 'tail' in S else Polygon()
    gr = b.front(rd(*S['grille'][:2]), st) if 'grille' in S else Polygon(); low = b.front(rd(*S['low']), st) if 'low' in S and lod < 2 else Polygon(); plr = b.rear(rd(*S['plr']), st) if 'plr' in S and lod == 0 else Polygon(); full = b.band(); regs = [ws, rw, swu, lamp, tail, gr, low, plr]; gaps = unary_union([b.sline(p, w) for p, w in S.get('lines', [])] + [b.rline(p, w) for p, w in S.get('rlines', [])] + [b.fline(p, w) for p, w in S.get('flines', [])]).difference(unary_union(regs + [ar])) if lod == 0 else Polygon()
    body = full.difference(unary_union(regs + [ar, gaps])) if lod < 2 else full; two = S.get('two'); dg = None
    if lod == 0 and 'door' in S: # front doors on both sides, and a sliding one on the left for the vans
        dg = [(b.side(S['door'], .05), 10)]; leaf(k, b, 0, (min(z for z, y in S['door'][:3]), max(z for z, y in S['door'])), S.get('handles', []), S.get('yref', .8))
        if 'slide' in S: z0, z1, y0, y1 = S['slide']; dg.append((b.side([(z0, y0), (z1, y0), (z1, y1), (z0, y1)], .05), 15)); k.doors.append(dict(s=[.10, round(z1 - z0, 3)], z=round((z0 + z1) / 2, 3), p=[round(-float(b.W(.95)), 3), .95, round(z0 + .15, 3)]))
    with k.mirror():
        rim = [(ar, .055, PAINT, '#ffffff')] if lod == 0 and arcs else None
        if two and lod < 2: lowp = b.side([(-9, two[0]), (9, two[0]), (9, -1), (-9, -1)], 99).union(b.band(-.1, hy(two[0]))); b.fill(k, body.difference(lowp), us, vs, rim=rim); b.fill(k, body.intersection(lowp), us, vs, two[2], two[1], off=.003, rim=rim)
        else: skin(k, b, body, us, vs, door=dg, jamb=.045, rim=rim)
        for y0, y1, cl, m in S.get('bands', []): skin(k, b, (body if lod < 2 else full).intersection(b.band(hy(y0), hy(y1))), us, vs, m, cl, door=dg, off=q(.003, .003, .02))
        if lod == 0: skin(k, b, gaps, us, vs, MATTE, '#050505', door=dg, off=-.007, ao=.5)
        ov = q(-.004, -.004, .025); b.fill(k, lamp, us, vs, HEAD, off=ov, uvf=boxuv(k, S.get('lamptex', 'lampcar'), lamp)); b.fill(k, tail, us, vs, TAIL, off=q(.004, .004, .025), uvf=boxuv(k, 'tailbus', tail)); b.fill(k, gr, us, vs, TEX, off=q(-.012, -.004, .02), uvf=boxuv(k, S['grille'][2], gr)) if 'grille' in S else None; b.fill(k, low, us, vs, MATTE, '#060606', off=q(-.04, -.01)); b.fill(k, plr, us, vs, PAINT, '#e0e0e0', off=-.018)
        if lod == 0:
            for reg, w, dep, cl, m in ((gr, .010, .022, S.get('grcol', '#ffffff'), CHROME), (low, .006, .05, '#141414', MATTE), (plr, .004, .025, '#ffffff', PAINT), (lamp, .008, .014, '#111111', MATTE), (tail, .006, .012, '#111111', MATTE)):
                if not reg.is_empty: b.fill(k, b.grow(reg, w).difference(reg), us, vs, m, cl, off=.004, rim=(reg, dep, m, cl))
        for i, w in enumerate(sw): skin(k, b, w, us, vs, GLASS if i not in S.get('blind', ()) else TEX, '#ffffff' if i not in S.get('blind', ()) else '#cfd8da', door=dg, off=q(-.006, -.004, .025))
        for w in (ws, rw): b.fill(k, w, us, vs, GLASS, off=q(-.006, -.004, .025))
        if lod == 0: skin(k, b, unary_union([b.grow(w, .014).difference(w) for w in [ws, rw] + sw if not w.is_empty]).difference(swu), us, vs, MATTE, '#0b0b0c', door=dg, off=.003, rim=[(w, .010, MATTE, '#0b0b0c') for w in [ws, rw] + sw if not w.is_empty])
        if lod == 0 or (lod == 1 and not k.cabin): 
            ln = b.band(hy(S['ylines'][0]), 1.5).difference(unary_union([ws, rw, swu])); a_ = (us[::2], [0, hy(S['belt']), 1, 1.5], INNER, S.get('incol', '#8b867b')); ds = [d for d, p in dg or []]; b.fill(k, ln.difference(unary_union(ds[:1])), *a_, off=-.045, flip=True, side=1 if len(ds) > 1 else 0); len(ds) > 1 and b.fill(k, ln.difference(unary_union(ds)), *a_, off=-.045, flip=True, side=-1)
            for d, p in dg or []:
                with k.on(part=p): b.fill(k, ln.intersection(d), *a_, off=-.03, flip=True, side=-1 if p == 15 else 0)
        for z in arcs: well(k, b, z, R + .005, Ra, S.get('inner', .50))
        if lod == 0:
            for z, y in S.get('handles', []):
                hd = dict(mat=S.get('hmat', MATTE), col=S.get('hcol', '#17181a'))
                p = in_door(dg, b, z, y)
                if p == 15: # only the left one slides
                    handle(k, b, z, y, side=1, **hd)
                    with k.at((0, 0, 0), R=np.diag([-1., 1, 1])), k.on(part=15): handle(k, b, z, y, side=1, **hd)
                else:
                    with k.on(part=p): handle(k, b, z, y, **hd)
        if 'mirror' in S: mirror_car(k, *S['mirror'], door=dg is not None)
        z0, z1 = float(b.zf(9.)), float(b.zr(9.)); H = crown(b, np.linspace(0, b.U, 120), S.get('roof', .05)); xs = q(lines((0, .9, 5)), [0, .5, .9], [0, .9]); zs = q(lines((z0 - .4, z1 + .3, S.get('nroof', 8))), lines((z0 - .4, z1 + .3, 3)), [-9, 9]); lid(k, b.ring(np.linspace(0, b.U, q(60, 24, 8))), H, xs, zs)
        if lod == 0: lid(k, b.ring(np.linspace(0, b.U, 26)), H, [0, .5, .9], [z0 - .4, (z0 + z1) / 2, z1 + .3], INNER, '#a29d90', flip=True, off=-.04)
        if lod < 2: under(k, b, q(24, 12))
    if lod == 0:
        if 'dash' in S: x, y, z, w = S['dash']; k.prism([(z - .30, y - .32), (z, y - .32), (z + .02, y - .08), (z - .06, y - .01), (z - .34, y)], 'x', -w, w, INNER, '#2b2925', bevel=.012); k.quad((-w, y - .27, z + .008), (w, y - .27, z + .008), (w, y - .09, z + .024), (-w, y - .09, z + .024), TEX, '#b0b0b0', 'dash')
        if 'floor' in S: fy, a, c, w = S['floor']; k.quad((-w, fy, c), (w, fy, c), (w, fy, a), (-w, fy, a), INNER, '#2b2925')
        for a, c in S.get('wipers', []): wiper(k, a, c)
    if lod < 2:
        for p in S.get('plates', []): plate(k, *p[0], **p[1])
    return b, us, vs, hy


def van_spec():
    R, zF, zR = .325, -1.285, 1.285; w1 = [(-.44, 1.09), (.55, 1.09), (.55, 1.69), (-.44, 1.70)]; w2 = [(.63, 1.09), (1.52, 1.09), (1.52, 1.68), (.63, 1.69)]; w3 = [(1.60, 1.09), (2.26, 1.09), (2.18, 1.66), (1.60, 1.68)]
    return dict(R=R, Ra=.385, arches=(zF, zR), W=curve((.22, .775), (.36, .825), (.60, .845), (.85, .845), (1.08, .828), (1.5, .772), (1.95, .69)), zf=curve((.22, -2.06), (.38, -2.15), (.60, -2.15), (.80, -2.09), (.98, -1.985), (1.04, -1.93), (1.3, -1.62), (1.6, -1.30), (1.85, -1.04), (2.0, -.86)), zr=curve((.25, 2.38), (.42, 2.46), (.7, 2.47), (1.1, 2.455), (1.6, 2.41), (2.0, 2.31)), y0=curve((-2.2, .22), (0, .24), (2.5, .30)), y1=curve((-1.2, 1.84), (-.8, 1.90), (-.2, 1.935), (1.4, 1.94), (2.4, 1.915)), yref=.8, belt=1.05,
        b=dict(rf=.32, rr=.16, bowf=.15, bowr=.05, roll=.10, depth=.8), disp=bump_lines((.90, .0, .010), (.62, .12, .008), [(zF, R), (zR, R)], .385, .014, (-1.6, -1.2, 2.2, 2.4)), ylines=[.42, .66, .88, 1.04, 1.36, 1.70], nside=11, ws=([(-.001, 1.075), (.735, 1.09), (.635, 1.74), (-.001, 1.765)], [0, .07, .07, 0]), rw=([(-.001, 1.12), (.64, 1.12), (.59, 1.68), (-.001, 1.70)], [0, .07, .07, 0]), wins=[([(-1.42, 1.085), (-1.05, 1.42), (-.80, 1.66), (-.52, 1.695), (-.52, 1.085)], [.03, .1, .08, .04, .04]), (w1, .05), (w2, .05), (w3, .06)], wins2=[([(-1.40, 1.09), (-.80, 1.66), (2.18, 1.66), (2.26, 1.09)], 0)],
        lamp=[('f', .43, .665), ('f', .44, .845), ('s', -1.83, .905), ('s', -1.79, .73)], tail=[('r', .665, .72), ('r', .665, 1.04), ('s', 2.385, 1.04), ('s', 2.385, .72)], grille=([(-.001, .70), (.38, .70), (.38, .82), (-.001, .83)], [0, .02, .02, 0], 'grille'), low=([(-.001, .34), (.52, .34), (.56, .46), (-.001, .47)], [0, .03, .03, 0]), plr=([(-.001, .74), (.27, .74), (.27, .90), (-.001, .90)], [0, .02, .02, 0]),
        lines=[([(-1.46, .92), (-1.40, 1.06)], .004), ([(-.88, .50), (-.92, .30), (-.50, .29), (-.48, 1.07), (-.48, 1.73)], .004), ([(.59, .28), (.59, 1.74)], .004), ([(-.48, .98), (1.75, .98)], .004), ([(-.48, .29), (.59, .29)], .004), ([(-1.70, .56), (-2.0, .57)], .003)], rlines=[([(.655, .54), (.655, 1.70)], .004), ([(.655, .545), (0, .545)], .004)],
        handles=[(-.62, .95), (-.33, .95)], slide=(-.48, .59, .29, 1.74), door=[(-1.43, .56), (-1.46, .92), (-1.44, 1.05), (-1.14, 1.42), (-.86, 1.78), (-.48, 1.78), (-.48, .29), (-.50, .29), (-.92, .30), (-.90, .50), (-1.0, .62), (-1.2, .73), (-1.35, .72)], mirror=((1.00, 1.22, -1.38), (.17, .26, .09), '#17181a', MATTE, (.80, 1.08, -1.46)), dash=(0, 1.05, -1.18, .74), floor=(.46, -1.5, 2.3, .74), wipers=[((.52, 1.045, -1.90), ((.64, 1.10, -1.76), (.05, 1.09, -1.925))), ((-.08, 1.05, -1.955), ((.0, 1.09, -1.93), (-.58, 1.10, -1.80)))], plates=[((0, .82, 2.462), dict(w=.42, h=.12)), ((0, .56, -2.172), dict(back=False, w=.42, h=.12))], roof=.045)


def van_common(k, S):
    b, us, vs, hy = onebox(k, S); seat(k, .40, .82, -.62, .50, .48, .60, '#4b4a48'); seat(k, -.40, .82, -.62, .50, .48, .60, '#4b4a48'); steer_wheel(k, .40, 1.13, -1.08, R=.19, tilt=.75)
    for x, z, s in ((-.735, -1.285, 1), (.735, -1.285, 1), (-.735, 1.285, 0), (.735, 1.285, 0)): k.wheels.append(dict(geo='w', x=x, y=S['R'], z=z, steer=s))
    wheel(k, 'w', S['R'], .19, .19, 'cap')
    if k.lod == 0: k.bar((-.50, .27, 1.9), (-.50, .27, 2.50), .026, 8, mat=CHROME, col='#77706a', sym=False)
    return b, us, vs, hy
VAN_META = dict(len=4.65, wid=1.69, hei=1.99, cz=.15, wheelbase=2.57, track=1.47, wheelR=.325, mass=1650)


def microbus(k):
    b, us, vs, hy = van_common(k, van_spec()); [bench(k, .80, z, 1.30, .44, .56, '#6b6458') for z in (.42, 1.22, 1.95)]
    return dict(**VAN_META, **{'class': 'van'}, seats=[person_meta(.40, .84, -.60, pose='drive'), person_meta(-.40, .84, -.60)] + [person_meta(x, .82, z) for z in (.44, 1.24) for x in (-.42, 0, .42)], doors=[dict(x=.92, z=-.80), dict(x=-.92, z=-.80), dict(x=-.92, z=.05)], head=[[.62, .78, -2.03], [-.62, .78, -2.03]], tail=[[.74, .88, 2.42], [-.74, .88, 2.42]], exhaust=[-.50, .27, 2.52], cam=dict(dist=6.2, h=2.1), horn='van', hub=dict(x=.40, y=1.13, z=-1.08, r=.19, tilt=.75), paints=[0xd8d9d6, 0xd8d9d6, 0xa9adb0, 0xb9b39a, 0x2d4a6a, 0x5c1016], vars=[PLV])
def ambulance(k):
    S = van_spec(); S['blind'] = (1, 2, 3); S['bands'] = [(.90, .985, '#c4101c', TEX), (1.0, 1.02, '#c4101c', TEX)]; b, us, vs, hy = van_common(k, S)
    if k.lod < 2:
        g = b.side([(-.30, .62), (1.02, .62), (1.02, .86), (-.30, .86)]); decal(k, b, g, us, vs, 'ambulance', off=.006); w = b.side([(-.40, 1.20), (.52, 1.20), (.52, 1.58), (-.40, 1.58)]); cx, cy = .06, 1.39
        cr = b.side([(cx - .05, cy - .16), (cx + .05, cy - .16), (cx + .05, cy - .05), (cx + .16, cy - .05), (cx + .16, cy + .05), (cx + .05, cy + .05), (cx + .05, cy + .16), (cx - .05, cy + .16), (cx - .05, cy + .05), (cx - .16, cy + .05), (cx - .16, cy - .05), (cx - .05, cy - .05)], .2)
        with k.mirror(): b.fill(k, cr, us, vs, TEX, '#1457b0', off=.004)
        with k.on(sym=False): k.quad((-.42, .57, 2.484), (.42, .57, 2.484), (.42, .69, 2.484), (-.42, .69, 2.484), PAINT, '#ffffff', 'ambulance')
    lightbar(k, 1.965, -.45, 1.10)
    if k.lod == 0: k.pillow((-.30, .80, 1.35), (.55, .12, 1.7), .3, 12, 6, INNER, '#dfe3e4', sym=False); bench(k, .80, 1.3, .40, 1.5, .1, '#4b6a7a', x=.50)
    return dict(**{**VAN_META, 'hei': 2.12}, **{'class': 'van'}, seats=[person_meta(.40, .84, -.60, pose='drive'), person_meta(-.40, .84, -.60), person_meta(.50, .82, 1.0, 1.57)], doors=[dict(x=.92, z=-.80), dict(x=-.92, z=-.80), dict(x=0, z=2.65)], head=[[.62, .78, -2.03], [-.62, .78, -2.03]], tail=[[.74, .88, 2.42], [-.74, .88, 2.42]], exhaust=[-.50, .27, 2.52], cam=dict(dist=6.4, h=2.2), horn='van', siren=[0, 2.05, -.45], hub=dict(x=.40, y=1.13, z=-1.08, r=.19, tilt=.75), paints=[0xe9ebea], vars=[PLV], dirt=-.12)


def small_cab(zb, W=.80, R=.29, zF=-1.10, y0=.40, front=-1.80, H=1.86, green=True):
    """One-tonne truck cab ending at z = zb."""
    f = front
    return dict(R=R, Ra=R + .065, arches=(zF,), cabin=True, W=curve((y0 - .02, W - .05), (y0 + .15, W - .005), (.80, W), (1.0, W - .01), (1.4, W - .055), (H, W - .12)), zf=curve((y0 - .02, f + .05), (y0 + .12, f), (.75, f + .01), (.95, f + .06), (1.05, f + .12), (1.35, f + .32), (1.65, f + .54), (H, f + .74)), zr=curve((y0, zb), (H, zb - .02)), y0=y0, y1=curve((f + .5, H - .09), (f + .85, H - .03), (zb, H - .02)), yref=.8, belt=1.02, b=dict(rf=.24, rr=.07, bowf=.09, bowr=.0, roll=.08, depth=.6), ylines=[y0 + .1, .62, .80, .96, 1.10, 1.35, 1.60], nside=6, nroof=5,
        ws=([(-.001, 1.05), (W - .10, 1.06), (W - .17, 1.62), (-.001, 1.64)], [0, .06, .06, 0]), rw=([(-.001, 1.12), (.45, 1.12), (.45, 1.52), (-.001, 1.52)], [0, .05, .05, 0]), wins=[([(f + .50, 1.05), (f + .80, 1.40), (f + .98, 1.60), (zb - .14, 1.62), (zb - .14, 1.05)], [.03, .1, .05, .05, .04])],
        lamp=[('f', W - .34, .70), ('f', W - .33, .87), ('s', f + .26, .875), ('s', f + .24, .71)], grille=([(-.001, .72), (W - .40, .72), (W - .40, .84), (-.001, .85)], [0, .02, .02, 0], 'grille2'), low=([(-.001, y0 + .08), (.48, y0 + .08), (.48, y0 + .18), (-.001, y0 + .18)], [0, .02, .02, 0]), lines=[([(f + .42, .80), (f + .46, 1.04)], .004), ([(zb - .09, y0 + .05), (zb - .09, 1.66)], .004), ([(zF + R + .10, y0 + .05), (zb - .09, y0 + .05)], .004)], handles=[(zb - .22, .94)], door=[(f + .42, .80), (f + .46, 1.04), (f + .74, 1.40), (f + .96, 1.68), (zb - .09, 1.68), (zb - .09, y0 + .05), (zF + R + .12, y0 + .05), (zF + R + .09, .62), (zF + .12, .80), (zF - .05, .80)], mirror=((W + .15, 1.20, f + .46), (.15, .24, .07), '#17181a', MATTE, (W - .03, 1.06, f + .46)), dash=(0, 1.02, f + .52, W - .16), floor=(.55, f + .4, zb, W - .08), wipers=[((.45, 1.01, f + .14), ((.55, 1.07, f + .22), (.02, 1.07, f + .14))), ((-.12, 1.01, f + .11), ((-.05, 1.07, f + .13), (-.55, 1.07, f + .22)))], plates=[((0, y0 + .06 + .16, f - .025), dict(back=False, green=green, w=.42, h=.12))], roof=.04)
def ladder(k, z0, z1, y, x=.36, h=.12, col='#1c1d1f'):
    with k.mirror():
        k.box((x, y, (z0 + z1) / 2), (.07, h, z1 - z0), .004, MATTE, col)
    if k.lod == 0: [k.box((0, y, z), (2 * x, h * .7, .06), 0, MATTE, col, sym=False) for z in np.linspace(z0 + .1, z1 - .1, 5)]
def boxpanel(k, x, y0, y1, z0, z1, n, mat=PAINT, col='#ffffff', rib=.018, th=.05):
    """Ribbed cargo side at x (right side, mirrored by the caller)."""
    m = k.q(n, 0, 0); k.box((x - th / 2, (y0 + y1) / 2, (z0 + z1) / 2), (th, y1 - y0, z1 - z0), .006, mat, col)
    for i in range(m): z = z0 + (z1 - z0) * (i + .5) / m; k.prism([(z - .045, x), (z - .025, x + rib), (z + .025, x + rib), (z + .045, x)], 'z', 0, 0) if False else k.box((x + rib / 2, (y0 + y1) / 2, z), (rib, y1 - y0 - .06, .06), .005, mat, col)


def pickup(k):
    """Covered van: small cab and a tin box."""
    q = k.q; R, zF, zR = .30, -1.25, 1.25; S = small_cab(-.62, R=R, zF=zF, front=-1.98); onebox(k, S); seat(k, .36, .86, -.92, .48, .44, .56, '#33363a'); seat(k, -.36, .86, -.92, .48, .44, .56, '#33363a'); steer_wheel(k, .36, 1.16, -1.34, R=.19, tilt=.8); ladder(k, -.62, 2.42, .56)
    y0, y1, z0, z1, X = .72, 2.42, -.52, 2.42, .87
    with k.mirror():
        boxpanel(k, X, y0, y1, z0, z1, 9, MATTE, '#c9cdce'); k.box((X - .02, y1 + .01, (z0 + z1) / 2), (.07, .05, z1 - z0 + .02), .008, CHROME, '#b9bcbe'); k.box((X - .02, y0, (z0 + z1) / 2), (.07, .06, z1 - z0 + .02), .008, MATTE, '#2b2c2e')
        for z in (z0, z1): k.box((X - .02, (y0 + y1) / 2, z), (.07, y1 - y0, .05), .008, CHROME, '#b9bcbe')
        k.box((X / 2 - .02, (y0 + y1) / 2, z1 - .01), (X - .07, y1 - y0 - .06, .04), .006, MATTE, '#c4c8c9')
        if k.lod == 0:
            k.bar((.10, y0 + .05, z1 + .035), (.10, y1 - .05, z1 + .035), .012, 6, mat=CHROME, col='#8a8c8e'); k.box((.10, y0 + .55, z1 + .045), (.06, .10, .03), .006, MATTE, '#2b2c2e'); k.bar((.13, y0 + .55, z1 + .055), (.36, y0 + .50, z1 + .055), .010, 6, mat=CHROME, col='#8a8c8e')
            for y in (y0 + .2, y0 + .8, y1 - .2): k.box((X - .10, y, z1 + .018), (.16, .05, .02), .004, MATTE, '#77797b')
            k.box((.62, .52, zR), (.30, .02, .50), 0, MATTE, '#17181a'); k.quad((.60, .25, 1.66), (.86, .25, 1.66), (.86, .68, 1.62), (.60, .68, 1.62), RUBBER, '#161616')
        k.box((.70, .62, z1 + .02), (.14, .10, .05), .01 if k.lod == 0 else 0, TAIL, '#ffffff', uv=None); k.chunks[-1]['C'][:] = L('#b0141f')
    with k.on(sym=False):
        k.box((0, y1 + .02, (z0 + z1) / 2), (2 * X - .08, .03, z1 - z0), .004, MATTE, '#b4b8b9'); k.box((0, (y0 + y1) / 2, z0 + .01), (2 * X - .1, y1 - y0, .04), .004, MATTE, '#b9bdbe'); k.box((0, .52, z1 + .06), (1.62, .10, .07), .012, MATTE, '#26282a'); plate(k, 0, .66, z1 + .06, green=True, w=.42, h=.12)
        if k.lod < 2: k.box((.40, .52, .0), (.24, .26, .70), .02, MATTE, '#2d2e30')
    for x, z, s in ((-.69, zF, 1), (.69, zF, 1), (-.66, zR, 0), (.66, zR, 0)): k.wheels.append(dict(geo='w', x=x, y=R, z=z, steer=s))
    wheel(k, 'w', R, .175, .17, 'steel', None, '#c9cbcc')
    return dict(len=4.55, wid=1.78, hei=2.46, cz=.22, wheelbase=2.50, track=1.36, wheelR=R, mass=1700, **{'class': 'van'}, seats=[person_meta(.36, .88, -.90, pose='drive'), person_meta(-.36, .88, -.90)], doors=[dict(x=.95, z=-1.05), dict(x=-.95, z=-1.05)], head=[[.60, .79, -1.94], [-.60, .79, -1.94]], tail=[[.70, .62, 2.47], [-.70, .62, 2.47]], exhaust=[-.50, .30, 2.40], cam=dict(dist=6.6, h=2.6), horn='van', hub=dict(x=.36, y=1.16, z=-1.34, r=.19, tilt=.8), paints=[0x1c4a8a, 0xd8d9d6, 0x1c4a8a, 0x2f6b4a, 0x9c2a20], vars=[PLV], dirt=.05)


def truck(k):
    """Five-tonne open truck with painted boards."""
    q = k.q; R, zF, zR = .47, -2.05, 2.05; W = 1.08
    S = dict(R=R, Ra=.57, arches=(zF,), cabin=True, W=curve((.52, 1.02), (.75, W), (1.5, W), (2.1, 1.03), (2.6, .97)), zf=curve((.52, -3.06), (.80, -3.12), (1.3, -3.11), (1.55, -3.07), (2.3, -2.93), (2.6, -2.86)), zr=-1.35, y0=.55, y1=2.46, yref=1.2, belt=1.50, b=dict(rf=.20, rr=.06, bowf=.09, bowr=0, roll=.12, depth=.6), disp=dents(8, .005, 4, (-2.9, -1.5), (.9, 1.3), .02, 1.5), ylines=[.75, .95, 1.15, 1.35, 1.52, 1.85, 2.2], nside=7, nroof=5,
        ws=([(-.001, 1.56), (.92, 1.56), (.88, 2.22), (-.001, 2.24)], [0, .07, .07, 0]), rw=([(-.001, 1.62), (.55, 1.62), (.55, 2.10), (-.001, 2.10)], [0, .05, .05, 0]), wins=[([(-2.76, 1.54), (-2.62, 2.18), (-1.55, 2.18), (-1.55, 1.54)], [.05, .06, .05, .04])], lamp=[('f', .56, .90), ('f', .56, 1.12), ('f', .97, 1.12), ('f', .97, .90)], lamptex='lampbus', grille=([(-.001, .86), (.50, .86), (.50, 1.36), (-.001, 1.36)], [0, .02, .02, 0], 'grille2'), lines=[([(-2.83, 1.0), (-2.80, 1.52), (-2.66, 2.22)], .004), ([(-1.50, .60), (-1.50, 2.22)], .004)], handles=[(-1.66, 1.42)], door=[(-2.83, 1.10), (-2.80, 1.52), (-2.66, 2.26), (-1.50, 2.26), (-1.50, .75), (-1.55, .75), (-1.75, 1.04), (-2.1, 1.10)], mirror=((1.34, 1.90, -3.02), (.19, .36, .06), '#17181a', MATTE, (1.02, 2.24, -2.84)), dash=(0, 1.55, -2.55, .95), floor=(1.0, -2.9, -1.4, 1.0), wipers=[((.62, 1.53, -3.12), ((.18, 1.62, -3.125), (.60, 2.10, -3.01))), ((-.15, 1.53, -3.17), ((-.62, 1.62, -3.12), (-.18, 2.10, -3.05)))], plates=[((0, .69, -3.285), dict(back=False, green=True, w=.46, h=.16))], roof=.05)
    onebox(k, S); seat(k, .55, 1.42, -1.85, .50, .46, .56, '#3a3230', head=False); seat(k, -.45, 1.42, -1.85, .90, .46, .56, '#3a3230', head=False); steer_wheel(k, .55, 1.70, -2.36, R=.225, tilt=.9, rim=.016); ladder(k, -1.35, 4.05, .82, .42, .20)
    y0, y1, z0, z1, X = 1.10, 1.95, -1.18, 4.10, 1.16
    with k.mirror():
        k.box((X - .025, (y0 + y1) / 2, (z0 + z1) / 2), (.05, y1 - y0, z1 - z0), 0, MATTE, '#6b4a2a')
        for i in range(3): a = z0 + .04 + i * (z1 - z0 - .08) / 3; b_ = a + (z1 - z0 - .08) / 3 - .06; k.quad((X + .004, y0 + .05, b_), (X + .004, y0 + .05, a), (X + .004, y1 - .06, a), (X + .004, y1 - .06, b_), TEX, '#ffffff', 'truckart') if k.lod == 2 else k.box((X + .006, (y0 + y1) / 2, (a + b_) / 2), (.03, y1 - y0 - .06, b_ - a), .006, TEX, '#ffffff', faces=None); _art(k, X, y0, y1, a, b_) if k.lod < 2 else None
        for z in q(np.linspace(z0 + .02, z1 - .02, 7), np.linspace(z0 + .02, z1 - .02, 4), []): k.box((X + .035, (y0 + y1) / 2 - .05, z), (.055, y1 - y0 + .16, .07), .006, PAINT, '#ffffff')
        for y in (y1, y0): k.box((X + .005, y, (z0 + z1) / 2), (.09, .07, z1 - z0 + .06), .008, PAINT, '#ffffff')
        k.quad((0, y0 + .05, z1), (X - .05, y0 + .05, z1), (X - .05, y0 + .05, z0), (0, y0 + .05, z0), TEX, '#cfcfcf', 'wood')
        if k.lod == 0:
            for z in np.linspace(z0 + .5, z1 - .3, 6): k.bar((X - .04, y1 - .02, z), (X - .04, y1 + .10, z), .012, 5, mat=MATTE, col='#4a4c4e')
            k.quad((.60, .20, 2.72), (1.10, .20, 2.72), (1.10, 1.02, 2.66), (.60, 1.02, 2.66), RUBBER, '#161616'); k.tube([(1.02, .62, -1.1), (1.02, .62, 1.2)], .022, 6, mat=MATTE, col='#c9a21c'); k.tube([(1.02, .90, -1.1), (1.02, .90, 1.2)], .018, 6, mat=MATTE, col='#c9a21c')
        k.box((.95, .86, z1 + .06), (.16, .30, .05), .01 if k.lod == 0 else 0, TAIL, '#ffffff', uv='tailbus')
    with k.on(sym=False):
        k.box((0, y0, (z0 + z1) / 2), (2 * X - .06, .08, z1 - z0), 0, MATTE, '#3b2a1a'); k.box((0, (y0 + y1) / 2, z1), (2 * X - .02, y1 - y0, .06), .008, TEX, '#ffffff'); 
        if k.lod < 2: _tail(k, X, y0, y1, z1 + .032)
        k.box((0, (y0 + y1) / 2 + .20, z0), (2 * X - .02, y1 - y0 + .40, .06), .008, PAINT, '#ffffff'); k.box((0, .72, 4.24), (2.2, .16, .10), .012, MATTE, '#2b2c2e'); plate(k, 0, .90, 4.20, green=True, w=.46, h=.16)
        k.prism([(-1.09, -2.60), (-1.11, -3.06), (-.75, -3.24), (.75, -3.24), (1.11, -3.06), (1.09, -2.60), (1.03, -2.60), (1.03, -3.0), (-1.03, -3.0), (-1.03, -2.60)], 'y', .56, .82, PAINT, '#ffffff', bevel=.02 if k.lod == 0 else 0) if k.lod < 2 else k.box((0, .69, -3.12), (2.2, .24, .16), 0, PAINT, '#ffffff')
        # painted crown over the cab
        with k.at((0, 2.60, -2.60), rx=.10): k.prism([(-1.06, -.13), (1.06, -.13), (1.06, .16), (.55, .22), (0, .34), (-.55, .22), (-1.06, .16)], 'z', -.03, .03, TEX, '#f2c230', bevel=0); k.quad((.98, -.10, -.034), (-.98, -.10, -.034), (-.98, .15, -.034), (.98, .15, -.034), TEX, '#ffffff', (1024 + 4, 1280 + 30, 504, 190))
        if k.lod < 2:
            k.lathe([(0, .55), (.26, .55), (.29, .50), (.29, -.50), (.26, -.55), (0, -.55)], q(14, 8), (.86, .80, -.42), 'z', MATTE, '#2d2e30'); k.box((-.86, .82, -.40), (.40, .36, .70), .02, MATTE, '#33363a'); [k.bar((-.95, R, z), (.95, R, z), .075, q(8, 5), mat=MATTE, col='#1a1a1b') for z in (zF, zR)]; k.ball((0, R, zR), (.19, .19, .24), q(10, 6), q(6, 4), MATTE, '#1a1a1b'); k.bar((0, .62, -1.3), (0, R, zR), .045, q(8, 4), mat=MATTE, col='#2a2a2b')
        if k.lod == 0:
            for i in range(22): tassel(k, (-.90 + i * .0857, 2.44, -2.99), .075, .013, TASS_[i % 5])
    for sd in (1, -1): k.wheels += [dict(geo='w', x=sd * .95, y=R, z=zF, steer=1), dict(geo='d', x=sd * .90, y=R, z=zR, steer=0)]
    wheel(k, 'w', R, .27, .24, 'steel', None, '#c4402a'); wheel(k, 'd', R, .27, .46, 'steel', None, '#c4402a')
    return dict(len=7.40, wid=2.42, hei=2.95, cz=.50, wheelbase=4.10, track=1.90, wheelR=R, mass=5200, **{'class': 'truck'}, seats=[person_meta(.55, 1.45, -1.83, pose='drive'), person_meta(-.45, 1.45, -1.83)], doors=[dict(x=1.25, z=-2.20), dict(x=-1.25, z=-2.20)], head=[[.72, 1.01, -3.08], [-.72, 1.01, -3.08]], tail=[[.95, .86, 4.20], [-.95, .86, 4.20]], exhaust=[-.70, .50, 1.0], cam=dict(dist=9.6, h=3.3), horn='truck', hub=dict(x=.55, y=1.70, z=-2.36, r=.225, tilt=.9), paints=[0xd9a514, 0x1c5aa0, 0xc4401c, 0x2f7a4a], vars=[PLV], dirt=.2)
TASS_ = ['#ffd21a', '#e2145a', '#ffffff', '#12a34a', '#ff7a1c']
def _art(k, X, y0, y1, a, b): k.quad((X + .0225, y0 + .06, b - .03), (X + .0225, y0 + .06, a + .03), (X + .0225, y1 - .07, a + .03), (X + .0225, y1 - .07, b - .03), TEX, '#ffffff', 'truckart')
def _tail(k, X, y0, y1, z): k.quad((-X + .05, y0 + .05, z), (X - .05, y0 + .05, z), (X - .05, y1 - .05, z), (-X + .05, y1 - .05, z), TEX, '#ffffff', 'truckart')


def leguna(k):
    """Human hauler: a little truck cab with a home-made bench body."""
    q = k.q; R, zF, zR = .275, -1.10, 1.10; S = small_cab(-.62, W=.74, R=R, zF=zF, y0=.36, front=-1.80, H=1.82); onebox(k, S); seat(k, .34, .84, -.88, .46, .42, .54, '#3a2a22'); seat(k, -.34, .84, -.88, .46, .42, .54, '#3a2a22'); steer_wheel(k, .34, 1.14, -1.25, R=.18, tilt=.8); ladder(k, -.62, 2.0, .50, .33, .10)
    X, z0, z1, yf = .74, -.52, 2.00, .66; n = q(7, 4, 3); BR = dict(mat=GLOSS, col='#c9ccce')
    H = lambda x: 1.98 - .10 * (np.abs(x) / X) ** 2.6; xs = np.linspace(0, X, q(7, 4, 3)); sides = b_ = None
    with k.mirror():
        k.box((X - .012, (yf + 1.10) / 2, (z0 + z1) / 2), (.024, 1.10 - yf, z1 - z0), .004, PAINT, '#ffffff'); k.box((X, 1.11, (z0 + z1) / 2), (.05, .035, z1 - z0), .006, **BR); k.box((X, yf, (z0 + z1) / 2), (.05, .05, z1 - z0), .006, MATTE, '#2b2c2e')
        if k.lod < 2: k.quad((X + .003, .80, z1 - .10), (X + .003, .80, z0 + .10), (X + .003, .98, z0 + .10), (X + .003, .98, z1 - .10), PAINT, '#ffffff', 'fender') if False else None
        for z in q(np.linspace(z0 + .02, z1 - .02, 5), np.linspace(z0 + .02, z1 - .02, 3), np.linspace(z0 + .02, z1 - .02, 3)): k.bar((X, yf, z), (X, 1.90, z), .016, n, **BR)
        if k.lod < 2: [k.bar((X, y, z0), (X, y, z1), .010, q(5, 3), **BR) for y in q((1.30, 1.72), (1.30,))]
        P = np.stack([np.stack([xs, H(xs), np.full(len(xs), z)], 1) for z in (z0 - .10, z1 + .16)]); k.grid(P, PAINT, '#ffffff'); k.grid(P - A(0, .02, 0), MATTE, '#a8a294', flip=True) if k.lod < 2 else None; r = P[:, -1]; k.quad(r[0] - A(0, .07, 0), r[1] - A(0, .07, 0), r[1], r[0], PAINT, '#e4e4e4'); c = k.chunks[-1]; c['N'] = -c['N']; c['T'] = c['T'][:, ::-1]
        for e, z in ((0, z0 - .10), (1, z1 + .16)): Q = np.stack([P[e], P[e] - A(0, .06, 0)]); k.grid(Q, PAINT, '#e4e4e4', flip=e == 0)
        k.box((X - .21, 1.00, (z0 + z1) / 2), (.36, .08, z1 - z0 - .08), .015, MATTE, '#7a1c24'); k.box((X - .045, 1.32, (z0 + z1) / 2), (.045, .34, z1 - z0 - .12), .012, MATTE, '#7a1c24') if k.lod < 2 else None; k.box((X - .36, .82, (z0 + z1) / 2), (.03, .28, z1 - z0 - .10), 0, MATTE, '#3a3c3e') if k.lod < 2 else None
        if k.lod < 2: k.tube([(X - .22, 1.80, z0), (X - .22, 1.80, z1 + .10)], .011, q(6, 3), **BR); k.tube(fillet([(X - .02, .70, z1 + .02), (X - .02, .70, z1 + .16), (X - .02, 1.86, z1 + .16)], .05, q(3, 1)), .014, q(6, 3), **BR)
        k.box((X - .10, .56, z1 + .03), (.12, .16, .04), .008 if k.lod == 0 else 0, TAIL, '#ffffff', uv='tailbus'); guard(k, zR, R, R + .06, .62, .22, 0, 180, MATTE, '#17181a', None) if k.lod < 2 else None
    with k.on(sym=False):
        k.box((0, yf, (z0 + z1) / 2), (2 * X, .04, z1 - z0), 0, MATTE, '#4a4c4e'); k.box((0, .88, z0), (2 * X, .46, .03), 0, PAINT, '#ffffff'); k.box((0, .40, z1 + .17), (1.10, .035, .24), .006 if k.lod == 0 else 0, MATTE, '#55585a')
        if k.lod < 2: k.bar((-X, 1.60, z0), (X, 1.60, z0), .012, 5, **BR); [k.bar((s * .45, .60, z1), (s * .45, .40, z1 + .12), .014, 5, mat=MATTE, col='#2b2c2e') for s in (1, -1)]; k.box((0, 1.955, z1 + .175), (.92, .20, .02), .004, MATTE, '#7a1420'); k.quad((-.44, 1.865, z1 + .187), (.44, 1.865, z1 + .187), (.44, 2.045, z1 + .187), (-.44, 2.045, z1 + .187), PAINT if False else MATTE, '#7a1420'); k.quad((-.30, 1.87, z1 + .189), (.30, 1.87, z1 + .189), (.30, 2.04, z1 + .189), (-.30, 2.04, z1 + .189), MATTE, '#7a1420', 'legtext')
        plate(k, 0, .56, z1 + .03, green=True, w=.40, h=.12)
        if k.lod < 2:
            for s in (1, -1): c = s * (X + .002); za, zb = (z1 - .03, z0 + .03) if s > 0 else (z0 + .03, z1 - .03); k.quad((c, .685, za), (c, .685, zb), (c, 1.09, zb), (c, 1.09, za), PAINT, '#ffffff', 'legside', var=2)
        if k.lod == 0: k.bar((-.62, R, zR), (.62, R, zR), .04, 6, mat=MATTE, col='#1a1a1b'); k.bent([(-.72, .46, -1.62), (-.70, .46, -1.84), (0, .46, -1.90), (.70, .46, -1.84), (.72, .46, -1.62)], .12, .026, 8, 3, **BR)
    for x, z, s in ((-.62, zF, 1), (.62, zF, 1), (-.62, zR, 0), (.62, zR, 0)): k.wheels.append(dict(geo='w', x=x, y=R, z=z, steer=s))
    wheel(k, 'w', R, .16, .16, 'steel', None, '#d0d2d3'); pas = [person_meta(s * .52, 1.05, z, s * 1.57) for z in (-.25, .20, .65, 1.10, 1.55) for s in (1, -1)]
    return dict(len=4.05, wid=1.52, hei=2.06, cz=.15, wheelbase=2.20, track=1.24, wheelR=R, mass=1150, **{'class': 'van'}, seats=[person_meta(.34, .86, -.86, pose='drive'), person_meta(-.34, .86, -.86)] + pas, doors=[dict(x=.90, z=-.95), dict(x=-.90, z=-.95), dict(x=0, z=2.35)], hang=dict(x=.35, y=.42, z=2.18, yaw=0), head=[[.55, .79, -1.76], [-.55, .79, -1.76]], tail=[[.64, .56, 2.06], [-.64, .56, 2.06]], exhaust=[-.40, .28, 1.95], cam=dict(dist=5.8, h=2.2), horn='van', hub=dict(x=.34, y=1.14, z=-1.25, r=.18, tilt=.8), paints=[0x1c5aa0, 0xe8e6de, 0xc42a20, 0x1f7a4a, 0xe8e6de, 0xe0b21c, 0x6a2a7a], vars=[PLV, [.25, 0, 4, 3.3]], dirt=.12)


def ddbus(k):
    R, zF, zR, Ra = .48, -2.45, 2.45, .60; q = k.q; lo = [(-3.30, -2.45), (-2.35, -1.60), (-1.50, -.55), (-.45, .50), (.60, 1.55), (1.65, 2.60), (2.70, 3.65), (3.75, 4.75)]; up = [(-3.55, -2.55), (-2.45, -1.45), (-1.35, -.35), (-.25, .75), (.85, 1.85), (1.95, 2.95), (3.05, 4.05), (4.15, 4.90)]
    S = dict(corner=1, R=R, zF=zF, zR=zR, Ra=Ra, tx=1.06, W=curve((.36, 1.18), (.8, 1.235), (2.4, 1.24), (3.6, 1.22), (4.3, 1.15)), zf=curve((.36, -4.02), (.8, -4.10), (1.3, -4.10), (2.2, -4.02), (3.0, -3.98), (3.7, -3.90), (4.3, -3.76)), zr=curve((.36, 5.28), (1.0, 5.35), (3.2, 5.34), (4.3, 5.26)), y0=.38, y1=4.18, roll=.20, rf=.24, rr=.16, bowf=.14, disp=dents(9, .004, 5, (-3.8, 5.0), (.7, 1.1), .03, 1.24),
        zlines=[-3.35, -2.95, -2.45, -1.95, -1.55, -.5, .55, 1.6, 2.0, 2.45, 2.9, 3.7, 4.5], ylines=[.66, .95, 1.25, 2.05, 2.90, 3.60], sheet=dict(name='none', z0=-4, z1=5.3, y0=.38, y1=1.24), var=0, rows=[(1.28, 2.02, lo), (2.92, 3.58, up)], ws=[([(.03, 1.20), (1.03, 1.20), (1.00, 2.10), (.03, 2.12)], [.03, .10, .08, .03]), ([(.03, 2.90), (1.02, 2.90), (.99, 3.62), (.03, 3.64)], [.03, .08, .08, .03])], rw=[([(.05, 1.45), (.95, 1.45), (.95, 2.0), (.05, 2.0)], .07), ([(-.001, 2.95), (.85, 2.95), (.85, 3.55), (-.001, 3.55)], [0, .07, .07, 0])], lamp=[(.60, .74), (1.02, .74), (1.02, .97), (.60, .97)], grille=[(-.001, .72), (.50, .72), (.50, .98), (-.001, .98)], tail=[(.96, .80), (1.09, .80), (1.09, 1.14), (.96, 1.14)], doors=[(-1.52, -.50, 2.22)], crown=.05, open=.35, incol='#a9b0a4')
    b, hy = busbody(k, S)
    with k.on(sym=False):
        with k.at((0, 2.50, -4.055), rx=.05): k.box((0, 0, 0), (1.80, .32, .04), .008, MATTE, '#191919'); k.quad((.86, -.14, -.024), (-.86, -.14, -.024), (-.86, .14, -.024), (.86, .14, -.024), TEX, '#ffffff', 'board')
        k.prism([(-1.22, -3.55), (-1.25, -3.92), (-.80, -4.20), (.80, -4.20), (1.25, -3.92), (1.22, -3.55), (1.16, -3.55), (1.16, -3.86), (-1.16, -3.86), (-1.16, -3.55)], 'y', .36, .62, MATTE, '#232425', bevel=.02 if k.lod == 0 else 0) if k.lod < 2 else None; k.box((0, .52, 5.40), (2.40, .24, .08), .015, MATTE, '#232425')
        plate(k, 0, .50, -4.225, back=False, green=True, w=.46, h=.16); plate(k, 0, .84, 5.385, green=True, w=.46, h=.16)
        for s in (1, -1):
            x = s * 1.262; f = (lambda a, c, e, g, n, c1='#ffffff': k.quad((x, e, c), (x, e, a), (x, g, a), (x, g, c), TEX if n == 'ddside' else PAINT, c1, n)) if s > 0 else (lambda a, c, e, g, n, c1='#ffffff': k.quad((x, e, a), (x, e, c), (x, g, c), (x, g, a), TEX if n == 'ddside' else PAINT, c1, n)); f(1.10, 4.30, 2.10, 2.82, 'ddside'); f(-3.10, .70, 2.26, 2.70, 'ddtext')
            if k.lod < 2: k.tube(fillet([(s * 1.05, 2.18, -3.98), (s * 1.42, 2.14, -4.14), (s * 1.46, 1.62, -4.16)], .08, q(3, 1)), .013, q(6, 3), mat=MATTE, col='#1b1c1d')
            k.box((s * 1.45, 1.76, -4.16), (.20, .38, .05), .02, MATTE, '#1b1c1d'); k.quad((s * 1.45 - .085, 1.59, -4.132), (s * 1.45 + .085, 1.59, -4.132), (s * 1.45 + .085, 1.93, -4.132), (s * 1.45 - .085, 1.93, -4.132), CHROME, '#9aa0a4')
        if k.lod < 2: k.quad((-1.16, .82, 5.2), (1.16, .82, 5.2), (1.16, .82, -3.85), (-1.16, .82, -3.85), INNER, '#c4bcaa'); k.quad((-1.18, 2.42, 5.2), (1.18, 2.42, 5.2), (1.18, 2.42, -3.85), (-1.18, 2.42, -3.85), INNER, '#55524b'); k.quad((1.18, 2.38, 5.2), (-1.18, 2.38, 5.2), (-1.18, 2.38, -3.85), (1.18, 2.38, -3.85), INNER, '#ffffff')
        if k.lod == 0:
            wiper(k, (.75, 1.19, -4.10), ((.30, 1.30, -4.13), (.72, 1.95, -4.035))); wiper(k, (-.15, 1.19, -4.16), ((-.62, 1.30, -4.12), (-.20, 1.95, -4.08))); k.box((0, 1.0, -3.30), (.60, .40, .9), .05, INNER, '#3f3a33') if False else None; k.prism([(-3.86, .90), (-3.52, .90), (-3.50, 1.16), (-3.58, 1.24), (-3.90, 1.24)], 'x', -.98, .98, INNER, '#2a2824', bevel=.015); steer_wheel(k, .68, 1.50, -3.32, R=.235, tilt=.95, rim=.016); seat(k, .68, 1.28, -2.86, .48, .46, .56, '#2b2b2d', head=False)
            for x in (-.42, .42): k.tube([(x, 2.22, -2.4), (x, 2.22, 4.8)], .015, 5, mat=CHROME, col='#e0b81c')
            for z in (-1.46, -.56): k.tube(fillet([(-1.20, .90, z), (-1.27, .95, z), (-1.27, 1.75, z), (-1.20, 1.80, z)], .04, 3), .014, 6, mat=CHROME, col='#e0b81c')
            k.box((-.98, .60, -1.01), (.46, .03, 1.0), .004, MATTE, '#6a6d6e'); [k.bar((-1.0, R, z), (1.0, R, z), .07, 6, mat=MATTE, col='#1a1a1b') for z in (zF, zR)]
    bus_seats(k, (.74,), (-1.4, -.4, .6, 3.4, 4.3), .82, '#1f3f7a', bars=False); bus_seats(k, (-.74,), (.2, 1.2, 3.4, 4.3), .82, '#1f3f7a', bars=False); bus_seats(k, (.74, -.74), (-3.0, -2.0, -1.0, 0., 1.0, 2.0, 3.0, 4.0), 2.42, '#1f3f7a', bars=False)
    return dict(len=9.50, wid=2.50, hei=4.24, cz=.63, wheelbase=4.90, track=2.12, wheelR=R, mass=11000, **{'class': 'bus'}, seats=[person_meta(.68, 1.32, -2.84, pose='drive')] + [person_meta(s * x, 1.31, z) for s, zz in ((1, (-1.4, .6, 3.4)), (-1, (.2, 3.4))) for z in zz for x in (.92, .54)] + [person_meta(s * x, 2.91, z) for s in (1, -1) for z in (-3.0, -1.0, 1.0, 3.0) for x in (.92, .54)], doors=[dict(x=1.40, z=-2.90), dict(x=-1.48, z=-1.0)], hang=dict(x=-1.14, y=.62, z=-1.0, yaw=1.57), head=[[.75, .85, -4.08], [-.75, .85, -4.08]], tail=[[1.02, .97, 5.40], [-1.02, .97, 5.40]], exhaust=[-.55, .38, 5.4], cam=dict(dist=12.5, h=4.6), horn='bus', hub=dict(x=.68, y=1.50, z=-3.32, r=.235, tilt=.95), paints=[0xa8161d, 0xa8161d, 0x9c1a20], vars=[PLV], dirt=.1, floor=.84, rail=2.22, eye=[.68, 1.98, -2.96], stand=[dict(x=0, z=z, yaw=y) for z, y in ((-1.1, 0), (-.3, 1.57), (.5, -1.57), (1.3, 0), (2.1, 1.57), (2.9, -1.57))], roof=dict(y=4.22, x=1.05, z0=-3.2, z1=4.6))


TYPES = dict(bus=bus, doubledecker=ddbus, micro=microbus, ambulance=ambulance, pickup=pickup, truck=truck, leguna=leguna)
