// Where the crime places stand: found from the map (kerb of the nearest main road), so the builder in the worker and the game on the page agree. No three.js here.
import { inField } from './field_data.js'; import { inDepot, toWorld } from './depot_data.js';
/** [x, z of the open plot, what it is, metres from the kerb to the front (null: as deep as the plot asks), half width, depth] */
export const PLOT = { bank: [-190, -600, 'bank', 9.5, 8, 17], gun1: [-334, -1231, 'gun', null, 3.5, 6.2], gun2: [-1376, 819, 'gun', null, 3.5, 6.2], garage: [721, -1634, 'garage', 10.5, 8, 12], den: [100, -2520, 'den', 6, 12, 32], gold: [-288, 33, 'shop', null, 3, 5], sweet: [367, 869, 'shop', null, 3, 5], phone: [721.8, 1784.4, 'shop', null, 3, 5], pharm: [640, 131, 'shop', null, 3, 5] };
/** What the player can reach: one word here takes the story or the money van out of the game. */
export const OPEN = { story: true, van: true };
let was = null, wasMap = null;
/** name -> { x, z, yaw, s, c } of the middle of the front: local +z looks at the road, -z goes in. k: the kerb straight before it. */
export function crimeSpots(map, graph) {
  if (was && wasMap === map) return was; const A = map.A, O = {}, R = {}; for (const n in PLOT) { const [px, pz, kind, front, hw, dep] = PLOT[n], k = graph.nearest(px, pz, 60, (e) => A.eF[e] & 16 && !(A.eF[e] & 6) && A.eK[e] < 7); if (!k) continue; graph.pos(k.e * 2, k.s, 0, O); const w = graph.width(k.e) / 2, sd = (px - O.x) * -O.dz + (pz - O.z) * O.dx < 0 ? -1 : 1, nx = -O.dz * sd, nz = O.dx * sd, d = (px - O.x) * nx + (pz - O.z) * nz - w, f = front ?? Math.max(4.4, d - dep / 2), yaw = Math.atan2(-nx, -nz), q = { n, kind, hw, dep, f, x: O.x + nx * (w + f), z: O.z + nz * (w + f), yaw, s: Math.sin(yaw), c: Math.cos(yaw), k: { x: O.x + nx * (w + 1.2), z: O.z + nz * (w + 1.2), rx: O.x + nx * (w - 1.5), rz: O.z + nz * (w - 1.5), yaw: Math.atan2(-O.dx, -O.dz) } }; R[n] = q; }
  wasMap = map; return (was = R);
}
/** Local metres of a place to the world. */
export const at = (q, x, z, o = {}) => { o.x = q.x + x * q.c + z * q.s; o.z = q.z - x * q.s + z * q.c; return o; };
/** World to local metres. */
export const into = (q, X, Z, o = {}) => { const dx = X - q.x, dz = Z - q.z; o.x = dx * q.c - dz * q.s; o.z = dx * q.s + dz * q.c; return o; };
/** The bank's rooms in local metres: doors, counter line, vault. */
export const BANK = { hall: 3.9, door: 1.3, line: -5.6, wall: -9.5, gate: [3.6, 5.1], vault: [-4.6, -2.6], back: [5.1, 6.5], roomX: 1.5, corrX: 4.6 };
/** Trees and walls of the other builders stay off the plots; poles only off the way in. */
const CLEAR = { bank: 21, gun: 10, garage: 21, den: 27, shop: 9.5 }; export const inPlot = (x, z) => { if (inField(x, z) || inDepot(x, z)) return true; for (const n in PLOT) { const p = PLOT[n], r = CLEAR[p[2]]; if ((p[0] - x) ** 2 + (p[1] - z) ** 2 < r * r) return true; } return false; };
const MOUTH = [[-174.8, -603.9, 4.5], [717.9, -1650.8, 8.5], [-327.3, -1232.7, 3.6], [-1377.3, 811.8, 3.6], [-284.4, 41.3, 3.4], [358.8, 872.3, 3.4], [713.7, 1787.5, 3.4], [644.7, 123.6, 3.4], [100.3, -2499.5, 5], [751.4, -1660, 7], [759.5, -1661.5, 7], [767.5, -1663, 7] /* the bus station */, [931, -1753, 4.5] /* inside of a bend, cars got wedged there */, [4247, -1111, 11] /* mouth of the hospital gate on Airport Road */, [3998, -1062, 23], [4036, -1058, 27], [4074, -1058, 28], [4108, -1058, 17], [4062, -1096, 11] /* forecourt of the hotel there */, [2761, 7510.5, 5.2] /* gate of the hospital at Shahbag */]; export const inMouth = (x, z) => { for (const [a, b, r] of MOUTH) if ((a - x) ** 2 + (b - z) ** 2 < r * r) return true; return false; };
/** The same plots as small rounds, [x, z, r], for builders that keep a list of used ground. */
export const plotRounds = () => { const o = []; for (const n in PLOT) { const p = PLOT[n], r = CLEAR[p[2]]; for (let x = -r; x <= r; x += 4.5) for (let z = -r; z <= r; z += 4.5) if (x * x + z * z < r * r) o.push([p[0] + x, p[1] + z, 3.2]); } for (let x = -15; x <= 15; x += 5) for (let z = 1; z <= 35; z += 5) { const q = toWorld(x, z); o.push([q.x, q.z, 3.6]); } return o; };
