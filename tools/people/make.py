"""Joins skin, hair, clothes and shoes into finished people with three levels of detail, paints their atlases and writes the game files.
python make.py <cache dir> crowd|hero|pack [output folder]      Clothes come from 'build.py <cache> sims'."""
import sys; STAGE = sys.argv[2] if len(sys.argv) > 2 else 'pack'; OUTDIR = sys.argv[3] if len(sys.argv) > 3 and sys.argv[3][0] != '-' else None; sys.argv = sys.argv[:2]
from build import *
from bake import *
from paint import cloth
from shoes import *
from hair import *
from garments import UL, FL
HERE = os.path.dirname(os.path.abspath(__file__)); OUT_M, OUT_T = (OUTDIR, OUTDIR) if OUTDIR else (HERE + '/../../assets/models', HERE + '/../../assets/textures')
import hashlib, hair, meshkit
def decimate(p, t, target, **k):
    """Thinning takes most of the time: results are kept in the cache folder."""
    h = hashlib.md5(np.asarray(p, float).tobytes() + np.asarray(t, np.int64).tobytes() + str(target).encode())
    for n in sorted(k): h.update(n.encode()); h.update(np.asarray(k[n]).astype(float).tobytes() if k[n] is not None else b'-')
    f = f'{CACHE}/dec/{h.hexdigest()}.npz'
    if os.path.exists(f): z = np.load(f); return z['p'], z['t'], z['a']
    os.makedirs(CACHE + '/dec', exist_ok=True); r = meshkit.decimate(p, t, target, **k); np.savez(f, p=r[0], t=r[1], a=r[2]); return r
hair.decimate = decimate
slvL = lambda s: s * UL if s <= 1 else UL + (s - 1) * UL
SLOT = dict(skin=0, hair=1, top=2, bot=3, scarf=4, shoe=5, alt=6, white=7); KIND = dict(skin=0, hair=1, cloth=2, leather=3, eye=4, metal=5, glass=6, plain=7)
def field_mesh(fn, lo, hi, h, keep=None):
    G = Grid(lo, hi, h); A = G.eval(fn); p, t = nets(A, G); p = p - grad(A, G, p) * sample(A, G, p)[:, None]
    if keep is not None: p, t = cut(p, t, keep)
    return p, t, (A, G)
# ---------------------------------------------------------------- faces: every row of the table is one person's head
def modset(seed, fem=False):
    """A random but plausible face."""
    r = np.random.default_rng(seed); g = lambda k, m=0.: float(np.clip(r.normal(0, k), -1.7 * k, 1.7 * k)) + m; pm = lambda a, b, v: (a, v) if v > 0 else (b, -v)
    M = {'nose/nose-scale-horiz': g(.24, .04), 'nose/nose-hump': g(.28, .16), 'nose/nose-scale-vert': g(.24, .05), 'nose/nose-scale-depth': g(.20, .10), 'nose/nose-greek': g(.22, .18), 'nose/nose-volume': g(.18), 'nose/nose-nostrils-width': g(.26, .06), 'nose/nose-point': g(.24), 'nose/nose-curve': g(.20, .05), 'mouth/mouth-scale-horiz': g(.24, -.05), 'mouth/mouth-upperlip-volume': g(.26, .12), 'mouth/mouth-lowerlip-volume': g(.26, .16), 'mouth/mouth-trans': g(.18), 'mouth/mouth-angles': g(.10, .14),
        'eyes/l-eye-scale': g(.16, .16 if fem else .02), 'eyes/l-eye-corner2': g(.18, -.04), 'eyes/l-eye-height2': g(.14), 'eyes/l-eye-bag': g(.22), 'eyes/l-eye-push1': g(.15, -.12), 'cheek/l-cheek-bones': g(.26, .10), 'cheek/l-cheek-volume': g(.30, -.08), 'cheek/l-cheek-inner': g(.22), 'chin/chin-width': g(.30, -.15 if fem else 0), 'chin/chin-height': g(.22, .05), 'chin/chin-prominent': g(.24, .06), 'chin/chin-bones': g(.26), 'forehead/forehead-scale-vert': g(.18, -.14), 'forehead/forehead-temple': g(.22), 'head/head-scale-horiz': g(.20, -.08), 'head/head-scale-vert': g(.18, .06), 'head/head-scale-depth': g(.18), 'ears/l-ear-scale': g(.22), 'ears/l-ear-wing': g(.24), 'neck/neck-scale-horiz': g(.2)}
    for k, v in (pm('eyes/l-eye-trans-out', 'eyes/l-eye-trans-in', g(.16)), pm('eyebrows/eyebrows-trans-up', 'eyebrows/eyebrows-trans-down', g(.22, -.22)), pm('eyebrows/eyebrows-angle-up', 'eyebrows/eyebrows-angle-down', g(.20, -.05))): M[k] = v
    sh = ['head/head-oval', 'head/head-oval', 'head/head-round', 'head/head-square', 'head/head-rectangular', 'head/head-diamond', 'head/head-invertedtriangular', 'head/head-triangular']; M[sh[r.integers(len(sh))]] = float(r.uniform(.15, .55)); return M, r
def facespec(i, kind):
    M, r = modset(i * 7 + dict(man=100, old=2000, fem=5000)[kind], kind == 'fem'); w = r.dirichlet([1.5, 1.3, 6.5]); return dict(male=0. if kind == 'fem' else 1., old=float(r.uniform(.70, .95)) if kind == 'old' else float(r.beta(1.2, 3) * .55), muscle=float(r.uniform(.3, .7)), weight=float(np.clip(r.normal(.5, .16), .15, .85)), race=tuple(w), mods=M)
NFACE = dict(man=12, old=5, fem=10); ROW = dict(man=0, old=12, fem=17)
F_HERO = dict(muscle=.60, weight=.44, race=(.10, .10, .80), mods={'nose/nose-hump': .22, 'nose/nose-greek': .25, 'nose/nose-scale-horiz': .02, 'mouth/mouth-scale-horiz': -.10, 'mouth/mouth-lowerlip-volume': .22, 'mouth/mouth-upperlip-volume': .18, 'mouth/mouth-angles': .16, 'eyes/l-eye-scale': .10, 'eyes/l-eye-push1': -.15, 'eyebrows/eyebrows-trans-down': .38, 'cheek/l-cheek-bones': .25, 'cheek/l-cheek-volume': -.20, 'chin/chin-width': .10, 'chin/chin-prominent': .22, 'chin/chin-bones': .20, 'head/head-oval': .30, 'head/head-scale-horiz': -.10, 'forehead/forehead-scale-vert': -.18})
def headshape(spec, fem=False): # all heads of one sex sit on the same neck base
    k = 'fem' if fem else 'man'; P = fit(mh.shape(**spec), dx=DX(k)); return P
_m = {}
def mean(kind):
    if kind not in _m: B = body('fem' if kind == 'fem' else 'man' if kind != 'hero' else 'hero'); P = headshape(F_HERO if kind == 'hero' else dict(F_, muscle=.42, weight=.46) if kind == 'fem' else dict(MEN, old=.8) if kind == 'old' else MEN, kind == 'fem'); f = sst(1.440, 1.500, P[:, 1])[:, None]; Q = B.raw.copy(); Q = Q * (1 - f) + P * f; _m[kind] = Q
    return _m[kind]
def face_rows():
    """Offsets of every face from the mean head of its sex, and of its normals."""
    out = []
    for kind in ('man', 'old', 'fem'):
        for i in range(NFACE[kind]): P = headshape(facespec(i, kind), kind == 'fem'); M = mean(kind); f = sst(1.445, 1.505, M[:, 1])[:, None]; Q = M + (P - M) * f; out.append((Q - M, vnormals(Q[:mh.NBODY], skin_tris())))
    return out
_iw = {}
def interp_ids(b): # base positions on the reference head -> vertices and weights that carry them along
    R = ref(); 
    if 't' not in _iw: he = np.flatnonzero((R['P'][:, 1] > 1.47) & ~mouth_in()[:mh.NBODY]); _iw['i'] = he; _iw['t'] = cKDTree(R['P'][he])
    d, i = _iw['t'].query(b, k=4); w = 1 / (d + .0008) ** 2; return _iw['i'][i], w / w.sum(1, keepdims=True)
def carry(p, b, D): i, w = interp_ids(b); return p + (D[i] * w[..., None]).sum(1)

GAR = dict( # name: chart radius of the body tube, top, hem, sleeve in upper arms or None, painter, painter options, skin weights, colour slot
    shirt=(.165, 1.50, .81, .78, 'shirt', dict(nfront=.22, neck=.066), 'torso', 'top'), tee=(.160, 1.50, .85, .62, 'tee', dict(nfront=.08, neck=.070), 'torso', 'top'), fshirt=(.160, 1.50, .95, 1.84, 'fshirt', dict(neck=.066), 'torso', 'top'), panjabi=(.175, 1.50, .42, 1.84, 'panjabi', dict(neck=.064), 'torso', 'top'), vest=(.158, 1.50, .85, .12, 'vest', dict(nfront=.30, neck=.082), 'vest', 'top'),
    trouser=(.085, 1.02, .02, None, 'trouser', {}, 'legs', 'bot'), pyjama=(.092, 1.02, .02, None, 'pyjama', {}, 'legs', 'bot'), salwar=(.095, 1.02, .04, None, 'salwar', {}, 'legs', 'bot'), fjeans=(.080, 1.02, .04, None, 'jeans', {}, 'legs', 'bot'), jeans=(.083, 1.02, .02, None, 'jeans', {}, 'legs', 'bot'), lungi=(.190, 1.02, .13, None, 'lungi', {}, 'skirt', 'bot'), sari=(.200, 1.02, .0, None, 'sari', {}, 'skirt', 'bot'),
    kameez=(.160, 1.50, .50, 1.45, 'kameez', dict(neck=.070, nfront=.20), 'torso', 'top'), kurti=(.155, 1.50, .60, 1.50, 'kurti', dict(neck=.072, nfront=.25), 'torso', 'top'), blouse=(.145, 1.50, 1.09, .55, 'blouse', dict(neck=.078, nfront=.20), 'torso', 'alt'), gown=(.200, 1.50, .0, 1.88, 'gown', dict(neck=.060), 'torso', 'top'),
    orna=(.170, 1.52, .74, None, 'edge', {}, 'torso', 'scarf'), pallu=(.180, 1.56, .60, None, 'edge', {}, 'torso', 'top'), gamcha=(.110, 1.52, 1.0, None, 'edge', {}, 'torso', 'scarf'), hijab=(.110, 1.80, 1.10, None, 'edge', {}, 'head', 'scarf'),
    h_tee=(.160, 1.50, .85, .62, 'tee', dict(nfront=.10, neck=.070, art=1), 'torso', 'top'), h_shirt=(.165, 1.50, .79, 1.10, 'shirt', dict(nfront=.35, neck=.066), 'torso', 'top'), h_panjabi=(.180, 1.50, .46, 1.84, 'panjabi', dict(neck=.064), 'torso', 'top'), h_hoodie=(.170, 1.50, .85, 1.88, 'hoodie', dict(neck=.070), 'torso', 'top'), h_jeans=(.083, 1.02, .02, None, 'jeans', {}, 'legs', 'bot'), h_trouser=(.088, 1.02, .02, None, 'trouser', {}, 'legs', 'bot'), h_pyjama=(.092, 1.02, .02, None, 'pyjama', {}, 'legs', 'bot'), h_gamcha=(.110, 1.52, 1.0, None, 'edge', {}, 'torso', 'scarf'))
HEM = dict(shirt=.843, jeans=.075, tee=.875, fshirt=.965, panjabi=.46, vest=.875, trouser=.045, pyjama=.055, salwar=.070, fjeans=.070, lungi=.17, sari=.045, kameez=.54, kurti=.64, blouse=1.115, gown=.090, h_tee=.875, h_shirt=.850, h_panjabi=.50, h_hoodie=.872, h_jeans=.078, h_trouser=.040, h_pyjama=.050)
def charts_of(g, dens):
    R, y1, y0, sl, kind, opt, mode, slot = GAR[g]; half = g not in ('h_tee', 'h_shirt', 'h_panjabi', 'h_hoodie', 'pallu')
    if mode == 'legs': return [ch_leg(g, dens, R, y0, y1)], None
    if mode in ('torso', 'vest') and g not in ('orna', 'pallu', 'gamcha', 'h_gamcha'): c = [ch_flat(g, dens, R, y0, y1, half, 0), ch_flat(g + '_b', dens, R, y0, y1, half, 1)]; pk = lambda p, n: (p[:, 2] > SEAM).astype(int)
    elif g == 'orna': c = [Chart(g, .44, 2.34, dens * .55, lambda p, n: (np.clip(p[:, 0], 0, .44), np.clip(p[:, 1], 0, 2.34)), None, .004)]; pk = None
    elif 'gamcha' in g: c = [Chart(g + e, .15, .66, dens, lambda p, n: (np.clip(p[:, 0] + .015, 0, .15), np.clip(1.53 - p[:, 1], 0, .66)), None, .004) for e in ('', '_u')]; pk = lambda p, n: (p[:, 2] > .5).astype(int)
    else: c = [ch_tube(g, dens, R, y0, y1, half=half)]; pk = None
    if sl: c.append(ch_sleeve(g + '_s', dens, .062 if sl > 1 else .068, slvL(sl) + .05)); k = len(c) - 1; return c, lambda p, n: np.where(on_arm(p), k, pk(p, n) if pk else 0)
    return c, pk
SEAM = -.004
def ch_flat(name, dens, R, y0, y1, half, back):
    """Front or back of a top: measured across from the middle and round to the side seam, so that stripes run straight down."""
    W = R * 1.62
    def fn(p, n): ax, z = np.abs(p[:, 0]), p[:, 2]; s = ax + .72 * np.maximum((.095 - z) if back else (z + .105), 0) * sst(.06, .16, ax); s = np.minimum(s, W); return (s if half else W + np.sign(p[:, 0]) * s), np.clip(y1 - p[:, 1], 0, y1 - y0)
    return Chart(name, W if half else 2 * W, y1 - y0, dens, fn, None, .004)
def ends2(R): y = np.minimum(R[:, 1], 2.331 - R[:, 1]); u = np.minimum(R[:, 0], .42 - R[:, 0]); return np.maximum(sst(.004, 0, np.abs(y - .035) - .016), np.maximum(sst(.003, 0, np.abs(y - .072) - .004), sst(.003, 0, np.abs(u - .008) - .005)))
def ends(R): # contrast border of scarves
    y = R[:, 1]; return np.maximum(sst(.004, 0, np.abs(y - (y.min() + .035)) - .016), sst(.003, 0, np.abs(y - (y.min() + .072)) - .004))


# ---------------------------------------------------------------- one part at some triangle count
def part(p, t, slot, kind, mode, charts, rest=None, pick=None, n=None, prop=0, ao=None): return dict(p=p, t=t, slot=slot, kind=kind, mode=mode, charts=charts, r=p if rest is None else rest, pick=pick, n=n, prop=prop, ao=ao)
def finish(at, q, fields, aok=1.0):
    """uv, normals, weights (from the rest position, as when it was draped), occlusion: ready to pack."""
    p, t = q['p'], q['t']; n = vnormals(p, t) if q['n'] is None else q['n']; C_ = q.get('c', q['r']); vi, t2, reg, uv = assign(C_, n, t, q['charts'], q['pick']); px = to_px(at, q['charts'], reg, uv)
    o = dict(p=p[vi], n=n[vi], t=t2, reg=reg, px=px, r=C_[vi], uv=px / [at.W, at.H], slot=q['slot'], kind=q['kind'], prop=q['prop']); j, w = weights(q['r'] + (p - q['r']) * sst(1.15, 1.0, q['r'][:, 1])[:, None], q['mode'], rest=q['r']); o['j'], o['w'] = j[vi], w[vi]; a = ao_fields(fields, p, n, k=aok) if q['ao'] is None else q['ao']; o['ao'] = a[vi]; return o
def hands_paint(name, S, N, R): # arms, and hands far away
    x, y, z = R.T; m = np.stack([np.abs(x), y, z], 1); c = np.ones((len(R), 3)) * (1 + .05 * fbm(x * 60, y * 60, z * 60, 3) + .04 * vnoise(x * 800, y * 800, z * 800, 4))[:, None]; el = np.exp(-(((m - EL) ** 2).sum(1)) / .035 ** 2); c *= 1 - .12 * el[:, None]; return paint_out(c)
def paint_out(c, a=None, m=None, o=None): n = len(c); return dict(A=np.concatenate([np.clip(c * .5, 0, 1), np.zeros((n, 1)) if a is None else a[:, None]], 1).astype(f32), M=(np.zeros(n) if m is None else m).astype(f32), O=(np.ones(n) if o is None else o).astype(f32))
class Shop:
    def __init__(s, at, dens): s.at, s.dens = at, dens; s.ch = {}; s.baked = set(); s.isl = {}; s.cols = []; s.memo = {}
    def spot(s, name): x, y, w, h = s.at.rect[name]; return np.array([x + w / 2, y + h / 2])
    # ---- clothes
    def garment(s, g, bk, n, under=9.):
        """under: nothing of it is kept above this height, a shirt hangs over it."""
        G = cache(f'g_{g}@{bk}'); G0 = G
        if under < 2: k = G['r'][G['t']][:, :, 1].min(1) < under; p_, t_, r_ = compact(G['p'], G['t'][k], G['r']); G = dict(p=p_, t=t_, r=r_, half=G['half'])
        B = body(bk); R, y1, y0, sl, kind, opt, mode, slot = GAR[g]; half = G['half']; ch, pick = s.ch[g]; tgt = max(8, n // 2 if half else n); P, T, r = decimate(G['p'], G['t'], tgt, at=np.concatenate([G['r'], G.get('c', G['r'])], 1), planar=half); cc = r[:, 3:]; r = r[:, :3].copy(); fld = [(B.A, B.G)]
        if half: P[np.abs(r[:, 0]) < 1e-4, 0] = 0; r[np.abs(r[:, 0]) < 1e-4, 0] = 0
        def lay(p, t, r, c):
            if half: M = mirror(dict(p=p, r=r, t=t)); nn = vnormals(M['p'], M['t'])[:len(p)]
            else: nn = vnormals(p, t)
            q = part(p, t, SLOT[slot], KIND['cloth'], mode, ch, rest=r, pick=pick, n=nn); q['c'] = c; return q
        q = finish(s.at, lay(P, T, r, cc), fld, .9)
        if 'j' in G0: i = cKDTree(G0['p']).query(q['p'])[1]; q['j'], q['w'] = G0['j'][i], G0['w'][i]
        if g not in s.baked: s.baked.add(g); G = G0; hi = finish(s.at, lay(G['p'], G['t'], G['r'], G.get('c', G['r'])), fld, 0.); o = dict(opt, hem=HEM.get(g, 0), slv=slvL(sl) if sl else 9); o.update(edge=(lambda R: 0 * R[:, 0]) if g == 'hijab' else ends2 if g == 'orna' else ends); bake(s.at, ch, q, None, cloth(kind, **o), hi=hi)
        return s.twin(q) if half else q
    def twin(s, q):
        """The left half of a mirrored part."""
        f = V(-1, 1, 1); n = len(q['p']); o = dict(q); o['tw'] = q; o['p'] = np.concatenate([q['p'], q['p'] * f]); o['n'] = np.concatenate([q['n'], q['n'] * f]); o['t'] = np.concatenate([q['t'], q['t'][:, ::-1] + n]); j = q['j'].astype(int); L = np.where(j < 5, j, np.where(j < 17, j + 12, j - 12)); o['j'] = np.concatenate([j, L]).astype(np.uint8)
        for k in ('uv', 'ao', 'w'): o[k] = np.concatenate([q[k]] * 2)
        for k in ('slot', 'kind'):
            if np.ndim(q[k]): o[k] = np.concatenate([q[k]] * 2)
        return o
    # ---- skin
    def skin(s, name, sel, P, N, JW, n, isl, flat='flat', imp=None, lock=None, ao=None):
        """Thinned piece of the base mesh. sel: which triangles. Keeps the numbers of its vertices, so that faces can move them."""
        key = (name, n, tuple(I.name for I in isl)); R = ref()
        if key not in s.memo:
            t0 = R['t'][sel]; ids, inv = np.unique(t0, return_inverse=True); t = inv.reshape(-1, 3); p = R['P'][ids]; lk = R['seam'][ids] if lock is None else (R['seam'][ids] & lock) | (False); im = np.ones(len(p)) if imp is None else imp(p)
            P1, T1, a = decimate(p, t, n, at=ids[:, None].astype(float), imp=im, sub=True, lock=lk) if n < len(t) else (p, t, ids[:, None].astype(float)); i = np.round(a[:, 0]).astype(int); uv = corners(i, T1, isl, s.at, s.spot(flat)); s.memo[key] = weld(i, T1, uv)
        i, T, px = s.memo[key]; return dict(p=P[i], n=N[i], t=T, uv=px / [s.at.W, s.at.H], slot=0, kind=0, prop=0, ao=np.ones(len(i)) if ao is None else ao[i], j=JW[0][i], w=JW[1][i], ids=i)
    def head(s, kind, n, lod, paintkind=None):
        R = ref(); Q = mean(kind); P = Q[:mh.NBODY]; N = vnormals(P, R['T']); B = body('fem' if kind == 'fem' else 'hero' if kind == 'hero' else 'man'); c = R['P'][R['t']].mean(1); sel = (c[:, 1] > 1.36) & (np.hypot(c[:, 0], c[:, 2] - .02) < np.where(c[:, 1] > 1.49, .3, .086 + .25 * np.maximum(-c[:, 2], 0))) ; pk = paintkind or kind
        sel &= (c[:, 1] > 1.462) | (c[:, 2] < .02) # nothing under the collar at the back
        if lod: v = s.seen(); sel &= v[R['t']].any(1)
        q = s.skin('head', sel, P, N, (B.j, B.w), n, [s.isl['head_' + pk], s.isl['ear_' + pk]], imp=head_imp, lock=np.False_ if lod else None, ao=ao_fields([(B.A, B.G)], P, N, k=.9) * sst(1.60, 1.50, P[:, 1]) + sst(1.50, 1.60, P[:, 1])); return q
    def seen(s): # vertices somebody can see from outside: not the inside of nose, lids and ears
        if 'seen' not in s.memo:
            R = ref(); ok = np.zeros(mh.NBODY, bool)
            for d in norm(np.random.default_rng(1).normal(size=(60, 3))):
                a = norm(np.cross(d, V(.3, 1, .2))); b = np.cross(d, a); W = 700; m = R['P'][:, 1] > 1.40; uv = np.stack([R['P'] @ a, R['P'] @ b], 1); lo = uv[m].min(0); k = W / (uv[m].max(0) - lo).max(); from_sk = _depth((uv - lo) * k, R['P'] @ d, R['t'][m[R['t']].all(1)].astype(np.int64), W + 1, W + 1); q = np.clip(((uv - lo) * k).astype(int), 0, W); ok |= (R['P'] @ d > from_sk[q[:, 1], q[:, 0]] - .0012) & (R['N'] @ d > .15)
            s.memo['seen'] = ok
        return s.memo['seen']
    def eyes(s, kind, n):
        B = mh.base(); Q = mean(kind); out = []
        for sd in 'rl':
            g = B.groups[f'helper-{sd}-eye']; t = B.tris(f'helper-{sd}-eye'); c = Q[g].mean(0); rr = np.linalg.norm(Q[g] - c, axis=1).mean(); d0 = (Q[g] - c) / rr; ix = {a: i for i, a in enumerate(g)}; t = np.vectorize(ix.get)(t); f = (d0[t][:, :, 2] < -.05).all(1); p, t1, a = compact(d0, t[f], g.astype(float)[:, None]); 
            if n < len(t1): p, t1, a = decimate(p, t1, n, at=a, sub=True)
            x, y, w, h = s.at.rect['eye']; px = np.stack([x + w / 2 + p[:, 0] / 1.02 * (w / 2 - 1), y + h / 2 - p[:, 1] / 1.02 * (h / 2 - 1)], 1); j = np.zeros((len(p), 4), np.uint8); j[:, 0] = 4; wt = np.zeros((len(p), 4)); wt[:, 0] = 1; i = a[:, 0].astype(int); out.append(dict(p=Q[i], n=norm(p), t=t1, uv=px / [s.at.W, s.at.H], slot=7, kind=4, prop=0, ao=np.ones(len(p)), j=j, w=wt, ids=i))
        return out
    def hairpart(s, q, kind, chart, prop=0, tw=1, normal=None):
        """Hair, beard: made on the reference head, carried to this one."""
        D = (mean(kind) - ref()['raw'])[:mh.NBODY]; p = carry(q['p'], q['b'], D); x, y, w, h = s.at.rect[chart]; px = np.stack([x + 2 + q['uv'][:, 0] * (w - 4), y + 2 + q['uv'][:, 1] * (h - 4)], 1); n = len(p); j = np.zeros((n, 4), np.uint8); j[:, 0] = 4; wt = np.zeros((n, 4)); wt[:, 0] = 1; j[:, 1] = 3; k = sst(1.535, 1.505, q['b'][:, 1]) * .5; wt[:, 0] = 1 - k; wt[:, 1] = k
        return dict(p=p, n=q['n'], t=q['t'], uv=px / [s.at.W, s.at.H], slot=1, kind=1, prop=prop, ao=np.ones(n) if 'ao' not in q else q['ao'], j=j, w=wt, base=q['b'], off=1)
    def strips(s, q, kind, prop=0): q = dict(q); q['uv'] = q['uv'] / [6., 1]; return s.hairpart(q, kind, 'strip', prop)
    # ---- arms, hands, feet, shoes
    def arms(s, bk, n, sl, lod):
        B = body(bk); k = 'fem' if bk.startswith('fem') else 'hero' if bk == 'hero' else 'man'; R = ref(); P, N = B.Q, vnormals(B.Q, R['T']); L = slvL(sl) if sl else 0; G = groups(); m = mh.NBODY; hw = sum(G[a][:m] for a in ['haR'] + [f'f{f}{i}R' for f in range(1, 6) for i in (1, 2, 3)]); arm = hw + G['uaR'][:m] + G['l1R'][:m] + G['l2R'][:m]; al = along(R['P']); t = R['t']; onarm = (arm[t] > .5).all(1) & (R['P'][t][:, :, 0] > 0).all(1) & (al[t].min(1) > L - .05)
        if L < .1: c = R['P'][t].mean(1); onarm |= (al[t].min(1) > -.085) & (c[:, 0] > .112) & (c[:, 1] > 1.22) & (al[t].max(1) < .24) # bare shoulders beside a vest
        ish = s.isl['hand'].has(R['uv'][R['tuv']]).all(1) & onarm; ao = ao_fields([(B.A, B.G)], P, N, k=.6); out = []
        if not lod: out.append(s.skin('hand', ish, P, N, (B.j, B.w), int(n * .5), [s.isl['hand']], imp=lambda p: np.where((p - WR) @ HD > .08, 2.5, 1.), ao=ao)); sel = onarm & ~ish; n = n * .25
        else: sel = onarm; n = n * .5
        t0 = t[sel]; ids, inv = np.unique(t0, return_inverse=True); t1 = inv.reshape(-1, 3); wrist = np.zeros(len(ids), bool)
        if not lod: h = np.unique(t[ish]); wrist = np.isin(ids, h)
        P1, T1, a = decimate(R['P'][ids], t1, int(n), at=ids[:, None].astype(float), sub=True, lock=wrist, imp=np.where(al[ids] > UL + FL - .02, 4., 1.)); i = a[:, 0].astype(int); q = part(P[i], T1, 0, 0, 'hand', [s.ch['arm']], rest=R['P'][i], n=N[i], ao=ao[i]); o = finish(s.at, q, [], 0); vi = cKDTree(P[i]).query(o['p'])[1]; o['j'], o['w'] = B.j[i][vi], B.w[i][vi]
        if L < .1: jt, wt = weights(P[i], 'torso', rest=P[i]); k = al[i][vi] < .20; o['j'][k], o['w'][k] = jt[vi][k], wt[vi][k] # a bare shoulder bends like a sleeve
        out.append(o)
        if 'arm' not in s.baked: s.baked.add('arm'); q2 = part(R['P'], t[(arm[t] > .5).all(1) & (R['P'][t][:, :, 0] > 0).all(1)], 0, 0, 'hand', [s.ch['arm']], n=R['N'], ao=np.ones(m)); c = np.unique(q2['t']); P3, T3 = compact(R['P'], q2['t']); bake(s.at, [s.ch['arm']], finish(s.at, part(P3, T3, 0, 0, 'hand', [s.ch['arm']], n=R['N'][c], ao=np.ones(len(c))), [], 0), lambda P, N, R: (P, N), hands_paint)
        return [s.twin(q) for q in out]
    def feet(s, bk, n, lod):
        B = body(bk); R = ref(); P, N = B.Q, vnormals(B.Q, R['T']); G = groups(); m = mh.NBODY; f = (G['foR'] + G['llR'])[:m]; t = R['t']; sel = (f[t] > .5).all(1) & (R['P'][t][:, :, 1] < .15).all(1) & (R['P'][t][:, :, 0] > 0).all(1); j, w = weights(P, 'shoe'); return s.twin(s.skin('foot', sel, P, N, (j, w), n // 2, [s.isl['foot']], flat='flat', lock=np.False_ if lod else None, imp=lambda p: np.where(p[:, 2] < -.10, 2.5, 1.)))
    def shoe(s, k, n):
        fn = dict(sandal=f_sandal, sneaker=f_sneaker, loafer=f_loafer)[k]; few = k == 'sneaker' and n < 700; fm = (lambda P: f_sneaker(P, False)) if few else fn; p, t = cache('r_' + k + '_few' * few, lambda: field_mesh(fm, (.02, -.004, -.21), (.19, .15, .115), .0022)[:2]); P, T, _ = decimate(p, t, max(8, n // 2)); c = [s.ch['shoe_' + k], s.ch['sole_' + k]]; q = finish(s.at, part(P, T, 5, 3 if k == 'loafer' else 7, 'shoe', c, pick=(lambda p, n: (p[:, 1] < .0135).astype(int)) if k == 'sandal' else is_sole, ao=np.ones(len(P))), [], 0.)
        if 's' + k not in s.baked: s.baked.add('s' + k); bake(s.at, c, q, on_field(fm), paint_shoe(k))
        return s.twin(q)
    # ---- small modelled things
    def solid(s, fn, lo, hi, h, n, slot, kind, mode, prop=0, bone=None, keep=None, spot='misc', attach=None, uvf=None):
        p, t, _ = field_mesh(fn, lo, hi, h, keep=keep); P, T, _ = decimate(p, t, n); N = vnormals(P, T); uv = np.zeros((len(P), 2)) + s.spot(spot) if uvf is None else uvf(P, N); o = dict(p=P, n=N, t=T, uv=uv / [s.at.W, s.at.H], slot=SLOT[slot] if isinstance(slot, str) else slot(P), kind=KIND[kind] if isinstance(kind, str) else kind(P), prop=prop, ao=np.ones(len(P)))
        if bone: j = np.zeros((len(P), 4), np.uint8); j[:, 0] = BI[bone]; w = np.zeros((len(P), 4)); w[:, 0] = 1; o['j'], o['w'] = j, w
        else: o['j'], o['w'] = weights(P, mode)
        if attach: o['p'] = carry(P, P, (mean(attach) - ref()['raw'])[:mh.NBODY]); o['base'] = P
        return o
    def lockuv(s, a, b): # strands of a braid or a bun run from a to b
        x, y, w, h = s.at.rect['lock']; d = norm(np.array(b, float) - a); L = np.linalg.norm(np.array(b, float) - a); u0 = norm(np.cross(d, V(0, 0, 1))); v0 = np.cross(d, u0)
        def f(P, N): q = P - a; return np.stack([x + 3 + (np.arctan2(N @ u0, N @ v0) / np.pi * .5 + .5) * (w - 6), y + 3 + np.clip(q @ d / L, 0, 1) * (h - 6)], 1)
        return f
    def collar(s, g, bk, lod, slot='top', open_=.16):
        """Shirt collar: a stand round the neck and a leaf folded over it that lies on the shirt, with points in front."""
        G = cache(f'g_{g}@{bk}'); G = mirror(G) if G['half'] else G; B = body(bk); b = np.unique(border(G['t'])[0]); q = G['p'][b]; q = q[(q[:, 1] > 1.38) & (np.hypot(q[:, 0], q[:, 2]) < .13)]; f = lambda X: sample(B.A, B.G, X); cz = .004; th = np.arctan2(q[:, 0], -(q[:, 2] - cz)); o = np.argsort(th); th, q = th[o], q[o]
        nseg = [30, 14, 7][lod]; a = np.linspace(open_ * .5, 2 * np.pi - open_ * .5, nseg + 1); aw = (a + np.pi) % (2 * np.pi) - np.pi; W3 = lambda v: ndimage.gaussian_filter1d(np.interp(aw, np.concatenate([th - 2 * np.pi, th, th + 2 * np.pi]), np.concatenate([v] * 3)), 1.2); r0, y0 = W3(np.hypot(q[:, 0], q[:, 2] - cz)), W3(q[:, 1]); d = np.stack([np.sin(a), 0 * a, -np.cos(a)], 1); fr = np.exp(-((np.minimum(a, 2 * np.pi - a) - open_ * .5) / .50) ** 2)
        def ring(y, off): # where the skin plus some air is at height y
            lo, hi = np.full(len(a), .02), np.full(len(a), .20)
            for _ in range(18): m = (lo + hi) / 2; X = d * m[:, None] + np.stack([0 * a, y, cz + 0 * a], 1); inside = f(X) < off; lo, hi = np.where(inside, m, lo), np.where(inside, hi, m)
            return d * hi[:, None] + np.stack([0 * a, y, cz + 0 * a], 1)
        top = np.maximum(y0 + .026, 1.470 + .030 * (1 - np.cos(a)) / 2); S1, S2, S3 = ring(top, .0060), ring(top + .0030, .0085), ring(top - .006, .0120); yb = top - .036 - .026 * fr; L1, L2 = ring((top + yb) / 2, .0155), ring(yb, .0175); base = d * (r0 - .002)[:, None] + np.stack([0 * a, y0 - .004, cz + 0 * a], 1); tip = np.sin(aw) * .012 * fr; L2 = L2 + np.stack([tip, 0 * a, 0 * a], 1); X = [base, S1, S2, S3, L1, L2]; P = np.concatenate(X); m = nseg + 1; T = []
        for i in range(len(X) - 1):
            for k in range(nseg): A, B_, C2, D = i * m + k, i * m + k + 1, (i + 1) * m + k + 1, (i + 1) * m + k; T += [[A, C2, B_], [A, D, C2]]
        T = np.array(T); N = vnormals(P, T); x, yy, w, hh = s.at.rect['misc']; met = np.stack([np.repeat([a], len(X), 0).ravel() * .07, np.repeat(np.arange(len(X)), m) * .012], 1) * s.dens; uv = np.stack([(x + 2 + met[:, 0] % (w - 4)) / s.at.W, (yy + 2 + met[:, 1] % (hh - 4)) / s.at.H], 1); j, wt = weights(P, 'torso', rest=P * [.5, 1, 1]); return dict(p=P, n=N, t=T, uv=uv, slot=SLOT[slot], kind=KIND['cloth'], prop=0, ao=np.repeat([.55, .7, 1, 1, .97, .85], m), j=j, w=wt)
@njit(cache=True)
def _depth(uv, z, t, W, H):
    Z = np.full((H, W), -1e9)
    for f in range(len(t)):
        a, b, c = uv[t[f, 0]], uv[t[f, 1]], uv[t[f, 2]]; d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(d) < 1e-9: continue
        for y in range(max(int(min(a[1], b[1], c[1])), 0), min(int(max(a[1], b[1], c[1]) + 1), H - 1) + 1):
            for x in range(max(int(min(a[0], b[0], c[0])), 0), min(int(max(a[0], b[0], c[0]) + 1), W - 1) + 1):
                px, py = x + .5, y + .5; v = ((px - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (py - a[1])) / d; w = ((b[0] - a[0]) * (py - a[1]) - (px - a[0]) * (b[1] - a[1])) / d; u = 1 - v - w
                if min(u, v, w) < -.001: continue
                q = u * z[t[f, 0]] + v * z[t[f, 1]] + w * z[t[f, 2]]
                if q > Z[y, x]: Z[y, x] = q
    return Z
def head_imp(p):
    """Where a head needs its triangles: eyes, nose, mouth, ears, the outline."""
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; g = lambda q, r: np.exp(-((x - q[0]) ** 2 + (y - q[1]) ** 2 + (z - q[2]) ** 2) / r ** 2); return .25 + 3 * sst(-.05, -.09, z) * sst(1.48, 1.51, y) + 45 * g((.030, 1.618, -.098), .017) + 26 * g((.007, 1.575, -.125), .017) + 60 * g((.004, 1.5455, -.114), .014) + 90 * g((.0225, 1.5450, -.100), .009) + 4 * g((.075, 1.605, .0), .028) - .22 * sst(1.655, 1.69, y) * sst(-.09, -.05, z)
# ---------------------------------------------------------------- painting the skin islands
def paint_islands(at, s, names, k):
    """names: kinds of head. Paints head, ear, eye, hands and feet, strands of hair."""
    R = ref(); uv, tuv, t = R['uv'], R['tuv'], R['t']; G3 = Grid((-.13, 1.40, -.17), (.13, 1.76, .13), .0028); A3 = mesh_sdf(R['P'], R['T'], G3, .05); hao = ao_fields([(A3, G3)], R['P'], R['N'], (.003, .007, .014, .028), 1.0)
    def isl(I, paint):
        m = I.has(uv[tuv]).all(1); x, y, w, h = at.rect[I.name]; q = I.at(at, uv) - [x, y]; ID, BC = raster(q, tuv[m], w, h); ok = ID >= 0; tt = t[m]; L = lambda a: np.einsum('ij,ij...->i...', BC[ok], a[tt[ID[ok]]].astype(f32)); P, N, O = L(R['P']), norm(L(R['N'])), L(hao); c, st, hd, gl = paint(P, N); img = np.zeros((h, w, 4), f32); a = np.zeros(len(P)); img[ok] = np.concatenate([np.clip(c * .5, 0, 1), a[:, None]], 1); put(at, 'A', I.name, img, ok); im = np.zeros((h, w), f32); im[ok] = st; put(at, 'M', I.name, im, ok); im = np.ones((h, w), f32); im[ok] = O; put(at, 'O', I.name, im, ok)
        H = np.zeros((h, w)); H[ok] = hd; H = spread(H, ok); PP = np.zeros((h, w, 3)); PP[ok] = P; PP = spread(PP, ok); du = np.linalg.norm(np.roll(PP, -1, 1) - np.roll(PP, 1, 1), axis=2) + 2e-4; dv = np.linalg.norm(np.roll(PP, -1, 0) - np.roll(PP, 1, 0), axis=2) + 2e-4; sl = np.stack([-(np.roll(H, -1, 1) - np.roll(H, 1, 1)) / np.minimum(du, .006), -(np.roll(H, -1, 0) - np.roll(H, 1, 0)) / np.minimum(dv, .006)], 2); put(at, 'N', I.name, np.clip(sl / NSCALE, -1, 1).astype(f32), ok)
    for nm in names:
        kd = 'man' if nm == 'hero' else nm; isl(s.isl['head_' + nm], lambda P, N: paint_skin(P, N, kd)); isl(s.isl['ear_' + nm], lambda P, N: paint_skin(P, N, kd))
    def hand(P, N):
        x, y, z = P.T; q = P - WR; a, b, p = q @ HD, q @ RADIAL, q @ PALM; pn = N @ PALM; c = np.ones((len(P), 3)) * (1 + .05 * fbm(x * 60, y * 60, z * 60, 3) + .05 * vnoise(x * 700, y * 700, z * 700, 4))[:, None]; pal = sst(.0, .55, pn) * sst(-.01, .015, a); c *= 1 + pal[:, None] * np.array((.34, .24, .20)); ln = sst(.8, .97, 1 - np.abs(np.sin(b * 160 + a * 50 + 1))) * pal * (a < .09); c *= 1 - .14 * ln[:, None]
        B = mh.base(); raw = R['raw']; jt = [B.joint(raw, f'finger{f}-{i}.R') for f in range(2, 6) for i in (1, 2, 3)]; kn = sum(np.exp(-((P - (v - PALM * .008)) ** 2).sum(1) / .0085 ** 2) for v in jt) * sst(.1, -.5, pn); c *= 1 - np.clip(kn, 0, 1)[:, None] * np.array((.20, .27, .28)); h = np.zeros(len(P)); h -= .00022 * np.clip(kn, 0, 1) * sst(.3, .8, np.abs(np.sin(a * 900))); nail = np.zeros(len(P))
        for f in range(1, 6): e, d = B.joint(raw, f'finger{f}-3.R', 'tail'), B.joint(raw, f'finger{f}-3.R'); dr = norm(e - d); o = norm(np.cross(np.cross(dr, PALM if f > 1 else norm(PALM - RADIAL * .7)), dr)); c0 = e - dr * (.0065 if f > 1 else .008); r = P - c0; sd = np.cross(dr, o); w = .0052 if f > 1 else .0068; nail = np.maximum(nail, sst(1.15, .9, np.maximum(np.abs(r @ sd) / w, np.abs(r @ dr) / (w * 1.25))) * (N @ o < -.45))
        c *= 1 + nail[:, None] * np.array((.40, .22, .20)); h += -.00011 * fbm(x * 800, y * 800, z * 800, 6, 2) * (1 - nail); return c, np.zeros(len(P)), h, nail
    def foot(P, N):
        x, y, z = P.T; c = np.ones((len(P), 3)) * (.96 + .05 * fbm(x * 60, y * 60, z * 60, 3) - .14 * sst(.03, .004, y))[:, None]; B = mh.base(); raw = R['raw']; nail = np.zeros(len(P))
        for f in range(1, 6): i = 2 if f == 1 else 3; e, d = B.joint(raw, f'toe{f}-{i}.R', 'tail'), B.joint(raw, f'toe{f}-{i}.R'); dr = norm(e - d); w = .0068 if f == 1 else .0040; r = P - (e - dr * w * .9); sd = norm(np.cross(dr, V(0, 1, 0))); nail = np.maximum(nail, sst(1.15, .85, np.maximum(np.abs(r @ sd) / w, np.abs(r @ dr) / w)) * (N[:, 1] > .35))
        return c * (1 + nail[:, None] * np.array((.36, .26, .24))), np.zeros(len(P)), .00012 * fbm(x * 700, y * 700, z * 700, 6, 2), nail
    isl(s.isl['hand'], hand); isl(s.isl['foot'], foot)
    x, y, w, h = at.rect['eye']; yy, xx = np.mgrid[0:h, 0:w]; dx, dy = (xx + .5 - w / 2) / (w / 2 - 1) * 1.02, -(yy + .5 - h / 2) / (h / 2 - 1) * 1.02; r2 = np.minimum(dx ** 2 + dy ** 2, .999); d = np.stack([dx, dy, -np.sqrt(1 - r2)], 2).reshape(-1, 3); at.A[y:y + h, x:x + w, :3] = paint_eye(norm(d)).reshape(h, w, 3); at.A[y:y + h, x:x + w, 3] = 1; at.O[y:y + h, x:x + w] = .55 + .45 * sst(.62, .18, dy) # the upper lid shades it
    x, y, w, h = at.rect['strip']; b, a = paint_strip(w, h); at.A[y:y + h, x:x + w, :3] = np.clip(b * .5, 0, 1)[..., None]; at.A[y:y + h, x:x + w, 3] = a; at.O[y:y + h, x:x + w] = .55 + .45 * np.linspace(0, 1, h)[:, None]
    x, y, w, h = at.rect['lock']; yy, xx = np.mgrid[0:h, 0:w]; u, v = xx / w, yy / h; b = 1 + .5 * vnoise(u * 60, v * 5, 0 * u, 3) + .3 * vnoise(u * 25, v * 3, 0 * u, 4); at.A[y:y + h, x:x + w, :3] = np.clip(b * .5, 0, 1)[..., None]; at.A[y:y + h, x:x + w, 3] = 1
    for nm, (st, kd) in s.shells.items(): # azimuthal charts of the hair shells: texel -> direction -> scalp
        x, y, w, h = at.rect['sh_' + nm]; p, tr, nn, hl = scalp(kd); q = azi(p) * [w - 4, h - 4] + 2; ID, BC = raster(q, tr, w, h); ok = ID >= 0; P = np.einsum('ij,ijk->ik', BC[ok], p[tr[ID[ok]]]); b, a, rl = paint_shell(P, st, kd); im = np.zeros((h, w, 4), f32); im[ok] = np.concatenate([np.clip(np.repeat(b[:, None], 3, 1) * .5, 0, 1), a[:, None]], 1); put(at, 'A', 'sh_' + nm, im, ok); Hh = np.zeros((h, w)); Hh[ok] = rl * .0007; Hh = spread(Hh, ok); m = .30 / w; put(at, 'N', 'sh_' + nm, np.clip(np.stack([-(np.roll(Hh, -1, 1) - np.roll(Hh, 1, 1)) / (2 * m), -(np.roll(Hh, -1, 0) - np.roll(Hh, 1, 0)) / (2 * m)], 2) / NSCALE, -1, 1).astype(f32), ok); im = np.ones((h, w), f32); im[ok] = np.clip(.72 + .28 * rl, .3, 1) * (.75 + .25 * sst(.0, .02, hairline(P, kd))); put(at, 'O', 'sh_' + nm, im, ok)
    if 'beard' in at.rect:
        x, y, w, h = at.rect['beard']; yy, xx = np.mgrid[0:h, 0:w]; u, v = (xx - 2) / (w - 4) * 2, (yy - 2) / (h - 4); only = u >= 1; u = u % 1; a = (u - .5) * 3.4 * 2; b_ = 1.62 - v * .15; q = np.stack([.075 * np.sin(a), b_, -.035 - .085 * np.cos(a)], 2).reshape(-1, 3); s_ = vnoise(u * 150, v * 16, 0 * u, 5) * .6 + vnoise(u * 60, v * 8, 0 * u, 6) * .4; at.A[y:y + h, x:x + w, :3] = np.clip((1 + .8 * s_) * .5, .1, 1)[..., None]; R2 = ref(); d, i = cKDTree(np.stack([.5 + np.arctan2(R2['P'][:, 0], -(R2['P'][:, 2] + .035)) / 3.4 * .5, (1.62 - R2['P'][:, 1]) / .15], 1)[(R2['P'][:, 1] > 1.45) & (R2['P'][:, 2] < .02)]).query(np.stack([u.ravel(), v.ravel()], 1), k=3); pp = R2['P'][(R2['P'][:, 1] > 1.45) & (R2['P'][:, 2] < .02)]; wv = 1 / (d + 1e-4) ** 2; wv /= wv.sum(1, keepdims=True); X = (pp[i] * wv[..., None]).sum(1); bm, mu = beardmask(X); m = np.where(only, mu.reshape(h, w), np.maximum(bm, mu).reshape(h, w)); at.A[y:y + h, x:x + w, 3] = sst(-.0006, .0016, m + .0028 * s_ - .0008); at.O[y:y + h, x:x + w] = np.clip(.8 + .3 * s_, .4, 1)

# ---------------------------------------------------------------- hats and props
def f_skullcap(P): R = ref(); sh = np.broadcast_shapes(*[np.shape(a) for a in P]); X = np.stack([np.broadcast_to(a, sh).ravel() for a in P], 1).astype(float); h = onto(X)[0].reshape(sh); return h
def f_cap(P): return np.maximum(f_skullcap(P) - .0165, 1.668 + .10 * P[2] - P[1]) # knitted cap
def f_peak(P):
    x, y, z = P; crown = ell(P, (0, 1.744, .004), (.116, .028, .124)); band = np.maximum(f_skullcap(P) - .0150, np.maximum(1.684 - y, y - 1.742)); d = smin(crown, band, .012); vis = np.maximum(np.maximum(np.abs(y - 1.688 - (z + .10) * .45) - .0040, np.sqrt((x / .074) ** 2 + ((z + .092) / .072) ** 2) * .07 - .07), z + .078); return np.minimum(d, vis)
def f_phone(P): R = np.stack([PALM, HD, RADIAL], 1); return rbox(P, WR + HD * .085 + PALM * .034, (.0045, .074, .036), .004, R)
def f_cup(P): c = WR + HD * .088 + PALM * .036; x, y, z = P; r = np.hypot(x - c[0], z - c[2]); return np.maximum(r - .024 - (y - c[1]) * .06, np.abs(y - c[1]) - .034)
def f_glass(P):
    e = V(.0300, 1.6160, -.1130); M = mir(P); x, y, z = M; zz = z + .1125 - 5.0 * np.maximum(x - .02, 0) ** 2; q = (np.abs((x - e[0]) / .0220) ** 3 + np.abs((y - e[1]) / .0165) ** 3) ** (1 / 3); rim = np.sqrt(((q - 1) * .017) ** 2 + zz ** 2) - .0015; br = limb(M, (0, 1.619, -.1125), (.0085, 1.6185, -.1120), [.0014, .0014]); arm = limb(M, (.0520, 1.622, -.1070), (.0745, 1.622, .010), [.0015, .0015]); return np.minimum(np.minimum(rim, br), arm)
# parts of a head that one person has and another has not: numbers for the bit mask in crowd.js
PARTS = dict(side=8, quiff=9, crop=10, mous=11, beard=12, glasses=13, bun=14, braid=15, hijab=16, cap=17, bare=18, long=19) # bare: no hijab
MSET, FSET = ['side', 'quiff', 'crop', 'mous', 'beard', 'glasses'], ['bun', 'braid', 'long', 'bare', 'glasses']
WHO = { # model: head, body, clothes, shoes, extras. opt: parts that change from person to person
    'man_shirt': ('man', 'man', ['shirt', 'trouser'], 'loafer', dict(collar='shirt', opt=MSET)), 'man_tee': ('man', 'slim', ['tee', 'jeans'], 'sneaker', dict(opt=MSET)), 'man_panjabi': ('man', 'heavy', ['panjabi', 'pyjama'], 'sandal', dict(opt=MSET + ['cap'])), 'puller': ('man', 'thin', ['vest', 'lungi', 'gamcha'], 'sandal', dict(opt=['side', 'quiff', 'crop', 'mous', 'beard'])), 'old_man': ('old', 'old', ['panjabi', 'pyjama'], 'sandal', dict(opt=['crop', 'mous', 'beard', 'glasses', 'cap'])),
    'labourer': ('man', 'thin', ['shirt', 'lungi', 'gamcha'], 'sandal', dict(collar='shirt', opt=['side', 'quiff', 'crop', 'mous', 'beard'])), 'office': ('man', 'man', ['fshirt', 'trouser'], 'loafer', dict(collar='fshirt', opt=MSET)), 'woman_salwar': ('fem', 'fem', ['kameez', 'salwar', 'orna'], 'sandal', dict(opt=FSET + ['hijab'])), 'woman_sari': ('fem', 'femb', ['blouse', 'sari', 'pallu'], 'sandal', dict(opt=FSET)), 'woman_burqa': ('fem', 'femb', ['gown', 'hijab'], 'sandal', dict(opt=['glasses'])), 'woman_kurti': ('fem', 'femslim', ['kurti', 'fjeans'], 'sandal', dict(opt=FSET + ['hijab'])),
    'police': ('man', 'man', ['fshirt', 'trouser'], 'loafer', dict(collar='fshirt', peak=1, opt=['mous'])), 'traffic': ('man', 'heavy', ['fshirt', 'trouser'], 'loafer', dict(collar='fshirt', peak=1, opt=['mous', 'glasses'])), 'tea_seller': ('man', 'heavy', ['tee', 'lungi', 'gamcha'], 'sandal', dict(opt=['side', 'crop', 'mous', 'beard', 'glasses']))}
HEROES = {'hero_tee': (['h_tee', 'h_jeans'], 'sneaker', {}), 'hero_shirt': (['h_shirt', 'h_trouser', 'h_gamcha'], 'sandal', dict(collar='h_shirt')), 'hero_panjabi': (['h_panjabi', 'h_pyjama'], 'sandal', {}), 'hero_hoodie': (['h_hoodie', 'h_jeans'], 'sneaker', dict(hood=1))}
#        head eyes shell cards beard arms top bottom scarf foot shoe extra
BUD = [(1500, 26, 190, 46, 190, 880, 900, 560, 420, 380, 300, 130), (190, 6, 52, 0, 34, 150, 230, 140, 90, 24, 60, 36), (44, 2, 16, 0, 0, 24, 44, 32, 14, 0, 16, 12)]; NFAR = 320; HSHADE = (300, 2, 110, 60, 0, 300, 420, 360, 150, 60, 90, 60); HBUD = (5200, 60, 800, 250, 0, 3400, 4200, 2900, 1500, 1200, 1300, 600)
ORDER = dict(top=6, alt=6, bot=7, scarf=8); STY = dict(side=('side', 'man'), quiff=('quiff', 'man'), crop=('crop', 'recede'), bun=('fem', 'fem'), braid=('fem', 'fem'), long=('fem', 'fem'), hero=('mess', 'man'))
def f_long(P):
    """Open hair that falls from the back of the head to the shoulder blades."""
    x, y, z = P; ys = [1.31, 1.35, 1.42, 1.48, 1.55, 1.62, 1.68]; a = np.arctan2(x, z - .02); w = cint(y, ys, [.050, .068, .076, .078, .084, .084, .050]); d = cint(y, ys, [.012, .018, .026, .040, .062, .072, .050]); c = cint(y, ys, [.128, .122, .108, .080, .050, .034, .030]); q = (np.sqrt((x / w) ** 2 + ((z - c) / d) ** 2) - 1) * np.minimum(w, d) - .0030 * np.sin(a * 17 + np.sin(y * 23) * 1.2)
    return np.maximum(np.maximum(q, 1.325 + .012 * np.sin(x * 160) - y), np.where(y > 1.47, .016 - z + .10 * np.maximum(y - 1.60, 0), .055 - z))
def scalped(s, nm, st, kd, kind, B, lod, prop):
    q = shell(st, B[2], kd); q = dict(q, ao=np.ones(len(q['p']))); o = [s.hairpart(q, kind, 'sh_' + ('fem' if kd == 'fem' else nm), prop)]
    if B[3] and nm != 'crop':
        c = cards(st, B[3], 3 if nm != 'hero' or lod else 4, kd, wid=.013 if nm != 'hero' else .0095); o.append(s.strips(c, kind, prop))
        ed = cards(st, B[3] // 3, 2, kd, seed=5, wid=.011, length=.55, region=lambda c: (hairline(c, kd) < .009) * 1.); o.append(s.strips(ed, kind, prop)) # soft edge
    if kd == 'fem' and not lod: o.append(s.strips(cards('fem', 26, 4, kd, seed=11, wid=.026, length=2.3, region=lambda c: sst(.030, .046, np.abs(c[:, 0])) * (c[:, 2] < .035) * (c[:, 1] > 1.625)), kind, prop)) # locks over the temples and ears
    return o
def hairdo(s, nm, kind, B, lod, prop, base=None):
    """base: number of the part that all styles of women share, 0 when it is made already."""
    st, kd = STY[nm]; o = []; own, prop = prop, prop if base is None else base
    if base != 0: o = scalped(s, nm, st, kd, kind, B, lod, prop)
    prop = own
    if nm == 'long': o.append(s.solid(f_long, (-.12, 1.30, -.03), (.12, 1.70, .18), .005, max(26, B[11]) if lod else 210, 'hair', 'hair', 'torso', prop=prop, uvf=s.lockuv((0, 1.66, .07), (0, 1.34, .10))))
    if nm == 'bun': o.append(s.solid(lambda P: ell(P, (0, 1.612, .118), (.038, .036, .030)) - .0018 * np.sin(np.arctan2(P[1] - 1.612, P[0]) * 9 + np.hypot(P[0], P[1] - 1.612) * 300), (-.05, 1.56, .07), (.05, 1.66, .16), .004, max(8, B[11] // 2 if lod else 90), 'hair', 'hair', 'head', prop=prop, uvf=s.lockuv((0, 1.65, .118), (0, 1.57, .118)), attach=kind))
    if nm == 'braid': o.append(s.solid(lambda P: limb(P, (0, 1.585, .092), (.012, 1.215, .142), [.021, .023, .021, .017, .010]) - .0032 * np.sin(P[1] * 190 + np.sign(P[0]) * 1.4), (-.05, 1.18, .05), (.06, 1.62, .20), .004, max(10, B[11] if lod else 150), 'hair', 'hair', 'torso', prop=prop, uvf=s.lockuv((0, 1.585, .092), (.012, 1.215, .142))))
    return o
def person(s, face, bk, gs, shoe_, ex, B, lod, hero=False):
    kind = 'hero' if hero else face; q = [s.head(kind, B[0], lod)] + s.eyes(kind, B[1]); opt = ex.get('opt', []); num = lambda k: 0 if hero or (lod == 2) else PARTS[k]; sl = next((GAR[g][3] for g in gs if GAR[g][3]), None)
    hs = [k for k in opt if k in STY]
    for i, k in enumerate(['hero'] if hero else hs if lod < 2 else hs[:1]): q += hairdo(s, k, kind, B, lod, num(k), None if kind != 'fem' or lod == 2 else 0 if i else PARTS['bare'])
    if B[4]:
        if 'beard' in opt: b = beard(B[4]); b['uv'] = b['uv'] * [.5, 1]; q.append(s.hairpart(b, kind, 'beard', PARTS['beard']))
        if 'mous' in opt: b = beard(max(24, B[4] // 4), full=False); b['uv'] = b['uv'] * [.5, 1] + [.5, 0]; q.append(s.hairpart(b, kind, 'beard', PARTS['mous']))
    if 'glasses' in opt and not lod: q.append(s.solid(f_glass, (-.085, 1.590, -.125), (.085, 1.640, .020), .0022, 210, 'hair', 'plain', 'head', prop=PARTS['glasses'], attach=kind))
    if 'cap' in opt and lod < 2: q.append(s.solid(f_cap, (-.11, 1.64, -.13), (.11, 1.78, .13), .0045, B[11], 'white', 'cloth', 'head', prop=PARTS['cap'], attach=kind))
    if 'hijab' in opt and lod < 2: h = s.garment('hijab', 'fem', int(B[8] * 1.5)); h['p'] = h['p'] + h['n'] * (.006 * sst(1.60, 1.63, h['p'][:, 1]))[:, None]; h['prop'] = PARTS['hijab']; q.append(h) # room for every forehead
    q += s.arms(bk, B[5], sl, lod)
    hem = max([HEM[g] for g in gs if GAR[g][7] == 'top' and 'fshirt' not in g and GAR[g][6] in ('torso', 'vest') and g in HEM and HEM[g] > .3] + [0]); under = hem + .075 if hem else 9.
    for g in gs:
        q.append(s.garment(g, bk, B[ORDER.get(GAR[g][7], 6)] if g not in ('pallu', 'orna') else B[8] * 2, under if GAR[g][7] == 'bot' else 9.))
        if g == 'orna' and lod < 2: q[-1]['prop'] = PARTS['bare'] # not together with a hijab
    if shoe_ == 'sandal' and B[9]: q.append(s.feet(bk, B[9], lod))
    q.append(s.shoe(shoe_, B[10]))
    if ex.get('collar'): q.append(s.collar(ex['collar'], bk, lod))
    if ex.get('peak'): q.append(s.solid(f_peak, (-.14, 1.64, -.19), (.14, 1.79, .15), .0045, B[11] * 2, lambda P: np.where((P[:, 1] < 1.722) & (P[:, 2] > -.086), 3, 3), lambda P: np.where(P[:, 2] < -.086, 3, 2), 'head', attach=kind))
    if ex.get('hood'): b = body(bk); q.append(s.solid(lambda P: np.maximum(ell(P, (0, 1.462, .082), (.108, .058, .062)), .014 - b.f(P)), (-.13, 1.36, -.02), (.13, 1.56, .18), .005, B[11], 'top', 'cloth', 'torso'))
    if lod == 0 and not hero: q += [s.solid(f_phone, (.44, .76, -.16), (.68, .98, .06), .0045, 60, 'bot', 'glass', '', prop=1, bone='handR'), s.solid(f_cup, (.44, .76, -.16), (.68, .98, .06), .0045, 70, 'white', 'glass', '', prop=2, bone='handR')]
    if not hero and lod == 0: # columns of the face table
        for a in q:
            if 'ids' in a and a['ids'].min() >= 0 and len(a['p']) == len(a['ids']) and (a['p'][:, 1].min() > 1.2): a['col'] = s.column(('i', kind, a['prop']) + (len(a['p']), int(a['ids'][:40].sum())), a['ids'], None)
            elif 'base' in a: a['col'] = s.column(('b', kind, a['prop'], len(a['p']), round(float(a['p'][:9].sum()), 5)), None, a['base'])
    return q
def _column(s, key, ids, base):
    if key not in s.memo: s.memo[key] = sum(c[0] for c in s.cols); s.cols.append((len(ids) if ids is not None else len(base), ids, base))
    return np.arange(len(ids) if ids is not None else len(base)) + s.memo[key] + 1
Shop.column = _column
def layout(s, faces, gs, shoes, S, Sh, shells, extra):
    items = [('misc', 96, 96), ('flat', 12, 12), ('eye', extra[0], extra[0]), ('strip', *extra[1]), ('lock', *extra[2])]; s.shells = shells
    def reg(c): items.append((c.name,) + tuple(c.px()))
    for k in faces:
        for i in ('head', 'ear'): s.isl[f'{i}_{k}'] = Island(f'{i}_{k}', i, S); reg(s.isl[f'{i}_{k}'])
    for i in ('hand', 'foot'): s.isl[i] = Island(i, i, Sh if i == 'hand' else Sh * .75); reg(s.isl[i])
    for k in shells: items.append(('sh_' + k, extra[3], extra[3]))
    if extra[4]: items.append(('beard', *extra[4]))
    s.ch['arm'] = ch_sleeve('arm', s.dens * 1.05, .047, UL + FL + .20); reg(s.ch['arm'])
    for k in shoes: s.ch['shoe_' + k] = ch_umbrella('shoe_' + k, s.dens * 1.25, k); reg(s.ch['shoe_' + k]); s.ch['sole_' + k] = ch_sole('sole_' + k, s.dens * .4); reg(s.ch['sole_' + k])
    for g in gs:
        s.ch[g] = charts_of(g, s.dens)
        for c in s.ch[g][0]: reg(c)
    h = s.at.plan(items); say('atlas height used', h, 'of', s.at.H); x, y, w, hh2 = s.at.rect['misc']; s.at.A[y:y + hh2, x:x + w] = [.5, .5, .5, 0]; x, y, w, hh2 = s.at.rect['flat']; s.at.A[y:y + hh2, x:x + w] = [.47, .47, .47, 0]
def crowd():
    at = Atlas(2048, 2048, 340); s = Shop(at, 340); gs = sorted({g for v in WHO.values() for g in v[2]} | {'hijab'}); layout(s, ['man', 'old', 'fem'], gs, ['sandal', 'sneaker', 'loafer'], 900, 850, dict(side=('side', 'man'), quiff=('quiff', 'man'), crop=('crop', 'recede'), fem=('fem', 'fem')), (56, (216, 150), (72, 120), 170, (380, 150))); paint_islands(at, s, ['man', 'old', 'fem'], 0); say('skin painted'); M = {}
    only = os.environ.get('ONLY', '').split(); who = {k: v for k, v in WHO.items() if not only or k in only} # ONLY: a few models, for a quick look
    for nm, (face, bk, g, sh, ex) in who.items(): L_ = [person(s, face, bk, g, sh, ex, BUD[l], l) for l in range(2)]; M[nm] = L_ + [far(s, L_[0], NFAR)]; say(nm, [sum(len(q['t']) for q in L) for L in M[nm]])
    F = table(s.cols); pickle.dump((M, at.rect, at.W, at.H, 340, F, s.cols), open(f'{CACHE}/crowd.pkl', 'wb')); at_save(at, 'people')
def far(s, parts, n, h=.011):
    """Third level: one closed skin round the whole person, so that hems, sleeves and arms keep their outline with few triangles."""
    hair = next((int(q['prop']) for q in parts if q['prop'] >= 8 and np.ndim(q['slot']) == 0 and q['slot'] == 1), -1); use = [q for q in parts if q['prop'] in (0, hair, PARTS['bare']) and not (np.ndim(q['kind']) == 0 and q['kind'] in (4, 6))]; P, T, J, W_, S, K, A = [], [], [], [], [], [], []; k = 0
    for q in use:
        m = len(q['p']); P.append(q['p']); T.append(q['t'] + k); J.append(q['j']); W_.append(q['w']); S.append(np.broadcast_to(q['slot'], m)); K.append(np.broadcast_to(q['kind'], m)); A.append(q['ao']); k += m
    P, T, J, W_, S, K, A = (np.concatenate(v) for v in (P, T, J, W_, S, K, A)); X, V_ = [], []; c = P[T]; e = np.linalg.norm(c - np.roll(c, 1, 1), axis=2).max(1); cnt = np.clip(np.ceil(e / .005).astype(int), 1, 60)
    for m in np.unique(cnt): # points spread over the surface, each knows its nearest corner
        f = np.flatnonzero(cnt == m); i, j = np.mgrid[0:m + 1, 0:m + 1]; g = (i + j) <= m; b = np.stack([i[g], j[g], m - i[g] - j[g]], 1) / m; X.append(np.einsum('kc,fcd->fkd', b, c[f]).reshape(-1, 3)); V_.append(T[f][:, b.argmax(1)].ravel())
    X, V_ = np.concatenate(X), np.concatenate(V_); G = Grid(X.min(0) - 5 * h, X.max(0) + 5 * h, h); B = np.zeros(tuple(G.n), bool); q = np.round((X - G.lo) / h).astype(int); B[tuple(q.T)] = True; B = ndimage.binary_closing(B, iterations=2); flat = np.zeros((3, 3, 3), bool); flat[:, 1, 1] = flat[1, 1, :] = True; B = ndimage.binary_fill_holes(B, structure=flat)
    D = np.where(B, -ndimage.distance_transform_edt(B) + .5, ndimage.distance_transform_edt(~B) - .5) + .45; D = ndimage.gaussian_filter(D.astype(f32), .7) * h; p, t = nets(D, G); p, t = biggest(p, t); p = smooth(p, t, 2)
    nn = vnormals(p, t); tree = cKDTree(X); v = V_[tree.query(p + nn * .010)[1]]; code = S[v].astype(int) * 8 + K[v]; ks = np.unique(code); E = edges(t); vote = np.eye(len(ks))[np.searchsorted(ks, code)]
    for _ in range(4): w = vote.copy(); np.add.at(w, E[:, 0], vote[E[:, 1]]); np.add.at(w, E[:, 1], vote[E[:, 0]]); vote = w / w.sum(1, keepdims=True) # smooth borders between the colours
    lab = vote[t].sum(1).argmax(1); ar = np.linalg.norm(np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]), axis=1) * np.where(p[t][:, :, 1].mean(1) > 1.46, 3.2, np.where(np.abs(p[t][:, :, 0].mean(1)) > .30, 1.5, 1.)); share = np.bincount(lab, ar, len(ks)); keep = np.flatnonzero(share > share.sum() * .012); tot = share[keep].sum(); out = []
    for k in keep:
        q, tt, m = compact(p, t[lab == k], nn); q, tt, m = decimate(q, tt, max(6, round(n * share[k] / tot)), at=m, border_w=1.); vj = V_[tree.query(q + norm(m) * .010)[1]]; c = len(q)
        out.append(dict(p=q, n=norm(m), t=tt, uv=np.zeros((c, 2)) + s.spot('flat') / [s.at.W, s.at.H], slot=int(ks[k] // 8), kind=int(ks[k] % 8), prop=0, ao=np.clip(A[vj], .55, 1), j=J[vj], w=W_[vj]))
    return out
def table(cols):
    rows = face_rows(); say('faces'); nc = sum(c[0] for c in cols); F = np.zeros((len(rows), nc, 6), np.int8)
    for r, (D, N) in enumerate(rows):
        kind = 'man' if r < ROW['old'] else 'old' if r < ROW['fem'] else 'fem'; N0 = vnormals(mean(kind)[:mh.NBODY], skin_tris()); o = 0
        for n, ids, base in cols:
            if ids is not None: d = D[ids]; dn = np.where((ids < mh.NBODY)[:, None], (N - N0)[np.minimum(ids, mh.NBODY - 1)], 0)
            else: i, w = interp_ids(base); d = (D[i] * w[..., None]).sum(1); dn = d * 0
            F[r, o:o + n, :3] = np.clip(np.round(d / .032 * 127), -127, 127); F[r, o:o + n, 3:] = np.clip(np.round(dn * 127), -127, 127); o += n
    say('face table', F.shape); return F
def faces(): D = list(pickle.load(open(f'{CACHE}/crowd.pkl', 'rb'))); D[5] = table(D[6]); pickle.dump(tuple(D), open(f'{CACHE}/crowd.pkl', 'wb')) # after a change of the face specs only
def hero():
    at = Atlas(2048, 2304, 480); s = Shop(at, 480); gs = sorted({g for v in HEROES.values() for g in v[0]}); layout(s, ['hero'], gs, ['sandal', 'sneaker'], 1500, 1500, dict(hero=('mess', 'man')), (128, (480, 300), (72, 120), 460, None)); paint_islands(at, s, ['hero'], 0); say('skin painted'); M = {}
    only = os.environ.get('ONLY', '').split(); H_ = {k: v for k, v in HEROES.items() if not only or k in only}
    for nm, (g, sh, ex) in H_.items(): M[nm] = [person(s, 'hero', 'hero', g, sh, ex, HBUD, 0, True), person(s, 'hero', 'hero', g, sh, ex, tuple(int(b / 2.6) for b in HBUD), 0, True), person(s, 'hero', 'hero', g, sh, ex, HSHADE, 1, True)]; say(nm, [sum(len(q['t']) for q in L) for L in M[nm]])
    pickle.dump((M, at.rect, at.W, at.H, 480), open(f'{CACHE}/hero.pkl', 'wb')); at_save(at, 'people_hero')
class Lib:
    def __init__(s): s.V = {k: [] for k in ('pos', 'nrm', 'uv', 'mat', 'joints', 'weights', 'face')}; s.I = []; s.nv = s.ni = 0; s.models = {}; s.seen = {}; s.lo, s.hi = np.array([-1., -.1, -1]), np.array([1., 2., 1.])
    def add(s, parts):
        """A model is a list of parts [first vertex, vertices, first index, indices, 1 = both sides]: equal parts are kept once, mirrored ones as one half."""
        L = []
        for q in parts:
            two = 'tw' in q; pr = q['prop']; q = dict(q['tw'], prop=pr) if two else q; k = len(q['p']); nz = np.linalg.norm(q['n'], axis=1) < .5; q['n'] = np.where(nz[:, None], [0, 1., 0], q['n']); sl = np.broadcast_to(np.asarray(q['slot']), k); kd = np.broadcast_to(np.asarray(q['kind']), k); w = np.round(q['w'] * 255).astype(int); w[:, 0] += 255 - w.sum(1)
            V_ = dict(pos=np.clip((q['p'] - s.lo) / (s.hi - s.lo) * 65535 + .5, 0, 65535).astype(np.uint16), nrm=np.concatenate([np.round(norm(q['n']) * 127), np.zeros((k, 1))], 1).astype(np.int8), uv=np.clip(q['uv'] * 65535 + .5, 0, 65535).astype(np.uint16), face=np.asarray(q.get('col', np.zeros(k))).astype(np.uint16), mat=np.stack([sl, kd, np.round(np.clip(q['ao'], 0, 1) * 255), np.full(k, q['prop'])], 1).astype(np.uint8), joints=q['j'].astype(np.uint8), weights=w.astype(np.uint8)); I = q['t'].astype(np.uint16); key = hash(tuple(v.tobytes() for v in V_.values()) + (I.tobytes(),))
            if key not in s.seen:
                s.seen[key] = [s.nv, k, s.ni, int(I.size)]; s.I.append(I); s.nv += k; s.ni += I.size
                for n in V_: s.V[n].append(V_[n])
            L.append(s.seen[key] + [int(two)])
        return L
    def write(s, path, meta, extra):
        from dhk import write_dhk
        A = {k: np.concatenate(v).ravel() for k, v in s.V.items()}; A['idx'] = np.concatenate([i.ravel() for i in s.I]); A.update(extra); return write_dhk(path, A, dict(meta, lo=s.lo.tolist(), hi=s.hi.tolist(), models=s.models, bones=[[n, p, *[round(float(v), 4) for v in h]] for n, p, h in BONES]))
def save_atlas(at, name, out, q=86):
    from PIL import Image
    im = Image.fromarray(np.round(np.clip(at.A, 0, 1) * 255).astype(np.uint8), 'RGBA'); im.save(f'{out}/{name}_a.webp', quality=q, method=6, exact=True); g = lambda a: np.round(np.clip(a, 0, 1) * 255).astype(np.uint8); half = lambda a: (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4
    top = np.concatenate([g(at.N[..., 0] * .5 + .5), g(at.N[..., 1] * .5 + .5)], 1); o = np.concatenate([g(half(at.O)), g(half(at.M)), np.full((at.H // 2, at.W), 128, np.uint8)], 1); Image.fromarray(np.concatenate([top, o]), 'L').save(f'{out}/{name}_n.webp', quality=q, method=6); return [os.path.getsize(f'{out}/{name}_{k}.webp') // 1024 for k in 'an']
def at_save(at, name): say(name, save_atlas(at, name, OUT_T), 'KB')
def pack():
    L = Lib(); (M, _, W, H, d, F, _), (M2, _, W2, H2, d2) = (pickle.load(open(f'{CACHE}/{k}.pkl', 'rb')) for k in ('crowd', 'hero'))
    for m in (M, M2):
        for nm, lods in m.items(): L.models[nm] = dict(lods=[L.add(q) for q in lods])
    opt = {nm: v[4].get('opt', []) for nm, v in WHO.items()}; n = L.write(OUT_M + '/people.dhk', dict(metre=[W / d, H / d], heroMetre=[W2 / d2, H2 / d2], faces=dict(cols=F.shape[1], rows=F.shape[0], k=.032, man=[ROW['man'], NFACE['man']], old=[ROW['old'], NFACE['old']], fem=[ROW['fem'], NFACE['fem']]), parts=PARTS, opt=opt, head={nm: v[0] for nm, v in WHO.items()}), dict(faces=F.ravel())); say('people.dhk', n // 1024, 'KB', L.nv, 'verts')
if __name__ == '__main__': dict(crowd=crowd, hero=hero, faces=faces, pack=pack)[STAGE](); say('done')
