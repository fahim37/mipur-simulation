import * as THREE from 'three';
const tri = new THREE.BufferGeometry();
tri.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3));
const cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
/** Fullscreen shader pass. vUv has origin bottom-left. */
export class Pass {
  constructor(frag, uniforms = {}, extra = {}) {
    this.m = new THREE.ShaderMaterial({ uniforms, depthTest: false, depthWrite: false, toneMapped: false, ...extra, glslVersion: THREE.GLSL3,
      vertexShader: 'out vec2 vUv; void main(){ vUv = position.xy * 0.5 + 0.5; gl_Position = vec4( position.xy, 0.0, 1.0 ); }',
      fragmentShader: 'precision highp float; precision highp int; precision highp sampler2D; in vec2 vUv; layout(location=0) out vec4 o;\n' + frag });
    this.u = this.m.uniforms; this.mesh = new THREE.Mesh(tri, this.m); this.mesh.frustumCulled = false; this.scene = new THREE.Scene(); this.scene.add(this.mesh); this.scene.matrixWorldAutoUpdate = false;
  }
  render(r, target = null, layer = 0) { r.setRenderTarget(target, layer); r.render(this.scene, cam); }
}
