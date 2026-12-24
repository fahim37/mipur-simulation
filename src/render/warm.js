// Shaders take the graphics driver a second or more. The ones every start needs are ordered at once, with tiny stand-in meshes, and are ready by the time the city is.
import * as THREE from 'three'; import { TileMesh, tileDepth } from '../world/meshes.js'; import { CAST } from './shadows.js';
export function warmScene(S, B) {
  const s = new THREE.Scene(), g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(9), 3)); g.setIndex(new THREE.BufferAttribute(new Uint16Array(3), 1)); const d = { R: new Uint32Array(6), B: new Float32Array(6), I: g.index.array };
  const add = (m, depth, tiled = true) => { const q = tiled ? new TileMesh(g, m, d) : new THREE.Mesh(g, m); if (depth) { q.layers.enable(CAST); q.userData.depth = depth; } s.add(q); };
  for (const k of ['ground', 'wall', 'prop']) add(S[k], tileDepth); add(S.leaf, S.leafD); for (const k of ['mark', 'sign', 'grille', 'cloth', 'wire']) add(S[k]); add(B.still); add(B.glass); add(B.screen, null, false); return s;
}
