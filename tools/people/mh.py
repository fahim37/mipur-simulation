"""Adult human bodies and faces from the MakeHuman base mesh and its shape targets (data only, CC0).
MH_DIR: environment variable with the path of MakeHuman's data folder. Raw space: metres, y up, the person faces +z, their left is +x."""
import os, glob, json
import numpy as np
D = os.environ.get('MH_DIR', ''); NBODY = 13380; _T = {}
class Base:
    def __init__(s):
        P, F, G, T, FT = [], [], [], [], []; g = ''
        for l in open(f'{D}/3dobjs/base.obj', encoding='utf8'):
            if l.startswith('v '): P.append([float(x) for x in l.split()[1:4]])
            elif l.startswith('vt '): T.append([float(x) for x in l.split()[1:3]])
            elif l.startswith('g '): g = l.split()[1]
            elif l.startswith('f '): q = [[int(k) - 1 for k in c.split('/')[:2]] for c in l.split()[1:]]; F.append([a[0] for a in q]); FT.append([a[1] for a in q]); G.append(g)
        s.P = np.array(P) * .1; s.uv = np.array(T); s.groups = {}; s.quads = {}
        for i, k in enumerate(G): s.groups.setdefault(k, set()).update(F[i]); s.quads.setdefault(k, []).append(F[i])
        s.groups = {k: np.array(sorted(v)) for k, v in s.groups.items()}; s.quads = {k: np.array([(q if len(q) == 4 else q + [q[2]]) for q in v]) for k, v in s.quads.items()}; s.fuv = np.array([(q if len(q) == 4 else q + [q[2]]) for q, k in zip(FT, G) if k == 'body']); s.euv = np.array([(q if len(q) == 4 else q + [q[2]]) for q, k in zip(FT, G) if k == 'helper-r-eye'])
        J = json.load(open(f'{D}/rigs/default.mhskel')); s.bones = J['bones']; s.jidx = J['joints']; W = json.load(open(f'{D}/rigs/default_weights.mhw'))['weights']; s.W = {k: (np.array([a for a, _ in v], int), np.array([b for _, b in v])) for k, v in W.items()}
    def tris(s, *g):
        o = []
        for k in g: q = s.quads[k]; o += [q[:, [0, 1, 2]], q[q[:, 2] != q[:, 3]][:, [0, 2, 3]]]
        return np.concatenate(o)
    def joint(s, P, bone, end='head'): return P[s.jidx[s.bones[bone][end]]].mean(0)
_B = None
def base():
    global _B
    if _B is None: _B = Base()
    return _B
def target(name):
    """Sparse shape target: vertex numbers and offsets in metres."""
    if name not in _T:
        if '-baby' in name or '-child' in name or 'genitals' in name: raise ValueError('adults only: ' + name)
        i, d = [], []
        for l in open(f'{D}/targets/{name}.target', encoding='utf8'):
            if l[0] in '#\n\r"': continue
            a = l.split()
            if len(a) == 4: i.append(int(a[0])); d.append([float(x) for x in a[1:]])
        _T[name] = np.array(i, int), np.array(d).reshape(-1, 3) * .1
    return _T[name]
def _two(v, n): return {n[0]: 1 - v, n[1]: v} if len(n) == 2 else ({n[0]: 1 - 2 * v, n[1]: 2 * v} if v < .5 else {n[1]: 2 - 2 * v, n[2]: 2 * v - 1})
def shape(male=1., old=0., muscle=.5, weight=.5, height=.5, prop=.5, race=(.45, .20, .35), mods=None):
    """Vertices of a person. race: asian, african, caucasian face shapes mixed. mods: {'nose/nose-hump': .4}: positive picks -incr/-up/-out/-forward, negative the other one; a full target name also works. l- parts take r- along."""
    B = base(); P = B.P.copy(); add = lambda n, w: np.add.at(P, target(n)[0], target(n)[1] * w) if w > 1e-3 else None
    for g, wg in _two(male, ('female', 'male')).items():
        for a, wa in _two(old, ('young', 'old')).items():
            for r, wr in zip(('asian', 'african', 'caucasian'), race): add(f'macrodetails/{r}-{g}-{a}', wg * wa * wr / sum(race))
            for m, wm in _two(muscle, ('minmuscle', 'averagemuscle', 'maxmuscle')).items():
                for w, ww in _two(weight, ('minweight', 'averageweight', 'maxweight')).items():
                    k = wg * wa * wm * ww; add(f'macrodetails/universal-{g}-{a}-{m}-{w}', k)
                    if height != .5: add(f'macrodetails/height/{g}-{a}-{m}-{w}-{"max" if height > .5 else "min"}height', k * abs(height - .5) * 2)
                    if prop != .5: add(f'macrodetails/proportions/{g}-{a}-{m}-{w}-{"ideal" if prop > .5 else "uncommon"}proportions', k * abs(prop - .5) * 2)
    for n, v in (mods or {}).items(): modifier(P, n, v)
    return P
ENDS = [('-incr', '-decr'), ('-up', '-down'), ('-out', '-in'), ('-forward', '-backward'), ('-convex', '-concave'), ('-compress', '-uncompress')]
def modifier(P, n, v):
    for m in ((n, n.replace('/l-', '/r-')) if '/l-' in n else (n,)):
        f = m
        if not os.path.exists(f'{D}/targets/{m}.target'):
            for a, b in ENDS:
                if os.path.exists(f'{D}/targets/{m}{a}.target'): f = m + (a if v > 0 else b); break
            else: raise ValueError('no target ' + m)
            i, d = target(f); np.add.at(P, i, d * abs(v))
        else: i, d = target(f); np.add.at(P, i, d * v)
