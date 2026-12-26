// What lies and stands on every flat roof. One plan per house, used twice: build.js hands it to the ground shader (floor colour, tiles, beds, solar panels and tin as seen from far off, surfaces.js kind 20) and detail.js puts the real things in the same places close by. Neighbours never get the same.
import { h32 } from './styles.js'; import { info } from './build.js'; import { coreOf } from './sp_data.js';
/** Layouts: 0 bare floor with a washing line, 1 tiled terrace, 2 garden, 3 solar panels, 4 tin shade, 5 tanks and a bed, 6 rows of cooling units, 7 painted floor. */
export const LAY = { bare: 0, terrace: 1, garden: 2, solar: 3, tin: 4, tanks: 5, units: 6, paint: 7 };
const W = { office: [5, 14, 11, 20, 0, 6, 32, 12], rich: [12, 19, 20, 14, 5, 12, 6, 12], south: [16, 12, 15, 13, 14, 15, 3, 12], old: [17, 9, 14, 12, 20, 16, 1, 11] }, FLOOR = [34, 27, 23, 16] /* light concrete, weathered, cream, pale paint */;
const draw = (w, t) => { let s = 0; for (const v of w) s += v; t *= s; for (let i = 0; i < w.length; i++) if ((t -= w[i]) < 0) return i; return 0; }, inside = (Q, x, z) => { let on = false; for (let i = 0, j = Q.length - 1; i < Q.length; j = i++) { const a = Q[i], b = Q[j]; if (a[1] > z !== b[1] > z && x < (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) + a[0]) on = !on; } return on; };
/** Largest upright box round (cx, cz) that lies on the roof, tried in steps. Q in the frame of the roof. */
function fit(Q, cx, cz, hu, hv) {
  const S = [1, 0.88, 0.76, 0.64, 0.52, 0.4, 0.28]; let best = null, area = 0; const ok = (a, b) => { for (const [p, q] of [[-1, -1], [1, -1], [1, 1], [-1, 1], [0, -1], [0, 1], [-1, 0], [1, 0], [0, 0]]) if (!inside(Q, cx + p * a, cz + q * b)) return false; for (const p of Q) if (Math.abs(p[0] - cx) < a - 0.02 && Math.abs(p[1] - cz) < b - 0.02) return false; return true; };
  for (const s of S) for (const t of S) { const a = hu * s, b = hv * t; if (a * b > area && ok(a, b)) { area = a * b; best = [a, b]; } } return best && { cx, cz, hu: best[0], hv: best[1], area };
}
/** Plans of all houses of square k: Map of house -> { x, z, c, s, hu, hv, su, sv, w, d, rx, rz, lay, floor, tone, all }. Local metres; x, z = middle, c, s = direction of u, hu, hv = half size of the usable part, r* = the stair room in that frame. */
export function roofPlans(M, S, k, cx, cz) {
  const A = M.A, o = new Map(), near = [];
  for (let b = A.bStart[k]; b < A.bStart[k + 1]; b++) {
    if (M.skip[b]) continue; const q = info(M, S, b); if (q.ty === 'slum' || q.ty === 'shed') continue; const V = coreOf(M, b), n = A.bN[b], f = M.bO[b], P = []; for (let i = 0; i < n; i++) P.push(V ? [V[i * 2] / 64, V[i * 2 + 1] / 64] : [A.bXZ[(f + i) * 2] / 32, A.bXZ[(f + i) * 2 + 1] / 32]);
    let l = 0, c = 1, s = 0, mx = 0, mz = 0; for (let i = 0; i < n; i++) { const a = P[i], e = P[(i + 1) % n], d = Math.hypot(e[0] - a[0], e[1] - a[1]); mx += a[0] / n; mz += a[1] / n; if (d > l) { l = d; c = (e[0] - a[0]) / d; s = (e[1] - a[1]) / d; } }
    const Q = P.map(p => [p[0] * c + p[1] * s, p[1] * c - p[0] * s]); let u0 = 1e9, u1 = -1e9, v0 = 1e9, v1 = -1e9; for (const p of Q) { u0 = Math.min(u0, p[0]); u1 = Math.max(u1, p[0]); v0 = Math.min(v0, p[1]); v1 = Math.max(v1, p[1]); }
    const hu = (u1 - u0) / 2 - 0.35, hv = (v1 - v0) / 2 - 0.35; if (hu < 1 || hv < 1) continue; let F = fit(Q, (u0 + u1) / 2, (v0 + v1) / 2, hu, hv); if (!F || F.area < hu * hv * 0.6) for (const [a, e] of [[mx * c + mz * s, mz * c - mx * s], [u0 * 0.7 + u1 * 0.3, v0 * 0.7 + v1 * 0.3], [u0 * 0.3 + u1 * 0.7, v0 * 0.7 + v1 * 0.3], [u0 * 0.7 + u1 * 0.3, v0 * 0.3 + v1 * 0.7], [u0 * 0.3 + u1 * 0.7, v0 * 0.3 + v1 * 0.7]]) { const g = fit(Q, a, e, hu, hv); if (g && g.area > (F?.area ?? 0)) F = g; } if (!F) continue;
    const H = h32(q.h ^ 0x3c6ef372), U = Math.min(127, Math.floor(F.hu * 2)), Z = Math.min(127, Math.floor(F.hv * 2)); if (U < 2 || Z < 2) continue; const p = { hu: U / 2, hv: Z / 2, U, Z, su: H & 1 ? 1 : -1, sv: H & 2 ? 1 : -1, c, s, x: F.cx * c - F.cz * s, z: F.cx * s + F.cz * c, u: F.cx, v: F.cz }, area = p.hu * p.hv * 4, small = p.hu < 3.6 || p.hv < 2.3, big = (l, i) => area > 700 && (l === 0 || l === 2 || l === 5) ? [6, 3, 7, l][i] : l /* one line of washing is lost on a hall */, X = p.x + cx * M.CH, Y = p.z + cz * M.CH;
    const w = q.ty === 'tower' || q.ty === 'glass' || q.ty === 'hospital' || area > 900 ? W.office : X > 3290 && X < 5300 && Y > 640 && Y < 3560 ? W.rich : X > 2650 || Y > 3500 ? W.south : W.old, by = near.filter(e => Math.hypot(e.x - p.x, e.z - p.z) < 26); let best = 1e9;
    for (let t = 0; t < 5 && best > 0; t++) { const g = h32(H + t * 7919), lay = small ? [0, 7, 0, 5][g & 3] : big(draw(w, (g >>> 8 & 1023) / 1024), g >>> 1 & 3), floor = draw(FLOOR, (g >>> 18 & 1023) / 1024), tone = g >>> 3 & 3, all = lay === 7 && (g >>> 5 & 7) < 5, col = lay === 1 || lay === 7; let bad = 0; for (const e of by) bad += (e.lay === lay ? lay ? 3 : 1 : 0) + (col && e.col && e.tone === tone ? 2 : 0) + (e.floor === floor ? 0.4 : 0); if (bad < best) { best = bad; Object.assign(p, { lay, floor, tone, all, col }); } }
    p.w = Math.min(4.4, p.hu * 0.9); p.d = Math.min(3.2, p.hv * 0.9); const mid = (U * 3 + Z * 5) % 4 === 0; p.ru = p.su * (p.hu - p.w / 2); p.rv = mid ? 0 : p.sv * (p.hv - p.d / 2); near.push(p); o.set(b, p);
  }
  return o;
}
/** The plan in the numbers of a corner of the roof: second to fourth byte of aK. */
export const roofK = (p) => [p.lay | p.floor << 3 | p.tone << 5 | (p.all ? 128 : 0), p.U << 1 | (p.su > 0 ? 1 : 0), p.Z << 1 | (p.sv > 0 ? 1 : 0)];
/** What somebody on the roof bumps into, for world.js: parapet height, number of boxes, then for every box middle x, z, direction c, s, half width, half depth, foot and top over the roof. Only the big things of roof_props.js: stair room with its tank, the tank alone, the tank on its block. The same numbers as there. */
export function solids(o, q, p) {
  const tin = q.ty === 'slum' || q.ty === 'shed', at = o.length; o.push(tin ? 0 : 0.95, 0); if (tin || q.lv < 2 || !p) return; const box = (x, z, w, d, y0, y1) => { o.push(p.x + x * p.c - z * p.s, p.z + x * p.s + z * p.c, p.c, p.s, w, d, y0, y1); o[at + 1]++; };
  if (p.w > 2 && p.d > 1.5) { box(p.ru, p.rv, p.w / 2 + 0.05, p.d / 2 + 0.05, 0, 2.75); const R = Math.min(0.62, p.d * 0.4); box(p.ru, p.rv, R * 0.88, R * 0.88, 2.75, 4.1); } else if (p.w > 1.1 && p.d > 1.1) box(p.ru, p.rv, 0.5, 0.5, 0, 1.3);
  if (p.lay === LAY.tanks) { const b = p.hu - 0.3, v = p.hv - 0.3, bw = Math.min(1.7, p.hv * 0.45), e = Math.min(v - bw - 0.2, 1.7 - v); if (b + p.hu - p.w - 0.5 >= 2 && v >= 1.1 && e > -v) { box(-p.su * (b - 1.1), p.sv * (v - e) / 2, 0.9, (e + v) / 2, 0, 0.6); box(-p.su * (b - 1.1), p.sv * (v - 0.85), 0.55, 0.55, 0.6, 2.0); } }
}
