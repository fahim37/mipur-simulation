// Builds decks, railway, landmarks and road furniture (region.js) for ONE part of the map at a time. In: { h, A, Q, names } once: the roads of the map; then { id, bytes }: the part. Out: { id, meshes, out, keep, ms }.
import './stage_dom.js'; import { parseDhk } from '../core/dhk.js'; import { MapData } from '../map/mapdata.js'; import { setOver } from './over.js'; import { partAt, onBase, LINES } from '../map/parts.js'; import { setTier } from '../render/shade.js'; import { tileDepth, tileScene } from './meshes.js'; import { stage, list } from './stage.js'; import { sealOut } from './stalls.js'; import { Cells } from './cells.js'; import { buildRegion } from './region.js'; import { RAIL } from './rail_bed.js'; import { keepOf } from './keep.js'; import { groundOf } from './kerb.js';
let map, Q, names;
onmessage = ({ data: d }) => {
  if (d.h) { ({ Q, names } = d); setTier(Q); map = new MapData({ ...d.h, A: d.A }); return; }
  try {
    const t = performance.now(), I = map.h.parts, D = parseDhk(new Uint8Array(d.bytes)).A, out = { walls: [], circles: [], lamps: [], surfaces: [] }, { L, S, scene, pack } = stage(Q), f = Q.low ? 0.5 : 1; for (const k of LINES) map.A[k] = D[k]; map.mine = d.id < 0 /* all at once, only for tools/test-parts.mjs */ ? null : (x, z) => partAt(I, x, z) === d.id; map.base = d.id < 0 && !d.own ? null : (x, z) => onBase(d.own || I, x, z);
    map.ground = d.id < 0 ? new MapData(parseDhk(new Uint8Array(d.bytes))) : groundOf(D, I.list[d.id]); setOver(map); Cells.trees = out.loose = []; buildRegion(map, scene, S, out, !!Q.low, names); map.ground = null; if (D.dI.length) out.surfaces.push({ V: D.dV.slice(), I: D.dI.slice(), kind: 1 }); const keep = keepOf(out);
    tileScene(scene, new Map([[S.prop, { kind: 'uber', lod: true, thin: true, depth: tileDepth }], [S.sign, { kind: 'atlas', far: 900 * f }], [S.grille, { kind: 'atlas', far: 350 * f }], [S.cloth, { kind: 'atlas', far: 350 * f }], [S.leaf, { kind: 'leaf', thin: true, far: 1200 * f }], [RAIL, { kind: 'atlas', far: 1300 * f }]]));
    sealOut(out, L); const meshes = pack(); postMessage({ id: d.id, meshes, out, keep, ms: Math.round(performance.now() - t) }, [...list([meshes, out.surfaces]), keep.buffer]);
  } catch (e) { map.ground = null; postMessage({ id: d.id, err: e.stack || String(e) }); }
};
