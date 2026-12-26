// Builds the flyover, the viaduct and all landmarks away from the page: the same builders as ever, with a stand-in scene and stand-in materials (stage.js).
// What goes back is plain arrays (see structs.js). The worker lives only while the game starts. With the map in parts the joined regions are not built here but in region.worker.js.
import './stage_dom.js'; import { parseDhk } from '../core/dhk.js'; import { MapData } from '../map/mapdata.js'; import { setOver, partOver } from './over.js'; import { Graph } from '../map/graph.js'; import { setTier } from '../render/shade.js'; import { stage, list } from './stage.js'; import { sealOut } from './stalls.js'; import { buildFlyover } from './flyover.js'; import { buildRegion } from './region.js'; import { buildViaduct } from './viaduct.js'; import { buildLandmarks, KEEP } from './landmarks.js';
/** edge: [number, bytes] of the parts along the border of the first map: its landmarks ask what stands on the other side. */
onmessage = ({ data: { bytes, Q, names, edge = [], bare } }) => {
  try {
    const t = performance.now(), map = new MapData(new Uint8Array(bytes)), graph = (edge.forEach(([id, b]) => { const D = parseDhk(new Uint8Array(b)).A; map.rooms.put(id, D); partOver(map, id, D); }), new Graph(map)), out = { walls: [], circles: [], lamps: [], surfaces: [] }; setTier(Q); setOver(map); map.grids = new Map(); const { L, S, scene, pack } = stage(Q);
    buildFlyover(map, scene, S, out, !!Q.low); if (!map.rooms && !bare /* only for tools/test-parts.mjs */) buildRegion(map, scene, S, out, !!Q.low, names); buildViaduct(map, scene, S, out, names); const lm = buildLandmarks({ map, scene, S, out, Q, graph, names }), meshes = (sealOut(out, L), pack());
    for (const st of out.metro.stations) if (st.mesh) st.mesh = st.mesh.map(m => L.indexOf(m)); // places in the list
    for (const k in out) if (typeof out[k] === 'function') delete out[k]; // structs.js puts it back
    const r = { meshes, out, keep: KEEP.xzr, T: lm.T, ms: Math.round(performance.now() - t) }; postMessage(r, [...list(meshes), KEEP.xzr.buffer]);
  } catch (e) { postMessage({ err: e.stack || String(e) }); }
};
