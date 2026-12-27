// Shared by the landmark builders: collects meshes, things you can stand on and things you bump into.
import { Cells } from './cells.js'; import { mat } from './geo.js'; import { K } from './kit.js'; import { LAYER as L } from './layers.js';
export { mat, K, L };
/** Concrete of the metro, linear: plain and warm grey, as cast in steel forms. Not L.cast, whose board marks look like wooden planks from below. Always with rough: 2 (see FLYCON in flyover.js). */
export const METROCON = [0.43, 0.41, 0.37], metroCon = (dirt = 0.4, k = 1) => mat(L.smooth, METROCON.map(v => v * k), { dirt, rough: 2 }), metroDown = mat(L.smooth, [0.50, 0.58, 0.68], { dirt: 0.06, rough: 1.6 }); /* faces that look down: the light from the ground is brown, so the colour is cool */
export class Lm {
  constructor(out, names) { this.out = out; this.names = names; this.cells = new Cells(); this.V = []; this.I = []; this.lampP = []; }
  /** Local frame at a world point: x right, y up, -z forward along yaw. */
  at(x, z, yaw = 0, y = 0) { const C = this.cells.at(x, z); C.u = C.base; C.frame(x, y, z, yaw); this.C = C; this.f = [x, y, z, Math.cos(yaw), Math.sin(yaw)]; return C; }
  /** Local to world for the last frame. */
  w(x, y, z) { const f = this.f; return [f[0] + x * f[3] + z * f[4], f[1] + y, f[2] - x * f[4] + z * f[3]]; }
  /** Walkable quad from four world corners in order. */
  walk(a, b, c, d) { const i = this.V.length / 3; this.V.push(...a, ...b, ...c, ...d); this.I.push(i, i + 1, i + 2, i, i + 2, i + 3); }
  walkL(x0, z0, x1, z1, y0, y1 = y0) { this.walk(this.w(x0, y0, z0), this.w(x1, y0, z0), this.w(x1, y1, z1), this.w(x0, y1, z1)); }
  wall(a, b, y0, y1) { this.out.walls.push([a[0], a[2] ?? a[1], b[0], b[2] ?? b[1], y0, y1]); }
  wallL(x0, z0, x1, z1, y0, y1) { const a = this.w(x0, 0, z0), b = this.w(x1, 0, z1); this.out.walls.push([a[0], a[2], b[0], b[2], this.f[1] + y0, this.f[1] + y1]); }
  post(x, z, r, y0, y1) { const a = this.w(x, 0, z); this.out.circles.push([a[0], a[2], r, y0, y1]); }
  sign(name, x0, y0, x1, y1, z, glow = 0.8) { const r = this.names[name]; if (!r) return; const C = this.C; C.tint(C.s, [1, 1, 1], glow); C.s.wallUV(x0, y0, x1, y1, z, r); }
  /** Straight stair along local -z from (0, y0) to (len, y1): steps, side trusses, rails, canopy; walkable ramp and side walls. */
  stair({ x0, x1, z, dir, len, y0, y1, roof = null, truss = true, rail = true, under = true, legs = true }) {
    const C = this.C, u = C.u, n = Math.max(6, Math.round((y1 - y0) / 0.165)), dz = -dir * len / n, dy = (y1 - y0) / n, steel = mat(L.metal, '#aab2ae', { rough: 0.9, metal: 0.3, dirt: 0.35 }), tread = mat(L.metal, '#8b8f8e', { rough: 1.2, dirt: 0.5 }); u.setMat(tread);
    for (let i = 0; i < n; i++) { const za = z + dz * i, zb = za + dz, y = y0 + dy * (i + 1); u.box(x0, y - 0.05, Math.min(za, zb), x1, y, Math.max(za, zb), 'Yy' + (dir > 0 ? 'Z' : 'z')); } const z1 = z - dir * len; this.walkL(x0, z, x1, z1, y0, y1);
    for (const x of [x0, x1]) { const o = x === x0 ? -0.05 : 0.05, m = Math.max(4, Math.round(len / 1.8)); u.setMat(steel); u.rod([x + o, y0 - 0.12, z], [x + o, y1 - 0.12, z1], 0.09, 4); if (rail) { u.rod([x + o, y0 + 1.05, z], [x + o, y1 + 1.05, z1], 0.035, 5); u.rod([x + o, y0 + 0.55, z], [x + o, y1 + 0.55, z1], 0.02, 4); } for (let i = 0; i <= m; i++) { const t = i / m, zz = z + (z1 - z) * t, y = y0 + (y1 - y0) * t; if (rail) u.rod([x + o, y, zz], [x + o, y + 1.05, zz], 0.022, 4); if (truss && i < m) { const t2 = (i + 1) / m, za = z + (z1 - z) * t2, yb = y0 + (y1 - y0) * t2; u.rod([x + o, y + (i % 2 ? 1.05 : -0.1), zz], [x + o, yb + (i % 2 ? -0.1 : 1.05), za], 0.028, 4); } } const k = Math.ceil(len / 2); for (let i = 0; i < k; i++) { const a = i / k, b = (i + 1) / k, ya = y0 + (y1 - y0) * a, yb = y0 + (y1 - y0) * b; this.wallL(x, z + (z1 - z) * a, x, z + (z1 - z) * b, under && ya < 2.0 + y0 ? y0 - 1 : ya - 0.3, yb + 1.1); } }
    if (under) this.wallL(x0, z + (z1 - z) * 0.22, x1, z + (z1 - z) * 0.22, y0 - 1, y0 + (y1 - y0) * 0.2); // you cannot crawl in under the low end
    if (legs && y1 > 3) { u.setMat(steel); for (const t of [0.55, 0.97]) for (const x of [x0, x1]) { const zz = z + (z1 - z) * t; u.rod([x, y0 - 0.1, zz], [x, y0 + (y1 - y0) * t - 0.1, zz], 0.11, 6); this.post(x, zz, 0.12, 0, 3); } }
    if (roof) { u.setMat(roof); const h = 2.75, xm = (x0 + x1) / 2, e = 0.35, A = (x, zz, y) => [x, y, zz], seg = 5; for (let i = 0; i < seg; i++) { const a0 = Math.PI * i / seg, a1 = Math.PI * (i + 1) / seg, R = (x1 - x0) / 2 + e, q = (a, zz, y) => A(xm + Math.cos(a) * R, zz, y + h + Math.sin(a) * 0.5), N = [Math.cos((a0 + a1) / 2), Math.sin((a0 + a1) / 2) + 0.4, 0], l = Math.hypot(...N).valueOf(), nn = N.map(v => v / l), p = [q(a0, z, y0), q(a0, z1, y1), q(a1, z1, y1), q(a1, z, y0)], uv = [[0, i * 0.5], [len, i * 0.5], [len, i * 0.5 + 0.5], [0, i * 0.5 + 0.5]]; dir > 0 ? u.quad(...p, nn, ...uv) : u.quad(p[1], p[0], p[3], p[2], nn, ...uv); const m2 = nn.map(v => -v); dir > 0 ? u.quad(p[1], p[0], p[3], p[2], m2, ...uv) : u.quad(...p, m2, ...uv); } u.setMat(steel); const m = Math.round(len / 3.5); for (let i = 0; i <= m; i++) { const t = i / m, zz = z + (z1 - z) * t, y = y0 + (y1 - y0) * t; for (const x of [x0 - e * 0.6, x1 + e * 0.6]) u.rod([x, y, zz], [x, y + h + 0.1, zz], 0.035, 5); } }
    return z1;
  }
  done(scene, S) { this.out.surfaces.push({ V: Float32Array.from(this.V), I: Uint32Array.from(this.I), kind: 3 }); return this.cells.build(scene, S, 1e9, 'landmark'); }
}
