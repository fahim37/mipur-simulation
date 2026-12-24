"""Builds assets/models/people.dhk and assets/textures/people_*.webp.   python build.py <cache dir> [stage ...]
Stages are cached as .npz so that every command stays short; 'pack' puts them together."""
import sys, os, time, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from meshkit import *
from skel import *
from body import *
from bake import *
CACHE = sys.argv[1] if len(sys.argv) > 1 else '.'; T0 = time.time()
def say(*a): print(f'{time.time() - T0:6.1f}s', *a, flush=True)
SLOT = dict(skin=0, hair=1, top=2, bot=3, scarf=4, shoe=5, alt=6, white=7); KIND = dict(skin=0, hair=1, cloth=2, leather=3, eye=4, metal=5, glass=6, plain=7)

def field_mesh(fn, lo, hi, h, keep=None):
    G = Grid(lo, hi, h); A = G.eval(fn); p, t = nets(A, G); p = p - grad(A, G, p) * sample(A, G, p)[:, None]
    if keep is not None: p, t = cut(p, t, keep)
    return p, t, (A, G)

# ---------------------------------------------------------------- parts. A part is one mesh with its charts; finish() gives it normals, uv, weights and occlusion
def part(p, t, slot, kind, mode, charts, rest=None, pick=None, n=None, prop=0, ao=None): return dict(p=p, t=t, slot=slot, kind=kind, mode=mode, charts=charts, r=p if rest is None else rest, pick=pick, n=n, prop=prop, ao=ao)
def finish(at, q, fields, aok=1.0):
    """uv, normals, weights, occlusion: ready to pack. fields: distance fields that throw occlusion on it."""
    p, t = q['p'], q['t']; n = vnormals(p, t) if q['n'] is None else q['n']; pn = np.concatenate([q['r'], n], 1); vi, t2, reg, uv = assign(q['r'], n, t, q['charts'], q['pick']); px = np.zeros_like(uv)
    for c, ch in enumerate(q['charts']): m = reg == c; px[m] = px_head(at, ch, uv[m]) if hasattr(ch, 'size') else to_px(at, [ch], np.zeros(m.sum(), int), uv[m])
    o = dict(p=p[vi], n=n[vi], t=t2, reg=reg, px=px, r=q['r'][vi], uv=px / [at.W, at.H], slot=q['slot'], kind=q['kind'], prop=q['prop']); j, w = weights(p, q['mode'], rest=q['r']); o['j'], o['w'] = j[vi], w[vi]; a = ao_fields(fields, p, n, k=aok) if q['ao'] is None else q['ao']; o['ao'] = a[vi]; return o
class Lib:
    def __init__(s): s.V = {k: [] for k in ('pos', 'nrm', 'uv', 'mat', 'joints', 'weights')}; s.I = []; s.nv = s.ni = 0; s.models = {}; s.lo, s.hi = np.array([-1., -.1, -1]), np.array([1., 2., 1.])
    def add(s, parts):
        n = 0; nv0, ni0 = s.nv, s.ni
        for q in parts:
            k = len(q['p']); s.V['pos'].append(np.clip((q['p'] - s.lo) / (s.hi - s.lo) * 65535 + .5, 0, 65535).astype(np.uint16)); s.V['nrm'].append(np.concatenate([np.round(norm(q['n']) * 127), np.zeros((k, 1))], 1).astype(np.int8)); s.V['uv'].append(np.clip(q['uv'] * 65535 + .5, 0, 65535).astype(np.uint16)); sl = np.broadcast_to(np.asarray(q['slot']), k); kd = np.broadcast_to(np.asarray(q['kind']), k)
            s.V['mat'].append(np.stack([sl, kd, np.round(np.clip(q['ao'], 0, 1) * 255), np.full(k, q['prop'])], 1).astype(np.uint8)); w = np.round(q['w'] * 255).astype(int); w[:, 0] += 255 - w.sum(1); s.V['joints'].append(q['j'].astype(np.uint8)); s.V['weights'].append(w.astype(np.uint8)); s.I.append((q['t'] + n).astype(np.uint16)); n += k; s.ni += q['t'].size
        s.nv += n; return dict(v0=nv0, nv=n, i0=ni0, ni=s.ni - ni0)
    def write(s, path, meta): 
        from dhk import write_dhk
        A = {k: np.concatenate(v).ravel() for k, v in s.V.items()}; A['idx'] = np.concatenate([i.ravel() for i in s.I]); return write_dhk(path, A, dict(meta, lo=s.lo.tolist(), hi=s.hi.tolist(), models=s.models, bones=[[n, p, *[round(float(v), 4) for v in h]] for n, p, h in BONES]))
def save_atlas(at, name, out, q=86):
    from PIL import Image
    im = Image.fromarray(np.round(np.clip(at.A, 0, 1) * 255).astype(np.uint8), 'RGBA'); im.save(f'{out}/{name}_a.webp', quality=q, method=6, exact=True); g = lambda a: np.round(np.clip(a, 0, 1) * 255).astype(np.uint8); half = lambda a: (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4
    top = np.concatenate([g(at.N[..., 0] * .5 + .5), g(at.N[..., 1] * .5 + .5)], 1); o = np.concatenate([g(half(at.O)), g(half(at.M)), np.full((at.H // 2, at.W), 128, np.uint8)], 1); Image.fromarray(np.concatenate([top, o]), 'L').save(f'{out}/{name}_n.webp', quality=q, method=6); return [os.path.getsize(f'{out}/{name}_{k}.webp') // 1024 for k in 'an']

from garments import *
import paint
from paint import cloth
# ---------------------------------------------------------------- bodies
S_HERO = Shape(chest=1.01, waist=.98, arm=1.0); S_MAN = Shape(chest=.98, waist=1.04, belly=.42, arm=.95, leg=.98); S_FEM = Shape(chest=.90, waist=.86, hip=1.02, depth=.95, bust=.92, arm=.84, leg=.95, butt=1.05)
F_HERO = Face(seed=1, stub=.55, neck=.95); F_MAN = Face(seed=2, wide=1.02, nose=1.10, jaw=1.06, stub=.40, lips=.95, cheek=1.1); F_BEARD = Face(seed=3, wide=.99, nose=1.06, jaw=1.02, stub=.5, brow=1.12); F_OLD = Face(seed=4, wide=.99, nose=1.12, jaw=1.0, old=1., stub=.3, lips=.8, open=.86, neck=.93); F_FEM = Face(seed=5, fem=1., wide=.965, nose=.90, jaw=.93, stub=0., lips=1.12, brow=.55, cheek=1.05, neck=.86, open=1.14)
def cache(name, fn=None):
    p = f'{CACHE}/{name}.pkl'
    if fn is None: return pickle.load(open(p, 'rb'))
    if not os.path.exists(p) or '-f' in sys.argv: v = fn(); pickle.dump(v, open(p, 'wb')); say('made', name); return v
    return pickle.load(open(p, 'rb'))
ARMF = lambda S: (lambda P: f_arm(P, S.arm))

# ---------------------------------------------------------------- simulated clothes, one pickle each
def sims(which):
    J = {}; want = lambda n: not which or n in which
    def add(n, fn): 
        if want(n): cache('g_' + n, fn)
    bodies = {}
    def B(k):
        if k not in bodies: S, foot = {'hero': (S_HERO, f_sneaker), 'herob': (S_HERO, f_sandal), 'man': (S_MAN, f_sandal), 'mans': (S_MAN, f_loafer), 'fem': (S_FEM, f_sandal)}[k]; bodies[k] = collider(S, foot=foot)
        return bodies[k]
    g = lambda n: cache('g_' + n)
    # hero: whole garments, so that the two sides differ
    add('h_jeans', lambda: legs(S_HERO, B('hero'), ease=(.008, .010, .014, .016), hem=.050, sv=1.055, h=.0075, half=True))
    add('h_trouser', lambda: legs(S_HERO, B('herob'), ease=(.012, .017, .024, .026), hem=.045, sv=1.035, h=.0075, half=True))
    add('h_pyjama', lambda: legs(S_HERO, B('herob'), ease=(.016, .026, .034, .030), hem=.050, sh=1.06, sv=1.05, h=.0075, half=True))
    add('h_tee', lambda: top(S_HERO, over(B('hero'), g('h_jeans')), ease=.017, hem=.862, slv=.62, sr=(.054, .064, .069), neck=.070, nfront=.10, sh=1.04, sv=1.03, arm=(1.03, 1.05), h=.0075))
    add('h_shirt', lambda: top(S_HERO, over(B('herob'), g('h_trouser')), ease=.022, hem=.835, curve=.030, slv=1.10, sr=(.056, .066, .062, .056, .055, .055), neck=.066, nfront=.35, sh=1.06, sv=1.035, arm=(1.05, 1.13), h=.0075))
    add('h_panjabi', lambda: top(S_HERO, over(B('herob'), g('h_pyjama')), ease=.024, hem=.50, flare=.095, slv=1.84, sr=(.056, .066, .060, .058, .054, .050), neck=.064, sh=1.07, sv=1.012, arm=(1.05, 1.10), h=.0085))
    add('h_hoodie', lambda: top(S_HERO, over(B('hero'), g('h_jeans')), ease=.032, hem=.862, slv=1.88, sr=(.062, .076, .072, .067, .058, .041), neck=.070, sh=1.06, sv=1.075, arm=(1.04, 1.15), cuff=1, h=.0085, bend=.002))
    # men in the crowd: half garments, mirrored
    H = dict(half=True, h=.0085); add('trouser', lambda: legs(S_MAN, B('mans'), ease=(.012, .017, .024, .027), hem=.045, sv=1.04, **H)); add('pyjama', lambda: legs(S_MAN, B('man'), ease=(.018, .032, .045, .040), hem=.055, sh=1.08, sv=1.04, **H)); add('lungi', lambda: skirt(S_MAN, B('man'), hem=.17, sh=1.32, h=.0095, half=True))
    add('shirt', lambda: top(S_MAN, over(B('man'), g('lungi')), ease=.024, hem=.835, curve=.022, slv=.78, sr=(.056, .070, .074), neck=.066, nfront=.22, sh=1.06, sv=1.02, arm=(1.05, 1.04), **H)); add('tee', lambda: top(S_MAN, over(B('mans'), g('trouser')), ease=.018, hem=.862, slv=.62, sr=(.054, .064, .069), neck=.070, nfront=.08, sh=1.05, sv=1.03, arm=(1.03, 1.05), **H))
    add('fshirt', lambda: top(S_MAN, over(B('mans'), g('trouser')), ease=.022, hem=.965, tuck=1, slv=1.84, sr=(.056, .068, .062, .055, .050, .042), neck=.066, sh=1.06, sv=1.075, arm=(1.05, 1.10), cuff=1, **H)); add('panjabi', lambda: top(S_MAN, over(B('man'), g('pyjama')), ease=.024, hem=.46, flare=.10, slv=1.84, sr=(.056, .068, .064, .062, .058, .054), neck=.064, sh=1.08, sv=1.01, arm=(1.05, 1.08), half=True, h=.0095))
    add('vest', lambda: top(S_MAN, over(B('man'), g('lungi')), ease=.012, hem=.865, slv=.12, sr=(.052, .060, .062), neck=.082, nfront=.30, sh=1.05, sv=1.03, **H))
    # women
    add('salwar', lambda: legs(S_FEM, B('fem'), ease=(.022, .040, .048, .020), hem=.070, sh=1.12, sv=1.05, **H)); add('fjeans', lambda: legs(S_FEM, B('fem'), ease=(.007, .008, .008, .012), hem=.065, sh=1.02, sv=1.04, **H)); add('sari', lambda: skirt(S_FEM, B('fem'), hem=.030, waist=1.02, rx=.225, rz=.205, sh=1.36, half=True, h=.0095))
    add('kameez', lambda: top(S_FEM, over(B('fem'), g('salwar')), ease=.016, hem=.54, flare=.105, slv=1.45, sr=(.048, .056, .054, .052, .050, .050), neck=.070, nfront=.20, sh=1.08, sv=1.01, arm=(1.05, 1.08), half=True, h=.0095)); add('kurti', lambda: top(S_FEM, over(B('fem'), g('fjeans')), ease=.014, hem=.64, flare=.075, slv=1.50, sr=(.048, .055, .052, .050, .048, .046), neck=.072, nfront=.25, sh=1.07, sv=1.01, arm=(1.05, 1.08), half=True, h=.0095))
    add('blouse', lambda: top(S_FEM, B('fem'), ease=.007, hem=1.115, slv=.55, sr=(.046, .050, .050), neck=.078, nfront=.20, sh=1.01, sv=1.01, **H)); add('gown', lambda: top(S_FEM, B('fem'), ease=.034, hem=.035, flare=.150, slv=1.88, sr=(.058, .070, .070, .068, .070, .074), neck=.060, sh=1.09, sv=1.0, arm=(1.08, 1.06), half=True, h=.0105))
    # loose pieces over the clothes
    def orna():
        base = lambda P: f_torso(P, S_FEM) - .032
        def keep(p):
            ax, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; f = np.minimum(y - 1.185 - 3.0 * ax ** 2, 1.330 + 3.4 * np.maximum(ax - .022, 0) - y); b = np.minimum(np.minimum(ax - .050, .160 - ax), y - .80); s = sst(-.02, .035, z); return np.minimum(f * (1 - s) + np.minimum(ax - .050, .160 - ax) * s, np.where(z > .0, b, 1))
        return sheet(base, keep, (-.24, .74, -.24), (.24, 1.56, .24), over(B('fem'), g('kameez')), sh=1.22, sv=1.02, half=True, pin=lambda p: (p[:, 1] > 1.425), h=.0085)
    add('orna', orna)
    def pallu():
        base = lambda P: smin(f_torso(P, S_FEM), f_skull(P, F_FEM) + .02, .03) - .030
        def keep(p):
            x, y, z = p.T; d = (y - .960 - (.165 - x) * 1.82) / 2.077; f = np.minimum(d + .135, .085 - d); b = np.minimum(np.minimum(-.030 - x, x + .185), y - .66); s = sst(-.01, .03, z); return np.minimum(np.where(z < .02, f * (1 - s) + np.minimum(-.030 - x, x + .185) * s, b), y - .66)
        return sheet(base, keep, (-.26, .58, -.26), (.26, 1.56, .26), over(over(B('fem'), g('blouse')), g('sari')), sh=1.20, sv=1.01, pin=lambda p: (p[:, 1] > 1.42) | ((p[:, 0] > .13) & (p[:, 1] < 1.0)), h=.0085)
    add('pallu', pallu)
    def gamcha(body): return roll([(0, 1.452, .105), (.050, 1.458, .085), (.088, 1.440, .020), (.086, 1.395, -.070), (.076, 1.290, -.13), (.072, 1.170, -.14), (.070, 1.050, -.14)], body, [.034, .032, .030, .032, .036, .040, .044], [.013, .013, .012, .011, .010, .009, .008])
    add('gamcha', lambda: gamcha(over(B('man'), g('shirt')))); add('h_gamcha', lambda: gamcha(over(B('herob'), g('h_shirt'))))
    def hijab():
        G = Grid((-.30, 1.05, -.24), (.30, 1.80, .24), .006); body = (G.eval(lambda P: np.minimum(np.minimum(smin(f_torso(P, S_FEM), f_arm(P, S_FEM.arm), .02) - .012, f_skull(P, F_FEM) - .012), f_head(P, F_FEM))), G)
        base = lambda P: smin(f_skull(P, F_FEM) - .020, loft(P, [1.10, 1.20, 1.30, 1.38, 1.44, 1.50, 1.58], [.215, .205, .185, .150, .110, .085, .070], [.165, .158, .140, .122, .102, .088, .080], cz=[.0, .0, .006, .010, .014, .012, .006], n=2.1), .030)
        def keep(p): x, y, z = p.T; e = (np.sqrt((x / .0560) ** 2 + ((y - 1.606) / np.where(y > 1.606, .068, .092)) ** 2) - 1) * .056; return np.minimum(np.where(z < -.015, e, .05), y - (1.225 + .06 * sst(0, .1, z) - .10 * np.maximum(.10 - np.abs(x), 0) * (z < 0)))
        return sheet(base, keep, (-.26, 1.08, -.22), (.26, 1.80, .22), body, sh=1.10, sv=1.05, half=True, h=.0065, pin=lambda p: (p[:, 2] < -.01) & (np.abs((np.sqrt((p[:, 0] / .0560) ** 2 + ((p[:, 1] - 1.606) / np.where(p[:, 1] > 1.606, .068, .092)) ** 2) - 1) * .056) < .008) | (p[:, 1] > 1.70))
    add('hijab', hijab)
if len(sys.argv) > 2 and sys.argv[2] == 'sims': sims([a for a in sys.argv[3:] if a[0] != '-']); say('sims done'); sys.exit()
