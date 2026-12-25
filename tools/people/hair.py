"""Hair and beards: a shell that swells out of the scalp and loose strips of strands on top. Built once on the reference head."""
from skin import *
def scalp(kind='man', lo=-.004):
    """Finer piece of the reference head where hair grows, without ears."""
    R = ref(); I = Island('e', 'ear', 1); t = R['t'][~I.has(R['uv'][R['tuv']]).all(1)]; t = t[(R['P'][t][:, :, 1] > 1.545).all(1)]; p, t = compact(R['P'], t); p, t = subdiv(p, t); n = scalp_n(p); hl = hairline(p, kind); return p, t, n, hl
_K = {}
def scalp_n(p):
    """Smooth outward directions of the head (ears and nose left out)."""
    if 'n' not in _K: R = ref(); I = Island('e', 'ear', 1); t = R['t'][~I.has(R['uv'][R['tuv']]).all(1)]; q, t = compact(R['P'], t); m = q[:, 1] > 1.44; _K['n'] = cKDTree(q[m]); n = vnormals(q, t); c = V(0, 1.625, .008); r = norm(q - c); _K['v'] = norm(n * .5 + r * .5)[m]; _K['q'] = q[m]
    d, i = _K['n'].query(p, k=6); w = 1 / (d + .002) ** 2; return norm((_K['v'][i] * w[..., None]).sum(1))
def onto(p):
    """Height above the scalp and the outward direction."""
    if 'n' not in _K: scalp_n(p[:1])
    d, i = _K['n'].query(p, k=4); w = 1 / (d + .001) ** 2; w /= w.sum(1, keepdims=True); n = norm((_K['v'][i] * w[..., None]).sum(1)); q = (_K['q'][i] * w[..., None]).sum(1); return ((p - q) * n).sum(1), n
def flow(p, n, st):
    """The way hair lies on the head, along the surface."""
    x, y, z = p.T; top = sst(1.655, 1.705, y); back = sst(.02, .07, z)
    if st == 'side': k = sst(-.040, -.024, x)[:, None]; T = k * V(.92, 0, .55) + (1 - k) * V(-.8, -.4, .45)
    elif st == 'quiff': T = np.stack([.35 * x / .05 + .25, 0 * x, 0 * x + 1.], 1)
    elif st == 'mess': a = vnoise(x * 28, y * 28, z * 28, 9) * 2.0 + .4; T = np.stack([np.sin(a), 0 * a, np.cos(a) * .8 + .35], 1)
    else: T = np.stack([np.sign(x) * .75, 0 * x - .2, 0 * x + .62], 1) # parted in the middle, combed back
    S = np.stack([0 * x, 0 * x - 1, .55 + 0 * x], 1) if st != 'fem' else np.stack([0 * x, 0 * x - .45, 1. + 0 * x], 1); B = np.stack([-.25 * np.sign(x), 0 * x - 1, 0 * x], 1); d = T * top[:, None] + (S * (1 - back)[:, None] + B * back[:, None]) * (1 - top)[:, None]; return norm(d - n * (d * n).sum(1, keepdims=True))
def thick(p, hl, st):
    x, y, z = p.T; t = sst(1.648, 1.708, y); e = sst(-.001, .010 + .010 * t, hl); cl = 1 - np.abs(vnoise(x * 46 + z * 20, y * 14, z * 26, 20)); fr = sst(.01, -.07, z)
    if st == 'side': T = .0040 + t * (.0115 + .0060 * fr + .0060 * (cl - .5) + .0045 * sst(-.03, .05, x)) - .006 * np.exp(-((x + .032) / .006) ** 2) * t * sst(.06, .0, z)
    elif st == 'quiff': T = .0042 + t * (.0150 + .0140 * fr + .0080 * (cl - .5))
    elif st == 'mess': T = .0065 + t * (.0130 + .0050 * fr + .0110 * (cl - .5)) + .003 * (cl - .5)
    elif st == 'crop': T = .0022 + .0016 * t + .0010 * (cl - .5)
    else: T = .0095 + .0065 * t + .0030 * (cl - .5) + .0035 * sst(.0, .07, z) - .0045 * np.exp(-(x / .0045) ** 2) * sst(.05, .0, z) * t
    return T * e
def azi(p): # chart: seen from above the crown, no seam
    q = p - V(0, 1.632, .006); r = np.linalg.norm(q, axis=1); th = np.arccos(np.clip(q[:, 1] / r, -1, 1)) / np.radians(150); a = np.arctan2(q[:, 0], -q[:, 2]); return np.stack([.5 + .5 * th * np.sin(a), .5 - .5 * th * np.cos(a)], 1)
def shell(st, n, kind='man'):
    """Swollen scalp of about n triangles: positions, triangles, normals, base positions."""
    p, t, nn, hl = scalp(kind); k = (hl[t] > -.0035).all(1); 
    b0, t0 = compact(np.concatenate([p, nn, hl[:, None]], 1), t[k]); bp, bn, h = b0[:, :3], b0[:, 3:6], b0[:, 6]; T = thick(bp, h, st); q = bp + bn * (T + .0006)[:, None]; q = smooth(q, t0, 1); P, t1, A = decimate(q, t0, n, at=np.concatenate([bp, q], 1), sub=True); m = vnormals(q, t0); i = cKDTree(q).query(P)[1]; return dict(p=P, t=t1, n=norm(m[i] * .7 + bn[i] * .3), b=A[:, :3], uv=azi(A[:, :3]))
def cards(st, n, seg=3, kind='man', seed=1, wid=.013, length=1., region=None, cols=6):
    """n strips of strands. uv: x = column + across, y = root 0 to tip 1."""
    rng = np.random.default_rng(seed); p, t, nn, hl = scalp(kind); a = np.linalg.norm(np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]), axis=1); c = p[t].mean(1); hc = hl[t].mean(1); top = sst(1.640, 1.700, c[:, 1]); w = a * (hc > .004) * (.45 + 1.1 * top + .8 * sst(.030, .008, hc) * (c[:, 2] < .02))
    if region is not None: w = w * region(c)
    pick = rng.choice(len(t), n * 14, p=w / w.sum()); u = rng.random((n * 14, 2)); f = u.sum(1) > 1; u[f] = 1 - u[f]; X = p[t[pick, 0]] + (p[t[pick, 1]] - p[t[pick, 0]]) * u[:, :1] + (p[t[pick, 2]] - p[t[pick, 0]]) * u[:, 1:]; keep = [0] # spread them out
    d = np.linalg.norm(X - X[0], axis=1)
    for _ in range(n - 1): i = int(np.argmax(d * rng.uniform(.75, 1, len(X)))); keep.append(i); d = np.minimum(d, np.linalg.norm(X - X[i], axis=1))
    P, N, UV, TT, BB = [], [], [], [], []
    for q0 in X[keep]:
        q = q0[None].copy(); hl0 = hairline(q, kind)[0]; tp = float(sst(1.640, 1.700, q0[1])); fr = float(sst(.0, -.07, q0[2])); L = length * (.020 + .030 * tp + (.012 * fr * tp)) * rng.uniform(.75, 1.25); W = wid * rng.uniform(.75, 1.3); T0 = float(thick(q, np.array([max(hl0, .012)]), st)[0]); col = rng.integers(cols); roll = rng.uniform(-.28, .28); lift = rng.uniform(-.0010, .0028) * (.3 + tp); k0 = len(P) // 1; rows = []; tw = rng.uniform(-.24, .24)
        for s in range(seg + 1):
            h, nn_ = onto(q); q = q - nn_ * h[:, None]; h = h * 0; d = flow(q, nn_, st)[0]; m = nn_[0]; side = norm(np.cross(m, d)); d = norm(d + side * tw); side = norm(np.cross(m, d) + m * roll); v = s / seg; H = T0 * (.45 + .75 * np.sin(min(1, v * 1.25) * np.pi / 2)) * (1 if st != 'crop' else .8) + lift * np.sin(v * np.pi * .8) + .0012; c0 = q[0] + m * (H - h[0]); w2 = W * (.75 + .35 * np.sin(v * np.pi)) * .5
            for e, sg in ((0, -1), (1, 1)): P.append(c0 + side * w2 * sg); N.append(norm(m + side * sg * .55)); UV.append((col + .04 + .92 * e, v)); BB.append(q[0])
            q = (q[0] + d * L / seg)[None]
        i0 = len(P) - 2 * (seg + 1)
        for s in range(seg): a0 = i0 + 2 * s; TT += [[a0, a0 + 2, a0 + 1], [a0 + 1, a0 + 2, a0 + 3]]
    return dict(p=np.array(P), n=np.array(N), t=np.array(TT), uv=np.array(UV), b=np.array(BB))
def beard(n, long=.0085, must=True, full=True):
    """Beard and moustache: the jaw pushed out."""
    R = ref(); p, t = compact(R['P'], R['t'][(R['P'][R['t']][:, :, 1] < 1.62).all(1) & (R['P'][R['t']][:, :, 2] < .02).all(1)]); p, t = subdiv(p, t); b, mu = beardmask(p); m = np.maximum(b if full else -1, mu if must else -1); k = (m[t] > -.0022).all(1); Q, t = compact(np.concatenate([p, vnormals(p, t), m[:, None], mu[:, None]], 1), t[k]); p, nn, m, mu = Q[:, :3], Q[:, 3:6], Q[:, 6], Q[:, 7]
    T = sst(-.001, .010, m) * (.0030 + long * sst(1.545, 1.500, p[:, 1]) + .0012 * vnoise(p[:, 0] * 160, p[:, 1] * 60, p[:, 2] * 160, 3)); T = np.where(mu > m - 1e-6, sst(-.001, .003, mu) * .0034, T); q = p + nn * (T + .0005)[:, None]; P, t1, A = decimate(q, t, n, at=p.copy(), sub=True); i = cKDTree(q).query(P)[1]; return dict(p=P, t=t1, n=vnormals(q, t)[i], b=A, uv=beard_uv(A))
def beard_uv(p): a = np.arctan2(p[:, 0], -(p[:, 2] + .035)); return np.stack([.5 + a / 3.4 * .5, (1.62 - p[:, 1]) / .15], 1)

# ---------------------------------------------------------------- painting
def strands(u, v, seed=1, tips=True):
    """One strip of hair: brightness and cover. u across 0..1, v root to tip."""
    a = vnoise(u * 34, v * 1.6, 0 * u + seed, seed) * .5 + vnoise(u * 78, v * 2.5, 0 * u + seed, seed + 3) * .5; L = .62 + .42 * vnoise(u * 11, 0 * u, 0 * u + seed * 3.1, seed + 9) * .8 + .16 * vnoise(u * 46, 0 * u, 0 * u, seed + 5); edge = sst(0, .13 + .10 * v, np.minimum(u, 1 - u) + .06 * vnoise(u * 40, v * 6, 0 * u, seed + 7)); cov = edge * sst(.05, -.02, v - L * 1.0) if tips else edge; cov = cov * np.where(a < -.42 + .5 * (1 - v), 0 if 0 else .75, 1); return np.clip(1 + .75 * a, .3, 1.9), cov
def paint_strip(w, h, cols=6):
    y, x = np.mgrid[0:h, 0:w]; u = (x + .5) / w * cols; c = np.floor(u).astype(int); u = u - c; v = (y + .5) / h; br, al = np.zeros((h, w)), np.zeros((h, w))
    for k in range(cols): m = c == k; br[m], al[m] = strands((u[m] - .04) / .92, v[m], k + 1)
    return br, al
def paint_shell(p, st, kind):
    """Shell: brightness, cover at the hairline, relief."""
    n = scalp_n(p); d = flow(p, n, st if st != 'crop' else 'side'); s = np.cross(n, d); q = p + 0.; u = (q * s).sum(1); 
    w = p @ V(.7, .3, .6); a = .6 * vnoise(u * 900, (p * d).sum(1) * 40, 0 * u, 2) + .4 * vnoise(u * 330 + 3, (p * d).sum(1) * 16, 0 * u, 3); hl = hairline(p, kind); al = sst(-.0008, .0022, hl - .0012 + .0055 * a * sst(.012, .0, hl)); return np.clip(1 + .8 * a, .3, 1.9), al, a
