// The city as seen from the air beyond the squares that are loaded: one flat picture of the whole map, a little below the ground. Painted from the map file when somebody first gets into an aircraft, a few squares per frame.
import * as THREE from 'three'; import { worldMat } from '../render/shade.js'; import { T } from '../render/textures.js'; import { AIRG } from './surfaces.js'; import FILES from '../map/part_files.js'; import { parseDhk } from '../core/dhk.js'; import { OLD } from '../map/parts.js';
/* the mean of what surfaces.js shows of each ground kind from the air */ const COL = ['#5b5d4f', '#51504f', '#61605e', '#6c685c', '#4b5038', '#404d2d', '#293a37', '#605e4f', '#434e2f', '#696659'], FIELD = '#495034', ROOF = ['#827d75', '#6f6c66', '#8a8070', '#908c84', '#6a6c59', '#806757', '#7e7a72', '#737779'];
export class AirFar {
  constructor(g) {
    const m = this.map = g.map, w = m.nx * m.CH, h = m.nz * m.CH, x = m.cx0 * m.CH, z = m.cz0 * m.CH, blank = new THREE.DataTexture(new Uint8Array([91, 93, 79, 255]), 1, 1); blank.needsUpdate = true; this.low = g.Q.low; this.game = g; this.k = -1; this.done = false; this.u = { uMap: { value: blank }, uBox: { value: new THREE.Vector4(x, z, 1 / w, 1 / h) }, uNrm: T.uNrm }; const E = 2600;
    const mat = worldMat({ name: 'airfar', uniforms: this.u, fragPars: 'uniform sampler2D uMap; uniform vec4 uBox; uniform highp sampler2DArray uNrm;\n' + AIRG, surf: `vec2 q = ( vW.xz - uBox.xy ) * uBox.zw, o = max( abs( q - 0.5 ) - 0.5, 0.0 ); vec3 c = lin( texture( uMap, q ).rgb ), field = vec3( 0.066, 0.080, 0.034 ); c = mix( c, field, smoothstep( 0.0, 0.004, max( o.x, o.y ) ) );
      { /* what grows there, in the patches of surfaces.js: not on roofs (redder than green), roads (grey) or water (blue) */ float w = smoothstep( -0.008, 0.004, c.g - c.r ) * smoothstep( 0.004, 0.018, c.r - c.b + max( c.g - c.r, 0.0 ) ), g; vec2 p = vW.xz, r = vec2( p.x * 0.83 + p.y * 0.56, p.y * 0.83 - p.x * 0.56 ); float b1 = texture( uNrm, vec3( r.yx / 57.0, 4.0 ) ).a, b2 = mix( texture( uNrm, vec3( r / 21.0, 16.0 ) ).a, 0.5, 0.75 ), ke = step( 940.0, p.x ) * step( p.x, 2440.0 ) * step( -1960.0, p.y ) * step( p.y, -1400.0 ); b1 = mix( b1, texture( uNrm, vec3( p / 211.0 + 0.4, 4.0 ) ).a, 0.8 ); g = smoothstep( 0.42, 0.58, texture( uNrm, vec3( r / 167.0, 16.0 ) ).a * 0.36 + b1 * 0.36 + b2 * 0.28 );
        c = mix( c, mix( c * vec3( 1.42, 1.28, 1.45 ), airGreen( b1, b2 ), g ), 0.85 * w ); c = mix( c, vec3( 0.21, 0.155, 0.098 ), 0.8 * ke * w ); /* the sand by Kalshi */ w *= 1.0 - ke; vec2 q0 = r / 13.0, i = floor( q0 ), f = fract( q0 ) - 0.5 - 0.4 * ( vec2( hash2( i ), hash2( i + 5.0 ) ) - 0.5 ); float e = length( fwidth( q0 ) ), cr = step( 0.62 - 0.4 * g, hash2( i + 11.0 ) ) * smoothstep( 0.36 + e, 0.30 - e, length( f ) ) * smoothstep( 0.9, 0.3, e ); c = mix( c, mix( vec3( 0.020, 0.040, 0.012 ), vec3( 0.050, 0.080, 0.022 ), hash2( i + 2.0 ) ), cr * max( w, 0.25 ) ); /* single crowns */ }
      s.alb = c * 0.92; s.rough = 0.95; s.sun = 0.72;
      if ( uNight > 0.02 ) { vec2 p = vW.xz / 17.0, i = floor( p ), f = fract( p ) - 0.5 - 0.3 * vec2( hash2( i ) - 0.5, hash2( i + 7.0 ) - 0.5 ); float e = max( 0.05, 0.75 * length( fwidth( p ) ) ), h = hash2( i + 3.0 ); s.emis = uNight * step( max( o.x, o.y ), 0.0 ) * step( 0.42, h ) * mix( vec3( 1.0, 0.62, 0.28 ), vec3( 0.75, 0.85, 1.0 ), step( 0.86, h ) ) * 2.6 * smoothstep( e, 0.0, length( f ) ) * min( 1.0, 0.0065 / ( e * e ) ); }` });
    const q = new THREE.PlaneGeometry(w + E * 2, h + E * 2).rotateX(-Math.PI / 2); this.mesh = new THREE.Mesh(q, mat); this.mesh.position.set(x + w / 2, -3, z + h / 2); this.mesh.name = 'far city'; this.mesh.visible = false; this.mesh.frustumCulled = false; g.scene.add(this.mesh);
  }
  /** At most n squares per call, and no more once `ms` milliseconds are used up (a crowded square takes a phone a while); returns true when the picture is on the graphics card. */
  paint(n = 14, ms = 1.5) {
    if (this.done) return true; const M = this.map; if (this.k < 0) this.begin();
    const N = M.nx * M.nz, t0 = performance.now(); let end = Math.min(N, this.k + n); for (let i = this.k; i < end; i++) { if (i > this.k && performance.now() - t0 > ms) { end = i; break; } const k = M.at[i]; if (k < 0 || M.rooms && k > OLD) this.lay(k < 0 ? this.bare[0] : this.bare[1], i); else this.square(M, k, i); }
    this.k = end; if (end < N || M.rooms && !this.pieces(t0, ms)) return false; const t = this.t; t.mipmapsAutoUpdate = true; this.game.R.copyTextureToTexture(this.tile, t, null, this.at); /* the last square once more, and the small copies of the whole */ this.u.uMap.value.dispose(); this.u.uMap.value = t; this.t = this.g = this.sq = this.tile = null; return (this.done = true);
  }
  /** The picture lies on the graphics card from the start; every square is painted on a small canvas of its own and put in its place. One canvas for all had to be fetched back at the end and held the game up for 50 to 400 ms. */
  begin() {
    const M = this.map, p = (this.px = Math.round((this.low ? 1024 : 2048) / M.nx)), W = p * M.nx, H = p * M.nz, c = document.createElement('canvas'), one = (h) => { const d = new Uint8Array(p * p * 4).fill(255); for (let q = 0; q < d.length; q += 4) for (let e = 0; e < 3; e++) d[q + e] = parseInt(h.slice(1 + e * 2, 3 + e * 2), 16); return d; }; this.bare = [one(FIELD), one(COL[0])];
    c.width = c.height = p; this.s = p / M.CH; this.g = c.getContext('2d', { alpha: false, willReadFrequently: true }); const t = (this.t = new THREE.DataTexture(null, W, H)); t.source.dataReady = false; t.magFilter = THREE.LinearFilter; t.anisotropy = 4; t.generateMipmaps = true; t.mipmapsAutoUpdate = false; t.minFilter = THREE.LinearMipmapLinearFilter; t.needsUpdate = true; this.game.R.initTexture(t); this.tile = new THREE.DataTexture(this.bare[0], p, p); this.at = { x: 0, y: 0 }; this.k = 0;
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
    const g = this.g, s = this.s, A = M.A, nx = this.map.nx, C = this.map.CH, p = this.px; g.setTransform(s, 0, 0, s, 0, 0); g.fillStyle = COL[0]; g.fillRect(0, 0, C, C); const at = (X, a, i, u = 32) => [X[(a + i) * 2] / u, X[(a + i) * 2 + 1] / u];
      for (let q = A.gStart[k]; q < A.gStart[k + 1]; q++) { const kind = A.gKind[q]; if (!kind || kind > 9) continue; g.beginPath(); for (let r = M.gO[q]; r < M.gO[q + 1]; r++) { const a = M.rO[r], n = A.gLen[r]; for (let i = 0; i < n; i++) { const p = at(A.gXZ, a, i, 64); i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]); } g.closePath(); } g.fillStyle = COL[kind]; g.fill('evenodd'); }
      for (let pass = 0; pass < 2; pass++) for (let b = A.bStart[k]; b < A.bStart[k + 1]; b++) { if (M.skip[b]) continue; const a = M.bO[b], n = A.bN[b], d = pass ? 0 : -Math.min(9, A.bLv[b] * 1.1); g.beginPath(); for (let i = 0; i < n; i++) { const p = at(A.bXZ, a, i); i ? g.lineTo(p[0] - d * 0.4, p[1] + d) : g.moveTo(p[0] - d * 0.4, p[1] + d); } g.closePath(); g.fillStyle = pass ? ROOF[(b * 7 + n) & 7] : '#4f4a44'; g.fill(); }
    this.lay(new Uint8Array(g.getImageData(0, 0, p, p).data.buffer), i);
  }
  /** One square of colours into its place. */
  lay(d, i) { const p = this.px, nx = this.map.nx; this.tile.image.data = d; this.at.x = (i % nx) * p; this.at.y = Math.floor(i / nx) * p; this.game.R.copyTextureToTexture(this.tile, this.t, null, this.at); }
}
