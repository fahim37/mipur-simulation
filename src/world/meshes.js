// Raw arrays from Geo -> three.js geometry.
import * as THREE from 'three';
import { depthMat } from '../render/shade.js'; import { tile, packLeaf } from './grid.js'; import { OCC } from '../render/occlude.js';
/** Shadow material for tiled meshes (its own material, so three.js never has to swap programs between tiled and plain casters). */
export const tileDepth = depthMat({ name: 'tile', side: THREE.FrontSide });
/** Metres at which parts of class 0 to 3 (see tile() in grid.js) are left out: about one pixel wide there. LOD.p is where the player's camera last was. */
export const LOD = { d: [57, 117, 234, 650], cut: [1, 2, 3], p: [0, 0, 0], k: 1 }; const _pl = new Float64Array(24), _at = new Int32Array(24);
/** What the player's picture can show of the nearest shadow map: a thing whose shadow, drawn out along the sunlight down to the ground, stays outside the picture is left out of the map.
 *  Only right for a map drawn in the very frame it is looked at (Shadows.update). p: five planes of the picture (a, b, c, d, metres the light moves towards it per metre down). */
export const SEEN = { on: false, p: new Float64Array(25), low: -4, pad: 0.6,
  aim(cam, f) { this.on = false; if (!cam?.isPerspectiveCamera || f.y > -0.08) return; const a = cam.projectionMatrix.elements, b = cam.matrixWorldInverse.elements, P = this.p; for (let i = 0; i < 5; i++) { const r = i >> 1, s = i & 1 ? -1 : 1, o = i * 5; for (let j = 0; j < 4; j++) { let w = 0, v = 0; for (let k = 0; k < 4; k++) { w += a[k * 4 + 3] * b[j * 4 + k]; v += a[k * 4 + r] * b[j * 4 + k]; } P[o + j] = w + s * v; } const l = 1 / Math.hypot(P[o], P[o + 1], P[o + 2]); for (let j = 0; j < 4; j++) P[o + j] *= l; P[o + 4] = Math.max(0, (P[o] * f.x + P[o + 1] * f.y + P[o + 2] * f.z) / -f.y); } this.on = true; },
  box(x0, y0, z0, x1, y1, z1) { const P = this.p, h = Math.max(0, y1 - this.low); for (let o = 0; o < 25; o += 5) if (P[o] * (P[o] > 0 ? x1 : x0) + P[o + 1] * (P[o + 1] > 0 ? y1 : y0) + P[o + 2] * (P[o + 2] > 0 ? z1 : z0) + P[o + 3] + P[o + 4] * h + this.pad < 0) return false; return true; } };
/** One mesh made of many tiles: a single multi-draw call that takes only the tiles the current camera sees. Set up by tile() in grid.js. */
export class TileMesh extends THREE.Mesh {
  constructor(g, m, d) { super(g, m); const n = d.R.length / 6; this.from = d.from || 0; this.far = 1e9; this.isBatchedMesh = true; this.done = null; this.pad = 0.05; { const b = this.box = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9]; for (let i = 0; i < d.B.length; i++) { const e = i % 6; if (e < 3 ? d.B[i] < b[e] : d.B[i] > b[e]) b[e] = d.B[i]; } } this._colorsTexture = null; this._matricesTexture = null; this._indirectTexture = null; this._multiDrawStarts = new Int32Array(n); this._multiDrawCounts = new Int32Array(n); this._multiDrawCount = 0; this.tR = d.R; this.tB = d.B; this.bytes = d.I.BYTES_PER_ELEMENT; }
  onBeforeRender(R, scene, cam) { if (this.done !== cam) { aim(cam); this.pick(cam, false); } }
  /** Lists the tiles the camera given to aim() sees (occ: also leave out what houses hide); true when there is anything to draw. */
  pick(cam, occ) {
    const w = this.matrixWorld.elements, px = w[12], py = w[13], pz = w[14], B = this.tB, T = this.tR, S = this._multiDrawStarts, C = this._multiDrawCounts, pl = _pl, W = _wp, sun = cam.isOrthographicCamera, D = LOD.d, p = LOD.p, far = this.far, lk = 1 / LOD.k, g = this.pad, A = this.box, Q = OCC.b; const see = sun && SEEN.on; let c = 0, end = -1, lo = 0; this._multiDrawCount = 0;
    if (sun) { const r = cam.right; lo = r > 40 ? r > 100 ? 3 : LOD.cut[1] : LOD.cut[0]; }
    let np = 0; for (let j = 0; j < 24; j += 4) { const a = W[j], b = W[j + 1], e = W[j + 2], q = W[j + 3] + a * px + b * py + e * pz; if (a * A[a > 0 ? 3 : 0] + b * A[b > 0 ? 4 : 1] + e * A[e > 0 ? 5 : 2] + q < 0) return false; if (a * A[a > 0 ? 0 : 3] + b * A[b > 0 ? 1 : 4] + e * A[e > 0 ? 2 : 5] + q < 0) { pl[np] = a; pl[np + 1] = b; pl[np + 2] = e; pl[np + 3] = q; _at[np] = a > 0 ? 3 : 0; _at[np + 1] = b > 0 ? 4 : 1; _at[np + 2] = e > 0 ? 5 : 2; np += 4; } } // the whole mesh out of the picture; its tiles are asked only about the edges that cut through it
    if (occ) { Q[0] = A[0] + px - g; Q[1] = A[1] + py; Q[2] = A[2] + pz - g; Q[3] = A[3] + px + g; Q[4] = A[4] + py + g; Q[5] = A[5] + pz + g; if (OCC.hides()) return false; }
    const cx = p[0] - px, cy = p[1] - py, cz = p[2] - pz; for (let i = sun ? this.from : 0, k = i * 6; k < B.length; k += 6, i++) {
      if (np) { let out = false; for (let j = 0; j < np; j += 4) if (pl[j] * B[k + _at[j]] + pl[j + 1] * B[k + _at[j + 1]] + pl[j + 2] * B[k + _at[j + 2]] + pl[j + 3] < 0) { out = true; break; } if (out) continue; }
      const dx = Math.max(B[k] - cx, 0, cx - B[k + 3]), dy = Math.max(B[k + 1] - cy, 0, cy - B[k + 4]), dz = Math.max(B[k + 2] - cz, 0, cz - B[k + 5]), d = Math.sqrt(dx * dx + dy * dy + dz * dz) * lk, l = Math.max(lo, d < D[0] ? 0 : d < D[1] ? 1 : d < D[2] ? 2 : d < D[3] ? 3 : 4), m = T[k + 5 - l], s = T[k]; if (!m || d > far || see && !SEEN.box(B[k] + px, B[k + 1] + py, B[k + 2] + pz, B[k + 3] + px, B[k + 4] + py, B[k + 5] + pz)) continue;
      if (occ) { Q[0] = B[k] + px - g; Q[1] = B[k + 1] + py; Q[2] = B[k + 2] + pz - g; Q[3] = B[k + 3] + px + g; Q[4] = B[k + 4] + py + g; Q[5] = B[k + 5] + pz + g; if (OCC.hides()) continue; }
      if (s === end) C[c - 1] += m; else { S[c] = s * this.bytes; C[c++] = m; } end = m === T[k + 5] ? s + m : -1;
    } this._multiDrawCount = c; return c > 0;
  }
}
const M = new Float64Array(16), _wp = new Float64Array(24), _key = new Float64Array(12);
/** Sets the camera for pick(): the six planes of its picture in world space. Does nothing when it is the same as before. */
export function aim(cam) {
  const a = cam.projectionMatrix.elements, b = cam.matrixWorldInverse.elements, K = _key; if (K[0] === a[0] && K[1] === a[5] && K[2] === a[10] && K[3] === a[14] && K[4] === b[0] && K[5] === b[1] && K[6] === b[2] && K[7] === b[12] && K[8] === b[13] && K[9] === b[14] && K[10] === b[8] && K[11] === b[5]) return; K[0] = a[0]; K[1] = a[5]; K[2] = a[10]; K[3] = a[14]; K[4] = b[0]; K[5] = b[1]; K[6] = b[2]; K[7] = b[12]; K[8] = b[13]; K[9] = b[14]; K[10] = b[8]; K[11] = b[5];
  if (!cam.isOrthographicCamera) { const e = cam.matrixWorld.elements, p = LOD.p; p[0] = e[12]; p[1] = e[13]; p[2] = e[14]; }
  for (let i = 0; i < 4; i++) { const x = b[i * 4], y = b[i * 4 + 1], z = b[i * 4 + 2], q = b[i * 4 + 3]; for (let j = 0; j < 4; j++) M[i * 4 + j] = a[j] * x + a[4 + j] * y + a[8 + j] * z + a[12 + j] * q; } for (let i = 0; i < 6; i++) { const r = i >> 1, s = i & 1 ? -1 : 1; for (let j = 0; j < 4; j++) _wp[i * 4 + j] = M[j * 4 + 3] + s * M[j * 4 + r]; }
}
const _off = []; /* meshes with nothing to show this frame */
/** Before the player's picture is drawn: every tiled mesh picks its tiles once, and those left with none are taken out so that they cost nothing. unview() afterwards. */
export function view(groups, cam) { _off.length = 0; aim(cam); for (const G of groups) { const L = G.children; for (let i = 0; i < L.length; i++) { const m = L[i]; if (!m.tR || !m.visible || !(m.layers.mask & 1)) continue; if (m.pick(cam, OCC.ok)) { m.done = cam; } else { m.layers.mask &= ~1; _off.push(m); } } } }
export function unview(groups) { for (let i = 0; i < _off.length; i++) _off[i].layers.mask |= 1; _off.length = 0; for (const G of groups) { const L = G.children; for (let i = 0; i < L.length; i++) if (L[i].done) L[i].done = null; } }
/** Joins the plain static meshes already in the scene that use one of the given materials into one tiled mesh per material: the whole city's bridges,
 *  stations and viaduct in a handful of calls. mats: Map(material -> { kind: 'uber' | 'leaf' | 'atlas', lod, depth, far }). */
export function tileScene(scene, mats, size = 32) {
  const L = new Map(); let n = 0; scene.traverse(o => { if (!o.isMesh || o.isInstancedMesh || o.isBatchedMesh || !mats.has(o.material) || !o.geometry.index || o.parent !== scene || !o.visible) return; const k = o.material.id + ':' + o.layers.mask + ':' + o.userData.casc + ':' + o.renderOrder; (L.get(k) || L.set(k, []).get(k)).push(o); });
  for (const A of L.values()) { const o0 = A[0], m = mats.get(o0.material), cat = (f) => { const a = A.map(o => f(o.geometry.attributes, o.geometry)); if (!a[0]) return undefined; const q = new a[0].constructor(a.reduce((s, v) => s + v.length, 0)); let k = 0; for (const v of a) { q.set(v, k); k += v.length; } return q; };
    const d = { P: cat(g => g.position.array), N: cat(g => (g.normal.data || g.normal).array), T: cat(g => g.uv.array), C: cat(g => g.aCol.array), X: cat(g => g.aMat?.array), S: cat((g, G) => G.userData.S) }; d.I = new Uint32Array(A.reduce((s, o) => s + o.geometry.index.count, 0)); let b = 0, k = 0; const J = []; /* stalls.js: their vertices move up behind those of the meshes before */ for (const o of A) { for (const [id, v0, v1] of o.userData.loose || []) J.push([id, v0 + b, v1 + b]); const I = o.geometry.index.array; for (let i = 0; i < I.length; i++) d.I[k++] = I[i] + b; b += o.geometry.attributes.position.count; }
    tile(d, { size, lod: !!m.lod, thin: !!m.thin }); const g = toGeometry(d, m.kind, true); g.setIndex(new THREE.BufferAttribute(d.I, 1)); g.computeBoundingSphere(); const q = new TileMesh(shed(g), o0.material, d); q.name = 'structures'; q.matrixAutoUpdate = false; q.layers.mask = o0.layers.mask; q.renderOrder = o0.renderOrder; Object.assign(q.userData, o0.userData); delete q.userData.loose; if (J.length) q.userData.loose = J; if (m.depth) q.userData.depth ??= m.depth; if (m.far) q.far = m.far; if (m.kind === 'leaf') q.pad = 0.12; for (const o of A) { scene.remove(o); o.geometry.dispose(); } scene.add(q); n++; }
  return n;
}
/** Gives the memory of an array back at once. Otherwise it waits for the browser's next big clean-up, and after a jump over the map some hundred MB of such arrays wait: too much for a phone. */
export const spent = (a) => { const b = a?.buffer; if (b?.transfer && b.byteLength && a.byteLength === b.byteLength) b.transfer(0); };
const _drop = function () { const a = this.array; this.array = _none.get(this.array.constructor) || _none.set(this.array.constructor, new this.array.constructor(0)).get(this.array.constructor); spent(a); }, _none = new Map();
/** Nobody reads these arrays again: once they are on the graphics card the copy in memory goes. */
export function shed(g) { for (const n in g.attributes) { const a = g.attributes[n]; (a.data || a).onUpload(_drop); } g.index?.onUpload(_dropI); return g; }
/** The index buffer three.js has just made: game/stalls.js takes single things out of it. GLOF.gl is set when the picture is set up. */
export const GLOF = { gl: null }; const _dropI = function () { this.glb = GLOF.gl?.getParameter(34965 /* what is bound as index buffer */); _drop.call(this); };
export function toGeometry(d, kind = 'uber', bare = false) {
  const g = new THREE.BufferGeometry(), n = d.P.length / 3, leaf = kind === 'leaf'; if (leaf) { packLeaf(d, bare); if (!bare) g.userData.S = d.S; /* exact, for tileScene */ }
  g.setAttribute('position', new THREE.BufferAttribute(d.P, 3));
  const N = new THREE.InterleavedBuffer(d.N, 4);
  g.setAttribute('normal', new THREE.InterleavedBufferAttribute(N, 3, 0, true));
  g.setAttribute('uv', new THREE.BufferAttribute(d.T, 2, d.T.BYTES_PER_ELEMENT === 2));
  if (kind === 'uber') {
    g.setAttribute('aCol', new THREE.BufferAttribute(d.C, 4, true));
    g.setAttribute('aMat', new THREE.BufferAttribute(d.X, 4, false));
  } else g.setAttribute('aCol', new THREE.BufferAttribute(d.C, 4, true));
  if (leaf) g.setAttribute('aSway', new THREE.InterleavedBufferAttribute(N, 4, 0, true)); // the same numbers, once on the card: the shader takes the fourth
  if (bare) return g;
  g.setIndex(new THREE.BufferAttribute(n > 65535 ? d.I : Uint16Array.from(d.I), 1));
  g.computeBoundingSphere(); g.computeBoundingBox();
  return g;
}
