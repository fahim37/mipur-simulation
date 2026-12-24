// Night lighting: every lamp, headlight and lit shop front near the camera is splatted additively into one map seen from above.
import * as THREE from 'three'; import { U } from './shade.js'; import { Rings } from './ring.js';
const MAX = 900;
export class LocalLights {
  constructor(R, Q, size = 256) {
    this.R = R; this.size = size; this.rt = new THREE.WebGLRenderTarget(Q.lm, Q.lm, { type: THREE.HalfFloatType, format: THREE.RGBAFormat, depthBuffer: false, minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter }); U.uLM.value = this.rt.texture; U.uLMR.value.set(0, 0, 1 / size, 0);
    this.a = new Float32Array(MAX * 4); this.b = new Float32Array(MAX * 4); this.n = 0; const g = new THREE.InstancedBufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); this.A = new THREE.InstancedBufferAttribute(this.a, 4).setUsage(THREE.DynamicDrawUsage); this.B = new THREE.InstancedBufferAttribute(this.b, 4).setUsage(THREE.DynamicDrawUsage); g.setAttribute('iA', this.A); g.setAttribute('iB', this.B); this.g = g;
    // The map's alpha carries height times brightness, so readers can recover how high the lit surface is.
    // iA: x z radius coneYaw(or 99 for round); iB: rgb, cone length factor
    const m = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, depthTest: false, depthWrite: false, transparent: true, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor, side: THREE.DoubleSide, uniforms: { r: U.uLMR }, name: 'splat',
      vertexShader: 'in vec4 iA; in vec4 iB; uniform vec4 r; out vec2 q; out vec4 c; out float k; void main() { q = position.xy; c = iB; k = iA.w; vec2 p = position.xy * iA.z; if ( iA.w < 50.0 ) { float s = sin( iA.w ), e = cos( iA.w ); vec2 f = vec2( -s, -e ), t = vec2( e, -s ); p = f * ( position.y + 1.0 ) * 0.5 * iA.z + t * position.x * iA.z * 0.42; } vec2 u = ( iA.xy + p - r.xy ) * r.z * 2.0 - 1.0; gl_Position = vec4( u, 0.0, 1.0 ); }',
      fragmentShader: 'precision highp float; in vec2 q; in vec4 c; in float k; layout( location = 0 ) out vec4 o; void main() { float f; if ( k > 50.0 ) { float d = dot( q, q ); if ( d > 1.0 ) discard; f = pow( 1.0 - d, 2.0 ); } else { float y = ( q.y + 1.0 ) * 0.5, w = 0.10 + 0.9 * y; f = smoothstep( 1.0, 0.25, abs( q.x ) / w ) * smoothstep( 0.0, 0.10, y ) * pow( 1.0 - y, 1.3 ) * 1.5; } o = c * f; }' });
    this.s = new THREE.Scene(); const q = new THREE.Mesh(g, m); q.frustumCulled = false; this.s.add(q); this.rings = new Rings(this.s); this.cam = new THREE.Camera(); this.clear = new THREE.Color(0, 0, 0);
  }
  begin(cx, cz) { this.n = 0; this.cx = cx; this.cz = cz; }
  add(x, z, rad, r, g, b, yaw = 99, h = 0) { const e = this.size / 2 + rad; if (this.n >= MAX || Math.abs(x - this.cx) > e || Math.abs(z - this.cz) > e) return; const i = this.n++ * 4; this.a[i] = x; this.a[i + 1] = z; this.a[i + 2] = rad; this.a[i + 3] = yaw; this.b[i] = r; this.b[i + 1] = g; this.b[i + 2] = b; this.b[i + 3] = h * (r + g + b); }
  end() {
    const k = Math.min(1, U.uNight.value * 1.15 + U.uRain.value * 0.35); U.uLMR.value.w = k; if (k < 0.003) return; const t = this.size / this.rt.width, ox = Math.round((this.cx - this.size / 2) / t) * t, oz = Math.round((this.cz - this.size / 2) / t) * t; U.uLMR.value.set(ox, oz, 1 / this.size, k);
    this.A.clearUpdateRanges(); this.A.addUpdateRange(0, this.n * 4); this.B.clearUpdateRanges(); this.B.addUpdateRange(0, this.n * 4); this.A.needsUpdate = this.B.needsUpdate = true; this.g.instanceCount = this.n; const R = this.R, o = R.getRenderTarget(); R.setRenderTarget(this.rt); R.setClearColor(this.clear, 0); R.clear(true, false, false); this.rings.begin(); R.render(this.s, this.cam); this.rings.end(); R.setRenderTarget(o);
  }
}
/** Soft glare around lamps: camera facing quads, brighter at night and in rain. */
export class Glows {
  constructor(scene, max = 420) { this.max = max; this.n = 0; const q = new THREE.InstancedBufferGeometry(); q.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); q.setIndex([0, 1, 2, 0, 2, 3]); this.A = new THREE.InstancedBufferAttribute(new Float32Array(max * 4), 4).setUsage(THREE.DynamicDrawUsage); this.B = new THREE.InstancedBufferAttribute(new Float32Array(max * 3), 3).setUsage(THREE.DynamicDrawUsage); q.setAttribute('iA', this.A); q.setAttribute('iB', this.B); this.q = q;
    const m = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, transparent: true, depthWrite: false, toneMapped: false, name: 'glow', blending: THREE.AdditiveBlending, vertexShader: 'in vec4 iA; in vec3 iB; out vec2 v; out vec3 c; void main() { v = position.xy; vec4 p = viewMatrix * vec4( iA.xyz, 1.0 ); float d = -p.z; p.xy += position.xy * iA.w * ( 1.0 + d * 0.010 ); p.z += 0.4; c = iB * exp( -d * 0.0045 ); gl_Position = projectionMatrix * p; }', fragmentShader: 'precision highp float; in vec2 v; in vec3 c; layout( location = 0 ) out vec4 o; void main() { float d = length( v ); if ( d > 1.0 ) discard; float f = pow( 1.0 - d, 3.0 ) * 0.55 + smoothstep( 0.22, 0.05, d ) * 1.6; o = vec4( c * f, 1.0 ); }' });
    this.m = new THREE.Mesh(q, m); this.m.frustumCulled = false; this.m.renderOrder = 58; scene.add(this.m); }
  begin() { this.n = 0; } add(x, y, z, s, r, g, b) { if (this.n >= this.max) return; const i = this.n++, A = this.A.array, B = this.B.array; A[i * 4] = x; A[i * 4 + 1] = y; A[i * 4 + 2] = z; A[i * 4 + 3] = s; B[i * 3] = r; B[i * 3 + 1] = g; B[i * 3 + 2] = b; }
  end() { this.q.instanceCount = this.n; this.m.visible = this.n > 0; if (this.n) this.A.needsUpdate = this.B.needsUpdate = true; }
}
