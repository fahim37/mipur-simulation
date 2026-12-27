# Puts the shapes of aircraft.py into the scene AIR9 to look at them (Eevee, simple paints). R from build().
import bpy, math
def scene():
    S = bpy.data.scenes.get('AIR9') or bpy.data.scenes.new('AIR9')
    if not S.world: S.world = bpy.data.worlds.new('AIR9')
    S.world.use_nodes = True; n = next(q for q in S.world.node_tree.nodes if q.type == 'BACKGROUND'); n.inputs[0].default_value = (.55, .68, .85, 1); n.inputs[1].default_value = .9
    return S
def mat(name, hexc, kind):
    m = bpy.data.materials.get('A9_'+name) or bpy.data.materials.new('A9_'+name); m.use_nodes = True; p = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); c = [((int(hexc[i:i+2], 16)/255)**2.2) for i in (0, 2, 4)]
    if kind == 'glass': c = [.01, .014, .016]
    if kind == 'clear': c = [.02, .03, .035]; 
    I = p.inputs; I['Base Color'].default_value = (*c, 1); I['Metallic'].default_value = 1 if kind == 'metal' else 0; I['Roughness'].default_value = {'paint': .3, 'metal': .25, 'glass': .06, 'clear': .05}.get(kind, .75)
    if 'Coat Weight' in I: I['Coat Weight'].default_value = 1 if kind == 'paint' else 0
    if kind == 'clear': I['Alpha'].default_value = .3; 
    if kind in ('white', 'red') : I['Emission Color'].default_value = (*c, 1); I['Emission Strength'].default_value = 3
    m.use_backface_culling = True; return m
def put(S, s, name, MAT, at=(0, 0, 0), off=(0, 0, 0)):
    o = bpy.data.objects.get(name)
    if o: me0 = o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me0)
    P, F, N, M = [], [], [], []
    for t in s.T:
        for e in ((1, -1) if s.half else (1,)):
            v = list(t[1:]) if e > 0 else list(t[1:])[::-1]; b = len(P); F.append((b, b+1, b+2)); M.append(t[0])
            for q in v: x, y, z = q.p[0]*e+off[0], q.p[1]+off[1], q.p[2]+off[2]; P.append((x+at[0], -z+at[1], y+at[2])); N.append((q.n[0]*e, -q.n[2], q.n[1]))
    me = bpy.data.meshes.new(name); me.from_pydata(P, [], F); 
    for m in s.mats: me.materials.append(mat(m, *MAT[m]))
    me.polygons.foreach_set('material_index', M); me.polygons.foreach_set('use_smooth', [True]*len(F)); me.update(); me.normals_split_custom_set([N[l.vertex_index] for l in me.loops]); o = bpy.data.objects.new(name, me); S.collection.objects.link(o); return o
def light(S):
    if 'A9_sun' not in S.objects:
        l = bpy.data.lights.new('A9_sun', 'SUN'); l.energy = 3.4; l.angle = .02; o = bpy.data.objects.new('A9_sun', l); o.rotation_euler = (.75, .25, .9); S.collection.objects.link(o)
        me = bpy.data.meshes.new('A9_floor'); me.from_pydata([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [], [(0, 1, 2, 3)]); me.materials.append(mat('floor', '8a857c', 'matt')); S.collection.objects.link(bpy.data.objects.new('A9_floor', me))
def shot(S, path, eye, to, fov=40, w=960, h=540):
    import mathutils
    c = S.objects.get('A9_cam')
    if not c: d = bpy.data.cameras.new('A9_cam'); c = bpy.data.objects.new('A9_cam', d); S.collection.objects.link(c)
    c.data.clip_start = .02; c.data.angle = math.radians(fov); c.location = eye; c.rotation_euler = (mathutils.Vector(to)-mathutils.Vector(eye)).to_track_quat('-Z', 'Y').to_euler(); S.camera = c; r = S.render; r.resolution_x, r.resolution_y = w, h; r.resolution_percentage = 100; r.filepath = path; r.image_settings.file_format = 'JPEG'
    for e in ('BLENDER_EEVEE', 'BLENDER_EEVEE_NEXT'):
        try: r.engine = e; break
        except TypeError: pass
    S.view_settings.view_transform = 'Standard'; bpy.ops.render.render(write_still=True, scene=S.name)
