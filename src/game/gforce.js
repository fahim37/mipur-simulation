// What the body feels in the jets of the air base. The load b.load (g) comes from the flight model; here it becomes: sight that closes in from the edges in a hard pull, red when it is pushed over the top, breathing, streaks of vapour from the wing tips, cloud over the wings, the collar of cloud at the speed of sound, and two numbers on the screen.
// b.gee: the load, smoothed; aircam.js uses it for the weight of the camera. Sight never goes out altogether: he can always still fly.
import * as THREE from 'three'; import { worldMat } from '../render/shade.js';
const cl = (x, a, b) => (x < a ? a : x > b ? b : x), N = 40, MACH = 116, _q = new THREE.Quaternion(), _e = new THREE.Euler(0, 0, 0, 'YXZ'), _v = new THREE.Vector3();
export class GForce {
  constructor(g) {
    this.g = g; this.k = this.red = 0; this.br = 0; this.b = null; this.txt = '';
    const box = document.createElement('div'); box.className = 'gforce'; box.style.cssText = 'position:fixed;inset:0;overflow:hidden;pointer-events:none;display:none'; const lay = (bg) => { const d = document.createElement('div'); d.style.cssText = `position:absolute;inset:-12%;background:${bg};opacity:0;will-change:transform,opacity`; box.appendChild(d); return d; };
    this.dark = lay('radial-gradient(ellipse at center,rgba(0,0,0,0) 20%,rgba(4,4,8,.55) 36%,rgba(2,2,4,.93) 52%,#000 64%)'); this.rd = lay('radial-gradient(ellipse at center,rgba(150,0,0,.05) 15%,rgba(150,6,0,.55) 60%,rgba(110,0,0,.85) 80%)');
    this.num = document.createElement('div'); this.num.style.cssText = 'position:absolute;left:50%;top:calc(6.5rem + env(safe-area-inset-top,0px)) /* under the distance and the line of what to do */;transform:translateX(-50%);font:700 clamp(12px,1.75rem,17px) "Anek Bangla",sans-serif;letter-spacing:.04em;color:#e9f7ff;text-shadow:0 1px 3px #000,0 0 2px #000;white-space:nowrap'; box.appendChild(this.num); this.box = box; const ui = document.querySelector('#ui'); ui ? ui.prepend(box) : document.body.appendChild(box);
    // two ribbons behind the wing tips
    const G = (this.geo = new THREE.BufferGeometry()), I = []; this.P = new Float32Array(N * 4 * 3); this.A = new Float32Array(N * 4 * 2); const n = new Float32Array(N * 4 * 3); for (let i = 0; i < n.length; i += 3) n[i + 1] = 1; for (let s = 0; s < 2; s++) for (let i = 0; i < N - 1; i++) { const a = (s * N + i) * 2; I.push(a, a + 1, a + 3, a, a + 3, a + 2); }
    G.setAttribute('position', new THREE.BufferAttribute(this.P, 3).setUsage(THREE.DynamicDrawUsage)); G.setAttribute('normal', new THREE.BufferAttribute(n, 3)); G.setAttribute('uv', new THREE.BufferAttribute(this.A, 2).setUsage(THREE.DynamicDrawUsage)); G.setIndex(I);
    this.mesh = new THREE.Mesh(G, worldMat({ name: 'vapour', transparent: true, depthWrite: false, side: THREE.DoubleSide, raw: true, surf: 'alpha = vUv.x * 0.75; s.alb = vec3( 0.92, 0.95, 1.0 ) * mix( 1.0, 0.10, uNight );' })); this.mesh.frustumCulled = false; this.mesh.visible = false; this.mesh.renderOrder = 8; g.scene.add(this.mesh); this.T = [0, 1].map(() => []); this.acc = 0;
  }
  /** b: the jet he flies, or null. */
  step(dt, b) {
    const g = this.g; if (!b || !b.K.ab) { if (this.b) { this.b = null; this.box.style.display = 'none'; this.mesh.visible = false; this.k = this.red = 0; this.T.forEach((t) => (t.length = 0)); } return; }
    if (b !== this.b) { this.b = b; this.box.style.display = ''; b.gee = 1; this.k = this.red = 0; }
    const v = Math.hypot(b.vx, b.vy, b.vz), G = b.air ? cl(b.load, -5, 12) : 1; b.gee += (G - b.gee) * (1 - Math.exp(-dt * 6)); const q = b.gee;
    // blood leaves the head slowly and comes back a little faster
    const want = cl((q - 4.4) / 4.2, 0, 1); this.k += (want - this.k) * (1 - Math.exp(-dt * (want > this.k ? 1.1 : 1.7))); const rw = cl((-q - 0.3) / 2.2, 0, 0.8); this.red += (rw - this.red) * (1 - Math.exp(-dt * 2));
    const k = this.k; this.dark.style.opacity = k < 0.01 ? 0 : cl(k * 2.2, 0, 1).toFixed(3); this.dark.style.transform = `scale(${(3.1 - 2.0 * k).toFixed(3)})`; this.rd.style.opacity = this.red.toFixed(3);
    if (q > 3.8 && (this.br -= dt) <= 0) { this.br = 1.25 - 0.35 * cl((q - 4) / 5, 0, 1); g.sfx?.('strain', g.player, cl(0.25 + (q - 3.8) * 0.16, 0, 0.9)); }
    const t = b.duel ? `${q.toFixed(1)} G  ·  ${Math.round(v * 3.6)} km/h  ·  ${Math.round(b.alt)} m` : `MACH ${(v / MACH).toFixed(2)}`; if ((this.nt = (this.nt || 0) - dt) <= 0 && t !== this.txt) { this.nt = 0.1; this.txt = t; this.num.textContent = t; this.num.style.color = q > 6.5 ? '#ff6b52' : q > 4.4 ? '#ffd15c' : '#e9f7ff'; }
    this.vapour(dt, b, v, q);
    if (b.air && q > 4 && v > 45 && (this.acc += dt) > (g.Q.low ? 0.05 : 0.025)) { /* cloud torn off the top of the wings */ this.acc = 0; const s = Math.random() < 0.5 ? 1 : -1; this.at(b, s * (1.2 + Math.random() * 2.6), 2.1, 1.5 + Math.random() * 1.4); g.fx.puff(_v.x, _v.y, _v.z, b.vx * 0.86, b.vy * 0.86, b.vz * 0.86, 0.45, 2.6, 0.2, 0.95, 0.97, 1, cl((q - 4) * 0.14, 0, 0.5)); }
    // hot air off the ground behind it while it stands on the flame
    if ((b.ab || 0) > 0.4 && b.alt < 5 && (this.du = (this.du || 0) + dt) > (g.Q.low ? 0.09 : 0.045)) { this.du = 0; this.at(b, (Math.random() - 0.5) * 2, 0.3, 9 + Math.random() * 3); const s = Math.sin(b.yaw), c = Math.cos(b.yaw), o = (Math.random() - 0.5) * 8; g.fx.puff(_v.x, _v.y, _v.z, s * 16 + c * o, 1.5, c * 16 - s * o, 0.6, 3.2, 1.1, 0.62, 0.58, 0.5, 0.35); }
  }
  at(b, x, y, z) { _e.set(b.pit, b.yaw, b.roll); return _v.set(x, y, z).applyQuaternion(_q.setFromEuler(_e)).add(b.mesh.position); }
  vapour(dt, b, v, q) {
    const [x, y, z] = b.K.tips, a = b.air && v > 40 ? cl((q - 2.0) / 2.4, 0, 1) : 0; let any = false;
    for (let s = 0; s < 2; s++) { const T = this.T[s]; for (const p of T) p.a -= dt * 0.85; while (T.length && T[T.length - 1].a <= 0) T.pop(); const w = this.at(b, s ? -x : x, y, z), h = T[0]; if (!h || Math.hypot(h.x - w.x, h.y - w.y, h.z - w.z) > 2.6) { T.unshift({ x: w.x, y: w.y, z: w.z, a }); if (T.length > N) T.length = N; } else { h.x = w.x; h.y = w.y; h.z = w.z; h.a = Math.max(h.a, a); }
      const C = this.g.camera.position; for (let i = 0; i < N; i++) { const p = T[Math.min(i, T.length - 1)], n = T[Math.min(i + 1, T.length - 1)], m = T[Math.max(0, Math.min(i, T.length - 1) - 1)]; let dx = n.x - m.x, dy = n.y - m.y, dz = n.z - m.z; const ex = p.x - C.x, ey = p.y - C.y, ez = p.z - C.z; let ux = dy * ez - dz * ey, uy = dz * ex - dx * ez, uz = dx * ey - dy * ex; const l = Math.hypot(ux, uy, uz) || 1, r = (0.05 + 0.16 * (1 - Math.max(0, p.a))) / l, o = (s * N + i) * 2; ux *= r; uy *= r; uz *= r; for (const e of [0, 1]) { const f = e ? 1 : -1, c = (o + e) * 3; this.P[c] = p.x + ux * f; this.P[c + 1] = p.y + uy * f; this.P[c + 2] = p.z + uz * f; this.A[(o + e) * 2] = i >= T.length ? 0 : Math.max(0, p.a); } if (p.a > 0.02) any = true; } }
    this.mesh.visible = any; if (any) { this.geo.attributes.position.needsUpdate = true; this.geo.attributes.uv.needsUpdate = true; }
  }
}
