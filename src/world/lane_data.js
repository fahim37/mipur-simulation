// The lanes of Section 12 northwest of Kalshi More ("E-Block", notes in docs/streetview/06-eblock.md): which squares, where the fixed places are, boundary walls and residents' gates.
// No three.js here: the page (collisions, lettering) and the chunk workers (meshes) share it, so both always agree.
import { gridAt, kindGrid } from './grid.js'; import { roadGap } from './kerb.js'; import { h32 } from './styles.js'; import { polyline, at } from './build.js';
export const inE = (cx, cz) => cx >= 0 && cx <= 3 && cz >= -10 && cz <= -7;
/** More quarters with the same life in their lanes, world metres x0, x1, z0, z1; then what is left out of them because it has its own dressing. */
const MORE = [[95, 1010, -640, -55], [95, 1000, 60, 640], [-1000, -60, -640, -60], [-900, -60, 60, 640], /* Section 11 */ [-60, 95, -1600, -560], [95, 1050, -1600, -640], /* 7, Pallabi, Rupnagar side */ [-1500, -60, -2560, -640], /* 12 west */ [-60, 128, -2560, -1600], /* 1 and Ansar Camp */ [-1850, -1000, -640, 900], /* 13 */ [1000, 1560, -640, 640], /* Kazipara, Shewrapara, Pirerbag */ [-900, 1000, 640, 1900]], LESS = [[-60, 205, -268, -95]], hitSq = (b, cx, cz) => b[0] < (cx + 1) * 256 && b[1] > cx * 256 && b[2] < (cz + 1) * 256 && b[3] > cz * 256, has = (b, x, z) => x > b[0] && x < b[1] && z > b[2] && z < b[3];
/** Market streets: goods, carts and stalls all along the kerb. Section 11 east, East Kazipara, the bazaar of Section 6. */
const MARKETS = [[-60, 330, -1560, -1060], [860, 1000, 500, 700], [-680, -440, -540, -300]];
export const inMarket = (x, z) => MARKETS.some((b) => has(b, x, z));
export const inSq = (cx, cz) => inE(cx, cz) || MORE.some((b) => hitSq(b, cx, cz));
/** Every square with lanes of this kind. */
export const squares = () => { const o = []; for (let cx = -10; cx <= 12; cx++) for (let cz = -12; cz <= 8; cz++) if (inSq(cx, cz)) o.push([cx, cz]); return o; };
/** Inside the block itself (world metres): Kalshi Road and the DOHS link have their own dressing. */
export const inBlock = (x, z) => x > 128 && x < 852 && z > -2560 && z < -1600 || MORE.some((b) => has(b, x, z)) && !LESS.some((b) => has(b, x, z));
/** Job and shop spots of the game: nothing may stand here. */
const SPOTS = [[654.2, -1668, 4], [827.8, -1780.7, 4], [576.6, -1711, 3.2], [483.5, -1639.3, 4], [327.7, -1586.8, 4]];
/** The women's degree college. Walls [x0, z0, x1, z1, kind]: kind 0 brick, 1 plaster, 2 the painted front on College Road. The gate stands in the front wall, g = its middle, n = out to the road. */
export const COLLEGE = { n: [0.9875, -0.158], g: [402.0, -1804.2], half: 2.5, front: [[408.3, -1764.6], [400.2, -1815.2]], walls: [[351, -1754.8, 408.3, -1764.6, 0], [400.2, -1815.2, 323.5, -1803.6, 1], [323.5, -1803.6, 331.5, -1753.5, 0]] };
COLLEGE.yaw = Math.atan2(COLLEGE.n[0], COLLEGE.n[1]);
/** Kalshi Bazar: vans, umbrellas and stalls on both sides of the lane and on the open ground beside it. */
export const BAZAR = { x: 576, z: -1728, r: 62 };
export const inCollege = (x, z) => x > 320 && z < -1753 - (x - 340) * 0.163 && z > -1803 - (x - 323) * 0.152 - 2 && (x - 408.3) * 0.9875 + (z + 1764.6) * -0.158 < 3;
export const inBazar = (x, z) => (x - BAZAR.x) ** 2 + (z - BAZAR.z) ** 2 < BAZAR.r ** 2;
export const nearSpot = (x, z, r = 0) => SPOTS.some(s => (s[0] - x) ** 2 + (s[1] - z) ** 2 < (s[2] + r) ** 2);
/** The broad shopping streets of the block, seen in Street View: 1 = Road No. 2 (11.6 m, tiled footpaths, a planted middle strip on part of it), 2 = the 7 to 8 m numbered streets with a painted middle and raised footpaths, 3 = Bihari Camp Road (7 m, low tin shops, vegetable carts, no lines), 4 = Lal Deg Road (11 m, potted trees down the middle). College Road (10 m) is a 2. 5 = the poorer earth roads without footpaths: Road 4, Road 5, Road 3 and the market lane (5 to 6.5 m, low plastered and brick houses, few shops). 6 = the west road north of Road 5: black and white kerbs, no lines. 0 = an ordinary lane. */
const EARTH = [[406, -1796, 815, -1869], [401, -1831, 809, -1903], [414, -1758, 822, -1832], [628, -2029, 690, -1668]];
export function street(M, e) { const A = M.A, w = A.eW[e]; if (w < 48 || A.eF[e] & 22 || A.eK[e] !== 5) return 0; const i = (M.eO[e] + M.eO[e + 1] - 1) >> 1, x = A.eXZ[i * 2], z = A.eXZ[i * 2 + 1]; if (!inBlock(x, z)) return 0; const P = A.eXZ, i0 = M.eO[e], i1 = M.eO[e + 1] - 1; if (x > 752 && z < -1765 && Math.abs(P[i1 * 2 + 1] - P[i0 * 2 + 1]) > Math.abs(P[i1 * 2] - P[i0 * 2])) return w >= 64 ? 3 : 0; if (w < 67 && x > 543 && x < 574 && z < -1862 && Math.abs(x - 545 - (z + 2015) * 0.1765) < 3) return 6; if (w < 67) return EARTH.some(([a, b, c, d]) => { const dx = c - a, dz = d - b, t = Math.max(0, Math.min(1, ((x - a) * dx + (z - b) * dz) / (dx * dx + dz * dz))); return Math.hypot(a + dx * t - x, b + dz * t - z) < 7; }) ? 5 : 0; return w >= 114 ? 1 : w >= 105 ? 4 : w >= 69 ? 2 : 0; }
/** The narrow park between Roads 12 and 33: earth, big trees, a fence on both long sides. */
export const inPark = (x, z) => x > 424 && x < 769 && Math.abs((x - 560) * 0.158 + (z + 2027.5) * 0.987) < 8;
/** Gates of the park: x, side (1 = Road 33, -1 = Road 12 and 13), half the width, kind: 0 a gap without a gate, 1 one leaf in a tall frame, 2 two leaves between tall piers. */
export const GATES = [[470, 1, 0.95, 1], [486, -1, 0.95, 1], [562, 1, 1.1, 0], [597, -1, 0.85, 1], [609, 1, 0.95, 1], [664, 1, 1.1, 0], [752, 1, 1.75, 2]];
export const across = (x, z) => (x - 560) * 0.158 + (z + 2027.5) * 0.987;
export const gateNear = (x, z) => GATES.find(g => Math.abs(x - g[0]) < g[2] + 0.02 && g[1] * across(x, z) > 0);
/** Fence runs of the park in one square, world metres: { a, b, l }, the road on the side of (dz, -dx). Shared by the page (walls) and the workers (mesh). */
export function parkFence(M, k, cx, cz, G = kindGrid(M, k)) {
  const o = [], ox = cx * 256, oz = cz * 256; o.gates = []; if (cz !== -8 && cz !== -9 || !inSq(cx, cz)) return o;
  for (const e of lanes(M, k)) { const P = polyline(M, e, ox, oz), L = P[P.length - 1][2], w = M.A.eW[e] / 20; for (const sd of [-1, 1]) for (const back of [0.32, 2.3]) { let st = null; const pt = (s) => { const p = at(P, s), d = w + back; return [p[0] - p[3] * d * sd, p[1] + p[2] * d * sd, p[2], p[3]]; }, end = (s) => { if (st !== null && s - st > (Math.abs(pt(st)[0] + ox - 600) < 5 ? 1.2 : 2)) { const a = pt(st), b = pt(s), q = sd > 0 ? [a, b] : [b, a]; o.push({ a: [q[0][0] + ox, q[0][1] + oz], b: [q[1][0] + ox, q[1][1] + oz], l: Math.hypot(b[0] - a[0], b[1] - a[1]) }); } st = null; };
    for (let s = 0.5; s < L; s += 0.75) { const p = pt(s), x = p[0] - p[3] * 0.7 * sd, z = p[1] + p[2] * 0.7 * sd, ok = gridAt(G, x, z) === 7 && inPark(x + ox, z + oz) && roadGap(M, p[0] + ox, p[1] + oz) > 0.14 && !gateNear(p[0] + ox, p[1] + oz) && (back < 1 || Math.abs(p[2]) < 0.5 && gridAt(G, p[0] + p[3] * 0.9 * sd, p[1] - p[2] * 0.9 * sd) === 3); if (!ok) end(s - 0.75); else if (st === null) st = s; else if (s - st > 24) { const q = s; end(q); st = q; } } end(L);
    if (back < 1) for (const g of GATES) { let b = null, bd = 0.2; for (let s = 1; s < L - 1; s += 0.1) { const p = pt(s), d = Math.abs(p[0] + ox - g[0]); if (d < bd && g[1] * across(p[0] + ox, p[1] + oz) > 0 && gridAt(G, p[0] - p[3] * 0.7 * sd, p[1] + p[2] * 0.7 * sd) === 7) { bd = d; b = p; } } if (b) o.gates.push({ x: b[0] + ox, z: b[1] + oz, ux: b[2] * (sd > 0 ? 1 : -1), uz: b[3] * (sd > 0 ? 1 : -1), half: g[2], kind: g[3] }); } } } return o;
}
/** Metres from a point to the edge of the nearest such street, the earth roads left out. */
export function streetGap(M, k, x, z) { let b = 99; for (const e of M.eBins.get(k) || []) { if (!(street(M, e) % 5)) continue; const w = M.A.eW[e] / 20, P = M.A.eXZ; for (let i = M.eO[e]; i < M.eO[e + 1] - 1; i++) { const ax = P[i * 2], az = P[i * 2 + 1], dx = P[i * 2 + 2] - ax, dz = P[i * 2 + 3] - az, t = Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz || 1))); b = Math.min(b, Math.hypot(ax + dx * t - x, az + dz * t - z) - w); } } return b; }
/** Lane edges of one square: quiet residential streets, no main roads, no flyover. */
export const lanes = (M, k) => (M.eBins.get(k) || []).filter(e => { const f = M.A.eF[e], K = M.A.eK[e]; return !(f & 22) && K >= 4 && K <= 6; });
export const OPEN = (g) => g === 0 || g === 5 || g === 7;
/** Boundary walls along open lots, found from the ground picture: { a, b, l, h, gate, st }: world ends (left first as seen from the lane), length, random number, metres to the middle of a gate or 0, style 0 brick with posts, 1 mossy plaster, 2 tin fence, 3 low wall with a grille. */
export function lotWalls(M, k, cx, cz, G = kindGrid(M, k)) {
  const o = [], ox = cx * 256, oz = cz * 256; if (!inSq(cx, cz)) return o;
  for (const e of lanes(M, k)) {
    const P = polyline(M, e, ox, oz), L = P[P.length - 1][2], w = M.A.eW[e] / 20; if (L < 9) continue;
    for (const sd of [-1, 1]) {
      const spot = (s, d) => { const p = at(P, s); return [p[0] - p[3] * (w + d) * sd, p[1] + p[2] * (w + d) * sd]; };
      const free = (s) => { for (const d of [0.9, 1.8, 3, 4.6]) { const q = spot(s, d); if (!OPEN(gridAt(G, q[0], q[1]))) return false; } const q = spot(s, 0.9), X = q[0] + ox, Z = q[1] + oz; return inBlock(X, Z) && !(X > -1125 && X < -1025 && Z > -1092 && Z < -1030) /* the prayer field has its own wall: m10_field.js */ && !inPark(X, Z) && !inBazar(X, Z) && !inCollege(X, Z) && !nearSpot(X, Z, 3) && roadGap(M, X, Z) > 0.75; };
      const end = (a, b) => { const h = h32((e * 977 + Math.round(a) * 31 + (sd > 0 ? 7 : 0)) >>> 0); if (b - a < 4 || h % 100 > 74) return; const n = Math.max(1, Math.ceil((b - a) / 24)); for (let i = 0; i < n; i++) { const s0 = a + (b - a) * i / n, s1 = a + (b - a) * (i + 1) / n, p = spot(s0, 0.9), q = spot(s1, 0.9), l = Math.hypot(q[0] - p[0], q[1] - p[1]), mid = spot((s0 + s1) / 2, 0.9); if (Math.hypot(mid[0] - (p[0] + q[0]) / 2, mid[1] - (p[1] + q[1]) / 2) > 0.45) continue; const A = sd < 0 ? p : q, B = sd < 0 ? q : p, v = (h >>> 9) % 100; o.push({ a: [A[0] + ox, A[1] + oz], b: [B[0] + ox, B[1] + oz], l, h: (h + i * 7919) >>> 0, gate: l > 7 && i === n - 1 ? l * (0.3 + v / 250) : 0, st: v < 48 ? 0 : v < 72 ? 1 : v < 86 ? 2 : 3 }); } };
      let st = -1; for (let s = 0.5; s <= L; s += 0.75) { const ok = s < L - 0.5 && free(s); if (ok && st < 0) st = s; if (!ok && st >= 0) { end(st, s - 0.75); st = -1; } }
    }
  }
  return o;
}
/** Steel residents' gates, always open: posts stand outside the lane, leaves are folded back along it. { x, z, dx, dz, w (half width to the posts) } */
export function laneGates(M, k, cx, cz, G = kindGrid(M, k)) {
  const o = [], ox = cx * 256, oz = cz * 256; if (!inSq(cx, cz)) return o;
  for (const e of lanes(M, k)) { const w = M.A.eW[e] / 20, P = polyline(M, e, ox, oz), L = P[P.length - 1][2], h = h32(e * 6151 + 3); if (M.A.eK[e] !== 5 || w > 2 || L < 30 || h % 100 > 38) continue; for (const s of h & 256 ? [7, 9, 11] : [L - 7, L - 9, L - 11]) { const p = at(P, s), W = w + 0.24, dir = s < L / 2 ? 1 : -1; let ok = p[0] > 3 && p[1] > 3 && p[0] < 253 && p[1] < 253 && inBlock(p[0] + ox, p[1] + oz) && !inBazar(p[0] + ox, p[1] + oz) && !nearSpot(p[0] + ox, p[1] + oz, 2); for (const sd of [-1, 1]) for (const [t, d] of [[0, W + 0.05], [1.3 * dir, W + 0.05]]) { const x = p[0] + p[2] * t - p[3] * d * sd, z = p[1] + p[3] * t + p[2] * d * sd; if (!OPEN(gridAt(G, x, z)) && gridAt(G, x, z) !== 2 || roadGap(M, x + ox, z + oz) < 0.16) ok = false; } if (ok) { o.push({ x: p[0] + ox, z: p[1] + oz, dx: p[2] * dir, dz: p[3] * dir, w: W }); break; } } }
  return o;
}
