// Shapes shared by the rebuilt landmarks (bld_*.js): walls with real openings in them, slatted panels, boards. Everything looks along local +z of the current frame.
import { mat } from './geo.js'; import { LAYER as L } from './layers.js'; import { placeKit } from './place_kit.js'; import { BW, BH, BS } from './bld_signs.js';
export const S = (c, o = {}) => mat(L.smooth, c, { dirt: 0.35, rough: 1.8, ...o });
export const box = (u, m, ...a) => { u.setMat(m); u.box(...a); };
/** Walls to run into round a box in the last frame, and a roof to stand on. */
export const solid = (M, x0, z0, x1, z1, h, y0 = -1) => { M.wallL(x0, z0, x1, z0, y0, h); M.wallL(x1, z0, x1, z1, y0, h); M.wallL(x1, z1, x0, z1, y0, h); M.wallL(x0, z1, x0, z0, y0, h); M.walkL(x0, z0, x1, z1, h); };
/** Upright rectangle. */
export function flat(u, m, x0, y0, x1, y1, z) { if (x1 - x0 < 0.01 || y1 - y0 < 0.01) return; u.setMat(m); u.quad([x0, y0, z], [x1, y0, z], [x1, y1, z], [x0, y1, z], [0, 0, 1], [x0, y0], [x1, y0], [x1, y1], [x0, y1]); }
/** Left to right over the top of a pointed arch: hw half width, ys where it springs, ya its point, n steps on each side. */
export const pointed = (hw, ys, ya, n) => { const r = []; for (let i = n; i > 0; i--) { const t = 1 - i / n; r.push([-hw * (1 - t ** 1.9), ys + (ya - ys) * Math.sin(t * Math.PI / 2) ** 1.08]); } r.push([0, ya]); for (let i = n - 1; i >= 0; i--) { const q = r[i]; r.push([-q[0], q[1]]); } return r; };
/** A piece of wall x0..x1, y0..y1 at z with an arched opening round x = c (P: pointed()), its reveal d metres deep. Open below down to y0. */
export function archWall(u, m, mr, x0, x1, y0, y1, c, P, z, d) {
  const hw = -P[0][0], ys = P[0][1]; flat(u, m, x0, y0, c - hw, y1, z); flat(u, m, c + hw, y0, x1, y1, z); const n = P.length - 1;
  for (let i = 0; i < n; i++) { const p = P[i], q = P[i + 1]; u.setMat(m); u.quad([c + p[0], p[1], z], [c + q[0], q[1], z], [c + q[0], y1, z], [c + p[0], y1, z], [0, 0, 1], [c + p[0], p[1]], [c + q[0], q[1]], [c + q[0], y1], [c + p[0], y1]); if (d) { const l = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1; u.setMat(mr); u.quad([c + p[0], p[1], z - d], [c + q[0], q[1], z - d], [c + q[0], q[1], z], [c + p[0], p[1], z], [(q[1] - p[1]) / l, -(q[0] - p[0]) / l, 0], [0, 0], [l, 0], [l, d], [0, d]); } }
  if (d) { u.setMat(mr); const a = c - hw, b = c + hw; u.quad([a, y0, z], [a, y0, z - d], [a, ys, z - d], [a, ys, z], [1, 0, 0], [0, y0], [d, y0], [d, ys], [0, ys]); u.quad([b, y0, z - d], [b, y0, z], [b, ys, z], [b, ys, z - d], [-1, 0, 0], [0, y0], [d, y0], [d, ys], [0, ys]); }
}
/** Pale frame that follows the arch, w wide, a little before the wall. */
export function archFrame(u, m, c, P, w, z) { u.setMat(m); for (let i = 0; i < P.length - 1; i++) { const p = P[i], q = P[i + 1], k = (v) => { const hw = -P[0][0], ys = P[0][1], a = Math.atan2(Math.max(0, v[1] - ys) + 0.001, v[0]); return [v[0] + Math.cos(a) * w, v[1] + Math.sin(a) * w * (Math.abs(v[0]) < 0.01 ? 1.25 : 1)]; }, a = k(p), b = k(q); u.quad([c + p[0], p[1], z], [c + q[0], q[1], z], [c + b[0], b[1], z], [c + a[0], a[1], z], [0, 0, 1], p, q, b, a); } }
/** Many-cornered dome with a small neck and a point, like the pavilions on the roofs of old Dhaka. */
export function dome(u, m, x, y, z, r, seg, tip) { u.setMat(m); const p = seg > 6 ? [[r, 0], [r * 1.02, r * 0.22], [r * 0.86, r * 0.62], [r * 0.5, r * 0.95], [r * 0.12, r * 1.15]] : [[r, 0], [r * 0.86, r * 0.62], [r * 0.12, r * 1.12]]; u.lathe(x, y, z, p.map((q) => [q[0], q[1]]), seg); u.setMat(tip); u.cyl(x, y + r * 1.08, z, r * 0.13, 0.02, r * 0.7, 5, ''); }

const { boards } = placeKit({ MATS: [], CELLS: [] }, { BW, BH, BS }, 'bldsign');
/** Boards of one place: b.put(cell, x0, y0, x1, y1, z) in the frame of M, b.done(scene) at the end. */
export function sheet(M, name) { const q = []; return { put(n, x0, y0, x1, y1, z) { const [X, Y, W, H] = BS[n]; q.push([[M.w(x0, y0, z), M.w(x1, y0, z), M.w(x1, y1, z), M.w(x0, y1, z)], [(X + 1) / BW, 1 - (Y + H - 1) / BH, (X + W - 1) / BW, 1 - (Y + 1) / BH]]); }, done(scene) { if (q.length) boards(scene, name, q); } }; }
