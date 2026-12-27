"""Modelling kit of bishwa.py: boxes, quads, cylinders, rods and boards as Blender objects (repeats are Array modifiers), and the export to src/world/bishwa_model.js. Game axes: x right, y up, z to the viewer; metres. In Blender y = -z, z = y."""
import bpy, math, json, os
from mathutils import Vector
SCENE = 'BISHWA8'
def scene():
    s = bpy.data.scenes.get(SCENE) or bpy.data.scenes.new(SCENE); return s
def wipe():
    """Only what this kit made: the objects of the scene BISHWA8 and their meshes."""
    s = scene()
    for o in list(s.objects):
        m = o.data if o.type == 'MESH' else None; bpy.data.objects.remove(o)
        if m and not m.users: bpy.data.meshes.remove(m)
    for c in list(s.collection.children): bpy.data.collections.remove(c)
def M(layer, color, rough=1.0, metal=0.0, dirt=.3): return f'{layer}|{color}|{rough}|{metal}|{dirt}'
def bmat(key):
    n = 'B8 ' + key; m = bpy.data.materials.get(n)
    if m: return m
    m = bpy.data.materials.new(n); m.use_nodes = True; p = key.split('|'); c = p[1] if p[0] != 'sign' else '#7fb2d8'; lin = lambda v: v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4; rgb = [lin(int(c[i:i + 2], 16) / 255) for i in (1, 3, 5)]
    b = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = min(1, .5 * float(p[2])) if p[0] != 'sign' else .5; m.diffuse_color = (*rgb, 1); return m
B = lambda p: (p[0], -p[2], p[1])
class Site:
    n = 0
    def __init__(self, name):
        self.name = name; self.c = bpy.data.collections.new('B8 ' + name); scene().collection.children.link(self.c); self.off = Vector((Site.n * 330, 0, 0)); Site.n += 1; self.lod = 0; self.k = 0
        self.c['off'] = list(self.off)
    def put(self, kind, mat, V, F, rep=(), **props):
        me = bpy.data.meshes.new(f'{self.name}.{self.k}'); me.from_pydata([B(v) for v in V], [], F); me.materials.append(bmat(mat)); o = bpy.data.objects.new(me.name, me); self.k += 1; self.c.objects.link(o); o.location = self.off; o['kind'] = kind; o['mat'] = mat; o['lod'] = self.lod; o.hide_render = kind in ('floor', 'wall'); o.display_type = 'WIRE' if o.hide_render else 'TEXTURED'
        for k, v in props.items(): o[k] = v
        for n, dx, dy, dz in rep: a = o.modifiers.new('rep', 'ARRAY'); a.use_relative_offset = False; a.use_constant_offset = True; a.count = n; a.constant_offset_displace = (dx, -dz, dy)
        return o
    def box(self, mat, x0, x1, y0, y1, z0, z1, f='xXyYzZ', rep=()):
        V = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]; Q = dict(x=(0, 1, 3, 2), X=(4, 6, 7, 5), y=(0, 4, 5, 1), Y=(2, 3, 7, 6), z=(0, 2, 6, 4), Z=(1, 5, 7, 3)); return self.put('box', mat, V, [Q[c] for c in f], rep, f=f)
    def quad(self, mat, P, rep=(), two=False):
        if len(P) > 4:  # the game reads up to four corners: a fan of pieces (outline without dents)
            for i in range(1, len(P) - 1, 2): self.quad(mat, [P[0], *P[i:i + 3]], rep, two)
            return
        return self.put('quad', mat, P, [tuple(range(len(P)))], rep, two=int(two))
    def cyl(self, mat, x, z, y0, h, r0, r1=None, seg=10, caps='t', rep=()):
        r1 = r0 if r1 is None else r1; V = [(x + math.cos(i / seg * 2 * math.pi) * r, y, z + math.sin(i / seg * 2 * math.pi) * r) for y, r in ((y0, r0), (y0 + h, max(r1, .001))) for i in range(seg)]; F = [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)] + [tuple(range(seg, 2 * seg))]
        return self.put('cyl', mat, V, F, rep, p=[x, y0, z, r0, r1, h], seg=seg, caps=caps)
    def rod(self, mat, a, b, r, seg=5, rep=()):
        A, C = Vector(a), Vector(b); d = (C - A).normalized(); t = Vector((0, 1, 0)) if abs(d.y) < .9 else Vector((1, 0, 0)); u = d.cross(t).normalized(); w = d.cross(u); V = [tuple(p + (u * math.cos(i / seg * 6.28318) + w * math.sin(i / seg * 6.28318)) * r) for p in (A, C) for i in range(seg)]
        return self.put('rod', mat, V, [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)], rep, p=[*a, *b, r], seg=seg)
    def sign(self, cell, P, rep=(), glow=1.0, uv=(0, 0, 1, 1)):
        """Board: corners bottom left, bottom right, top right, top left as one reads it."""
        return self.put('sign', 'sign|' + cell, P, [(0, 1, 2, 3)], rep, cell=cell, glow=glow, uv=list(uv))
    def floor(self, P): return self.put('floor', M('smooth', '#ff00ff'), P, [tuple(range(len(P)))])  # what one stands on: 3 or 4 corners; not drawn in the game
    def wall(self, x0, z0, x1, z1, y0, y1): return self.put('wall', M('smooth', '#00ffff'), [(x0, y0, z0), (x1, y0, z1), (x1, y1, z1), (x0, y1, z0)], [(0, 1, 2, 3)])
    def ring(self, x0, z0, x1, z1, y0, y1):
        for a in ((x0, z0, x1, z0), (x1, z0, x1, z1), (x1, z1, x0, z1), (x0, z1, x0, z0)): self.wall(*a, y0, y1)
    def front(self, cell, x0, x1, y0, y1, z, **k): return self.sign(cell, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], **k)
    def back(self, cell, x0, x1, y0, y1, z, **k): return self.sign(cell, [(x1, y0, z), (x0, y0, z), (x0, y1, z), (x1, y1, z)], **k)
NOTE = '// Made by tools/landmarks/bishwa.py in Blender (scene BISHWA8): the known places of Airport Road as boxes, quads, cylinders, rods and boards, in centimetres. Read by bishwa_places.js. Do not edit by hand.'
def toward(P, v):
    """The corners so turned that the face looks along v."""
    a, b, d = P[0], P[1], P[-1]; u, w = [b[i] - a[i] for i in range(3)], [d[i] - a[i] for i in range(3)]; N = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]); return P if sum(N[i] * v[i] for i in range(3)) >= 0 else [P[0], *P[:0:-1]]
class Bow:
    """A wall bent outwards over the line x0..x1 at z0, its middle s metres in front of it, in n flat pieces. at(i, d, y): corner i, d metres outside."""
    def __init__(b, q, x0, x1, z0, s, n): b.q = q; b.n = n; w = (x1 - x0) / 2; b.R = (w * w + s * s) / 2 / s; b.cx = (x0 + x1) / 2; b.cz = z0 + s - b.R; b.a = math.asin(w / b.R) if s <= w else math.pi - math.asin(w / b.R)
    def at(b, i, d, y): a = -b.a + 2 * b.a * i / b.n; return (b.cx + math.sin(a) * (b.R + d), y, b.cz + math.cos(a) * (b.R + d))
    def band(b, mat, d, y0, y1, din=None, rep=(), top=True, bot=True):
        """Projecting band: front, and top and underside back to din."""
        for i in range(b.n):
            b.q.quad(mat, [b.at(i, d, y0), b.at(i + 1, d, y0), b.at(i + 1, d, y1), b.at(i, d, y1)], rep)
            if din is None: continue
            if top: b.q.quad(mat, [b.at(i, d, y1), b.at(i + 1, d, y1), b.at(i + 1, din, y1), b.at(i, din, y1)], rep)
            if bot: b.q.quad(mat, [b.at(i + 1, d, y0), b.at(i, d, y0), b.at(i, din, y0), b.at(i + 1, din, y0)], rep)
    def back(b, mat, d, y0, y1):
        for i in range(b.n): b.q.quad(mat, [b.at(i + 1, d, y0), b.at(i, d, y0), b.at(i, d, y1), b.at(i + 1, d, y1)])
    def glass(b, cell, d, y0, y1, v0=0, v1=1, glow=.3):
        for i in range(b.n): h = .5 * (i % 2); b.q.sign(cell, [b.at(i, d, y0), b.at(i + 1, d, y0), b.at(i + 1, d, y1), b.at(i, d, y1)], glow=glow, uv=(h, v0, h + .5, v1))
    def sign(b, cell, d, y0, y1, i0, i1, glow=1.1):
        for i in range(i0, i1): b.q.sign(cell, [b.at(i, d, y0), b.at(i + 1, d, y0), b.at(i + 1, d, y1), b.at(i, d, y1)], glow=glow, uv=((i - i0) / (i1 - i0), 0, (i + 1 - i0) / (i1 - i0), 1))
    def solid(b, d, y0, y1):
        for i in range(b.n): (x0, _, z0), (x1, _, z1) = b.at(i, d, 0), b.at(i + 1, d, 0); b.q.wall(x0, z0, x1, z1, y0, y1)
    def cap(b, mat, d, y, zb, walk=True):
        for i in range(b.n):
            p, r = b.at(i, d, y), b.at(i + 1, d, y); P = [p, r, (r[0], y, zb), (p[0], y, zb)]
            if mat: b.q.quad(mat, P)
            if walk: b.q.floor(P)
class Round:
    """The wall of a house outside a ring of corners: off(i, d) corner i moved out by d; ring() a band all the way round, sloping if d0 != d1."""
    def __init__(r, q, R): r.q = q; r.R = R; n = r.n = len(R); s = 1 if sum(R[i][0] * R[(i + 1) % n][1] - R[(i + 1) % n][0] * R[i][1] for i in range(n)) > 0 else -1; r.s = s; r.N = [((R[(i + 1) % n][1] - R[i][1]) * s / math.dist(R[i], R[(i + 1) % n]), -(R[(i + 1) % n][0] - R[i][0]) * s / math.dist(R[i], R[(i + 1) % n])) for i in range(n)]
    def off(r, i, d): i %= r.n; a, b = r.N[i - 1], r.N[i]; k = 1 + a[0] * b[0] + a[1] * b[1]; return r.R[i][0] + (a[0] + b[0]) / k * d, r.R[i][1] + (a[1] + b[1]) / k * d
    def ring(r, mat, d0, y0, d1, y1, E=None, rep=(), look=None):
        for i in E if E is not None else range(r.n):
            a0, b0, a1, b1 = r.off(i, d0), r.off(i + 1, d0), r.off(i, d1), r.off(i + 1, d1); r.q.quad(mat, toward([(a0[0], y0, a0[1]), (b0[0], y0, b0[1]), (b1[0], y1, b1[1]), (a1[0], y1, a1[1])], look or (r.N[i][0], .01, r.N[i][1])), rep)
    def band(r, mat, d, y0, y1, E=None, rep=()): r.ring(mat, d, y0, d, y1, E, rep); r.ring(mat, 0, y0, d, y0, E, rep, (0, -1, 0)); r.ring(mat, d, y1, 0, y1, E, rep, (0, 1, 0))
    def spot(r, i, s, d, y=0): (a, b), (c, e) = r.R[i], r.R[(i + 1) % r.n]; l = math.dist(r.R[i], r.R[(i + 1) % r.n]); return (a + (c - a) * s / l + r.N[i][0] * d, y, b + (e - b) * s / l + r.N[i][1] * d)
    def len(r, i): return math.dist(r.R[i], r.R[(i + 1) % r.n])
    def pier(r, mat, i, s, w, d, y0, y1):
        N = r.N[i]; T = (r.R[(i + 1) % r.n][0] - r.R[i][0], 0, r.R[(i + 1) % r.n][1] - r.R[i][1]); P = lambda s, d: (r.spot(i, s, d, y0), r.spot(i, s, d, y1))
        (a, A), (b, B), (c, C), (e, F_) = P(s - w / 2, 0), P(s - w / 2, d), P(s + w / 2, d), P(s + w / 2, 0); r.q.quad(mat, toward([b, c, C, B], (N[0], 0, N[1]))); r.q.quad(mat, toward([a, b, B, A], (-T[0], 0, -T[2]))); r.q.quad(mat, toward([c, e, F_, C], T))
    def sign(r, cell, i, s0, s1, d, y0, y1, **k):
        a, b = r.spot(i, s0, d, y0), r.spot(i, s1, d, y0); c, e = r.spot(i, s1, d, y1), r.spot(i, s0, d, y1); P = [a, b, c, e]; r.q.sign(cell, P if toward(P, (r.N[i][0], 0, r.N[i][1])) is P else [b, a, e, c], **k)
def export(path):
    """Reads the OBJECTS, so what somebody moved or repeated by hand in Blender counts. Whole centimetres."""
    cm = lambda v: int(round(v * 100)); mats, cells, out = [], [], {}
    for c in scene().collection.children:
        off = Vector(c['off']); S = dict(b=[], q=[], c=[], r=[], s=[], f=[], w=[]); tris = 0
        for o in c.objects:
            if 'kind' not in o: continue
            k = o['kind']; mw = o.matrix_world; P = [mw @ v.co - off for v in o.data.vertices]; P = [(p.x, p.z, -p.y) for p in P]; key = o['mat']; rep = []; times = 1
            for m in o.modifiers:
                if m.type == 'ARRAY': d = m.constant_offset_displace; rep += [m.count, cm(d[0]), cm(d[2]), cm(-d[1])]; times *= m.count
            d = o.location - off; d = (d.x, d.z, -d.y)
            if k == 'floor': S['f'].append([cm(v) for p in P for v in p]); continue
            if k == 'wall': S['w'].append([cm(P[0][0]), cm(P[0][2]), cm(P[1][0]), cm(P[1][2]), cm(P[0][1]), cm(P[2][1])]); continue
            if k == 'sign': tris += 2 * times; cells.append(o['cell']) if o['cell'] not in cells else 0; S['s'].append([cells.index(o['cell']), o['lod'], round(o['glow'] * 100), [round(v * 1000) for v in o['uv']], [cm(v) for p in P for v in p], rep]); continue
            if key not in mats: mats.append(key)
            h = [mats.index(key), o['lod']]
            if k == 'box': lo = [min(p[i] for p in P) for i in range(3)]; hi = [max(p[i] for p in P) for i in range(3)]; S['b'].append(h + [o['f']] + [cm(v) for v in lo + hi] + rep); tris += 2 * len(o['f']) * times
            elif k == 'quad': S['q'].append(h + [o['two'], [cm(v) for p in P for v in p], rep]); tris += (len(P) - 2) * (1 + o['two']) * times
            elif k == 'cyl': p = list(o['p']); S['c'].append(h + [o['seg'], o['caps']] + [cm(v) for v in (p[0] + d[0], p[1] + d[1], p[2] + d[2], *p[3:])] + rep); tris += (2 * o['seg'] + (o['seg'] - 2) * len(o['caps'])) * times
            elif k == 'rod': p = list(o['p']); S['r'].append(h + [o['seg']] + [cm(p[i] + d[i % 3]) for i in range(6)] + [round(p[6] * 1000)] + rep); tris += 2 * o['seg'] * times
        out[c.name.split('.')[0][3:]] = S; print(c.name, 'triangles', tris, 'objects', len(c.objects))
    t = NOTE + '\nexport const MATS = ' + json.dumps(mats, separators=(',', ':')) + ', CELLS = ' + json.dumps(cells, separators=(',', ':')) + ';\nexport const MODELS = {\n' + ',\n'.join(f'{k}:{json.dumps(v, separators=(",", ":"))}' for k, v in out.items()) + '};\n'
    open(path, 'w', encoding='utf8', newline='\n').write(t); print('written', len(t), 'bytes')
