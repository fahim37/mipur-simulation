// Shaders take the graphics driver a second or more. The ones every start needs are ordered at once, with tiny stand-in meshes, and are ready by the time the city is.
import * as THREE from 'three'; import { TileMesh, tileDepth } from '../world/meshes.js'; import { CAST } from './shadows.js'; import { U } from './shade.js';
export function warmScene(S, B) {
  const s = new THREE.Scene(), g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(9), 3)); g.setIndex(new THREE.BufferAttribute(new Uint16Array(3), 1)); const d = { R: new Uint32Array(6), B: new Float32Array(6), I: g.index.array };
  const add = (m, depth, tiled = true) => { const q = tiled ? new TileMesh(g, m, d) : new THREE.Mesh(g, m); if (depth) { q.layers.enable(CAST); q.userData.depth = depth; } s.add(q); };
  for (const k of ['ground', 'wall', 'prop']) add(S[k], tileDepth); add(S.leaf, S.leafD); for (const k of ['mark', 'sign', 'grille', 'cloth', 'wire']) add(S[k]); add(B.still); add(B.glass); add(B.screen, null, false); return s;
}
/** Rain, lamps at night, notes, weapons, tracers, marks on the ground: hidden at the start, but the first picture with one of them would wait for the graphics card. So each of their materials is drawn once, empty, while the game loads. */
export function drawHidden({ scene, camera, rings, shadows, pipe, lights: L }, fwd) {
  const on = new Set(), back = [], set = (o, k, v) => { back.push(o, k, o[k]); o[k] = v; }, key = (o) => o.material.id + (o.isInstancedMesh ? 'i' : '') + (o.layers.mask & 6 ? ':' + (o.userData.depth?.id || '') : ''); /* a shadow twin counts as a material of its own; vehicles and people too: only the nearest few are ever drawn in full, so the glass of a type may appear for the first time in the middle of a street */
  scene.traverse(o => { if (!o.isMesh || o.tR || on.has(key(o))) return; on.add(key(o)); for (let p = o; p && p !== scene; p = p.parent) if (!p.visible) set(p, 'visible', true); set(o, 'frustumCulled', false); if (o.isInstancedMesh && !o.count) set(o, 'count', 1); const g = o.geometry; if (g.isInstancedBufferGeometry && !g.instanceCount) set(g, 'instanceCount', 1); });
  scene.updateMatrixWorld(); rings.begin(); shadows.update(scene, camera.position, fwd, true); pipe.render(scene, camera); rings.end(); for (let i = back.length - 3; i >= 0; i -= 3) back[i][back[i + 1]] = back[i + 2];
  const n = U.uNight.value, w = U.uLMR.value.w; U.uNight.value = 1; L.begin(camera.position.x, camera.position.z); L.add(camera.position.x, camera.position.z, 1, 0, 0, 0); L.end(); U.uNight.value = n; U.uLMR.value.w = w; return on.size;
}
