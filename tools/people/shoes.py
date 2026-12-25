"""Shoes: sneaker, loafer, sandal as distance fields, one texture chart that opens like an umbrella from above, and their paint."""
from body import *
from bake import Chart
from paint import base, line, out
SZ = [-.196, -.186, -.165, -.13, -.09, -.05, -.01, .035, .068, .086, .094]
OUTL = dict(sneaker=([.004, .022, .0365, .0455, .0475, .0430, .0375, .0375, .0345, .0225, .004], [.1030, .1030, .1035, .1035, .1020, .0995, .0970, .0955, .0950, .0950, .0950]), loafer=([.003, .015, .0290, .0405, .0435, .0390, .0335, .0340, .0310, .0195, .003], [.1040, .1040, .1040, .1035, .1020, .0990, .0965, .0955, .0950, .0950, .0950]))
def outline(P, k, z0=0.): # flat distance to the foot print
    w, cx = OUTL[k]; z = P[2] + z0; return (np.abs(np.abs(P[0]) - cint(z, SZ, cx)) - cint(z, SZ, w))
def upper(P, k, tz, th, hs, n=2.3): # body of the shoe over the print: height profile th at tz
    M = mir(P); w, cx = OUTL[k]; z = P[2]; W, C, T = cint(z, SZ, w), cint(z, SZ, cx), cint(z, tz, th); q = (np.abs((M[0] - C) / np.maximum(W * .975, 1e-3)) ** n + (np.maximum(P[1] - hs * .5, 0) / (T - hs * .5)) ** n) ** (1 / n); return np.maximum((q - 1) * np.minimum(W, T - hs * .5) * .75, .008 - P[1])
def f_sneaker(P, laces=True):
    M = mir(P); x, y, z = M; toe = np.maximum(-z - .13, 0) * .09; hs = cint(z, [-.19, -.10, .0, .09], [.024, .024, .028, .032]); o = outline(P, 'sneaker'); s = np.sqrt(np.maximum(o + .008, 0) ** 2 + np.maximum(np.abs(y - toe - hs / 2) - hs / 2 + .006, 0) ** 2) - .0075 + .0010 * np.exp(-((y - toe - hs * .55) / .0022) ** 2); s = np.maximum(s, np.maximum(-.193 - z, z - .092))
    u = upper(P, 'sneaker', [-.196, -.180, -.15, -.11, -.07, -.03, .0, .05, .094], [.040, .052, .058, .066, .080, .098, .108, .104, .100], .026) + .0035; rim = .092 + .5 * np.maximum(z - .045, 0) - .10 * np.maximum(.02 - z, 0) * 0 - y; u = np.maximum(u, np.where(z > -.020, -rim, -1)); hole = np.maximum(np.sqrt(((x - .0955) / .0275) ** 2 + ((z - .032) / .0500) ** 2) * .03 - .03, .060 - y); u = smax(u, -hole, .005) # opening for the ankle
    if not laces: return smin(s, u, .0022) # few triangles: laces are only painted
    tongue = rbox(M, (.0975, .100, -.022), (.0185, .020, .0035), .003, rot('x', 46)); d = smin(s, u, .0022); d = smin(d, tongue, .003)
    for i in range(5): zz = -.032 - i * .0165; top = float(cint(np.array([zz]), [-.15, -.11, -.07, -.03, 0], [.058, .066, .080, .098, .108])[0]) - .0010; d = np.minimum(d, limb(M, (.0790, top - .0085, zz - .003), (.1160, top - .0085, zz + .003), [.0026, .0026], bow=(0, .0090, 0)))
    return d
def f_loafer(P):
    M = mir(P); x, y, z = M; h = np.where(z > .018, .021, .0095 + np.maximum(-z - .14, 0) * .10); o = outline(P, 'loafer'); lift = np.maximum(-z - .15, 0) * .12; s = np.maximum(o - .001, np.abs(y - lift * .5 - h / 2 - .0005) - h / 2); s = np.maximum(s, np.maximum(-.195 - z, z - .092))
    u = upper(P, 'loafer', [-.196, -.180, -.15, -.11, -.07, -.045, -.01, .05, .094], [.022, .034, .043, .052, .062, .068, .070, .072, .074], .012) + .0015; hole = np.maximum(np.sqrt(((x - .0965) / .0265) ** 2 + ((z - .016) / .066) ** 2) * .03 - .03, .030 - y); u = smax(u, -hole, .003); strap = np.maximum(np.abs(u - .0010) - .0016, np.abs(z + .066 - (x - .1) ** 2 * 6) - .0085); return np.minimum(smin(s, u, .002), strap)
def ch_umbrella(name, dens, kind='sneaker'):
    """Seen from above, the sides folded outwards."""
    hx, hz, ax, az, top = dict(sneaker=(.0955, .032, .0275, .0500, .100), loafer=(.0965, .016, .0265, .066, .072), sandal=(0, 0, 1e-9, 1e-9, 0))[kind]
    def fn(p, n):
        P = np.abs(p[:, 0]), p[:, 1], p[:, 2]; cz = np.clip(P[2], -.135, .045); cx = np.interp(cz, SZ, OUTL['sneaker'][1]); d = np.stack([P[0] - cx, P[2] - cz], 1); r = np.linalg.norm(d, axis=1); d = d / (r[:, None] + 1e-6); y = P[1].copy()
        y = np.where((np.hypot((P[0] - hx) / ax, (P[2] - hz) / az) < 1.03) & (y < top), top, y); k = np.clip(.125 - y, 0, .13) * .95 * sst(0, .026, r) # the middle stays where it is, the lining keeps the height of the opening
        return np.clip(P[0] + d[:, 0] * k - .02 + .10, 0, .36), np.clip(P[2] + d[:, 1] * k + .33, 0, .56)
    return Chart(name, .36, .56, dens, fn)
def ch_sole(name, dens): return Chart(name, .13, .33, dens, lambda p, n: (np.clip(np.abs(p[:, 0]) - .035, 0, .13), np.clip(p[:, 2] + .215, 0, .33)))
is_sole = lambda p, n: np.where((n[:, 1] < -.55) & (p[:, 1] < .03), 1, 0)
def paint_shoe(kind):
    """Uppers take the person's shoe colour; soles, laces and lining have their own."""
    def f(name, S, N, R):
        x, y, z = np.abs(R[:, 0]), R[:, 1], R[:, 2]; c = np.repeat(base(R, .5)[:, None], 3, 1); a = np.zeros(len(R)); m = np.zeros(len(R))
        def fix(k, rgb): c[k] = np.array(rgb); a[k] = 1
        if kind == 'sneaker':
            toe = np.maximum(-z - .13, 0) * .09; hs = np.interp(z, [-.19, -.10, 0, .09], [.024, .024, .028, .032]); yy = y - toe; st = lambda d, w=.0012: line(d, w); c *= (1 - .30 * st(z + .150 - (x - .103) ** 2 * 16) * (y < .062))[:, None]; c *= (1 - .28 * st(np.abs(x - .0975) - (.021 + np.maximum(-z - .10, 0) * .1)) * (z > -.118) * (z < -.01))[:, None]; c *= (1 - .25 * st(z - .050 + (y - .06) * .5))[:, None]
            band = (np.abs(((z + .060) + (y - .045) * .55) % .024 - .012) < .0042) & (np.abs(z + .036) < .036) & (y > hs + .004) & (y < .076) & (np.abs(x - .098) > .026); c = np.where(band[:, None], c * .55, c); vent = (z < -.10) & (y > .045) & (np.hypot((x * 1000 / 7) % 1 - .5, (z * 1000 / 7) % 1 - .5) < .20) & (np.abs(x - .103) < .024) & (z > -.146); c = np.where(vent[:, None], c * .6, c)
            fix((y > .0) & (yy < hs - .0002), (.83, .82, .79)); k = (yy < hs) & (np.abs(yy - hs * .55) < .0013); c[k] = (.52, .52, .50); c[(yy < .0042)] = (.30, .29, .28); la = (z < -.024) & (z > -.106) & (np.abs(((z + .032) / .0165 + .5) % 1 - .5) * .0165 < .0034) & (np.abs(x - .0975) < .0205) & (N[:, 1] > .25); fix(la, (.86, .85, .82)); inn = (np.sqrt(((x - .0955) / .0275) ** 2 + ((z - .032) / .0500) ** 2) < 1.02) & (y < .091) & (y > .045); fix(inn, (.16, .16, .17))
        if kind == 'loafer': so = y < np.where(z > .018, .0215, .0100 + np.maximum(-z - .14, 0) * .10); c = np.where(so[:, None], c * .35, c); c *= (1 - .35 * line(np.hypot((x - .1025) / .026, (z + .10) / .052) * .03 - .03, .0011) * (z < -.07))[:, None]; inn = (np.sqrt(((x - .0965) / .0265) ** 2 + ((z - .016) / .066) ** 2) < 1.0) & (y < .066) & (y > .024); fix(inn, (.20, .15, .11))
        if kind == 'sandal': so = y < .0135; fix(so, (.14, .115, .10)); c *= (1 - .3 * line(np.abs(z + .085 + (x - .1) * .25) - .0145, .0010) * (y > .02))[:, None]
        return out(c, a, m)
    return f
