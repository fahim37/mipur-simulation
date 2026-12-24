// Cascaded sun shadows that follow the camera. Casters are meshes on layer 1; userData.depth overrides the depth material; userData.casc limits which cascades draw it.
import * as THREE from 'three'; import { U, plainDepth, plainDepthI } from './shade.js'; import { aim, LOD } from '../world/meshes.js';
export const CAST = 1, FAR_ONLY = 2; // layer 2: simple stand-ins drawn only into the farthest cascade
export class Shadows {
  constructor(R, Q) {
    this.R = R; this.Q = Q; this.save = 0; /* 1: farther maps half as often, 2: also no thin things in the nearest one */ this.n = 0; this.q = new THREE.Quaternion(); this.c = Q.casc.map((k, i) => {
      const d = new THREE.DepthTexture(k.n, k.n, THREE.UnsignedIntType); d.compareFunction = THREE.LessEqualCompare; d.minFilter = d.magFilter = THREE.LinearFilter;
      const rt = new THREE.WebGLRenderTarget(k.n, k.n, { depthTexture: d, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, type: THREE.UnsignedByteType, format: THREE.RedFormat }), cam = new THREE.OrthographicCamera(-k.r, k.r, k.r, -k.r, 0, 600);
      U['uSh' + i].value = d; U.uShT.value[i].set(k.n, 2.6 * k.r / k.n * 2, 0); return { ...k, rt, cam, last: new THREE.Vector3(1e9, 0, 0), sun: new THREE.Vector3(), i }; });
    if (this.c.length < 3) { U.uSh2.value = this.c[1].rt.depthTexture; } this.b = new THREE.Matrix4().set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1); this.r = new THREE.Vector3(); this.u = new THREE.Vector3(); this.f = new THREE.Vector3(); this.p = new THREE.Vector3(); this.m = new THREE.Matrix4(); this.saved = []; this.A = []; this.K = []; this.at = -1; this.s = new THREE.Scene(); this.s.matrixWorldAutoUpdate = false;
  }
  /** focus: camera position, fwd: view direction (flat). */
  update(scene, focus, fwd, force = false) {
    const S = U.uSunDir.value, f = this.f.copy(S).negate(), up = Math.abs(f.y) > 0.98 ? this.r.set(0, 0, 1) : this.r.set(0, 1, 0); this.u.copy(up); this.r.crossVectors(f, this.u).normalize(); this.u.crossVectors(this.r, f).normalize(); this.m.makeBasis(this.r, this.u, this.p.copy(f).negate()); this.q.setFromRotationMatrix(this.m); this.n++;
    LOD.cut[0] = (this.cut ??= LOD.cut[0]) + (this.save > 1 ? 1 : 0); let drew = 0; for (const c of this.c) { const every = c.every * (c.i && this.save ? 2 : 1);
      const k = c.r * 0.62, cx = focus.x + fwd.x * k, cz = focus.z + fwd.z * k, cy = Math.max(0, focus.y - (c.i ? 8 : 3)); const mv = Math.hypot(c.last.x - cx, c.last.y - cy, c.last.z - cz), sun = c.sun.distanceTo(S);
      if (!force && !(every === 1 || (this.n % every === c.i % every && (mv > c.r * 0.04 || every < 4 || sun > 0.0015)) || mv > c.r * 0.3)) continue;
      c.last.set(cx, cy, cz); c.sun.copy(S); const a = cx * this.r.x + cy * this.r.y + cz * this.r.z, b = cx * this.u.x + cy * this.u.y + cz * this.u.z, d = cx * f.x + cy * f.y + cz * f.z, t = 2 * c.r / c.n, back = c.i === 2 ? 420 : 160;
      const A = Math.round(a / t) * t, B = Math.round(b / t) * t; c.cam.position.set(this.r.x * A + this.u.x * B + f.x * (d - back), this.r.y * A + this.u.y * B + f.y * (d - back), this.r.z * A + this.u.z * B + f.z * (d - back)); c.cam.quaternion.copy(this.q); c.cam.far = back + c.r * 2 + 60; c.cam.updateProjectionMatrix(); c.cam.updateMatrixWorld(true);
      U.uShM.value[c.i].multiplyMatrices(this.b, this.m.multiplyMatrices(c.cam.projectionMatrix, c.cam.matrixWorldInverse)); this.draw(scene, c); drew++; }
    return drew;
  }
  /** Starts building the shaders of everything in the scene, shadow twins too, and waits until the graphics driver has them all: it works on many at once, while drawing would wait for one after the other. */
  async compile(scene, cam) { const R = this.R, S = [], w = [R.compileAsync(scene, cam)]; scene.traverse(o => { if (o.isMesh && o.layers.mask & 6) { S.push(o, o.material); o.material = o.userData.depth || (o.isInstancedMesh ? plainDepthI : plainDepth); } }); w.push(R.compileAsync(scene, cam)); for (let i = 0; i < S.length; i += 2) S[i].material = S[i + 1]; await Promise.race([Promise.all(w), new Promise(r => setTimeout(r, 20000))]); }
  /** Everything that may throw a shadow, once per frame (groups that are hidden are left out with all they hold). */
  gather(o) { const L = o.children; for (let i = 0; i < L.length; i++) { const q = L[i]; if (!q.visible) continue; if (q.isMesh && q.layers.mask & 6) this.A.push(q); if (q.children.length) this.gather(q); } }
  draw(scene, c) {
    const R = this.R, S = this.saved, K = this.K, old = R.getRenderTarget(), bit = 1 << c.i, last = c.i === this.c.length - 1; c.cam.layers.set(CAST); if (last) c.cam.layers.enable(FAR_ONLY); if (this.at !== this.n) { this.at = this.n; this.A.length = 0; this.gather(scene); } aim(c.cam); K.length = S.length = 0;
    for (let i = 0; i < this.A.length; i++) { const o = this.A[i], l = o.userData.casc; if ((l !== undefined && !(l & bit)) || !o.layers.test(c.cam.layers)) continue; if (o.tR) { if (!o.pick(c.cam, false)) continue; o.done = c.cam; } K.push(o); S.push(o.material); o.material = o.userData.depth || (o.isInstancedMesh ? plainDepthI : plainDepth); }
    this.s.children = K; R.setRenderTarget(c.rt); R.clear(true, true, false); R.render(this.s, c.cam); for (let i = 0; i < K.length; i++) { K[i].material = S[i]; if (K[i].tR) K[i].done = null; } R.setRenderTarget(old);
  }
}
export const cast = (o, depth, casc) => { o.traverse(q => { if (q.isMesh) { q.layers.enable(CAST); if (depth) q.userData.depth = depth; if (casc !== undefined) q.userData.casc = casc; } }); return o; };
