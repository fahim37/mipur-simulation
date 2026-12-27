// Everyone on the street: one instanced draw per model and LOD, bones read from a baked animation texture, colours from a small per-person texture.
import * as THREE from 'three';
import { worldMat, depthMat } from '../render/shade.js';
import { cast, CAST } from '../render/shadows.js';
import { NB, BI, bakeClips, IDLES, PHONE, HD, PALM, RADIAL } from './anim.js'; import { OCC } from '../render/occlude.js';

export const SLOT = { skin: 0, hair: 1, top: 2, bot: 3, scarf: 4, shoe: 5, alt: 6, par: 7 }; // columns of the colour texture; par = pattern of top, bottom, scarf and a random number
export const PAT = { plain: 0, check: 1, stripe: 2, gamcha: 3, print: 4, denim: 5, dots: 6, pin: 7 };

// ------------------------------------------------------------------ the surface shared by hero and crowd
// aM: colour slot, kind (0 skin 1 hair 2 cloth 3 leather 4 eye 5 metal 6 glass 7 plain), occlusion, prop number (0 = body)
export const HUMAN_VARY = 'vCol vAlt vMat';
export const FRAG_PARS = /* glsl */`in vec3 vCol; in vec3 vAlt; in vec4 vMat; uniform sampler2D uTexA; uniform sampler2D uTexN;
float band( float x, float w ) { float f = fwidth( x ) + 1e-4; x = abs( fract( x ) - 0.5 ) * 2.0; return smoothstep( w + f * 2.0, w - f * 2.0, x ); }
float hashH( vec2 p ) { vec3 q = fract( vec3( p.xyx ) * 0.1031 ); q += dot( q, q.yzx + 33.33 ); return fract( ( q.x + q.y ) * q.z ); }
vec3 weave( vec3 a, vec3 b, float id, vec2 m ) { // m: cloth position in metres
  float fade = clamp( 1.6 - 90.0 * max( fwidth( m.x ), fwidth( m.y ) ), 0.0, 1.0 );
  if ( id < 0.5 ) return a;
#ifdef PLAINPAT
  return mix( a, b, id < 1.5 ? 0.26 : id < 2.5 ? 0.34 : id < 3.5 ? 0.45 : id < 4.5 ? 0.18 : id < 5.5 ? 0.0 : 0.10 ); // far away: only the mean colour
#endif
  if ( id < 1.5 ) { float p = band( m.x * 14.0, 0.30 ), q = band( m.y * 14.0, 0.30 ), r = band( m.x * 14.0 + 0.5, 0.07 ) + band( m.y * 14.0 + 0.5, 0.07 ); return mix( mix( a, b, ( p + q ) * 0.42 ), vec3( 0.75 ), min( r, 1.0 ) * 0.45 * fade ); }
  if ( id < 2.5 ) return mix( a, b, band( m.x * 22.0, 0.34 ) );
  if ( id < 3.5 ) { float p = band( m.x * 21.0, 0.48 ), q = band( m.y * 21.0, 0.48 ); return mix( mix( a, b, p * q ), mix( a, b, 0.42 ), abs( p - q ) ); }
  if ( id < 4.5 ) { vec2 g = m * 13.0; vec2 c = floor( g ); vec2 f = fract( g ) - 0.5 + ( vec2( hashH( c ), hashH( c + 7.0 ) ) - 0.5 ) * 0.35; float t = atan( f.y, f.x ), l = length( f ), k = 0.20 + 0.10 * cos( t * 5.0 + hashH( c + 3.0 ) * 6.0 ), w = fwidth( l ) + 0.01; float o = smoothstep( k + w, k - w, l ) - smoothstep( 0.06 + w, 0.06 - w, l ) * 0.7; return mix( a, b, max( o, 0.0 ) * ( 0.25 + 0.75 * fade ) ); }
  if ( id < 5.5 ) return a * mix( 1.0, 0.86 + 0.28 * hashH( floor( m * vec2( 900.0, 160.0 ) ) ), fade );
  if ( id < 6.5 ) { vec2 g = m * 26.0; vec2 f = fract( g + vec2( 0.5 * mod( floor( g.y ), 2.0 ), 0.0 ) ) - 0.5; return mix( a, b, smoothstep( 0.17, 0.10, length( f ) ) * fade ); }
  return mix( a, b, band( m.x * 60.0, 0.12 ) * fade );
}
vec3 detailN( vec3 n, vec2 uv, vec2 t ) { vec3 q0 = dFdx( vW ), q1 = dFdy( vW ); vec2 s0 = dFdx( uv ), s1 = dFdy( uv ); vec3 a = cross( q1, n ), b = cross( n, q0 ), T = a * s0.x + b * s1.x, B = a * s0.y + b * s1.y; float d = max( dot( T, T ), dot( B, B ) ); return normalize( n + ( T * t.x + B * t.y ) * ( d > 0.0 ? inversesqrt( d ) : 0.0 ) ); }`;
export const SURF = (low) => /* glsl */`if ( ! ( dot( gn, gn ) > 0.5 ) ) { gn = V; s.n = V; } /* opposite normals can cancel out in a fold: without this a pixel glows */ float kind = floor( vMat.y + 0.5 ); vec4 tA = texture( uTexA, vUv ), tN = texture( uTexN, vUv ); vec3 c = vCol; bool hair = kind > 0.5 && kind < 1.5;
#ifdef HAIRCUT
if ( hair && tA.a < 0.40 ) discard;
#endif
if ( kind > 1.5 && kind < 2.5 ) c = weave( vCol, vAlt, floor( vMat.w + 0.5 ), vUv * uMetre );
if ( kind > 1.5 && kind < 3.5 ) c = mix( c, vAlt, tN.a );
if ( kind < 0.5 ) c *= mix( vec3( 1.0 ), vec3( 0.40, 0.42, 0.47 ), tN.a * vMat.w );
s.alb = hair ? c * tA.rgb * 2.0 : mix( c * tA.rgb * 2.0, lin( tA.rgb ), tA.a ); vec2 nt = ( tN.xy * 2.0 - 1.0 ); s.n = detailN( gn, vUv, nt * 1.15 ); s.ao = vMat.z * mix( 0.25, 1.0, tN.z );
float fres = pow( 1.0 - max( dot( s.n, V ), 0.0 ), 3.0 ); vec3 fill = uAmbHor * 0.26 + uSunCol * 0.030; // light the street throws back at people
if ( kind < 0.5 ) { s.rough = 0.50; s.emis = s.alb * vec3( 1.10, 0.94, 0.88 ) * ( fill + uAmbHor * fres * 0.30 ) * s.ao; }
else if ( hair ) { s.rough = 0.52; s.emis = s.alb * fill * s.ao; }
else if ( kind < 2.5 ) { s.rough = 0.92; s.emis = s.alb * ( fill * 0.4 + uAmbHor * fres * 0.22 ) * s.ao; }
else if ( kind < 3.5 ) { s.rough = 0.55; s.emis = s.alb * fill * 0.6 * s.ao; } else if ( kind < 4.5 ) { s.rough = 0.12; s.emis = s.alb * fill * s.ao; } else if ( kind < 5.5 ) { s.rough = 0.3; s.metal = 1.0; } else if ( kind < 6.5 ) s.rough = 0.18; else { s.rough = 0.80; s.emis = s.alb * fill * 0.6 * s.ao; }`;

const VERT_PARS = /* glsl */`uniform highp sampler2D uAnim; uniform highp sampler2D uTint; in vec4 aM; in vec4 aJ; in vec4 aW; in vec4 aA; in vec4 aB; in vec2 aId;
#ifdef FACE
uniform highp sampler2D uFace; uniform vec2 uFaceS; in float aF;
#endif
out vec3 vCol; out vec3 vAlt; out vec4 vMat;
vec4 r0, r1, r2; vec3 toLin( vec3 c ) { return c * ( c * ( c * 0.305306011 + 0.682171111 ) + 0.012522878 ); }
ivec2 clipAt( int x, float row ) { int r = int( row + 0.5 ); return ivec2( x + ( r >> 11 ) * CLIPW, r & 2047 ); } /* the clips stand side by side in columns of 2048 rows, see animTexture() */
void addB( float j, float row, float w ) { ivec2 t = clipAt( int( j + 0.5 ) * 3, row ); r0 += w * texelFetch( uAnim, t, 0 ); r1 += w * texelFetch( uAnim, t + ivec2( 1, 0 ), 0 ); r2 += w * texelFetch( uAnim, t + ivec2( 2, 0 ), 0 ); }
void addF( float row, float w ) { addB( aJ.x, row, w * aW.x );
#if NW > 1
  if ( aW.y > 0.0 ) addB( aJ.y, row, w * aW.y );
#endif
#if NW > 2
  if ( aW.z > 0.0 ) addB( aJ.z, row, w * aW.z ); if ( aW.w > 0.0 ) addB( aJ.w, row, w * aW.w );
#endif
}`;
const VERT = /* glsl */`bool hide = aM.w > 0.5 && aM.w < 7.5 && abs( aM.w - aId.y ) > 0.5; int me = int( aId.x + 0.5 );
#ifdef PARTS
if ( aM.w > 7.5 ) { int m = int( texelFetch( uTint, ivec2( 4, me ), 0 ).a * 255.0 + 0.5 ) | ( int( texelFetch( uTint, ivec2( 6, me ), 0 ).a * 255.0 + 0.5 ) << 8 ); hide = ( ( m >> ( int( aM.w + 0.5 ) - 8 ) ) & 1 ) == 0; }
float girth = texelFetch( uTint, ivec2( 3, me ), 0 ).a * 2.0 - 1.0; if ( girth < 0.0 ) girth *= smoothstep( 1.36, 1.20, pos.y ) * smoothstep( 0.24, 0.18, abs( pos.x ) ); // a slimmer cut would let the skin through at neck and sleeves
if ( aM.y > 1.5 && aM.y < 2.5 && pos.y < 1.5 ) { pos += nrm * vec3( 1.0, 0.2, 1.0 ) * girth * 0.016; pos.z -= max( girth, 0.0 ) * 0.045 * smoothstep( 0.22, 0.02, abs( pos.x ) ) * smoothstep( 0.0, -0.7, nrm.z ) * exp( -pow( ( pos.y - 1.06 ) / 0.13, 2.0 ) ); }
#endif
#ifdef FACE
if ( aF > 0.5 ) { int q = int( aF + 0.5 ) - 1, ra = int( texelFetch( uTint, ivec2( 0, me ), 0 ).a * 255.0 + 0.5 ), rb = int( texelFetch( uTint, ivec2( 1, me ), 0 ).a * 255.0 + 0.5 ), k = int( uFaceS.x + 0.5 ); float fm = texelFetch( uTint, ivec2( 2, me ), 0 ).a; ivec2 t = ivec2( ( q % 1024 ) * 2, q / 1024 ), u = ivec2( 1, 0 );
  pos += ( mix( texelFetch( uFace, t + ivec2( 0, ra * k ), 0 ).xyz, texelFetch( uFace, t + ivec2( 0, rb * k ), 0 ).xyz, fm ) * 255.0 - 128.0 ) * uFaceS.y; nrm = normalize( nrm + ( mix( texelFetch( uFace, t + u + ivec2( 0, ra * k ), 0 ).xyz, texelFetch( uFace, t + u + ivec2( 0, rb * k ), 0 ).xyz, fm ) * 255.0 - 128.0 ) / 127.0 ); }
#endif
#ifdef PARTS
if ( aM.y < 0.5 && pos.y > 1.55 && ( int( texelFetch( uTint, ivec2( 6, me ), 0 ).a * 255.0 + 0.5 ) & 1 ) == 1 ) { float up = smoothstep( 1.648, 1.668, pos.y ), ear = smoothstep( 0.060, 0.070, abs( pos.x ) ); pos.xz *= 1.0 - 0.10 * up; pos.y -= 0.012 * up; pos.x *= 1.0 - 0.13 * ear; } // under a hijab: every forehead and ear fits
#endif
r0 = r1 = r2 = vec4( 0.0 );
#ifdef SMOOTH
addF( aA.x, ( 1.0 - aA.z ) * ( 1.0 - aA.w ) ); if ( aA.z > 0.0 ) addF( aA.y, aA.z * ( 1.0 - aA.w ) ); if ( aA.w > 0.0 ) { addF( aB.x, ( 1.0 - aB.z ) * aA.w ); if ( aB.z > 0.0 ) addF( aB.y, aB.z * aA.w ); }
#else
addF( aA.z < 0.5 ? aA.x : aA.y, 1.0 - aA.w ); if ( aA.w > 0.0 ) addF( aB.z < 0.5 ? aB.x : aB.y, aA.w );
#endif
#if NW < 2
float sw = 1.0;
#elif NW < 3
float sw = 1.0 / max( aW.x + aW.y, 0.01 );
#else
float sw = 1.0;
#endif
vec4 bp = vec4( pos, 1.0 ); pos = vec3( dot( r0, bp ), dot( r1, bp ), dot( r2, bp ) ) * sw; nrm = vec3( dot( r0.xyz, nrm ), dot( r1.xyz, nrm ), dot( r2.xyz, nrm ) );
#ifdef LOOK
if ( abs( aB.w ) > 0.01 ) { float hw = ( aJ.x > 3.5 && aJ.x < 4.5 ? aW.x : 0.0 ) + ( aJ.y > 3.5 && aJ.y < 4.5 ? aW.y : 0.0 ); if ( hw > 0.0 ) { float a = aB.w * hw, cs = cos( a ), sn = sin( a ); ivec2 t = clipAt( 12, aA.x ); vec4 h = vec4( 0.0, 1.535, 0.008, 1.0 ); vec3 o = vec3( dot( texelFetch( uAnim, t, 0 ), h ), 0.0, dot( texelFetch( uAnim, t + ivec2( 2, 0 ), 0 ), h ) ); pos -= o; pos = vec3( cs * pos.x + sn * pos.z, pos.y, -sn * pos.x + cs * pos.z ) + o; nrm = vec3( cs * nrm.x + sn * nrm.z, nrm.y, -sn * nrm.x + cs * nrm.z ); } }
#endif
if ( hide ) pos = vec3( 0.0, -9.0, 0.0 ); if ( dot( nrm, nrm ) < 1e-6 ) nrm = vec3( 0.0, 1.0, 0.0 );`;
const VERT_COL = /* glsl */`{ int id = int( aId.x + 0.5 ), sl = int( aM.x + 0.5 ); vCol = toLin( texelFetch( uTint, ivec2( min( sl, 5 ), id ), 0 ).rgb ); vAlt = toLin( texelFetch( uTint, ivec2( 6, id ), 0 ).rgb ); vec4 pr = texelFetch( uTint, ivec2( 7, id ), 0 ) * 255.0; if ( sl == 6 ) vCol = vAlt; if ( sl == 7 ) vCol = vec3( 1.0 ); vMat = vec4( aM.x, aM.y, aM.z / 255.0, sl == 2 ? pr.x : sl == 3 ? pr.y : sl == 4 ? pr.z : sl == 0 ? texelFetch( uTint, ivec2( 5, id ), 0 ).a : 0.0 ); }`;

/** The baked clips as a half float texture: one row per frame, three texels per bone, in columns of 2048 rows beside each other (the smallest size every WebGL 2 card can do), so there is room for as many clips as wanted. */
export const COLUMN = 2048, CLIPW = NB * 3;
function animTexture(B) {
  const n = Math.ceil(B.frames / COLUMN), w = CLIPW * n, H = Math.min(B.frames, COLUMN), l = CLIPW * 4, d = new Uint16Array(w * H * 4), h = THREE.DataUtils.toHalfFloat; for (let r = 0; r < B.frames; r++) { const o = ((r % COLUMN) * n + (r / COLUMN | 0)) * l, k = r * l; for (let i = 0; i < l; i++) d[o + i] = h(B.tex[k + i]); }
  const t = new THREE.DataTexture(d, w, H, THREE.RGBAFormat, THREE.HalfFloatType); t.minFilter = t.magFilter = THREE.NearestFilter; t.generateMipmaps = false; t.needsUpdate = true; return t;
}

const GONE = { type: 'dispose' }; /* what three.js listens to; its own dispose() of an instanced mesh does not know shared buffers */
const PROP = { tea: 2, vend: 2, sitstool: 2 }, _pl = new Float32Array(24), _m = new THREE.Matrix4(), BLEND = .22, STRIDE = 26; // floats a person: matrix 16, aA 4, aB 4, aId 2
/** A phone, 7.4 x 15.6 x 0.9 cm: x across, y along, z out of the screen. uv: 0..1 the screen side, +2 the back with its lenses, +4 the rim. */
const WRIST = [.518, .966, -.016], MOST = 16;
function phoneMesh() {
  const pos = [], nor = [], uv = [], idx = [], W = .037, H = .078, T = .0045, r = .009, P = []; for (let q = 0; q < 4; q++) for (let i = 0; i < 3; i++) { const a = (q + i / 2) * Math.PI / 2; P.push([(W - r) * (q === 0 || q === 3 ? 1 : -1) + r * Math.cos(a), (H - r) * (q < 2 ? 1 : -1) + r * Math.sin(a)]); }
  const face = (L, z, s, o) => { const n = pos.length / 3; for (const [x, y] of L) { pos.push(x, y, z); nor.push(0, 0, s); uv.push(x / W / 2 + .5 + o, y / H / 2 + .5); } for (let i = 2; i < L.length; i++) s > 0 ? idx.push(n, n + i - 1, n + i) : idx.push(n, n + i, n + i - 1); }, rim = (L, z0, z1, o) => L.forEach(([x, y], i) => { const [u, v] = L[(i + 1) % L.length], l = Math.hypot(u - x, v - y), n = pos.length / 3; pos.push(x, y, z0, u, v, z0, u, v, z1, x, y, z1); for (let k = 0; k < 4; k++) { nor.push((v - y) / l, (x - u) / l, 0); uv.push(o + .5, .5); } idx.push(n, n + 1, n + 2, n, n + 2, n + 3); });
  face(P, T, 1, 0); face(P, -T, -1, 2); rim(P, -T, T, 4); const C = [[-.004, .036], [.030, .036], [.030, .070], [-.004, .070]]; face(C, -T - .002, -1, 2); rim(C, -T - .002, -T, 4);
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx);
  const mat = worldMat({ name: 'phones', side: THREE.DoubleSide, surf: `s.rough = 0.35; s.alb = vec3( 0.018, 0.020, 0.026 );
if ( vUv.x < 1.5 ) { vec2 p = vUv; float in1 = step( abs( p.x - 0.5 ), 0.455 ) * step( abs( p.y - 0.5 ), 0.475 ); vec3 sky = mix( vec3( 0.55, 0.60, 0.58 ), vec3( 0.42, 0.62, 0.86 ), smoothstep( 0.45, 0.80, p.y ) ), c = mix( vec3( 0.30, 0.28, 0.25 ), sky, step( 0.42, p.y ) ); c = mix( c, vec3( 0.16, 0.12, 0.11 ), smoothstep( 0.02, -0.02, length( ( p - vec2( 0.48, 0.44 ) ) * vec2( 1.0, 0.62 ) ) - 0.12 ) ); c = mix( c, vec3( 0.05 ), step( p.y, 0.15 ) ); c = mix( c, vec3( 0.9, 0.08, 0.06 ), step( length( ( p - vec2( 0.5, 0.085 ) ) * vec2( 1.0, 2.1 ) ), 0.085 ) ); s.emis = c * in1 * mix( 0.75, 0.42, uNight ); s.rough = 0.15; }
else if ( vUv.x < 3.5 ) { vec2 q = vUv - vec2( 2.0, 0.0 ); s.alb = vec3( 0.05, 0.075, 0.12 ); float l = min( length( ( q - vec2( 0.56, 0.88 ) ) * vec2( 1.0, 2.1 ) ), length( ( q - vec2( 0.78, 0.78 ) ) * vec2( 1.0, 2.1 ) ) ); s.alb = mix( s.alb, vec3( 0.32 ), smoothstep( 0.115, 0.105, l ) ); s.alb = mix( s.alb, vec3( 0.004 ), smoothstep( 0.085, 0.075, l ) ); }
else s.alb = vec3( 0.20, 0.21, 0.23 );` }), m = new THREE.InstancedMesh(g, mat, MOST); m.count = 0; m.visible = false; m.frustumCulled = false; m.matrixAutoUpdate = false; m.name = 'phones'; m.instanceMatrix.setUsage(THREE.DynamicDrawUsage); return m;
}
/** Phone to hand bone in the bind pose, for each clip that holds one. */
const GRIP = {}; for (const k in PHONE) { const [d, a, b, c] = PHONE[k], u = Math.cos(d * Math.PI / 180), v = Math.sin(d * Math.PI / 180), U = HD.map((x, i) => x * u + RADIAL[i] * v), N = PALM, X = [U[1] * N[2] - U[2] * N[1], U[2] * N[0] - U[0] * N[2], U[0] * N[1] - U[1] * N[0]], C = WRIST.map((x, i) => x + HD[i] * a + PALM[i] * b + RADIAL[i] * c); GRIP[k] = [...X, 0, ...U, 0, ...N, 0, ...C, 1]; }
const _h = new Float32Array(12), _q = new THREE.Matrix4();
export class Crowd {
  /** lib: { models: { name: { lods: [geometry, ...] } }, texA, texN, metre }, dress(name, seed) gives the colours. */
  constructor({ scene, Q, lib, dress, max = Q.low ? 256 : 360 }) {
    this.Q = Q; this.lib = lib; this.dress = dress; this.max = max; this.list = []; this.free = Array.from({ length: max }, (_, i) => max - 1 - i); this.clips = bakeClips().byName; this.group = new THREE.Group(); this.group.name = 'crowd'; scene.add(this.group);
    this.tint = new Uint8Array(8 * max * 4); this.tintTex = new THREE.DataTexture(this.tint, 8, max); this.tintTex.minFilter = this.tintTex.magFilter = THREE.NearestFilter; this.tintTex.needsUpdate = true;
    const uniforms = { uAnim: { value: lib.anim ??= animTexture(bakeClips()) }, uTint: { value: this.tintTex }, uTexA: { value: lib.texA }, uTexN: { value: lib.texN }, uMetre: { value: lib.metre }, uFace: { value: lib.face }, uFaceS: { value: lib.faceS } };
    const V = [{ CLIPW, NW: 4, SMOOTH: 1, LOOK: 1, FACE: 1, PARTS: 1, HAIRCUT: 1 }, Q.low ? { CLIPW, NW: 2, PARTS: 1, LOOK: 1 } : { CLIPW, NW: 2, SMOOTH: 1, PARTS: 1, LOOK: 1 }, { CLIPW, NW: 1, PLAINPAT: 1 }]; this.dist = Q.low ? [9, 26, 90] : [12, 48, 220]; this.mats = V.map((d, i) => ({ mat: worldMat({ name: 'crowd' + i, uniforms, vertPars: VERT_PARS, vert: VERT + VERT_COL, fragPars: FRAG_PARS + 'uniform vec2 uMetre;', surf: SURF(Q.low), defines: d, side: THREE.DoubleSide }), depth: depthMat({ name: 'crowd' + i, uniforms, vertPars: VERT_PARS.replace('out vec3 vCol; out vec3 vAlt; out vec4 vMat;', ''), vert: VERT, defines: d }) }));
    this.phones = phoneMesh(); this.group.add(this.phones); this.tex = bakeClips().tex; this.sets = {}; this.order = []; for (const name in lib.models) if (lib.models[name].crowd !== false) this.sets[name] = lib.models[name].lods.slice(0, 3).map((g, l) => this.batch(name, g, l)); this.info = { drawn: 0, lod: [0, 0, 0], tris: 0, calls: 0 };
  }
  batch(name, geo, l, cap = 24) {
    const g = new THREE.BufferGeometry(); for (const k in geo.attributes) g.setAttribute(k, geo.attributes[k]); g.setIndex(geo.index); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e6); const { mat, depth } = this.mats[l], m = new THREE.InstancedMesh(g, mat, 0), D = new THREE.InstancedInterleavedBuffer(new Float32Array(cap * STRIDE), STRIDE, 1); /* everything about a person in one buffer: one upload a mesh instead of four */
    D.setUsage(THREE.DynamicDrawUsage); m.instanceMatrix = new THREE.InterleavedBufferAttribute(D, 16, 0); const at = (n, s, o) => g.setAttribute(n, new THREE.InterleavedBufferAttribute(D, s, o)); at('aA', 4, 16); at('aB', 4, 20); at('aId', 2, 24); m.count = 0; m.visible = false; m.frustumCulled = false; m.matrixAutoUpdate = false; m.name = `crowd:${name}:${l}`; this.group.add(m);
    const b = { m, sh: null, D, cap, n: 0, name, geo, l, tris: g.index.count / 3, rg: { start: 0, count: 0 } };
    const low = l < 2 && this.lib.models[name].lods[l + 1]; // shadows are drawn from the next simpler model
    if (low) { const s = new THREE.BufferGeometry(); for (const k in low.attributes) s.setAttribute(k, low.attributes[k]); s.setIndex(low.index); s.boundingSphere = g.boundingSphere; for (const n of ['aA', 'aB', 'aId']) s.setAttribute(n, g.attributes[n]); const sh = b.sh = new THREE.InstancedMesh(s, this.mats[l + 1].mat, 0); sh.instanceMatrix = m.instanceMatrix; sh.count = 0; sh.visible = false; sh.frustumCulled = false; sh.matrixAutoUpdate = false; sh.name = m.name + ':shadow'; cast(sh, this.mats[l + 1].depth, 3); sh.layers.set(CAST); this.group.add(sh); } else cast(m, depth, l < 2 ? 3 : 2);
    this.order.push(b); return b;
  }
  grow(b) { this.group.remove(b.m); if (b.sh) { this.group.remove(b.sh); b.sh.dispatchEvent(GONE); } this.order.splice(this.order.indexOf(b), 1); const s = this.sets[b.name], n = this.batch(b.name, b.geo, b.l, b.cap * 2); n.D.array.set(b.D.array); n.n = b.n; s[b.l] = n; b.m.dispatchEvent(GONE); return n; }
  /** Colours again, e.g. after changing dress. */
  paint(c, look) { const T = this.tint, o = c.id * 32, put = (i, h) => { T[o + i * 4] = h >> 16 & 255; T[o + i * 4 + 1] = h >> 8 & 255; T[o + i * 4 + 2] = h & 255; T[o + i * 4 + 3] = A[i] ?? 255; }, m = look.mask ?? 0xffff, A = [look.face || 0, look.face2 || 0, Math.round((look.faceMix || 0) * 255), Math.round(((look.girth || 0) * .5 + .5) * 255), m & 255, Math.round((look.stubble || 0) * 255), m >> 8];  put(0, look.skin); put(1, look.hair); put(2, look.top); put(3, look.bot); put(4, look.scarf); put(5, look.shoe); put(6, look.alt); T[o + 28] = look.pTop || 0; T[o + 29] = look.pBot || 0; T[o + 30] = look.pScarf || 0; T[o + 31] = c.seed * 37 & 255; this.tintTex.needsUpdate = true; }
  /** A person: write x y z yaw clip speed (m/s, for walking clips) rate look (head turn, rad) visible. phase runs by itself, 0..1; done is true when a one-shot clip has ended. */
  add(model, seed = 0) {
    if (!this.sets[model]) throw new Error('no person called ' + model); if (!this.free.length) return null; const look = this.dress(model, seed), c = { model, seed, id: this.free.pop(), x: 0, y: 0, z: 0, yaw: 0, pitch: 0, roll: 0, clip: 'idle', phase: (seed * .618) % 1, speed: 1.3, rate: 1, scale: look.scale, look: 0, visible: true, done: false, prop: 0, lod: -1, _c: '', _p: '', _pp: 0, _b: 0, _q: 0, _set: this.sets[model], _idle: ((l) => l[Math.floor(((seed * 7919) >>> 3) % l.length)])(IDLES[model.startsWith('woman') ? 'woman' : model === 'old_man' ? 'old' : 'man']), _k: this.list.length }; this.list.push(c); this.paint(c, look); return c;
  }
  remove(c) { if (c._k < 0 || this.list[c._k] !== c) return; const l = this.list.pop(); if (l !== c) { this.list[c._k] = l; l._k = c._k; } c._k = -1; this.free.push(c.id); }
  /** The bone of the right hand in row a (four numbers of the clip's place), added to _h with weight w. */
  handRow(M, a, w) { const T = this.tex, n = NB * 12, o = BI.handR * 12, i = M[a] * n + o, j = M[a + 1] * n + o, t = M[a + 2]; for (let k = 0; k < 12; k++) _h[k] += (T[i + k] + (T[j + k] - T[i + k]) * t) * w; }
  /** Puts a phone into the hand of the person whose numbers start at m. It comes and goes with the change of clip. */
  phone(p, M, m) {
    const on = GRIP[p.clip], G = on || GRIP[p._p], f = M[m + 19], s = on ? 1 - f : f, n = this.phones.count; if (!G || s < .15 || n >= MOST) return; _h.fill(0); this.handRow(M, m + 16, 1 - f); if (f > 0) this.handRow(M, m + 20, f); const e = _q.elements, h = _h;
    for (let c = 0; c < 4; c++) { const x = G[c * 4], y = G[c * 4 + 1], z = G[c * 4 + 2], w = c === 3 ? 1 : 0, k = c < 3 ? s : 1, a = (h[0] * x + h[1] * y + h[2] * z + h[3] * w) * k, b = (h[4] * x + h[5] * y + h[6] * z + h[7] * w) * k, d = (h[8] * x + h[9] * y + h[10] * z + h[11] * w) * k; for (let r = 0; r < 3; r++) e[c * 4 + r] = M[m + r] * a + M[m + 4 + r] * b + M[m + 8 + r] * d + w * M[m + 12 + r]; e[c * 4 + 3] = w; } this.phones.setMatrixAt(n, _q); this.phones.count = n + 1;
  }
  update(camera, dt = 0) {
    this.phones.count = 0;
    const C = this.clips, pl = _pl, e = _m.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse).elements, [d0, d1, d2] = this.dist, k = Math.tan(camera.fov * Math.PI / 360) / .45, cx = camera.matrixWorld.elements[12], cy = camera.matrixWorld.elements[13], cz = camera.matrixWorld.elements[14], inf = this.info; inf.lod[0] = inf.lod[1] = inf.lod[2] = 0;
    for (let i = 0, n = 0; i < 3; i++) for (let s = -1; s < 2; s += 2) { const a = e[3] + s * e[i], b = e[7] + s * e[4 + i], c = e[11] + s * e[8 + i], d = e[15] + s * e[12 + i], l = Math.hypot(a, b, c); pl[n++] = a / l; pl[n++] = b / l; pl[n++] = c / l; pl[n++] = d / l; }
    for (let i = 0; i < this.order.length; i++) this.order[i].n = 0;
    for (let i = 0; i < this.list.length; i++) {
      const p = this.list[i], nm = p.clip === 'idle' ? p._idle : p.clip, cl = C[nm]; if (nm !== p._c) { if (p._c) { p._p = p._c; p._pp = p._q; p._b = 1; } p._c = nm; p.phase = cl.loop ? (p._p && C[p._p].speed && cl.speed ? p._q : p.phase % 1) : p._p ? 0 : p.phase; p.done = false; }
      p.phase += dt * (cl.speed ? p.speed / (cl.speed * p.scale) : 1) * p.rate / cl.dur; if (cl.loop) p.phase -= Math.floor(p.phase); else if (p.phase >= 1) { p.phase = 1; p.done = true; } if (p._b > 0) p._b = Math.max(0, p._b - dt / (nm === 'hit' || nm === 'knock' ? .07 : BLEND) /* a blow is felt at once */); p._q = p.phase; p.lod = -1; if (!p.visible) continue;
      const dx = p.x - cx, dy = p.y + 1 - cy, dz = p.z - cz, d = Math.sqrt(dx * dx + dy * dy + dz * dz) * k; if (d > d2) continue; const r = d < d1 ? 3 : 1.3, y = p.y + .9; let out = false; for (let j = 0; j < 20; j += 4) if (pl[j] * p.x + pl[j + 1] * y + pl[j + 2] * p.z + pl[j + 3] < -r) { out = true; break; } if (out || (d > 6 && OCC.hiddenBody(p.x, p.y, p.z, 1.1, 2))) continue;
      const L = d < d0 ? 0 : d < d1 ? 1 : 2; p.lod = L; let b = p._set[L] || p._set[p._set.length - 1]; if (b.n >= b.cap) b = this.grow(b); const q = b.n++, M = b.D.array, m = q * STRIDE, s = p.scale, c = Math.cos(p.yaw) * s, sn = Math.sin(p.yaw) * s; inf.lod[L]++;
      if (p.pitch || p.roll) { const cp = Math.cos(p.pitch), sp = Math.sin(p.pitch), cr = Math.cos(p.roll), sr = Math.sin(p.roll); M[m] = c * cr + sn * sp * sr; M[m + 1] = cp * sr * s; M[m + 2] = -sn * cr + c * sp * sr; M[m + 4] = -c * sr + sn * sp * cr; M[m + 5] = cp * cr * s; M[m + 6] = sn * sr + c * sp * cr; M[m + 8] = sn * cp; M[m + 9] = -sp * s; M[m + 10] = c * cp; }
      else { M[m] = c; M[m + 1] = 0; M[m + 2] = -sn; M[m + 4] = 0; M[m + 5] = s; M[m + 6] = 0; M[m + 8] = sn; M[m + 9] = 0; M[m + 10] = c; } M[m + 3] = M[m + 7] = M[m + 11] = 0; M[m + 12] = p.x; M[m + 13] = p.y; M[m + 14] = p.z; M[m + 15] = 1;
      row(M, m + 16, cl, p.phase); M[m + 19] = p._b > 0 ? p._b * p._b * (3 - 2 * p._b) : 0; if (p._b > 0) row(M, m + 20, C[p._p], p._pp); M[m + 23] = p.look; M[m + 24] = p.id; { const u = p.prop || PROP[p.clip] || 0; M[m + 25] = u === 1 ? 0 : u; } /* 1: the old phone in the model, stays hidden */ if (d < 45 && (PHONE[p.clip] || (p._b > 0 && PHONE[p._p]))) this.phone(p, M, m);
    }
    if ((this.phones.visible = this.phones.count > 0)) this.phones.instanceMatrix.needsUpdate = true; inf.drawn = inf.tris = inf.calls = 0; for (let i = 0; i < this.order.length; i++) { const b = this.order[i], n = b.n; b.m.count = n; b.m.visible = n > 0; if (b.sh) { b.sh.count = n; b.sh.visible = n > 0; } if (!n) continue; inf.drawn += n; inf.tris += n * b.tris; inf.calls++; up(b.D, b.rg, n * STRIDE); }
  }
}
function row(o, a, c, ph) { const x = ph * (c.loop ? c.n : c.n - 1), i = Math.min(Math.floor(x), c.n - 1), j = c.loop ? (i + 1) % c.n : Math.min(i + 1, c.n - 1); o[a] = c.row + i; o[a + 1] = c.row + j; o[a + 2] = Math.min(1, x - i); }
function up(at, r, n) { r.count = n; at.updateRanges.length = 0; at.updateRanges.push(r); at.needsUpdate = true; }
