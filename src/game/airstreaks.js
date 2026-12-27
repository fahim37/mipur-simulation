// Speed one can see: thin streaks of air that rush past an aircraft, longer and brighter the faster it goes. They hang still in the world and the craft flies through them, so nothing has to be moved: one draw, all of it on the graphics card. The middle of the picture stays clear.
import * as THREE from 'three'; import { U, GLSL_LIGHT, outGLSL } from '../render/shade.js';
const cl = (x, a, b) => (x < a ? a : x > b ? b : x);
export class AirStreaks {
  constructor(g) {
    const n = g.Q.low ? 110 : 220, q = new THREE.InstancedBufferGeometry(), s = new Float32Array(n * 4); for (let i = 0; i < s.length; i++) s[i] = Math.random(); q.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, 0, 0, 1, 0, 0, 1, 1, 0, -1, 1, 0]), 3)); q.setIndex([0, 1, 2, 0, 2, 3]); q.setAttribute('iS', new THREE.InstancedBufferAttribute(s, 4)); q.instanceCount = n;
    this.u = { uV: { value: new THREE.Vector3(0, 0, -1) }, uK: { value: 0 }, uL: { value: 1 } };
    const m = new THREE.ShaderMaterial({ name: 'airstreaks', glslVersion: THREE.GLSL3, toneMapped: false, transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { ...this.u },
      vertexShader: 'in vec4 iS; out float a; out vec2 v; uniform vec3 uV; uniform float uK, uL; void main() { vec3 b = vec3( 60.0, 44.0, 60.0 ), p = mod( iS.xyz * b - cameraPosition, b ) - b * 0.5; /* from the eye */ float along = dot( p, uV ), off = length( p - uV * along ), e = 1.0 - smoothstep( 20.0, 29.0, max( abs( p.x ), max( abs( p.y ) * 1.36, abs( p.z ) ) ) ); a = uK * e * smoothstep( 4.5, 10.0, off ) * ( 0.45 + 0.55 * iS.w ); v = vec2( position.x, position.y ); p += uV * ( position.y - 0.5 ) * uL * ( 0.6 + 0.8 * iS.w ); vec3 sd = cross( uV, p ); p += sd / max( length( sd ), 1e-3 ) * position.x * 0.034; gl_Position = projectionMatrix * viewMatrix * vec4( p + cameraPosition, 1.0 ); }',
      fragmentShader: `precision highp float; precision highp int; layout( location = 0 ) out vec4 o;\n${GLSL_LIGHT()}\n${outGLSL()}\nin float a; in vec2 v; void main() { float k = a * ( 1.0 - v.x * v.x ) * smoothstep( 0.0, 0.35, v.y ) * smoothstep( 1.0, 0.65, v.y ); if ( k < 0.004 ) discard; o = vec4( OUT( uAmbSky * 1.3 + uSunCol * 0.35 + vec3( 0.03 ) ), k ); }` }); for (const k in U) m.uniforms[k] = U[k];
    this.o = new THREE.Mesh(q, m); this.o.name = 'airstreaks'; this.o.frustumCulled = false; this.o.visible = false; this.o.renderOrder = 65; g.scene.add(this.o); this.k = 0;
  }
  /** b: the plane or jet he flies, or null. */
  step(dt, b) {
    let want = 0; if (b && b.air && b.kind !== 'heli') { const v = Math.hypot(b.vx, b.vy, b.vz), f = v / (b.K.top || 40); if (v > 5) { this.u.uV.value.set(b.vx / v, b.vy / v, b.vz / v); this.u.uL.value = cl(v * 0.055, 1, 8); want = cl((f - 0.42) / 0.6, 0, 1) * 0.55 + (b.ab || 0) * 0.23; } }
    this.k += (want - this.k) * (1 - Math.exp(-dt * 3)); this.u.uK.value = this.k; this.o.visible = this.k > 0.01;
  }
}
