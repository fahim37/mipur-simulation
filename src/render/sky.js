// Time of day: sun and moon, sky colours, haze, clouds and stars, plus a tiny cube of the sky used for reflections.
import * as THREE from 'three'; import { U, outGLSL } from './shade.js';
const c = (h, k = 1) => { const q = new THREE.Color(h); return [q.r * k, q.g * k, q.b * k]; };
// hour: [sun colour, zenith, horizon, ambient sky, ambient horizon, ground bounce, haze, haze toward the sun, night]
const D = (sun, zen, hor, aS, aH, aG, fog, fs, n) => [...sun, ...zen, ...hor, ...aS, ...aH, ...aG, ...fog, ...fs, n];
const KEYS = [
  [0, D(c('#5f7fc4', .16), c('#070b18', .55), c('#1c2236', .55), c('#2a3a60', .72), c('#3d3c48', .76), c('#2a2420', .5), c('#1d2130', .5), c('#2a3048', .5), 1)],
  [4.7, D(c('#5f7fc4', .14), c('#0b1226', .7), c('#2b2f48', .7), c('#2c3e6a', .66), c('#3f3e58', .7), c('#272120', .45), c('#2a2f46', .6), c('#4a4058', .6), 1)],
  [5.7, D(c('#ff8a4a', .5), c('#2f4a7c', .8), c('#e79a72', .9), c('#5c73a6', .55), c('#b98f86', .5), c('#5a463b', .4), c('#b08f92', .7), c('#ffb27c', 1), .55)],
  [6.8, D(c('#ffc58a', 2.3), c('#3f74b8', .95), c('#f0d2ae', 1), c('#7f9ecb', .62), c('#cdb9a4', .5), c('#8a7560', .35), c('#cdbfae', .85), c('#ffd9a4', 1.1), 0)],
  [9, D(c('#fff0d6', 3.5), c('#5b92cb', 1), c('#d9e0e3', 1.02), c('#8fb2dc', .68), c('#b9c3c8', .52), c('#a08d74', .36), c('#c6cccd', .92), c('#ffeccb', 1.1), 0)],
  [13, D(c('#fff6e6', 3.9), c('#568ecb', 1), c('#d8dfe4', 1.05), c('#8db3e0', .74), c('#b7c4cc', .56), c('#a8957a', .4), c('#c5cbcf', .95), c('#fff2da', 1.08), 0)],
  [16.2, D(c('#ffe6bd', 3.4), c('#6592c0', .98), c('#dcd8cc', 1.02), c('#8dabd2', .66), c('#c2bcab', .54), c('#a28a6a', .38), c('#c9c6bd', .9), c('#ffe0a8', 1.12), 0)],
  [17.4, D(c('#ffae62', 2.4), c('#3a5f9e', .85), c('#f2ab72', 1), c('#7d8fb8', .55), c('#cfa283', .5), c('#8a664a', .36), c('#cf9f80', .85), c('#ffbd74', 1.15), .12)],
  [18.2, D(c('#ff7a3e', .6), c('#22355f', .75), c('#d97a55', .8), c('#4d5f92', .5), c('#8e6b70', .46), c('#4c3a36', .36), c('#8a6a72', .7), c('#ff9a62', .9), .7)],
  [19.2, D(c('#6f8fd0', .16), c('#0c1430', .7), c('#3d3650', .65), c('#31436e', .74), c('#4b4458', .76), c('#302824', .5), c('#30304a', .55), c('#4b4058', .55), 1)],
  [24, null]]; KEYS[KEYS.length - 1][1] = KEYS[0][1];
const cur = new Float32Array(25), warm = (c, k) => { const l = (c.r + c.g + c.b) / 3; c.setRGB(c.r + (l * 1.04 - c.r) * k, c.g + (l - c.g) * k, c.b + (l * .95 - c.b) * k); }; // hazy Dhaka air is less blue than a clear sky
export class Sky {
  constructor(R, Q) {
    this.R = R; this.Q = Q; this.hour = 9; this.cloud = 0.42; this.u = { uZen: { value: new THREE.Color() }, uHor: { value: new THREE.Color() }, uCloud: { value: 0.4 }, uMoon: { value: new THREE.Vector3(0, 1, 0) }, uDisc: { value: 1 }, uN: { value: noiseTex(R) } };
    const frag = (env) => `precision highp float; in vec3 vD; layout( location = 0 ) out vec4 oCol; uniform vec3 uSunDir, uMoon, uSunCol, uZen, uHor, uFogCol, uFogSun, uAmbGnd, uAmbSky, uAmbHor; uniform vec2 uAir; uniform float uCloud, uNight, uTime, uDisc; uniform sampler2D uN;\n${env ? '#define OUT( c ) ( c )' : outGLSL()}\n
      float h3( vec3 p ) { p = fract( p * 0.3183099 + 0.1 ); p *= 17.0; return fract( p.x * p.y * p.z * ( p.x + p.y + p.z ) ); }
      vec2 cl( vec3 d ) { if ( d.y < 0.012 ) return vec2( 0.0 ); vec2 p = d.xz / ( d.y + 0.16 ) * 0.40 + uTime * vec2( 0.0011, 0.0005 ); float n = textureLod( uN, p * 0.5, 0.0 ).r * 0.62 + textureLod( uN, p * 1.7 + 0.3, 0.0 ).r * 0.26 + textureLod( uN, p * 5.1, 0.0 ).r * 0.12; float a = smoothstep( 0.70 - uCloud * 0.42, 0.92 - uCloud * 0.30, n );
        vec2 q = p + normalize( uSunDir.xz + 1e-3 ) * 0.035; float m = textureLod( uN, q * 0.5, 0.0 ).r * 0.62 + textureLod( uN, q * 1.7 + 0.3, 0.0 ).r * 0.38; return vec2( a * smoothstep( 0.012, 0.13, d.y ), clamp( 0.62 + ( n - m ) * 3.2 - a * 0.22, 0.0, 1.25 ) ); }
      void main() { vec3 d = normalize( vD ); float y = max( d.y, 0.0 ), s = max( dot( d, uSunDir ), 0.0 ); vec3 c = mix( uHor, uZen, pow( clamp( y * 1.25, 0.0, 1.0 ), 0.62 ) );
        c = mix( c, uFogSun, ( 0.34 * pow( s, 5.0 ) + 0.4 * pow( s, 48.0 ) ) * ( 1.0 - uNight ) * ( 1.0 - 0.6 * y ) );
        ${env ? '' : 'if ( uNight > 0.3 && d.y > 0.0 ) { vec3 q = floor( d * 240.0 ); float st = step( 0.9975, h3( q ) ); if ( st > 0.0 ) { vec3 f = d * 240.0 - q - 0.5; st = 1.0 - smoothstep( 0.12, 0.42, length( f - d * dot( f, d ) ) ); } /* a round point, not the ragged cut of its cell */ c += st * vec3( 0.75, 0.8, 0.92 ) * ( uNight - 0.3 ) * y * ( 0.7 + 0.3 * sin( uTime * 3.0 + q.x ) ); }'}
        float mo = dot( d, uMoon ); c += vec3( 0.9, 0.93, 1.0 ) * uNight * ( smoothstep( 0.99985, 0.9999, mo ) * 1.6 + 0.05 * pow( max( mo, 0.0 ), 300.0 ) );
        vec2 k = cl( d ); vec3 lit = uAmbSky * 0.95 + uAmbHor * 0.35 + uSunCol * 0.20 * k.y + uFogSun * pow( s, 8.0 ) * 0.4 * ( 1.0 - uNight ); c = mix( c, lit, k.x * 0.93 );
        c += uSunCol * ( smoothstep( 0.99987, 0.99995, s ) * 5.0 * ( 1.0 - k.x ) + 0.05 * pow( s, 90.0 ) ) * uDisc;
        vec3 hz = mix( uFogCol, uFogSun, 0.30 * s + 0.45 * pow( s, 7.0 ) ); c = mix( c, hz, smoothstep( 0.16 - 0.05 * uAir.x, -0.01 - 0.03 * uAir.x, d.y ) * ${env ? '0.8' : '( 0.9 + 0.1 * uAir.x )'} ); /* high up the band of haze is thinner, and as thick at its foot as over the ground below */
        ${env ? 'float az = atan( d.x, d.z ) * 9.0, tp = 0.10 + 0.16 * h3( vec3( floor( az ), 1.0, 2.0 ) ); vec3 wall = ( uAmbHor * 0.55 + uSunCol * 0.10 ); if ( d.y < tp ) c = mix( wall * 0.75, c, smoothstep( tp - 0.03, tp, d.y ) ); if ( d.y < 0.0 ) c = mix( wall * 0.6, uAmbGnd * 0.45 + uSunCol * 0.05, smoothstep( 0.0, -0.2, d.y ) );' : ''}
        oCol = vec4( OUT( c ), 1.0 ); }`;
    const mk = (env) => { const m = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, side: THREE.BackSide, depthWrite: false, toneMapped: false, uniforms: { ...this.u }, name: env ? 'skyEnv' : 'sky', vertexShader: env ? 'out vec3 vD; void main() { vD = position; gl_Position = projectionMatrix * modelViewMatrix * vec4( position, 1.0 ); }' : 'out vec3 vD; void main() { vD = position; vec4 p = projectionMatrix * vec4( mat3( viewMatrix ) * position, 1.0 ); gl_Position = p.xyww; }', fragmentShader: frag(env) }); for (const k of ['uSunDir', 'uSunCol', 'uFogCol', 'uFogSun', 'uAmbGnd', 'uAmbSky', 'uAmbHor', 'uNight', 'uTime', 'uAir']) m.uniforms[k] = U[k]; return m; };
    this.mesh = new THREE.Mesh(new THREE.SphereGeometry(1, 32, 20), mk(false)); this.mesh.frustumCulled = false; this.mesh.renderOrder = 50; this.mesh.name = 'sky';
    this.es = new THREE.Scene(); this.es.add(new THREE.Mesh(new THREE.SphereGeometry(5, 32, 20), mk(true))); this.rt = new THREE.WebGLCubeRenderTarget(Q.low ? 64 : 128, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }); this.cc = new THREE.CubeCamera(0.1, 20, this.rt); U.uEnv.value = this.rt.texture; this.last = -9;
  }
  /** hour 0..24, clouds 0..1, rain 0..1 */
  set(hour, cloud = this.cloud, rain = 0) {
    this.hour = hour = ((hour % 24) + 24) % 24; this.cloud = cloud; let i = 0; while (KEYS[i + 1][0] <= hour) i++; const a = KEYS[i], b = KEYS[i + 1], t = (hour - a[0]) / (b[0] - a[0]); for (let k = 0; k < 25; k++) cur[k] = a[1][k] + (b[1][k] - a[1][k]) * t;
    const day = hour > 5.35 && hour < 18.65, k = day ? (hour - 5.35) / 13.3 : ((hour + (hour < 12 ? 24 : 0)) - 18.65) / 10.7, el = Math.sin(k * Math.PI) * (day ? 1.08 : 0.95), az = (0.5 - k) * Math.PI * 0.98; // winter sun: rises east, passes south
    const S = U.uSunDir.value; S.set(Math.sin(az) * Math.cos(el * 0.95), Math.max(Math.sin(el * 0.95), 0.045), Math.cos(az) * Math.cos(el * 0.95) * 0.72 + 0.16).normalize(); this.u.uMoon.value.copy(S); this.u.uDisc.value = day ? 1 : 0;
    const g = Math.max(rain, Math.max(0, cloud - 0.72) * 2.6), dim = 1 - 0.86 * g, G = (o, j, m = 1) => { let r = cur[j], q = cur[j + 1], s = cur[j + 2]; const l = (r + q + s) / 3; o.setRGB((r + (l - r) * g * .8) * m, (q + (l - q) * g * .8) * m, (s + (l * 1.05 - s) * g * .8) * m); };
    G(U.uSunCol.value, 0, dim * .72); G(this.u.uZen.value, 3, 1 - .35 * g); G(this.u.uHor.value, 6, 1 - .3 * g); const lift = 1 + .45 * (1 - U.uNight.value) + .6 * U.uNight.value ** 2; /* streets without lamps: dark, but one sees where one is going */ G(U.uAmbSky.value, 9, 1.42 * lift); G(U.uAmbHor.value, 12, 1.46 * lift); G(U.uAmbGnd.value, 15, (.95 - .25 * g) * lift); /* shade as light as in the street pictures */ warm(U.uAmbSky.value, day ? .30 : 0); warm(U.uAmbHor.value, day ? .25 : 0); G(U.uFogCol.value, 18, 1 - .28 * g); G(U.uFogSun.value, 21, 1 - .4 * g);
    if (g > 0.01) U.uFogSun.value.lerp(U.uFogCol.value, g * .8); U.uNight.value = cur[24]; this.u.uCloud.value = Math.min(1, cloud + rain * .4); U.uRain.value = rain; U.uFog.value.x = 0.00062 + 0.0011 * rain; U.uFog.value.y = 0.00125 + 0.0012 * rain + (hour < 8.5 && hour > 5 ? 0.0011 * Math.sin((hour - 5) / 3.5 * Math.PI) : 0);
  }
  /** Refresh reflections now and then. */
  env(force) { const t = this.hour * 60 + U.uTime.value * 0.25; if (!force && Math.abs(t - this.last) < 2) return; this.last = t; const o = this.R.getRenderTarget(); this.cc.update(this.R, this.es); this.R.setRenderTarget(o); }
}
function noiseTex(R) { // tiling value-noise clouds
  const n = 256, d = new Uint8Array(n * n), g = (p, s) => { const a = new Float32Array(p * p); let h = s; for (let i = 0; i < a.length; i++) { h = Math.imul(h ^ h >>> 15, 2246822519) + 0x9e3779b9 | 0; a[i] = ((h ^ h >>> 13) >>> 0) / 4294967296; } return a; }; const o = [4, 8, 16, 32, 64].map((p, i) => [p, g(p, 77 + i * 131), [.5, .27, .13, .07, .04][i]]);
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { let v = 0; for (const [p, a, w] of o) { const fx = x / n * p, fy = y / n * p, ix = fx | 0, iy = fy | 0; let u = fx - ix, t = fy - iy; u = u * u * (3 - 2 * u); t = t * t * (3 - 2 * t); const A = a[iy * p + ix], B = a[iy * p + (ix + 1) % p], C2 = a[(iy + 1) % p * p + ix], E = a[(iy + 1) % p * p + (ix + 1) % p]; v += w * (A + (B - A) * u + (C2 - A) * t + (A - B - C2 + E) * u * t); } d[y * n + x] = Math.max(0, Math.min(255, (v - .5) * 1.7 * 255 + 128)); }
  const t = new THREE.DataTexture(d, n, n, THREE.RedFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t;
}
