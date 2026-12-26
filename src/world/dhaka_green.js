// Trees and fences of the campus plots and parks between Agargaon and Dhaka University. Places come from tools/map/green_south.py: wT = x, z, 100 * kind + height (1 rain tree, 2 mahogany, 3 royal palm, 4 small garden tree), wXZ with wK 3 brick panels with iron bars, 4 low wall with an iron fence, 5 brick edging of a lawn.
// The lines hold only what belongs to the part that is being built, so nothing asks map.mine here. Every number comes from the place of the tree.
import { mat } from './geo.js'; import { K, foliage, palm } from './kit.js'; import { LAYER as L } from './layers.js'; import { Cells } from './cells.js';
const TONE = [[0.8, 0.9, 0.74], [0.9, 0.96, 0.78], [0.74, 0.86, 0.7], [0.98, 0.98, 0.8]];
const MID = 0.98, FINE = 0.97; // sway of leaves that are left out beyond about 650 and 230 m (tile() in grid.js)
/** A cloud of leaves: some big cards for any distance, more for the middle, fine ones near by. */
const cloud = (C, x, y, z, rad, cell, r, low, flat, tint, k = 1) => { const n = Math.round((low ? 5 : 6) * k); foliage(C, x, y, z, rad, n, cell, r, { flat, size: low ? 1.36 : 1.25, tint }); foliage(C, x, y, z, rad, low ? 2 : 4, cell, r, { flat, size: low ? 1.25 : 1.05, tint, sway: MID }); if (!low) foliage(C, x, y, z, rad * 1.02, 13, cell, r, { flat, size: 0.66, tint, sway: FINE }); };
/** Old rain tree: a thick stem, limbs from low down, a wide flat crown. */
function rain(C, h, r, low) {
  const u = C.u, R = h * r.r(0.46, 0.56), y = h * 0.7, n = low ? 3 : 5, t = r.pick(TONE), cell = r.pick([11, 11, 8]), w = h * 0.03, a0 = r() * 6.28; u.setMat(K.bark); u.rod([0, -0.1, 0], [r.r(-0.3, 0.3), h * 0.3, r.r(-0.3, 0.3)], w, low ? 5 : 7, w * 0.75);
  for (let i = 0; i < n; i++) { const a = a0 + i / n * 6.283 + r.r(-0.3, 0.3), d = R * r.r(0.48, 0.66), e = [Math.cos(a) * d, y + h * r.r(-0.06, 0.08), Math.sin(a) * d]; u.rod([0, h * 0.27, 0], e, w * 0.55, low ? 3 : 4, w * 0.2); cloud(C, e[0], e[1] + h * 0.05, e[2], R * (low ? 0.58 : 0.52), cell, r, low, 0.5, t); }
  cloud(C, 0, y + h * 0.13, 0, R * 0.64, cell, r, low, 0.42, t, 1.3);
}
/** Mahogany: a straight stem and a high, dense, dark crown. */
function mahogany(C, h, r, low) {
  const u = C.u, w = h * 0.017 + 0.05, x = r.r(-0.35, 0.35), z = r.r(-0.35, 0.35), t = r.pick(TONE).map(v => v * 0.9), cell = r.pick([0, 11, 0, 8]); u.setMat(K.bark); u.rod([0, -0.1, 0], [x, h * 0.6, z], w, low ? 4 : 6, w * 0.6);
  for (let i = 0; i < 3; i += low ? 2 : 1) cloud(C, x + r.r(-0.6, 0.6), h * (0.54 + 0.14 * i), z + r.r(-0.6, 0.6), h * ((low ? 0.27 : 0.24) - 0.025 * i), cell, r, low, 0.85, t);
}
function small(C, h, r, low) { const u = C.u, x = r.r(-0.3, 0.3), z = r.r(-0.3, 0.3); u.setMat(K.bark); u.rod([0, -0.1, 0], [x, h * 0.6, z], 0.07, low ? 3 : 4, 0.045); cloud(C, x, h * 0.68, z, h * 0.34, r.pick([0, 8, 1, 11, 10]), r, low, 0.85, [1, 1, 1], 1.2); }
export function buildDhakaGreen(map, scene, S, out, low) {
  const A = map.A; if (!A.wT || !A.wK || !(map.h.stations || []).some(q => q.plain)) return; const cells = new Cells(); let q = 7; const r = () => (q = (q * 16807) % 2147483647) / 2147483647; r.r = (a, b) => a + (b - a) * r(); r.i = (n) => (r() * n) | 0; r.pick = (a) => a[(r() * a.length) | 0]; r.chance = (p) => r() < p;
  for (let i = 0; i < A.wT.length; i += 3) { const v = A.wT[i + 2]; if (v < 99) continue; const x = A.wT[i], z = A.wT[i + 1], k = Math.floor(v / 100), h = v - k * 100, C = cells.at(x, z); q = (Math.abs(Math.floor(x * 8) * 7919 + Math.floor(z * 8) * 104729) % 2147483000) + 11; r(); if (low && r() < (k === 1 ? 0.15 : k === 3 ? 0 : 0.3)) continue; /* a phone builds a part of the map in one go: fewer trees */ C.frame(x, 0, z, 0);
    if (k === 1) rain(C, h, r, low); else if (k === 2) mahogany(C, h, r, low); else if (k === 3) { palm(C, 0, 0, 0, h, r, 1); } else small(C, h, r, low); out.circles.push([x, z, k === 1 ? 0.45 : k === 4 ? 0.15 : 0.28, 0, 5]); }
  // ---- fences, seen from both sides
  const post = mat(L.plaster, '#d3cdc0', { dirt: 0.6 }), panel = mat(L.brick, [1, 0.86, 0.8], { dirt: 0.45 }), bars = [mat(L.metal, '#2f5a45', { rough: 1, metal: 0.2, dirt: 0.35 }), mat(L.metal, '#2b2e30', { rough: 1, metal: 0.3, dirt: 0.3 })], low_ = mat(L.plaster, '#bfb8aa', { dirt: 0.8 }), cap = mat(L.smooth, '#b9b3a5', { dirt: 0.5 }), edge = mat(L.smooth, '#7d5244', { rough: 1.8, dirt: 0.7 });
  let o = 0; for (let no = 0; no < A.wN.length; o += A.wN[no++]) { const k = A.wK[no]; if (k < 3) continue; for (let i = 0; i + 1 < A.wN[no]; i++) { const a = (o + i) * 2, x = A.wXZ[a], z = A.wXZ[a + 1], dx = A.wXZ[a + 2] - x, dz = A.wXZ[a + 3] - z, l = Math.hypot(dx, dz); if (l < 0.05) continue; const yaw = Math.atan2(-dz, dx);
    if (k === 5) { const C = cells.at(x + dx / 2, z + dz / 2), u = C.u; C.frame(x + dx / 2, 0, z + dz / 2, yaw); u.small(2); u.setMat(edge); u.box(-l / 2 - 0.05, 0, -0.07, l / 2 + 0.05, 0.17, 0.07, 'zZY'); u.small(0); continue; }
    const n = Math.max(1, Math.round(l / (low ? 4 : 3.2))), m = l / n, h = m / 2, y0 = k === 3 ? 0.95 : 0.5, y1 = k === 3 ? 1.95 : 1.8; for (let j = 0; j < n; j++) { const X = x + dx * (j + 0.5) / n, Z = z + dz * (j + 0.5) / n, C = cells.at(X, Z), u = C.u; C.frame(X, 0, Z, yaw); u.setMat(k === 3 ? panel : low_); u.box(-h, 0, -0.09, h, y0, 0.09, 'zZ'); u.setMat(cap); u.box(-h, y0, -0.12, h, y0 + 0.06, 0.12, 'zZY'); u.setMat(post); u.box(-h - 0.14, 0, -0.14, -h + 0.14, y1 + 0.12, 0.14, 'xXzZY');
      u.setMat(bars[k - 3]); for (const y of [y0 + 0.16, y1 - 0.14]) u.box(-h, y, -0.02, h, y + 0.05, 0.02, low ? 'zZ' : 'zZY'); u.small(low ? 2 : 0); for (let p = 1, w = low ? 6 : 18; p < w; p++) { const c = -h + m * p / w; u.box(c - 0.013, y0, -0.013, c + 0.013, y1, 0.013, low ? 'zZ' : 'xXzZ'); } u.small(0); } out.walls.push([x, z, x + dx, z + dz, 0, 2]); } }
  cells.build(scene, S, 1e9, 'green');
}
