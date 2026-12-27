# The parachute, made in Blender: blender --background --python tools/air/parafoil.py . A gliding canopy of 18 inflated cells with an elliptical plan, open front, tip fins, slider and cascaded lines; pearl white, navy, thin gold trim.
# Right half only, the game mirrors it (shape() in air_models.js). Game axes: x right, y up, nose to -z; 0 is where the lines meet the straps above his hands.
import bpy, bmesh, math, struct, base64, json, os
from mathutils import Vector
HERE = 'E:/fahim/Game/mirpur-map'; CELLS, SUB, S, RA, Y0, CH = 9, 4, 1.0, 3.75, .55, 2.7
PAINT = {'pearl': 'f7f0e2|silk', 'navy': '17356f|silk', 'gold': 'e8b23a|silk', 'mouth': '0c1730|matt', 'line': 'efe8d8|silk', 'steel': 'd8dcde|metal'}; NAMES = list(PAINT)
TOP = [0, .03, .09, .16, .185, .30, .45, .62, .80, .925, .95, 1]; BOT = [.05, .16, .185, .50, .925, .95, 1]
def thick(f): return .17*CH*(1.4845*math.sqrt(max(f, 0))-.63*f-1.758*f*f+1.4215*f**3-.5075*f**4)*1.0
def chord(t): return CH*math.sqrt(1-(.80*t)**2)
def place(t, f, r):
    a = t*S; c = chord(t); z = -CH*.36+(CH-c)*.42+f*c; return Vector((math.sin(a)*(RA+r), Y0+math.cos(a)*(RA+r)-.05*max(0, f-.6)*c, z))
def top(t, f, s): return place(t, f, thick(f)*chord(t)/CH*.78+.03+math.sin(math.pi*s)*.085*min(1, f*9+.35)*(1-.75*f))
def bot(t, f, s): return place(t, f, -thick(f)*chord(t)/CH*.16-math.sin(math.pi*s)*.05*(1-.8*f))
def paint(cell, f):
    if cell >= 7: return 'navy'
    if .16 < f < .185 or .925 < f < .95: return 'gold'
    return 'navy' if f < .16 or f > .95 else 'pearl'
bpy.ops.wm.read_factory_settings(use_empty=True); bm = bmesh.new(); mat = bm.faces.layers.int.new('m'); ao = bm.loops.layers.float.new('ao')
def quad(P, m, shade=(1, 1, 1, 1), both=False):
    f = bm.faces.new([bm.verts.new(p) for p in P]); f[mat] = NAMES.index(m); f.smooth = True
    for l, k in zip(f.loops, shade): l[ao] = k
    if both:
        g = bm.faces.new([bm.verts.new(p) for p in reversed(P)]); g[mat] = f[mat]; g.smooth = True
        for l in g.loops: l[ao] = .92
for c in range(CELLS):
    for i in range(SUB):
        s0, s1 = i/SUB, (i+1)/SUB; t0, t1 = (c+s0)/CELLS, (c+s1)/CELLS; k = lambda s, d: 1-d*(1-math.sin(math.pi*s))**2
        for a, b in zip(TOP, TOP[1:]):
            m = paint(c, (a+b)/2); quad([top(t0, a, s0), top(t0, b, s0), top(t1, b, s1), top(t1, a, s1)], m, [k(s0, .30), k(s0, .30), k(s1, .30), k(s1, .30)])
        for a, b in zip(BOT, BOT[1:]):
            m = paint(c, (a+b)/2); quad([bot(t0, a, s0), bot(t1, a, s1), bot(t1, b, s1), bot(t0, b, s0)], m, [k(s0, .36), k(s1, .36), k(s1, .36), k(s0, .36)])
        quad([top(t0, 0, s0), top(t1, 0, s1), bot(t1, .05, s1), bot(t0, .05, s0)], 'mouth', (.7, .7, .7, .7))
        quad([bot(t0, 1, s0), bot(t1, 1, s1), top(t1, 1, s1), top(t0, 1, s0)], paint(c, 1))
    if c == 6: # a gold seam where the navy tip begins, above and below
        for F, T, e in ((top, TOP, .012), (bot, BOT, -.012)):
            for a, b in zip(T, T[1:]):
                n = place(1*7/9, .5, 1)-place(1*7/9, .5, 0); q = [F(7/9-.006, a, 1)+n*e, F(7/9-.006, b, 1)+n*e, F(7/9+.006, b, 1)+n*e, F(7/9+.006, a, 1)+n*e]; quad(q if e > 0 else q[::-1], 'gold')
# tip fin, navy with a gold hem
E = [(.05, .05), (.12, .30), (.35, .46), (.62, .40), (.85, .20), (.97, .03)]
for (a, d), (b, e) in zip(E, E[1:]):
    p = lambda f, r: place(1, f, -.03)+(place(1, f, -1)-place(1, f, 0))*r+Vector((.10*r, 0, 0)); quad([p(a, 0), p(b, 0), p(b, e*.88), p(a, d*.88)], 'navy', both=True); quad([p(a, d*.88), p(b, e*.88), p(b, e), p(a, d)], 'gold', both=True)
def rod(a, b, r, m='line', n=3):
    a, b = Vector(a), Vector(b); d = (b-a).normalized(); u = d.cross(Vector((0, 0, 1)) if abs(d.z) < .9 else Vector((1, 0, 0))).normalized(); w = d.cross(u); R = [u*math.cos(i/n*math.tau)*r+w*math.sin(i/n*math.tau)*r for i in range(n)]
    for i in range(n): j = (i+1) % n; quad([a+R[i], a+R[j], b+R[j], b+R[i]], m)
RIS = Vector((.31, 0, 0)); SL = {0: Vector((.30, .46, -.17)), 1: Vector((.30, .46, .17))}
for e in (0, 1): rod(RIS, SL[e], .008)
for rib in (1, 3, 5, 7, 9):
    t = rib/CELLS
    for e, (f, g) in enumerate(((.10, .34), (.62, .88))):
        A, B = bot(t, f, 0), bot(t, g, 0); mid = SL[e].lerp((A+B)/2, .62); rod(SL[e], mid, .0065); rod(mid, A, .005); rod(mid, B, .005)
for rib in (2, 4, 6, 8): mid = Vector((.62, 1.25, .62)); rod(mid, bot(rib/CELLS, 1, 0), .005) # the steering lines, to his hands
rod((.33, -.10, .02), (.62, 1.25, .62), .006, 'gold'); rod((.31, -.03, 0), (.31, .03, 0), .03, 'steel', 6)
q = [Vector((0, .47, -.17)), Vector((0, .47, .17)), Vector((.30, .46, .17)), Vector((.30, .46, -.17))]; quad(q, 'navy', both=True)
bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
# smooth normals inside one paint and one side: by place, over faces that lean less than 50 degrees apart
at = {}
for f in bm.faces: f.normal_update()
for f in bm.faces:
    for v in f.verts: at.setdefault(tuple(round(x*2000) for x in v.co), []).append(f)
P, N, K, T, key = [], [], [], [], {}
for f in bm.faces:
    if f.calc_area() < 1e-8: continue
    t = []
    for l in f.loops:
        s = Vector()
        for g in at[tuple(round(x*2000) for x in l.vert.co)]:
            if g.normal.dot(f.normal) > .64: s += g.normal*g.calc_area()
        if l.vert.co.x < 1e-3 and abs(f.normal.x) < .8: s.x = 0
        s = s.normalized() if s.length > 1e-9 else f.normal; k = (tuple(round(q*2500) for q in l.vert.co), tuple(round(q*126) for q in s), f[mat], round(l[ao]*255))
        if k not in key: key[k] = len(key); P += k[0]; N += k[1]; K += [k[2], k[3]]
        t.append(key[k])
    if len(set(t)) == 3: T += t
n = len(key); raw = struct.pack(f'<{n*3}h', *P)+struct.pack(f'{n*3}b', *N)+struct.pack(f'{n*2}B', *K); raw += b'\0'*(len(raw) & 1); raw += struct.pack(f'<{len(T)}H', *T)
open(HERE+'/src/vehicles/parafoil_shape.js', 'w', encoding='utf8', newline='\n').write('// Made by tools/air/parafoil.py in Blender: the parachute, right half, see shape() in air_models.js. Do not edit by hand.\nexport const PARAFOIL = {n:%d,t:%d,h:1,m:%s,b:"%s"};\n' % (n, len(T)//3, json.dumps([PAINT[k] for k in NAMES]).replace(' ', ''), base64.b64encode(raw).decode()))
print('PARAFOIL corners', n, 'triangles', len(T)//3*2, 'bytes', len(raw))
# to look at it in Blender: z up, mirrored, with paint
me = bpy.data.meshes.new('parafoil')
for v in bm.verts: v.co = Vector((v.co.x, -v.co.z, v.co.y))
bm.to_mesh(me)
for k in NAMES:
    h = PAINT[k].split('|')[0]; m = bpy.data.materials.new(k); m.diffuse_color = [(int(h[i:i+2], 16)/255)**2.2 for i in (0, 2, 4)]+[1]; me.materials.append(m)
for p, f in zip(me.polygons, bm.faces): p.material_index = f[mat]
o = bpy.data.objects.new('parafoil', me); bpy.context.scene.collection.objects.link(o); o.modifiers.new('mirror', 'MIRROR'); bpy.ops.wm.save_as_mainfile(filepath=HERE+'/wip/trees9/parafoil.blend')
