"""Three standing figures for the monument in city.py apar(), modelled in Blender: a skeleton of a few points with a thickness at each (skin modifier), rounded once. No faces.
Run in Blender: g = dict(ROOT='E:/fahim/Game/mirpur-map'); exec(open(ROOT + '/tools/landmarks/figures.py').read(), g). Writes figures.json: name -> list of quads [x, y up, z to the front] in cm, feet at 0. Works only in the collection CITY27."""
import bpy, json
from mathutils import Matrix
C = bpy.data.collections.get('CITY27') or bpy.data.collections.new('CITY27')
if C.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(C)
for o in list(C.objects): bpy.data.objects.remove(o)
def fig(name, J, E, x, H, sub=1):
    """J: point -> (x right, y back, z up) in body heights, thickness across and front to back."""
    me = bpy.data.meshes.new(name); ks = list(J); me.from_pydata([J[k][0] for k in ks], [(ks.index(a), ks.index(b)) for a, b in E], []); o = bpy.data.objects.new(name, me); C.objects.link(o); o.location = (x, 0, 0); o.scale = (H,) * 3
    m = o.modifiers.new('skin', 'SKIN'); m.branch_smoothing = .35
    if not me.skin_vertices:
        with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o]): bpy.ops.mesh.customdata_skin_add()
    for i, k in enumerate(ks): v = me.skin_vertices[0].data[i]; v.radius = J[k][1]; v.use_root = i == 0
    s = o.modifiers.new('sub', 'SUBSURF'); s.levels = s.render_levels = sub; return o
def man(armR, armL, legR=(.02, 0), legL=(.02, 0)):
    J = {'hip': ((0, 0, .515), (.090, .068)), 'waist': ((0, 0, .61), (.072, .056)), 'chest': ((0, 0, .715), (.100, .072)), 'neck0': ((0, .006, .795), (.066, .050)), 'neck': ((0, -.002, .85), (.034, .037)), 'head': ((0, -.014, .90), (.057, .066)), 'top': ((0, -.006, .960), (.060, .070))}
    E = [('hip', 'waist'), ('waist', 'chest'), ('chest', 'neck0'), ('neck0', 'neck'), ('neck', 'head'), ('head', 'top')]
    for s, g, A, L in (('R', 1, armR, legR), ('L', -1, armL, legL)):
        J['h' + s] = ((g * .052, 0, .455), (.058, .062)); J['k' + s] = ((g * (.056 + L[0] * .5), -.018 + L[1] * .5, .275), (.043, .048)); J['a' + s] = ((g * (.058 + L[0]), L[1], .06), (.036, .040)); J['t' + s] = ((g * (.064 + L[0]), L[1] - .085, .024), (.036, .024)); E += [('hip', 'h' + s), ('h' + s, 'k' + s), ('k' + s, 'a' + s), ('a' + s, 't' + s)]
        J['s' + s] = ((g * .120, .004, .782), (.044, .046)); J['e' + s] = (A[0], (.034, .035)); J['w' + s] = (A[1], (.025, .026)); J['f' + s] = (A[2], (.028, .023)); E += [('neck0', 's' + s), ('s' + s, 'e' + s), ('e' + s, 'w' + s), ('w' + s, 'f' + s)]
    return J, E
def woman(armR, armL):
    J, E = man(armR, armL); [J.pop(k + s) for k in 'hkat' for s in 'RL']; E = [e for e in E if e[0] in J and e[1] in J]
    J['hip'] = ((0, 0, .50), (.098, .080)); J['waist'] = ((0, 0, .61), (.064, .050)); J['chest'] = ((0, -.006, .715), (.086, .072)); J['sk1'] = ((0, -.004, .33), (.094, .082)); J['sk2'] = ((0, -.006, .14), (.108, .098)); J['sk3'] = ((0, -.008, .012), (.126, .116)); J['bun'] = ((0, .070, .90), (.034, .032)); E += [('hip', 'sk1'), ('sk1', 'sk2'), ('sk2', 'sk3'), ('head', 'bun')]; return J, E
F = {'f1': (*man([(.185, .01, .65), (.20, -.035, .545), (.205, -.06, .505)], [(-.175, .03, .665), (-.115, -.07, .71), (-.075, -.088, .735)], (.02, -.05), (.035, .05)), 20, 4.1),
     'f2': (*man([(.18, 0, .65), (.13, -.085, .58), (.07, -.11, .575)], [(-.18, 0, .655), (-.155, -.05, .55), (-.12, -.09, .52)], (.025, .03), (.03, -.05)), 18.1, 3.9),
     'f3': (*woman([(.155, .015, .655), (.155, -.02, .55), (.15, -.035, .51)], [(-.15, 0, .66), (-.10, -.075, .61), (-.05, -.095, .62)]), 21.9, 3.65)}
O = {n: fig(n, *a) for n, a in F.items()}; dg = bpy.context.evaluated_depsgraph_get(); out = {}
for n, o in O.items():
    m = o.evaluated_get(dg).to_mesh(); H = o.scale[0]; low = min(v.co.z for v in m.vertices); P = [[round(v.co.x * H * 100), round((v.co.z - low) * H * 100), round(-v.co.y * H * 100)] for v in m.vertices]
    out[n] = [[P[i] for i in f.vertices] for f in m.polygons]; print(n, len(out[n]), 'faces, high', max(p[1] for p in P), 'cm', {len(f) for f in out[n]})
json.dump(out, open(ROOT + '/tools/landmarks/figures.json', 'w'), separators=(',', ':'))
