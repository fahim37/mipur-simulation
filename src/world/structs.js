// The page's half of structs.worker.js: starts the worker, then turns its arrays into meshes.
import * as THREE from 'three'; import src from './structs.worker.js?worker'; import FILES from '../map/part_files.js'; import { parseDhk } from '../core/dhk.js'; import { TileMesh, tileDepth, shed } from './meshes.js'; import { metroMats } from './lm_mat.js'; import { stripMat } from './landmarks.js'; import { laneSignMat } from './lane_main.js'; import { crimeSignMat } from './crime_signs.js'; import { bishwaSignMat } from './bishwa_signs.js'; import { citySignMat } from './city_signs.js'; import { bldSignMat } from './bld_signs.js'; import { knownSignMat } from './m10_known.js'; import { benaSignMat } from './benarasi.js'; import { railMat } from './rail_mat.js'; import { parkStands } from './road_places.js'; import { placeTower } from './tower_model.js'; import { placeIconic } from './icon_model.js';
/** Call as early as possible. Resolves to what revive() needs. */
export async function startStructs(bytes, Q, names) { const edge = FILES ? await Promise.all((parseDhk(bytes).parts.edge || []).map(async (id) => [id, (await FILES[id]()).buffer])) : [];
  return new Promise((ok, no) => { const url = URL.createObjectURL(new Blob([src], { type: 'text/javascript' })), w = new Worker(url), c = bytes.slice().buffer, end = (f, v) => { w.terminate(); URL.revokeObjectURL(url); f(v); }; w.onmessage = ({ data }) => (data.err ? end(no, new Error('structures: ' + data.err)) : end(ok, data)); w.onerror = (e) => end(no, new Error('structures: ' + e.message)); w.postMessage({ bytes: c, Q: { ...Q }, names, edge }, [c, ...edge.map((e) => e[1])]); });
}
/** Makes meshes of what stage.js packed. */
export function makeMeshes(list, S, Q) {
  const B = metroMats(Q), own = { strip: stripMat, lanesign: laneSignMat, crimesign: crimeSignMat, bishwa: bishwaSignMat, city: citySignMat, bldsign: bldSignMat, rail: railMat, benasign: benaSignMat, knownsign: knownSignMat }, made = {}, mat = (n) => { const m = n.startsWith('metro.') ? B[n.slice(6)] : S[n] || (own[n] && (made[n] ??= own[n]())); if (!m) throw new Error('structures: no material ' + n); return m; };
  return list.map(d => {
    const g = new THREE.BufferGeometry(), own = new Map(); /* one array, one buffer */ for (const k in d.A) { const [a, n, norm, stride, off] = d.A[k]; g.setAttribute(k, stride ? new THREE.InterleavedBufferAttribute(own.get(a) || own.set(a, new THREE.InterleavedBuffer(a, stride)).get(a), n, off, norm) : new THREE.BufferAttribute(a, n, norm)); } if (d.I) g.setIndex(new THREE.BufferAttribute(d.I, 1)); if (d.S) g.boundingSphere = new THREE.Sphere(new THREE.Vector3(d.S[0], d.S[1], d.S[2]), d.S[3]);
    const m = d.tile ? new TileMesh(g, mat(d.mat), { ...d.tile, I: d.I }) : new THREE.Mesh(g, mat(d.mat)); if (d.tile) { m.far = d.tile.far; m.pad = d.tile.pad; } m.name = d.name; m.matrixAutoUpdate = false; m.layers.mask = d.layers; m.renderOrder = d.order; m.visible = d.visible; if (d.casc !== undefined) m.userData.casc = d.casc; if (d.depth) m.userData.depth = d.depth === 'tile' ? tileDepth : S[d.depth]; shed(g); return m;
  });
}
/** Puts the meshes into the scene and everything else (walls, lamps, stations, ...) into `out`. */
export function revive(r, { scene, S, Q, out }) {
  const L = makeMeshes(r.meshes, S, Q); for (const m of L) scene.add(m);
  Object.assign(out, r.out); out.park = parkStands; placeTower(scene, Q, out); placeIconic(scene, S, Q, out); for (const st of out.metro.stations) if (st.mesh) st.mesh = st.mesh.map(i => L[i]); return L;
}
