"""Skins of the two jets of the air base, for src/vehicles/fighter_shapes.js. Run inside Blender (scene JET9).
BAAJ: from the CC0 model "Lockheed Martin F-22 Raptor" by mgg8 (Sketchfab), made much lighter; without wheels, weapons and seat. MACHRANGA: modelled here from cross sections, one engine.
Game axes: x right, y up, nose to -z, wheels on y 0. Only the right half, the game mirrors it; same packing as aircraft.py: place, normal, paint and shade, triangles."""
import bpy, bmesh, math, struct, base64, json
from mathutils import Vector, Matrix
GLB = 'E:/fahim/Shorts/asset_inbox/passive_radar/f22a/source/lockheed-martin-f-22-raptor.glb'
MATS = ['9fcfe0|camo', 'b4d2dc|paint', 'c3cacd|paint', '14171a|matt', '6d7277|metal', '20140a|clear', '10ff50|white', '2a2d31|metal']
CAMO, BELLY, NOSE, DARK, STEEL, GLASS, LAMP, HOT = range(8)
def scene():
    s = bpy.data.scenes.get('JET9') or bpy.data.scenes.new('JET9'); return s
# ---------------------------------------------------------------- the first jet
K1, UP1 = .80, .06
def raptor():
    """[(bmesh of the right half, paint chooser)] in game metres"""
    s = scene(); out = []; T = Matrix(((-K1, 0, 0, 0), (0, 0, K1, UP1), (0, K1, 0, 0), (0, 0, 0, 1)))
    for o in [o for o in s.objects if o.type == 'MESH']:
        n = o.name.split('.')[0]
        if n in ('main_bay_door_1', 'stinger_light', 'tip_light_1', 'tip_light_-1'): continue
        bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=2e-4)
        if n == 'aces_ii':   # only the boxes of the nozzles and the throats of the air intakes
            seen = set(); kill = []
            for f in bm.faces:
                if f in seen: continue
                st = [f]; seen.add(f); part = []
                while st:
                    x = st.pop(); part.append(x)
                    for e in x.edges:
                        for g in e.link_faces:
                            if g not in seen: seen.add(g); st.append(g)
                Y = [v.co.y for f in part for v in f.verts]; Z = [v.co.z for f in part for v in f.verts]
                if not (min(Y) > 6.2 and max(Z) < 2.4 or min(Y) > -4.6 and max(Y) < -2.7 and max(Z) < 2.0 and min(Z) > 1.13 and len(part) == 16): kill += part
            bmesh.ops.delete(bm, geom=kill, context='FACES')
        bm.transform(T); out.append((n, half(bm)))
    return out
def half(bm):
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0), plane_no=(-1, 0, 0), clear_outer=True, dist=1e-4)
    for v in bm.verts:
        if abs(v.co.x) < 2e-3: v.co.x = 0
    bmesh.ops.triangulate(bm, faces=bm.faces); return bm
def thin(bm, n):
    """Down to n triangles; the cut edge in the middle stays."""
    s = scene(); k = len(bm.faces)
    if k <= n: return bm.copy()
    me = bpy.data.meshes.new('t'); bm.to_mesh(me); o = bpy.data.objects.new('t', me); s.collection.objects.link(o); g = o.vertex_groups.new(name='g'); mid = [v.index for v in me.vertices if v.co.x > 1e-3]; g.add(mid, 1.0, 'REPLACE')
    m = o.modifiers.new('d', 'DECIMATE'); m.ratio = n / k; m.vertex_group = 'g'; m.vertex_group_factor = .25
    d = bpy.context.evaluated_depsgraph_get(); s.view_layers[0].update(); e = o.evaluated_get(s.view_layers[0].depsgraph); r = bmesh.new(); r.from_mesh(e.to_mesh()); bpy.data.objects.remove(o, do_unlink=True); bpy.data.meshes.remove(me); bmesh.ops.triangulate(r, faces=r.faces); return r
# ---------------------------------------------------------------- the second jet
def spline(X, Y):
    n = len(X); d = [(Y[i+1]-Y[i])/(X[i+1]-X[i]) for i in range(n-1)]; m = [d[0]] + [0 if d[i-1]*d[i] <= 0 else 2*d[i-1]*d[i]/(d[i-1]+d[i]) for i in range(1, n-1)] + [d[-1]]
    def f(x):
        i = max(0, min(n-2, next((j for j in range(n-1) if x <= X[j+1]), n-2))); h = X[i+1]-X[i]; t = min(1, max(0, (x-X[i])/h)); return (2*t**3-3*t*t+1)*Y[i]+(t**3-2*t*t+t)*h*m[i]+(-2*t**3+3*t*t)*Y[i+1]+(t**3-t*t)*h*m[i+1]
    return f
# z, half width of the belly, bottom, chine x, chine y, shoulder x, shoulder y, top
SEC = [(-7.75, .01, -.10, .02, -.08, .01, -.06, -.05), (-7.2, .12, -.33, .30, -.08, .16, .13, .18), (-6.3, .28, -.55, .60, -.04, .34, .36, .46), (-5.3, .42, -.70, .86, .02, .50, .58, .72), (-4.3, .55, -.78, 1.02, .08, .62, .72, .86), (-3.5, .62, -.82, 1.10, .12, .72, .84, 1.00), (-2.4, .70, -.86, 1.20, .16, .85, 1.02, 1.22), (-1.0, .80, -.88, 1.45, .20, .95, 1.06, 1.30), (1.0, .85, -.88, 1.70, .20, 1.0, 1.00, 1.24), (3.0, .80, -.84, 1.70, .18, .95, .88, 1.10), (4.8, .66, -.70, 1.55, .14, .85, .74, .92), (6.1, .55, -.52, 1.25, .10, .68, .60, .72)]
def machranga(lv):
    """lv 2 fine, 1 phone, 0 far -> [(name, bmesh)]"""
    F = [spline([q[0] for q in SEC], [q[k] for q in SEC]) for k in range(8)]; nz = (7, 16, 34)[lv]; r3 = (1, 2, 4)[lv]; out = []
    def new(): return bmesh.new()
    def quad(b, P): b.faces.new([b.verts.new(p) for p in P])
    def grid(b, G):
        V = [[b.verts.new(p) for p in r] for r in G]
        for i in range(len(G)-1):
            for j in range(len(G[0])-1):
                q = [V[i][j], V[i+1][j], V[i+1][j+1], V[i][j+1]]; b.faces.new(q)
    def ring(z):
        w, lo, cx, cy, sx, sy, t = [F[k](z) for k in range(1, 8)]; k = r3; P = [(0, lo, z), (w, lo, z)]
        q = lambda a, m, c, n: [tuple((1-t_)**2*a[i]+2*t_*(1-t_)*m[i]+t_*t_*c[i] for i in (0, 1)) + (z,) for t_ in [j/n for j in range(1, n+1)]]
        P += q((w, lo), (cx*.92, lo*.75), (cx, cy), k); P += q((cx, cy), (cx*.80, sy*.62), (sx, sy), k); P += q((sx, sy), (sx*.62, t), (0, t), k); return P
    b = new(); Zs = [-7.75 + 13.85*(i/nz)**1.15 for i in range(nz+1)]; grid(b, [ring(z) for z in Zs]); out.append(('body', b))
    # the air intake beside the pilot: a slanted box growing out of the body, dark mouth
    b = new(); X = (.95, 1.95); zz = [(-3.55, 0), (-2.2, .02), (0, .03), (2.2, .02), (4.4, -.35), (5.9, -.75)]
    def box(z, d, k=0): x1 = X[1] + d; return [(.6, -.80+k*.0, z), (1.35+d*.5, -.86, z), (x1, -.18, z-.0), (x1-.10, .38, z), (.80, .92, z)]
    G = [box(z, d) for z, d in zz]; lip = [(p[0], p[1], z) for p, z in zip(G[0], (-3.1, -3.25, -3.85, -3.75, -3.0))]; G[0] = lip; grid(b, G); out.append(('intake', b))
    b = new(); m = [(p[0]-(.05 if p[0] > 1 else 0), p[1]*.96, p[2]+.12) for p in lip]; b.faces.new([b.verts.new(p) for p in m]); out.append(('mouth', b))
    # wing, tail, fin: thin boards with a sharp front edge
    def board(A, B, t, fin=False, n=1):
        b = new()
        def prof(q, th): x, y, z0, z1 = q; l = z1-z0; P = [(z0, 0), (z0+l*.30, 1), (z0+l*.72, .75), (z1, 0), (z0+l*.72, -.55), (z0+l*.30, -.75), (z0, 0)]; P = P if lv else [P[0], P[1], P[3], P[5], P[6]]; return [((x+th*h*.86, y-th*h*.45, z) if fin else (x, y+th*h, z)) for z, h in P]
        grid(b, [prof(A, t[0]), prof(B, t[1])]); f = prof(B, t[1])[:-1]; b.faces.new([b.verts.new(p) for p in f]); return b
    out.append(('wing', board((1.55, .22, -1.35, 4.35), (5.35, .12, 1.75, 3.35), (.13, .035)))); out.append(('tail', board((1.25, .10, 4.35, 7.0), (3.45, .06, 6.3, 7.75), (.07, .03)))); out.append(('fin', board((1.22, .62, 2.9, 5.9), (2.18, 3.05, 5.35, 6.75), (.08, .03), True)))
    b = new(); grid(b, [[(1.0, -.35, z), (1.62, -.10, z), (1.55, .30, z), (.95, .62, z)] for z in (3.6, 5.2, 6.9)]); out.append(('boom', b))   # what carries tail and fin
    # the nozzle: round, with a toothed rim, dark inside
    n = (6, 12, 20)[lv]; b = new(); g = new(); A = [-math.pi/2 + math.pi*i/n for i in range(n+1)]; c = lambda r, z, i, tooth=0: (max(0, math.cos(A[i])*r) if 0 < i < n else 0, .08+math.sin(A[i])*r, z+(tooth if i % 2 else 0))
    grid(b, [[c(r, z, i, t) for i in range(n+1)] for r, z, t in ((.74, 5.7, 0), (.72, 6.5, 0), (.56, 7.45, .16))]); grid(g, [[c(r, z, i, t) for i in range(n+1)] for r, z, t in ((.55, 7.44, .16), (.62, 6.6, 0), (.05, 6.5, 0))]); out.append(('nozzle', b)); out.append(('hot', g))
    # canopy
    b = new(); nn, mm = (3, 6, 12)[lv], (2, 4, 7)[lv]; grid(b, [[(math.sin(math.pi*min(1, i/nn))**.62*.50*math.cos(math.pi/2*j/mm), F[7](z)-.30+(math.sin(math.pi*i/nn)**.70*.74+.0)*math.sin(math.pi/2*j/mm), z) for j in range(mm+1)] for i in range(nn+1) for z in [-5.55+3.05*(i/nn)]]); out.append(('canopy', b))
    k = .86; res = []
    for name, b in out:
        for v in b.verts: v.co = Vector((v.co.x*k, v.co.y*k+1.62, v.co.z*k))
        bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-3); bmesh.ops.dissolve_degenerate(b, edges=b.edges, dist=1e-4); bmesh.ops.triangulate(b, faces=b.faces); res.append((name, b))
    return res
# ---------------------------------------------------------------- packing
def outward(name, b):
    """Faces of the open shells look away from the middle line of their part."""
    b.normal_update(); C = Vector((0, 0, 0)); n = 0
    for v in b.verts: C += v.co; n += 1
    C /= max(1, n); side = name in ('body', 'nozzle', 'canopy', 'hot')
    for f in b.faces:
        c = f.calc_center_median(); o = c - (Vector((0, C.y if name != 'body' else 1.65, c.z)) if side else C if name in ('wing', 'tail', 'fin') else Vector((.9, 1.5, c.z)))
        if name in ('wing', 'tail'): o = Vector((0, c.y-near(b, c), 0)) if False else o
        if (f.normal.dot(o) < 0) != (name == 'hot'): f.normal_flip()
def pack(parts, paint, crease=38):
    P, N, K, T, key = [], [], [], [], {}; cr = math.cos(math.radians(crease))
    for name, b in parts:
        b.normal_update(); b.faces.ensure_lookup_table()
        for f in b.faces:
            if f.calc_area() < 1e-7: continue
            m, ao = paint(name, f); t = []
            for l in f.loops:
                v = l.vert; s = Vector()
                for g in v.link_faces:
                    if g.normal.dot(f.normal) > cr: s += g.normal * g.calc_area()
                if v.co.x < 1e-3 and abs(f.normal.x) < .8 and name not in ('fin',): s.x = 0
                s = s.normalized() if s.length > 1e-9 else f.normal; k = (tuple(round(q*2500) for q in v.co), tuple(round(q*126) for q in s), m, ao)
                if k not in key: key[k] = len(key); P += k[0]; N += k[1]; K += [m, ao]
                t.append(key[k])
            if len(set(t)) == 3: T += t
    n = len(key); assert n < 65536; raw = struct.pack(f'<{n*3}h', *P) + struct.pack(f'{n*3}b', *N) + struct.pack(f'{n*2}B', *K)
    if len(raw) % 2: raw += b'\0'
    raw += struct.pack(f'<{len(T)}H', *T); return dict(n=n, t=len(T)//3, h=1, m=MATS, b=base64.b64encode(raw).decode())
def paint1(name, f):
    c = f.calc_center_median()
    if name == 'canopy': return GLASS, 255
    if name == 'inlet': return DARK, 110
    if name == 'aces_ii': return (HOT if c.z > 4.9 and .25 < c.x < .85 and f.normal.length and abs(f.normal.y) < .75 else STEEL if c.z > 4 else DARK), 200
    if c.z < -6.35: return NOSE, 255
    return (BELLY if f.normal.y < -.55 else CAMO), 255
def paint2(name, f):
    c = f.calc_center_median()
    if name == 'canopy': return GLASS, 255
    if name in ('mouth', 'hot'): return DARK, 120
    if name == 'nozzle': return STEEL, 255
    if name == 'body' and c.z < -5.75: return NOSE, 255
    return (BELLY if f.normal.y < -.55 else CAMO), 255
def dark(S): S['m'] = [m.replace('clear', 'glass') for m in MATS]; return S   # far away the canopy is not seen through
def build(out=None):
    old = bpy.context.window.scene; bpy.context.window.scene = scene(); R = raptor(); A, B = [], []
    try:
        full = {n: len(b.faces) for n, b in R}; W = dict(aileron=1.0, boom_1=1.55, canopy=.34, fin_1=.36, fin_root_fairing_1=.08, inlet=.06, aces_ii=.10); w = sum(W.values())
        for tot in (3000, 1150, 230):
            L = [(n, thin(b, max(6, int(tot*W[n]/w)))) for n, b in R if tot > 300 or n not in ('inlet', 'aces_ii', 'fin_root_fairing_1')]; A.append(dict(body=pack(L, paint1)))
        dark(A[2]['body'])
        for lv in (2, 1, 0):
            L = machranga(lv)
            for n, b in L: outward(n, b)
            B.append(dict(body=pack(L, paint2)))
        dark(B[2]['body'])
    finally: bpy.context.window.scene = old
    print('baaj', [q['body']['t']*2 for q in A], 'machranga', [q['body']['t']*2 for q in B])
    if out:
        j = lambda L: '[' + ','.join('{body:{n:%d,t:%d,h:1,m:%s,b:"%s"}}' % (q['body']['n'], q['body']['t'], json.dumps(q['body']['m']), q['body']['b']) for q in L) + ']'
        open(out, 'w', encoding='utf8', newline='\n').write('// Made by tools/air/fighters.py in Blender (scene JET9): skins of the two jets of the air base. Right half only, see shape() in air_models.js. The first comes from a CC0 model by mgg8 (Sketchfab), changed. Do not edit by hand.\nexport const BAAJ = ' + j(A) + ';\nexport const MACHRANGA = ' + j(B) + ';\n')
