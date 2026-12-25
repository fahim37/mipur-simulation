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
            H = np.zeros((h, w)); H[m] = ((S - P) * N).sum(1); H = ndimage.median_filter(spread(H, m), 5); s = max(3., ch.dens * .014); off = np.abs(H) > .010; H = np.clip(H, -.010, .010); cav = np.clip(1 + (H - ndimage.gaussian_filter(H, s))[m] * 85, .42, 1); off = off[m]; cav[off] = 1; SN = np.where(off[:, None], N, SN)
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

