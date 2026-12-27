// Construction kit: materials, atlas lookups, rooftop props. Everything appends to a chunk context.
import { Geo, mat, lin, shade } from './geo.js'; import { roomIn } from './over.js'; import { felled } from './stalls.js';
import { LAYER as L } from './layers.js';
import RECTS from '../../assets/textures/signs_old.json';

export const rng = (seed) => { let s = seed | 0; const f = () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; f.r = (a, b) => a + (b - a) * f(); f.i = (n) => (f() * n) | 0; f.pick = (a) => a[(f() * a.length) | 0]; f.chance = (p) => f() < p; return f; };

/** Picks from a list, but not what the last calls gave: neighbours get different shop names. Squares that lie side by side (cx, cz) prefer different thirds of a long list, so the next street has other names than this one. keep: how many to remember. */
export const fresh = (cx = 0, cz = 0, keep = 36) => { const last = [], own = rng(cx * 7919 + cz * 104729 + 5), g = ((cx + 2 * cz) % 3 + 3) % 3; return (r, L) => { r(); const big = L.length > 40; let i = 0, v; for (let t = 0; t < 24; t++) { i = (own() * L.length) | 0; if (big && t < 16 && i % 3 !== g) continue; v = L[i]; if (!last.includes(v)) break; } v = L[i]; last.push(v); while (last.length > Math.min(keep, L.length * 0.7)) last.shift(); return v; }; };

const cellR = (i, c, r, e) => { const a = i % c, b = (i / c) | 0; return [a / c + e, (b + 1) / r - e, (a + 1) / c - e, b / r + e]; };
export const WIN = (i) => cellR(i, 8, 5, 0.0012);
export const GRL = (i) => cellR(i, 4, 2, 0.003);
export const LEAF = (i) => cellR(i, 4, 4, 0.004);
export const CLOTH = (i) => cellR(i, 4, 4, 0.0012);
export const SIGN = (n) => { const r = RECTS[n], e = 1.5; return [(r[0] + e) / 4096, (r[1] + r[3] - e) / 5120, (r[0] + r[2] - e) / 4096, (r[1] + e) / 5120]; };
export const SHOPS = Object.keys(RECTS).slice(0, 24);

export const K = {
  cast: mat(L.cast, [1, 1, 1], { dirt: 0.55 }), castClean: mat(L.cast, [1.08, 1.07, 1.05], { dirt: 0.25 }), roof: mat(L.roof, [1, 1, 1], { dirt: 0.35 }), brick: mat(L.brick, [1, 1, 1], { dirt: 0.45 }),
  tin: mat(L.tin, '#e8edf0', { metal: 0.35, dirt: 0.35 }), tinRust: mat(L.tin, '#c9b9a8', { metal: 0.25, dirt: 0.7 }), tinGreen: mat(L.tin, '#3f8f6c', { metal: 0.1, dirt: 0.3 }), tinBlue: mat(L.tin, '#4d86b8', { metal: 0.1, dirt: 0.4 }),
  planks: mat(L.planks, [1, 1, 1], { dirt: 0.3 }), mosaic: mat(L.mosaic, [1, 1, 1], { dirt: 0.25 }), paving: mat(L.paving, [1, 1, 1], { dirt: 0.5 }), asphalt: mat(L.asphalt, [1, 1, 1], { dirt: 0.3 }), soil: mat(L.soil, [1, 1, 1], { dirt: 0.2 }),
  steel: mat(L.metal, '#9aa0a3', { rough: 0.9, metal: 0.55, dirt: 0.3 }), dark: mat(L.metal, '#2f3437', { rough: 1.1, metal: 0.3, dirt: 0.3 }), rust: mat(L.metal, '#8a5a3c', { rough: 1.5, metal: 0.15, dirt: 0.5 }), rebar: mat(L.metal, '#6e4a36', { rough: 1.6, metal: 0.2, dirt: 0.5 }), white: mat(L.metal, '#e6e4dd', { rough: 1.0, dirt: 0.35 }),
  black: mat(L.smooth, '#1d1f21', { rough: 1.0, dirt: 0.25 }), blue: mat(L.smooth, '#1f62a8', { dirt: 0.25 }), green: mat(L.smooth, '#23694a', { dirt: 0.25 }), pinkT: mat(L.smooth, '#b98592', { dirt: 0.3 }), pvc: mat(L.smooth, '#d6d4cb', { dirt: 0.4 }), red: mat(L.smooth, '#b8282c', { dirt: 0.2 }), yellow: mat(L.smooth, '#e6ae1c', { dirt: 0.2 }), orange: mat(L.smooth, '#d8662a', { dirt: 0.25 }),
  clay: mat(L.smooth, '#a65c3c', { rough: 2, dirt: 0.5 }), bamboo: mat(L.bamboo, [1, 1, 1], { dirt: 0.25 }), wood: mat(L.planks, '#c79f74', { dirt: 0.3 }), fabric: mat(L.fabric, '#c8452f', { dirt: 0.2 }), bark: mat(L.fabric, '#776b5d', { rough: 1.7, dirt: 0.6 }),
  statile: mat(L.statile, [1, 1, 1], { dirt: 0.35 }), rib: mat(L.steelrib, [1, 1, 1], { metal: 0.55, dirt: 0.12 }), lime: mat(L.smooth, '#c8ff1a', { dirt: 0 }),
  plaster: (c, d = 0.6) => mat(L.plaster, c, { dirt: d }), paint: (c, o = {}) => mat(L.metal, c, { rough: 1, metal: 0.1, dirt: 0.3, ...o }), plastic: (c, o = {}) => mat(L.smooth, c, { dirt: 0.2, ...o }),
};
export { mat, lin, shade };
const W1 = mat(0, [1, 1, 1]);

/** One street chunk: a builder per material, all sharing a frame. */
export class Ctx {
  /** cap: how many corners there is room for at the start (it grows by itself): a landmark's cell needs few, a street square many. */
  constructor(cap = 8192) { this.u = new Geo('uber', cap); this.w = new Geo('atlas', cap >> 2); this.s = new Geo('atlas', 256); this.g = new Geo('atlas', cap >> 3); this.l = new Geo('leaf', cap >> 3); this.base = this.u; this.p = new Geo('uber', cap >> 1); this.c = this.cloth = null; this.all = [this.u, this.p, this.w, this.s, this.g, this.l]; for (const a of this.all) if (a.kind !== 'uber') a.setMat(W1); }
  /** Send small props to a second mesh that is only drawn nearby. Returns the previous setting. */
  fine(on) { const was = this.u === this.p, m = this.u.m; this.u = on ? this.p : this.base; this.u.m = m; return was; }
  /** small(1) ... small(0): what is built in between is drawn only close by (2: up to the middle distance). Returns the previous setting. */
  small(k = 1) { const o = this.base.small(k); this.p.small(k); return o; }
  frame(x, y, z, yaw = 0) { this.u.frame(x, y, z, yaw); return this.sync(); }
  frameUN(o, u, n) { this.u.frameUN(o, u, n); return this.sync(); }
  sync() { for (const a of this.all) a.m = this.u.m; return this; }
  push() { this.sv ??= []; this.sv.push(this.u.m); return this; }
  pop() { this.u.m = this.sv.pop(); return this.sync(); }
  at(x, y, z, yaw = 0) { this.u.translate(x, y, z); if (yaw) this.u.rotY(yaw); return this.sync(); }
  rx(t) { this.u.rotX(t); return this.sync(); } rz(t) { this.u.rotZ(t); return this.sync(); } ry(t) { this.u.rotY(t); return this.sync(); }
  tint(g, c, ao = 1) { g.setMat({ ...W1, c, ao }); return g; }
}

// ------------------------------------------------------------------ wires
export class Wires {
  constructor() { this.seg = []; }
  line(a, b, r = 0.012, c = 0) { this.seg.push([a, b, r, c]); }
  sag(a, b, sag, r = 0.012, n = 10, c = 0) { let p = a; for (let i = 1; i <= n; i++) { const t = i / n, q = [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - 4 * sag * t * (1 - t), a[2] + (b[2] - a[2]) * t]; this.seg.push([p, q, r, c]); p = q; } }
}

// ------------------------------------------------------------------ foliage
/** Which corners of raw arrays belong to the stem or a branch of a plant: told by the material. */
export function stems(R) { const g = new Geo('uber', 8), Q = STEM.map(c => { g.setMat(mat(L.fabric, c)); return [g.cr, g.cg, g.cb]; }); return (i) => (R.X[i * 4] & 63) === L.fabric && Q.some(c => R.C[i * 4] === c[0] && R.C[i * 4 + 1] === c[1] && R.C[i * 4 + 2] === c[2]); }
export const STEM = ['#776b5d', '#7d7264', '#7f8a4c'];
/** Blob of leaf cards with outward normals. */
export function foliage(C, x, y, z, rad, n, cell, R, { flat = 0.8, size = 0.9, sway = 1, tint = [1, 1, 1] } = {}) {
  const g = C.l, r = LEAF(cell), m = g.m; g.sway = sway; g.grow(n * 4, n * 6);
  for (let i = 0; i < n; i++) {
    const a = R() * 6.2832, b = Math.acos(1 - 2 * R()), d = Math.cbrt(0.25 + 0.75 * R()); const ox = Math.sin(b) * Math.cos(a) * d, oy = Math.cos(b) * d * flat, oz = Math.sin(b) * Math.sin(a) * d;
    const s = rad * size * (0.75 + R() * 0.5), t = R() * 6.28, p = (R() - 0.5) * 1.5, ct = Math.cos(t), st = Math.sin(t), cp = Math.cos(p), sp = Math.sin(p);
    const ux = ct, uz = st, vx = -st * sp, vy = cp, vz = ct * sp; let nx = ox * 1.3, ny = oy + 0.55, nz = oz * 1.3; const l = Math.hypot(nx, ny, nz); nx /= l; ny /= l; nz /= l;
    const k = 0.62 + 0.38 * R(); g.setMat({ ...W1, c: [tint[0] * k, tint[1] * k, tint[2] * k], ao: 0.45 + 0.55 * Math.min(1, d * 0.7 + 0.35 * (oy + 0.5)) });
    const X = x + ox * rad, Y = y + oy * rad, Z = z + oz * rad, h = s * 0.5; const V = (a, b, u, v) => g.v(X + ux * a + vx * b, Y + vy * b, Z + uz * a + vz * b, nx, ny, nz, u, v);
    const q = V(-h, -h, r[0], r[1]); V(h, -h, r[2], r[1]); V(h, h, r[2], r[3]); V(-h, h, r[0], r[3]); g.tri(q, q + 1, q + 2); g.tri(q, q + 2, q + 3);
  }
}
const h01 = (k) => { const s = Math.sin(k) * 43758.5453; return s - Math.floor(s); };
/** Clipped hedge of the medians, drawn with the closed leaf cell 15. N: points along its front edge [x, z, nx, nz, top], n = towards the road; wid metres deep, from y0 up. Loose twigs break the straight edge. A bay is 0.68 m (phones: 1 m and more), about ten triangles. */
export function hedge(C, N, wid, y0, R, { D = 2, tint = [0.84, 0.86, 0.74], back = 0 } = {}) { /* back: seen from both sides, so it gets a second front */
  const sc = D > 1 ? 0.68 : 1, g = C.l, c = LEAF(15), e = 0.018, r = [c[0] + e, c[1] - e, c[2] - e, c[3] + e], sw = g.sway; g.sway = 0; const V = (h) => r[1] + (r[3] - r[1]) * Math.min(1, Math.max(0.12, h / sc)), rows = D > 1 && wid > 0.85 ? 2 : 1, X = N.map(([x, z, nx, nz, t]) => { const h = h01(x * 3.1 + z * 7.7), k = h01(x * 5.3 - z * 2.9), o = 0.12 * (h - 0.5); return { fx: x + nx * o, fz: z + nz * o, bx: x - nx * wid, bz: z - nz * wid, nx, nz, t: t + 0.14 * (k - 0.5), k }; });
  for (let i = 0; i < X.length - 1; i++) { const a = X[i], b = X[i + 1], s = 0.8 + 0.2 * a.k, u0 = a.k > 0.5 ? r[2] : r[0], u1 = a.k > 0.5 ? r[0] : r[2], M = (k, ao) => ({ ...W1, c: tint.map(v => v * s * k), ao }), lo = M(0.6, 0.4), hi = M(0.95, 0.95), top = M(1, 1), q = (p, f, y, u, v, nx, ny, nz, m) => { g.setMat(m); return g.v(p[f + 'x'], y, p[f + 'z'], nx, ny, nz, u, v); };
    g.grow(4 + rows * 4, 6 + rows * 6); let j = q(a, 'f', y0, u0, r[1], a.nx * 0.78, 0.35, a.nz * 0.78, lo); q(b, 'f', y0, u1, r[1], b.nx * 0.78, 0.35, b.nz * 0.78, lo); q(b, 'f', b.t, u1, V(b.t - y0), b.nx * 0.7, 0.6, b.nz * 0.7, hi); q(a, 'f', a.t, u0, V(a.t - y0), a.nx * 0.7, 0.6, a.nz * 0.7, hi); g.tri(j, j + 1, j + 2); g.tri(j, j + 2, j + 3);
    for (let k = 0; k < rows; k++) { const P = (p, t, y, u, v, n) => { g.setMat(top); return g.v(p.fx + (p.bx - p.fx) * t, y, p.fz + (p.bz - p.fz) * t, p.nx * n, 1 - n * 0.17, p.nz * n, u, v); }, t0 = k / rows, t1 = (k + 1) / rows, n0 = k ? 0 : 0.3, U0 = k ? u1 : u0, U1 = k ? u0 : u1, v1 = V(wid / rows), h0 = k ? 0.05 : 0, h1 = k + 1 < rows ? 0.05 : 0.03; j = P(a, t0, a.t + h0, U0, r[1], n0); P(b, t0, b.t + h0, U1, r[1], n0); P(b, t1, b.t + h1, U1, v1, 0); P(a, t1, a.t + h1, U0, v1, 0); g.tri(j, j + 1, j + 2); g.tri(j, j + 2, j + 3); }
    if (back) { g.grow(4, 6); j = q(b, 'b', y0, u0, r[1], b.nx * -0.78, 0.35, b.nz * -0.78, lo); q(a, 'b', y0, u1, r[1], a.nx * -0.78, 0.35, a.nz * -0.78, lo); q(a, 'b', a.t + 0.03, u1, V(a.t - y0), a.nx * -0.7, 0.6, a.nz * -0.7, hi); q(b, 'b', b.t + 0.03, u0, V(b.t - y0), b.nx * -0.7, 0.6, b.nz * -0.7, hi); g.tri(j, j + 1, j + 2); g.tri(j, j + 2, j + 3); }
    if (D > 1 || i % 2) { const t = R(); foliage(C, a.fx + (b.fx - a.fx) * t - a.nx * 0.14, a.t + 0.02, a.fz + (b.fz - a.fz) * t - a.nz * 0.14, D > 1 ? 0.22 : 0.27, D > 1 ? 2 : 1, a.k < 0.6 ? 1 : a.k < 0.8 ? 8 : 11, R, { size: 1.4, flat: 0.45, sway: 0.5, tint }); } }
  g.sway = sw;
}
/** Crossed upright cards: grass, small plants. */
export function tuft(C, x, y, z, w, h, cell, R, n = 3, sway = 1) {
  const g = C.l, r = LEAF(cell); g.sway = sway; const t0 = R() * 3.14;
  for (let i = 0; i < n; i++) { const t = t0 + i * Math.PI / n, c = Math.cos(t) * w / 2, s = Math.sin(t) * w / 2, k = 0.8 + R() * 0.3; g.grow(4, 6); g.setMat({ ...W1, c: [k, k, k], ao: 0.6 }); g.sway = 0; const q = g.v(x - c, y, z - s, 0, 1, 0, r[0], r[1]); g.v(x + c, y, z + s, 0, 1, 0, r[2], r[1]); g.setMat({ ...W1, c: [k, k, k], ao: 1 }); g.sway = sway; g.v(x + c, y + h, z + s, 0, 1, 0, r[2], r[3]); g.v(x - c, y + h, z - s, 0, 1, 0, r[0], r[3]); g.tri(q, q + 1, q + 2); g.tri(q, q + 2, q + 3); }
}
/** Arching frond (banana, palm). */
export function frond(C, x, y, z, yaw, len, wid, lift, droop, cell, R) {
  const g = C.l, r = LEAF(cell), n = 4, c = Math.cos(yaw), s = Math.sin(yaw); g.grow((n + 1) * 2, n * 6); const k = 0.8 + R() * 0.3; let a0 = lift, px = 0, py = 0, q0 = g.n;
  for (let i = 0; i <= n; i++) { const t = i / n, X = x + c * px, Z = z + s * px; g.sway = t * 1.4; g.setMat({ ...W1, c: [k, k, k], ao: 0.6 + 0.4 * t }); const nx = -Math.sin(a0) * c, ny = Math.cos(a0), nz = -Math.sin(a0) * s; g.v(X - s * wid / 2, y + py, Z + c * wid / 2, nx, Math.max(0.3, ny), nz, r[0], r[1] + (r[3] - r[1]) * t); g.v(X + s * wid / 2, y + py, Z - c * wid / 2, nx, Math.max(0.3, ny), nz, r[2], r[1] + (r[3] - r[1]) * t); px += Math.cos(a0) * len / n; py += Math.sin(a0) * len / n; a0 -= droop / n; }
  for (let i = 0; i < n; i++) { const a = q0 + i * 2; g.tri(a, a + 1, a + 3); g.tri(a, a + 3, a + 2); }
}
/** Cells of the leaf sheet meant for crowns: 0 long, 8 round, 10 thin and dry, 11 feathery. 1 and the flowering ones are for bushes. */
export const crown = (cell, R) => (cell === 1 ? 8 : cell === 11 && R() < 0.35 ? 8 : cell);
/** A tree a vehicle can knock over (stalls.js). */
export const tree = (C, x, y, z, h, R, o) => felled(C, x, y, z, h, () => grow(C, x, y, z, h, R, o));
function grow(C, x, y, z, h, R, { cell = 11, spread = 1, D = 2 } = {}) {
  const few = D < 2 && C.light; /* a phone in the joined regions: fewer, larger cards that cover as much, thinner branches with three sides. 150 triangles instead of 260 */
  { const q = roomIn(C.u.m, x, z, h, h * 0.62 * spread); h = q[0]; spread *= q[1]; } /* beside a flyover narrow, under one low: over.js */
  cell = crown(cell, R); const u = C.u; u.setMat(K.bark); const tx = (R() - 0.5) * 0.8, tz = (R() - 0.5) * 0.8, hb = h * 0.42; u.rod([x, y, z], [x + tx, y + hb, z + tz], 0.17 * h / 7, few ? 5 : 7, 0.12 * h / 7);
  const n = 5 + R.i(3); for (let i = 0; i < n; i++) { const a = i / n * 6.283 + R() * 0.7, d = h * (0.22 + R() * 0.16) * spread, e = [x + tx + Math.cos(a) * d, y + hb + h * (0.16 + R() * 0.30), z + tz + Math.sin(a) * d]; u.rod([x + tx, y + hb - 0.1, z + tz], e, 0.07 * h / 7, few ? 3 : 5, 0.03); foliage(C, e[0], e[1] + 0.2, e[2], h * (0.20 + R() * 0.06) * spread, D > 1 ? 30 : few ? 8 : 13, cell !== 6 && R() < 0.10 ? 10 : cell, R, { size: D > 1 ? 0.92 : few ? 1.46 : 1.15 }); }
  foliage(C, x + tx, y + h * 0.86, z + tz, h * 0.22 * spread, D > 1 ? 32 : few ? 9 : 14, cell, R, { size: D > 1 ? 0.92 : few ? 1.43 : 1.15 });
}
export const palm = (C, x, y, z, h, R, D) => felled(C, x, y, z, h, () => growPalm(C, x, y, z, h, R, D));
function growPalm(C, x, y, z, h, R, D = 2) { h = roomIn(C.u.m, x, z, h, 0.5)[0]; const u = C.u; u.setMat(K.bark); const lx = (R() - 0.5) * 1.6, lz = (R() - 0.5) * 1.6; let p = [x, y, z]; for (let i = 1; i <= 5; i++) { const t = i / 5, q = [x + lx * t * t, y + h * t, z + lz * t * t]; u.rod(p, q, 0.15 - 0.05 * (t - 0.2), D < 2 && C.light ? 4 : 7, 0.15 - 0.05 * t); p = q; } const n = D > 1 ? 17 : 13; for (let i = 0; i < n; i++) frond(C, p[0], p[1], p[2], i / n * 6.283 + R() * 0.3, 3.3 + R() * 0.8, 0.78, 0.95 - (i % 4) * 0.45, 2.1, 3, R); }
export function banana(C, x, y, z, h, R) { h = roomIn(C.u.m, x, z, h, 0.5)[0]; const u = C.u; u.setMat(mat(L.fabric, '#7f8a4c', { rough: 1.6, dirt: 0.9 })); u.rod([x, y, z], [x, y + h * 0.55, z], 0.03 + h * 0.027, 8, 0.02 + h * 0.018); const n = 7; for (let i = 0; i < n; i++) frond(C, x, y + h * 0.52, z, i / n * 6.283 + R() * 0.5, h * (0.62 + R() * 0.2), h * 0.26, 1.15 - R() * 0.4, 1.7, 2, R); }

const POTC = ['#a65c3c', '#b06a48', '#8d4a30', '#2d6ea5', '#c9b896', '#3c7a53', '#d9d5c9', '#c23b33'];
/** Potted plant. kind picks the greenery. */
export function pot(C, x, y, z, R, { s = 1, kind = -1, D = 2 } = {}) {
  const u = C.u, r = 0.19 * s, h = 0.32 * s; u.setMat(mat(L.smooth, R.pick(POTC), { rough: 1.8, dirt: 0.6 })); const sg = D > 1 ? 12 : 8;
  u.lathe(x, y, z, [[r * 0.68, 0], [r * 0.95, h * 0.82], [r * 1.12, h * 0.84], [r * 1.12, h], [r * 0.96, h]], sg, true); u.setMat(K.soil); u.cyl(x, y + h * 0.9, z, r * 0.96, r * 0.96, 0.001, sg, 't');
  const k = kind < 0 ? R.pick([1, 1, 4, 5, 5, 9, 12, 13, 7, 13, 2]) : kind, t = y + h;
  if (k === 7) tuft(C, x, t - 0.03, z, 0.6 * s, 0.6 * s, 7, R, 3); else if (k === 2) banana(C, x, t - 0.05, z, 1.5 * s, R); else foliage(C, x, t + 0.24 * s, z, 0.33 * s, D > 1 ? 13 : 9, k, R, { size: 1.25, flat: 0.9 });
}
/** Half oil-drum planter with a shrub or small fruit tree. */
export function drum(C, x, y, z, R, { D = 2, big = true } = {}) {
  const u = C.u, c = R.pick(['#2f6fa8', '#b13a30', '#3e7d52', '#d0a02c', '#7d8a8f']); u.setMat(K.paint(c, { dirt: 0.8 })); const sg = D > 1 ? 14 : 9; u.lathe(x, y, z, [[0.29, 0], [0.29, 0.2], [0.305, 0.215], [0.29, 0.23], [0.29, 0.44], [0.305, 0.45], [0.28, 0.46]], sg, true); u.setMat(K.soil); u.cyl(x, y + 0.40, z, 0.28, 0.28, 0.001, sg, 't');
  if (big) { const h = 1.1 + R() * 0.9; u.setMat(K.bark); u.rod([x, y + 0.4, z], [x + (R() - 0.5) * 0.2, y + 0.4 + h * 0.6, z + (R() - 0.5) * 0.2], 0.028, 5, 0.018); const cl = R.pick([0, 13, 1, 9, 4]); foliage(C, x, y + 0.45 + h * 0.8, z, 0.58, D > 1 ? 22 : 11, cl, R, { size: 0.95 }); } else foliage(C, x, y + 0.66, z, 0.42, D > 1 ? 13 : 7, R.pick([5, 4, 12, 1]), R, { size: 1.05 });
}

// ------------------------------------------------------------------ roof props (local frame: y = 0 is the roof)
export function waterTank(C, x, y, z, r, h, m, D = 2) {
  if (D < 1) { C.u.setMat(m); C.u.lathe(x, y, z, [[r, 0], [r, h * 0.78], [r * 0.6, h * 0.92], [0.01, h]], 8); return; } // far roofs: forty triangles
  const u = C.u, sg = D > 1 ? 20 : 11, n = D > 1 ? 7 : 3, p = [[r * 0.97, 0]]; const bh = h * 0.80;
  for (let i = 0; i < n; i++) { const a = bh * i / n, b = bh * (i + 1) / n, q = (b - a); p.push([r, a + q * 0.12], [r, a + q * 0.62], [r * 0.955, a + q * 0.74], [r * 0.955, a + q * 0.90]); }
  p.push([r, bh], [r * 0.93, bh + h * 0.05], [r * 0.60, bh + h * 0.115], [r * 0.36, bh + h * 0.13]); u.setMat(m); u.lathe(x, y, z, p, sg); u.lathe(x, y + bh + h * 0.12, z, [[r * 0.36, 0], [r * 0.37, h * 0.05], [r * 0.32, h * 0.075], [0.001, h * 0.085]], sg, true);
  u.setMat(K.pvc); u.rod([x + r + 0.03, y, z], [x + r + 0.03, y + h * 0.86, z], 0.022, 6);
}
export function slabStand(C, x, z, w, d, h, R) { const u = C.u; u.setMat(K.cast); for (const a of [-1, 1]) for (const b of [-1, 1]) u.cbox(x + a * (w / 2 - 0.16), h / 2, z + b * (d / 2 - 0.16), 0.26, h, 0.26, 'xXzZ'); u.box(x - w / 2, h, z - d / 2, x + w / 2, h + 0.16, z + d / 2); }
export function ladder(C, a, b, w = 0.4) { const u = C.u; u.setMat(K.rust); const L0 = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]), n = Math.floor(L0 / 0.3); const dx = b[0] - a[0], dz = b[2] - a[2]; const l = Math.hypot(dx, dz) || 1; const sx = l > 0.02 ? -dz / l * w / 2 : w / 2, sz = l > 0.02 ? dx / l * w / 2 : 0; for (const s of [-1, 1]) u.rod([a[0] + sx * s, a[1], a[2] + sz * s], [b[0] + sx * s, b[1], b[2] + sz * s], 0.02, 5); for (let i = 1; i < n; i++) { const t = i / n, p = [a[0] + dx * t, a[1] + (b[1] - a[1]) * t, a[2] + dz * t]; u.rod([p[0] - sx, p[1], p[2] - sz], [p[0] + sx, p[1], p[2] + sz], 0.013, 4); } }
export function rebarStub(C, x, y, z, R, h = 0.7, D = 2) { const u = C.u; u.setMat(K.cast); u.cbox(x, y + h / 2, z, 0.32, h, 0.32, 'xXzZY'); u.setMat(K.rebar); const pts = D > 1 ? [[-1, -1], [0, -1], [1, -1], [1, 0], [1, 1], [0, 1], [-1, 1], [-1, 0]] : [[-1, -1], [1, -1], [1, 1], [-1, 1]]; for (const [a, b] of pts) { const l = 0.7 + R() * 0.7; u.rod([x + a * 0.11, y + h, z + b * 0.11], [x + a * (0.11 + R() * 0.08), y + h + l, z + b * (0.11 + R() * 0.08)], 0.011, 4); } }
export function acUnit(C, x, y, z, yaw, stand = true) { C.push().at(x, y, z, yaw); const u = C.u, h0 = stand ? 0.12 : 0; u.setMat(K.white); u.box(-0.42, h0, -0.16, 0.42, h0 + 0.58, 0.16, 'xXYyz'); C.tint(C.w, [1, 1, 1]); C.w.wallUV(-0.42, h0, 0.42, h0 + 0.58, 0.161, WIN(20)); if (stand) { u.setMat(K.rust); u.box(-0.36, 0, -0.18, -0.30, h0, 0.18, 'xXzZ'); u.box(0.30, 0, -0.18, 0.36, h0, 0.18, 'xXzZ'); } C.pop(); }
export function turbine(C, x, y, z, D = 2) { const u = C.u; u.setMat(K.steel); u.cyl(x, y, z, 0.17, 0.15, 0.28, 12, ''); const n = D > 1 ? 16 : 10; u.setMat(mat(L.metal, '#c9cfd2', { rough: 0.6, metal: 0.8, dirt: 0.15 })); for (let i = 0; i < n; i++) { const a = i / n * 6.283, b = a + 0.55; const P = (t, q) => { const r = 0.24 * Math.sin(0.35 + t * 2.45); return [x + Math.cos(q) * r, y + 0.28 + t * 0.36, z + Math.sin(q) * r]; }; for (let k = 0; k < 3; k++) { const t0 = k / 3, t1 = (k + 1) / 3; const A = P(t0, a), B0 = P(t0, b), C1 = P(t1, b), D1 = P(t1, a); const nn = [Math.cos(a + 0.6), 0.2, Math.sin(a + 0.6)]; u.quad(B0, A, D1, C1, nn, [0, 0], [0.1, 0], [0.1, 0.12], [0, 0.12]); } } u.cyl(x, y + 0.62, z, 0.10, 0.02, 0.05, 10, 't'); }
export function ventPipe(C, x, y, z, h, r = 0.055) { const u = C.u; u.setMat(K.pvc); u.cyl(x, y, z, r, r, h, 8, ''); u.cyl(x, y + h - 0.02, z, r * 1.9, r * 0.4, 0.09, 8, 't'); }
export function dish(C, x, y, z, yaw, s = 1) { const u = C.u; u.setMat(K.steel); u.rod([x, y, z], [x, y + 0.7 * s, z], 0.025, 6); C.push().at(x, y + 0.75 * s, z, yaw); C.rx(-0.9); u.setMat(K.white); const p = []; for (let i = 0; i <= 5; i++) { const r = i / 5 * 0.42 * s; p.push([Math.max(r, 0.001), r * r * 0.75 / s]); } u.lathe(0, 0, 0, p, 16); u.lathe(0, -0.012, 0, p.slice().reverse(), 16); u.setMat(K.dark); u.rod([0, 0.02, 0.38 * s], [0, 0.42 * s, 0.02], 0.012, 4); u.cbox(0, 0.43 * s, 0, 0.07, 0.10, 0.07); C.pop(); }
export function yagi(C, x, y, z, h, yaw) { const u = C.u; u.setMat(K.bamboo); u.rod([x, y, z], [x, y + h, z], 0.028, 6, 0.02); C.push().at(x, y + h - 0.1, z, yaw); u.setMat(K.steel); u.rod([-0.7, 0, 0], [0.7, 0, 0], 0.011, 4); for (let i = 0; i < 7; i++) { const l = 0.34 - i * 0.028; u.rod([-0.62 + i * 0.2, 0, -l], [-0.62 + i * 0.2, 0, l], 0.007, 3); } C.pop(); }
export function solar(C, x, y, z, yaw, nx = 3, nz = 2, D = 2) { C.push().at(x, y, z, yaw); const u = C.u, w = 1.0, h = 1.64, tilt = 0.38; u.setMat(K.steel); const dy = Math.sin(tilt) * h * nz, dz = Math.cos(tilt) * h * nz; for (let i = 0; i <= nx; i++) { const X = (i - nx / 2) * w; u.rod([X, 0, dz / 2], [X, 0.25, dz / 2], 0.025, 5); u.rod([X, 0, -dz / 2], [X, 0.25 + dy, -dz / 2], 0.025, 5); u.rod([X, 0.23, dz / 2], [X, 0.23 + dy, -dz / 2], 0.022, 4); } C.at(0, 0.27 + dy / 2, 0); C.rx(tilt - Math.PI / 2); C.tint(C.w, [1, 1, 1]); for (let i = 0; i < nx; i++) for (let j = 0; j < nz; j++) { const X = (i - nx / 2) * w, Y = (j - nz / 2) * h; C.w.wallUV(X + 0.012, Y + 0.012, X + w - 0.012, Y + h - 0.012, 0.02, WIN(28)); } u.setMat(K.white); u.box(-nx / 2 * w, -nz / 2 * h, -0.02, nx / 2 * w, nz / 2 * h, 0.012, 'xXyYz'); C.pop(); }
export function cellTower(C, x, y, z, h, D = 2) {
  const u = C.u, w0 = 0.75, w1 = 0.32, n = Math.round(h / 1.5); const W = (t) => w0 + (w1 - w0) * t; const c = [[-1, -1], [1, -1], [1, 1], [-1, 1]];
  for (let i = 0; i < n; i++) { u.setMat(K.paint(((i / 2) | 0) % 2 ? '#e8e4dc' : '#c23a2e', { dirt: 0.3 })); const a = W(i / n), b = W((i + 1) / n), ya = y + h * i / n, yb = y + h * (i + 1) / n; for (let k = 0; k < 4; k++) { const p = c[k], q = c[(k + 1) % 4]; u.rod([x + p[0] * a, ya, z + p[1] * a], [x + p[0] * b, yb, z + p[1] * b], 0.036, 4); u.rod([x + p[0] * a, ya, z + p[1] * a], [x + q[0] * b, yb, z + q[1] * b], 0.018, 3); u.rod([x + p[0] * b, yb, z + p[1] * b], [x + q[0] * b, yb, z + q[1] * b], 0.018, 3); } }
  u.setMat(K.white); for (let k = 0; k < 3; k++) { const a = k * 2.094 + 0.4, X = x + Math.cos(a) * 0.75, Z = z + Math.sin(a) * 0.75; for (const hh of [h - 1.0, h - 3.2]) { C.push().at(X, y + hh, Z, -a + Math.PI / 2); u.cbox(0, 0.75, 0, 0.26, 1.5, 0.12); C.pop(); u.rod([x, y + hh + 0.75, z], [X, y + hh + 0.75, Z], 0.025, 4); } } if (D > 1) for (const [a, hh] of [[0.2, h - 5], [2.6, h - 6]]) { C.push().at(x + Math.cos(a) * 0.62, y + hh, z + Math.sin(a) * 0.62, -a + Math.PI / 2); C.rx(Math.PI / 2); u.lathe(0, 0, 0, [[0.42, -0.24], [0.42, 0], [0.001, 0.05]], 14, true); C.pop(); } u.setMat(K.red); u.cyl(x, y + h, z, 0.05, 0.05, 0.16, 6);
}
/** Steel-truss billboard. Local: face looks +Z, bottom at y0. */
export function billboard(C, x, y, z, yaw, w, h, y0, rect, { back = true, lights = true } = {}) {
  C.push().at(x, y, z, yaw); const u = C.u; u.setMat(K.dark); const n = Math.max(2, Math.round(w / 2.6));
  for (let i = 0; i <= n; i++) { const X = -w / 2 + 0.2 + (w - 0.4) * i / n; u.rod([X, 0, -0.18], [X, y0 + h, -0.18], 0.055, 6); if (back) { u.rod([X, 0, -1.7], [X, y0 + h * 0.75, -0.2], 0.04, 5); u.rod([X, y0 * 0.6, -0.95], [X, y0 * 0.6, -0.18], 0.03, 4); } if (i < n) { const X2 = -w / 2 + 0.2 + (w - 0.4) * (i + 1) / n; u.rod([X, 0.1, -0.18], [X2, y0, -0.18], 0.028, 4); u.rod([X2, 0.1, -0.18], [X, y0, -0.18], 0.028, 4); } }
  for (let j = 0; j <= 3; j++) u.rod([-w / 2, y0 + h * j / 3, -0.14], [w / 2, y0 + h * j / 3, -0.14], 0.032, 4); u.setMat(K.paint('#6d7478')); u.box(-w / 2, y0, -0.08, w / 2, y0 + h, -0.01, 'xXyYz'); C.tint(C.s, [1, 1, 1]); C.s.wallUV(-w / 2, y0, w / 2, y0 + h, 0, rect);
  u.setMat(K.white); u.box(-w / 2 - 0.05, y0 - 0.05, -0.02, w / 2 + 0.05, y0, 0.03); u.box(-w / 2 - 0.05, y0 + h, -0.02, w / 2 + 0.05, y0 + h + 0.05, 0.03); u.box(-w / 2 - 0.05, y0, -0.02, -w / 2, y0 + h, 0.03); u.box(w / 2, y0, -0.02, w / 2 + 0.05, y0 + h, 0.03);
  if (lights) for (let i = 0; i < n; i++) { const X = -w / 2 + w * (i + 0.5) / n; u.setMat(K.dark); u.rod([X, y0 + h, 0], [X, y0 + h + 0.35, 0.75], 0.016, 4); u.cbox(X, y0 + h + 0.32, 0.8, 0.34, 0.07, 0.16); } C.pop();
}
/** Stair-head room (chilekotha). Door faces +Z local. */
export function stairhead(C, x, y, z, yaw, w, d, h, wall, R, D = 2) {
  C.push().at(x, y, z, yaw); const u = C.u; u.setMat(wall); u.box(-w / 2, 0, -d / 2, w / 2, h, d / 2, 'xXzZ'); u.setMat(K.cast); u.box(-w / 2 - 0.35, h, -d / 2 - 0.35, w / 2 + 0.35, h + 0.16, d / 2 + 0.35); u.box(-w / 2 + 0.15, h - 0.72, d / 2, -w / 2 + 1.75, h - 0.64, d / 2 + 0.6);
  C.tint(C.w, [1, 1, 1]); C.w.wallUV(-w / 2 + 0.4, 0, -w / 2 + 1.45, 2.05, d / 2 + 0.02, WIN(24 + R.i(2))); if (w > 3) C.w.wallUV(w / 2 - 1.7, 0.95, w / 2 - 0.5, 2.05, d / 2 + 0.02, WIN(R.i(6)));
  C.push().at(w / 2, 0, 0, Math.PI / 2); C.w.wallUV(-0.6, 1.0, 0.6, 2.0, 0.02, WIN(19)); C.pop(); u.setMat(K.pvc); u.rod([w / 2 + 0.06, 0, d / 2 - 0.4], [w / 2 + 0.06, h + 0.5, d / 2 - 0.4], 0.04, 6);
  if (R.chance(0.75)) waterTank(C, R.r(-0.5, 0.5), h + 0.16, -d * 0.12, 0.62, 1.35, R.pick([K.black, K.black, K.blue, K.pinkT]), D); if (R.chance(0.5)) yagi(C, -w / 2 + 0.3, h + 0.16, d / 2 - 0.2, 2.6, R() * 3); C.pop();
}
export function brickStack(C, x, y, z, yaw, a = 6, b = 4, c = 5) { C.push().at(x, y, z, yaw); C.u.setMat(mat(L.brick, [1.05, 0.95, 0.9], { dirt: 0.2 })); C.u.cbox(0, c * 0.04, 0, a * 0.25, c * 0.08, b * 0.125); C.u.cbox(-0.15, c * 0.08 + 0.08, 0.05, a * 0.16, 0.16, b * 0.10); C.pop(); }
export function chair(C, x, y, z, yaw, m) { C.push().at(x, y, z, yaw); const u = C.u; u.setMat(m); u.cbox(0, 0.42, 0, 0.44, 0.035, 0.42); u.push().translate(0, 0.44, -0.2).rotX(0.2); u.box(-0.21, 0, -0.015, 0.21, 0.42, 0.015); u.pop(); for (const a of [-1, 1]) { for (const b of [-1, 1]) u.rod([a * 0.19, 0.42, b * 0.18], [a * 0.23, 0, b * 0.22], 0.02, 5); u.box(a * 0.21 - 0.02, 0.62, -0.18, a * 0.21 + 0.02, 0.65, 0.16); u.rod([a * 0.21, 0.42, 0.15], [a * 0.21, 0.62, 0.15], 0.016, 4); } C.pop(); }
export function pipeRun(C, pts, r, m) { const u = C.u; u.setMat(m); for (let i = 0; i < pts.length - 1; i++) { u.rod(pts[i], pts[i + 1], r, 7); u.cbox(...pts[i + 1], r * 2.5, r * 2.5, r * 2.5); } }
/** Railing panel run using the alpha atlas; local x along, faces +Z. */
export function rail(C, x0, x1, y, h, z, cell, tint = [1, 1, 1]) { const r = GRL(cell), n = Math.max(1, Math.round((x1 - x0) / h)); C.tint(C.g, tint); for (let i = 0; i < n; i++) C.g.wallUV(x0 + (x1 - x0) * i / n, y, x0 + (x1 - x0) * (i + 1) / n, y + h, z, r); }
const FLAGC = ['#d8263c', '#f3b81c', '#1c9a62', '#2566c4', '#f3efe2', '#e2662a', '#b0308a'].map(c => mat(L.fabric, c, { dirt: 0.15 }));
/** Paper pennants on a string between two world points. */
export function bunting(C, a, b, sag, sp = 0.42, sz = 0.30) {
  const f = C.fine(true), u = C.u; C.frame(0, 0, 0); const Ln = Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]), n = Math.floor(Ln / sp); const at = (t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t - 4 * sag * t * (1 - t), a[2] + (b[2] - a[2]) * t]; C.wires?.sag(a, b, sag, 0.008, 14); const dx = (b[0] - a[0]) / Ln, dz = (b[2] - a[2]) / Ln;
  for (let i = 1; i < n; i++) { const p = at(i / n), h = sz * 0.5, w = 0.05 * Math.sin(i * 2.7); u.setMat(FLAGC[i % FLAGC.length]); u.grow(6, 6); for (const s of [1, -1]) { const N0 = [-dz * s, 0.15, dx * s]; const A = u.v(p[0] - dx * h * s, p[1], p[2] - dz * h * s, ...N0, 0, 0), B = u.v(p[0] - dz * w, p[1] - sz * 1.25, p[2] + dx * w, ...N0, 0.5, 1), D0 = u.v(p[0] + dx * h * s, p[1], p[2] + dz * h * s, ...N0, 1, 0); u.tri(A, B, D0); } } C.fine(f);
}
/** Flat cloth hung as static dressing (balconies, far lines). */
export function hung(C, x, y, z, w, h, cell, k = 1) { const r = CLOTH(cell), g = (C.c ??= newCloth(C)); g.m = C.u.m; g.setMat({ ...W1, c: [k, k, k] }); g.wallUV(x - w / 2, y - h, x + w / 2, y, z + 0.03, [r[0], r[1], r[0] + (r[2] - r[0]) * Math.min(1, w / 1.2), r[3]]); }
function newCloth(C) { const g = new Geo('atlas', 256); C.all.push(g); C.cloth = g; return g; }
