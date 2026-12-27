// Reads the numbers of a Blender model (tools/landmarks/bishwa_kit.py: boxes, quads, cylinders, rods, boards, floors, walls) into the cells of a builder. Used by bishwa_places.js and city_places.js.
// placeKit(model file, sheet cells, name of the board material) -> put(M, model, lite, boards) and boards(scene, name, list).
import * as THREE from 'three'; import { mat, L } from './lm_kit.js'; import { face } from './yard_kit.js';
/** Every place of a row [count, dx, dy, dz, count, ...] in centimetres. */
function each(r, i, f, x = 0, y = 0, z = 0) { if (i >= r.length) { f(x, y, z); return; } for (let k = 0; k < r[i]; k++) each(r, i + 4, f, x + k * r[i + 1] / 100, y + k * r[i + 2] / 100, z + k * r[i + 3] / 100); }
export function placeKit({ MATS, CELLS }, { BW, BH, BS }, mat0) {
const mats = MATS.map((k) => { const p = k.split('|'); return mat(L[p[0]], p[1], { rough: +p[2], metal: +p[3], dirt: +p[4] }); });
/** One model into the cell of its frame; the boards go to q as corners in the world. lite: without what is only for the high level (3). */
function put(M, S, lite, q) {
  const u = M.C.u, set = (h) => { u.setMat(mats[h[0]]); u.small(h[1] === 3 ? 1 : h[1]); return !(lite && h[1] === 3); }, c = (v) => v / 100;
  for (const b of S.b) if (set(b)) each(b, 9, (x, y, z) => u.box(c(b[3]) + x, c(b[4]) + y, c(b[5]) + z, c(b[6]) + x, c(b[7]) + y, c(b[8]) + z, b[2]));
  for (const b of S.c) if (set(b)) each(b, 10, (x, y, z) => u.cyl(c(b[4]) + x, c(b[5]) + y, c(b[6]) + z, c(b[7]), c(b[8]), c(b[9]), lite ? Math.max(5, Math.round(b[2] * 0.7)) : b[2], b[3]));
  for (const b of S.r) if (set(b)) each(b, 10, (x, y, z) => u.rod([c(b[3]) + x, c(b[4]) + y, c(b[5]) + z], [c(b[6]) + x, c(b[7]) + y, c(b[8]) + z], b[9] / 1000, lite ? 3 : b[2]));
  for (const b of S.q) if (set(b)) { const P = b[3], n = P.length / 3; each(b[4], 0, (x, y, z) => { const p = (i) => [c(P[i * 3]) + x, c(P[i * 3 + 1]) + y, c(P[i * 3 + 2]) + z], a = p(0), e = p(1), d = p(n - 1), N = [(e[1] - a[1]) * (d[2] - a[2]) - (e[2] - a[2]) * (d[1] - a[1]), (e[2] - a[2]) * (d[0] - a[0]) - (e[0] - a[0]) * (d[2] - a[2]), (e[0] - a[0]) * (d[1] - a[1]) - (e[1] - a[1]) * (d[0] - a[0])]; face(u, a, e, p(2), d, N); if (b[2]) face(u, a, e, p(2), d, N.map((v) => -v)); }); }
  u.small(0);
  for (const b of S.f) { const p = [0, 1, 2, 3].map((i) => { const j = Math.min(i, b.length / 3 - 1) * 3; return M.w(c(b[j]), c(b[j + 1]), c(b[j + 2])); }); M.walk(...p); }
  for (const b of S.w) M.wallL(c(b[0]), c(b[1]), c(b[2]), c(b[3]), c(b[4]), c(b[5]));
  for (const [n, lod, glow, uv, P, rep] of S.s) { if (lite && lod === 3) continue; const [X, Y, W, H] = BS[CELLS[n]], g = Math.min(15, Math.round(glow / 25)), U = (t) => g + (X + 1.5 + (W - 3) * t) / BW, V = (t) => 1 - (Y + H - 1.5 - (H - 3) * t) / BH; each(rep, 0, (x, y, z) => { const p = [0, 1, 2, 3].map((i) => M.w(c(P[i * 3]) + x, c(P[i * 3 + 1]) + y, c(P[i * 3 + 2]) + z)), u0 = uv[0] / 1000, u1 = uv[2] / 1000; q.push([p, [U(u0), V(uv[1] / 1000), U(u1), V(uv[3] / 1000)]]); }); }
}
/** All boards of one place as one mesh. */
function boards(scene, name, q) { const p = [], n = [], t = [], I = []; for (const [P, r] of q) { const i = p.length / 3, a = P[0], b = P[1], d = P[3], x = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], y = [d[0] - a[0], d[1] - a[1], d[2] - a[2]], N = [x[1] * y[2] - x[2] * y[1], x[2] * y[0] - x[0] * y[2], x[0] * y[1] - x[1] * y[0]], l = Math.hypot(...N) || 1; for (const v of P) { p.push(...v); n.push(N[0] / l, N[1] / l, N[2] / l); } t.push(r[0], r[1], r[2], r[1], r[2], r[3], r[0], r[3]); I.push(i, i + 1, i + 2, i, i + 2, i + 3); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(Float32Array.from(p), 3)); g.setAttribute('normal', new THREE.BufferAttribute(Float32Array.from(n), 3)); g.setAttribute('uv', new THREE.BufferAttribute(Float32Array.from(t), 2)); g.setIndex(new THREE.BufferAttribute(Uint32Array.from(I), 1)); g.computeBoundingSphere(); const m = new THREE.Mesh(g, { name: mat0 }); m.name = mat0 + ' ' + name; m.matrixAutoUpdate = false; scene.add(m); }
return { put, boards };
}
