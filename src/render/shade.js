// The one light model every lit thing uses: sun with cascaded shadows, sky light, local night lights, reflections, haze.
// worldMat() builds a material from a small surface snippet, depthMat() its shadow twin. Contract in docs/DESIGN.md.
import * as THREE from 'three';
import { GLSL_GRADE } from './grade.js';
const V3 = (x, y, z) => new THREE.Vector3(x, y, z), C = (r, g, b) => new THREE.Color(r, g, b), val = (value) => ({ value });
function white() { const t = new THREE.DataTexture(new Uint8Array([255, 0, 0, 255]), 1, 1); t.needsUpdate = true; return t; }
export const U = {
  uTime: val(0), uNight: val(0), uWet: val(0), uRain: val(0),
  uSunDir: val(V3(0.4, 0.7, 0.3).normalize()), uSunCol: val(C(3, 2.8, 2.4)), uAmbSky: val(C(0.5, 0.65, 0.9)), uAmbHor: val(C(0.5, 0.55, 0.6)), uAmbGnd: val(C(0.25, 0.22, 0.18)),
  uFogCol: val(C(0.7, 0.78, 0.86)), uFogSun: val(C(1, 0.9, 0.7)), uFog: val(new THREE.Vector4(0.00045, 0.0009, 0.03, 0.97)), // even haze, low haze, falloff with height, most it may cover
  uAir: val(new THREE.Vector2(0, 0.35)), // the player flies: how high up he is 0..1 (0 on every street and roof), how steeply the haze closes; set in game/air.js
  uSh0: val(null), uSh1: val(null), uSh2: val(null), uShM: val([new THREE.Matrix4(), new THREE.Matrix4(), new THREE.Matrix4()]), uShT: val([V3(2048, 0.03, 0), V3(2048, 0.1, 0), V3(2048, 0.35, 0)]), // size in texels, normal offset in metres
  uSVF: val(white()), uSVFR: val(new THREE.Vector4(0, 0, 1, 1)), // open-sky map: x0 z0 1/w 1/h
  uEnv: val(null), uLM: val(null), uLMR: val(new THREE.Vector4(0, 0, 1 / 256, 0)), // light map origin x z, 1/size, strength
};
let LOW = false, LITE = false, CASC = 3; export const setTier = (Q) => { LOW = Q.low; LITE = !!Q.lite; CASC = Q.casc.length; }; export const isLow = () => LOW;
const APPLE = /Mac|iPhone|iPad|iPod/.test(globalThis.navigator?.userAgent || '');

export const GLSL_LIGHT = () => /* glsl */`
#define SHTEX( m, p ) ${APPLE ? 'texture( m, p )' : 'textureLod( m, p, 0. )'}
uniform float uTime, uNight, uWet, uRain; uniform vec3 uSunDir, uSunCol, uAmbSky, uAmbHor, uAmbGnd, uFogCol, uFogSun; uniform vec4 uFog; uniform vec2 uAir;
uniform highp sampler2DShadow uSh0, uSh1; ${CASC > 2 ? 'uniform highp sampler2DShadow uSh2;' : ''} uniform mat4 uShM[3]; uniform vec3 uShT[3];
uniform sampler2D uSVF; uniform vec4 uSVFR; uniform samplerCube uEnv; uniform sampler2D uLM; uniform vec4 uLMR;
vec3 lin( vec3 c ) { return c * ( c * ( c * 0.305306011 + 0.682171111 ) + 0.012522878 ); }
float hash1( float n ) { return fract( sin( n * 91.3458 ) * 47453.5453 ); }
float hash2( vec2 p ) { vec3 q = fract( vec3( p.xyx ) * 0.1031 ); q += dot( q, q.yzx + 33.33 ); return fract( ( q.x + q.y ) * q.z ); }
float pcf9( highp sampler2DShadow m, float n, vec3 p ) {
  vec2 uv = p.xy * n, tx = vec2( 1.0 / n ); vec2 b = floor( uv + 0.5 ), st = uv + 0.5 - b; b = ( b - 0.5 ) * tx;
  vec3 uw = vec3( 4.0 - 3.0 * st.x, 7.0, 1.0 + 3.0 * st.x ), vw = vec3( 4.0 - 3.0 * st.y, 7.0, 1.0 + 3.0 * st.y );
  vec3 uo = vec3( ( 3.0 - 2.0 * st.x ) / uw.x - 2.0, ( 3.0 + st.x ) / uw.y, st.x / uw.z + 2.0 ) * tx.x, vo = vec3( ( 3.0 - 2.0 * st.y ) / vw.x - 2.0, ( 3.0 + st.y ) / vw.y, st.y / vw.z + 2.0 ) * tx.y; float s = 0.0;
  s += uw.x * vw.x * SHTEX( m, vec3( b + vec2( uo.x, vo.x ), p.z ) ); s += uw.y * vw.x * SHTEX( m, vec3( b + vec2( uo.y, vo.x ), p.z ) ); s += uw.z * vw.x * SHTEX( m, vec3( b + vec2( uo.z, vo.x ), p.z ) );
  s += uw.x * vw.y * SHTEX( m, vec3( b + vec2( uo.x, vo.y ), p.z ) ); s += uw.y * vw.y * SHTEX( m, vec3( b + vec2( uo.y, vo.y ), p.z ) ); s += uw.z * vw.y * SHTEX( m, vec3( b + vec2( uo.z, vo.y ), p.z ) );
  s += uw.x * vw.z * SHTEX( m, vec3( b + vec2( uo.x, vo.z ), p.z ) ); s += uw.y * vw.z * SHTEX( m, vec3( b + vec2( uo.y, vo.z ), p.z ) ); s += uw.z * vw.z * SHTEX( m, vec3( b + vec2( uo.z, vo.z ), p.z ) ); return s / 144.0;
}
float pcf4( highp sampler2DShadow m, float n, vec3 p ) { float o = 0.7 / n; return 0.25 * ( SHTEX( m, p + vec3( -o, -o, 0. ) ) + SHTEX( m, p + vec3( o, -o, 0. ) ) + SHTEX( m, p + vec3( -o, o, 0. ) ) + SHTEX( m, p + vec3( o, o, 0. ) ) ); }
float inBox( vec3 p, float w ) { vec2 d = min( p.xy, 1.0 - p.xy ); return clamp( min( d.x, d.y ) / w, 0.0, 1.0 ) * step( p.z, 1.0 ); }
float sunShadow( vec3 wp, vec3 n ) {
  float k = 1.0 - clamp( dot( n, uSunDir ), 0.0, 1.0 ), s = 1.0; vec3 p0 = ( uShM[0] * vec4( wp + n * uShT[0].y * ( 0.5 + k ), 1.0 ) ).xyz; float f0 = inBox( p0, 0.10 );
  if ( f0 < 1.0 ) { vec3 p1 = ( uShM[1] * vec4( wp + n * uShT[1].y * ( 0.5 + k ), 1.0 ) ).xyz; float f1 = inBox( p1, 0.08 );
    ${CASC > 2 ? 'if ( f1 < 1.0 ) { vec3 p2 = ( uShM[2] * vec4( wp + n * uShT[2].y * ( 0.5 + k ), 1.0 ) ).xyz; float f2 = inBox( p2, 0.05 ); if ( f2 > 0.0 ) s = mix( 1.0, pcf4( uSh2, uShT[2].x, p2 ), f2 ); }' : ''}
    if ( f1 > 0.0 ) s = mix( s, ${LITE ? 'SHTEX( uSh1, p1 )' : 'pcf4( uSh1, uShT[1].x, p1 )'}, f1 ); }
  if ( f0 > 0.0 ) s = mix( s, ${LOW ? 'pcf4' : 'pcf9'}( uSh0, uShT[0].x, p0 ), f0 ); return s;
}
// Lamps, headlights and shop fronts are splatted into a map seen from above; walls read it a little in front of themselves.
vec3 localLight( vec3 wp, vec3 n ) {
  if ( uLMR.w < 0.003 ) return vec3( 0.0 ); vec2 uv = ( wp.xz + n.xz * 1.6 - uLMR.xy ) * uLMR.z; vec2 e = min( uv, 1.0 - uv ); float f = clamp( min( e.x, e.y ) * 12.0, 0.0, 1.0 ); if ( f <= 0.0 ) return vec3( 0.0 );
  vec4 t = textureLod( uLM, uv, 0.0 ); float dy = wp.y - t.a / max( t.r + t.g + t.b, 1e-4 ); return t.rgb * uLMR.w * f * ( 0.42 + 0.58 * max( n.y, 0.0 ) ) * exp( -max( dy - 0.4, 0.0 ) * 0.17 ) * smoothstep( -2.6, -0.5, dy );
}
// Wet ground at night: the light map stands in for a ceiling of lamps five metres up, looked at along the mirrored ray, so lamps, headlights and shop fronts draw long streaks towards the eye. One texture read, only while it is wet.
vec3 wetLight( vec3 wp, vec3 R, float rough, float nv ) {
  vec2 uv = ( wp.xz + R.xz * min( 5.0 / max( R.y, 0.05 ), 60.0 ) - uLMR.xy ) * uLMR.z, e = min( uv, 1.0 - uv ); vec4 t = textureLod( uLM, uv, 0.0 ); float dy = wp.y - t.a / max( t.r + t.g + t.b, 1e-4 );
  float l = max( t.r, max( t.g, t.b ) ); return t.rgb / max( l, 1.0 ) * smoothstep( 0.55, 1.65, l ) * ( 1.0 - smoothstep( 1.5, 3.0, abs( dy ) ) ) * clamp( min( e.x, e.y ) * 12.0, 0.0, 1.0 ) * uLMR.w * uWet * ( 1.0 - rough ) * ( 0.03 + 0.97 * pow( 1.0 - nv, 5.0 ) );
}
float skyView( vec3 wp, vec3 n ) { vec2 t = textureLod( uSVF, ( wp.xz + n.xz * 3.2 - uSVFR.xy ) * uSVFR.zw, 0.0 ).rg; return 0.50 + 0.50 * mix( t.r, 1.0, smoothstep( 0.0, 1.2, wp.y / max( t.g * 51.0, 2.5 ) ) ); }
vec3 envAt( vec3 r, float rough ) { r.y = max( r.y, -0.12 ); return textureLod( uEnv, r, rough * 5.0 ).rgb; }
vec3 haze( vec3 col, vec3 wp ) {
  vec3 v = wp - cameraPosition; float d = length( v ); vec3 dir = v / max( d, 1e-3 ); float h0 = max( cameraPosition.y, 0.0 ), h1 = max( wp.y, 0.0 ), dh = h1 - h0, e0 = exp( -h0 * uFog.z ), e1 = exp( -h1 * uFog.z ), avg = abs( dh ) > 0.05 ? ( e0 - e1 ) / ( dh * uFog.z ) : e0;
  float od = d * ( uFog.x + uFog.y * avg ), c = max( dot( dir, uSunDir ), 0.0 ); float f = 1.0 - exp( -od - od * od * uAir.y ); col = max( mix( vec3( dot( col, vec3( 0.2126, 0.7152, 0.0722 ) ) ), col, 1.0 + 0.18 * uAir.x * ( 1.0 - uNight ) ), 0.0 ); /* from above colours lie side by side and look paler than on the street */ return mix( col, mix( uFogCol, uFogSun, 0.30 * c + 0.45 * pow( c, 7.0 ) ), min( f, uFog.w ) );
}
vec3 envBRDF( vec3 F0, float ro, float nv ) { vec4 r = ro * vec4( -1.0, -0.0275, -0.572, 0.022 ) + vec4( 1.0, 0.0425, 1.04, -0.04 ); float a = min( r.x * r.x, exp2( -9.28 * nv ) ) * r.x + r.y; vec2 ab = vec2( -1.04, 1.04 ) * a + r.zw; return F0 * ab.x + ab.y; }
struct Surf { vec3 alb; vec3 n; float rough; float metal; float ao; vec3 emis; float coat; float trans; float sun; };
vec3 shade( Surf s, vec3 wp, vec3 gn, vec3 V ) {
  vec3 N = s.n, L = uSunDir; float ndl = dot( N, L ), nl = max( ndl, 0.0 ), sh = ( nl > 0.0 || s.trans > 0.0 ) ? s.sun * sunShadow( wp, gn ) : 0.0;
  float sv = skyView( wp, gn ); vec3 amb = sv * ( N.y > 0.0 ? mix( uAmbHor, uAmbSky, N.y ) : mix( uAmbHor, uAmbGnd, -N.y ) ) + uSunCol * ( 0.030 + 0.030 * ( 1.0 - sv ) ), ll = localLight( wp, N ); vec3 dif = s.alb * ( 1.0 - s.metal ), F0 = mix( vec3( 0.04 ), s.alb, s.metal );
  vec3 col = dif * ( ( amb + ll ) * s.ao + uSunCol * sh * ( nl + s.trans * max( -ndl, 0.0 ) * 0.6 ) );
  vec3 H = normalize( L + V ); float nv = max( dot( N, V ), 0.02 ), nh = max( dot( N, H ), 0.0 ), vh = max( dot( V, H ), 0.0 ), a = max( s.rough * s.rough, 0.004 ), a2 = a * a, dn = nh * nh * ( a2 - 1.0 ) + 1.0;
  vec3 F = F0 + ( 1.0 - F0 ) * pow( 1.0 - vh, 5.0 ); col += uSunCol * sh * nl * F * min( a2 / ( 3.1416 * dn * dn ) / ( 4.0 * mix( nl * nv, 0.5 * ( nl + nv ), a ) + 0.02 ), 24.0 );
  vec3 R = reflect( -V, N ); float occ = clamp( s.ao * 1.15, 0.0, 1.0 ) * sv; vec3 envF = envBRDF( F0, s.rough, nv );
  ${LOW ? 'if ( s.rough < 0.5 )' : ''} col += envAt( R, s.rough ) * envF * occ * ( 1.0 - 0.55 * s.rough );
  if ( uWet > 0.02 && uLMR.w > 0.003 && gn.y > 0.9 ) col += wetLight( wp, R, s.rough, nv ) * 0.75;
  if ( s.coat > 0.0 ) { vec3 Rc = reflect( -V, gn ); float fc = ( 0.04 + 0.96 * pow( 1.0 - max( dot( gn, V ), 0.0 ), 5.0 ) ) * s.coat; float hc = max( dot( gn, H ), 0.0 ); col = col * ( 1.0 - fc ) + envAt( Rc, 0.03 ) * fc * occ + uSunCol * sh * s.coat * 0.04 * 60.0 * pow( hc, 900.0 ); }
  return col + s.emis;
}
`;
export const outGLSL = () => (LOW ? GLSL_GRADE + '\n#define OUT( c ) grade( c )' : '#define OUT( c ) ( c )');
const all = []; export const materials = all;
export function worldMat({ name = '', uniforms = {}, vertPars = '', vert = '', fragPars = '', surf = '', side = THREE.FrontSide, transparent = false, alphaTest = 0, defines = {}, depthWrite = true, offset = 0, alpha = '', raw = false, vertexColors = false }) {
  const m = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, side, transparent, depthWrite, defines, toneMapped: false, uniforms: { ...uniforms }, name, vertexColors,
    vertexShader: `out vec3 vW; out vec3 vN; out vec2 vUv; uniform float uTime, uNight, uWet; ${vertPars}
void main() { vec3 pos = position, nrm = normal; vUv = uv;\n${vert}
vec4 wp = vec4( pos, 1.0 ); mat3 nm = mat3( modelMatrix );
#ifdef USE_INSTANCING
  wp = instanceMatrix * wp; nrm = mat3( instanceMatrix ) * nrm;
#endif
wp = modelMatrix * wp; vW = wp.xyz; vN = normalize( nm * nrm ); gl_Position = projectionMatrix * viewMatrix * wp; }`,
    fragmentShader: `precision highp float; precision highp int; precision highp sampler2DArray; in vec3 vW; in vec3 vN; in vec2 vUv; layout( location = 0 ) out vec4 oCol;\n${GLSL_LIGHT()}\n${outGLSL()}\n${fragPars}
void main() { vec3 V = normalize( cameraPosition - vW ), gn = normalize( vN ); ${side === THREE.DoubleSide ? 'if ( ! gl_FrontFacing ) gn = -gn;' : ''} Surf s = Surf( vec3( 0.8 ), gn, 0.8, 0.0, 1.0, vec3( 0.0 ), 0.0, 0.0, 1.0 ); float alpha = 1.0;
${surf}
vec3 col = ${raw ? 's.alb' : 'shade( s, vW, gn, V )'}; oCol = vec4( OUT( haze( col, vW ) ), alpha ); }` });
  if (offset) { m.polygonOffset = true; m.polygonOffsetFactor = offset; m.polygonOffsetUnits = offset * 4; }
  for (const k in U) m.uniforms[k] = U[k]; all.push(m); return m;
}
/** Shadow-map twin. `clip` is GLSL that may discard (leaves, grilles). */
export function depthMat({ name = '', uniforms = {}, vertPars = '', vert = '', fragPars = '', clip = '', side = THREE.DoubleSide, defines = {} }) {
  const m = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, side, colorWrite: false, defines, name: name + ':depth', uniforms: { ...uniforms },
    vertexShader: `out vec2 vUv; out vec3 vW; out vec3 vN; uniform float uTime, uNight, uWet; ${vertPars}\nvoid main() { vec3 pos = position, nrm = normal; vUv = uv; vN = nrm;\n${vert}\nvec4 wp = vec4( pos, 1.0 );
#ifdef USE_INSTANCING
  wp = instanceMatrix * wp;
#endif
wp = modelMatrix * wp; vW = wp.xyz; gl_Position = projectionMatrix * viewMatrix * wp; }`,
    fragmentShader: `precision highp float; in vec2 vUv; in vec3 vW; in vec3 vN; layout( location = 0 ) out vec4 oCol; ${fragPars}\nvoid main() { ${clip}\noCol = vec4( 1.0 ); }` });
  for (const k of ['uTime', 'uNight', 'uWet']) m.uniforms[k] = U[k]; return m;
}
/** The same material once more, for meshes of another kind (single instead of tiled): one material for both makes three.js look its shader up again at every change. */
export function twin(m) { if (m.userData.twin) return m.userData.twin; const u = m.uniforms; m.uniforms = {}; const t = m.clone(); m.uniforms = t.uniforms = u; return (m.userData.twin = t); }
export const plainDepthI = depthMat({ name: 'plainI', side: THREE.FrontSide }), plainDepth = depthMat({ name: 'plain', side: THREE.FrontSide }), plainDepth2 = depthMat({ name: 'plain2' });
