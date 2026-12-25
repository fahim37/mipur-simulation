"""Car-bodied types: saloon, SUV, double-cab pickup (police), sports car. One builder, different curves."""
from parts import *


def car(k, S):
    """S holds the curves and outlines of one model. Returns the two shells so callers can add to them."""
    q = k.q; k.cabin = True; R, zF, zR, Ra, lod = S['R'], S['zF'], S['zR'], S['Ra'], k.lod; b = Shell(S['W'], S['zf'], S['zr'], S['y0'], S['y1'], disp=S.get('disp') if lod < 2 else None, yref=S.get('yref', .5), **S['b']); g = Shell(*S['g'], yref=S.get('gref', 1.15), **S['gb']); belt = S['belt']
    us = q(lines((0, b.k[1], 4), (b.k[1], b.k[2], 7), (b.k[2], b.k[3], S.get('nside', 14)), (b.k[3], b.k[4], 6), (b.k[4], b.U, 4)), lines((0, b.k[1], 2), (b.k[1], b.k[2], 3), (b.k[2], b.k[3], 5), (b.k[3], b.k[4], 3), b.U), lines(0, b.k[1], b.k[2], *b.sz(belt, [S.get('yref', .5)] * 2)[:, 0], b.k[4], b.U)); vs = q(lines((0, 1, 6), (1, 2, 3)), lines(0, .45, 1, 2), [0, 1, 2])
    arches = [b.side(arch(z, R + .005, Ra, q(24, 9, 4), .2), .2) for z in (zF, zR)]; ar = unary_union(arches); full = b.band(); soft = lambda a, d: b.grow(b.grow(a, -d), d) if lod == 0 else a
    lamp = soft(b.mix(S['lamp']), .02); tail = soft(b.mix(S['tail']), .015); gr = b.front(rounded(*S['grille'][:2], q(4, 1, 0)) if lod < 2 else S['grille'][0], q(.07, .2, 9)); regs = [lamp, tail, gr]; low = fog = plr = None
    if lod < 2 and 'low' in S: low = b.front(rounded(*S['low'], q(4, 1))); regs.append(low)
    if lod == 0 and 'fog' in S: fog = b.front(circ(*S['fog'], 14)); regs.append(fog)
    if lod == 0 and 'plr' in S: plr = b.rear(rounded(*S['plr'])); regs.append(plr)
    gaps = unary_union([b.sline(p, w) for p, w in S['lines']] + [b.rline(p, w) for p, w in S.get('rlines', [])] + [b.fline(p, w) for p, w in S.get('flines', [])]).difference(unary_union(regs + [ar])) if lod == 0 else None
    body = full if lod == 2 else full.difference(unary_union(regs + [ar] + ([gaps] if gaps is not None else []))); two = S.get('two')  # two = (height curve, colour, mat): cladding or a second colour below a line
    dg = dw = None
    if lod == 0 and 'door' in S: # doors: outline (z, y) from the sill up, hinge at the front edge. dg: in the lower body, dw: in the glasshouse
        dg = [(b.side(S['door']), 10)]; dw = [(g.side([(S['door'][0][0] - .25, .5), (S['door'][-1][0], .5), (S['door'][-1][0] - .02, 1.9), (S['door'][0][0] - .25, 1.9)]), 10)]; yr = S.get('yref', .5); leaf(k, b, 0, (S['door'][0][0], max(z for z, y in S['door'])), S['handles'], yr)
        if 'door2' in S: d2 = S['door2']; z0 = d2[0][0] + .02; dg.append((b.side(d2), 14)); dw.append((g.side([(z0, .5), (S['pillar'][0], .5), (S['pillar'][1], 1.9), (z0 - .02, 1.9)]), 14)); leaf(k, b, 1, (d2[0][0], max(z for z, y in d2)), S['handles'], yr)
    with k.mirror():
        if two and lod < 2: z = np.linspace(-3, 3, 50); lowp = b.side(np.concatenate([np.stack([z, two[0](z)], 1), [(3, 0.0), (-3, 0.0)]]), 9).union(b.band(-.1, .02)); skin(k, b, body.difference(lowp), us, vs, door=dg, jamb=.075, rim=[(ar, .055, PAINT, '#ffffff')]); skin(k, b, body.intersection(lowp), us, vs, two[2], two[1], door=dg, off=.004, rim=[(ar, .055, two[2], two[1])])
        else: skin(k, b, body, us, vs, door=dg, jamb=.075, rim=[(ar, .055, PAINT, '#ffffff')] if lod == 0 else None)
        if lod == 0: skin(k, b, gaps, us, vs, MATTE, '#050505', door=dg, off=-.007, ao=.5)
        elif lod == 1: b.fill(k, unary_union([b.sline(p, .006, .5) for p, w in S['lines'][:3]]).difference(ar), us, vs, MATTE, '#0a0a0b', off=.004, ao=.6)  # door gaps, seen from about 10 m
        tb = tail.bounds; ov = q(-.004, -.004, .02); b.fill(k, lamp, us, vs, HEAD, '#ffffff', off=ov, uvf=boxuv(k, 'lampcar', lamp)); uvt = boxuv(k, 'tailcar', tail, fx=S.get('tailflip', False)); cut = lambda a, c: shapely.box(tb[0] + (tb[2] - tb[0]) * a, -1, tb[0] + (tb[2] - tb[0]) * c, 3)
        if lod < 2:
            for a, c, m in ((0, .62, TAIL), (.62, .82, IND), (.82, 1, REV)): b.fill(k, tail.intersection(cut(a, c)), us, vs, m, '#ffffff', off=.004, uvf=uvt)
        else: b.fill(k, tail, us, vs, TAIL, '#ffffff', off=ov, uvf=uvt)
        b.fill(k, gr, us, vs, TEX, '#ffffff', off=q(-.018, -.004, .02), uvf=boxuv(k, S['grille'][2], gr))
        if low is not None: b.fill(k, low, us, vs, MATTE, '#060606', off=q(-.045, -.01))
        if fog is not None: b.fill(k, fog, us, vs, HEAD, '#ffffff', off=-.012, uvf=boxuv(k, 'lampround', fog))
        if plr is not None: b.fill(k, plr, us, vs, PAINT, '#e0e0e0', off=-.018)
        if lod == 0:
            for reg, w, dep, cl, m in ((gr, .012, .03, '#ffffff', CHROME), (low, .006, .06, '#141414', MATTE), (fog, .006, .02, '#141414', MATTE), (plr, .004, .025, '#ffffff', PAINT), (lamp, .004, .008, '#111111', MATTE)):
                if reg is not None: b.fill(k, b.grow(reg, w).difference(reg), us, vs, m, cl, off=.003, rim=(reg, dep, m, cl))
        for zc in (zF, zR): well(k, b, zc, R + .005, Ra, S.get('inner', .50))
        if lod == 0:
            for z0, z1, y, h in S.get('mould', []): m = b.side(rounded([(z0, y), (z1, y), (z1, y + h), (z0, y + h)], .012, 2)); skin(k, b, m, us, vs, PAINT, '#e8e8e8', door=[(d, p) for d, p in dg or [] if m.intersection(d).area > .8 * m.area], off=.009, rim=(m, .010, PAINT, '#e8e8e8'))
            for z, y in S['handles']:
                h = dict(mat=S.get('hmat', PAINT), col=S.get('hcol', '#ffffff'))
                with k.on(part=in_door(dg, b, z, y)): handle(k, b, z, y, **h)
        mirror_car(k, *S['mirror'], door=dg is not None)
        # hood, boot and the shelf round the glasshouse
        ru = q(np.linspace(0, b.U, 80), np.linspace(0, b.U, 26), us); ring = b.ring(ru); H = crown(b, np.linspace(0, b.U, 160), S['crown']); H2 = H if lod == 2 or 'crease' not in S else (lambda x, z: H(x, z) + S['crease'](x, z)); base = g.ring(np.linspace(0, g.U, q(50, 20, 8)), .08); hole = Polygon(np.concatenate([[(-.01, base[0, 2] + .06)], base[:, [0, 2]] * A(.96, 1), [(-.01, base[-1, 2] - .06)]])).buffer(-.01); far = b.zr(.9) + .5; xs = q(lines((0, .75, 5), .8), lines(0, .4, .72), [0, .5]); zc0, zc1 = float(g.zf(g.y0(0.))), float(g.zr(g.y0(0.))); zs = q(lines((-3, zc0, 11), (zc0, zc1, 4), (zc1, 3, 7)), lines((-3, zc0, 6), zc1, 3), lines(-2.1, -1.5, zc0, zc1, 2.1)); gap2 = []
        if S.get('bed'): hole = hole.union(shapely.box(-1, S['bed'][0], S['bed'][2], S['bed'][1]))
        if lod == 0: gap2 = [LineString(p).buffer(.0035) for p in S['hoodlines']]; cw = shapely.box(-.1, *S['cowl'][:1], S['cowl'][2], S['cowl'][1]); inv = lambda a: shapely.box(-1, -9, 9, 9).difference(a)
        sills = [(shapely.box(.45, min(t), 9, max(t)), p) for (_, p), n in zip(dg or [], ('door', 'door2')) for t in [[z for z, y in S[n] if y > max(y for z, y in S[n]) - .01]]]; ho = [hole] + gap2 + ([cw] if lod == 0 else []); lid(k, ring, H2, xs, zs, holes=unary_union(ho + [s for s, p in sills]))
        for s, p in sills: # the ledge under the windows goes with the doors
            with k.on(part=p): lid(k, ring, H2, xs, zs, holes=unary_union(ho + [inv(s)]))
        if lod == 0: lid(k, ring, lambda x, z: H2(x, z) - .006, xs, zs, MATTE, '#050505', holes=inv(unary_union(gap2)), ao=.5); lid(k, ring, lambda x, z: H2(x, z) - .012, xs, zs, MATTE, '#121314', holes=inv(cw).union(hole))
        # glasshouse
        gu = q(lines((0, g.k[1], 4), (g.k[1], g.k[2], 5), (g.k[2], g.k[3], 6), (g.k[3], g.k[4], 5), (g.k[4], g.U, 4)), lines((0, g.k[1], 2), g.k[2], (g.k[2], g.k[3], 3), g.k[3], g.U), lines(0, g.k[1], g.k[2], g.k[3], g.k[4], g.U)); gv = q(lines((0, 1, 4), (1, 2, 3)), lines(0, 1, 1.5, 2), [0, 1, 2]); nr = q(4, 1, 0)
        rd = lambda pts, r: rounded(pts, r, nr) if nr else np.asarray(pts, f64); st = q(.07, .3, 9); ws = g.front(rd(*S['ws']), st); rw = g.rear(rd(*S['rw']), st); sd = g.side(rd(*S['dlo']), st); cutz = lambda a: g.side([(a[0], .5), (a[1], .5), (a[3], 1.9), (a[2], 1.9)]); sw = [sd.intersection(cutz(a)) for a in S['cuts']] if lod == 0 else [sd]; glass = [ws, rw] + sw; allw = unary_union([ws, rw, sd])
        skin(k, g, g.band() if lod == 2 else g.band().difference(allw), gu, gv, door=[(g.grow(w, .042).intersection(d).union(g.side([(z0, .3), (z1, .3), (z1, S['dlo'][0][-1][1]), (z0, S['dlo'][0][-1][1])])).difference(g.grow(unary_union([v for v in sw if v is not w]), .02)), p) for w, (d, p), (s, _) in zip(sw, dw or [], sills) for z0, z1 in [(s.bounds[1], s.bounds[3])]] if lod == 0 else None) # the doors have painted window frames
        if lod == 0 and len(dw or []) > 1: # the post between the doors stays
            z = S['door2'][1][0]; po = g.side([(z - .035, .5), (z + .035, .5), (z + .015, 1.9), (z - .055, 1.9)]).intersection(sd); [g.fill(k, po, gu, gv, MATTE, '#0d0d0e', off=o, flip=f) for o, f in ((-.02, False), (-.035, True))]
        if lod == 0:
            skin(k, g, sd.difference(unary_union(sw)), gu, gv, MATTE, '#0b0b0c', door=dw, off=.001); g.fill(k, unary_union([g.grow(w, .012).difference(w) for w in (ws, rw)]), gu, gv, MATTE, '#0b0b0c', off=.003); e = g.grow(sd, .012).difference(sd); skin(k, g, e, gu, gv, MATTE, '#0b0b0c', door=dw, off=.003)
            for (d, p), (w, _), e in zip(dg or [], dw or [], ((.30, .16), (.12, .10))): # inside of the door: frame of the window, lining, arm rest
                a, c = (S['door'][0][0], S['door'][-1][0]) if p == 10 else (S['door2'][0][0], S['door2'][-1][0]); y = float(b.y1(0.))
                with k.on(part=p): g.fill(k, g.grow(sd, .012).difference(unary_union(sw)).intersection(w), gu, gv, MATTE, '#0b0b0c', off=-.012, flip=True); b.fill(k, b.band(.02, 1.9).intersection(d).difference(b.grow(ar, .03)), us[::2], [0, .5, 1, 1.5, 2], INNER, '#6a645a', off=-.045, flip=True); b.fill(k, b.side(rounded([(a + e[0], y - .30), (c - e[1], y - .30), (c - e[1], y - .21), (a + e[0], y - .21)], .02, 2)), us, [0, 1], INNER, '#3a362f', off=-.075, flip=True)
            g.fill(k, g.band(0, 1.4).difference(allw), gu[::2], [0, 1, 2], INNER, LINER, off=-.03, flip=True)
            if 'trim' in S: skin(k, g, g.side(S['trim']), gu, gv, CHROME, '#ffffff', door=dw, off=.006)
        if lod == 1: g.fill(k, sd.difference(unary_union([cutz(a) for a in S['cuts']])), gu, gv, MATTE, '#0b0b0c', off=.003)
        for w in glass: skin(k, g, w, gu, gv if lod else [0, .5, 1, 2], GLASS, '#ffffff', door=[d for d, v in zip(dw or [], sw) if v is w], off=q(-.004, -.004, .025))
        gz0, gz1 = float(g.zf(9.)), float(g.zr(9.)); GH = crown(g, np.linspace(0, g.U, 120), S.get('roof', .048)); lid(k, g.ring(np.linspace(0, g.U, q(50, 20, 8))), GH, q(lines((0, .6, 4)), [0, .7], [0, .7]), q(lines((gz0 - .3, gz1 + .3, 6)), lines((gz0 - .3, gz1 + .3, 3)), [-9, 9]))
        if lod == 0: lid(k, g.ring(np.linspace(0, g.U, 20)), GH, [0, .7], [gz0 - .3, (gz0 + gz1) / 2, gz1 + .3], INNER, LINER, flip=True, off=-.03)
        if lod < 2: under(k, b, q(24, 12))
        if lod == 0:
            fy, z0, z1 = S['floor']; ln = b.band(.10, .97, *b.sz([z0, z1 + .7], [.6, .6])[:, 0]).difference(b.grow(arches[1], .02)); b.fill(k, ln.difference(unary_union([d for d, p in dg or []])), us[::3], [0, .5, .97], INNER, '#5b564d', off=-.075, flip=True); w = float(b.W(.4)) - .1; k.quad((0, fy, z0), (0, fy, z1 + .7), (w, fy, z1 + .7), (w, fy, z0), INNER, '#26241f'); k.quad((0, fy - .02, z0 - .02), (w + .06, fy - .02, z0 - .02), (w + .06, S['dash'][1] - .03, z0 - .02), (0, S['dash'][1] - .03, z0 - .02), INNER, '#0b0b0b')
    if lod == 0:
        with k.on(sym=False): [k.tube(p, r, 4, mat=MATTE, col=BLACK) for p, r in S.get('aerial', [])]
        x, y, z, w = S['dash']; k.prism([(z - .33, y - .30), (z, y - .30), (z + .02, y - .08), (z - .06, y - .01), (z - .42, y)], 'x', -w, w, INNER, '#2b2925', bevel=.012); k.quad((-w, y - .25, z + .008), (w, y - .25, z + .008), (w, y - .09, z + .024), (-w, y - .09, z + .024), TEX, '#b0b0b0', 'dash'); k.box((0, y - .46, z + .65), (.20, .16, .9), .02, INNER, '#2b2925'); k.bar((0, y - .38, z + .5), (0, y - .28, z + .48), .011, 6, mat=INNER, col='#151515')
        for a, c in S['wipers']: wiper(k, a, c)
    if lod < 2:
        for p in S['plates']: plate(k, *p[0], **p[1])
    for x, z, s in ((-S['tx'], zF, 1), (S['tx'], zF, 1), (-S['tx'], zR, 0), (S['tx'], zR, 0)): k.wheels.append(dict(geo='w', x=x, y=R, z=z, steer=s))
    wheel(k, 'w', R, S['rr'], S['tw'], S.get('rim', 'alloy'), col=S.get('rimcol', '#c9cccf')); return b, g


def guards(k, fz, rz, y=.40, h=.20, W=.80, z1=-1.86, r1=1.95, r=.021):
    """Tube bumpers, a Dhaka habit."""
    if k.lod: return
    with k.mirror():
        k.bent([(0, y, fz(0)), (W * .44, y, fz(W * .44)), (W * .82, y, fz(W * .82) + .02), (W, y, z1 - .14), (W + .035, y, z1)], .10, r, 7, 2); k.bent([(0, y + h, fz(0) + .035), (.26, y + h, fz(.26) + .03), (.31, y, fz(.31)), (.32, y - .13, fz(.32) + .03)], .06, r * .8, 6, 2)
        k.bent([(0, y + .03, rz(0)), (W * .5, y + .03, rz(W * .5)), (W * .85, y + .03, rz(W * .85) - .02), (W + .01, y + .03, r1 + .14), (W + .04, y + .03, r1)], .10, r, 7, 2); k.bent([(.30, y - .10, rz(.3) - .14), (.30, y + .03, rz(.3)), (.30, y + h, rz(.3) - .03), (0, y + h, rz(0) - .02)], .06, r * .8, 6, 2)


def sedan(k):
    R, zF, zR, Ra = .312, -1.30, 1.30, .365
    S = dict(R=R, zF=zF, zR=zR, Ra=Ra, rr=.20, tw=.185, tx=.74, belt=(-1.0, 1.7), W=curve((.16, .775), (.30, .818), (.50, .845), (.64, .8475), (.80, .832), (.95, .815), (1.05, .80)),
        zf=curve((.14, -2.01), (.22, -2.09), (.34, -2.15), (.50, -2.16), (.58, -2.135), (.68, -2.085), (.80, -2.02), (1.0, -1.95)), zr=curve((.14, 2.10), (.30, 2.20), (.50, 2.235), (.60, 2.215), (.72, 2.195), (.90, 2.16), (1.05, 2.12)),
        y0=curve((-2.2, .185), (-1.75, .19), (-.9, .215), (.9, .215), (1.75, .23), (2.25, .26)), y1=curve((-2.2, .700), (-2.0, .745), (-1.7, .808), (-1.3, .855), (-.95, .882), (-.3, .900), (.6, .918), (1.3, .938), (1.8, .950), (2.10, .940), (2.25, .930)),
        b=dict(rf=.34, rr=.27, bowf=.13, bowr=.08, roll=curve((-2.2, .045), (-1.5, .055), (-.9, .045), (1.5, .045), (2.2, .05))), disp=bump_lines(arches=[(zF, R), (zR, R)], Ra=Ra),
        g=(curve((.84, .770), (.94, .752), (1.15, .695), (1.33, .628), (1.46, .57)), curve((.82, -1.17), (.90, -1.05), (1.10, -.765), (1.28, -.475), (1.40, -.245), (1.47, -.08)), curve((.82, 1.84), (.93, 1.75), (1.12, 1.555), (1.28, 1.35), (1.40, 1.13), (1.47, .90)), .84, curve((-.4, 1.40), (0, 1.43), (.4, 1.438), (.8, 1.430), (1.25, 1.40))), gb=dict(rf=.16, rr=.20, bowf=.10, bowr=.09, roll=.05, depth=.7),
        lamp=[('f', .455, .575), ('f', .60, .562), ('s', -1.875, .592), ('s', -1.70, .665), ('s', -1.665, .722), ('s', -1.80, .720), ('f', .62, .690), ('f', .475, .655)], tail=[('r', .47, .700), ('r', .47, .855), ('s', 2.02, .868), ('s', 1.90, .860), ('s', 1.915, .725), ('s', 2.02, .690)],
        grille=([(-.001, .572), (.375, .580), (.405, .640), (.36, .655), (-.001, .664)], [0, .02, .02, .02, 0], 'grille'), low=([(-.001, .270), (.44, .285), (.50, .330), (.46, .395), (-.001, .400)], [0, .03, .03, .03, 0]), fog=(.625, .345, .048), plr=([(-.001, .700), (.27, .700), (.27, .845), (-.001, .845)], [0, .02, .02, 0]),
        lines=[([(-.86, .24), (-.86, .60), (-.90, .86)], .0035), ([(.31, .24), (.33, .88)], .0035), ([(.80, .24), (.86, .42), (.955, .60), (1.14, .74), (1.24, .90)], .0035), ([(-.86, .245), (.80, .245)], .0035), ([(-1.68, .55), (-1.86, .58)], .003), ([(1.68, .56), (1.95, .60), (2.02, .69)], .003), (circ(1.62, .80, .062, 14)[list(range(14)) + [0]], .0025)], rlines=[([(.47, .70), (.47, .615), (0, .615)], .003), ([(.47, .855), (.47, .91)], .003)],
        mould=[(-.83, .29, .505, .04), (.35, .90, .505, .04)], handles=[(.13, .79), (1.02, .81)], door=[(-.86, .245), (-.86, .60), (-.90, .86), (-.90, 1.9), (.33, 1.9), (.33, .88), (.31, .245)], door2=[(.31, .245), (.33, .88), (.33, 1.9), (1.24, 1.9), (1.24, .90), (1.14, .74), (.955, .60), (.86, .42), (.80, .245)], pillar=(1.115, 1.0), mirror=((.905, .965, -.62), (.19, .125, .09), '#ffffff', PAINT, (.74, .91, -.64)), crown=curve((-2.2, .012), (-1.9, .035), (-1.2, .055), (-.6, .06), (1.2, .03), (1.7, .035), (2.1, .02), (2.2, .01)), crease=lambda x, z: .010 * np.exp(-((x - .42 - .12 * (z + 2.0)) / .06) ** 2) * sstep(-2.05, -1.8, z) * (1 - sstep(-1.05, -.9, z)),
        hoodlines=[[(.735, -1.0), (.725, -1.6), (.66, -1.93), (.40, -2.045), (-.1, -2.075)], [(.715, 1.66), (.70, 2.05), (.56, 2.125)]], cowl=(-1.075, -.86, .735), ws=([(-.001, .895), (.665, .905), (.550, 1.365), (-.001, 1.385)], [0, .05, .05, 0]), rw=([(-.001, .965), (.61, .965), (.515, 1.350), (-.001, 1.362)], [0, .06, .06, 0]),
        dlo=([(-.785, .925), (-.30, 1.338), (.05, 1.380), (.85, 1.374), (1.16, 1.285), (1.415, 1.035), (1.34, .965), (.4, .940)], [.03, .08, .15, .15, .12, .06, .05, 0]), cuts=[(-.9, .305, -.9, .285), (.375, 1.095, .345, .98), (1.135, 1.6, 1.02, 1.6)], trim=[(-.83, .900), (1.43, .932), (1.43, .945), (-.83, .915)],
        floor=(.30, -.95, 1.0), dash=(0, .88, -.60, .72), aerial=[([(-.55, 1.435, .92), (-.56, 1.63, 1.25)], [.004, .002])], wipers=[((.52, .915, -1.04), ((.62, .950, -.965), (.02, .950, -1.075))), ((-.10, .918, -1.11), ((.02, .940, -1.09), (-.55, .950, -.985)))], plates=[((0, .772, 2.215), dict(rx=-.06, w=.40, h=.12)), ((0, .455, -2.178), dict(back=False, w=.40, h=.12))])
    car(k, S); seat(k, .36, .49, .18); seat(k, -.36, .49, .18); bench(k, .49, 1.02, 1.26, .48, .50); steer_wheel(k, .36, .85, -.32); guards(k, lambda x: -2.215 + .13 * (x / .8) ** 2, lambda x: 2.29 - .10 * (x / .8) ** 2)
    if k.lod == 0: k.pillow((0, 1.345, -.32), (.22, .06, .035), .6, 8, 4, INNER, '#151515'); k.bar((.45, .20, 1.9), (.45, .20, 2.26), .025, 8, mat=CHROME, col='#888888', sym=False)
    return dict(len=4.40, wid=1.695, hei=1.47, wheelbase=2.60, track=1.48, wheelR=R, mass=1080, **{'class': 'car'}, seats=[person_meta(.36, .51, .20, pose='drive'), person_meta(-.36, .51, .20), person_meta(.36, .51, 1.04), person_meta(-.36, .51, 1.04)], doors=[dict(x=.86, z=-.25), dict(x=-.86, z=-.25), dict(x=.86, z=.72), dict(x=-.86, z=.72)],
                head=[[.62, .64, -2.05], [-.62, .64, -2.05]], tail=[[.68, .79, 2.12], [-.68, .79, 2.12]], exhaust=[.45, .20, 2.27], cam=dict(dist=5.6, h=1.75), horn='car', hub=dict(x=.36, y=.85, z=-.32, r=.185, tilt=.45), vars=[PLV])


def suv(k):
    R, zF, zR, Ra = .385, -1.37, 1.38, .445
    S = dict(R=R, zF=zF, zR=zR, Ra=Ra, rr=.225, tw=.245, tx=.785, belt=(-1.1, 1.9), yref=.75, gref=1.4, inner=.52, nside=13, W=curve((.34, .84), (.46, .885), (.65, .915), (.85, .925), (1.05, .908), (1.25, .88)),
        zf=curve((.34, -2.14), (.48, -2.23), (.62, -2.26), (.80, -2.25), (.98, -2.20), (1.2, -2.12)), zr=curve((.36, 2.28), (.52, 2.37), (.70, 2.38), (1.0, 2.36), (1.25, 2.32)), y0=curve((-2.3, .44), (-1.8, .40), (-.9, .36), (.9, .36), (1.8, .42), (2.4, .46)), y1=curve((-2.3, .985), (-2.0, 1.05), (-1.6, 1.095), (-1.05, 1.125), (-.3, 1.135), (2.4, 1.165)),
        b=dict(rf=.26, rr=.16, bowf=.10, bowr=.05, roll=.05), disp=bump_lines((.90, .02, .010), (.72, .10, .012), [(zF, R), (zR, R)], Ra, .030, (-1.9, -1.4, 2.0, 2.4)), two=(lambda z: .60 + 0 * z, '#4a4d4f', MATTE),
        g=(curve((1.06, .865), (1.25, .835), (1.55, .775), (1.82, .715)), curve((1.04, -1.22), (1.14, -1.08), (1.4, -.745), (1.65, -.43), (1.84, -.16)), curve((1.04, 2.33), (1.2, 2.31), (1.5, 2.25), (1.84, 2.12)), 1.07, curve((-.4, 1.745), (.2, 1.785), (1.2, 1.79), (2.2, 1.765))), gb=dict(rf=.15, rr=.14, bowf=.09, bowr=.04, roll=.06, depth=.7), roof=.035,
        lamp=[('f', .54, .79), ('f', .56, .955), ('s', -2.01, .965), ('s', -1.94, .94), ('s', -1.96, .80)], tail=[('r', .70, .80), ('r', .70, 1.075), ('s', 2.24, 1.085), ('s', 2.24, .80)], grille=([(-.001, .76), (.45, .76), (.48, .94), (-.001, .95)], [0, .03, .03, 0], 'grille2'), low=([(-.001, .50), (.55, .50), (.60, .60), (-.001, .62)], [0, .03, .03, 0]), fog=(.72, .56, .055), plr=([(-.001, .66), (.27, .66), (.27, .80), (-.001, .80)], [0, .02, .02, 0]),
        lines=[([(-.93, .42), (-.93, .80), (-.96, 1.07)], .004), ([(.27, .42), (.29, 1.07)], .004), ([(.84, .42), (.88, .60), (1.02, .84), (1.22, .96), (1.24, 1.08)], .004), ([(-.93, .425), (.84, .425)], .004), ([(-1.86, .72), (-2.2, .74)], .003), (loop(rounded([(1.62, .90), (1.80, .90), (1.80, 1.04), (1.62, 1.04)], .02, 2)), .0025)], rlines=[([(.74, .58), (.74, 1.10)], .004), ([(.74, .585), (0, .585)], .004)],
        mould=[(-.90, .25, .68, .06), (.31, .90, .68, .06)], handles=[(.08, .97), (1.02, .98)], door=[(-.93, .425), (-.93, .80), (-.96, 1.07), (-.96, 2.5), (.29, 2.5), (.29, 1.07), (.27, .425)], door2=[(.27, .425), (.29, 1.07), (.29, 2.5), (1.24, 2.5), (1.24, 1.08), (1.22, .96), (1.02, .84), (.88, .60), (.84, .425)], pillar=(1.15, 1.13), hmat=CHROME, mirror=((1.02, 1.22, -.68), (.22, .17, .11), '#ffffff', PAINT, (.85, 1.13, -.72)), crown=curve((-2.3, .02), (-1.9, .04), (-1.2, .05), (2.4, .02)), crease=lambda x, z: .014 * np.exp(-((x - .46) / .07) ** 2) * sstep(-2.15, -1.8, z) * (1 - sstep(-1.2, -1.05, z)),
        hoodlines=[[(.80, -1.05), (.80, -1.7), (.74, -2.02), (.45, -2.14), (-.1, -2.17)]], cowl=(-1.14, -.95, .78), ws=([(-.001, 1.13), (.745, 1.14), (.655, 1.705), (-.001, 1.72)], [0, .05, .05, 0]), rw=([(-.001, 1.20), (.68, 1.20), (.62, 1.68), (-.001, 1.70)], [0, .06, .06, 0]),
        dlo=([(-.84, 1.155), (-.36, 1.665), (.0, 1.715), (1.9, 1.715), (2.10, 1.66), (2.14, 1.22), (2.08, 1.17), (.4, 1.16)], [.03, .08, .1, .1, .08, .05, .04, 0]), cuts=[(-1, .25, -1, .23), (.32, 1.10, .30, 1.08), (1.20, 2.4, 1.18, 2.4)],
        floor=(.48, -1.0, 1.3), dash=(0, 1.12, -.62, .78), wipers=[((.55, 1.145, -1.10), ((.66, 1.185, -1.00), (.05, 1.185, -1.11))), ((-.10, 1.15, -1.17), ((.02, 1.18, -1.125), (-.58, 1.185, -1.02)))], plates=[((0, .73, 2.40), dict(w=.44, h=.13)), ((0, .55, -2.285), dict(back=False, w=.44, h=.13))])
    car(k, S); seat(k, .40, .74, .20, .52, .52, .62, '#57504a'); seat(k, -.40, .74, .20, .52, .52, .62, '#57504a'); bench(k, .76, 1.08, 1.36, .48, .56, '#57504a'); steer_wheel(k, .40, 1.11, -.30, R=.19)
    if k.lod < 2:
        with k.mirror():
            k.tube(fillet([(.62, 1.775, -.05), (.62, 1.85, .05), (.62, 1.85, 1.85), (.62, 1.80, 1.98)], .06, k.q(3, 1)), .016, k.q(7, 4), mat=MATTE, col='#202122'); k.box((.90, .38, .0), (.13, .05, 1.75), .015, MATTE, '#252627')
            if k.lod == 0: [k.bar((.62, 1.78, z), (.62, 1.85, z), .014, 6, mat=MATTE, col='#202122') for z in (.6, 1.25)]
        with k.on(sym=False): k.lathe([(0, .205), (.20, .20), (.33, .17), (.37, .12), (.375, 0)], k.q(26, 12), (-.12, 1.02, 2.36), 'z', PAINT, '#dcdcdc'); k.box((0, 1.70 if False else 1.785, 2.16), (.42, .03, .06), .01, TAIL, '#b0121c')
    return dict(len=4.80, wid=1.87, hei=1.87, wheelbase=2.75, track=1.57, wheelR=R, mass=1850, **{'class': 'car'}, seats=[person_meta(.40, .77, .22, pose='drive'), person_meta(-.40, .77, .22), person_meta(.42, .79, 1.10), person_meta(-.42, .79, 1.10)], doors=[dict(x=.95, z=-.30), dict(x=-.95, z=-.30), dict(x=.95, z=.70), dict(x=-.95, z=.70)], head=[[.72, .88, -2.16], [-.72, .88, -2.16]], tail=[[.82, .94, 2.32], [-.82, .94, 2.32]], exhaust=[-.55, .40, 2.30], cam=dict(dist=6.2, h=2.1), horn='suv', hub=dict(x=.40, y=1.11, z=-.30, r=.19, tilt=.45), paints=[0x17181a, 0xd8d9d6, 0xa9adb0, 0x2e3b34, 0x5c1016, 0x1c2f4c], vars=[PLV])


def police(k):
    """Double-cab pickup with benches in the back."""
    R, zF, zR, Ra = .37, -1.525, 1.525, .43
    S = dict(R=R, zF=zF, zR=zR, Ra=Ra, rr=.21, tw=.235, tx=.765, belt=(-1.1, .85), yref=.72, gref=1.38, inner=.50, nside=15, rim='steel', rimcol='#c6c8c9', W=curve((.34, .82), (.46, .86), (.65, .895), (.82, .90), (1.0, .885), (1.2, .86)),
        zf=curve((.34, -2.27), (.48, -2.36), (.62, -2.385), (.78, -2.37), (.94, -2.30), (1.15, -2.22)), zr=curve((.36, 2.72), (.52, 2.76), (.70, 2.77), (1.0, 2.76), (1.2, 2.75)), y0=curve((-2.4, .42), (-1.9, .38), (-1.0, .36), (1.0, .37), (2.0, .42), (2.8, .46)), y1=curve((-2.4, .905), (-2.1, .98), (-1.7, 1.03), (-1.15, 1.065), (-.4, 1.075), (.9, 1.09), (2.8, 1.09)),
        b=dict(rf=.27, rr=.08, bowf=.11, bowr=.01, roll=.045), disp=bump_lines((.86, .0, .010), (.68, .09, .010), [(zF, R), (zR, R)], Ra, .026, (-2.0, -1.5, 2.3, 2.7)), two=(lambda z: .52 + 0 * z, '#2a2c2e', MATTE), bed=(1.04, 2.69, .80),
        g=(curve((1.0, .85), (1.2, .815), (1.5, .75), (1.78, .69)), curve((.98, -1.28), (1.08, -1.14), (1.35, -.79), (1.6, -.46), (1.8, -.18)), curve((.98, .93), (1.2, .915), (1.5, .87), (1.8, .78)), 1.0, curve((-.4, 1.705), (.1, 1.745), (.6, 1.745), (.9, 1.72))), gb=dict(rf=.15, rr=.12, bowf=.09, bowr=.02, roll=.06, depth=.6), roof=.035,
        lamp=[('f', .52, .745), ('f', .54, .885), ('s', -2.10, .905), ('s', -2.03, .89), ('s', -2.06, .765)], tail=[('r', .745, .72), ('r', .745, 1.02), ('s', 2.70, 1.02), ('s', 2.70, .72)], grille=([(-.001, .72), (.44, .72), (.47, .87), (-.001, .88)], [0, .03, .03, 0], 'grille2'), low=([(-.001, .47), (.55, .47), (.60, .56), (-.001, .58)], [0, .03, .03, 0]), fog=(.70, .52, .05),
        lines=[([(-1.03, .42), (-1.03, .76), (-1.06, 1.01)], .004), ([(-.10, .42), (-.09, 1.02)], .004), ([(.78, .42), (.80, 1.03)], .004), ([(-1.03, .425), (.78, .425)], .004), ([(.985, .42), (.985, 1.04)], .005), ([(-1.98, .68), (-2.3, .70)], .003)], rlines=[([(.735, .56), (.735, 1.04)], .004), ([(.735, .565), (0, .565)], .004)],
        handles=[(-.28, .93), (.60, .94)], door=[(-1.03, .425), (-1.03, .76), (-1.06, 1.01), (-1.06, 2.5), (-.09, 2.5), (-.09, 1.02), (-.10, .425)], door2=[(-.10, .425), (-.09, 1.02), (-.09, 2.5), (.80, 2.5), (.80, 1.03), (.78, .425)], pillar=(.81, .81), hmat=MATTE, hcol='#151617', mirror=((1.0, 1.16, -.82), (.22, .17, .11), '#17181a', MATTE, (.84, 1.06, -.86)), crown=curve((-2.4, .02), (-2.0, .035), (-1.3, .05), (2.8, .02)), crease=lambda x, z: .012 * np.exp(-((x - .45) / .07) ** 2) * sstep(-2.2, -1.9, z) * (1 - sstep(-1.35, -1.2, z)),
        hoodlines=[[(.78, -1.2), (.78, -1.8), (.72, -2.14), (.45, -2.26), (-.1, -2.29)]], cowl=(-1.24, -1.05, .77), ws=([(-.001, 1.065), (.735, 1.075), (.645, 1.665), (-.001, 1.68)], [0, .05, .05, 0]), rw=([(-.001, 1.17), (.62, 1.17), (.57, 1.60), (-.001, 1.61)], [0, .05, .05, 0]),
        dlo=([(-.92, 1.095), (-.42, 1.625), (-.05, 1.675), (.58, 1.675), (.735, 1.63), (.76, 1.16), (.70, 1.11), (.1, 1.10)], [.03, .08, .1, .1, .08, .05, .04, 0]), cuts=[(-1.2, -.13, -1.2, -.15), (-.06, 1.2, -.08, 1.2)],
        floor=(.46, -1.1, .2), dash=(0, 1.05, -.74, .76), wipers=[((.55, 1.085, -1.17), ((.66, 1.12, -1.075), (.05, 1.12, -1.18))), ((-.10, 1.09, -1.24), ((.02, 1.115, -1.20), (-.58, 1.12, -1.095)))], plates=[((0, .50, 2.80), dict(w=.44, h=.13)), ((0, .52, -2.415), dict(back=False, w=.44, h=.13))])
    b, g = car(k, S); seat(k, .39, .70, -.02, .50, .50, .60, '#33363a'); seat(k, -.39, .70, -.02, .50, .50, .60, '#33363a'); bench(k, .70, .62, 1.30, .40, .50, '#33363a'); steer_wheel(k, .39, 1.07, -.52, R=.19); q = k.q
    # bed: floor, liners, rails, benches, hoops
    us = b.sz(np.linspace(1.04, 2.70, q(6, 3, 2)), np.full(q(6, 3, 2), .72))[:, 0]
    with k.mirror():
        k.quad((.80, .60, 1.04), (.80, .60, 2.69), (.80, 1.07, 2.69), (.80, 1.07, 1.04), PAINT, '#d8d8d8'); c = k.chunks[-1]; c['N'] = -c['N']; c['T'] = c['T'][:, ::-1]; k.quad((0, .60, 2.69), (.80, .60, 2.69), (.80, 1.07, 2.69), (0, 1.07, 2.69), PAINT, '#d8d8d8'); c = k.chunks[-1]; c['N'] = -c['N']; c['T'] = c['T'][:, ::-1]; k.quad((.80, .60, 1.04), (0, .60, 1.04), (0, 1.07, 1.04), (.80, 1.07, 1.04), PAINT, '#d8d8d8'); c = k.chunks[-1]; c['N'] = -c['N']; c['T'] = c['T'][:, ::-1]; k.quad((0, .60, 2.69), (.80, .60, 2.69), (.80, .60, 1.04), (0, .60, 1.04), MATTE, '#3a3c3e')
        k.box((.60, .94, 1.86), (.34, .07, 1.5), .012, MATTE, '#2b3440')
        if k.lod < 2: k.box((.60, .76, 1.86), (.05, .30, 1.4), 0, MATTE, '#2c2e30'); k.tube(fillet([(.80, 1.08, 1.12), (.80, 1.72, 1.12), (0, 1.74, 1.12)], .12, q(4, 1)), .022, q(8, 4), mat=MATTE, col='#1b1c1e'); k.tube([(.80, 1.62, 1.12), (.80, 1.09, 2.62)], .020, q(8, 4), mat=MATTE, col='#1b1c1e')
        if k.lod == 0: k.bar((.80, 1.36, 1.86), (.80, 1.08, 1.86), .016, 6, mat=MATTE, col='#1b1c1e'); k.bent([(0, .44, -2.50), (.52, .44, -2.48), (.80, .46, -2.34), (.86, .48, -2.14)], .12, .028, 8, 3, mat=MATTE, col='#1b1c1e'); k.bent([(.34, .46, -2.46), (.36, .92, -2.45), (0, .94, -2.47)], .10, .024, 8, 3, mat=MATTE, col='#1b1c1e'); k.bent([(0, .48, 2.86), (.70, .48, 2.86), (.80, .50, 2.76)], .08, .032, 8, 3, mat=MATTE, col='#1b1c1e')
    if k.lod < 2:
        gu = lines(b.sz(-.98, .8)[0, 0], b.sz(-.15, .8)[0, 0]); st = b.side([(-1.0, .635), (.96, .635), (.96, .745), (-1.0, .745)]).difference(b.side(arch(zF, R + .005, Ra + .02, 16, .2), .2)); dp = [(b.side(S['door']), 10), (b.side(S['door2']), 14)]; skin(k, b, st, lines((b.k[2], b.k[3], q(15, 5))), q(lines((0, 1, 7)), [0, 1]), TEX, '#e9ecee', door=dp, off=.004)
        d1 = b.side([(-.92, .765), (.70, .765), (.70, .905), (-.92, .905)]); decal(k, b, d1, lines((b.k[2], b.k[3], q(15, 5))), q(lines((0, 1, 7)), [0, 1]), 'police', off=.005, door=dp); d2 = b.rear([(-.001, .80), (.52, .80), (.52, .97), (-.001, .97)]); 
        with k.on(sym=False): k.quad((-.50, .80, 2.782), (.50, .80, 2.782), (.50, .985, 2.778), (-.50, .985, 2.778), PAINT, '#ffffff', 'police')
    lightbar(k, 1.79, .02, 1.16)
    if k.lod == 0: k.bar((.30, 1.77, .02), (.30, 1.81, .02), .02, 6, mat=MATTE, col=BLACK); k.tube([(-.5, 1.75, .55), (-.52, 2.35, .85)], [.004, .002], 4, mat=MATTE, col=BLACK, sym=False)
    return dict(len=5.25, wid=1.82, hei=1.92, cz=.18, wheelbase=3.05, track=1.53, wheelR=R, mass=1900, **{'class': 'car'}, seats=[person_meta(.39, .73, 0, pose='drive'), person_meta(-.39, .73, 0), person_meta(.55, 1.0, 1.5, 1.57), person_meta(-.55, 1.0, 1.5, -1.57), person_meta(.55, 1.0, 2.2, 1.57), person_meta(-.55, 1.0, 2.2, -1.57)], doors=[dict(x=.93, z=-.50), dict(x=-.93, z=-.50), dict(x=.93, z=.38), dict(x=-.93, z=.38)], head=[[.70, .82, -2.27], [-.70, .82, -2.27]], tail=[[.82, .87, 2.76], [-.82, .87, 2.76]], exhaust=[.55, .36, 2.70], cam=dict(dist=6.6, h=2.1), horn='suv', siren=[0, 1.88, .02], hub=dict(x=.39, y=1.07, z=-.52, r=.19, tilt=.45), paints=[0x14284f], vars=[PLV])


def sports(k):
    R, zF, zR, Ra = .335, -1.30, 1.30, .385
    S = dict(R=R, zF=zF, zR=zR, Ra=Ra, rr=.235, tw=.255, tx=.81, belt=(-.95, 1.5), yref=.45, gref=.98, inner=.55, nside=15, W=curve((.10, .86), (.20, .92), (.40, .955), (.58, .96), (.74, .925), (.95, .88)),
        zf=curve((.10, -2.10), (.18, -2.18), (.32, -2.19), (.45, -2.14), (.60, -2.02), (.85, -1.85)), zr=curve((.12, 2.02), (.30, 2.14), (.50, 2.19), (.70, 2.20), (.95, 2.16)), y0=curve((-2.2, .13), (-.9, .14), (.9, .14), (1.7, .17), (2.25, .22)), y1=curve((-2.2, .50), (-2.0, .57), (-1.65, .755), (-1.3, .825), (-.95, .815), (-.3, .785), (.6, .815), (1.2, .885), (1.7, .905), (2.05, .90), (2.25, .885)),
        b=dict(rf=.42, rr=.30, bowf=.24, bowr=.10, roll=curve((-2.2, .05), (-1.4, .06), (-.8, .06), (.8, .06), (1.4, .10), (2.2, .05))), disp=lambda x, y, z, u: bump_lines((.62, .06, .020), (.40, .10, .030), [(zF, R), (zR, R)], Ra, .034, (-1.6, -.9, 1.2, 1.6), (-.9, -.4, .5, .85))(x, y, z, u) - .06 * np.exp(-((y - .50) / .11) ** 2) * sstep(.35, .80, z) * (1 - sstep(.86, .93, z)), two=(lambda z: .205 + 0 * z, '#111213', MATTE),
        g=(curve((.74, .80), (.86, .74), (1.0, .655), (1.14, .55)), curve((.72, -1.12), (.80, -.96), (.94, -.60), (1.07, -.20), (1.14, .12)), curve((.72, 1.92), (.84, 1.66), (.96, 1.30), (1.07, .88), (1.14, .55)), .745, curve((-.4, 1.10), (.1, 1.135), (.5, 1.135), (1.0, 1.10))), gb=dict(rf=.20, rr=.22, bowf=.16, bowr=.12, roll=.05, depth=.8), roof=.04,
        lamp=[('f', .50, .405), ('f', .56, .47), ('s', -1.70, .640), ('s', -1.62, .625), ('s', -1.80, .475)], tail=[('r', .16, .755), ('r', .16, .815), ('s', 1.98, .845), ('s', 2.02, .775)], grille=([(-.001, .20), (.40, .20), (.50, .32), (-.001, .35)], [0, .03, .04, 0], 'grille2'), plr=([(-.001, .46), (.27, .46), (.27, .60), (-.001, .60)], [0, .02, .02, 0]),
        lines=[([(-.70, .25), (-.78, .50), (-.80, .72)], .0035), ([(.48, .25), (.55, .45), (.50, .77)], .0035), ([(-.70, .25), (.48, .25)], .0035)], flines=[([(.62, .22), (.70, .36)], .003)], rlines=[([(.80, .40), (0, .40)], .004)],
        handles=[(.30, .70)], door=[(-.70, .25), (-.78, .50), (-.80, .72), (-.80, 1.6), (.50, 1.6), (.50, .77), (.55, .45), (.48, .25)], mirror=((.985, .855, -.52), (.20, .11, .13), '#ffffff', PAINT, (.80, .79, -.56)), crown=curve((-2.2, .02), (-1.8, .035), (-1.2, .06), (-.8, .05), (1.4, .03), (2.2, .012)), crease=lambda x, z: .022 * np.exp(-((x - .40 - .16 * (z + 1.9)) / .08) ** 2) * sstep(-2.0, -1.6, z) * (1 - sstep(-1.15, -1.0, z)),
        hoodlines=[[(.70, -.98), (.66, -1.5), (.50, -1.92), (-.1, -2.02)], [(.70, 1.62), (.66, 2.0), (.50, 2.10)]], cowl=(-1.10, -.88, .72), ws=([(-.001, .79), (.68, .80), (.53, 1.085), (-.001, 1.10)], [0, .05, .05, 0]), rw=([(-.001, .845), (.55, .845), (.45, 1.075), (-.001, 1.085)], [0, .06, .06, 0]),
        dlo=([(-.76, .805), (-.12, 1.065), (.15, 1.095), (.48, 1.085), (.92, .985), (1.12, .885), (.5, .835)], [.03, .1, .12, .12, .1, .03, .03]), cuts=[(-1, .52, -1, .50), (.56, 1.4, .54, 1.4)],
        floor=(.20, -.90, .5), dash=(0, .775, -.34, .60), wipers=[((.45, .835, -.97), ((.60, .870, -.83), (.0, .870, -.985)))], plates=[((0, .53, 2.205), dict(rx=-.04, w=.40, h=.12)), ((0, .40, -2.235), dict(back=False, w=.36, h=.10))])
    car(k, S)
    for s in (1, -1): seat(k, s * .38, .28, .24, .50, .54, .60, '#1b1b1d', lean=.42)
    steer_wheel(k, .38, .63, -.26, R=.175, tilt=.40); q = k.q
    if k.lod < 2:
        with k.mirror(): k.box((.62, .97, 1.93), (.03, .15, .18), .008, MATTE, '#111213', rx=.3); k.lathe([(.032, .02), (.045, .02), (.047, -.06)], q(14, 7), (.36, .27, 2.19), 'z', CHROME, '#c4c6c8'); k.lathe([(0, -.03), (.034, -.03)], q(12, 6), (.36, .27, 2.19), 'z', MATTE, '#050505')
    with k.on(sym=False): P = [(-.02, .022), (.10, .012), (.30, -.004), (.30, -.018), (.10, -.010), (-.02, .0)]; k.prism([(1.80 + a, 1.045 + b_ * 1.2 + .05 * a) for a, b_ in P], 'x', -.86, .86, PAINT, '#ffffff', bevel=0); k.box((.865, 1.05, 1.96), (.014, .13, .36), .004 if k.lod == 0 else 0, PAINT, '#ffffff'); k.box((-.865, 1.05, 1.96), (.014, .13, .36), .004 if k.lod == 0 else 0, PAINT, '#ffffff')
    return dict(len=4.40, wid=1.93, hei=1.18, wheelbase=2.60, track=1.62, wheelR=R, mass=1320, **{'class': 'car'}, seats=[person_meta(.38, .27, .26, pose='drive'), person_meta(-.38, .27, .26)], doors=[dict(x=1.0, z=-.15), dict(x=-1.0, z=-.15)], head=[[.66, .54, -1.95], [-.66, .54, -1.95]], tail=[[.60, .79, 2.14], [-.60, .79, 2.14]], exhaust=[.36, .27, 2.22], cam=dict(dist=5.6, h=1.6), horn='sports', hub=dict(x=.38, y=.63, z=-.26, r=.175, tilt=.40), paints=[0xf2b400, 0xe8460c, 0xb30e18, 0x7ac41c, 0x1668d8], vars=[PLV], dirt=-.22)


TYPES = dict(sedan=sedan, suv=suv, police=police, sports=sports)
