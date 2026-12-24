"""Texture atlas, charts and painting. A chart maps a part's rest position to metres; the atlas turns metres into texels.
Texture A: rgb multiplies the person's own colour (0.5 = as is); where alpha is 1 the rgb is an absolute sRGB colour. N planes: nx, ny (surface slope along u and v), occlusion, second colour."""
from meshkit import *
from body import *

NSCALE = 1.15 # slope that fills the 8 bit range, see detailN() in crowd.js
class Atlas:
    def __init__(s, W, H, dens): s.W, s.H, s.dens = W, H, dens; s.A = np.full((H, W, 4), .5, f32); s.A[..., 3] = 0; s.N = np.zeros((H, W, 2), f32); s.O = np.ones((H, W), f32); s.M = np.zeros((H, W), f32); s.used = np.zeros((H, W), bool); s.rect = {}; s.want = []
    def plan(s, items):
        """items: (name, width px, height px). Shelf packing, tallest first."""
        x = y = h = 0
        for n, w, hh in sorted(items, key=lambda q: (-q[2], -q[1])):
            if x + w > s.W: x = 0; y += h; h = 0
            if y + hh > s.H: raise SystemExit(f'atlas full at {n}: {y + hh} > {s.H}')
            s.rect[n] = (x, y, w, hh); x += w; h = max(h, hh)
        return y + h
class Chart:
    """fn(p, n) -> u, v in metres (origin top left of the chart). period: length of u after which it repeats (closed tubes)."""
    def __init__(s, name, w, h, dens, fn, period=None, pad=.0): s.name, s.w, s.h, s.dens, s.fn, s.period, s.pad = name, w, h, dens, fn, period, pad
    def px(s): return int(np.ceil((s.w + 2 * s.pad) * s.dens)) + 4, int(np.ceil(s.h * s.dens)) + 4
def assign(p, n, t, charts, pick):
    """Split vertices along chart borders and wrap-around seams. pick(p, n) -> chart index per vertex. Returns vertex map, triangles, chart id per vertex, uv in metres."""
    reg = pick(p, n) if pick else np.zeros(len(p), int); r = reg[t]; tr = np.where(r[:, 0] == r[:, 1], r[:, 0], np.where(r[:, 0] == r[:, 2], r[:, 0], r[:, 1])); UV = np.zeros((len(t), 3, 2))
    for c in range(len(charts)):
        m = tr == c
        if not m.any(): continue
        q = t[m]; u, v = charts[c].fn(p[q.ravel()], n[q.ravel()]); u = u.reshape(-1, 3); v = v.reshape(-1, 3)
        if charts[c].period: L = charts[c].period; u = np.where(u.max(1, keepdims=True) - u > L / 2, u + L, u)
        UV[m] = np.stack([u, v], 2)
    k = np.concatenate([t.reshape(-1, 1), np.repeat(tr, 3)[:, None], np.round(UV.reshape(-1, 2) * 1e6).astype(np.int64)], 1); u, i, inv = np.unique(k, axis=0, return_index=True, return_inverse=True); return u[:, 0], inv.reshape(-1, 3), u[:, 1], UV.reshape(-1, 2)[i]
def to_px(at, charts, reg, uv):
    o = np.zeros_like(uv)
    for c, ch in enumerate(charts): m = reg == c; x, y, w, h = at.rect[ch.name]; o[m] = np.stack([x + 2 + (uv[m, 0] + ch.pad) * ch.dens, y + 2 + uv[m, 1] * ch.dens], 1)
    return o
def grid_tex(at, ch, q):
    """Texel positions of one chart of a laid out mesh: (triangle ids, barycentrics, triangles, uv in the chart's rectangle)."""
    c, C = ch; x, y, w, h = at.rect[C.name]; t = q['t'][q['reg'][q['t'][:, 0]] == c]; uv = q['px'] - [x, y]; ID, BC = raster(uv, t, w, h); return ID, BC, t, uv, w, h
def bake(at, charts, low, surface=None, paint=None, hi=None):
    """surface(P, N, R) -> exact position and normal per texel, or hi: a finer mesh laid out in the same charts."""
    for c, ch in enumerate(charts):
        ID, BC, t, uv, w, h = grid_tex(at, (c, ch), low); m = ID >= 0
        if not m.any(): continue
        P = lerp_at(ID, BC, t, low['p'])[m]; N = norm(lerp_at(ID, BC, t, low['n'])[m]); R = lerp_at(ID, BC, t, low['r'])[m]; gu, gv = uvgrad(low['p'], uv, t); gu, gv = gu[ID[m]], gv[ID[m]]; gu = norm(gu - N * (gu * N).sum(1, keepdims=True)); gv = norm(gv - N * (gv * N).sum(1, keepdims=True)); cav = None
        if hi is None: S, SN = surface(P, N, R)
        else:
            I2, B2, t2, _, _, _ = grid_tex(at, (c, ch), hi); m2 = I2 >= 0; A = spread(lerp_at(I2, B2, t2, np.concatenate([hi['p'], hi['n'], hi['r']], 1)), m2)[m]; S, SN, R = A[:, :3], norm(A[:, 3:6]), A[:, 6:]; far = np.linalg.norm(S - P, axis=1) > .05; S[far] = P[far]; SN[far] = N[far]
            H = np.zeros((h, w)); H[m] = ((S - P) * N).sum(1); H = spread(H, m); s = max(3., ch.dens * .014); cav = np.clip(1 + (H - ndimage.gaussian_filter(H, s))[m] * 85, .30, 1)
        d = np.maximum((SN * N).sum(1), .35); sl = np.stack([(SN * gu).sum(1) / d, (SN * gv).sum(1) / d], 1); img = np.zeros((h, w, 2), f32); img[m] = np.clip(sl / NSCALE, -1, 1); put(at, 'N', ch.name, img, m); o = paint(ch.name, S, SN, R) if paint else {}
        if cav is not None: o['O'] = o.get('O', 1) * cav; o['A'] = o['A'].copy(); f = np.where(o['A'][:, 3] > .5, 1, .62 + .38 * cav); o['A'][:, :3] *= f[:, None]
        for k in ('A', 'O', 'M'):
            if k in o: i = np.zeros((h, w) + o[k].shape[1:], f32); i[m] = o[k]; put(at, k, ch.name, i, m)
def put(at, k, name, img, m): x, y, w, h = at.rect[name]; getattr(at, k)[y:y + h, x:x + w] = spread(img, m)
def on_field(fn, e=.0005, it=3):
    """Texels slide onto the exact surface of a field."""
    def g(p): return np.stack([fn(pts(p + d)) - fn(pts(p - d)) for d in np.eye(3) * e], 1).astype(np.float64)
    def s(P, N, R):
        p = P.astype(np.float64)
        for _ in range(it): d = fn(pts(p)); n = norm(g(p)); p = p - n * np.clip(d, -.003, .003)[:, None]
        return p, norm(g(p))
    return s

# ---------------------------------------------------------------- charts for body parts
def ch_head(name, wpx, hpx):
    def fn(p, n): th = np.arctan2(p[:, 0], -(p[:, 2] - .010)) / np.pi; a = np.abs(th); u = .5 + .5 * np.sign(th) * (1.45 * a - .45 * a * a); v = p[:, 1] + .5 * np.maximum(-p[:, 2] - .0880, 0) * sst(1.562, 1.574, p[:, 1]); return u, (1.745 - v) / .345
    c = Chart(name, 1., 1., 1., fn, period=1.); c.px = lambda: (int(wpx * 1.10), hpx + 4); c.size = (wpx, hpx); return c
def px_head(at, ch, uv): x, y, w, h = at.rect[ch.name]; W, H = ch.size; return np.stack([x + W * .05 + uv[:, 0] * W, y + 2 + uv[:, 1] * H], 1)

def face_imp(p):
    """Where a head needs its triangles: eyes, nose, mouth, ears."""
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; g = lambda q, r: np.exp(-((x - q[0]) ** 2 + (y - q[1]) ** 2 + (z - q[2]) ** 2) / r ** 2); return .35 + 5 * sst(-.03, -.07, z) + 60 * g((.0315, 1.6215, -.084), .017) + 40 * g((.006, 1.586, -.102), .016) + 40 * g((.008, 1.561, -.095), .020) + 5 * g((.078, 1.612, .012), .028)
def lin2(c): return np.asarray(c, float)
def paint_face(F, body, hair=True, beard=0., grey=0.):
    """Skin of head and neck, painted from bind-space positions."""
    def f(name, p, n, R):
        P = pts(p); M = mir(P); x, y, z = M; one = np.ones(len(p)); c = np.ones((len(p), 3)); a = np.zeros(len(p))
        def mul(rgb, w): c[:] = c * (1 + (np.array(rgb) - 1) * np.clip(w, 0, 1)[:, None])
        bl = lambda q, r, s: np.exp(-((x - q[0]) ** 2 + (y - q[1]) ** 2 + (z - q[2]) ** 2) / (r * r) * s)
        c *= 1 + .07 * fbm(P[0] * 38, y * 38, z * 38, 3)[:, None] + .05 * vnoise(P[0] * 900, y * 900, z * 900, 5)[:, None]
        mul((1.12, .93, .90), .8 * (bl((.040, 1.590, -.070), .020, 1.) + bl((0, 1.590, -.110), .013, 1.) + bl((.080, 1.612, .012), .022, 1.))); mul((1.10, 1.08, 1.05), bl((0, 1.672, -.090), .030, 1.) * .6); mul((.80, .74, .76), .75 * bl((.0315, 1.6090, -.0800), .0125, 1.)); mul((.84, .78, .79), .8 * bl((.0315, 1.6300, -.0800), .0130, 1.)); mul((.86, .82, .80), sst(1.520, 1.480, y) * .5)
        if F.old: mul((.80, .76, .74), .35 * F.old * sst(.1, .55, fbm(x * 22, y * 130, z * 22, 9)) * (y > 1.65))
        # stubble
        T, m = f_beard(P, F, 0 * x); sp = .55 + .45 * sst(-.2, .5, vnoise(P[0] * 900, y * 700, z * 900, 8)); mul((.50, .52, .57), F.stub * sst(-.006, .010, m) * sp * .8)
        # lips and mouth
        lp = sst(.0026, .0002, np.minimum(lip_up(M, F.lips), lip_lo(P, F.lips))) * sst(.0245, .0205, x)
        c[:] = c * (1 - lp[:, None]) + lp[:, None] * np.array((1.02, .72, .74) if not F.fem else (1.10, .55, .56)) * (.92 + .10 * vnoise(P[0] * 1100, y * 120, z * 120, 2))[:, None]; mul((.80, .78, .80), lp * (y > 1.5607) * .7); mul((.26, .20, .20), sst(.0013, .0003, np.abs(y - 1.5607 + .0006 * (x / .02) ** 2)) * sst(.0235, .0190, x) * (z < -.075)); mul((.25, .20, .20), sst(.0010, -.0010, ell(M, (.0060 * F.nose, 1.5797, -.1015), (.0034, .0034, .0050), rot('y', 18))))
        # brows: short hairs that lean outwards
        u = (x - .0105) / .0400; by = 1.6410 + .0062 * np.sin(np.clip(u, 0, 1) * 2.1) - .0030 * u; th = (.0046 - .0026 * np.clip(u, 0, 1)) * F.brow * (.62 if F.fem else 1); st = vnoise((x + y * .9) * 1300, y * 260, z * 130, 12); br = sst(1.15, .35, np.abs(y - by) / th + .55 * st) * sst(-.04, .08, u) * sst(1.02, .84, u) * (z < -.045); mul((.10, .09, .09) if grey < .5 else (1.7, 1.9, 2.1), br * .95)
        # scalp hair under the mesh, fading out at the hairline
        if hair: hl = hairline(P, F); k = sst(-.0045, .0065, hl + .0030 * vnoise(P[0] * 700, y * 200, z * 700, 14)); mul((.14, .13, .13) if grey < .5 else (.85, .9, .95), k)
        # eyes
        A, B = lids(x, F); r = np.sqrt((x - EYE[0]) ** 2 + (y - EYE[1]) ** 2 + (z - EYE[2]) ** 2); on = (np.abs(x - EYE[0]) < .0152) & (r < ER + .00035) & (y < A + .0003) & (y > B - .0003) & (z < -.075); mul((.16, .12, .12), sst(.0013, .0002, np.abs(y - A)) * (np.abs(x - EYE[0]) < .0148) * (z < -.070)); mul((.55, .46, .45), sst(.0010, .0001, np.abs(y - B)) * (np.abs(x - EYE[0]) < .0140) * (z < -.070))
        e = eye_colour(P[0] - np.sign(P[0]) * EYE[0], y - EYE[1], A - y); c[on] = e[on]; a[on] = 1
        ao = ao_fields([body], p, n, (.002, .005, .010, .020), 1.15); c[~on] *= (.35 + .65 * ao[~on])[:, None]; o = np.clip(c * .5, 0, 1); o[on] = c[on]; return dict(A=np.concatenate([o, a[:, None]], 1).astype(f32), O=ao.astype(f32), M=np.zeros(len(p), f32))
    return f
def eye_colour(dx, dy, gap):
    """sRGB of the eyeball around the pupil; gap: distance to the upper lid, which shades it."""
    r = np.hypot(dx, dy); w = np.array((.80, .76, .72)) * (1 - .32 * sst(.006, .0135, np.abs(dx)))[:, None]; w = w * (1 - np.array((.02, .14, .16)) * sst(.007, .014, np.abs(dx))[:, None]); an = np.arctan2(dy, dx); ir = np.array((.250, .140, .075)) * (.75 + .45 * vnoise(an * 9, r * 300, 0 * r, 5))[:, None] * (1 - .65 * sst(.0048, .0061, r))[:, None]; ir = ir * (1 + .9 * sst(.002, .0045, r) * (dy < 0))[:, None]; k = sst(.0063, .0058, r)[:, None]; c = w * (1 - k) + ir * k; c = c * (1 - sst(.0025, .0021, r))[:, None] + .012 * sst(.0025, .0021, r)[:, None]; c = c * (.45 + .55 * sst(0, .0032, gap))[:, None]; hi = np.exp(-(((dx - .0018) / .0011) ** 2 + ((dy - .0022) / .0011) ** 2)); return c + hi[:, None] * .55
