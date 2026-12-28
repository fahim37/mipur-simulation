"""The ring skywalk over the crossing of Mirpur 10: an invented, modern footbridge, modelled in Blender.
Run inside Blender (exec, or blender --background --python). Writes src/world/m10_ring_shape.js in two levels of detail and leaves the fine one in the scene 'Mirpur 10 ring'.
Plan in game metres round the middle C: x east, z south, y up; Blender gets (x, -z, y)."""
import bpy, bmesh, math, struct, base64, json
from mathutils import Vector
from mathutils.geometry import convex_hull_2d
HERE = 'E:/fahim/Game/mirpur-map'
C = (-8.7, -21.5); Y = 5.7; HW = 2.15
ARMS = [(-28.9, -30.6), (11.6, -9.4), (2, -42.1), (-19.9, -2.5)]
ENDS = [[(-40.5, -27.6), (-32.6, -42.4)], [(13.6, -1.0), (21.8, -13.0)], [(-1.1, -52.7), (12.1, -43.4)], [(-18.3, 6.1), (-29.0, -0.8)]]
SL, SW, Y0 = 9.6, 2.2, .16                       # stairs: run, width, foot
# name: colour | layer | rough | metal | dirt      (layers: src/world/layers.js)
PAINT = {'white': '#eef0ee|14|0.6|0.05|0.05', 'under': '#eceeec|14|0.9|0.05|0.02', 'wood': '#ffd9a8|6|0.8|0|0.02', 'deck': '#b5afa3|14|1.3|0|0.12', 'inlay': '#1f8f8a|14|0.8|0|0.15', 'steel': '#d3d8da|11|0.45|0.7|0.08', 'dark': '#2b3236|14|0.7|0.2|0.1',
         'aqua': '#86b5b8|14|0.2|0.25|0.05', 'sky': '#4d8aa3|14|0.2|0.25|0.05', 'frit': '#e3efee|14|0.35|0.1|0.05', 'tread': '#aaa498|14|1.3|0|0.15', 'nose': '#e0a63a|14|0.8|0|0.1', 'letter': '#f7f8f6|14|0.5|0.05|0.04', 'gold': '#d9a441|11|0.4|0.7|0.05', 'con': '#c9c7c0|14|1.4|0|0.25'}
NAMES = list(PAINT)
def rad(t): return 19.55 + 1.45*math.cos(4*(t-math.radians(29)))      # the corners lie at 31, 120, 204 and 297 degrees
def mid(t): r = rad(t); return Vector((math.cos(t)*r, math.sin(t)*r))
N0 = 720; tab = [mid(i/N0*math.tau) for i in range(N0+1)]; cum = [0]
for a, b in zip(tab, tab[1:]): cum.append(cum[-1]+(b-a).length)
LEN = cum[-1]
def at(s):                                       # arc length -> point, along, outward
    s %= LEN; lo, hi = 0, N0
    while hi-lo > 1:
        m = (lo+hi)//2
        if cum[m] <= s: lo = m
        else: hi = m
    t = (lo+(s-cum[lo])/(cum[hi]-cum[lo]))/N0*math.tau; d = (mid(t+1e-3)-mid(t-1e-3)).normalized(); return mid(t), d, Vector((d.y, -d.x))
arc = lambda th: cum[int(round((th % math.tau)/math.tau*N0))]
def nearest(p): return min(range(N0), key=lambda i: (tab[i]-p).length)
arms = [Vector((a[0]-C[0], a[1]-C[1])) for a in ARMS]
stairs = []; lands = []
for a, e2 in zip(arms, ENDS):
    pts = []; mine = []
    for e in e2:
        u = (Vector((e[0]-C[0], e[1]-C[1]))-a).normalized(); n = Vector((-u.y, u.x)); top = a+u*1.6; stairs.append((top, u, n)); mine.append((top, u, n)); pts += [top+n*SW/2, top-n*SW/2]
    s = cum[nearest(a)]; pts += [at(s+d)[0]+at(s+d)[2]*(HW-.3) for d in (-3.4, -1.7, 0, 1.7, 3.4)]
    h = [pts[i] for i in convex_hull_2d(pts)]; area = sum(h[i].x*h[(i+1) % len(h)].y-h[(i+1) % len(h)].x*h[i].y for i in range(len(h)))
    lands.append((h if area > 0 else h[::-1], mine, s))
def inside(p, h, m=0): return all((h[(i+1) % len(h)]-h[i]).cross(p-h[i])/(h[(i+1) % len(h)]-h[i]).length > m for i in range(len(h)))
class Mesh:
    def __init__(s): s.F = []
    def face(s, P, m, smooth=None): s.F.append(([Vector(p) for p in P], m, smooth))
    def quad(s, a, b, c, d, m, out=None):
        P = [Vector(p) for p in (a, b, c, d)]; n = (P[2]-P[0]).cross(P[3]-P[1])
        if out is not None and n.dot(Vector(out)) < 0: P = P[::-1]
        s.F.append((P, m, None))
    def box(s, o, ax, ay, az, m, skip=''):       # centre and three half axes
        o, ax, ay, az = (Vector(v) for v in (o, ax, ay, az))
        for k, (n, p, q) in {'X': (ax, ay, az), 'x': (-ax, ay, az), 'Y': (ay, ax, az), 'y': (-ay, ax, az), 'Z': (az, ax, ay), 'z': (-az, ax, ay)}.items():
            if k not in skip: s.quad(o+n-p-q, o+n+p-q, o+n+p+q, o+n-p+q, m, n)
    def tube(s, P, R, n, m, caps=False):         # round bar through points
        P = [Vector(p) for p in P]; R = R if isinstance(R, (list, tuple)) else [R]*len(P); rings = []; ref = None
        for i, p in enumerate(P):
            d = ((P[min(i+1, len(P)-1)]-P[max(i-1, 0)])).normalized(); ref = ref if ref is not None else (Vector((0, 1, 0)) if abs(d.y) < .9 else Vector((1, 0, 0))); u = d.cross(ref).normalized(); w = u.cross(d); ref = w
            rings.append([(p+(u*math.cos(k/n*math.tau)+w*math.sin(k/n*math.tau))*R[i], u*math.cos(k/n*math.tau)+w*math.sin(k/n*math.tau)) for k in range(n)])
        for a, b in zip(rings, rings[1:]):
            for k in range(n):
                j = (k+1) % n; f = [a[k], a[j], b[j], b[k]]; nn = (f[2][0]-f[0][0]).cross(f[3][0]-f[1][0]); f = f if nn.dot(f[0][1]+f[1][1]) > 0 else f[::-1]; s.F.append(([q[0] for q in f], m, [q[1] for q in f]))
        if caps: s.face([q[0] for q in rings[-1]], m)
def V(p, y): return Vector((p.x, y, p.y))
def lift(s): return 1+.05*math.cos(4*(s/LEN*math.tau)+1)
RIB = [(2.12, .0), (2.42, 1.15), (2.30, 2.15), (1.55, 2.78), (.2, 3.02), (-1.2, 2.95), (-2.25, 2.68)]     # (outward, up): the ribs stand outside and lean over the deck
HULL = [(HW+.12, .14), (HW+.16, -.16), (HW-.35, -.52), (.95, -.86), (-.95, -.86), (-HW+.35, -.52), (-HW-.16, -.16), (-HW-.12, .14)]
def build(low):
    M = Mesh(); n = 48 if low else 96; S = [LEN*i/n for i in range(n+1)]
    X = lambda s, o, y: (lambda q: V(q[0]+q[2]*o, Y+y))(at(s))
    # hull with a warm wooden belly, deck with an inlaid line, kerbs
    for a, b in zip(S, S[1:]):
        qa, qb = at(a), at(b)
        for i, ((o0, y0), (o1, y1)) in enumerate(zip(HULL, HULL[1:])):
            nx, ny = (y0-y1), (o1-o0); l = math.hypot(nx, ny); nx, ny = nx/l, ny/l; nx, ny = (nx, ny) if i in (0, 1, 2) and nx > 0 or i > 3 and nx < 0 or i == 3 and ny < 0 else (-nx, -ny)
            na, nb = (Vector((q[2].x*nx, ny, q[2].y*nx)) for q in (qa, qb)); P = [X(a, o0, y0), X(b, o0, y0), X(b, o1, y1), X(a, o1, y1)]; NN = [na, nb, nb, na]
            if (P[2]-P[0]).cross(P[3]-P[1]).dot(na) < 0: P, NN = P[::-1], NN[::-1]
            M.F.append((P, 'wood' if i == 3 else 'white' if i in (0, 6) else 'under', NN))
        for o0, o1, m in ((-HW-.12, -HW, 'white'), (HW, HW+.12, 'white')): M.quad(X(a, o0, .14), X(b, o0, .14), X(b, o1, .14), X(a, o1, .14), m, (0, 1, 0))
        for o, d in ((-HW, 1), (HW, -1)): M.quad(X(a, o, 0), X(b, o, 0), X(b, o, .14), X(a, o, .14), 'white', V(qa[2]*d, 0))
        for o0, o1, m in ((-HW, -1.15, 'deck'), (-1.15, -.95, 'inlay'), (-.95, HW, 'deck')): M.quad(X(a, o0, 0), X(b, o0, 0), X(b, o1, 0), X(a, o1, 0), m, (0, 1, 0))
    # ribs and roof
    k = 28 if low else 56
    for i in range(k):
        s = LEN*i/k; q = at(s); along = V(q[1], 0); prev = None; L = lift(s)
        for j, (o, y) in enumerate(RIB):
            t = j/(len(RIB)-1); w, h = .055, .15-.09*t; c = X(s, o, y*L); a = RIB[max(j-1, 0)]; b = RIB[min(j+1, len(RIB)-1)]; tx, ty = b[0]-a[0], b[1]-a[1]; l = math.hypot(tx, ty); no = Vector((q[2].x*ty/l, -tx/l, q[2].y*ty/l)); r = [c+along*w+no*h, c-along*w+no*h, c-along*w-no*h, c+along*w-no*h]
            if prev:
                for e in range(4):
                    f = (e+1) % 4; M.quad(prev[e], prev[f], r[f], r[e], 'white', (prev[e]+prev[f]-prev[(e+2) % 4]-prev[(e+3) % 4]))
            prev = r
        s1 = LEN*(i+1)/k; L1 = lift(s1); G = [RIB[2], RIB[3], RIB[4], RIB[5], RIB[6]]
        for j, (g0, g1) in enumerate(zip(G, G[1:])):
            P = [X(s, g0[0], g0[1]*L+.13), X(s1, g0[0], g0[1]*L1+.13), X(s1, g1[0], g1[1]*L1+.13), X(s, g1[0], g1[1]*L+.13)]; m = ['sky', 'aqua', 'frit', 'frit'][j] if i % 7 else ['sky', 'sky', 'aqua', 'aqua'][j]; up = (q[2].x*(1.2 if j == 0 else .2), 1, q[2].y*(1.2 if j == 0 else .2)); M.quad(*P, m, up); M.quad(*[p-Vector((0, .02, 0)) for p in P], 'frit' if m == 'frit' else m, tuple(-v for v in up))
        M.tube([X(s, RIB[6][0], RIB[6][1]*L+.06), X(s1, RIB[6][0], RIB[6][1]*L1+.06)], .06, 4 if low else 6, 'white')
    # railing: slim posts, four cables, a round handrail; open where a landing joins on the outside
    m = 60 if low else 120; walls = []
    for side in (-1, 1):
        o = side*(HW-.03); run = []
        for i in range(m+1):
            s = LEN*i/m; p = at(s)[0]+at(s)[2]*o; free = side < 0 or not any(inside(p, h, .02) for h, _, _ in lands)
            if free: run.append(s)
            if not free or i == m:
                if len(run) > 1: rail(M, [X(q, o, 0) for q in run], low)
                run = []
        for i in range(48):
            a, b = LEN*i/48, LEN*(i+1)/48; pa, pb = (at(q)[0]+at(q)[2]*o for q in (a, b))
            if side < 0 or not (inside(pa, [*lands[0][0]], .02) or any(inside(pa, h, .02) or inside(pb, h, .02) for h, _, _ in lands)): walls.append([*pa, *pb, Y-.4, Y+1.4])
    # landings
    walk = []
    for h, mine, s0 in lands:
        c = sum(h, Vector((0, 0)))/len(h); M.face([V(p, Y+.012) for p in (h[::-1])], 'deck'); M.face([V(p, Y-.42) for p in h], 'wood')
        for i, p in enumerate(h):
            q = h[(i+1) % len(h)]; M.quad(V(p, Y-.42), V(q, Y-.42), V(q, Y+.012), V(p, Y+.012), 'white', V((p+q)/2-c, 0)); g = (p+q)/2; ring = tab[nearest(g)]; outer = (g-ring).length > HW-.05 and g.length > ring.length
            if not outer or (p-q).length < .25: continue
            l = (q-p).length; d = (q-p)/l; parts = [(0, l)]      # open where a stair comes up
            for t, u_, n_ in mine:
                e = [(t+n_*w*(SW/2+.04)-p) for w in (-1, 1)]; v = sorted(x.dot(d) for x in e)
                if min(abs(x.cross(d)) for x in e) > .5 or abs(d.dot(u_)) > .7: continue
                parts = [r for a_, b_ in parts for r in ((a_, min(b_, v[0])), (max(a_, v[1]), b_)) if r[1]-r[0] > .2]
            for a_, b_ in parts:
                k = max(1, round((b_-a_)/1.0)); rail(M, [V(p+d*(a_+(b_-a_)*i/k), Y) for i in range(k+1)], low); walls.append([*(p+d*a_), *(p+d*b_), Y-.4, Y+1.4])
        walk.append([[round(v, 3) for v in p] for p in h])
    # columns: a trunk that opens into four arms, like a tree
    for (h, mine, s0), a in zip(lands, arms):
        nn = 8 if low else 14; M.tube([V(a, 0), V(a, .46), V(a, .54)], [.72, .72, .66], nn, 'dark', True); q = at(s0); inw = q[0]-a
        M.tube([V(a, .4), V(a, 1.6), V(a+inw*.08, 3.0)], [.40, .30, .27], nn, 'white')
        for d in (-4.6, -1.7, 1.7, 4.6):
            e = at(s0+d)[0]; K = [(0, 2.9), (.18, 3.65), (.45, 4.25), (1, 4.92)]; st = a+inw*.08; M.tube([V(st+(e-st)*t, y) for t, y in K], [.24, .19, .16, .13], max(5, nn-6), 'white')
    # stairs: two deep white strings, stone treads with an amber nose
    ns = 17 if low else 34
    for top, u, n in stairs:
        P = lambda t, w, y: V(top+u*SL*(1-t)+n*w, Y0+(Y-Y0)*t+y)
        for w in (-1, 1):
            o = w*SW/2; out = V(n*w, 0)
            for e, dd in ((o-.05, -out), (o+.05, out)): M.quad(P(0, e, -.16), P(1, e, -.34), P(1, e, .13), P(0, e, .2), 'white', dd)
            M.quad(P(0, o-.05, .2), P(0, o+.05, .2), P(1, o+.05, .13), P(1, o-.05, .13), 'white', (0, 1, 0)); M.quad(P(0, o-.05, -.16), P(0, o+.05, -.16), P(1, o+.05, -.34), P(1, o-.05, -.34), 'white', (0, -1, 0))
            rail(M, [P(i/8, o, .05) for i in range(9)], low)
        for i in range(ns):
            t0, t1 = i/ns, (i+1)/ns; y = Y0+(Y-Y0)*t1; A = lambda t, w, yy: V(top+u*SL*(1-t)+n*w, yy); w = SW/2-.04; M.quad(A(t0, -w, y), A(t0, w, y), A(t1, w, y), A(t1, -w, y), 'tread', (0, 1, 0)); M.quad(A(t0, -w, y-.05), A(t0, w, y-.05), A(t0, w, y), A(t0, -w, y), 'nose', V(u, 0))
            if not low: M.quad(A(t0, -w, y-.05), A(t0, w, y-.05), A(t1, w, y-.05), A(t1, -w, y-.05), 'under', (0, -1, 0))
        for w in (-1, 1): M.tube([V(top+u*SL*.42+n*w*(SW/2-.12), .0), P(.58, w*(SW/2-.12), -.2)], .09, 5 if low else 8, 'white')
    # the name in big letters on the roof, one for each of the four corners
    for th in (34, 124, 214, 304): letters(M, X, cum[int(th/360*N0)], 1, 2.0, low, .55, 3.5)
    return M, walls, walk
def rail(M, P, low):
    up = Vector((0, 1, 0)); M.tube([p+up*1.12 for p in P], .038, 3 if low else 5, 'gold')
    for a, b in zip(P, P[1:]):                   # a cable is thinner than a dot of the picture: a strip seen from both sides does
        for y in ((.35, .75) if low else (.2, .42, .64, .88)): q = [a+up*(y-.012), b+up*(y-.012), b+up*(y+.012), a+up*(y+.012)]; M.quad(*q, 'steel'); M.quad(*q[::-1], 'steel')
    for i in range(0, len(P), 2 if low or len(P) > 60 and False else 1):
        a = P[i]; d = (P[min(i+1, len(P)-1)]-P[max(i-1, 0)]); d.y = 0; d.normalize(); w = d.cross(up); M.box(a+up*.56, d*.012, up*.56, w*.035, 'white', 'y' if not low else 'yY')
_txt = {}
def glyphs(size, low):
    key = (size, low)
    if key in _txt: return _txt[key]
    cu = bpy.data.curves.new('name', 'FONT'); cu.font = bpy.data.fonts.load('C:/Windows/Fonts/Nirmala.ttc', check_existing=True); cu.body = '\u09bf\u09ae\u09b0\u09aa\u09c1\u09b0 \u09e7\u09e6'; cu.size = size; cu.extrude = .012 if low else .09; cu.offset = .018; cu.align_x = 'CENTER'; cu.resolution_u = 1
    o = bpy.data.objects.new('name', cu); bpy.context.scene.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = o.evaluated_get(dg).to_mesh(); F = [([me.vertices[i].co.copy() for i in p.vertices]) for p in me.polygons]
    if low: F = [f for f in F if max(v.z for v in f)-min(v.z for v in f) < 1e-4]      # phones: only the two faces of the thin letters
    bpy.data.objects.remove(o); _txt[key] = F; return F
def letters(M, X, s, side, size, low, d, base):
    F = glyphs(size, low)
    for f in F:                                  # each point is bent round the ring; read from the side they look to
        P = []
        for v in f: P.append(X(s-side*v.x, side*(d+v.z), base+v.y))
        M.face(P, 'letter')
    xs = [v.x for f in F for v in f]; a, b = min(xs)-.2, max(xs)+.2; k = 8
    for y in (base-.08, base+size*.62): M.tube([X(s+a+(b-a)*i/k, side*(d-.16), y) for i in range(k+1)], .05, 4, 'steel')
    for i in range(0, k+1, 2): sx = s+a+(b-a)*i/k; M.tube([X(sx, side*(d-.16), base+size*.62), X(sx, side*(d-.16), 2.9)], .045, 4, 'steel')
def pack(M):
    P, Nn, K, T, key = [], [], [], [], {}
    for f, m, NN in M.F:
        nf = Vector()
        for i in range(1, len(f)-1): nf += (f[i]-f[0]).cross(f[i+1]-f[0])
        if nf.length < 1e-7: continue
        nf.normalize(); ids = []
        for i, p in enumerate(f):
            n = NN[i] if NN else nf; k = (*(round(q*850) for q in p), *(max(-127, min(127, round(q*127))) for q in n), NAMES.index(m))
            if k not in key: key[k] = len(key); P += k[:3]; Nn += k[3:6]; K.append(k[6])
            ids.append(key[k])
        for i in range(1, len(f)-1): T += [ids[0], ids[i], ids[i+1]]
    n = len(key); assert n < 65536; raw = struct.pack(f'<{n*3}h', *P)+struct.pack(f'{n*3}b', *Nn)+struct.pack(f'{n}B', *K); raw += b'\0'*(len(raw) & 1)+struct.pack(f'<{len(T)}H', *T); return n, len(T), base64.b64encode(raw).decode()
def show(M):
    sc = bpy.data.scenes.get('Mirpur 10 ring') or bpy.data.scenes.new('Mirpur 10 ring')
    for o in list(sc.collection.objects): bpy.data.objects.remove(o)
    bm = bmesh.new()
    for f, m, NN in M.F:
        g = bm.faces.new([bm.verts.new((p.x, -p.z, p.y)) for p in f]); g.material_index = NAMES.index(m); g.smooth = bool(NN)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.0004); me = bpy.data.meshes.new('ring skywalk'); bm.to_mesh(me); bm.free()
    for k in NAMES:
        c, l, r, mt, d = PAINT[k].split('|'); m = bpy.data.materials.get('m10_'+k) or bpy.data.materials.new('m10_'+k); m.use_nodes = True; rgb = [(int(c[i:i+2], 16)/255)**2.2 for i in (1, 3, 5)]+[1]; m.diffuse_color = rgb; b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = rgb; b.inputs['Metallic'].default_value = float(mt); b.inputs['Roughness'].default_value = min(1, float(r)*.6); me.materials.append(m)
    o = bpy.data.objects.new('ring skywalk', me); sc.collection.objects.link(o)
    g = bpy.data.meshes.new('ground'); g.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)]); go = bpy.data.objects.new('ground', g); mg = bpy.data.materials.get('m10_ground') or bpy.data.materials.new('m10_ground'); mg.use_nodes = True; next(x for x in mg.node_tree.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Base Color'].default_value = (.09, .09, .095, 1); g.materials.append(mg); sc.collection.objects.link(go)
    li = bpy.data.lights.new('sun', 'SUN'); li.energy = 3.5; li.angle = .02; lo = bpy.data.objects.new('sun', li); lo.rotation_euler = (.85, .15, .6); sc.collection.objects.link(lo)
    w = bpy.data.worlds.get('m10_sky') or bpy.data.worlds.new('m10_sky'); w.use_nodes = True; bg = next(x for x in w.node_tree.nodes if x.type == 'BACKGROUND'); bg.inputs[0].default_value = (.55, .7, .95, 1); bg.inputs[1].default_value = .7; sc.world = w
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); cam.location = (-19, -26, 1.7); cam.rotation_euler = (Vector((9, 18, 5.5))-cam.location).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 22; sc.collection.objects.link(cam); sc.camera = cam
    if bpy.context.window: bpy.context.window.scene = sc
out = {}
for name, low in (('low', True), ('high', False)):
    M, walls, walk = build(low); n, t, b = pack(M); out[name] = (n, t, b); print(name, 'corners', n, 'triangles', t//3)
show(M)
J = lambda v: json.dumps(v, separators=(',', ':'))
ring = [[round(v, 3) for v in at(LEN*i/48)[0]]+[round(v, 4) for v in at(LEN*i/48)[2]] for i in range(48)]
with open(HERE+'/src/world/m10_ring_shape.js', 'w', encoding='utf8', newline='\n') as f:
    f.write('// Made by tools/landmarks/m10_ring.py in Blender: the ring skywalk at Mirpur 10, see m10_ring.js. Do not edit by hand.\nexport const RING = { c: %s, y: %s, hw: %s, mats: %s,\n walls: %s,\n lands: %s,\n line: %s,\n stairs: %s,\n feet: %s,\n sl: %s, sw: %s, y0: %s };\n' % (J(list(C)), Y, HW, J([PAINT[k] for k in NAMES]), J([[round(v, 3) for v in w] for w in walls]), J(walk), J(ring), J([[round(v, 4) for v in (*s[0], *s[1])] for s in stairs]), J(ARMS), SL, SW, Y0))
    for k, (n, t, b) in out.items(): f.write('export const %s = { n: %d, t: %d, b: "%s" };\n' % (k.upper(), n, t, b))
print('ring length', round(LEN, 1), 'walls', len(walls))
