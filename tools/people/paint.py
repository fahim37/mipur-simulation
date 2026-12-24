"""What is painted on clothes, hands, hair and shoes. Every painter gets the rest position R of a texel, so seams and pockets sit where a tailor puts them."""
from bake import *
from garments import along, on_arm, neck_open, UL, FL
def out(c, a=None, m=None, o=None):
    n = len(c); c = c if c.ndim == 2 else np.repeat(c[:, None], 3, 1); a = np.zeros(n) if a is None else a; r = dict(A=np.concatenate([np.clip(np.where(a[:, None] > .5, c, c * .5), 0, 1), a[:, None]], 1).astype(f32), M=(np.zeros(n) if m is None else m).astype(f32), O=(np.ones(n) if o is None else o).astype(f32)); return r
line = lambda d, w: sst(w, w * .35, np.abs(d))
def base(R, k=1.): x, y, z = R.T; return 1 + .10 * k * fbm(x * 14, y * 14, z * 14, 31) + .07 * k * vnoise(x * 700, y * 700, z * 700, 33)
def stitch(R, d, w=.0011, f=240): return line(d, w) * (.5 + .5 * np.sin((R[:, 0] + R[:, 1] + R[:, 2]) * f * 6.28 * .5) > .25)
def cloth(kind, **k):
    """kind picks the details. k: hem, slv (sleeve length in metres), neck (radius), and so on."""
    def f(name, S, N, R):
        x, y, z = R.T; ax = np.abs(x); fr = z < .01; c = base(R); m = np.zeros(len(R)); a = np.zeros(len(R)); hem, L = k.get('hem', 0), k.get('slv', 9); arm = on_arm(R); al = along(R); nk = neck_open(R, k.get('neck', .072), tilt=k.get('ntilt', .25), front=k.get('nfront', 0)) if y.max() > 1.36 else np.full(len(R), 9.); up = y > 1.0
        dhem = np.where(arm, L - al, y - hem); rgb = None
        if kind in ('tee', 'shirt', 'panjabi', 'kameez', 'kurti', 'vest', 'gown', 'fshirt', 'uniform', 'blouse'): c *= 1 - .22 * line(dhem - .018, .0012) - .16 * sst(.004, .0, dhem); c *= 1 - .20 * line(np.where(ax > .12, (R - [0, 0, 0]) @ V(0, 0, 0) + al * 0 + (ax - .172 - (1.40 - y) * .10), 9), .0014) * (y > 1.24) * (y < 1.45)
        if kind == 'tee': rib = nk < .019; c *= np.where(rib & (y > 1.36), .90 + .08 * np.sin(np.arctan2(x, z) * 160), 1); c *= 1 - .25 * line(nk - .019, .0012); b = fr & ~arm; w = k.get('art', 0); m = np.where(b & (w > 0), np.maximum(sst(.0015, 0, np.abs(y - 1.262) - .0085), np.maximum(sst(.0015, 0, np.abs(y - 1.235) - .0085), sst(.0015, 0, np.abs(y - 1.208) - .0085))) * sst(.118, .114, ax) * (.82 + .18 * vnoise(x * 420, y * 420, z * 420, 6)), 0)
        if kind in ('shirt', 'fshirt', 'uniform'):
            pl = fr & (ax < .05) & ~arm; c *= 1 - .24 * line(np.where(pl, ax - .0165, 9), .0011) - .30 * line(np.where(pl, x - .0165, 9), .0016); pk = (np.abs(ax - .078) < .060) & fr & ~arm & (y > 1.1) if kind == 'uniform' else (np.abs(x + .078) < .060) & fr & ~arm; bx = np.maximum(np.abs(np.where(kind == 'uniform', ax, -x) - .078) - .050, np.abs(y - 1.245) - .058); c *= 1 - .24 * line(np.where(pk, bx, 9), .0012); fl = np.maximum(np.abs(np.where(kind == 'uniform', ax, -x) - .078) - .053, np.abs(y - 1.290) - .018); c *= 1 - .26 * line(np.where(pk, fl, 9), .0013)
            by = np.abs(((y - .93) / .088) % 1 - .5) * .088; bt = pl & (np.hypot(x, by - 0) < .0052) & (y < 1.40) & (y > hem + .03); rgb = np.where(bt[:, None], np.array((.86, .84, .78)) if kind != 'uniform' else np.array((.70, .66, .50)), 0); a = np.where(bt, 1., a); c *= 1 - .18 * line(np.where(z > .03, y - 1.355, 9), .0013)
            if L > UL: c *= 1 - .25 * line(np.where(arm, L - al - .055, 9), .0013)
        if kind == 'uniform': ep = np.maximum(np.abs(z - .010) - .021, np.maximum(.066 - ax, ax - .150)); on = (ep < 0) & (y > 1.40) & ~arm; c = np.where(on, c * .45, c); nm = (np.abs(ax - .078) < .034) & (np.abs(y - 1.322) < .0085) & fr & ~arm; rgb = np.where(nm[:, None], (.10, .11, .14), 0 if rgb is None else rgb); a = np.where(nm, 1., a); bd = arm & (np.hypot(al - .115, z + 0 * al) < .030) & (N[:, 0] * np.sign(x) > .3); m = np.where(bd, .85, m)
        if kind == 'panjabi':
            pl = fr & ~arm & (y > 1.13); q = np.abs(ax - .017); em = pl & (ax < .030); mo = .5 + .5 * np.sin(y * 420) * np.cos(ax * 520); m = np.where(em, sst(.15, .35, mo) * .9 + line(ax - .029, .0020), m); m = np.maximum(m, line(np.where(pl, y - 1.13, 9), .0024) * (ax < .031)); cf = arm & (L - al < .050) & (L - al > .008); m = np.where(cf, np.maximum(sst(.1, .4, .5 + .5 * np.sin(al * 500) * np.sin(np.arctan2(z, y) * 60)), line(L - al - .048, .002)), m) * k.get('emb', 1.); c *= 1 - .3 * line(np.where(pl, x, 9), .0011); by = np.abs(((y - 1.15) / .062) % 1 - .5) * .062; bt = pl & (np.hypot(x, by) < .0050); rgb = np.where(bt[:, None], (.80, .72, .52), 0); a = np.where(bt, 1., a)
        if kind in ('kameez', 'kurti'):
            yk = fr & ~arm & (y > 1.20) & (ax < .085); r = np.maximum((np.hypot(x / .085, (y - 1.43) / .215) - 1) * .09, -.03); m = np.where(yk & (r < 0), sst(.2, .5, .5 + .5 * np.sin(x * 330) * np.sin(y * 330)) * .8 + line(r + .003, .003), m); b2 = ~arm & (y - hem < .060); m = np.where(b2, np.maximum(sst(.2, .5, .5 + .5 * np.sin(np.arctan2(x, z) * 60) * np.sin(y * 210)), line(y - hem - .056, .0025)), m); m = np.where(arm & (L - al < .035), .9, m) * k.get('emb', 1.)
        if kind == 'hoodie':
            c *= 1 + .05 * vnoise(x * 240, y * 240, z * 240, 9); rb = np.where(arm, L - al < .062, (y - hem) < .058); c = np.where(rb, c * (.86 + .10 * np.sin(np.where(arm, np.arctan2(z, y - 1.1) * 60, np.arctan2(x, z) * 120))), c); c *= 1 - .3 * line(np.where(arm, L - al - .062, y - hem - .058), .0016); pk = fr & ~arm; bx = np.maximum(np.abs(y - 1.005) - .072, ax - (.150 - .55 * np.maximum(y - .995, 0))); c *= 1 - .34 * line(np.where(pk, bx, 9), .0022); c *= 1 - .10 * sst(.004, -.004, np.where(pk, bx - .004, 9)) * 0; ds = fr & ~arm & (y > 1.24) & (y < 1.41); d = np.abs(ax - .030 - .004 * np.sin(y * 60)) - .0022; rgb = np.where((ds & (d < 0))[:, None], (.78, .77, .73), 0); a = np.where(ds & (d < 0), 1., a)
        if kind in ('jeans', 'trouser', 'uniformp', 'salwar', 'pyjama'):
            c *= 1 - .2 * line(y - hem - .022, .0013); outer = np.arctan2(-(z - .0), ax - .092); sm_ = np.abs(outer) * .075; c *= 1 - (.30 if kind == 'jeans' else .16) * line(np.where(ax > .09, z - .006, 9), .0016)
            if kind == 'jeans': fd = sst(.86, .70, y) * sst(.42, .58, y) * sst(.03, -.07, z) + .7 * np.exp(-((y - .50) / .07) ** 2) * sst(.02, -.05, z); c *= 1 + .55 * fd + .25 * sst(.012, .0, y - hem); c *= 1 + .16 * vnoise(x * 900, y * 160, z * 900, 41); w = sst(.55, .9, np.abs(np.sin((y + ax * .55) * 190))) * np.exp(-((y - .86) / .035) ** 2) * (z < 0); c *= 1 + .18 * w
            if kind in ('jeans', 'trouser', 'uniformp'): fl = z < 0; c *= 1 - .3 * line(np.where(fl & (y > .84), x, 9), .0014); pc = fl & (y > .88) & (ax > .05); c *= 1 - .3 * line(np.where(pc, (y - .975) + (ax - .085) * -1.0 + .02, 9), .0016); bp = np.maximum(np.abs(ax - .085) - .058, np.abs(y - .905) - .062); c *= 1 - .26 * line(np.where(z > .04, bp, 9), .0016); wb = y > .972; c *= np.where(wb, .93, 1) * (1 - .3 * line(y - .972, .0014))
            if kind == 'trouser': c *= 1 + .10 * line(np.where(z < 0, ax - .094, 9), .0022) * (y < .84)
        if kind == 'lungi': c *= 1 - .25 * line(np.where(fr, x - .035, 9), .002)
        if kind == 'sari': m = sst(.004, 0, np.abs(y - hem - .045) - .034) * .9 + line(y - hem - .088, .0025)
        if kind == 'edge': m = k['edge'](R)
        if kind == 'vest': c *= 1 - .3 * line(nk - .010, .0012)
        if kind == 'hiviz': st = np.maximum(sst(.002, 0, np.abs(y - 1.10) - .022), np.maximum(sst(.002, 0, np.abs(y - 1.235) - .022) * 1., sst(.002, 0, np.abs(ax - .105) - .020) * (y > 1.24))); m = st; c *= 1 - .3 * line(np.where(fr, x, 9), .002)
        c3 = np.repeat(np.clip(c, .1, 2)[:, None], 3, 1)
        if rgb is not None: c3 = np.where(a[:, None] > .5, rgb, c3)
        return out(c3, a, m)
    return f
def hands(hero):
    """Skin of arms and hands: knuckles, creases, nails, lighter palm."""
    def f(name, S, N, R):
        m = np.stack([np.abs(R[:, 0]), R[:, 1], R[:, 2]], 1); q = m - WR; s, r, p = q @ HD, q @ RADIAL, q @ PALM; nn = np.stack([N[:, 0] * np.sign(R[:, 0]), N[:, 1], N[:, 2]], 1); pn = nn @ PALM; x, y, z = R.T; c = np.ones((len(R), 3)) * (1 + .07 * fbm(x * 60, y * 60, z * 60, 3) + .05 * vnoise(x * 800, y * 800, z * 800, 4))[:, None]; pal = sst(.1, .6, pn) * sst(-.005, .015, s); c *= 1 + pal[:, None] * np.array((.38, .30, .26)); kn = np.exp(-((s - .094) / .010) ** 2) * sst(.0, -.5, pn) + .8 * np.exp(-((s - .128) / .007) ** 2) * sst(.0, -.5, pn); c *= 1 - kn[:, None] * np.array((.22, .28, .28)); c *= 1 + .12 * (vnoise(x * 300, y * 300, z * 300, 7) * kn)[:, None]; c *= 1 - .10 * sst(.0, -.5, pn)[:, None] * sst(-.01, .02, s)[:, None]
        el = np.exp(-(((m - EL) ** 2).sum(1)) / .035 ** 2); c *= 1 - .15 * el[:, None]; return out(c)
    return f
def hair(F, k=.30):
    def f(name, S, N, R): s = flow(pts(S), F.seed); c = np.clip(1 + k * 2 * s, .25, 2); return out(c, o=np.clip(.50 + .5 * sst(-.35, .45, s), 0, 1))
    return f
def shoe(kind):
    """Uppers take the person's shoe colour; soles, laces and straps have their own."""
    def f(name, S, N, R):
        x, y, z = np.abs(R[:, 0]), R[:, 1], R[:, 2]; c = np.repeat(base(R, .6)[:, None], 3, 1); a = np.zeros(len(R))
        if kind == 'sneaker': toe = np.maximum(-z - .12, 0) * .16; hs = np.interp(z, [-.19, -.10, 0, .088], [.022, .025, .030, .036]); so = (y - toe) < hs - .001; c = np.where(so[:, None], (.80, .79, .76), c); a = np.where(so, 1., a); g = so & (np.abs(y - toe - hs * .55) < .0012); c = np.where(g[:, None], (.45, .45, .44), c); tr = so & (y - toe < .004); c = np.where(tr[:, None], (.25, .24, .23), c); la = (np.abs(x - .0965) < .024) & (z < -.02) & (z > -.105) & (y > .055) & (np.abs(((z + .030) / .021 + .5) % 1 - .5) < .24); c = np.where((la & ~so)[:, None], (.88, .87, .84), c); a = np.where(la & ~so, 1., a); st = ~so & ~la & (np.abs(z + .02 + (y - .04) * .8) < .012) & (y < .078) & (x > .10); c = np.where(st[:, None], c * .45, c)
        if kind == 'loafer': so = y < np.where(z > .012, .0225, .0118); c = np.where(so[:, None], c * .4, c); c *= 1 - .35 * line(np.where((z < -.02) & (y > .03), z + .055 - (x - .1) ** 2 * 9, 9), .0016)[:, None]
        if kind == 'sandal': so = y < .0135; c = np.where(so[:, None], (.16, .13, .11), c); a = np.where(so, 1., a)
        return out(c, a)
    return f
def feet(name, S, N, R): x, y, z = np.abs(R[:, 0]), R[:, 1], R[:, 2]; c = np.repeat((base(R, .7) * (.92 - .10 * sst(.03, .0, y)))[:, None], 3, 1); nail = np.zeros(len(R)); 
def feet(name, S, N, R):
    x, y, z = np.abs(R[:, 0]), R[:, 1], R[:, 2]; c = np.repeat((base(R, .7) * (.94 - .16 * sst(.035, .005, y)))[:, None], 3, 1); nail = np.zeros(len(R))
    for tx, l in ((.079, -.178), (.0965, -.176), (.1110, -.168), (.1235, -.157), (.1345, -.145)): nail = np.maximum(nail, sst(1.1, .8, np.sqrt(((x - tx) / .0052) ** 2 + ((z - l + .002) / .0060) ** 2)) * (N[:, 1] > .2))
    return out(c * (1 + nail[:, None] * np.array((.45, .40, .42))))
