// Residential lanes of Mohammadpur and of Mohakhali south of the crossing: which houses get a small shop at the lane and which a garden wall. No three.js here: the page and the chunk workers (placeHomes) and the region worker (gul_homes.js) must come to the same answer from the corners of a house alone.
import { roadGap } from './kerb.js'; import { h32 } from './styles.js'; import { midOf } from './du_data.js';
export const HOMES = [[-900, 700, 4300, 5620], [3080, 3560, 3180, 3620]], inHomes = (x, z) => HOMES.some((b) => x > b[0] && x < b[1] && z > b[2] && z < b[3]);
/** Mosques and the like: nothing is built before them. */
const LEAVE = [[3358, 3472]];
/** The seed build.js gives a house (seedOf). */
const seed = (M, b) => { const o = M.bO[b] * 2; return h32((M.A.bXZ[o] * 7919 ^ M.A.bXZ[o + 1] * 104729) >>> 0); };
/** Metres to the nearest main road, at most 60: houses there keep the shops the map gives them. */
function mainGap(M, x, z) { const A = M.A, P = A.eXZ; let best = 60; for (const e of M.eBins.get(M.idx(Math.floor(x / 256), Math.floor(z / 256))) || []) { if (!(A.eF[e] & 16) || A.eF[e] & 2) continue; for (let i = M.eO[e]; i < M.eO[e + 1] - 1; i++) { const a = P[i * 2], c = P[i * 2 + 1], X = P[i * 2 + 2] - a, Z = P[i * 2 + 3] - c, t = Math.max(0, Math.min(1, ((x - a) * X + (z - c) * Z) / (X * X + Z * Z || 1))); best = Math.min(best, Math.hypot(a + X * t - x, c + Z * t - z) - A.eW[e] / 20); } } return best; }
/** House b of square cx, cz (G holds the houses, M the roads): null when it is not ours, else { x, z, shop, E } with E = walls that look at a lane [i, ax, az, bx, bz, l, nx, nz, metres to the kerb], the best one first. */
export function homeOf(M, G, b, cx, cz) {
  const [x, z] = midOf(G, b, cx, cz); if (!inHomes(x, z) || LEAVE.some((q) => Math.hypot(q[0] - x, q[1] - z) < 6) || mainGap(M, x, z) < 34) return null; const A = G.A, o = G.bO[b], n = A.bN[b], E = [], P = (i) => [A.bXZ[(o + i % n) * 2] / 32 + cx * 256, A.bXZ[(o + i % n) * 2 + 1] / 32 + cz * 256];
  for (let i = 0; i < n; i++) { const [ax, az] = P(i), [bx, bz] = P(i + 1), l = Math.hypot(bx - ax, bz - az); if (l < 3.5) continue; const nx = (bz - az) / l, nz = -(bx - ax) / l, X = (ax + bx) / 2, Z = (az + bz) / 2, g = roadGap(M, X, Z); if (g < 0.3 || g > 11 || roadGap(M, X + nx * 1.5, Z + nz * 1.5) > g - 0.5) continue; E.push([i, ax, az, bx, bz, l, nx, nz, g]); }
  if (!E.length) return null; E.sort((p, q) => q[5] - q[8] - p[5] + p[8] || p[0] - q[0]); const h = seed(G, b), c = (h >>> 11) % 100, shop = c < (E.length > 1 ? 46 : 20) ? h % 16 < 15 : h % 9 === 0; return { x, z, h, shop, plan: c < (E.length > 1 ? 46 : 20), E };
}
/** Called at the end of placeCampus() (du_data.js). */
export function placeHomes(M) {
  if (!M.A.bShop || !M.eBins) return; const dress = (s, n) => { for (const [x0, x1, z0, z1] of HOMES) for (let cx = Math.floor(x0 / 256); cx <= Math.floor(x1 / 256); cx++) for (let cz = Math.floor(z0 / 256); cz <= Math.floor(z1 / 256); cz++) { const k = M.idx(cx, cz), A = M.A; if (k < s || k >= s + n || A.bStart[k] === undefined) continue; for (let b = A.bStart[k]; b < A.bStart[k + 1]; b++) { const q = homeOf(M, M, b, cx, cz); if (!q) continue; A.bShop[b] = q.plan ? 3 : 0; const i = M.bO[b] + q.E[0][0]; if (A.bRole[i]) A.bRole[i] = q.shop ? 3 : 2; } } };
  const was = M.part; M.part = function (s, n) { was.call(M, s, n); dress(s, n); }; dress(0, M.slots);
}
