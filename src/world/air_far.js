// The city as seen from the air beyond the squares that are loaded: one flat picture of the whole map, a little below the ground. Painted from the map file when somebody first gets into an aircraft, a few squares per frame.
import * as THREE from 'three'; import { worldMat } from '../render/shade.js'; import FILES from '../map/part_files.js'; import { parseDhk } from '../core/dhk.js'; import { OLD } from '../map/parts.js';
const COL = ['#a39b8d', '#6f6d69', '#8c867b', '#a9a196', '#7f8060', '#73783f', '#56665c', '#b09b72', '#7c8142', '#9b9384'], ROOF = ['#b7b1a6', '#aaa59c', '#c4beb1', '#9d9186', '#93a2a9', '#b3917f', '#bdb7ab', '#a2a19b'];
export class AirFar {
  constructor(g) {
    const m = this.map = g.map, w = m.nx * m.CH, h = m.nz * m.CH, x = m.cx0 * m.CH, z = m.cz0 * m.CH, blank = new THREE.DataTexture(new Uint8Array([150, 145, 135, 255]), 1, 1); blank.needsUpdate = true; this.low = g.Q.low; this.k = -1; this.done = false; this.u = { uMap: { value: blank }, uBox: { value: new THREE.Vector4(x, z, 1 / w, 1 / h) } }; const E = 2600;
    const mat = worldMat({ name: 'airfar', uniforms: this.u, fragPars: 'uniform sampler2D uMap; uniform vec4 uBox;', surf: `vec2 q = ( vW.xz - uBox.xy ) * uBox.zw, o = max( abs( q - 0.5 ) - 0.5, 0.0 ); vec3 c = lin( texture( uMap, q ).rgb ), field = vec3( 0.20, 0.20, 0.10 ); s.alb = mix( c, field, smoothstep( 0.0, 0.004, max( o.x, o.y ) ) ) * 0.92; s.rough = 0.95; s.sun = 0.72;
      if ( uNight > 0.02 ) { vec2 p = vW.xz / 17.0, i = floor( p ), f = fract( p ) - 0.5 - 0.3 * vec2( hash2( i ) - 0.5, hash2( i + 7.0 ) - 0.5 ); float e = max( 0.05, 0.75 * length( fwidth( p ) ) ), h = hash2( i + 3.0 ); s.emis = uNight * step( max( o.x, o.y ), 0.0 ) * step( 0.42, h ) * mix( vec3( 1.0, 0.62, 0.28 ), vec3( 0.75, 0.85, 1.0 ), step( 0.86, h ) ) * 2.6 * smoothstep( e, 0.0, length( f ) ) * min( 1.0, 0.0065 / ( e * e ) ); }` });
    const q = new THREE.PlaneGeometry(w + E * 2, h + E * 2).rotateX(-Math.PI / 2); this.mesh = new THREE.Mesh(q, mat); this.mesh.position.set(x + w / 2, -1.3, z + h / 2); this.mesh.name = 'far city'; this.mesh.visible = false; this.mesh.frustumCulled = false; g.scene.add(this.mesh);
  }
  /** At most n squares per call, and no more once `ms` milliseconds are used up (a crowded square takes a phone a while); returns true when the picture is on the graphics card. */
  paint(n = 14, ms = 1.5) {
    if (this.done) return true; const M = this.map, C = M.CH; if (this.k < 0) { const W = this.low ? 1024 : 2048, c = (this.c = document.createElement('canvas')); this.s = W / (M.nx * C); c.width = W; c.height = Math.round(M.nz * C * this.s); this.g = c.getContext('2d', { alpha: false }); this.g.fillStyle = COL[0]; this.g.fillRect(0, 0, c.width, c.height); this.k = 0; }
    const N = M.nx * M.nz, t0 = performance.now(); let end = Math.min(N, this.k + n); for (let i = this.k; i < end; i++) { if (i > this.k && performance.now() - t0 > ms) { end = i; break; } const k = M.at[i]; if (k < 0 || M.rooms && k > OLD) continue; this.square(M, k, i); }
    this.k = end; if (end < N || M.rooms && !this.pieces(t0, ms)) return false; const t = new THREE.CanvasTexture(this.c); t.flipY = false; t.colorSpace = THREE.NoColorSpace; t.anisotropy = 4; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.onUpdate = () => { t.image = { width: 1, height: 1 }; t.onUpdate = null; }; this.u.uMap.value.dispose(); this.u.uMap.value = t; this.c = this.g = this.sq = null; return (this.done = true);
  }
  /** The parts of the joined regions, one after the other, each painted from its own arrays and forgotten again. True when all are done; one that cannot be had stays bare. */
  pieces(t0, ms) {
    const M = this.map, I = M.h.parts, S = (this.sq ??= { id: -1, D: null, i: 0, got: false }); while (performance.now() - t0 < ms) {
      if (S.D) { const p = I.list[S.id]; if (S.i < p.k) { this.square(S.D, S.i, this.where(p.s + S.i)); S.i++; continue; } S.D = null; }
      if (S.id >= 0 && !S.got) return false; if (++S.id >= I.list.length) return true; S.got = false; S.i = 0; FILES[S.id]().then((b) => { const A = parseDhk(b).A, sum = (n) => { const o = new Uint32Array(n.length + 1); for (let i = 0; i < n.length; i++) o[i + 1] = o[i] + n[i]; return o; }; S.D = { A: Object.assign(A, { bStart: A.sB, gStart: A.sG }), bO: sum(A.bN), gO: sum(A.gRings), rO: sum(A.gLen), skip: [] }; S.got = true; }, () => { S.got = true; });
    } return false;
  }
  /** Which square of the picture holds slot k. */
  where(k) { if (!this.inv) { this.inv = new Map(); this.map.at.forEach((q, i) => { if (q > OLD) this.inv.set(q, i); }); } return this.inv.get(k); }
  /** Square k of M (the map, or one part of it) at place i of the picture. */
  square(M, k, i) {
    const g = this.g, s = this.s, A = M.A, nx = this.map.nx, C = this.map.CH; g.setTransform(s, 0, 0, s, (i % nx) * C * s, Math.floor(i / nx) * C * s); const at = (X, a, i, u = 32) => [X[(a + i) * 2] / u, X[(a + i) * 2 + 1] / u];
      for (let q = A.gStart[k]; q < A.gStart[k + 1]; q++) { const kind = A.gKind[q]; if (!kind || kind > 9) continue; g.beginPath(); for (let r = M.gO[q]; r < M.gO[q + 1]; r++) { const a = M.rO[r], n = A.gLen[r]; for (let i = 0; i < n; i++) { const p = at(A.gXZ, a, i, 64); i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]); } g.closePath(); } g.fillStyle = COL[kind]; g.fill('evenodd'); }
      for (let pass = 0; pass < 2; pass++) for (let b = A.bStart[k]; b < A.bStart[k + 1]; b++) { if (M.skip[b]) continue; const a = M.bO[b], n = A.bN[b], d = pass ? 0 : -Math.min(9, A.bLv[b] * 1.1); g.beginPath(); for (let i = 0; i < n; i++) { const p = at(A.bXZ, a, i); i ? g.lineTo(p[0] - d * 0.4, p[1] + d) : g.moveTo(p[0] - d * 0.4, p[1] + d); } g.closePath(); g.fillStyle = pass ? ROOF[(b * 7 + n) & 7] : '#5d5852'; g.fill(); }
  }
}
