// Builds the flyover, the viaduct and all landmarks away from the page: the same builders as ever, with a stand-in scene and stand-in materials.
// What goes back is plain arrays (see structs.js). The worker lives only while the game starts.
const none = new Proxy(function () { }, { get: (t, k) => (k === Symbol.toPrimitive ? () => 0 : none), set: () => true, apply: () => none, construct: () => none }), canvas = () => ({ width: 1, height: 1, getContext: () => none });
self.document ??= { createElement: canvas, fonts: { add() { } } }; self.FontFace = class { load() { return Promise.resolve(this); } }; // signs are painted on the page, not here
import { MapData } from '../map/mapdata.js'; import { Graph } from '../map/graph.js'; import { setTier } from '../render/shade.js'; import { metroMats } from './lm_mat.js'; import { tileDepth } from './meshes.js'; import { buildFlyover } from './flyover.js'; import { buildViaduct } from './viaduct.js'; import { buildLandmarks, KEEP } from './landmarks.js';
const list = (o, a = new Set()) => { if (ArrayBuffer.isView(o)) a.add(o.buffer); else if (o && typeof o === 'object') for (const k in o) list(o[k], a); return a; };
/** An attribute as [array, numbers per vertex, normalized] or [array, numbers per vertex, normalized, stride, offset]. */
const attr = (a) => a.data ? [a.data.array, a.itemSize, a.normalized, a.data.stride, a.offset] : [a.array, a.itemSize, a.normalized];
onmessage = ({ data: { bytes, Q, names } }) => {
  try {
    const t = performance.now(), map = new MapData(new Uint8Array(bytes)), graph = new Graph(map), out = { walls: [], circles: [], lamps: [], surfaces: [] }, L = []; setTier(Q); map.grids = new Map(); let id = 1;
    const S = {}, name = new Map([[tileDepth, 'tile']]); for (const k of ['ground', 'wall', 'mark', 'prop', 'propI', 'sign', 'leaf', 'leafD', 'grille', 'cloth']) name.set(S[k] = { id: id++, name: k }, k); const B = metroMats(Q); for (const k in B) name.set(B[k], 'metro.' + k);
    const scene = { add(o) { o.parent = scene; L.push(o); }, remove(o) { const i = L.indexOf(o); if (i >= 0) L.splice(i, 1); o.parent = null; }, traverse(f) { for (const o of L.slice()) f(o); } };
    buildFlyover(map, scene, S, out, !!Q.low); buildViaduct(map, scene, S, out, names); const lm = buildLandmarks({ map, scene, S, out, Q, graph, names });
    const meshes = L.map(m => { const g = m.geometry, s = g.boundingSphere, A = {}, u = m.userData; for (const k in g.attributes) A[k] = attr(g.attributes[k]); return { mat: name.get(m.material) || m.material.name, name: m.name, A, I: g.index && g.index.array, S: s ? [s.center.x, s.center.y, s.center.z, s.radius] : null, tile: m.tR ? { R: m.tR, B: m.tB, from: m.from, far: m.far, pad: m.pad } : null, layers: m.layers.mask, order: m.renderOrder, visible: m.visible, casc: u.casc, depth: u.depth ? name.get(u.depth) || u.depth.name : null }; });
    for (const st of out.metro.stations) if (st.mesh) st.mesh = st.mesh.map(m => L.indexOf(m)); // places in the list
    for (const k in out) if (typeof out[k] === 'function') delete out[k]; // structs.js puts it back
    const r = { meshes, out, keep: KEEP.xzr, T: lm.T, ms: Math.round(performance.now() - t) }; postMessage(r, [...list(meshes), KEEP.xzr.buffer]);
  } catch (e) { postMessage({ err: e.stack || String(e) }); }
};
