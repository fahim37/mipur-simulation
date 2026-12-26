// Flyovers and the elevated expressway of the joined regions (Kuril, Mohakhali, airport road ...): deck, plain concrete parapets, box girders, piers with a cross beam, lamps.
// The decks come from tools/map/build_region.py: dV dI = top of the deck, dS dSF = its edges (0 open, 1 concrete parapet, 2 low wall with a red and white tube, 3 barrier between two directions), dP = piers [x, z, deck height, yaw, width of the beam, column, second column]; one column when both numbers are equal.
import { mat } from './geo.js'; import { K } from './kit.js'; import { LAYER as L } from './layers.js'; import { Cells } from './cells.js'; import { polyline } from './build.js'; import { FLYCON, FLYDOWN } from './flyover.js';
const SLAB = 0.42, BOX = 1.75;
export function buildDecks(map, scene, S, out, low) {
  const A = map.A; if (!A.dI?.length) return; const cells = new Cells(), con = mat(L.smooth, FLYCON, { dirt: 0.14, rough: 2 }), side = mat(L.smooth, FLYCON.map(v => v * 0.93), { dirt: 0.24, rough: 2 }), down = mat(L.smooth, FLYDOWN, { dirt: 0.12, rough: 2 }), asph = mat(L.asphalt, [1.25, 1.2, 1.12], { dirt: 0.25 }), pier = mat(L.smooth, FLYCON, { dirt: 0.2, rough: 2 }), red = mat(L.metal, '#a8322a', { rough: 1.1, dirt: 0.5 }), white = mat(L.metal, '#d8d4c8', { rough: 1, dirt: 0.5 }), steel = mat(L.metal, '#aeb4b6', { rough: 0.9, metal: 0.4, dirt: 0.2 });
  const V = A.dV, I = A.dI, id = (u) => { u.m = [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0]; return u; };
  for (let i = 0; i < I.length; i += 3) {
    const a = I[i] * 3, b = I[i + 1] * 3, c = I[i + 2] * 3, u = id(cells.at(V[a], V[a + 2]).u), s = (V[b] - V[a]) * (V[c + 2] - V[a + 2]) - (V[c] - V[a]) * (V[b + 2] - V[a + 2]), q = s < 0 ? [a, b, c] : [a, c, b];
    u.setMat(asph); u.grow(6, 6); const t = q.map(k => u.v(V[k], V[k + 1], V[k + 2], 0, 1, 0, V[k], V[k + 2])); u.tri(t[0], t[1], t[2]); if (Math.max(V[a + 1], V[b + 1], V[c + 1]) < 1.2) continue;
    u.setMat(down).ao(0.55); const w = q.map(k => u.v(V[k], Math.max(0, V[k + 1] - SLAB), V[k + 2], 0, -1, 0, V[k], V[k + 2])); u.tri(w[0], w[2], w[1]);
  }
  // ---- edges
  const F = A.dS; let run = 0, next = 16, nextM = 10; for (let i = 0; i < A.dSF.length; i++) {
    const o = i * 6, ax = F[o], ay = F[o + 1], az = F[o + 2], bx = F[o + 3], by = F[o + 4], bz = F[o + 5], dx = bx - ax, dz = bz - az, l = Math.hypot(dx, dz); if (l < 0.02 || !A.dSF[i]) continue; const kind = A.dSF[i], TOP = kind === 2 ? 0.55 : 0.95, nx = dz / l, nz = -dx / l, u = id(cells.at(ax, az).u), r0 = run; run += l; // n points away from the deck
    const P = (t, y, d) => [ax + dx * t + nx * d, ay + (by - ay) * t + y, az + dz * t + nz * d], Q = (y0, d0, y1, d1, N, inner, base) => { const p = P(0, y0, d0), q = P(1, y0, d0), r = P(1, y1, d1), s = P(0, y1, d1), h = Math.hypot(y1 - y0, d1 - d0); if (base) p[1] = q[1] = -0.05; inner ? u.quad(p, q, r, s, N, [r0, 0], [run, 0], [run, h], [r0, h]) : u.quad(q, p, s, r, N, [run, 0], [r0, 0], [r0, h], [run, h]); };
    if (kind === 3) { u.setMat(con); Q(0, -0.3, 0.95, -0.12, [-nx, 0.2, -nz], true); Q(0, 0.3, 0.95, 0.12, [nx, 0.2, nz], false); Q(0.95, 0.12, 0.95, -0.12, [0, 1, 0], false); out.walls.push([ax, az, bx, bz, Math.min(ay, by) - 0.5, Math.max(ay, by) + 1.3]); if (ay > 1.5 && run > nextM && l > 1) { nextM = run + 37; const y = ay + 0.9; u.setMat(steel); u.rod([ax, y, az], [ax, y + 8.6, az], 0.1, low ? 4 : 7, 0.055); for (const s of [-1, 1]) { const t = [ax + nx * 2 * s, y + 8.9, az + nz * 2 * s]; u.setMat(steel); u.rod([ax, y + 8.6, az], t, 0.04, 4); u.setMat(K.white); u.cbox(...t, 0.55, 0.08, 0.3); if (s > 0) out.lamps.push([ax, t[1] - 0.06, az, ay]); } } continue; }
    const foot = Math.max(ay, by) < 3.2; u.setMat(side); Q(-SLAB - 0.1, 0.02, TOP, 0.02, [nx, 0, nz], false, foot); u.setMat(con); Q(0, -0.42, TOP, -0.2, [-nx, 0.2, -nz], true); Q(TOP, 0.02, TOP, -0.2, [0, 1, 0], false);
    out.walls.push([ax, az, bx, bz, foot ? -1 : Math.min(ay, by) - 1.6, Math.max(ay, by) + TOP + 0.35]);
    if (kind === 2) { u.setMat(((r0 / 4) | 0) % 2 ? red : white); Q(0.98, 0.0, 1.1, 0.0, [nx, 0, nz], false); Q(0.98, -0.12, 1.1, -0.12, [-nx, 0, -nz], true); Q(1.1, 0.0, 1.1, -0.12, [0, 1, 0], false); u.setMat(red); const n = Math.max(1, Math.round(l / (low ? 4 : 2))); if (l > 0.7) for (let k = 0; k < n; k++) { const p = P((k + 0.5) / n, 0.5, -0.2), q = P((k + 0.5) / n, 1.02, -0.06); u.rod(p, q, 0.045, 4); } }
    if (kind === 2 && ay > 1.5 && run > next && l > 1) { next = run + 34; const y = ay + TOP, H = 8.2, t = [ax - nx * 1.9, y + H + 0.3, az - nz * 1.9]; u.setMat(steel); u.rod([ax - nx * 0.08, y, az - nz * 0.08], [ax - nx * 0.08, y + H, az - nz * 0.08], 0.09, low ? 4 : 7, 0.05); u.rod([ax - nx * 0.08, y + H, az - nz * 0.08], t, 0.04, 4); u.setMat(K.white); u.cbox(...t, 0.55, 0.08, 0.3); out.lamps.push([t[0], t[1] - 0.06, t[2], ay]); }
  }
  // ---- a box girder under every line of travel
  for (let e = 0; e < map.ne; e++) { if (!(A.eF[e] & 32)) continue; const o = polyline(map, e, 0, 0), w = A.eF[e] & 8 ? 1.5 : 2.2, m = w * 0.62; for (let i = 0; i + 1 < o.length; i++) {
    const a = o[i], b = o[i + 1], l = b[2] - a[2]; if (map.mine && !map.mine((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)) continue; if (l < 0.05 || Math.min(a[3], b[3]) < 2.6) continue; const dx = (b[0] - a[0]) / l, dz = (b[1] - a[1]) / l, u = id(cells.at(a[0], a[1]).u), P = (p, d, y) => [p[0] - dz * d, p[3] + y, p[1] + dx * d];
    u.setMat(con).ao(0.6); for (const s of [-1, 1]) { const q = [P(a, s * m, -BOX), P(b, s * m, -BOX), P(b, s * w, -SLAB), P(a, s * w, -SLAB)], n = [-dz * s, -0.25, dx * s]; s > 0 ? u.quad(q[1], q[0], q[3], q[2], n, [b[2], 0], [a[2], 0], [a[2], 1.4], [b[2], 1.4]) : u.quad(q[0], q[1], q[2], q[3], n, [a[2], 0], [b[2], 0], [b[2], 1.4], [a[2], 1.4]); }
    u.setMat(down).ao(0.5); u.quad(P(a, -m, -BOX), P(b, -m, -BOX), P(b, m, -BOX), P(a, m, -BOX), [0, -1, 0], [a[2], 0], [b[2], 0], [b[2], 2 * m], [a[2], 2 * m]);
  } }
  // ---- piers
  const Z = A.dP; for (let i = 0; i < Z.length; i += 7) {
    const [x, z, h, yaw, w, c0, c1] = Z.subarray(i, i + 7), C = cells.at(x, z), u = C.u, top = h - BOX + 0.02, W = Math.max(3, w - 0.8) / 2, cs = Math.cos(yaw), sn = Math.sin(yaw); u.frame(x, 0, z, yaw); C.sync();
    const two = c0 !== c1, R = W > 4 ? 1 : 0.85; u.setMat(pier).ao(0.85); if (two) { const a = Math.min(c0, -W) - 0.9, b = Math.max(c1, W) + 0.9; u.box(a, top - 1.7, -0.95, b, top, 0.95, 'xXyYzZ'); } else { const n = c0; u.extrude([[W, top], [-W, top], [-W, top - 0.75], [n - R, top - 1.9], [n + R, top - 1.9], [W, top - 0.75]].reverse(), -0.95, 0.95, { caps: true, closed: true, under: down }); }
    for (const c of two ? [c0, c1] : [c0]) { const y = two ? top - 1.7 : top - 1.85; if (w > 15) u.box(c - 1.25, 0, -0.9, c + 1.25, y, 0.9, 'xXzZ'); else u.cyl(c, 0, 0, R, R, y, low ? 10 : 16, ''); out.circles.push([x + cs * c, z - sn * c, (w > 15 ? 1.3 : R) + 0.05, 0, y]); }
  }
  cells.build(scene, S, 1e9, 'decks');
}
