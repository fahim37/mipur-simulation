// Draws every vehicle. const fleet = await createFleet({ scene, Q }); const h = fleet.add('sedan', { paint: 0x8a1f1f, seed: 7 });
// h is a plain object: write x y z yaw pitch roll steer wheel susp[4] brake reverse head indL indR siren damage dirt dr crank rider, then
// call fleet.update(camera, dt) once per frame. Per type and LOD there is one instanced draw (LOD0 adds one for its glass); wheels,
// steering, cranks and doors (h.dr: front right, front left, rear right, rear left, 0 shut .. 1 open) move in the vertex shader. Shadows come from LOD1 / LOD2 stand-ins on the shadow layer,
// which also covers vehicles just outside the picture. Nothing is allocated per frame.
import * as THREE from 'three';
import { worldMat, depthMat } from '../render/shade.js';
import { CAST, NearMap } from '../render/shadows.js';
import { loadVehicles } from './models.js'; import { OCC } from '../render/occlude.js';

const STRIDE = 40, MAXW = 6;
const VPARS = /* glsl */`
in vec4 aC, aM, iPaint, iState, iLamp, iSusp, iMove, iHit; uniform vec4 uWh[${MAXW}], uDoor[4], uVar[4]; uniform vec3 uStP, uStA, uCr, uHalf; out vec4 vCol, vA, vP; out vec3 vL;
#ifdef LIV
uniform vec4 uLivC[LIV * 4];
#endif
vec3 rotA( vec3 p, vec3 a, float t ) { float c = cos( t ), s = sin( t ); return p * c + cross( a, p ) * s + a * dot( a, p ) * ( 1.0 - c ); }
vec3 bumpy( vec3 p ) { return sin( p.yzx * vec3( 7.1, 8.3, 6.7 ) + p.zxy * 4.1 + vec3( 0.0, 1.7, 3.9 ) ) * cos( p.zxy * vec3( 11.3, 9.1, 12.7 ) + 0.6 ); }`;
const VERT = /* glsl */`
int part = int( aM.y + 0.5 ), mt = int( aM.x + 0.5 ); vec3 op = pos;
if ( part > 0 && part <= ${MAXW} ) {
  vec4 w = uWh[part - 1]; pos -= w.xyz; float c = cos( iMove.y ), s = -sin( iMove.y );
  pos.yz = mat2( c, s, -s, c ) * pos.yz; nrm.yz = mat2( c, s, -s, c ) * nrm.yz;
  if ( w.w > 0.5 && w.w < 1.5 ) { pos = rotA( pos, vec3( 0., 1., 0. ), iMove.x ); nrm = rotA( nrm, vec3( 0., 1., 0. ), iMove.x ); }
  pos += w.xyz; pos.y += part < 5 ? iSusp[part - 1] : iSusp[part - 3];
  if ( w.w > 1.5 ) { pos = uStP + rotA( pos - uStP, uStA, iMove.x ); nrm = rotA( nrm, uStA, iMove.x ); }
} else if ( part == 8 ) { pos = uStP + rotA( pos - uStP, uStA, iMove.x ); nrm = rotA( nrm, uStA, iMove.x ); }
else if ( part == 9 ) { float c = cos( iMove.z ), s = -sin( iMove.z ); pos.yz = uCr.yz + mat2( c, s, -s, c ) * ( pos.yz - uCr.yz ); nrm.yz = mat2( c, s, -s, c ) * nrm.yz; }
else if ( part == 11 || part == 12 ) { float g = part == 11 ? uCr.x : -uCr.x; pos.yz += vec2( g - g * cos( iMove.z ), g * sin( iMove.z ) ); }
else if ( part == 10 || part > 12 ) { int i = part == 10 ? 0 : part - 12; float a = float( ( uint( iLamp.w ) >> uint( 6 * i ) ) & 63u ) / 63.0; vec4 d = uDoor[i]; if ( d.w > 0.5 ) { pos.x += d.x * min( 1.0, a * 5.0 ); pos.z += d.y * a; } else if ( a > 0.0 ) { float c = cos( a * d.z ), s = sin( a * d.z ); pos.xz = d.xy + mat2( c, -s, s, c ) * ( pos.xz - d.xy ); nrm.xz = mat2( c, -s, s, c ) * nrm.xz; } } // four doors, six bits each
if ( iState.x > 0.0 && ( part == 0 || part == 10 || part > 12 ) ) { // dents: a deep one where it was hit, a general crumple at the ends
  vec3 n = bumpy( pos * 0.8 ); float k = iHit.w * smoothstep( 1.25, 0.1, distance( pos, iHit.xyz ) ), e = iState.x * ( 0.35 + 0.65 * smoothstep( 0.45, 1.0, abs( pos.z ) / uHalf.z ) ) * 0.045;
  vec3 to = normalize( vec3( 0., uHalf.y * 0.7, 0. ) - iHit.xyz ); pos += to * k * ( 0.26 + 0.10 * n.x ) + n * ( e + k * 0.05 ); nrm = normalize( nrm + n.zxy * ( e * 4.0 + k * 0.7 ) );
}
int vr = int( aM.z + 0.5 ); if ( vr > 0 ) { vec4 q = uVar[vr - 1]; vUv += q.xy * floor( fract( iMove.w * q.w ) * q.z ); }
vCol = vec4( ( mt == 0 || mt == 13 ? iPaint.rgb : vec3( 1.0 ) ) * aC.rgb * aC.rgb, aC.a );
float blink = step( 0.45, fract( uTime * 1.45 + iMove.w ) ); vL = vec3( 0.0 ); // lamps: white, amber, red light; the lens picture decides which part is which
if ( mt == 5 || mt == 6 || mt == 7 || mt == 12 ) vL = vec3( mt == 5 ? iState.z : iState.w, ( op.x < 0.0 ? iLamp.x : iLamp.y ) * blink, max( iState.y, iState.z * 0.16 ) );
else if ( mt == 10 ) vL.x = iLamp.z * step( 0.5, fract( uTime * 2.3 ) ) * step( 0.35, fract( uTime * 11.5 ) ); else if ( mt == 11 ) vL.x = iLamp.z * step( fract( uTime * 2.3 ), 0.5 ) * step( 0.35, fract( uTime * 11.5 ) );
vA = vec4( aM.x, 0.0, iPaint.w, iState.x ); vP = vec4( op, iMove.w );
#ifdef LIV
if ( mt == 13 ) { float k = floor( iMove.w * float( LIV ) ); vA.y = k; vUv.y = ( uLivC[int( k ) * 4].w + 0.01 + vUv.y * 0.98 ) / 5.0; } // which scheme, and its strip of the sheet
#endif
`;
const FPARS = `in vec4 vCol, vA, vP; in vec3 vL; uniform sampler2D uAtlas, uDirt; uniform vec3 uHalf;
#ifdef LIV
uniform sampler2D uLiv; uniform vec4 uLivC[LIV * 4], uLivB[LIV];
#endif
`;
const DIRT = `vec2 gu = vec2( vP.z + vP.x * 0.6, vP.y + vP.x * 0.8 ) + vP.w * 7.3; vec3 gr = texture( uDirt, gu * 0.55 ).rgb;`;
const SURF = /* glsl */`
int m = int( vA.x + 0.5 ); vec4 tx = texture( uAtlas, vUv ); ${DIRT} float hb = vP.y / ( uHalf.y * 2.0 );
s.alb = mix( vCol.rgb, tx.rgb * vCol.rgb, tx.a ); s.ao = vCol.a; float dirt = vA.z, dust = 1.0;
#ifdef LIV
vec4 lv = texture( uLiv, vUv ), lw = max( fwidth( lv ) * 0.75, vec4( 0.012 ) ); float lz = abs( fract( vP.z * 1.03 + 0.2 ) - 0.5 ) / 1.03, lzw = fwidth( vP.z ); vec3 lg = texture( uDirt, vec2( vP.z * 0.16 + vP.w * 5.0, vP.y * 0.95 + vP.w * 3.0 ) ).rgb;
if ( m == 14 ) { if ( tx.a < 0.45 ) discard; s.alb = tx.rgb * ( 0.84 + 0.2 * gr.r ); s.rough = 0.5; s.coat = 0.6; dust = 0.6; }
else if ( m == 13 ) { // hand-painted bus: four layers of colour over the paint, sun-bleached, scraped along the sides, sheet metal joints
  int lk = int( vA.y + 0.5 ); if ( vP.x > 0.0 ) { vec4 lb = uLivB[lk]; bool rt = vP.y > 2.33 && vP.y < 2.61; if ( rt || ( abs( vUv.x - lb.x ) < lb.y && vP.y > lb.z && vP.y < lb.w ) ) lv.a = textureGrad( uLiv, vec2( ( rt ? 1.0 : 2.0 * lb.x ) - vUv.x, vUv.y ), dFdx( vUv ), dFdy( vUv ) ).a; } // letters read from left to right on this side too
  lk *= 4; lv = smoothstep( 0.5 - lw, 0.5 + lw, lv ); vec3 c = vCol.rgb; for ( int i = 0; i < 4; i++ ) c = mix( c, uLivC[lk + i].rgb, lv[i] );
  float side = smoothstep( 0.93, 0.97, abs( vP.x ) / uHalf.x ), low = smoothstep( 1.55, 0.9, vP.y ), sc = smoothstep( 0.42, 0.62, lg.g ) * side * low * smoothstep( 0.15, 0.7, dirt );
  c *= 0.86 + 0.24 * gr.r; c = mix( c, vec3( dot( c, vec3( 0.3, 0.6, 0.1 ) ) ) + 0.03, 0.10 + 0.10 * gr.b ); c = mix( c, lg.r > 0.42 ? vec3( 0.42, 0.42, 0.40 ) : vec3( 0.11, 0.085, 0.07 ), sc * 0.8 );
  c *= 1.0 - 0.62 * side * ( 1.0 - smoothstep( 0.002, 0.004 + lzw, lz ) ) * min( 1.0, 0.012 / max( lzw, 0.0001 ) ); s.alb = c; s.rough = 0.40 + 0.25 * sc; s.coat = 0.85 - 0.6 * sc; }
else
#endif
if ( m == 0 ) { s.alb = mix( vCol.rgb, tx.rgb, tx.a ); s.rough = 0.42; s.coat = 1.0; }
else if ( m == 1 ) { s.alb = mix( vCol.rgb, tx.rgb, tx.a ); s.rough = 0.62; s.coat = 0.12; } else if ( m == 2 ) { s.metal = 1.0; s.rough = 0.16; s.alb *= 0.72; dust = 0.6; } else if ( m == 3 ) { s.rough = 0.86; dust = 0.8; }
else if ( m == 4 ) { s.alb = vec3( 0.012, 0.016, 0.017 ) + vCol.rgb * 0.0; s.rough = 0.12; s.coat = 1.0; dust = 0.35; }
else if ( m == 5 || m == 6 || m == 7 || m == 12 ) { float gr2 = s.alb.g / max( s.alb.r, 0.02 ), br = s.alb.b / max( s.alb.r, 0.02 ), wh = smoothstep( 0.35, 0.7, br ), am = smoothstep( 0.12, 0.22, gr2 ) * ( 1.0 - wh ), rd = ( 1.0 - smoothstep( 0.10, 0.18, gr2 ) ) * ( 1.0 - wh ); s.rough = 0.16; s.coat = 1.0; dust = 0.3;
  s.emis = s.alb * s.alb * vec3( 1.0, 0.93, 0.80 ) * vL.x * wh * 11.0 + vec3( 8.0, 2.6, 0.10 ) * s.alb.r * vL.y * am + vec3( 8.0, 0.35, 0.22 ) * s.alb.r * vL.z * rd; }
else if ( m == 8 ) { s.rough = 0.5; s.coat = 0.35; dust = 0.6; } else if ( m == 9 ) { s.rough = 0.88; dust = 0.0; }
else if ( m == 10 ) { s.alb = vec3( 0.01, 0.05, 0.42 ); s.coat = 1.0; s.emis = vec3( 0.3, 1.2, 9.0 ) * vL.x; dust = 0.2; } else if ( m == 11 ) { s.alb = vec3( 0.42, 0.01, 0.01 ); s.coat = 1.0; s.emis = vec3( 9.0, 0.6, 0.3 ) * vL.x; dust = 0.2; }
float up = max( s.n.y, 0.0 ), film = clamp( ( 1.0 - hb * 1.5 ) * 1.1 + gr.r * 0.9 - 0.62 + up * 0.22, 0.0, 1.0 ), dk = clamp( film * dirt * dust * 1.25 + gr.b * dirt * dust * 0.14, 0.0, 0.92 );
if ( vA.w > 0.0 && m <= 1 ) { float sc = smoothstep( 1.0 - vA.w * 0.62, 1.05 - vA.w * 0.55, gr.g ); s.alb = mix( s.alb, vec3( 0.21, 0.20, 0.19 ), sc ); s.coat *= 1.0 - sc; s.rough = mix( s.rough, 0.5, sc ); }
s.alb = mix( s.alb, vec3( 0.235, 0.20, 0.155 ), dk ); s.coat *= 1.0 - dk * 0.9; s.rough = mix( s.rough, 0.92, dk ); s.metal *= 1.0 - dk;
if ( uWet > 0.0 && m != 9 ) { s.alb *= 1.0 - 0.25 * uWet; s.rough = mix( s.rough, 0.25, uWet * 0.6 ); s.coat = max( s.coat, 0.6 * uWet ); }`;
const GLASS = /* glsl */`
${DIRT} float nv = max( dot( s.n, V ), 0.0 ), fr = 0.045 + 0.955 * pow( 1.0 - nv, 5.0 ), dk = clamp( vA.z * ( 0.10 + gr.r * 0.30 + gr.b * 0.25 ), 0.0, 0.5 );
alpha = clamp( 0.20 + fr * 0.9 + dk * 0.55, 0.0, 1.0 ); s.alb = mix( vec3( fr / alpha ), vec3( 0.2, 0.18, 0.15 ), dk ); s.metal = 1.0 - dk; s.rough = 0.05 + dk * 0.5; s.ao = 1.0;`;

const PAINTS = { any: [0xd8d9d6, 0xe2e1da, 0xd8d9d6, 0xa9adb0, 0xb9bcbd, 0xa9adb0, 0x17181a, 0x24262a, 0x5c1016, 0x1c2f4c, 0x8c7f66, 0x3c4247] };
const _m = new THREE.Matrix4(), _q = new THREE.Quaternion(), _e = new THREE.Euler(0, 0, 0, 'YXZ'), _p = new THREE.Vector3(), _one = new THREE.Vector3(1, 1, 1), _f = new THREE.Frustum(), _s = new THREE.Sphere(), _c = new THREE.Color(), _pm = new THREE.Matrix4();
const rnd = (n) => { const v = Math.sin(n * 127.1 + 11.7) * 43758.5453; return v - Math.floor(v); };

/** Hinges of the four doors for the shader (x, z, angle), or w = 1: slides by x and z. */
const leaves = (M) => { const L = M.leaves || [], v = (h, s) => new THREE.Vector4(...(!h ? [0, 0, 0, 0] : h.s ? [h.s[0] * s, h.s[1], 0, 1] : [h.h[0] * s, h.h[1], h.h[2] * s, 0])); return [v(L[0], 1), v(L[0], -1), v(L[1], 1), v(L[1], -1)]; };

/** One instanced draw set that shares its instance buffer between several meshes. */
class Batch {
  constructor(scene, cap) { this.scene = scene; this.meshes = []; this.n = 0; this.range = { start: 0, count: 0 }; this.grow(cap); }
  grow(cap) {
    const old = this.data; this.cap = cap; this.data = new Float32Array(cap * STRIDE); if (old) this.data.set(old);
    this.buf = new THREE.InstancedInterleavedBuffer(this.data, STRIDE, 1).setUsage(THREE.DynamicDrawUsage); for (const m of this.meshes) this.bind(m);
  }
  bind(m) {
    const b = this.buf, g = m.geometry, at = (n, o) => g.setAttribute(n, new THREE.InterleavedBufferAttribute(b, 4, o)); m.instanceMatrix = new THREE.InterleavedBufferAttribute(b, 16, 0);
    at('iPaint', 16); at('iState', 20); at('iLamp', 24); at('iSusp', 28); at('iMove', 32); at('iHit', 36);
  }
  mesh(part, mat, depth) {
    const g = new THREE.BufferGeometry(); for (const k in part.attributes) g.setAttribute(k, part.attributes[k]); g.setIndex(part.index); const m = new THREE.InstancedMesh(g, mat, 0);
    m.frustumCulled = false; m.matrixAutoUpdate = false; m.visible = false; if (depth) { m.userData.depth = depth; m.layers.set(CAST); } this.meshes.push(m); this.bind(m); this.scene.add(m); return m;
  }
  push(h) { if (this.n >= this.cap) this.grow(this.cap * 2); this.data.set(h._d, this.n * STRIDE); this.n++; }
  flush() { const n = this.n; for (const m of this.meshes) { m.count = n; m.visible = n > 0; } if (n) { const r = this.range; r.start = 0; r.count = n * STRIDE; this.buf.updateRanges.length = 0; this.buf.updateRanges.push(r); this.buf.needsUpdate = true; } this.n = 0; }
}

export async function createFleet({ scene, Q = {}, lod = null }) {
  const lib = await loadVehicles({ aniso: Q.aniso || 4, low: !!Q.low }), root = new THREE.Group(); root.name = 'fleet'; root.matrixAutoUpdate = false; scene.add(root);
  const low = !!Q.low, near = lod?.[0] ?? (low ? 11 : 18), mid = lod?.[1] ?? (low ? 38 : 75), far = lod?.[2] ?? (low ? 260 : 650), reach = { near: low ? 26 : 60, far: low ? 0 : 170 }, /* metres to which vehicles throw shadows: into the nearest map (middle shape, only those that reach into it), into the middle one (simple shape) */ first = Q.casc && new NearMap(Q.casc[0]), types = {}, meta = {}, all = [];
  for (const name in lib.types) {
    const t = lib.types[name], M = t.meta, wh = Array.from({ length: MAXW }, (_, i) => { const w = t.wheels[i]; return w ? new THREE.Vector4(w.x, w.y, w.z, w.steer || 0) : new THREE.Vector4(); }), S = M.steer || { p: [0, 0, 0], a: [0, 1, 0] };
    const uniforms = { uAtlas: { value: lib.atlas }, uDirt: { value: lib.dirt }, uWh: { value: wh }, uStP: { value: new THREE.Vector3(...S.p) }, uStA: { value: new THREE.Vector3(...S.a).normalize() }, uCr: { value: new THREE.Vector3(...(M.crank ? [M.crank.r, M.crank.y, M.crank.z] : [0, 0, 0])) },
      uDoor: { value: leaves(M) }, uHalf: { value: new THREE.Vector3(M.wid / 2, M.hei / 2, M.len / 2) }, uVar: { value: Array.from({ length: 4 }, (_, i) => new THREE.Vector4(...(M.vars?.[i] || [0, 0, 0, 0]))) } };
    const defines = {}; if (M.liv) { defines.LIV = M.liv.length; uniforms.uLiv = { value: lib.livery }; uniforms.uLivC = { value: M.liv.flatMap(l => l.c.map(h => { _c.setHex(h, THREE.SRGBColorSpace); return new THREE.Vector4(_c.r, _c.g, _c.b, l.m); })) }; uniforms.uLivB = { value: M.liv.map(l => { const b = M.livbox[l.m]; return new THREE.Vector4(b[0] / (M.livlen || 9.7), b[1] / (M.livlen || 9.7), b[2], b[3]); }) }; }
    const body = worldMat({ name: 'veh:' + name, defines, uniforms, vertPars: VPARS, vert: VERT, fragPars: FPARS, surf: SURF }), depth = depthMat({ name: 'veh:' + name, defines, uniforms, vertPars: VPARS, vert: VERT + 'pos -= nrm * 0.018;', side: THREE.FrontSide });
    const glass = t.lods[0].glass && worldMat({ name: 'vehglass:' + name, uniforms, vertPars: VPARS, vert: VERT, fragPars: FPARS, surf: GLASS, transparent: true, depthWrite: false }); const b = t.lods.map(() => new Batch(root, 8));
    t.lods.forEach((l, i) => b[i].mesh(l.body, body)); if (glass) { const g = b[0].mesh(t.lods[0].glass, glass); g.renderOrder = 5; }
    const s0 = new Batch(root, 8), s2 = new Batch(root, 8); s0.mesh(t.lods[1].body, body, depth).userData.casc = 1; if (reach.far) s2.mesh(t.lods[2].body, body, depth).userData.casc = 2; /* only the middle map: the farthest one is redrawn too seldom for things that move */
    types[name] = { name, b, s0, s2, M, list: [], paints: name === 'sports' ? [...M.paints, 0xf6f5f0, 0x101216, 0x6b2fb0, 0xb9bec4] : M.paints || PAINTS.any, r: Math.hypot(M.len, M.wid, M.hei) / 2 + 0.2, cy: M.hei / 2, cz: M.cz || 0, shade: (low ? 0.62 : 0.5) * (M.mass < 150 ? 0.55 : 1), scale: Math.max(0.75, Math.min(1.9, M.len / 4.2)), tris: t.lods.map(l => l.body.tris + (l.glass?.tris || 0)) }; meta[name] = { ...M, wheels: t.wheels };
  }
  // soft contact shade under every vehicle nearby: one draw for all of them (matters most where there is no screen-space occlusion)
  const under = new Batch(root, 32), shade = worldMat({ name: 'vehshade', transparent: true, depthWrite: false, offset: -2, raw: true, vertPars: 'in vec4 iPaint; out float vK;', vert: 'vK = iPaint.w;', fragPars: 'in float vK;', surf: 'vec2 q = smoothstep( vec2( 0.5 ), vec2( 0.24, 0.36 ), abs( vUv - 0.5 ) ); s.alb = vec3( 0.012, 0.011, 0.010 ); alpha = q.x * q.y * vK * ( 1.0 - 0.5 * uNight );' });
  { const g = new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2), m = under.mesh({ attributes: { position: g.attributes.position, normal: g.attributes.normal, uv: g.attributes.uv }, index: g.index }, shade); m.renderOrder = -1; }
  const stats = { drawn: [0, 0, 0], shadow: 0 }, FULL = low ? 3 : 6, best = new Float64Array(FULL).fill(1e9); let limit = 1e9; // only the nearest few vehicles are drawn in full detail (limit: distance of the last of them in the frame before)
  const fleet = {
    mine: null, /* the player's vehicle: always drawn, always in full detail, whatever else is near. No rule about houses, distance or numbers applies to it */ meta, types: Object.keys(types), stats, reach, first, tris: Object.fromEntries(Object.entries(types).map(([k, t]) => [k, t.tris])), group: root, list: all,
    add(type, o = {}) {
      const T = types[type]; if (!T) throw new Error('no vehicle type ' + type); const seed = o.seed ?? all.length * 1.37 + 0.5, r = rnd(seed), paint = o.paint ?? T.paints[Math.floor(r * T.paints.length)];
      const h = { type, x: 0, y: 0, z: 0, yaw: 0, pitch: 0, roll: 0, steer: 0, wheel: 0, crank: null, susp: [0, 0, 0, 0], brake: 0, reverse: 0, head: 0, indL: 0, indR: 0, siren: 0, damage: 0, dr: [0, 0, 0, 0], dirt: o.dirt ?? 0.25 + 0.5 * rnd(seed + 3) + (T.M.dirt || 0), rider: false, visible: true, seed, hit: [0, 0, 0, 0], ...o, _T: T, _lod: 2, _d: new Float32Array(STRIDE) };
      if (!o.hit) h.hit = [(rnd(seed + 1) - 0.5) * T.M.wid, T.M.hei * 0.35, -T.M.len / 2, 0]; h._d[35] = r; fleet.paint(h, paint); T.list.push(h); all.push(h); return h;
    },
    paint(h, hex) { _c.setHex(hex, THREE.SRGBColorSpace); const d = h._d; d[16] = _c.r; d[17] = _c.g; d[18] = _c.b; h.paint = hex; },
    remove(h) { const T = h._T, i = T.list.indexOf(h), j = all.indexOf(h); if (i >= 0) { T.list[i] = T.list[T.list.length - 1]; T.list.pop(); } if (j >= 0) { all[j] = all[all.length - 1]; all.pop(); } },
    /** Record a knock at world x, z: dents the nearest side and adds to h.damage. */
    impact(h, x, z, amount) { const s = Math.sin(h.yaw), c = Math.cos(h.yaw), dx = x - h.x, dz = z - h.z, M = h._T.M, lx = dx * c - dz * s, lz = dx * s + dz * c, k = Math.min(1, h.hit[3] + amount); if (amount > h.hit[3] * 0.6) { h.hit[0] = Math.max(-M.wid / 2, Math.min(M.wid / 2, lx)); h.hit[1] = Math.min(0.75, M.hei * 0.45); h.hit[2] = Math.max(-M.len / 2, Math.min(M.len / 2, lz)); } h.hit[3] = k; h.damage = Math.min(1, h.damage + amount * 0.6); },
    /** sunOnly: fill only the shadow stand-ins (nothing visible is drawn). */
    update(camera, dt = 0, sunOnly = false) {
      _pm.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse); _f.setFromProjectionMatrix(_pm); const cp = camera.matrixWorld.elements, cx = cp[12], cy = cp[13], cz = cp[14], zoom = camera.isPerspectiveCamera ? Math.tan(camera.fov * 0.00872665) / 0.4663 : 1; stats.drawn[0] = stats.drawn[1] = stats.drawn[2] = 0; stats.shadow = 0; limit = best[FULL - 1]; best.fill(1e9); first?.aim(camera);
      for (const k in types) {
        const T = types[k], M = T.M, L = T.list; if (!L.length) { if (T.live) T.live = false; else continue; } else T.live = true;
        for (let i = 0; i < L.length; i++) {
          const h = L[i], me = h === fleet.mine; if (!h.visible && !me) continue; const dx = h.x - cx, dy = h.y - cy, dz = h.z - cz, dist = Math.sqrt(dx * dx + dy * dy + dz * dz), d = dist * zoom / T.scale; if (d > far + 20 && !me) continue;
          _s.center.set(h.x, h.y + T.cy, h.z); _s.radius = T.r + Math.abs(T.cz); const seen = !sunOnly && (me || _f.intersectsSphere(_s)), sh = dist < reach.near ? 1 : dist < reach.far && (seen || dist < 60) ? 2 : 0; if ((!seen && !sh) || (!me && dist > 8 && OCC.hiddenBody(h.x, h.y, h.z, T.r + Math.abs(T.cz), M.hei + 0.4))) continue; /* behind houses, its shadow too */
          _e.set(h.pitch, h.yaw, h.roll); _q.setFromEuler(_e); _m.compose(_p.set(h.x, h.y, h.z), _q, _one); const D = h._d; D.set(_m.elements); const H = h.hit, S = h.susp;
          D[19] = h.dirt; D[20] = h.damage; D[21] = +h.brake; D[22] = +h.head; D[23] = +h.reverse; D[24] = +h.indL; D[25] = +h.indR; D[26] = +h.siren; D[27] = h.dr[0] || h.dr[1] || h.dr[2] || h.dr[3] ? Math.round(h.dr[0] * 63) + 64 * Math.round(h.dr[1] * 63) + 4096 * Math.round(h.dr[2] * 63) + 262144 * Math.round(h.dr[3] * 63) : 0; D[28] = S[0]; D[29] = S[1]; D[30] = S[2]; D[31] = S[3];
          D[32] = h.steer; D[33] = h.wheel % 6.283185307; D[34] = h.crank ?? (h.wheel * (T.M.crank ? T.M.crank.ratio : 0)) % 6.283185307; D[36] = H[0]; D[37] = H[1]; D[38] = H[2]; D[39] = Math.max(H[3], h.damage > 0.5 ? h.damage * 0.5 : 0);
          if (seen) { for (let q = FULL - 1; q >= 0 && dist < best[q]; q--) { if (q < FULL - 1) best[q + 1] = best[q]; best[q] = dist; } const k0 = h._lod === 0 ? 1.12 : 1, k1 = h._lod < 2 ? 1.1 : 1, l = me && dist * zoom < 40 ? 0 : dist * zoom < near * k0 * (T.scale > 1.3 ? 1.3 : T.scale) && dist <= limit * (h._lod === 0 ? 1.1 : 1) + 0.01 ? 0 : d < mid * k1 ? 1 : 2; h._lod = l; if (d < far || me) { T.b[l].push(h); stats.drawn[l]++; } }
          if (seen && d < mid) { // contact shade: the same matrix, stretched to the footprint
            const n = under.n, k = Math.min(1, (mid - d) / (mid * 0.3)); under.push(h); const U = under.data, o = n * STRIDE, L_ = M.len * 1.12, W_ = M.wid * 1.45, e = _m.elements; for (let a = 0; a < 3; a++) { U[o + a] = e[a] * W_; U[o + 8 + a] = e[8 + a] * L_; U[o + 12 + a] = e[12 + a] + e[8 + a] * T.cz + e[4 + a] * 0.025; } U[o + 19] = T.shade * k; }
          if (sh) { stats.shadow++; if (sh === 1 && (!first || first.touches(h.x, h.y + T.cy, h.z, T.r + Math.abs(T.cz)))) T.s0.push(h); if (reach.far) T.s2.push(h); }
        }
        for (const b of T.b) b.flush(); T.s0.flush(); T.s2.flush();
      }
      under.flush();
    },
    /** Draw every material once while loading: shows one of each type for a single render. Call done() afterwards. */
    warm(x = 0, y = -50, z = 0) { const hs = fleet.types.map((t, i) => fleet.add(t, { x: x + (i % 5) * 4, y, z: z + Math.floor(i / 5) * 8 })); return () => { for (const h of hs) fleet.remove(h); }; },
  };
  return fleet;
}
