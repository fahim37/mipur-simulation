"""Kit for the iconic buildings (icons.py), runs inside Blender 5.x. Game axes: x east, y up, z south; Blender: x, -z, y.
A part is a list of flat faces with a material name; every site becomes two Blender meshes (all tiers / high only) in the scene ICONS8, so they can be looked at and changed there, and export() reads them back.
Material names: 'layer|#rrggbb|rough|metal|dirt|small' for the game's prop material, '=cell|#tint|glow' for a field of the board sheet (src/world/icon_signs.js)."""
import bpy, math, struct, json, random
from mathutils import Vector
from mathutils.bvhtree import BVHTree
LAY = dict(roof=0, plaster=1, brick=2, tin=3, asphalt=4, cast=5, planks=6, statile=7, mosaic=8, paving=9, fabric=10, metal=11, rib=12, soil=13, smooth=14, bamboo=15)
def M(layer, col, rough=1.0, metal=0.0, dirt=0.3, small=0): return f'{LAY[layer]}|{col}|{rough}|{metal}|{dirt}|{small}'
def S(cell, tint='#ffffff', glow=0.8): return f'={cell}|{tint}|{glow}'
class Front:
    """A wall seen from outside: s runs left to right along it, y up, d out of the wall."""
    def __init__(f, L, R):
        dx, dz = R[0] - L[0], R[1] - L[1]; f.l = math.hypot(dx, dz); f.o = L; f.u = (dx / f.l, dz / f.l); f.n = (-f.u[1], f.u[0])
    def p(f, s, y, d): return (f.o[0] + f.u[0] * s + f.n[0] * d, y, f.o[1] + f.u[1] * s + f.n[1] * d)
    def v(f, s, y, d): return (f.u[0] * s + f.n[0] * d, y, f.u[1] * s + f.n[1] * d)
class Site:
    def __init__(q, name, x, z): q.name, q.x, q.z, q.F, q.hi, q.leaf, q.solid, q.at = name, x, z, [], False, [], [], (0, 0, 0)
    def face(q, pts, n, mat, uv=None, smooth=None): q.F.append(([tuple(p) for p in pts], n, mat, uv, q.hi, smooth))
    def quad(q, f, a, mat, n=(0, 0, 1), uv=None):
        """a: corners (s, y, d), counter-clockwise from outside; n in the same frame."""
        l = math.sqrt(sum(c * c for c in n)); q.face([f.p(*c) for c in a], f.v(n[0] / l, n[1] / l, n[2] / l), mat, uv)
    def box(q, f, s0, s1, y0, y1, d0, d1, mat, faces='lrdtf'):
        """l r = ends, d t = under and top, f = front, b = back."""
        for c in faces:
            if c == 'f': q.quad(f, [(s0, y0, d1), (s1, y0, d1), (s1, y1, d1), (s0, y1, d1)], mat)
            elif c == 'b': q.quad(f, [(s1, y0, d0), (s0, y0, d0), (s0, y1, d0), (s1, y1, d0)], mat, (0, 0, -1))
            elif c == 'l': q.quad(f, [(s0, y0, d0), (s0, y0, d1), (s0, y1, d1), (s0, y1, d0)], mat, (-1, 0, 0))
            elif c == 'r': q.quad(f, [(s1, y0, d1), (s1, y0, d0), (s1, y1, d0), (s1, y1, d1)], mat, (1, 0, 0))
            elif c == 't': q.quad(f, [(s0, y1, d1), (s1, y1, d1), (s1, y1, d0), (s0, y1, d0)], mat, (0, 1, 0))
            elif c == 'd': q.quad(f, [(s0, y0, d0), (s1, y0, d0), (s1, y0, d1), (s0, y0, d1)], mat, (0, -1, 0))
    def sign(q, f, s0, s1, y0, y1, d, cell, glow=0.8, tint='#ffffff', part=(0, 0, 1, 1)):
        a, b, c, e = part; q.quad(f, [(s0, y0, d), (s1, y0, d), (s1, y1, d), (s0, y1, d)], S(cell, tint, glow), uv=[(a, b), (c, b), (c, e), (a, e)])
    def slab(q, f, pts, y0, y1, mat, back=0.0, top=True, under=True):
        """Floor edge along a front whose outer line is a polyline of (s, d)."""
        for (a, da), (b, db) in zip(pts, pts[1:]):
            q.quad(f, [(a, y0, da), (b, y0, db), (b, y1, db), (a, y1, da)], mat, (-(db - da), 0, b - a))
            if top: q.quad(f, [(a, y1, da), (b, y1, db), (b, y1, back), (a, y1, back)], mat, (0, 1, 0))
            if under: q.quad(f, [(a, y0, back), (b, y0, back), (b, y0, db), (a, y0, da)], mat, (0, -1, 0))
    def rod(q, p, r, w, mat, n=4):
        """Bar between two world points, w = half its thickness."""
        a, b = Vector(p), Vector(r); t = (b - a).normalized(); e = t.cross(Vector((0, 1, 0) if abs(t.y) < 0.9 else (1, 0, 0))).normalized(); g = t.cross(e)
        R = [e * math.cos((i + .5) * 2 * math.pi / n) + g * math.sin((i + .5) * 2 * math.pi / n) for i in range(n)]
        for i in range(n):
            A, B = R[i], R[(i + 1) % n]; nn = (A + B).normalized(); q.face([a + A * w, a + B * w, b + B * w, b + A * w], tuple(nn), mat)
    def drum(q, x, z, r, y0, y1, mat, n=24, a0=0.0, a1=360.0, r1=None, top=None, under=None, inner=False):
        """Upright round wall from angle a0 to a1 (degrees, 0 = east, 90 = south). top / under: material of a flat ring or disc."""
        r1 = r if r1 is None else r1; k = max(2, round(n * (a1 - a0) / 360)); A = [math.radians(a0 + (a1 - a0) * i / k) for i in range(k + 1)]; s = -1 if inner else 1
        for a, b in zip(A, A[1:]):
            P = lambda t, R, y: (x + math.cos(t) * R, y, z + math.sin(t) * R); N = lambda t: (math.cos(t) * s, 0, math.sin(t) * s); m = (a + b) / 2
            q.face([P(a, r, y0), P(b, r, y0), P(b, r1, y1), P(a, r1, y1)], N(m), mat, None, [N(a), N(b), N(b), N(a)])
            if top: q.face([P(a, r1, y1), P(b, r1, y1), (x, y1, z)], (0, 1, 0), top)
            if under: q.face([P(a, r, y0), P(b, r, y0), (x, y0, z)], (0, -1, 0), under)
    def ring(q, x, z, r0, r1, y0, y1, mat, n=24, a0=0.0, a1=360.0):
        """Floor edge round a drum: outer side, top and under side, between the radii r0 and r1."""
        q.drum(x, z, r1, y0, y1, mat, n, a0, a1); k = max(2, round(n * (a1 - a0) / 360)); A = [math.radians(a0 + (a1 - a0) * i / k) for i in range(k + 1)]
        for a, b in zip(A, A[1:]):
            P = lambda t, R, y: (x + math.cos(t) * R, y, z + math.sin(t) * R)
            q.face([P(a, r1, y1), P(b, r1, y1), P(b, r0, y1), P(a, r0, y1)], (0, 1, 0), mat); q.face([P(a, r1, y0), P(b, r1, y0), P(b, r0, y0), P(a, r0, y0)], (0, -1, 0), mat)
    def poly(q, pts, y, mat, up=True): q.face([(a, y, b) for a, b in pts], (0, 1 if up else -1, 0), mat)
    def plant(q, x, y, z, w, h, kind=0): q.leaf.append((x, y, z, w, h, kind))
def rgb(h): return tuple(int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))
def scene():
    """Our own scene; nothing else in the file is touched."""
    s = bpy.data.scenes.get('ICONS8') or bpy.data.scenes.new('ICONS8'); return s
def material(name):
    m = bpy.data.materials.get('i8:' + name)
    if m: return m
    m = bpy.data.materials.new('i8:' + name); p = name.lstrip('=').split('|'); c = rgb(p[1]); lin = tuple(v ** 2.2 for v in c); m.diffuse_color = (*lin, 1); m['src'] = name
    m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*lin, 1)
    if name[0] != '=': b.inputs['Roughness'].default_value = min(1, float(p[2]) * 0.6); b.inputs['Metallic'].default_value = float(p[3])
    return m
def make(q):
    """Site -> two Blender objects, with corner normals, board coordinates and baked corner shade."""
    sc = scene(); col = bpy.data.collections.get('ICONS8 ' + q.name)
    if col is None: col = bpy.data.collections.new('ICONS8 ' + q.name); sc.collection.children.link(col)
    for o in list(col.objects): me = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    allv, allp = [], []
    for F in q.F: i = len(allv); allv += [(p[0] - q.x, -(p[2] - q.z), p[1]) for p in F[0]]; allp.append(range(i, i + len(F[0])))
    bvh = BVHTree.FromPolygons(allv, [list(p) for p in allp]); random.seed(7); dirs = []
    while len(dirs) < 14:
        d = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1)))
        if 0.2 < d.length < 1: dirs.append(d.normalized())
    for hi in (False, True):
        L = [F for F in q.F if F[4] == hi]
        if not L: continue
        V, P, mats, idx, nor, uvs, sh = [], [], [], [], [], [], []
        for pts, n, mat, uv, _, sm in L:
            B = [Vector((p[0] - q.x, -(p[2] - q.z), p[1])) for p in pts]; nb = Vector((n[0], -n[2], n[1])); c = Vector((0, 0, 0))
            for a, b in zip(B[1:], B[2:]): c += (a - B[0]).cross(b - B[0])
            order = list(range(len(B))); order = order[::-1] if c.dot(nb) < 0 else order; i = len(V); V += [B[k] for k in order]; P.append(tuple(range(i, i + len(B))))
            if mat not in mats: mats.append(mat)
            idx.append(mats.index(mat)); mid = sum(B, Vector((0, 0, 0))) / len(B)
            for k in order:
                w = sm[k] if sm else n; nor.append(Vector((w[0], -w[2], w[1]))); uvs.append(uv[k] if uv else (0, 0))
                if mat[0] == '=': sh.append(1.0); continue
                p = B[k].lerp(mid, 0.12) + nb * 0.04; hit = 0; tot = 0
                for d in dirs:
                    d = d if d.dot(nb) > 0 else -d; w = d.dot(nb); tot += w; r = bvh.ray_cast(p, d, 5.0)
                    if r[0] is not None: hit += w * (1 - r[3] / 5.0)
                g = 0.12 * max(0.0, 1 - p.z / 1.2) if nb.z < 0.5 else 0; sh.append(max(0.25, 1 - 0.85 * hit / tot - g))
        me = bpy.data.meshes.new(f'i8 {q.name} {"fine" if hi else "all"}'); me.from_pydata(V, [], P)
        for m in mats: me.materials.append(material(m))
        me.polygons.foreach_set('material_index', idx); u = me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', [c for t in uvs for c in t]); a = me.color_attributes.new('shade', 'FLOAT_COLOR', 'CORNER'); a.data.foreach_set('color', [c for t in sh for c in (t, t, t, 1)])
        me.normals_split_custom_set([tuple(n) for n in nor]); me.update(); o = bpy.data.objects.new(me.name, me); col.objects.link(o); o.location = q.at
    return sum(len(F[0]) - 2 for F in q.F if not F[4]), sum(len(F[0]) - 2 for F in q.F if F[4])
def export(sites, path):
    """All sites -> one .dhk. Per site: P N K(material, shade) I for the metal and plaster, p n u c i for boards; low = how many of the indices every tier draws."""
    import array; arrays, blobs, off, names, out = {}, [], [0], [], []
    def put(k, t, v):
        a = array.array(dict(i16='h', u16='H', i8='b', u8='B')[t], v); b = a.tobytes(); arrays[k] = dict(t=t, o=off[0], n=len(a)); b += b'\0' * (-len(b) % 4); blobs.append(b); off[0] += len(b)
    cells = []
    for si, q in enumerate(sites):
        A = dict(P=[], N=[], K=[], I=[], p=[], n=[], u=[], c=[], i=[]); low = [0, 0]
        for hi in ('all', 'fine'):
            o = bpy.data.objects.get(f'i8 {q.name} {hi}')
            if o is None: continue
            me = o.data; me.calc_loop_triangles(); src = [m['src'] for m in me.materials]; uv = me.uv_layers[0].data; sh = me.color_attributes['shade'].data; cn = me.corner_normals; seen = {}
            for t in me.loop_triangles:
                name = src[me.polygons[t.polygon_index].material_index]; board = name[0] == '='
                for l, v in zip(t.loops, t.vertices):
                    w = me.vertices[v].co; n = cn[l].vector; P = (round(w.x * 100), round(w.z * 100), round(-w.y * 100)); N = (round(n.x * 127), round(n.z * 127), round(-n.y * 127))
                    if board:
                        c, tint, glow = name[1:].split('|')
                        if c not in cells: cells.append(c)
                        key = (P, N, name, round(uv[l].uv[0], 4), round(uv[l].uv[1], 4))
                        if key not in seen: seen[key] = len(A['p']) // 3; A['p'] += P; A['n'] += N; A['u'] += [round(uv[l].uv[0] * 1000), round(uv[l].uv[1] * 1000)]; A['c'] += [*(int(tint[i:i + 2], 16) for i in (1, 3, 5)), round(min(1, float(glow)) * 255), cells.index(c)]
                        A['i'].append(seen[key])
                    else:
                        if name not in names: names.append(name)
                        k = round(sh[l].color[0] * 255 / 8) * 8; key = (P, N, name, k)
                        if key not in seen: seen[key] = len(A['P']) // 3; A['P'] += P; A['N'] += N; A['K'] += [names.index(name), min(255, k)]
                        A['I'].append(seen[key])
            if hi == 'all': low = [len(A['I']), len(A['i'])]
        for k, t in dict(P='i16', N='i8', K='u8', I='u16', p='i16', n='i8', u='u16', c='u8', i='u16').items(): put(f'{si}{k}', t, A[k])
        assert len(A['P']) // 3 < 65536; out.append(dict(name=q.name, x=q.x, z=q.z, low=low, leaf=[[round(c, 2) for c in l] for l in q.leaf])); print(q.name, 'tris', len(A['I']) // 3, 'boards', len(A['i']) // 3, 'low', low[0] // 3, 'corners', len(A['P']) // 3)
    h = json.dumps(dict(sites=out, mats=names, cells=cells, arrays=arrays), separators=(',', ':')).encode(); h += b' ' * (-len(h) % 4)
    data = b'DHK1' + struct.pack('<I', len(h)) + h + b''.join(blobs); open(path, 'wb').write(data); print(path, len(data)); return cells
