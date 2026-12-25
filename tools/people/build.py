"""Bodies and simulated clothes, one pickle each in the cache folder.   python build.py <cache dir> sims [garment@body ...] [-f]
Needs MH_DIR (see mh.py) and <cache dir>/pose.json (node pose.mjs <cache dir>/pose.json)."""
import sys, os, time, pickle, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from garments import *
from body import *
from shoes import f_sneaker, f_loafer
from human import *
import mh
from scipy.spatial import cKDTree
CACHE = sys.argv[1] if len(sys.argv) > 1 else '.'; T0 = time.time(); FORCE = '-f' in sys.argv
def say(*a): print(f'{time.time() - T0:6.1f}s', *a, flush=True)
def cache(name, fn=None):
    p = f'{CACHE}/{name}.pkl'
    if fn is None or (os.path.exists(p) and not FORCE): return pickle.load(open(p, 'rb'))
    v = fn(); pickle.dump(v, open(p, 'wb')); say('made', name); return v
# ---------------------------------------------------------------- who there is. race: asian, african, caucasian shapes mixed
F_ = dict(male=0., race=(.32, .16, .52))
BODIES = dict(hero=dict(muscle=.62, weight=.40), slim=dict(muscle=.48, weight=.34), man=dict(muscle=.45, weight=.58, old=.15), heavy=dict(muscle=.42, weight=.80, old=.30), thin=dict(muscle=.60, weight=.18, old=.25), old=dict(muscle=.30, weight=.46, old=.85),
    fem=dict(F_, muscle=.42, weight=.46), femslim=dict(F_, muscle=.42, weight=.34), femb=dict(F_, muscle=.40, weight=.70, old=.35))
DX = lambda b: .008 if b.startswith('fem') else -.006
_b = {}
def body(k):
    if k not in _b: _b[k] = cache('b_' + k, lambda: Body(BODIES[k], np.array(json.load(open(CACHE + '/pose.json'))['stand']).reshape(-1, 12), DX(k)))
    return _b[k]
def shod(k, foot): # the body with shoes on: trousers break over them
    b = body(k); return np.minimum(np.minimum(b.H, b.G.eval(foot)), b.G.eval(lambda P: P[1] - .010 + 0 * P[0] + 0 * P[2])), b.G
FULL = lambda P: limb(mir(P), (.095, .050, .034), (.095, .116, .034), [.0440, .0425, .0425]) # shoes are filled while cloth hangs over them
SHOE = dict(sneaker=lambda P: np.minimum(f_sneaker(P), FULL(P)), loafer=f_loafer, sandal=lambda P: f_sandal(P))
def sims(which):
    want = lambda n: not which or n in which or n.split('@')[0] in which or '@' + n.split('@')[1] in which
    def add(n, fn):
        if want(n): cache('g_' + n, lambda: fn(n.split('@')[1], body(n.split('@')[1])))
    g = g_ = lambda n: cache('g_' + n)
    def on(k, foot, *gs):
        f = shod(k, SHOE[foot])
        for q in gs: f = layer(f, g(q + '@' + k))
        return f
    H = dict(half=True, h=.0085); HH = dict(half=True, h=.0075)
    # hero: whole garments, so that the two sides differ
    add('h_jeans@hero', lambda k, b: legs(b, on(k, 'sneaker'), ease=(.006, .007, .008, .008), fit=(.082, .070, .059, .056, .057), hem=.078, sv=1.004, **HH))
    add('h_trouser@hero', lambda k, b: legs(b, on(k, 'sandal'), ease=(.009, .012, .014, .014), fit=(.086, .076, .068, .064, .062), hem=.050, sv=1.004, **HH))
    add('h_pyjama@hero', lambda k, b: legs(b, on(k, 'sandal'), ease=(.014, .024, .030, .026), fit=(.090, .086, .078, .070, .062), hem=.065, sh=1.05, sv=1.006, **HH))
    add('h_tee@hero', lambda k, b: top(b, on(k, 'sneaker', 'h_jeans'), ease=.010, hem=.875, boxy=.86, slv=.60, sr=(.050, .058, .061), neck=.068, nfront=.10, sh=1.03, sv=1.02, arm=(1.03, 1.03), h=.0075))
    add('h_shirt@hero', lambda k, b: top(b, on(k, 'sandal', 'h_trouser'), ease=.013, hem=.850, curve=.030, boxy=.82, slv=1.10, sr=(.052, .061, .057, .053, .052, .052), neck=.062, nfront=.35, sh=1.04, sv=1.01, arm=(1.05, 1.05), h=.0075))
    add('h_panjabi@hero', lambda k, b: top(b, on(k, 'sandal', 'h_pyjama'), ease=.020, hem=.50, flare=.075, slv=1.84, sr=(.053, .062, .056, .054, .050, .046), neck=.056, stand=.018, sh=1.05, sv=1.005, arm=(1.05, 1.02), h=.0085))
    add('h_hoodie@hero', lambda k, b: top(b, on(k, 'sneaker', 'h_jeans'), ease=.019, hem=.872, boxy=.86, slv=1.85, sr=(.055, .064, .059, .055, .049, .039), neck=.066, sh=1.03, sv=1.0, arm=(1.03, .985), cuff=1, h=.0085, stiff=(.040, .97, 2e-7)))
    # men in the crowd: half garments, mirrored
    for k in ('man', 'heavy', 'slim'): add(f'trouser@{k}', lambda k, b: legs(b, on(k, 'loafer'), ease=(.009, .012, .014, .014), fit=(.086, .076, .067, .063, .060), hem=.052, sv=1.006, **H))
    add('jeans@slim', lambda k, b: legs(b, on(k, 'sneaker'), ease=(.006, .008, .009, .009), fit=(.082, .070, .060, .057, .057), hem=.075, sv=1.006, **H))
    for k in ('heavy', 'old'): add(f'pyjama@{k}', lambda k, b: legs(b, on(k, 'sandal'), ease=(.016, .028, .036, .030), fit=(.092, .090, .082, .074, .066), hem=.070, sh=1.06, sv=1.006, **H))
    for k in ('thin', 'heavy'): add(f'lungi@{k}', lambda k, b: skirt(b, on(k, 'sandal'), hem=.17, sh=1.28, h=.0095, half=True))
    add('shirt@man', lambda k, b: top(b, on(k, 'loafer', 'trouser'), ease=.013, hem=.845, curve=.024, boxy=.80, slv=.76, sr=(.050, .058, .062), neck=.066, nfront=.22, sh=1.04, sv=1.02, arm=(1.05, 1.03), **H))
    add('shirt@thin', lambda k, b: top(b, on(k, 'sandal', 'lungi'), ease=.016, hem=.840, curve=.022, boxy=.86, slv=.80, sr=(.050, .062, .067), neck=.066, nfront=.30, sh=1.05, sv=1.02, arm=(1.05, 1.03), **H))
    add('tee@slim', lambda k, b: top(b, on(k, 'sneaker', 'jeans'), ease=.011, hem=.875, boxy=.86, slv=.62, sr=(.050, .058, .062), neck=.068, nfront=.08, sh=1.03, sv=1.02, arm=(1.03, 1.03), **H)); add('tee@heavy', lambda k, b: top(b, on(k, 'sandal', 'lungi'), ease=.012, hem=.875, slv=.66, sr=(.052, .062, .066), neck=.070, nfront=.10, sh=1.03, sv=1.02, arm=(1.03, 1.03), **H))
    for k in ('man', 'heavy', 'slim'): add(f'fshirt@{k}', lambda k, b: top(b, on(k, 'loafer', 'trouser'), ease=.007, hem=.965, tuck=1, boxy=.62, slv=1.84, sr=(.051, .059, .053, .049, .045, .038), neck=.062, sh=1.01, sv=.955, arm=(1.02, .975), cuff=1, **H))
    for k in ('heavy', 'old'): add(f'panjabi@{k}', lambda k, b: top(b, on(k, 'sandal', 'pyjama'), ease=.020, hem=.46, flare=.075, slv=1.84, sr=(.053, .063, .059, .056, .053, .050), neck=.056, stand=.018, sh=1.05, sv=1.005, arm=(1.05, 1.02), half=True, h=.0095))
    add('vest@thin', lambda k, b: top(b, on(k, 'sandal', 'lungi'), ease=.008, hem=.875, slv=.10, sr=(.050, .054, .056), neck=.078, nfront=.30, sh=1.03, sv=1.0, mode='vest', **H))
    # women
    add('salwar@fem', lambda k, b: legs(b, on(k, 'sandal'), ease=(.018, .034, .040, .014), fit=(.094, .094, .086, .072, .050), hem=.080, sh=1.08, sv=1.01, **H)); add('fjeans@femslim', lambda k, b: legs(b, on(k, 'sandal'), ease=(.005, .006, .006, .008), fit=(.080, .066, .053, .046, .043), hem=.075, sh=1.02, sv=1.012, **H)); add('sari@femb', lambda k, b: skirt(b, on(k, 'sandal'), hem=.050, waist=1.02, rx=.205, rz=.180, sh=1.30, half=True, h=.0095))
    add('kameez@fem', lambda k, b: top(b, on(k, 'sandal', 'salwar'), ease=.012, hem=.54, flare=.085, boxy=.80, slv=1.45, sr=(.046, .053, .050, .048, .046, .046), neck=.068, nfront=.20, sh=1.05, sv=1.01, arm=(1.05, 1.06), half=True, h=.0095)); add('kurti@femslim', lambda k, b: top(b, on(k, 'sandal', 'fjeans'), ease=.011, hem=.64, flare=.065, boxy=.80, slv=1.50, sr=(.046, .052, .049, .047, .045, .044), neck=.070, nfront=.25, sh=1.04, sv=1.01, arm=(1.05, 1.06), half=True, h=.0095))
    add('blouse@femb', lambda k, b: top(b, None, ease=.006, hem=1.115, boxy=0., slv=.60, sr=(.046, .052, .052), neck=.076, nfront=.20, sh=1.01, sv=1.01, **H)); add('gown@femb', lambda k, b: top(b, on(k, 'sandal'), ease=.024, hem=.115, flare=.080, boxy=.92, slv=1.88, sr=(.056, .068, .066, .064, .066, .070), neck=.056, stand=.006, sh=1.07, sv=.985, arm=(1.08, 1.02), half=True, h=.0105))
    # loose pieces over the clothes
    def orna(k, b):
        base = lambda P: np.maximum(b.trunk(P), P[1] - 1.50) - .026
        def keep(p):
            ax, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; f = np.minimum(y - 1.185 - 3.0 * ax ** 2, 1.330 + 3.4 * np.maximum(ax - .022, 0) - y); r = np.minimum(np.minimum(ax - .050, .160 - ax), y - .80); s = sst(-.02, .035, z); return np.minimum(np.minimum(f * (1 - s) + np.minimum(ax - .050, .160 - ax) * s, np.where(z > .0, r, 1)), .158 - ax)
        return sheet(base, keep, (-.24, .74, -.26), (.24, 1.56, .24), b, on(k, 'sandal', 'kameez'), sh=1.26, sv=1.03, half=True, pin=lambda p: (p[:, 1] > 1.44), h=.0085)
    def from_blender(name, over):
        """A scarf that Blender has draped over the clothed body (drape_blender.py), brought back to the bind pose together with the garment it lies on."""
        def f(k, b):
            z = np.load(os.path.dirname(os.path.abspath(__file__)) + f'/drape_{name}.npz'); nv, nu = z['n']; x = z['x'].astype(float); q = np.arange(nv * nu).reshape(nv, nu); t = np.stack([q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[:-1, :-1], q[1:, 1:], q[1:, :-1]], 2).reshape(-1, 3); x = smooth(x, t, 4, .5); g = mirror(g_(over + '@' + k)) if g_(over + '@' + k)['half'] else g_(over + '@' + k)
            j, w = weights(g['r'], 'torso', rest=g['r']); d, i = cKDTree(g['x']).query(x, k=6); a = 1 / (d + .01) ** 2; a /= a.sum(1, keepdims=True); M = np.zeros((len(x), NB)); [np.add.at(M, (np.arange(len(x))[:, None], j[i[:, e]].astype(int)), w[i[:, e]] * a[:, e:e + 1]) for e in range(6)]; M[:, [BI[a + sd] for a in ('arm', 'fore', 'twist', 'hand') for sd in 'RL']] = 0; M[:, 2] += 1e-3; M /= M.sum(1, keepdims=True); jj, ww = top4(M); # it hangs from the shoulders, not from the arms
            p = unpose(x, jj, ww, b.pal)
            u, v = np.meshgrid(np.linspace(0, z['size'][0], nu), np.linspace(0, z['size'][1], nv)); return dict(r=p, p=p, x=x, t=t, half=False, c=np.stack([u.ravel(), v.ravel(), 0 * u.ravel()], 1), j=jj, w=ww)
        return f
    add('orna@fem', from_blender('orna', 'kameez'))
    def pallu(k, b):
        base = lambda P: np.maximum(b.trunk(P), P[1] - 1.50) - .024
        def keep(p):
            x, y, z = p.T; d = (y - .960 - (.165 - x) * 1.82) / 2.077; f = np.minimum(d + .135, .085 - d); r = np.minimum(np.minimum(-.030 - x, x + .185), y - .66); s = sst(-.01, .03, z); return np.minimum(np.where((y > 1.20) & (x < -.150), -.150 - .0 + 0 * x + (x + .150) * 0 - .01, 9), np.minimum(np.where(z < .02, f * (1 - s) + np.minimum(-.030 - x, x + .185) * s, r), y - .66))
        return sheet(base, keep, (-.26, .58, -.28), (.26, 1.56, .26), b, on(k, 'sandal', 'blouse', 'sari'), sh=1.16, sv=1.01, pin=lambda p: (p[:, 1] > 1.42) | ((p[:, 0] > .13) & (p[:, 1] < 1.0)), h=.0085)
    add('pallu@femb', pallu)
    def gamcha(on_): return roll([(0, 1.462, .110), (.050, 1.466, .085), (.088, 1.440, .020), (.086, 1.395, -.070), (.076, 1.290, -.13), (.070, 1.170, -.14), (.074, 1.040, -.14)], on_, [.030, .030, .029, .034, .043, .052, .058], [.012, .012, .011, .009, .007, .0055, .0045])
    bind = lambda k, gs: layer((body(k).A, body(k).G), dict(g(gs + '@' + k), x=g(gs + '@' + k)['p']))
    add('gamcha@thin', lambda k, b: gamcha(bind(k, 'shirt'))); add('gamcha@heavy', lambda k, b: gamcha(bind(k, 'tee'))); add('h_gamcha@hero', lambda k, b: gamcha(bind(k, 'h_shirt')))
    def hijab(k, b, y0, gs):
        A = b.A; sk = ndimage.distance_transform_edt; r = .038 / b.G.h; X = b.G.P[1] > 1.36; head = np.where(X, A, .1); big = sk(head > .0) > r; closed = -(sk(~(~big)) - 0) if 0 else sk(big) * 0; out = sk(~big) # distance outside the swollen head
        fld = (r - 0) * b.G.h * 0 + np.where(big, sk(big) * b.G.h, -sk(~big) * b.G.h) + .038; fld = ndimage.gaussian_filter(fld.astype(f32), 1.) # closed head: ears, nose and chin hollow filled
        f = lambda P: sample(fld, b.G, np.stack([np.broadcast_to(a, np.broadcast_shapes(*[np.shape(c) for c in P])).ravel() for a in P], 1)).reshape(np.broadcast_shapes(*[np.shape(c) for c in P]))
        base = lambda P: smin(f(P) - .010, loft(P, [1.10, 1.20, 1.30, 1.38, 1.44, 1.50, 1.56], [.215, .205, .185, .150, .110, .085, .070], [.165, .158, .140, .122, .102, .088, .080], cz=[-.01, -.01, -.006, .0, .004, .002, -.006], n=2.1), .030)
        ey = 1.592; ox = lambda p: (np.sqrt((p[:, 0] / .0580) ** 2 + ((p[:, 1] - ey) / np.where(p[:, 1] > ey, .064, .090)) ** 2) - 1) * .056
        def keep(p): z = p[:, 2]; return np.minimum(np.minimum(np.where(z < -.02, ox(p), .05), .152 - np.abs(p[:, 0]) + .3 * np.maximum(1.42 - p[:, 1], 0) * 0), p[:, 1] - (y0 + 3.2 * p[:, 0] ** 2 + .02 * sst(0, .1, z)))
        return sheet(base, keep, (-.26, 1.08, -.24), (.26, 1.80, .24), b, on(k, 'sandal', *gs), sh=1.05, sv=1.03, half=True, h=.0065, mode='head', pin=lambda p: (p[:, 2] < -.015) & (np.abs(ox(p)) < .008) | (p[:, 1] > 1.70))
    add('hijab@femb', lambda k, b: hijab(k, b, 1.250, ['gown'])); add('hijab@fem', lambda k, b: hijab(k, b, 1.285, ['kameez']))
if len(sys.argv) > 2 and sys.argv[2] == 'sims': sims([a for a in sys.argv[3:] if a[0] != '-']); say('sims done'); sys.exit()
