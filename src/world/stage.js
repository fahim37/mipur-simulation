// The stand-in scene for builders that run in a worker (structs.worker.js, region.worker.js): they put their meshes in it, pack() makes plain arrays of them for structs.js. Set the stand-ins for document and fonts BEFORE importing any builder: see stage_dom.js.
import { metroMats } from './lm_mat.js'; import { tileDepth } from './meshes.js';
/** An attribute as [array, numbers per vertex, normalized] or [array, numbers per vertex, normalized, stride, offset]. */
const attr = (a) => a.data ? [a.data.array, a.itemSize, a.normalized, a.data.stride, a.offset] : [a.array, a.itemSize, a.normalized];
export const list = (o, a = new Set()) => { if (ArrayBuffer.isView(o)) a.add(o.buffer); else if (o && typeof o === 'object') for (const k in o) list(o[k], a); return a; };
export function stage(Q) {
  const L = []; let id = 1; const S = {}, name = new Map([[tileDepth, 'tile']]); for (const k of ['ground', 'wall', 'mark', 'prop', 'propI', 'sign', 'leaf', 'leafD', 'grille', 'cloth']) name.set(S[k] = { id: id++, name: k }, k); const B = metroMats(Q); for (const k in B) name.set(B[k], 'metro.' + k);
  const scene = { add(o) { o.parent = scene; L.push(o); }, remove(o) { const i = L.indexOf(o); if (i >= 0) L.splice(i, 1); o.parent = null; }, traverse(f) { for (const o of L.slice()) f(o); } };
  const pack = () => L.map(m => { const g = m.geometry, s = g.boundingSphere, A = {}, u = m.userData; for (const k in g.attributes) A[k] = attr(g.attributes[k]); return { mat: name.get(m.material) || m.material.name, name: m.name, A, I: g.index && g.index.array, S: s ? [s.center.x, s.center.y, s.center.z, s.radius] : null, tile: m.tR ? { R: m.tR, B: m.tB, from: m.from, far: m.far, pad: m.pad } : null, layers: m.layers.mask, order: m.renderOrder, visible: m.visible, casc: u.casc, depth: u.depth ? name.get(u.depth) || u.depth.name : null }; });
  return { L, S, scene, pack };
}
