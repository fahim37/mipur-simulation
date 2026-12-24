// Geometry kit for the facade tiles. Units are metres: x 0..3.2 right, y 0..3.2 up, z = 0 the wall plane, +z towards the street.
// Every vertex carries 18 floats: position 3, normal 3, linear colour 3 + grime, (material id, paint, roughness, seed), (u, v, night glow, param).
import { Matrix4, Vector3, Matrix3 } from 'three';
export const S = 3.2, STRIDE = 18;
const l1 = (c) => c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4;
export const col = (h) => Array.isArray(h) ? h : [l1((h >> 16 & 255) / 255), l1((h >> 8 & 255) / 255), l1((h & 255) / 255)];
export const R = (s) => () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
export const ID = { PLAIN: 0, PLASTER: 1, CEMENT: 2, BRICK: 3, WOOD: 4, METAL: 5, GLASS: 6, CLOTH: 7, TILE: 8, LABEL: 9, LEAF: 10, BAMBOO: 11, PANEL: 12, FROST: 13, MOSAIC: 14, TIN: 15, GLOW: 16, BLUE: 17, PILE: 18, MAT: 19 };
// material: c colour, p paint mask, r roughness, g grime taken, k parameter (rust, pattern, tile size...), e glow at night
export const mt = (id, c, o = {}) => ({ id: ID[id], p: 0, r: .7, g: .35, k: 0, e: 0, s: -1, ...o, c: col(c) });
const T1 = new Vector3(), T2 = new Vector3(), N3 = new Matrix3();

export class Kit {
  constructor(seed = 1) { this.a = new Float32Array(STRIDE * 3 * 8192); this.n = 0; this.r = R(seed); this.M = null; this.N = null; this.lights = []; this.sd = 0; }
  light(x, y, z, i = 1, rad = 2) { this.lights.push([x, y, z, i, rad]); }
  at(x, y, z, o, fn) { // run fn in a moved, rotated, scaled frame
    if (!fn) { fn = o; o = {}; } const { rx = 0, ry = 0, rz = 0, s = 1, sx = s, sy = s, sz = s } = o, M0 = this.M, N0 = this.N;
    const m = new Matrix4().makeTranslation(x, y, z).multiply(new Matrix4().makeRotationZ(rz)).multiply(new Matrix4().makeRotationY(ry)).multiply(new Matrix4().makeRotationX(rx)).multiply(new Matrix4().makeScale(sx, sy, sz));
    this.M = M0 ? M0.clone().multiply(m) : m; this.N = new Matrix3().getNormalMatrix(this.M); fn(); this.M = M0; this.N = N0;
  }
  v(x, y, z, nx, ny, nz, m, u, w, sd) {
    if (this.M) { T1.set(x, y, z).applyMatrix4(this.M); T2.set(nx, ny, nz).applyMatrix3(this.N).normalize(); x = T1.x; y = T1.y; z = T1.z; nx = T2.x; ny = T2.y; nz = T2.z; }
    let o = this.n * STRIDE; if (o + STRIDE > this.a.length) { const b = new Float32Array(this.a.length * 2); b.set(this.a); this.a = b; }
    const a = this.a, c = m.c; a[o++] = x; a[o++] = y; a[o++] = z; a[o++] = nx; a[o++] = ny; a[o++] = nz; a[o++] = c[0]; a[o++] = c[1]; a[o++] = c[2]; a[o++] = m.g;
    a[o++] = m.id; a[o++] = m.p; a[o++] = m.r; a[o++] = m.s >= 0 ? m.s : sd; a[o++] = u; a[o++] = w; a[o++] = m.e; a[o++] = m.k; this.n++;
  }
  next() { this.sd = (this.sd * 7.31 + .1379) % 1; return this.sd; }
  // quad: corners a(0,0) b(1,0) c(1,1) d(0,1), one normal or four, uv rectangle
  q(a, b, c, d, n, m, uv = [0, 0, 1, 1], sd = this.sd) {
    const [na, nb, nc, nd] = Array.isArray(n[0]) ? n : [n, n, n, n], [u0, v0, u1, v1] = uv;
    this.v(...a, ...na, m, u0, v0, sd); this.v(...b, ...nb, m, u1, v0, sd); this.v(...c, ...nc, m, u1, v1, sd); this.v(...a, ...na, m, u0, v0, sd); this.v(...c, ...nc, m, u1, v1, sd); this.v(...d, ...nd, m, u0, v1, sd);
  }
  // box with a small chamfer on the front edges: the edge is what catches the light in a normal map
  box(x0, x1, y0, y1, z0, z1, m, { b = .01, uv = null, mf = m } = {}) {
    if (x1 < x0) [x0, x1] = [x1, x0]; if (y1 < y0) [y0, y1] = [y1, y0]; if (z1 < z0) [z0, z1] = [z1, z0]; b = Math.min(b, (x1 - x0) * .32, (y1 - y0) * .32, (z1 - z0) * .5); const sd = this.next(), h = .7071, t = z1 - b;
    const X0 = x0 + b, X1 = x1 - b, Y0 = y0 + b, Y1 = y1 - b;
    this.q([X0, Y0, z1], [X1, Y0, z1], [X1, Y1, z1], [X0, Y1, z1], [0, 0, 1], mf, uv || [0, 0, x1 - x0, y1 - y0], sd);
    this.q([x0, y0, t], [X0, Y0, z1], [X0, Y1, z1], [x0, y1, t], [-h, 0, h], m, undefined, sd); this.q([X1, Y0, z1], [x1, y0, t], [x1, y1, t], [X1, Y1, z1], [h, 0, h], m, undefined, sd);
    this.q([X0, Y1, z1], [X1, Y1, z1], [x1, y1, t], [x0, y1, t], [0, h, h], m, undefined, sd); this.q([x0, y0, t], [x1, y0, t], [X1, Y0, z1], [X0, Y0, z1], [0, -h, h], m, undefined, sd);
    this.q([x0, y0, z0], [x0, y0, t], [x0, y1, t], [x0, y1, z0], [-1, 0, 0], m, undefined, sd); this.q([x1, y0, t], [x1, y0, z0], [x1, y1, z0], [x1, y1, t], [1, 0, 0], m, undefined, sd);
    this.q([x0, y1, t], [x1, y1, t], [x1, y1, z0], [x0, y1, z0], [0, 1, 0], m, undefined, sd); this.q([x0, y0, z0], [x1, y0, z0], [x1, y0, t], [x0, y0, t], [0, -1, 0], m, undefined, sd);
    this.q([x1, y0, z0], [x0, y0, z0], [x0, y1, z0], [x1, y1, z0], [0, 0, -1], m, undefined, sd);
  }
  // centre and size
  bx(cx, cy, cz, w, h, d, m, o) { this.box(cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2, cz - d / 2, cz + d / 2, m, o); }
  cyl(p, q, r0, r1, m, seg = 8, cap = true, uv = null) {
    const d = [q[0] - p[0], q[1] - p[1], q[2] - p[2]], L = Math.hypot(...d) || 1e-6; d[0] /= L; d[1] /= L; d[2] /= L;
    let u = Math.abs(d[1]) < .9 ? [0, 1, 0] : [0, 0, 1]; let e = [u[1] * d[2] - u[2] * d[1], u[2] * d[0] - u[0] * d[2], u[0] * d[1] - u[1] * d[0]]; const l = Math.hypot(...e); e = e.map(k => k / l); const f = [d[1] * e[2] - d[2] * e[1], d[2] * e[0] - d[0] * e[2], d[0] * e[1] - d[1] * e[0]], sd = this.next();
    for (let i = 0; i < seg; i++) { const A = i / seg * 6.28319, B = (i + 1) / seg * 6.28319, n0 = [0, 1, 2].map(k => e[k] * Math.cos(A) + f[k] * Math.sin(A)), n1 = [0, 1, 2].map(k => e[k] * Math.cos(B) + f[k] * Math.sin(B));
      const g = (c, n, r) => [c[0] + n[0] * r, c[1] + n[1] * r, c[2] + n[2] * r], w = uv ? [uv[0] + (uv[2] - uv[0]) * i / seg, uv[1], uv[0] + (uv[2] - uv[0]) * (i + 1) / seg, uv[3]] : [A * r0, 0, B * r0, L];
      this.q(g(p, n0, r0), g(p, n1, r0), g(q, n1, r1), g(q, n0, r1), [n0, n1, n1, n0], m, w, sd);
      if (cap) { this.v(...p, -d[0], -d[1], -d[2], m, 0, 0, sd); this.v(...g(p, n0, r0), -d[0], -d[1], -d[2], m, 0, 0, sd); this.v(...g(p, n1, r0), -d[0], -d[1], -d[2], m, 0, 0, sd); this.v(...q, ...d, m, 0, 0, sd); this.v(...g(q, n0, r1), ...d, m, 0, 0, sd); this.v(...g(q, n1, r1), ...d, m, 0, 0, sd); } }
  }
  tube(pts, r, m, seg = 6) { for (let i = 0; i + 1 < pts.length; i++) this.cyl(pts[i], pts[i + 1], r, r, m, seg, i === 0 || i === pts.length - 2); }
  ring(cx, cy, z, rad, r, m, n = 20, seg = 5, a0 = 0, a1 = 6.28319) { const p = []; for (let i = 0; i <= n; i++) { const a = a0 + (a1 - a0) * i / n; p.push([cx + Math.cos(a) * rad, cy + Math.sin(a) * rad, z]); } this.tube(p, r, m, seg); }
  // solid of revolution round a vertical axis. profile = [[radius, y], ...]
  lathe(pr, x, y, z, m, seg = 14, { sx = 1, sz = 1, uv = null } = {}) {
    const sd = this.next(), n = pr.map((p, i) => { const a = pr[Math.max(0, i - 1)], b = pr[Math.min(pr.length - 1, i + 1)], dr = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dr, dy) || 1; return [dy / l, -dr / l]; }), y0 = pr[0][1], y1 = pr[pr.length - 1][1];
    for (let j = 0; j + 1 < pr.length; j++) for (let i = 0; i < seg; i++) { const P = (k, a) => [x + Math.sin(a) * pr[k][0] * sx, y + pr[k][1], z + Math.cos(a) * pr[k][0] * sz], Q = (k, a) => [Math.sin(a) * n[k][0], n[k][1], Math.cos(a) * n[k][0]], A = -3.14159 + i / seg * 6.28319, B = -3.14159 + (i + 1) / seg * 6.28319;
      const U = (a) => uv ? uv[0] + (uv[2] - uv[0]) * Math.min(1, Math.max(0, .5 + a / 3.14159)) : a * pr[j][0], V = (k) => uv ? uv[1] + (uv[3] - uv[1]) * (pr[k][1] - y0) / (y1 - y0) : pr[k][1]; this.q(P(j, A), P(j, B), P(j + 1, B), P(j + 1, A), [Q(j, A), Q(j, B), Q(j + 1, B), Q(j + 1, A)], m, [U(A), V(j), U(B), V(j + 1)], sd); }
  }
  // free surface fn(u, v) -> [x, y, z], both sides, 4 mm thick
  surf(fn, nu, nv, m, { uv = [0, 0, 1, 1], th = .004 } = {}) {
    const P = [], N = [], sd = this.next(), e = 1e-3; for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) { const u = i / nu, v = j / nv, p = fn(u, v), a = fn(Math.min(1, u + e), v), b = fn(Math.max(0, u - e), v), c = fn(u, Math.min(1, v + e)), d = fn(u, Math.max(0, v - e)), A = [a[0] - b[0], a[1] - b[1], a[2] - b[2]], B = [c[0] - d[0], c[1] - d[1], c[2] - d[2]]; let n = [A[1] * B[2] - A[2] * B[1], A[2] * B[0] - A[0] * B[2], A[0] * B[1] - A[1] * B[0]]; const l = Math.hypot(...n) || 1; n = n.map(k => k / l * (n[2] < 0 ? -1 : 1)); P.push(p); N.push(n); }
    for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = j * (nu + 1) + i, id = [a, a + 1, a + nu + 2, a + nu + 1], w = [uv[0] + (uv[2] - uv[0]) * i / nu, uv[1] + (uv[3] - uv[1]) * j / nv, uv[0] + (uv[2] - uv[0]) * (i + 1) / nu, uv[1] + (uv[3] - uv[1]) * (j + 1) / nv];
      this.q(...id.map(k => P[k]), id.map(k => N[k]), m, w, sd); this.q(...id.map(k => P[k].map((c, t) => c - N[k][t] * th)), id.map(k => N[k].map(c => -c)), m, w, sd); }
  }
  // three.js geometry
  add(geo, m) { const g = geo.index ? geo.toNonIndexed() : geo, p = g.attributes.position, n = g.attributes.normal, u = g.attributes.uv, sd = this.next(); for (let i = 0; i < p.count; i++) this.v(p.getX(i), p.getY(i), p.getZ(i), n.getX(i), n.getY(i), n.getZ(i), m, u ? u.getX(i) : 0, u ? u.getY(i) : 0, sd); }
  // the wall skin with openings {x0,x1,y0,y1,d,m?}; reveals go back to -d
  wall(holes, m, { z = 0, x0 = 0, x1 = S, y0 = 0, y1 = S, b = .012, rev = m } = {}) {
    const H = holes.map(h => ({ ...h, X0: h.x0 - b, X1: h.x1 + b, Y0: h.y0 - b, Y1: h.y1 + b })), xs = [...new Set([x0, x1, ...H.flatMap(h => [h.X0, h.X1])])].filter(v => v >= x0 - 1e-6 && v <= x1 + 1e-6).sort((a, c) => a - c), ys = [...new Set([y0, y1, ...H.flatMap(h => [h.Y0, h.Y1])])].filter(v => v >= y0 - 1e-6 && v <= y1 + 1e-6).sort((a, c) => a - c);
    for (let i = 0; i + 1 < xs.length; i++) for (let j = 0; j + 1 < ys.length; j++) { const cx = (xs[i] + xs[i + 1]) / 2, cy = (ys[j] + ys[j + 1]) / 2; if (H.some(h => cx > h.X0 && cx < h.X1 && cy > h.Y0 && cy < h.Y1)) continue; this.q([xs[i], ys[j], z], [xs[i + 1], ys[j], z], [xs[i + 1], ys[j + 1], z], [xs[i], ys[j + 1], z], [0, 0, 1], m); }
    const c = .7071; for (const h of H) { const a = z, t = z - b, e = z - h.d, w = h.m || rev;
      this.q([h.X0, h.Y0, a], [h.x0, h.y0, t], [h.x0, h.y1, t], [h.X0, h.Y1, a], [c, 0, c], m); this.q([h.x1, h.y0, t], [h.X1, h.Y0, a], [h.X1, h.Y1, a], [h.x1, h.y1, t], [-c, 0, c], m); this.q([h.X0, h.Y0, a], [h.X1, h.Y0, a], [h.x1, h.y0, t], [h.x0, h.y0, t], [0, c, c], m); this.q([h.x0, h.y1, t], [h.x1, h.y1, t], [h.X1, h.Y1, a], [h.X0, h.Y1, a], [0, -c, c], m);
      this.q([h.x0, h.y0, t], [h.x0, h.y0, e], [h.x0, h.y1, e], [h.x0, h.y1, t], [1, 0, 0], w); this.q([h.x1, h.y0, e], [h.x1, h.y0, t], [h.x1, h.y1, t], [h.x1, h.y1, e], [-1, 0, 0], w); this.q([h.x0, h.y0, t], [h.x1, h.y0, t], [h.x1, h.y0, e], [h.x0, h.y0, e], [0, 1, 0], w); this.q([h.x0, h.y1, e], [h.x1, h.y1, e], [h.x1, h.y1, t], [h.x0, h.y1, t], [0, -1, 0], w);
      if (h.back) this.q([h.x0, h.y0, e], [h.x1, h.y0, e], [h.x1, h.y1, e], [h.x0, h.y1, e], [0, 0, 1], h.back); }
  }
  done() { return { data: this.a.slice(0, this.n * STRIDE), count: this.n, lights: this.lights }; }
}
