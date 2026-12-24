"""Joins heads, hair, hands, clothes and shoes into finished people with three levels of detail, paints their atlases and writes the game files.
python make.py <cache dir> parts|crowd|hero|pack      Clothes come from 'build.py <cache> sims'."""
import sys; STAGE = sys.argv[2] if len(sys.argv) > 2 else 'pack'; sys.argv = sys.argv[:2]
from build import *
OUT_M, OUT_T = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/models'), os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../assets/textures')
FORCE = '-f' in sys.argv
def keepc(name, fn):
    p = f'{CACHE}/{name}.pkl'
    if os.path.exists(p) and not FORCE: return pickle.load(open(p, 'rb'))
    v = fn(); pickle.dump(v, open(p, 'wb')); say('made', name); return v
slvL = lambda s: s * UL if s <= 1 else UL + (s - 1) * UL
from garments import UL, FL
from paint import hair as paint_hair, hands, feet, shoe
# ---------------------------------------------------------------- raw skin meshes (fine), one pickle each
FACES = dict(hero=(F_HERO, S_HERO), man=(F_MAN, S_MAN), beard=(F_BEARD, S_MAN), old=(F_OLD, S_MAN), fem=(F_FEM, S_FEM))
Y0 = 1.315 # skin goes down to here inside the collar
def f_bust(P, F, S, fine=False): return smin(f_head(P, F, fine), f_torso(P, S) + .003, .022)
def raw_head(k):
    F, S = FACES[k]; fn = lambda P: f_bust(P, F, S); p, t, _ = field_mesh(fn, (-.15, 1.29, -.150), (.15, 1.76, .150), .0025, keep=lambda p: np.where(p[:, 1] > 1.47, .05, np.minimum(p[:, 1] - Y0, .098 + .25 * np.maximum(-p[:, 2], 0) - np.hypot(p[:, 0], np.maximum(p[:, 2] - .02, 0))))); return p, t
def raw_hair(k):
    F, S = FACES[k]; hs = lambda P: f_hair(P, F); p, t, _ = field_mesh(hs, (-.115, 1.50, -.130), (.115, 1.775, .135), .0026, keep=lambda p: hairline(pts(p), F) - .0005); d = f_head(pts(p), F); return compact(p, t[d[t].max(1) > .0006])
def raw_beard(k):
    F, S = FACES[k]; G = Grid((-.10, 1.46, -.130), (.10, 1.65, .06), .0026); sk = G.eval(lambda P: f_head(P, F)); p, t = nets(G.eval(lambda P: f_beard(P, F, f_head(P, F))[0]), G); m = f_beard(pts(p), F, 0 * p[:, 0])[1]; p, t = cut(p, t, lambda q: f_beard(pts(q), F, 0 * q[:, 0])[1] - .0004); return p, t
def raw_arm(k): S = dict(hero=S_HERO, man=S_MAN, fem=S_FEM)[k]; p, t, _ = field_mesh(lambda P: f_arm(P, S.arm), (.14, .78, -.14), (.68, 1.49, .10), .0030); return p, t
def raw_shoe(k): f = dict(foot=f_foot, sandal=f_sandal, sneaker=f_sneaker, loafer=f_loafer)[k]; p, t, _ = field_mesh(f, (.02, -.004, -.21), (.19, .15, .115), .0030, keep=(lambda p: .118 - p[:, 1]) if k in ('foot', 'sneaker') else None); return p, t
def raw(kind, k): return keepc(f'r_{kind}_{k}', lambda: dict(head=raw_head, hair=raw_hair, beard=raw_beard, arm=raw_arm, shoe=raw_shoe)[kind](k))
def parts():
    for k in FACES: raw('head', k); raw('hair', k)
    for k in ('beard', 'old'): raw('beard', k)
    for k in ('hero', 'man', 'fem'): raw('arm', k)
    for k in ('foot', 'sandal', 'sneaker', 'loafer'): raw('shoe', k)

# ---------------------------------------------------------------- charts
def ch_bust(name, w, h):
    def fn(p, n): th = np.arctan2(p[:, 0], -(p[:, 2] - .010)) / np.pi; a = np.abs(th); u = .5 + .5 * np.sign(th) * (1.45 * a - .45 * a * a); v = p[:, 1] + .5 * np.maximum(-p[:, 2] - .0880, 0) * sst(1.562, 1.574, p[:, 1]); return u, np.clip((1.745 - v) / .435, 0, 1)
    c = Chart(name, 1., 1., 1., fn, period=1.); c.px = lambda: (int(w * 1.10), h + 4); c.size = (w, h); return c
def ch_shoe(name, dens): R = .052; return Chart(name, 2 * np.pi * R, .32, dens, lambda p, n: ((np.arctan2(np.abs(p[:, 0]) - .098, p[:, 1] - .040) + np.pi) * R, p[:, 2] + .215), 2 * np.pi * R, .03)
def ch_strip(name, dens, w, h, u0, y1): return Chart(name, w, h, dens, lambda p, n: (np.clip(np.abs(p[:, 0]) + np.maximum(p[:, 2] + .1, 0) * .8, 0, w), np.clip(y1 - p[:, 1], 0, h)))
GAR = dict( # name: chart radius of the body tube, top, hem, sleeve in upper arms or None, painter, painter options, skin weights, colour slot
    shirt=(.165, 1.50, .81, .78, 'shirt', dict(nfront=.22, neck=.066), 'torso', 'top'), tee=(.160, 1.50, .85, .62, 'tee', dict(nfront=.08, neck=.070), 'torso', 'top'), fshirt=(.160, 1.50, .95, 1.84, 'fshirt', dict(neck=.066), 'torso', 'top'), panjabi=(.175, 1.50, .42, 1.84, 'panjabi', dict(neck=.064), 'torso', 'top'), vest=(.158, 1.50, .85, .12, 'vest', dict(nfront=.30, neck=.082), 'torso', 'top'),
    trouser=(.085, 1.02, .02, None, 'trouser', {}, 'legs', 'bot'), pyjama=(.092, 1.02, .02, None, 'pyjama', {}, 'legs', 'bot'), salwar=(.095, 1.02, .04, None, 'salwar', {}, 'legs', 'bot'), fjeans=(.080, 1.02, .04, None, 'jeans', {}, 'legs', 'bot'), lungi=(.190, 1.02, .13, None, 'lungi', {}, 'skirt', 'bot'), sari=(.200, 1.02, .0, None, 'sari', {}, 'skirt', 'bot'),
    kameez=(.160, 1.50, .50, 1.45, 'kameez', dict(neck=.070, nfront=.20), 'torso', 'top'), kurti=(.155, 1.50, .60, 1.50, 'kurti', dict(neck=.072, nfront=.25), 'torso', 'top'), blouse=(.145, 1.50, 1.09, .55, 'blouse', dict(neck=.078, nfront=.20), 'torso', 'alt'), gown=(.200, 1.50, .0, 1.88, 'gown', dict(neck=.060), 'torso', 'top'),
    orna=(.170, 1.52, .74, None, 'edge', {}, 'torso', 'scarf'), pallu=(.180, 1.56, .60, None, 'edge', {}, 'torso', 'top'), gamcha=(.110, 1.52, 1.0, None, 'edge', {}, 'torso', 'scarf'), hijab=(.110, 1.80, 1.10, None, 'edge', {}, 'head', 'scarf'),
    h_tee=(.160, 1.50, .85, .62, 'tee', dict(nfront=.10, neck=.070, art=1), 'torso', 'top'), h_shirt=(.165, 1.50, .79, 1.10, 'shirt', dict(nfront=.35, neck=.066), 'torso', 'top'), h_panjabi=(.180, 1.50, .46, 1.84, 'panjabi', dict(neck=.064), 'torso', 'top'), h_hoodie=(.170, 1.50, .85, 1.88, 'hoodie', dict(neck=.070), 'torso', 'top'), h_jeans=(.083, 1.02, .02, None, 'jeans', {}, 'legs', 'bot'), h_trouser=(.088, 1.02, .02, None, 'trouser', {}, 'legs', 'bot'), h_pyjama=(.092, 1.02, .02, None, 'pyjama', {}, 'legs', 'bot'), h_gamcha=(.110, 1.52, 1.0, None, 'edge', {}, 'torso', 'scarf'))
HEM = dict(shirt=.835, tee=.862, fshirt=.965, panjabi=.46, vest=.865, trouser=.045, pyjama=.055, salwar=.070, fjeans=.065, lungi=.17, sari=.03, kameez=.54, kurti=.64, blouse=1.115, gown=.035, h_tee=.862, h_shirt=.835, h_panjabi=.50, h_hoodie=.862, h_jeans=.050, h_trouser=.045, h_pyjama=.050)
def charts_of(g, dens):
    R, y1, y0, sl, kind, opt, mode, slot = GAR[g]; half = g not in ('h_tee', 'h_shirt', 'h_panjabi', 'h_hoodie', 'pallu')
    if mode == 'legs': return [ch_leg(g, dens, R, y0, y1)], None
    c = [ch_tube(g, dens, R, y0, y1, half=half)]
    if sl: c.append(ch_sleeve(g + '_s', dens, .062 if sl > 1 else .068, slvL(sl) + .05)); return c, lambda p, n: on_arm(p).astype(int)
    return c, None
def ends(R): # contrast border of scarves
    y = R[:, 1]; return np.maximum(sst(.004, 0, np.abs(y - (y.min() + .035)) - .016), sst(.003, 0, np.abs(y - (y.min() + .072)) - .004))

# ---------------------------------------------------------------- putting one part together at some triangle count
class Shop:
    def __init__(s, at, dens, faces): s.at, s.dens = at, dens; s.ch = {}; s.body = {}; s.baked = set(); s.faces = faces
    def field(s, k): 
        if k not in s.body: s.body[k] = collider(dict(hero=S_HERO, man=S_MAN, fem=S_FEM)[k])
        return s.body[k]
    def garment(s, g, n, who, cutf=None):
        G = cache('g_' + g); R, y1, y0, sl, kind, opt, mode, slot = GAR[g]; half = G['half']; ch, pick = s.ch[g]; tgt = max(8, n // 2 if half else n); P, T, r = decimate(G['p'], G['t'], tgt, at=G['r'], planar=half)
        if half: P[np.abs(r[:, 0]) < 1e-4, 0] = 0; r[np.abs(r[:, 0]) < 1e-4, 0] = 0
        def lay(p, t, r):
            if half: M = mirror(dict(p=p, r=r, t=t)); nn = vnormals(M['p'], M['t'])[:len(p)]
            else: nn = vnormals(p, t)
            return part(p, t, SLOT[slot], KIND['cloth'], mode, ch, rest=r, pick=pick, n=nn)
        q = finish(s.at, lay(P, T, r), [s.field(who)], .9)
        if g not in s.baked: s.baked.add(g); hi = finish(s.at, lay(G['p'], G['t'], G['r']), [s.field(who)], 0.); o = dict(opt, hem=HEM.get(g, 0), slv=slvL(sl) if sl else 9); o.update(edge=ends); bake(s.at, ch, q, None, cloth(kind, **o), hi=hi)
        return s.twin(q) if half else q
    def twin(s, q):
        """The left half of a mirrored part."""
        f = V(-1, 1, 1); n = len(q['p']); o = dict(q); o['p'] = np.concatenate([q['p'], q['p'] * f]); o['n'] = np.concatenate([q['n'], q['n'] * f]); o['t'] = np.concatenate([q['t'], q['t'][:, ::-1] + n]); o['uv'] = np.concatenate([q['uv']] * 2); o['ao'] = np.concatenate([q['ao']] * 2); j = q['j'].astype(int); L = np.where(j < 5, j, np.where(j < 17, j + 12, j - 12)); o['j'] = np.concatenate([j, L]).astype(np.uint8); o['w'] = np.concatenate([q['w']] * 2); return o
    def head(s, k, n, sl=0):
        F, S = FACES[k]; p, t = raw('head', k); P, T, _ = decimate(p, t, n, imp=face_imp(p)); c = s.ch['head_' + k]; G = s.hf(k); q = finish(s.at, part(P, T, 0, 0, 'head', [c]), [G], .8)
        if 'h' + k not in s.baked: s.baked.add('h' + k); bake(s.at, [c], q, on_field(lambda P: f_bust(P, F, S, True)), paint_face(F, G, grey=1. if F.old else 0.))
        return q
    def hf(s, k):
        if 'f' + k not in s.body: F, S = FACES[k]; G = Grid((-.16, 1.28, -.155), (.16, 1.76, .155), .0032); s.body['f' + k] = (G.eval(lambda P: f_bust(P, F, S)), G)
        return s.body['f' + k]
    def hair(s, k, n, kind='hair'):
        F, S = FACES[k]
        if kind == 'beard': # the jaw of the head itself, pushed out: as light as the head and never ragged
            p, t = raw('head', k); P, T, _ = decimate(p, t, max(60, n * 4), imp=face_imp(p)); m = lambda q: f_beard(pts(q), F, 0 * q[:, 0])[1]; P, T = cut(P, T, lambda q: m(q) - .0002); P = P + vnormals(P, T) * (.0012 + .0062 * sst(0, .010, m(P)))[:, None]
        else: p, t = raw(kind, k); P, T, _ = decimate(p, t, n)
        c = s.ch[f'{kind}_{k}']; fn = (lambda P: f_hair(P, F)) if kind == 'hair' else (lambda P: f_beard(P, F, f_head(P, F))[0]); q = finish(s.at, part(P, T, 1, 1, 'head', [c]), [s.hf(k)], .5)
        if kind + k not in s.baked: s.baked.add(kind + k); bake(s.at, [c], q, on_field(lambda P: fn(P) - .0011 * flow(P, F.seed)) if kind == 'hair' else (lambda P, N, R: (P, N)), paint_hair(F))
        return q
    def arms(s, k, n, sl):
        p, t = raw('arm', k); L = slvL(sl) if sl else 0; p, t = cut(p, t, lambda q: along(q) - (L - .045)); imp = np.where(along(p) > UL + FL - .02, 6., 1.); P, T, _ = decimate(p, t, n // 2, imp=imp); c = s.ch['arm_' + k]; q = finish(s.at, part(P, T, 0, 0, 'hand', [c]), [s.field(k)], .6)
        if 'a' + k not in s.baked:
            s.baked.add('a' + k); pf, tf = raw('arm', k); pf, tf, _ = decimate(pf, tf, 6000); S = dict(hero=S_HERO, man=S_MAN, fem=S_FEM)[k]; fl = finish(s.at, part(pf, tf, 0, 0, 'hand', [c]), [s.field(k)], .6); bake(s.at, [c], fl, on_field(lambda P: f_arm(P, S.arm)), hands(k == 'hero'))
        return s.twin(q)
    def shoe(s, k, n):
        p, t = raw('shoe', k); P, T, _ = decimate(p, t, max(8, n // 2)); c = s.ch['shoe_' + k]; q = finish(s.at, part(P, T, 0 if k == 'foot' else 5, 0 if k == 'foot' else 3, 'shoe', [c]), [s.field('man')], 0.)
        if 's' + k not in s.baked: s.baked.add('s' + k); f = dict(foot=f_foot, sandal=f_sandal, sneaker=f_sneaker, loafer=f_loafer)[k]; bake(s.at, [c], q, on_field(f), feet if k == 'foot' else shoe(k))
        return s.twin(q)
    # ---- small modelled things
    def solid(s, fn, lo, hi, h, n, slot, kind, mode, paint=None, prop=0, bone=None, name='misc', keep=None):
        p, t, _ = field_mesh(fn, lo, hi, h, keep=keep); P, T, _ = decimate(p, t, n); N = vnormals(P, T); x, y, w, hh = s.at.rect['misc']; o = dict(p=P, n=N, t=T, uv=np.full((len(P), 2), 0.) + [(x + w / 2) / s.at.W, (y + hh / 2) / s.at.H], slot=SLOT[slot] if isinstance(slot, str) else slot(P), kind=KIND[kind] if isinstance(kind, str) else kind(P), prop=prop, ao=np.ones(len(P)))
        if bone: j = np.zeros((len(P), 4), np.uint8); j[:, 0] = BI[bone]; w = np.zeros((len(P), 4)); w[:, 0] = 1; o['j'], o['w'] = j, w
        else: o['j'], o['w'] = weights(P, mode)
        return o
    def collar(s, g, lod, slot='top', stand=.030, fall=.044, open_=.30):
        """Shirt collar built on the real edge of the neck hole."""
        G = cache('g_' + g); G = mirror(G) if G['half'] else G; bv = border(G['t']) if False else None; e = np.concatenate([G['t'][:, [0, 1]], G['t'][:, [1, 2]], G['t'][:, [2, 0]]]); u, c = np.unique(np.sort(e, 1), axis=0, return_counts=True); b = np.unique(u[c == 1]); q = G['p'][b]; q = q[(q[:, 1] > 1.36) & (np.hypot(q[:, 0], q[:, 2] - .02) < .16)]
        th = np.arctan2(q[:, 0], -(q[:, 2] - .022)); o = np.argsort(th); th, q = th[o], q[o]; rr = np.hypot(q[:, 0], q[:, 2] - .022); nseg = [26, 12, 7][lod]; a = np.linspace(open_ * .55, 2 * np.pi - open_ * .55, nseg + 1); aw = (a + np.pi) % (2 * np.pi) - np.pi; W = lambda v: np.interp(aw, np.concatenate([th - 2 * np.pi, th, th + 2 * np.pi]), np.concatenate([v] * 3)); r, y = W(rr), W(q[:, 1]); r, y = ndimage.gaussian_filter1d(r, 1.), ndimage.gaussian_filter1d(y, 1.)
        fr = np.exp(-((np.minimum(a, 2 * np.pi - a)) / .55) ** 2); dirs = np.stack([np.sin(a), 0 * a, -np.cos(a)], 1); C = V(0, 0, .022); prof = [(-.004, -.006), (-.008, stand), (.004, stand + .004), (.016 + .006, stand * .35), (.024, stand - fall)]; X = []
        for i, (dr, dy) in enumerate(prof): k = 1 if i < 3 else 1 + .35 * fr; X.append(C + dirs * (r + dr + (.010 * fr if i == 4 else 0))[:, None] + np.stack([0 * a, y + np.where(i < 3, dy, stand + (dy - stand) * k), 0 * a], 1))
        P = np.concatenate(X); m = nseg + 1; T = []
        for i in range(len(prof) - 1):
            for k in range(nseg): A, B, C2, D = i * m + k, i * m + k + 1, (i + 1) * m + k + 1, (i + 1) * m + k; T += [[A, C2, B], [A, D, C2]]
        T = np.array(T); N = vnormals(P, T); x, yy, w, hh = s.at.rect['misc']; met = np.stack([np.repeat([a], len(prof), 0).ravel() * .07, np.repeat(np.arange(len(prof)), m) * .02], 1) * s.dens; uv = np.stack([(x + 2 + met[:, 0] % (w - 4)) / s.at.W, (yy + 2 + met[:, 1] % (hh - 4)) / s.at.H], 1); j, wt = weights(P, 'torso', rest=np.where(np.abs(P) >= 0, P * [.5, 1, 1], P)); return dict(p=P, n=N, t=T, uv=uv, slot=SLOT[slot], kind=KIND['cloth'], prop=0, ao=np.repeat([.6, .75, 1, .95, .9], m), j=j, w=wt)

# ---------------------------------------------------------------- hats and props
def f_cap(P, F): return np.maximum(f_skull(P, F) - .0110, 1.676 - P[1]) # knitted prayer-style cap, plain
def f_peak(P, F):
    x, y, z = P; crown = ell(P, (0, 1.742, .012), (.118, .030, .128)); band = np.maximum(f_skull(P, F) - .0140, np.maximum(1.683 - y, y - 1.742)); d = smin(crown, band, .012); vis = np.maximum(np.maximum(np.abs(y - 1.688 - (z + .09) * .45) - .0040, np.sqrt((x / .074) ** 2 + ((z + .080) / .075) ** 2) * .07 - .07), z + .070); return np.minimum(d, vis)
def f_phone(P): R = np.stack([PALM, HD, RADIAL], 1); return rbox(P, WR + HD * .085 + PALM * .030, (.0045, .074, .036), .004, R)
def f_cup(P): c = WR + HD * .088 + PALM * .034; x, y, z = P; r = np.hypot(x - c[0], z - c[2]); return np.maximum(r - .024 - (y - c[1]) * .06, np.abs(y - c[1]) - .034)

WHO = { # model: face, hair ('hair', None), extras, sleeve owner, clothes
    'man_shirt': ('man', 'man', ['shirt', 'trouser'], 'sandal', {'collar': 'shirt'}), 'man_tee': ('beard', 'man', ['tee', 'trouser'], 'sneaker', {'nobeard': 1}), 'man_panjabi': ('beard', 'man', ['panjabi', 'pyjama'], 'sandal', {'beard': 1, 'cap': 1}), 'puller': ('man', 'man', ['vest', 'lungi', 'gamcha'], 'sandal', {}), 'old_man': ('old', 'man', ['panjabi', 'pyjama'], 'sandal', {'beard': 1, 'cap': 1}),
    'labourer': ('beard', 'man', ['shirt', 'lungi', 'gamcha'], 'sandal', {'collar': 'shirt'}), 'office': ('man', 'man', ['fshirt', 'trouser'], 'loafer', {'collar': 'fshirt'}), 'woman_salwar': ('fem', 'fem', ['kameez', 'salwar', 'orna'], 'sandal', {'braid': 1}), 'woman_sari': ('fem', 'fem', ['blouse', 'sari', 'pallu'], 'sandal', {'bun': 1}), 'woman_burqa': ('fem', 'fem', ['gown', 'hijab'], 'sandal', {'nohair': 1}), 'woman_kurti': ('fem', 'fem', ['kurti', 'fjeans'], 'sandal', {'braid': 1}),
    'police': ('man', 'man', ['fshirt', 'trouser'], 'loafer', {'collar': 'fshirt', 'peak': 1, 'uniform': 1}), 'traffic': ('beard', 'man', ['fshirt', 'trouser'], 'loafer', {'collar': 'fshirt', 'peak': 1, 'uniform': 1}), 'tea_seller': ('beard', 'man', ['tee', 'lungi', 'gamcha'], 'sandal', {})}
HEROES = {'hero_tee': (['h_tee', 'h_jeans'], 'sneaker', {}), 'hero_shirt': (['h_shirt', 'h_trouser', 'h_gamcha'], 'sandal', {'collar': 'h_shirt'}), 'hero_panjabi': (['h_panjabi', 'h_pyjama'], 'sandal', {}), 'hero_hoodie': (['h_hoodie', 'h_jeans'], 'sneaker', {'hood': 1})}
#        head hair arms top bottom scarf foot shoe extra
BUD = [(900, 420, 620, 860, 520, 420, 220, 260, 160), (150, 60, 130, 210, 130, 90, 40, 60, 40), (34, 14, 24, 40, 30, 14, 0, 16, 12)]; HBUD = (3600, 1700, 2600, 3600, 2600, 1500, 700, 1100, 500)
ORDER = {'top': 3, 'alt': 3, 'bot': 4, 'scarf': 5}
def person(s, face, armk, gs, shoe_, ex, B, lod, hero=False):
    F = FACES[face][0]; q = [s.head(face, B[0])]; hk = face if face in ('hero', 'fem', 'old') else ('man' if face == 'man' else 'beard'); sl = next((GAR[g][3] for g in gs if GAR[g][3]), None)
    if not ex.get('nohair'): q.append(s.hair(hk, B[1]))
    if ex.get('beard'): q.append(s.hair(face, max(10, B[1] // 2), 'beard'))
    q.append(s.arms(armk, B[2], sl)); 
    for g in gs: q.append(s.garment(g, B[ORDER.get(GAR[g][7], 3)] if g != 'pallu' else B[5] * 2, armk))
    if shoe_ == 'sandal' and B[6]: q.append(s.shoe('foot', B[6]))
    q.append(s.shoe(shoe_, B[7]))
    if ex.get('collar'): q.append(s.collar(ex['collar'], lod))
    if ex.get('cap'): q.append(s.solid(lambda P: f_cap(P, F), (-.11, 1.65, -.12), (.11, 1.77, .13), .0045, B[8], 'white', 'cloth', 'head'))
    if ex.get('peak'): q.append(s.solid(lambda P: f_peak(P, F), (-.14, 1.64, -.17), (.14, 1.79, .15), .0045, B[8] * 2, lambda P: np.where((P[:, 1] < 1.722) & (P[:, 2] > -.078), 4, 3), lambda P: np.where(P[:, 2] < -.078, 3, 2), 'head'))
    if ex.get('bun'): q.append(s.solid(lambda P: ell(P, (0, 1.628, .125), (.036, .034, .030)), (-.05, 1.58, .08), (.05, 1.68, .17), .005, max(8, B[8] // 2), 'hair', 'hair', 'head'))
    if ex.get('braid'): q.append(s.solid(lambda P: limb(P, (0, 1.600, .098), (.012, 1.215, .150), [.020, .023, .021, .017, .010]) - .0022 * np.sin(P[1] * 210 + np.sign(P[0]) * 1.2), (-.05, 1.18, .05), (.06, 1.64, .20), .005, B[8], 'hair', 'hair', 'torso'))
    if ex.get('hood'): q.append(s.solid(lambda P: np.maximum(np.abs(ell(P, (0, 1.452, .088), (.105, .062, .066)) - .0) - .009, f_head(P, F) * -1 + .012), (-.13, 1.36, -.02), (.13, 1.54, .18), .005, B[8], 'top', 'cloth', 'torso'))
    if lod == 0 and not hero: q += [s.solid(f_phone, (.44, .76, -.16), (.68, .98, .06), .0045, 60, 'bot', 'glass', '', prop=1, bone='handR'), s.solid(f_cup, (.44, .76, -.16), (.68, .98, .06), .0045, 70, 'white', 'glass', '', prop=2, bone='handR')]
    return q
def layout(s, faces, hairs, beards, arms, gs, shoes, hw, hh, extra_dens=1.):
    items = [('misc', 96, 96)]
    def reg(c): items.append((c.name,) + tuple(c.px()))
    for k in faces: s.ch['head_' + k] = ch_bust('head_' + k, hw, hh); reg(s.ch['head_' + k])
    for k in hairs: s.ch['hair_' + k] = ch_head('hair_' + k, int(hw * .62), int(hh * .50)); reg(s.ch['hair_' + k])
    for k in beards: s.ch['beard_' + k] = ch_head('beard_' + k, int(hw * .5), int(hh * .45)); reg(s.ch['beard_' + k])
    for k in arms: s.ch['arm_' + k] = ch_sleeve('arm_' + k, s.dens * 1.25, .047, UL + FL + .20); reg(s.ch['arm_' + k])
    for k in shoes: s.ch['shoe_' + k] = ch_shoe('shoe_' + k, s.dens * 1.1); reg(s.ch['shoe_' + k])
    for g in gs:
        s.ch[g] = charts_of(g, s.dens)
        for c in s.ch[g][0]: reg(c)
    h = s.at.plan(items); say('atlas height used', h, 'of', s.at.H); x, y, w, hh2 = s.at.rect['misc']; s.at.A[y:y + hh2, x:x + w] = [.5, .5, .5, 0]
def crowd():
    at = Atlas(2048, 2048, 370); s = Shop(at, 370, None); gs = sorted({g for v in WHO.values() for g in v[2]}); layout(s, ['man', 'beard', 'old', 'fem'], ['man', 'beard', 'old', 'fem'], ['beard', 'old'], ['man', 'fem'], gs, ['foot', 'sandal', 'sneaker', 'loafer'], 440, 430); M = {}
    for nm, (face, hk, g, sh, ex) in WHO.items(): armk = 'fem' if face == 'fem' else 'man'; M[nm] = [person(s, face, armk, g, sh, ex, BUD[l], l) for l in range(3)]; say(nm, [sum(len(q['t']) for q in L) for L in M[nm]])
    pickle.dump((M, at.rect, at.W, at.H, 370), open(f'{CACHE}/crowd.pkl', 'wb')); at_save(at, 'people')
def hero():
    at = Atlas(2048, 2304, 540); s = Shop(at, 540, None); gs = sorted({g for v in HEROES.values() for g in v[0]}); layout(s, ['hero'], ['hero'], [], ['hero'], gs, ['foot', 'sandal', 'sneaker'], 860, 760); M = {}
    for nm, (g, sh, ex) in HEROES.items(): M[nm] = [person(s, 'hero', 'hero', g, sh, ex, HBUD, 0, True), person(s, 'hero', 'hero', g, sh, ex, tuple(int(b / 2.8) for b in HBUD), 1, True)]; say(nm, [sum(len(q['t']) for q in L) for L in M[nm]])
    pickle.dump((M, at.rect, at.W, at.H, 540), open(f'{CACHE}/hero.pkl', 'wb')); at_save(at, 'people_hero')
def at_save(at, name): say(name, save_atlas(at, name, OUT_T), 'KB')
def pack():
    L = Lib(); (M, _, W, H, d), (M2, _, W2, H2, d2) = (pickle.load(open(f'{CACHE}/{k}.pkl', 'rb')) for k in ('crowd', 'hero'))
    for m in (M, M2):
        for nm, lods in m.items(): L.models[nm] = dict(lods=[L.add(q) for q in lods])
    n = L.write(OUT_M + '/people.dhk', dict(metre=[W / d, H / d], heroMetre=[W2 / d2, H2 / d2])); say('people.dhk', n // 1024, 'KB', L.nv, 'verts')
if __name__ == '__main__': dict(parts=parts, crowd=crowd, hero=hero, pack=pack)[STAGE](); say('done')
