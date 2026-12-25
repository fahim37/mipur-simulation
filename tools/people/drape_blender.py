"""The orna: a long scarf in pleats that Blender's cloth simulation lays over the clothed body. Three steps, same work folder:
  python drape_blender.py <cache dir> <work dir>      writes the body with its clothes (col.npz) and the pleated strip (ribbon.npz)
  in Blender's Python:  WORK = '<work dir>'; exec(open('drape_blender.py').read())      70 frames, writes orna_x.npy; only touches its own collection
  python drape_blender.py <cache dir> <work dir> save      writes drape_orna.npz next to this file, build.py takes it from there"""
import sys, os
import numpy as np
def ribbon(work):
    def norm(v): return v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
    def sst(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
    NU,W,PL=33,.42,5
    R=np.array([(.110,.80,.215),(.110,1.05,.205),(.113,1.25,.195),(.115,1.38,.165),(.117,1.465,.100),(.115,1.505,.030),(.114,1.475,-.050),(.106,1.40,-.115),(.080,1.325,-.170),(.042,1.278,-.198),(0,1.262,-.206)])
    P=np.concatenate([R,(R[:-1]*[-1,1,1])[::-1]])
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    from numpy import interp
    L=d[-1]; NV=183; s=np.linspace(0,L,NV)
    C=np.stack([interp(s,d,P[:,i]) for i in range(3)],1)
    for _ in range(14): C[1:-1]=(C[:-2]+C[2:]+2*C[1:-1])/4
    T=norm(np.gradient(C,axis=0)); ctr=np.stack([0*s,C[:,1]*.0+np.clip(C[:,1],0,1.40),0*s-.01],1); O=norm(C-ctr); O=norm(O-T*(O*T).sum(1,keepdims=True)); S=np.cross(T,O)
    f=np.abs(s/L-.5)*2 # 0 at the chest, 1 at the ends
    wd=np.interp(f,[0,.25,.36,.5,.7,1],[.19,.165,.12,.12,.15,.19]); u=np.linspace(-.5,.5,NU); tri=2*np.abs((u*PL)%1-.5)*2-1
    amp=np.sqrt(np.maximum((W/PL/4)**2-(wd/PL/4)**2,0))
    X=C[:,None]+S[:,None]*(u[None,:,None]*wd[:,None,None])+O[:,None]*(tri[None,:,None]*amp[:,None,None]*.55+.012)
    Y=C[:,None]+S[:,None]*(u[None,:,None]*wd[:,None,None]); sl=np.concatenate([np.zeros((1,NU)),np.cumsum(np.linalg.norm(np.diff(Y,axis=0),axis=2),0)]); sl=sl-sl[NV//2]; sl=sl*.45+(s-s[NV//2])[:,None]*.55
    rest=np.stack(np.broadcast_arrays(u[None,:]*W,sl,0*sl),2)
    q=np.arange(NV*NU).reshape(NV,NU); F=np.stack([q[:-1,:-1],q[:-1,1:],q[1:,1:],q[1:,:-1]],2).reshape(-1,4)
    np.savez(work + '/ribbon.npz',x=X.reshape(-1,3),rest=rest.reshape(-1,3),f=F,pin=(((C[:,1]>1.485)[:,None])&(np.abs(u)<.30)[None]).ravel(),nv=NV,nu=NU)
def body(cache_dir, work):
    sys.argv = ['x', cache_dir]; import build as B
    b = B.body('fem'); f = B.layer((b.H, b.G), B.mirror(B.cache('g_salwar@fem'))); A, G = B.layer(f, B.cache('g_kameez@fem')); p, t = B.nets(B.ndimage.gaussian_filter(A, .6), G); p, t = B.biggest(p, t); p, t, _ = B.decimate(B.smooth(p, t, 2), t, 14000); np.savez(work + '/col.npz', p=p, t=t)
def simulate(work, frames=70):
    import bpy
    sc = bpy.context.scene; at = sc.frame_current; name = 'gyanjam_people'; col = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if name not in sc.collection.children: sc.collection.children.link(col)
    def mesh(n, v, f): me = bpy.data.meshes.new(n); me.from_pydata([tuple(p) for p in v[:, [0, 2, 1]].tolist()], [], [tuple(q) for q in f.tolist()]); me.update(); o = bpy.data.objects.new(n, me); col.objects.link(o); return o
    c, r = np.load(work + '/col.npz'), np.load(work + '/ribbon.npz'); b = mesh('gj_body', c['p'], c['t'][:, ::-1]); b.modifiers.new('col', 'COLLISION'); b.collision.thickness_outer = .004; b.collision.cloth_friction = 12; b.collision.damping = .3
    o = mesh('gj_orna', r['x'], r['f']); o.shape_key_add(name='Basis'); k = o.shape_key_add(name='rest'); k.data.foreach_set('co', r['rest'][:, [0, 2, 1]].astype(np.float32).ravel()); k.value = 0; g = o.vertex_groups.new(name='pin'); g.add([int(i) for i in np.flatnonzero(r['pin'])], 1., 'REPLACE')
    m = o.modifiers.new('cloth', 'CLOTH'); s, q = m.settings, m.collision_settings; s.quality = 6; s.mass = .12; s.tension_stiffness = s.compression_stiffness = 12; s.shear_stiffness = 2; s.bending_stiffness = .02; s.air_damping = 2; s.vertex_group_mass = 'pin'; s.rest_shape_key = k; q.collision_quality = 4; q.distance_min = .004; q.use_self_collision = True; q.self_distance_min = .003; q.self_friction = 5; m.point_cache.frame_start = 1; m.point_cache.frame_end = frames
    for f in range(1, frames + 1): sc.frame_set(f)
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); a = np.empty(len(e.data.vertices) * 3, np.float32); e.data.vertices.foreach_get('co', a); np.save(work + '/orna_x.npy', a.reshape(-1, 3)[:, [0, 2, 1]]); sc.frame_set(at)
if 'WORK' in globals(): simulate(WORK)
elif __name__ == '__main__':
    if 'save' in sys.argv: r = np.load(sys.argv[2] + '/ribbon.npz'); np.savez_compressed(os.path.dirname(os.path.abspath(__file__)) + '/drape_orna.npz', x=np.load(sys.argv[2] + '/orna_x.npy').astype(np.float16), n=np.array([int(r['nv']), int(r['nu'])]), size=np.array([.42, 2.331]))
    else: a = sys.argv[1:]; ribbon(a[1]); body(*a)
