# The model as Blender objects with materials, a street, sun and night: for looking at it. Runs inside tower.py after the parts (LOOK = level to show, TEX = picture of the lettering).
import bpy
def scene(name='Tower2077', level=HI, tex=None):
    sc = bpy.data.scenes.get(name) or bpy.data.scenes.new(name)
    for o in list(sc.collection.all_objects): bpy.data.objects.remove(o)
    for c in list(sc.collection.children): sc.collection.children.unlink(c); bpy.data.collections.remove(c)
    col = bpy.data.collections.new(name + ' house'); sc.collection.children.link(col); st = bpy.data.collections.new(name + ' street'); sc.collection.children.link(st)
    def material(n, kind):
        m = bpy.data.materials.get('tower ' + n) or bpy.data.materials.new('tower ' + n); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); nn = t.nodes.new; out = nn('ShaderNodeOutputMaterial'); b = nn('ShaderNodeBsdfPrincipled'); t.links.new(b.outputs[0], out.inputs[0]); I = b.inputs; a = nn('ShaderNodeAttribute'); a.attribute_name = 'col'; r = nn('ShaderNodeAttribute'); r.attribute_name = 'surf'; s = nn('ShaderNodeSeparateColor'); t.links.new(r.outputs['Color'], s.inputs[0]); t.links.new(s.outputs[0], I['Roughness']); t.links.new(s.outputs[1], I['Metallic'])
        def mul(x, k, n2='MULTIPLY'): q = nn('ShaderNodeMath'); q.operation = n2; t.links.new(x, q.inputs[0]); q.inputs[1].default_value = k; return q.outputs[0]
        if kind == 'glow': t.links.new(a.outputs['Color'], I['Emission Color']); t.links.new(mul(s.outputs[2], 2.6), I['Emission Strength']); I['Base Color'].default_value = (0, 0, 0, 1)
        elif kind in ('screen', 'sign'):
            i = nn('ShaderNodeTexImage'); i.image = bpy.data.images.load(tex, check_existing=True) if tex else None
            if i.image: i.image.reload()
            t.links.new(i.outputs[0], I['Emission Color'] if kind == 'screen' else I['Base Color']); I['Emission Strength'].default_value = 1.6 if kind == 'screen' else 0
        elif kind == 'rack':
            t.links.new(a.outputs['Color'], I['Base Color']); uv = nn('ShaderNodeUVMap'); mp = nn('ShaderNodeVectorMath'); mp.operation = 'MULTIPLY'; mp.inputs[1].default_value = (22, 3, 1); t.links.new(uv.outputs[0], mp.inputs[0]); v = nn('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 1.0; v.inputs['Randomness'].default_value = 0.0; t.links.new(mp.outputs[0], v.inputs['Vector']); lt = nn('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0.23; t.links.new(v.outputs['Distance'], lt.inputs[0]); sp = nn('ShaderNodeSeparateColor'); t.links.new(v.outputs['Color'], sp.inputs[0]); gt = mul(sp.outputs[0], 0.80, 'GREATER_THAN'); mu = nn('ShaderNodeMath'); mu.operation = 'MULTIPLY'; t.links.new(lt.outputs[0], mu.inputs[0]); t.links.new(gt, mu.inputs[1]); mx = nn('ShaderNodeMix'); mx.data_type = 'RGBA'; t.links.new(sp.outputs[1], mx.inputs[0]); mx.inputs[6].default_value = (0.02, 0.7, 1, 1); mx.inputs[7].default_value = (0.05, 1, 0.3, 1); t.links.new(mx.outputs[2], I['Emission Color']); t.links.new(mul(mu.outputs[0], 7), I['Emission Strength'])
        elif kind == 'glass': I['Base Color'].default_value = (0.01, 0.03, 0.04, 1); I['Roughness'].default_value = 0.08; [t.links.remove(q) for q in list(I['Roughness'].links)]; I['Emission Color'].default_value = (0.05, 0.45, 0.5, 1); I['Emission Strength'].default_value = 0.35
        elif kind == 'holo': tr = nn('ShaderNodeBsdfTransparent'); em = nn('ShaderNodeEmission'); em.inputs[1].default_value = 0.25; t.links.new(a.outputs['Color'], em.inputs[0]); ad = nn('ShaderNodeAddShader'); t.links.new(tr.outputs[0], ad.inputs[0]); t.links.new(em.outputs[0], ad.inputs[1]); t.links.new(ad.outputs[0], out.inputs[0])
        else: t.links.new(a.outputs['Color'], I['Base Color'])
        return m
    KM = {LINE: 'glow', CORE: 'glow', SPIN: 'glow', SPUN: 'glow', SCREEN: 'screen', SIGN: 'sign', RACK: 'rack', GLASS: 'glass', BEAM: 'holo', HRING: 'holo', GLOBE: 'holo'}; names = ['body', 'glow', 'screen', 'sign', 'rack', 'glass', 'holo']; mats = [material(n, n) for n in names]; lin = lambda c: (c / 255) ** 2.2; parts = {}
    for f in F:
        if f[9] in ((BOTH, level, HOLO) if level in (HI, LO) else (level,)): parts.setdefault(f[10], []).append(f)
    for n, L in parts.items():
        V = {}; vs = []; fs = []; me = bpy.data.meshes.new('tower ' + n)
        for f in L:
            ids = []
            for p in f[0]:
                k = tuple(round(q, 4) for q in p); i = V.get(k)
                if i is None: i = V[k] = len(vs); vs.append(p)
                ids.append(i)
            fs.append(ids)
        ok = [i for i, q in enumerate(fs) if len(set(q)) == len(q)]; L = [L[i] for i in ok]; me.from_pydata(vs, [], [fs[i] for i in ok]); [me.materials.append(m) for m in mats]; uv = me.uv_layers.new(name='UVMap'); c = me.color_attributes.new('col', 'FLOAT_COLOR', 'CORNER'); s = me.color_attributes.new('surf', 'FLOAT_COLOR', 'CORNER'); U = []; C = []; S = []; N = []
        for f, p in zip(L, me.polygons): p.material_index = names.index(KM.get(f[4], 'body')); p.use_smooth = True; U += [q for t in f[1] for q in t]; C += [lin(f[3][0]), lin(f[3][1]), lin(f[3][2]), 1] * len(f[0]); S += [f[7], f[8], f[5] / 255, 1] * len(f[0]); N += [norm(q) for q in f[2]]
        uv.data.foreach_set('uv', U); c.data.foreach_set('color', C); s.data.foreach_set('color', S); me.normals_split_custom_set(N); o = bpy.data.objects.new('tower ' + n, me); col.objects.link(o)
    def slab(n, x0, x1, y0, y1, h, c):
        me = bpy.data.meshes.new(n); me.from_pydata([(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0), (x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h)], [], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]); m = bpy.data.materials.get('tower ' + n) or bpy.data.materials.new('tower ' + n); m.use_nodes = True; b = next(q for q in m.node_tree.nodes if q.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = 0.55 if n == 'road' else 0.9; me.materials.append(m); o = bpy.data.objects.new(n, me); st.objects.link(o)
    slab('road', -60, 60, -70, 60, 0.0, (0.07, 0.07, 0.075)); slab('path', -60, 1.6, -70, 1.7, 0.14, (0.25, 0.23, 0.21)); T = (0.42, 0.36, 0.28)
    for i, (x0, x1, y0, y1, h, c) in enumerate(((-7.5, -4.86, -14.7, 0, 16.6, T), (-15, -7.6, -14.7, 0, 19.5, (0.4, 0.38, 0.34)), (-6.6, 0.1, -30, -15.8, 19.8, (0.5, 0.38, 0.2)), (10.5, 17, -14, 0.5, 19.8, (0.3, 0.19, 0.13)), (10.5, 17, -30, -15, 19, (0.12, 0.3, 0.24)), (-9, -1, 11, 24, 19.8, (0.5, 0.38, 0.27)), (12, 24, 11, 24, 19.8, (0.5, 0.52, 0.3)))): slab(f'house {i}', x0, x1, y0, y1, h, c)
    w = bpy.data.worlds.get('tower sky') or bpy.data.worlds.new('tower sky'); w.use_nodes = True; sc.world = w; cam = bpy.data.objects.new('tower camera', bpy.data.cameras.new('tower camera')); st.objects.link(cam); sc.camera = cam; sun = bpy.data.objects.new('tower sun', bpy.data.lights.new('tower sun', 'SUN')); st.objects.link(sun); sun.rotation_euler = (0.75, 0.1, 0.9)
    return sc, cam, sun, w
def aim(cam, at, to, lens=24):
    v = Vector(to) - Vector(at); cam.location = at; cam.rotation_euler = v.to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
def light(sc, sun, w, night):
    b = next(q for q in w.node_tree.nodes if q.type == 'BACKGROUND'); b.inputs[0].default_value = (0.012, 0.02, 0.05, 1) if night else (0.45, 0.62, 0.85, 1); b.inputs[1].default_value = 0.6 if night else 0.9; sun.data.energy = 0.04 if night else 3.2; sun.data.color = (0.6, 0.75, 1) if night else (1, 0.94, 0.84); sc.view_settings.exposure = 0.0
def shoot(sc, path, res=(1280, 960), samples=48):
    r = sc.render; r.resolution_x, r.resolution_y = res; r.resolution_percentage = 100; r.image_settings.file_format = 'JPEG' if path.endswith('jpg') else 'PNG'; r.filepath = path
    try: sc.eevee.taa_render_samples = samples; sc.eevee.use_raytracing = True
    except Exception as e: print(e)
    bpy.ops.render.render(write_still=True, scene=sc.name)
