"""The skeleton (same numbers as src/actors/anim.js) and smooth skin weights computed from bind-pose positions."""
import numpy as np
from meshkit import V, sst, norm
SH, EL, WR = V(.172, 1.400, .012), V(.362, 1.168, .020), V(.518, .966, -.016)
AD, HD = norm(EL - SH), norm(WR - EL)
_p = V(-.78, -.60, 0); PALM = norm(_p - HD * (_p @ HD)); RADIAL = np.cross(HD, PALM)
KNUCK = WR + HD * .092; FIN2 = KNUCK + HD * .036 + PALM * .021; THUMB = WR + HD * .028 + RADIAL * .026 + PALM * .008
HIP, KN, AN, TOE = V(.090, .905, .006), V(.094, .495, -.006), V(.096, .086, .024), V(.100, .026, -.100)
BONES = [('hips', -1, V(0, .940, .004)), ('spine', 0, V(0, 1.040, .010)), ('chest', 1, V(0, 1.200, .014)), ('neck', 2, V(0, 1.445, .022)), ('head', 3, V(0, 1.535, .008))]
for s, n in ((1, 'R'), (-1, 'L')):
    b = len(BONES); m = V(s, 1, 1)
    for nm, pr, h in (('clav', 2, V(.028, 1.410, 0)), ('arm', b, SH), ('fore', b + 1, EL), ('twist', b + 2, EL + (WR - EL) * .5), ('hand', b + 3, WR), ('fing', b + 4, KNUCK), ('fin2', b + 5, FIN2), ('thumb', b + 4, THUMB), ('thigh', 0, HIP), ('shin', b + 8, KN), ('foot', b + 9, AN), ('toe', b + 10, TOE)): BONES.append((nm + n, pr, h * m))
BI = {n: i for i, (n, _, _) in enumerate(BONES)}; NB = len(BONES)

def seg(p, a, b): w = b - a; t = np.clip(((p - a) @ w) / (w @ w), 0, 1); return np.linalg.norm(p - a - t[:, None] * w, axis=1)
def weights(p, mode, side=None, rest=None):
    """mode: head, torso, arm (skin or sleeve), hand, legs, skirt, shoe. Returns joints (n,4) and weights (n,4)."""
    n = len(p); W = np.zeros((n, NB)); x, y, z = p.T; right = x > 0 if side is None else np.full(n, side > 0); ax = np.abs(x); m = np.stack([ax, y, z], 1)
    def put(name, w): W[:, BI[name + 'R']] += np.where(right, w, 0); W[:, BI[name + 'L']] += np.where(right, 0, w)
    def trunk(w):
        a, b, c = sst(.950, 1.060, y), sst(1.085, 1.235, y), sst(1.425, 1.485, y); hd = sst(1.500, 1.560, y + np.maximum(-z - .02, 0) * .55); W[:, 0] += w * (1 - a); W[:, 1] += w * a * (1 - b); cl = sst(.030, .125, ax) * sst(1.27, 1.375, y) * .8; W[:, 2] += w * b * (1 - c) * (1 - cl); put('clav', w * b * (1 - c) * cl); W[:, 3] += w * c * (1 - hd); W[:, 4] += w * c * hd
    if mode == 'head': trunk(np.ones(n))
    elif mode in ('torso', 'arm', 'vest'): # vest: hardly follows the arms
        rr = p if rest is None else rest; m0 = np.stack([np.abs(rr[:, 0]), rr[:, 1], rr[:, 2]], 1); q = m0 - SH; t = q @ AD; d = np.minimum(seg(m0, SH, EL), seg(m0, EL, WR + HD * .1)); w = sst(-.050, .055, t) * (1 - sst(.086, .130, d)); w = np.where(ax < .10, 0, w) * (.25 if mode == 'vest' else 1)
        e = sst(-.042, .042, (m - EL) @ norm(AD + HD)) * w; r = (m - WR) @ HD; f = ((m - EL) @ HD) / .2577; tw = sst(.25, .72, f) * e; h = sst(-.016, .020, r) * e; put('arm', w - e); put('fore', e - tw); put('twist', tw - h); put('hand', h)
        low = 1 - w; c = sst(.965, .830, y - ax * .10 + np.maximum(-z, 0) * .15) * low; bw = np.interp(y, [.45, .85], [.105, .040]); k = sst(-1, 1, x / bw); s = sst(.565, .425, y) * .85; trunk(low - c)
        for nm, kk in (('R', k), ('L', 1 - k)): W[:, BI['thigh' + nm]] += c * kk * (1 - s); W[:, BI['shin' + nm]] += c * kk * s
    elif mode == 'hand':
        r = (m - WR) @ HD; a = sst(-.016, .020, r); f = ((m - EL) @ HD) / .2577; tw = sst(.25, .72, f); e = sst(-.042, .042, (m - EL) @ norm(AD + HD)); w0 = sst(-.050, .055, (m - SH) @ AD); put('arm', w0 * (1 - e)); W[:, 2] += (1 - w0) * (1 - e); put('fore', e * (1 - tw)); put('twist', e * tw * (1 - a))
        dt = seg(m, THUMB, THUMB + HD * .045 + RADIAL * .022 + PALM * .012); df = np.minimum(seg(m, KNUCK - RADIAL * .03, KNUCK + RADIAL * .026), seg(m, WR + HD * .04, KNUCK)); rad = (m - WR) @ RADIAL; pn = (m - WR) @ PALM
        th = sst(.004, -.012, dt - df) * sst(.018, .034, rad) * sst(.020, .044, r); fg = sst(.084, .102, r + pn * .45) * (1 - th); f2 = sst(-.009, .009, (m - FIN2) @ norm(HD * .86 + PALM * .5)) * fg; put('hand', a * (1 - th) * (1 - fg)); put('thumb', a * th); put('fing', a * (fg - f2)); put('fin2', a * f2)
    elif mode == 'legs': c = sst(.965, .830, y - ax * .10 + np.maximum(-z, 0) * .15); k = np.where(y < .80, x > 0, sst(-.035, .035, x)); s = sst(.545, .445, y); ft = sst(.120, .078, y); trunk(1 - c); 
    elif mode == 'skirt': c = sst(.960, .760, y) * .94; k = sst(-1, 1, x / np.interp(y, [.45, .85], [.105, .040])); s = sst(.565, .425, y) * .85; ft = 0 * y; trunk(1 - c)
    elif mode == 'shoe': c = np.ones(n); k = right.astype(float); s = np.ones(n); ft = sst(.135, .090, y)
    if mode in ('legs', 'skirt', 'shoe'):
        to = sst(-.086, -.114, z) * (y < .10); 
        for nm, kk in (('R', k), ('L', 1 - k)): W[:, BI['thigh' + nm]] += c * kk * (1 - s); W[:, BI['shin' + nm]] += c * kk * s * (1 - ft); W[:, BI['foot' + nm]] += c * kk * s * ft * (1 - to); W[:, BI['toe' + nm]] += c * kk * s * ft * to
    return top4(W)
def top4(W): ix = np.argsort(-W, axis=1)[:, :4]; w = np.take_along_axis(W, ix, 1); w = np.where(w < .02, 0, w); return ix.astype(np.uint8), w / (w.sum(1, keepdims=True) + 1e-9)
