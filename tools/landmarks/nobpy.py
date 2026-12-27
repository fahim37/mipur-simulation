"""Stand-in for Blender's bpy and mathutils, just what bishwa_kit.py uses: so city.py can be run with plain Python when Blender is not at hand.
    python tools/landmarks/nobpy.py check            all models anew, compared with src/world/city_model.js (nothing written)
    python tools/landmarks/nobpy.py add name name    these models of city.py put into src/world/city_model.js (new ones after the others, old ones replaced), everything else stays byte for byte
The same functions run in Blender as before (wip/night27/bl.py), which writes the whole file."""
import sys, types, math, json, re, os, contextlib, io
class Vector:
    def __init__(s, v): s.v = tuple(float(q) for q in v)
    x = property(lambda s: s.v[0]); y = property(lambda s: s.v[1]); z = property(lambda s: s.v[2])
    def __iter__(s): return iter(s.v)
    def __getitem__(s, i): return s.v[i]
    def __len__(s): return len(s.v)
    def __add__(s, o): return Vector(a + b for a, b in zip(s.v, o.v))
    def __sub__(s, o): return Vector(a - b for a, b in zip(s.v, o.v))
    def __mul__(s, k): return Vector(a * k for a in s.v)
    __rmul__ = __mul__
    def __truediv__(s, k): return Vector(a / k for a in s.v)
    def __neg__(s): return s * -1
    def dot(s, o): return sum(a * b for a, b in zip(s.v, o.v))
    def cross(s, o): (a, b, c), (d, e, f) = s.v, o.v; return Vector((b * f - c * e, c * d - a * f, a * e - b * d))
    length = property(lambda s: math.sqrt(s.dot(s)))
    def lerp(s, o, f): return s + (o - s) * f
    def normalized(s): l = s.length; return s / l if l else Vector(s.v)
def tessellate_polygon(rings):
    """Ears cut off one after the other: numbers of the corners of each triangle."""
    P = [(v[0], v[1]) for v in rings[0]]; n = len(P); I = list(range(n)); cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); s = 1 if sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n)) > 0 else -1; out = []
    while len(I) > 3:
        for k in range(len(I)):
            a, b, c = I[k - 1], I[k], I[(k + 1) % len(I)]
            if cr(P[a], P[b], P[c]) * s <= 1e-9: continue
            if any(q not in (a, b, c) and all(cr(P[u], P[w], P[q]) * s >= -1e-9 for u, w in ((a, b), (b, c), (c, a))) for q in I): continue
            out.append((a, b, c)); I.pop(k); break
        else: I.pop(0)
    out.append(tuple(I)); return out
class Bag(list):
    def link(s, o): s.append(o)
    def remove(s, o): list.remove(s, o)
    def get(s, n): return next((o for o in s if o.name == n), None)
class Thing(dict):
    def __getattr__(s, k):
        if k.startswith('__'): raise AttributeError(k)
        return s.__dict__.setdefault('_x', {}).get(k)
class Mesh:
    type = 'MESH'
    def __init__(s, name): s.name = name; s.materials = Bag(); s.users = 1
    def from_pydata(s, V, E, F): s.vertices = [types.SimpleNamespace(co=Vector(v)) for v in V]
class Mods(list):
    def new(s, name, type): m = types.SimpleNamespace(name=name, type=type); s.append(m); return m
class Shift:
    def __init__(s, o): s.o = o
    def __matmul__(s, v): return v + s.o.location
class Obj(dict):
    type = 'MESH'
    def __init__(s, name, me): super().__init__(); s.name = name; s.data = me; s.modifiers = Mods(); s.location = Vector((0, 0, 0))
    matrix_world = property(lambda s: Shift(s))
class Col(dict):
    def __init__(s, name): super().__init__(); s.name = name; s.objects = Bag(); s.children = Bag()
class Scene:
    def __init__(s, name): s.name = name; s.collection = Col(name); s.view_layers = [types.SimpleNamespace(update=lambda: None)]
    objects = property(lambda s: [o for c in s.collection.children for o in c.objects])
class Make(Bag):
    def __init__(s, f): super().__init__(); s.f = f
    def new(s, *a): o = s.f(*a); s.append(o); return o
def mat(name): b = types.SimpleNamespace(type='BSDF_PRINCIPLED', inputs={k: types.SimpleNamespace(default_value=0) for k in ('Base Color', 'Roughness')}); return types.SimpleNamespace(name=name, use_nodes=False, node_tree=types.SimpleNamespace(nodes=[b]))
def install():
    d = types.SimpleNamespace(scenes=Make(Scene), collections=Make(Col), meshes=Make(Mesh), objects=Make(Obj), materials=Make(mat)); b = types.ModuleType('bpy'); b.data = d; b.context = types.SimpleNamespace(window=types.SimpleNamespace(scene=None)); m = types.ModuleType('mathutils'); m.Vector = Vector; g = types.ModuleType('mathutils.geometry'); g.tessellate_polygon = tessellate_polygon; m.geometry = g
    sys.modules.update(bpy=b, mathutils=m); sys.modules['mathutils.geometry'] = g
def read(path):
    t = open(path, encoding='utf8').read(); m = re.search(r'export const MATS = (\[.*?\]), CELLS = (\[.*?\]);\nexport const MODELS = \{\n(.*)\};\n$', t, re.S); mod = {}
    for l in m.group(3).split('\n'): k, v = l.rstrip(',').split(':', 1) if not l.endswith('}') else l.split(':', 1); mod[k] = json.loads(v)
    return t[:m.start()], json.loads(m.group(1)), json.loads(m.group(2)), mod
def write(path, head, mats, cells, mod):
    j = lambda v: json.dumps(v, separators=(',', ':')); open(path, 'w', encoding='utf8', newline='\n').write(head + 'export const MATS = ' + j(mats) + ', CELLS = ' + j(cells) + ';\nexport const MODELS = {\n' + ',\n'.join(f'{k}:{j(v)}' for k, v in mod.items()) + '};\n')
def named(S, mats, cells):
    """The model with materials and boards by name instead of number."""
    S = json.loads(json.dumps(S))
    for k in 'bqcr':
        for r in S[k]: r[0] = mats[r[0]]
    for r in S['s']: r[0] = cells[r[0]]
    return S
if __name__ == '__main__':
    H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', '..'); MODEL = os.path.join(R, 'src', 'world', 'city_model.js'); TMP = os.path.join(os.environ.get('TEMP', '.'), 'city_model_try.js'); install(); src = open(os.path.join(H, 'city.py'), encoding='utf8').read(); mode, want = sys.argv[1], sys.argv[2:]
    if mode == 'add': src = re.sub(r'for f in \(mall, .*?\): f\(\)', 'for f in (' + ''.join(w + ', ' for w in want) + '): f()', src).replace('for k, R in HOSTEL.items(): hostel(k, R)', 'pass').replace('for k, p in MPOS.items(): hostel(k, LSHAPE(*p))', 'pass')
    exec(compile(src, 'city.py', 'exec'), dict(__name__='city', KIT=H, OUT=TMP)); h, m1, c1, new = read(TMP); head, mats, cells, mod = read(MODEL); os.remove(TMP)
    if mode == 'check':
        for k in new: a, b = named(new[k], m1, c1), named(mod[k], mats, cells) if k in mod else None; print(k, 'the same' if a == b else 'NEW' if b is None else 'different: ' + ' '.join(f'{q} {len(a[q])}/{len(b[q])}' for q in a if a[q] != b[q]))
        sys.exit()
    for k, S in new.items():
        S = named(S, m1, c1)
        for q in 'bqcr':
            for r in S[q]:
                if r[0] not in mats: mats.append(r[0])
                r[0] = mats.index(r[0])
        for r in S['s']:
            if r[0] not in cells: cells.append(r[0])
            r[0] = cells.index(r[0])
        mod[k] = S
    write(MODEL, head, mats, cells, mod); print('put in', list(new), os.path.getsize(MODEL), 'bytes')
