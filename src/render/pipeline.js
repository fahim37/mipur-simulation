import * as THREE from 'three';
import { Pass } from './pass.js';
import { GLSL_GRADE } from './grade.js';

const HF = THREE.HalfFloatType;
const rt = (w, h, o = {}) => new THREE.WebGLRenderTarget(w, h, { type: HF, format: THREE.RGBAFormat, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, generateMipmaps: false, ...o });

const F1 = {}, flat = (v) => (F1[v] ??= (() => { const t = new THREE.DataTexture(new Uint8Array([v, v, v, 255]), 1, 1); t.needsUpdate = true; return t; })());
export class Pipeline {
  constructor(R, Q) {
    this.R = R; this.Q = Q; this.scale = 1; this.eco = 0; /* 1: no smoothing of edges by the card (the last pass still does its own), 2: also no soft shade in corners and no glow, see adapt.js */ this.want = 0; this.fx = { speed: 0, flash: 0, sat: 1, fade: 0, night: 0,  focus: new THREE.Vector2(0.5, 0.5) };
    this.low = !Q.post;
    if (this.low) return;
    const C = { value: null };
    this.pAO = new Pass(`uniform sampler2D d; uniform mat4 iP; uniform vec4 px; uniform float kR;
      vec3 P( vec2 u ) { vec4 q = iP * vec4( vec3( u, textureLod( d, u, 0. ).r ) * 2.0 - 1.0, 1.0 ); return q.xyz / q.w; }
      void main(){ vec3 p = P( vUv ); if ( p.z < -140.0 ) { o = vec4( 1.0, -p.z, 0., 1. ); return; }
        vec3 r = P( vUv + vec2( px.x, 0. ) ) - p, l = p - P( vUv - vec2( px.x, 0. ) ), t = P( vUv + vec2( 0., px.y ) ) - p, b = p - P( vUv - vec2( 0., px.y ) );
        vec3 n = normalize( cross( abs( r.z ) < abs( l.z ) ? r : l, abs( t.z ) < abs( b.z ) ? t : b ) );
        float rad = 1.05, sr = min( rad * kR / -p.z, 0.16 ); float ph = 6.2831853 * fract( 52.9829189 * fract( dot( gl_FragCoord.xy, vec2( 0.06711056, 0.00583715 ) ) ) );
        float a = 0.0; const int N = 11; for ( int i = 0; i < N; i ++ ) { float k = ( float( i ) + 0.5 ) / float( N ); float an = ph + k * 6.2831853 * 3.0; vec2 u = vUv + vec2( cos( an ) * px.z, sin( an ) ) * sr * k; vec3 v = P( u ) - p; float vv = dot( v, v ), vn = dot( v, n ) - 0.012 - 0.0016 * -p.z; float f = max( rad * rad - vv, 0.0 ) / ( rad * rad ); a += f * f * max( vn, 0.0 ) / ( sqrt( vv ) + 0.06 ); }
        o = vec4( clamp( 1.0 - a * 2.5 / float( N ) * 1.55, 0.0, 1.0 ), -p.z, 0., 1. ); }`, { d: { value: null }, iP: { value: new THREE.Matrix4() }, px: { value: new THREE.Vector4() }, kR: { value: 1 } });
    this.pBl = new Pass(`uniform sampler2D a; uniform vec2 dir; void main(){ vec2 c = texture( a, vUv ).rg; float s = c.r * 0.28, w = 0.28; for ( int i = -3; i <= 3; i ++ ) { if ( i == 0 ) continue; vec2 q = texture( a, vUv + dir * float( i ) ).rg; float k = exp( -float( i * i ) * 0.16 ) * 0.25 * max( 0.0, 1.0 - abs( q.g - c.g ) / ( 0.10 + 0.035 * c.g ) ); s += q.r * k; w += k; } o = vec4( s / w, c.g, 0., 1. ); }`, { a: { value: null }, dir: { value: new THREE.Vector2() } });
    this.pDn = new Pass(`uniform sampler2D a; uniform vec2 px; uniform float first; void main(){ vec3 c = texture( a, vUv ).rgb * 0.25; vec3 s = c; 
        vec2 e = px; s += ( texture( a, vUv + e ).rgb + texture( a, vUv - e ).rgb + texture( a, vUv + vec2( e.x, -e.y ) ).rgb + texture( a, vUv + vec2( -e.x, e.y ) ).rgb ) * 0.125; s += ( texture( a, vUv + vec2( e.x * 2., 0. ) ).rgb + texture( a, vUv - vec2( e.x * 2., 0. ) ).rgb + texture( a, vUv + vec2( 0., e.y * 2. ) ).rgb + texture( a, vUv - vec2( 0., e.y * 2. ) ).rgb ) * 0.0625;
        if ( first > 0.5 ) { s = min( s, vec3( 14.0 ) ); float L = max( s.r, max( s.g, s.b ) ); s *= smoothstep( 0.92, 2.1, L ); } o = vec4( s, 1. ); }`, { a: C, px: { value: new THREE.Vector2() }, first: { value: 0 } });
    this.pUp = new Pass(`uniform sampler2D a; uniform sampler2D b; uniform vec2 px; uniform float k; void main(){ vec2 e = px; vec3 s = texture( a, vUv ).rgb * 0.25; s += ( texture( a, vUv + vec2( e.x, 0. ) ).rgb + texture( a, vUv - vec2( e.x, 0. ) ).rgb + texture( a, vUv + vec2( 0., e.y ) ).rgb + texture( a, vUv - vec2( 0., e.y ) ).rgb ) * 0.125; s += ( texture( a, vUv + e ).rgb + texture( a, vUv - e ).rgb + texture( a, vUv + vec2( e.x, -e.y ) ).rgb + texture( a, vUv + vec2( -e.x, e.y ) ).rgb ) * 0.0625; o = vec4( texture( b, vUv ).rgb + s * k, 1. ); }`, { a: { value: null }, b: { value: null }, px: { value: new THREE.Vector2() }, k: { value: 0.85 } });
    this.pCo = new Pass(`uniform sampler2D a; uniform sampler2D ao; uniform sampler2D bl; uniform float speed; uniform float asp; uniform float fade; uniform float flash; uniform vec2 focus; uniform float sat; uniform vec2 aopx; ${GLSL_GRADE}
      void main(){ vec2 v = vUv - focus; float r = length( v * vec2( asp, 1.0 ) ); float k = speed * smoothstep( 0.32, 1.05, r ) * 0.050; vec3 c = texture( a, vUv ).rgb;
        if ( k > 0.0005 ) { float jt = fract( 52.98 * fract( dot( gl_FragCoord.xy, vec2( 0.0671, 0.00583 ) ) ) ); for ( int i = 1; i < 6; i ++ ) c += min( texture( a, vUv - v * k * ( float( i ) - jt ) / 5.0 ).rgb, vec3( 6.0 ) ); c /= 6.0; }
        float A = texture( ao, vUv ).r; float L = dot( c, vec3( 0.3333 ) ); A = mix( A, 1.0, smoothstep( 0.55, 1.7, L ) * 0.75 ); c *= mix( vec3( 0.10, 0.09, 0.085 ), vec3( 1.0 ), A );
        c += texture( bl, vUv ).rgb * 0.085; c *= 1.0 - 0.26 * smoothstep( 0.45, 1.25, r ); float g = dot( c, vec3( 0.3333 ) ); c = mix( vec3( g ), c, sat ); c += flash * vec3( 1.0, 0.96, 0.85 );
        c = grade( c ); c *= 1.0 - fade; o = vec4( c, dot( c, vec3( 0.299, 0.587, 0.114 ) ) ); }`,
    { a: { value: null }, ao: { value: null }, bl: { value: null }, speed: { value: 0 }, asp: { value: 1 }, fade: { value: 0 }, flash: { value: 0 }, focus: { value: new THREE.Vector2(0.5, 0.5) }, sat: { value: 1 }, aopx: { value: new THREE.Vector2() } });
    /* Smoothing and sharpening only in part where there is strong contrast: in full they make lettering, shop goods and woven cloth blink with every step (measured, wip/day27b/flick). */
    this.pFX = new Pass(`uniform sampler2D a; uniform vec2 px; uniform float k; void main(){
        vec4 m = textureLod( a, vUv, 0. ); float nw = textureLod( a, vUv + vec2( -1., 1. ) * px, 0. ).a, ne = textureLod( a, vUv + px, 0. ).a, sw = textureLod( a, vUv - px, 0. ).a, se = textureLod( a, vUv + vec2( 1., -1. ) * px, 0. ).a;
        float mn = min( m.a, min( min( nw, ne ), min( sw, se ) ) ), mx = max( m.a, max( max( nw, ne ), max( sw, se ) ) ); vec3 c = m.rgb;
        if ( mx - mn > max( 0.035, mx * 0.09 ) ) { vec2 d = vec2( -( ( nw + ne ) - ( sw + se ) ), ( nw + sw ) - ( ne + se ) ); d.x = -d.x * -1.0; float rd = max( ( nw + ne + sw + se ) * 0.03125, 0.0078125 ); float rc = 1.0 / ( min( abs( d.x ), abs( d.y ) ) + rd ); d = clamp( d * rc, -7.0, 7.0 ) * px;
          vec3 A = 0.5 * ( textureLod( a, vUv + d * ( 1.0 / 3.0 - 0.5 ), 0. ).rgb + textureLod( a, vUv + d * ( 2.0 / 3.0 - 0.5 ), 0. ).rgb ); vec3 B = A * 0.5 + 0.25 * ( textureLod( a, vUv - d * 0.5, 0. ).rgb + textureLod( a, vUv + d * 0.5, 0. ).rgb ); float lb = dot( B, vec3( 0.299, 0.587, 0.114 ) ); c = mix( c, ( lb < mn || lb > mx ) ? A : B, k ); }
        vec3 n = textureLod( a, vUv + vec2( 0., px.y ), 0. ).rgb + textureLod( a, vUv - vec2( 0., px.y ), 0. ).rgb + textureLod( a, vUv + vec2( px.x, 0. ), 0. ).rgb + textureLod( a, vUv - vec2( px.x, 0. ), 0. ).rgb; c += clamp( ( c - n * 0.25 ) * 0.22, -0.05, 0.05 ) * ( 1.0 - smoothstep( 0.06, 0.22, mx - mn ) );
        o = vec4( c, 1.0 ); }`, { a: { value: null }, px: { value: new THREE.Vector2() }, k: { value: 0.5 } });
  }
  resize(cssW, cssH) {
    const Q = this.Q; let dpr = Math.min(window.devicePixelRatio || 1, Q.dprMax); const lim = Math.sqrt(Q.px / (cssW * cssH)); dpr = Math.min(dpr, lim);
    this.css = [cssW, cssH]; this.dpr = dpr; this.apply();
  }
  apply() {
    const [cw, ch] = this.css; const w = Math.max(16, Math.round(cw * this.dpr * this.scale)), h = Math.max(16, Math.round(ch * this.dpr * this.scale)); this.w = w; this.h = h;
    if (this.low) { this.R.setPixelRatio(1); this.R.setSize(w, h, false); return; }
    this.R.setPixelRatio(1); this.R.setSize(Math.round(cw * this.dpr), Math.round(ch * this.dpr), false);
    for (const t of [this.hdr, this.ao, this.ao2, this.ldr, ...(this.down || []), ...(this.up || [])]) t?.dispose?.(); this.hdr?.depthTexture?.dispose();
    const D = new THREE.DepthTexture(w, h, THREE.UnsignedIntType);
    this.hdr = rt(w, h, { depthBuffer: true, depthTexture: D, samples: this.eco ? 0 : this.Q.msaa }); const aw = w >> 1, ah = h >> 1;
    this.ao = rt(aw, ah, { format: THREE.RGFormat }); this.ao2 = rt(aw, ah, { format: THREE.RGFormat }); this.ldr = rt(w, h, { type: THREE.UnsignedByteType });
    this.down = []; this.up = []; let bw = w >> 1, bh = h >> 1; for (let i = 0; i < 6 && bh > 6; i++) { this.down.push(rt(bw, bh)); this.up.push(rt(bw, bh)); bw >>= 1; bh >>= 1; }
  }
  setScale(s) { const e = this.low ? 0 : this.want | 0; if (Math.abs(s - this.scale) < 0.015 && e === this.eco) return; this.scale = s; this.eco = e; this.apply(); }
  render(scene, cam) {
    const R = this.R, fx = this.fx;
    if (this.low) { R.setRenderTarget(null); R.clear(); R.render(scene, cam); return; }
    R.setRenderTarget(this.hdr); R.clear(); R.render(scene, cam);
    const w = this.w, h = this.h, asp = w / h;
    let u, cur = null; if (this.eco < 2) { u = this.pAO.u; u.d.value = this.hdr.depthTexture; u.iP.value.copy(cam.projectionMatrixInverse); u.px.value.set(1 / w, 1 / h, h / w, 0); u.kR.value = cam.projectionMatrix.elements[5] * 0.5; this.pAO.render(R, this.ao);
    u = this.pBl.u; u.a.value = this.ao.texture; u.dir.value.set(2 / w, 0); this.pBl.render(R, this.ao2); u.a.value = this.ao2.texture; u.dir.value.set(0, 2 / h); this.pBl.render(R, this.ao);
    u = this.pDn.u; let src = this.hdr; this.down.forEach((d, i) => { u.a.value = src.texture; u.px.value.set(1 / src.width, 1 / src.height); u.first.value = i ? 0 : 1; this.pDn.render(R, d); src = d; });
    u = this.pUp.u; cur = this.down[this.down.length - 1]; for (let i = this.down.length - 2; i >= 0; i--) { u.a.value = cur.texture; u.b.value = this.down[i].texture; u.px.value.set(1 / cur.width, 1 / cur.height); this.pUp.render(R, this.up[i]); cur = this.up[i]; } }
    u = this.pCo.u; u.a.value = this.hdr.texture; u.ao.value = cur ? this.ao.texture : flat(255); u.bl.value = cur ? cur.texture : flat(0); u.speed.value = fx.speed; u.asp.value = asp; u.fade.value = fx.fade; u.flash.value = fx.flash; u.focus.value.copy(fx.focus); u.sat.value = fx.sat; this.pCo.render(R, this.ldr);
    this.pFX.u.a.value = this.ldr.texture; this.pFX.u.k.value = this.eco ? 0.65 : 0.5; /* without the card's own smoothing the edges need more of it */ this.pFX.u.px.value.set(1 / w, 1 / h); this.pFX.render(R, null);
  }
}
