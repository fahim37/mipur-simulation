"""Skin of head, hands and feet on the base mesh's own texture layout, hair and beards that grow out of the scalp, eyes.
P0 is the reference head (a man's); everything is placed on it once and follows the vertices to every other face."""
from human import *
from bake import Chart, NSCALE, put
from scipy.spatial import cKDTree
def fit_head(**k): return fit(mh.shape(**k))
MEN = dict(muscle=.5, weight=.45, race=(.35, .15, .5)); _R = {}
def ref():
    """Reference head: positions, quads, texture layout."""
    if not _R:
        B = mh.base(); P = fit(mh.shape(**MEN)); _R['P'] = P[:mh.NBODY]; _R['raw'] = P; _R['T'] = skin_tris(); _R['N'] = vnormals(_R['P'], _R['T']); q = B.quads['body']; f = B.fuv; m = ~mouth_in()[q].all(1); q, f = q[m], f[m]; _R['q'], _R['f'] = q, f; _R['t'] = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); _R['tuv'] = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]); _R['uv'] = B.uv * [1, -1] + [0, 1]
        G = groups(); n = mh.NBODY; _R['he'], _R['nk'] = G['he'][:n], sum(_w(b) for b in ('neck01', 'neck02', 'neck03'))[:n]
        # vertices with two places in the layout
        c = np.unique(np.stack([_R['t'].ravel(), _R['tuv'].ravel()], 1), axis=0); u, k = np.unique(c[:, 0], return_counts=True); _R['seam'] = np.zeros(n, bool); _R['seam'][u[k > 1]] = True; d = {}; [d.setdefault(a, []).append(b) for a, b in c]; _R['cand'] = d
    return _R
def _w(b): v = np.zeros(len(mh.base().P)); i, w = mh.base().W[b]; np.add.at(v, i, w); return v
ISL = dict(head=(.638, .143, .9975, .860), ear=(.008, .363, .155, .456), hand=None, foot=None) # cut-outs of the layout (u0, v0, u1, v1), v from the top
def _isl():
    R = ref(); uv = R['uv']; G = groups(); n = mh.NBODY
    for k, g in (('hand', ['haR'] + [f'f{f}{i}R' for f in range(1, 6) for i in (1, 2, 3)]), ('foot', ['foR'])):
        w = sum(G[a][:n] for a in g); m = (w[R['t']] > .5).all(1); u = uv[R['tuv'][m]].reshape(-1, 2); y = u[:, 1] > .8; ISL[k] = tuple(u[y].min(0) - .004) + tuple(u[y].max(0) + .004)
class Island:
    """One cut-out of the layout, placed in an atlas at a scale (texels for the whole layout)."""
    def __init__(s, name, kind, S): 
        if ISL['hand'] is None: _isl()
        s.name, s.kind, s.S = name, kind, S; s.box = ISL[kind]
    def px(s): b = s.box; return int(np.ceil((b[2] - b[0]) * s.S)) + 4, int(np.ceil((b[3] - b[1]) * s.S)) + 4
    def at(s, at, uv): x, y, w, h = at.rect[s.name]; return np.stack([x + 2 + (uv[..., 0] - s.box[0]) * s.S, y + 2 + (uv[..., 1] - s.box[1]) * s.S], -1)
    def has(s, uv): b = s.box; return (uv[..., 0] > b[0]) & (uv[..., 0] < b[2]) & (uv[..., 1] > b[1]) & (uv[..., 1] < b[3])
def corners(ids, T, isl, at, flat, one=False):
    """Texture places for the corners of a thinned mesh. ids: vertex -> base vertex. Triangles that would cross two islands get the plain skin spot `flat` (texels)."""
    R = ref(); uv = R['uv']; out = np.zeros((len(T), 3, 2)); 
    for k, tr in enumerate(T):
        c = [R['cand'].get(ids[v], []) for v in tr]; best = None
        if all(c):
            for a in c[0]:
                for b in c[1]:
                    for d in c[2]:
                        q = uv[[a, b, d]]; 
                        for I in isl:
                            if I.has(q).all():
                                l = np.abs(q - q[[1, 2, 0]]).sum()
                                if best is None or l < best[0]: best = (l, I, q)
        X = P3 = ref()['P'][ids[tr]]; size = np.abs(X - X[[1, 2, 0]]).sum()
        out[k] = best[1].at(at, best[2]) if best is not None and best[0] < size * 2.2 + .02 else flat
    return out
def weld(ids, T, uv):
    """Split vertices where the texture place differs. Returns base ids, triangles, texels."""
    k = np.concatenate([T.reshape(-1, 1), np.round(uv.reshape(-1, 2) * 8).astype(np.int64)], 1); u, i, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); return ids[u[:, 0]], inv.reshape(-1, 3), uv.reshape(-1, 2)[i]

# ---------------------------------------------------------------- painting, in positions of the reference head
UPX, UPY = [0, .0024, .0050, .0080, .0108, .0140, .0171, .0192, .0209, .0226], [1.5545, 1.5548, 1.5556, 1.5553, 1.5560, 1.5549, 1.5530, 1.5490, 1.5469, 1.5450]
LOX, LOY = [0, .0056, .0130, .0179, .0203, .0226], [1.5342, 1.5344, 1.5353, 1.5382, 1.5424, 1.5446]
EUX, EUY = [.0206, .0242, .0291, .0341, .0389, .0427], [1.6157, 1.6192, 1.6210, 1.6211, 1.6196, 1.6172]; ELX, ELY = [.0206, .0242, .0305, .0375, .0427], [1.6154, 1.6142, 1.6130, 1.6133, 1.6164]
EYE0 = V(.02978, 1.61825, -.08884)
def hairline(P, kind='man'):
    """Metres above the hairline (positive where hair grows)."""
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; th = np.degrees(np.arctan2(x, -(z + .012)))
    T = dict(man=([0, 18, 34, 48, 60, 72, 80, 88, 97, 106, 118, 140, 180], [1.6905, 1.6925, 1.6980, 1.6900, 1.6660, 1.6330, 1.5980, 1.5960, 1.6420, 1.6380, 1.5980, 1.5700, 1.5640]), recede=([0, 18, 34, 48, 60, 72, 80, 88, 97, 106, 118, 140, 180], [1.7020, 1.7080, 1.7200, 1.7080, 1.6760, 1.6360, 1.6020, 1.5960, 1.6420, 1.6380, 1.5980, 1.5700, 1.5640]),
             fem=([0, 18, 34, 48, 60, 72, 80, 88, 97, 106, 118, 140, 180], [1.6950, 1.6935, 1.6880, 1.6720, 1.6440, 1.6160, 1.6000, 1.6020, 1.6340, 1.6380, 1.5960, 1.5660, 1.5600]))[kind]
    return y - np.interp(th, *T) + .0016 * vnoise(P[:, 0] * 190, y * 70, z * 190, 5)
def beardmask(P):
    x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; top = np.interp(x, [0, .024, .030, .045, .060, .072], [1.524, 1.531, 1.552, 1.562, 1.580, 1.600]); low = np.interp(x, [0, .03, .06, .08], [1.492, 1.492, 1.505, 1.53]); m = np.minimum(top - y, y - low); m = np.minimum(m, -.004 - z + .012 * (x > .055)); chin = np.minimum(np.minimum(.017 - x, 1.5325 - y), y - 1.495); m = np.maximum(m, chin)
    must = np.minimum(np.minimum(y - np.interp(x, UPX, UPY) - .0006, 1.5665 - .16 * x - y), .0270 - x); side = np.minimum(np.minimum(x - .0215, .031 - x), np.minimum(1.562 - y, y - 1.520)); return np.maximum(m, side), must
def paint_skin(R3, N3, kind='man'):
    """rgb factor (1 = the person's own colour), stubble mask, height detail in metres, gloss."""
    P = R3; x, y, z = P.T; ax = np.abs(x); n = len(P); c = np.ones((n, 3)); h = np.zeros(n); fem, old = kind == 'fem', kind == 'old'; fr = z < -.045
    def mul(rgb, w): c[:] = c * (1 + (np.array(rgb) - 1) * np.clip(w, 0, 1)[:, None])
    bl = lambda q, r: np.exp(-((ax - q[0]) ** 2 + (y - q[1]) ** 2 + (z - q[2]) ** 2) / (r * r))
    c *= (1 + .055 * fbm(x * 34, y * 34, z * 34, 3) + .05 * fbm(x * 260, y * 260, z * 260, 5, 3))[:, None] # blotches, mottling
    mul((1.13, .93, .89), .75 * bl((.043, 1.585, -.080), .022)); mul((1.16, .90, .86), .7 * bl((0, 1.578, -.128), .013)); mul((1.12, .92, .90), .8 * (ax > .066) * (y > 1.57) * (y < 1.65)); mul((1.05, 1.03, .99), .8 * bl((0, 1.672, -.100), .035)) # cheeks, nose, ears, forehead
    mul((.80, .73, .74), .62 * bl((.030, 1.6060, -.098), .0125)); mul((.83, .76, .75), .55 * bl((.030, 1.6270, -.098), .0130)); mul((.90, .86, .84), .5 * sst(1.525, 1.485, y)); mul((.88, .84, .84), .5 * bl((0, 1.527, -.108), .010))
    # brows
    u = (ax - .0095) / .0430; by = 1.6368 + .0072 * np.sin(np.clip(u, 0, 1) * 2.25) - .0040 * np.clip(u, 0, 1) ** 2 + (.0012 if fem else 0); th = np.interp(u, [0, .15, .5, .8, 1], [.0034, .0043, .0039, .0024, .0010]) * (.66 if fem else 1.05); st = vnoise((ax + (y - by) * 1.1) * 1500, y * 300, z * 100, 12); br = sst(1.25, .45, np.abs(y - by) / th + .55 * st) * sst(-.05, .10, u) * sst(1.05, .85, u) * fr
    mul((.17, .15, .15) if not old else (.62, .62, .66), br * (.92 if not fem else .88)); h += br * .0003 * (st > 0)
    # lips
    up, lo = np.interp(ax, UPX, UPY), np.interp(ax, LOX, LOY); e = np.minimum(up - y, y - lo) + .0004 * vnoise(x * 900, y * 900, 0 * x, 3); lp = sst(-.0004, .0011, e) * sst(.0236, .0205, ax) * (z < -.085); ln = vnoise(x * 1500, y * 150, 0 * x, 2)
    col = (1.00, .62, .60) if fem else (.92, .66, .64) if not old else (.90, .70, .70); mul(col, lp * .85); mul((.88, .84, .86), lp * (y > 1.5455) * .8); mul((.38, .28, .28), sst(.0014, .0003, np.abs(y - 1.5452 + .5 * ax ** 2)) * sst(.0236, .021, ax) * (z < -.085)); h += -lp * .00016 * np.clip(ln, 0, 1)
    # lids: lash line, crease
    ue, le = np.interp(ax, EUX, EUY), np.interp(ax, ELX, ELY); ins = (ax > .0190) & (ax < .0440) & (z < -.07); mul((.12, .10, .10), sst(.0017, .0005, np.abs(y - ue - .0003)) * ins * .95); mul((.50, .40, .40), sst(.0011, .0002, np.abs(y - le)) * ins * .7); cr = sst(.0011, .0002, np.abs(y - ue - .0044)) * sst(.0195, .0225, ax) * sst(.0450, .0410, ax) * (z < -.07); mul((.72, .64, .64), cr * .8); h -= cr * .0004
    mul((.45, .30, .28), sst(.0050, .0026, np.hypot(ax - .0075, (y - 1.5695) * 1.2)) * (N3[:, 1] < -.35) * (z < -.09)) # nostrils
    if old:
        w = sst(.35, .75, 1 - np.abs(np.sin((y + .004 * np.sin(x * 60)) * 700))) * sst(1.652, 1.662, y) * sst(.050, .030, ax) * (z < -.06); h -= w * .0006; mul((.86, .80, .78), w * .5); cf = sst(.4, .8, 1 - np.abs(np.sin(np.arctan2(y - 1.616, ax - .036) * 9))) * bl((.050, 1.616, -.080), .010); h -= cf * .0004; mul((.86, .80, .78), cf * .5); c *= (1 - .10 * sst(.2, .6, fbm(x * 90, y * 90, z * 90, 9)))[:, None]
    # pores and fine relief
    h += (.00007 if fem else .00011) * fbm(x * 900, y * 900, z * 900, 11, 2) * (1 - lp) * (1.5 if old else 1)
    # stubble: where a beard would be
    b, mu = beardmask(P); sp = .5 + .5 * sst(-.3, .35, vnoise(x * 1500, y * 1300, z * 1500, 8)); m = np.zeros(n) if fem else np.maximum(sst(-.010, .008, b), sst(-.002, .002, mu)) * sp
    # scalp under the hair
    hl = hairline(P, 'fem' if fem else 'man'); hd = P[:, 1] > 1.53; k = sst(-.0040, .0075, hl - .012 * fem + .0045 * vnoise(x * 800, y * 160, z * 800, 14)) * hd; k = np.where((ax > .068) & (hl < .02) & (z > -.035) & (z < .03) & (y > 1.57), 0, k); mul((.20, .18, .18) if not old else (.62, .62, .63), k * .92); return c, m, h, lp * .5 + bl((0, 1.62, -.11), .03) * .25
def paint_eye(d):
    """sRGB of an eyeball; d: unit direction from its middle, -z is where it looks."""
    x, y = d[:, 0], d[:, 1]; r = np.degrees(np.arccos(np.clip(-d[:, 2], -1, 1))); a = np.arctan2(y, x); w = np.array((.83, .79, .755)) * (1 - np.array((.05, .17, .20)) * sst(30, 75, r)[:, None]); v = sst(.62, .95, 1 - np.abs(vnoise(a * 5, r * .06, 0 * r, 4))) * sst(35, 70, r); w = w * (1 - np.array((.02, .16, .16)) * v[:, None])
    ir = np.array((.225, .118, .058)) * (.70 + .55 * vnoise(a * 14, r * .10, 0 * r, 5) + .25 * vnoise(a * 40, r * .2, 0 * r, 6))[:, None]; ir = ir * (1 + .9 * sst(12, 24, r) * (y < 0))[:, None] * (1 - .75 * sst(24, 29.5, r))[:, None]; k = sst(30.5, 28., r)[:, None]; c = w * (1 - k) + ir * k; p = sst(12.5, 10.5, r)[:, None]; return c * (1 - p) + .010 * p
