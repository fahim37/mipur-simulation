// Growable mesh builder without any three.js objects, so the chunk worker can use it. toGeometry lives in meshes.js.
import earcut from 'three/src/extras/lib/earcut.js';
const tris2 = (p) => { const t = earcut(p.flat()), o = []; for (let i = 0; i < t.length; i += 3) o.push([t[i], t[i + 1], t[i + 2]]); return o; }, area2 = (p) => { let a = 0; for (let i = 0, j = p.length - 1; i < p.length; j = i++) a += p[j][0] * p[i][1] - p[i][0] * p[j][1]; return a / 2; };

const clamp8 = (x) => (x <= 0 ? 0 : x >= 1 ? 255 : (x * 255 + 0.5) | 0);

/** Parse '#rrggbb' to linear rgb. */
export function lin(hex, mul = 1) {
  const n = parseInt(hex.slice(1), 16);
  const f = (c) => { c /= 255; return (c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4)) * mul; };
  return [f(n >> 16), f((n >> 8) & 255), f(n & 255)];
}

/** Material record: layer, linear colour, roughness scale (0..2), metal, dirt, ao. small: 1 = only drawn close by (57 m, phones 30) and throws no shadow, 2 = middle distance (117 m, phones 60); see also Geo.small(). */
export function mat(layer, color = [1, 1, 1], { rough = 1, metal = 0, dirt = 0.3, ao = 1, small = 0 } = {}) {
  const c = typeof color === 'string' ? lin(color) : color;
  return { layer, c, rough, metal, dirt, ao, small };
}
export const shade = (m, k, ao) => ({ ...m, c: [m.c[0] * k, m.c[1] * k, m.c[2] * k], ao: ao ?? m.ao });

export class Geo {
  /** kind 'uber' has aMat/aCol; 'atlas' has standard uv + vertex colour (+aSway). */
  constructor(kind = 'uber', cap = 2048) {
    this.kind = kind; this.n = 0; this.ni = 0;
    this.P = new Float32Array(cap * 3); this.N = new Int8Array(cap * 4); this.T = new Float32Array(cap * 2);
    this.C = new Uint8Array(cap * 4); this.X = new Uint8Array(cap * 4); this.I = new Uint32Array(cap * 2);
    if (kind === 'leaf') this.S = new Float32Array(cap);
    this.sway = 0; this.sm = 0;
    // affine: column vectors + origin
    this.m = [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0]; this.stack = [];
    this.uo = 0; this.vo = 0;
    this.setMat(mat(1));
  }
  setMat(m) {
    this.mt = m;
    const g = (x) => clamp8(Math.sqrt(Math.max(0, x)));
    if (this.kind === 'uber') { this.cr = g(m.c[0]); this.cg = g(m.c[1]); this.cb = g(m.c[2]); }
    else { this.cr = clamp8(m.c[0]); this.cg = clamp8(m.c[1]); this.cb = clamp8(m.c[2]); }
    this.ca = clamp8(m.ao ?? 1);
    this.ml = m.layer | (m.small ? m.small > 1 ? 64 : 128 : 0); this.mr = Math.min(255, (m.rough * 127.5) | 0); this.mm = clamp8(m.metal); this.md = clamp8(m.dirt);
    return this;
  }
  /** Everything built from now on is small (1), middling (2) or ordinary (0): the engine leaves it out farther away. Returns the previous value. */
  small(k = 1) { const o = this.sm ? this.sm > 64 ? 1 : 2 : 0; this.sm = k ? k > 1 ? 64 : 128 : 0; return o; }
  ao(a) { this.ca = clamp8(a); return this; }
  push() { this.stack.push(this.m.slice()); return this; }
  pop() { this.m = this.stack.pop(); return this; }
  /** Set the local frame: origin + yaw (radians, about +Y). */
  frame(x, y, z, yaw = 0) {
    const c = Math.cos(yaw), s = Math.sin(yaw);
    this.m = [c, 0, -s, 0, 1, 0, s, 0, c, x, y, z]; return this;
  }
  /** Local frame from an axis: x along u, y up, z along n. */
  frameUN(o, u, n) { this.m = [u[0], u[1], u[2], 0, 1, 0, n[0], n[1], n[2], o[0], o[1], o[2]]; return this; }
  translate(x, y, z) {
    const m = this.m; this.m = m.slice();
    this.m[9] += m[0] * x + m[3] * y + m[6] * z; this.m[10] += m[1] * x + m[4] * y + m[7] * z; this.m[11] += m[2] * x + m[5] * y + m[8] * z; return this;
  }
  /** Post-multiply by a rotation given as three column vectors. */
  rotCols(a, b, c) {
    const m = this.m, r = (v) => [m[0] * v[0] + m[3] * v[1] + m[6] * v[2], m[1] * v[0] + m[4] * v[1] + m[7] * v[2], m[2] * v[0] + m[5] * v[1] + m[8] * v[2]];
    const A = r(a), B = r(b), C = r(c); this.m = [...A, ...B, ...C, m[9], m[10], m[11]]; return this;
  }
  rotY(t) { const c = Math.cos(t), s = Math.sin(t); return this.rotCols([c, 0, -s], [0, 1, 0], [s, 0, c]); }
  rotX(t) { const c = Math.cos(t), s = Math.sin(t); return this.rotCols([1, 0, 0], [0, c, s], [0, -s, c]); }
  rotZ(t) { const c = Math.cos(t), s = Math.sin(t); return this.rotCols([c, s, 0], [-s, c, 0], [0, 0, 1]); }

  grow(nv, ni) {
    if ((this.n + nv) * 3 > this.P.length) {
      const cap = Math.max((this.P.length / 3) * 2, this.n + nv);
      const g = (A, k) => { const B = new A.constructor(cap * k); B.set(A); return B; };
      this.P = g(this.P, 3); this.N = g(this.N, 4); this.T = g(this.T, 2); this.C = g(this.C, 4); this.X = g(this.X, 4);
      if (this.S) this.S = g(this.S, 1);
    }
    if (this.ni + ni > this.I.length) { const B = new Uint32Array(Math.max(this.I.length * 2, this.ni + ni)); B.set(this.I); this.I = B; }
  }
  v(x, y, z, nx, ny, nz, u, v) {
    if (this.n * 3 >= this.P.length) this.grow(1, 0); /* a builder that forgot to ask for room: its corner would be lost */ const i = this.n++, m = this.m, p = i * 3, q = i * 4;
    this.P[p] = m[0] * x + m[3] * y + m[6] * z + m[9];
    this.P[p + 1] = m[1] * x + m[4] * y + m[7] * z + m[10];
    this.P[p + 2] = m[2] * x + m[5] * y + m[8] * z + m[11];
    this.N[q] = (m[0] * nx + m[3] * ny + m[6] * nz) * 127; this.N[q + 1] = (m[1] * nx + m[4] * ny + m[7] * nz) * 127; this.N[q + 2] = (m[2] * nx + m[5] * ny + m[8] * nz) * 127;
    this.T[i * 2] = u + this.uo; this.T[i * 2 + 1] = v + this.vo;
    this.C[q] = this.cr; this.C[q + 1] = this.cg; this.C[q + 2] = this.cb; this.C[q + 3] = this.ca;
    this.X[q] = this.ml | this.sm; this.X[q + 1] = this.mr; this.X[q + 2] = this.mm; this.X[q + 3] = this.md;
    if (this.S) this.S[i] = this.sway;
    return i;
  }
  tri(a, b, c) { if (this.ni + 3 > this.I.length) this.grow(0, 3); const I = this.I; I[this.ni++] = a; I[this.ni++] = b; I[this.ni++] = c; }
  /** Quad a,b,c,d counter-clockwise seen from the normal side. */
  quad(a, b, c, d, n, ta, tb, tc, td) {
    this.grow(4, 6);
    const i = this.v(a[0], a[1], a[2], n[0], n[1], n[2], ta[0], ta[1]);
    this.v(b[0], b[1], b[2], n[0], n[1], n[2], tb[0], tb[1]);
    this.v(c[0], c[1], c[2], n[0], n[1], n[2], tc[0], tc[1]);
    this.v(d[0], d[1], d[2], n[0], n[1], n[2], td[0], td[1]);
    this.tri(i, i + 1, i + 2); this.tri(i, i + 2, i + 3);
    return i;
  }
  /** Facing +Z in local space, uv in metres. aoB/aoT tint bottom/top AO. */
  wall(x0, y0, x1, y1, z = 0, aoB, aoT) {
    if (x1 - x0 < 1e-4 || y1 - y0 < 1e-4) return;
    this.grow(4, 6);
    const ca = this.ca;
    if (aoB !== undefined) this.ca = clamp8(aoB * this.mt.ao);
    const i = this.v(x0, y0, z, 0, 0, 1, x0, y0); this.v(x1, y0, z, 0, 0, 1, x1, y0);
    if (aoT !== undefined) this.ca = clamp8(aoT * this.mt.ao);
    this.v(x1, y1, z, 0, 0, 1, x1, y1); this.v(x0, y1, z, 0, 0, 1, x0, y1);
    this.ca = ca;
    this.tri(i, i + 1, i + 2); this.tri(i, i + 2, i + 3);
  }
  /** Facing +Z with explicit atlas rect [u0,v0,u1,v1]. */
  wallUV(x0, y0, x1, y1, z, r) {
    this.grow(4, 6);
    const i = this.v(x0, y0, z, 0, 0, 1, r[0], r[1]); this.v(x1, y0, z, 0, 0, 1, r[2], r[1]);
    this.v(x1, y1, z, 0, 0, 1, r[2], r[3]); this.v(x0, y1, z, 0, 0, 1, r[0], r[3]);
    this.tri(i, i + 1, i + 2); this.tri(i, i + 2, i + 3);
  }
  /** Horizontal quad facing +Y. */
  floor(x0, z0, x1, z1, y = 0) {
    this.grow(4, 6);
    const i = this.v(x0, y, z1, 0, 1, 0, x0, -z1); this.v(x1, y, z1, 0, 1, 0, x1, -z1);
    this.v(x1, y, z0, 0, 1, 0, x1, -z0); this.v(x0, y, z0, 0, 1, 0, x0, -z0);
    this.tri(i, i + 1, i + 2); this.tri(i, i + 2, i + 3);
  }
  ceil(x0, z0, x1, z1, y = 0) {
    this.grow(4, 6);
    const i = this.v(x0, y, z0, 0, -1, 0, x0, z0); this.v(x1, y, z0, 0, -1, 0, x1, z0);
    this.v(x1, y, z1, 0, -1, 0, x1, z1); this.v(x0, y, z1, 0, -1, 0, x0, z1);
    this.tri(i, i + 1, i + 2); this.tri(i, i + 2, i + 3);
  }
  /** Axis-aligned local box. f is a string of faces to emit: x X y Y z Z (lower = negative side). */
  box(x0, y0, z0, x1, y1, z1, f = 'xXyYzZ') {
    if (x1 <= x0 || y1 <= y0 || z1 <= z0) return;
    this.grow(24, 36);
    const F = (n, a, b, c, d, u) => {
      const i = this.v(...a, ...n, u[0], u[1]); this.v(...b, ...n, u[2], u[1]); this.v(...c, ...n, u[2], u[3]); this.v(...d, ...n, u[0], u[3]);
      this.tri(i, i + 1, i + 2); this.tri(i, i + 2, i + 3);
    };
    for (const k of f) {
      if (k === 'Z') F([0, 0, 1], [x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1], [x0, y0, x1, y1]);
      else if (k === 'z') F([0, 0, -1], [x1, y0, z0], [x0, y0, z0], [x0, y1, z0], [x1, y1, z0], [-x1, y0, -x0, y1]);
      else if (k === 'X') F([1, 0, 0], [x1, y0, z1], [x1, y0, z0], [x1, y1, z0], [x1, y1, z1], [-z1, y0, -z0, y1]);
      else if (k === 'x') F([-1, 0, 0], [x0, y0, z0], [x0, y0, z1], [x0, y1, z1], [x0, y1, z0], [z0, y0, z1, y1]);
      else if (k === 'Y') F([0, 1, 0], [x0, y1, z1], [x1, y1, z1], [x1, y1, z0], [x0, y1, z0], [x0, -z1, x1, -z0]);
      else if (k === 'y') F([0, -1, 0], [x0, y0, z0], [x1, y0, z0], [x1, y0, z1], [x0, y0, z1], [x0, z0, x1, z1]);
    }
  }
  /** Centred box helper. */
  cbox(cx, cy, cz, sx, sy, sz, f) { this.box(cx - sx / 2, cy - sy / 2, cz - sz / 2, cx + sx / 2, cy + sy / 2, cz + sz / 2, f); }
  /** Vertical cylinder/cone. caps: 't','b'. */
  cyl(cx, y0, cz, r0, r1, h, seg = 12, caps = 't', vAlong = 1) {
    this.grow((seg + 1) * 2 + (seg + 1) * caps.length, seg * 6 + seg * 3 * caps.length);
    const sl = Math.atan2(r0 - r1, h), cy = Math.cos(sl), sy = Math.sin(sl), base = this.n, U0 = 2 * Math.PI * Math.max(r0, r1);
    for (let i = 0; i <= seg; i++) {
      const a = i / seg * Math.PI * 2, c = Math.cos(a), s = Math.sin(a), u = -i / seg * U0;
      this.v(cx + c * r0, y0, cz + s * r0, c * cy, sy, s * cy, u, y0 * vAlong); this.v(cx + c * r1, y0 + h, cz + s * r1, c * cy, sy, s * cy, u, (y0 + h) * vAlong);
    }
    for (let i = 0; i < seg; i++) { const a = base + i * 2; this.tri(a, a + 1, a + 3); this.tri(a, a + 3, a + 2); }
    if (caps.includes('t') && r1 > 0) { const b = this.n; for (let i = 0; i < seg; i++) { const a = i / seg * Math.PI * 2; this.v(cx + Math.cos(a) * r1, y0 + h, cz + Math.sin(a) * r1, 0, 1, 0, Math.cos(a) * r1, -Math.sin(a) * r1); } for (let i = 1; i < seg - 1; i++) this.tri(b, b + i + 1, b + i); }
    if (caps.includes('b') && r0 > 0) { const b = this.n; for (let i = 0; i < seg; i++) { const a = i / seg * Math.PI * 2; this.v(cx + Math.cos(a) * r0, y0, cz + Math.sin(a) * r0, 0, -1, 0, Math.cos(a) * r0, Math.sin(a) * r0); } for (let i = 1; i < seg - 1; i++) this.tri(b, b + i, b + i + 1); }
  }
  /** Tube between two local points; v runs along the length in metres. */
  rod(a, b, r, seg = 6, r2 = r, caps = false) {
    const dx = b[0] - a[0], dy = b[1] - a[1], dz = b[2] - a[2], L = Math.hypot(dx, dy, dz); if (L < 1e-5) return;
    const w = [dx / L, dy / L, dz / L]; let t = Math.abs(w[1]) < 0.9 ? [0, 1, 0] : [1, 0, 0];
    let e1 = [w[1] * t[2] - w[2] * t[1], w[2] * t[0] - w[0] * t[2], w[0] * t[1] - w[1] * t[0]]; const l = Math.hypot(...e1); e1 = e1.map(x => x / l);
    const e2 = [w[1] * e1[2] - w[2] * e1[1], w[2] * e1[0] - w[0] * e1[2], w[0] * e1[1] - w[1] * e1[0]];
    this.grow((seg + 1) * 2 + 2 * seg, seg * 6 + 6 * seg); const base = this.n, U0 = 2 * Math.PI * r;
    for (let i = 0; i <= seg; i++) {
      const q = i / seg * Math.PI * 2, c = Math.cos(q), s = Math.sin(q), nx = e1[0] * c + e2[0] * s, ny = e1[1] * c + e2[1] * s, nz = e1[2] * c + e2[2] * s;
      this.v(a[0] + nx * r, a[1] + ny * r, a[2] + nz * r, nx, ny, nz, i / seg * U0, 0); this.v(b[0] + nx * r2, b[1] + ny * r2, b[2] + nz * r2, nx, ny, nz, i / seg * U0, L);
    }
    for (let i = 0; i < seg; i++) { const q = base + i * 2; this.tri(q, q + 3, q + 1); this.tri(q, q + 2, q + 3); }
    if (caps) for (const [p, rr, sg] of [[a, r, -1], [b, r2, 1]]) {
      const k = this.n; for (let i = 0; i < seg; i++) { const q = i / seg * Math.PI * 2 * sg, c = Math.cos(q), s = Math.sin(q); this.v(p[0] + (e1[0] * c + e2[0] * s) * rr, p[1] + (e1[1] * c + e2[1] * s) * rr, p[2] + (e1[2] * c + e2[2] * s) * rr, w[0] * sg, w[1] * sg, w[2] * sg, c * rr, s * rr); }
      for (let i = 1; i < seg - 1; i++) this.tri(k, k + i, k + i + 1);
    }
  }
  /** Surface of revolution about local Y. profile = [[r,y],...] bottom to top, smooth unless sharp. */
  lathe(cx, cy, cz, prof, seg = 16, sharp = false) {
    const U0 = 2 * Math.PI * Math.max(...prof.map(p => p[0]));
    const ring = (r, y, nr, ny, vv) => { const b = this.n; for (let i = 0; i <= seg; i++) { const a = i / seg * Math.PI * 2, c = Math.cos(a), s = Math.sin(a); this.v(cx + c * r, cy + y, cz + s * r, c * nr, ny, s * nr, -i / seg * U0, vv); } return b; };
    this.grow((seg + 1) * prof.length * 2, seg * 6 * prof.length);
    const nrm = []; let vv = [0];
    for (let i = 0; i < prof.length - 1; i++) { const dr = prof[i + 1][0] - prof[i][0], dy = prof[i + 1][1] - prof[i][1], l = Math.hypot(dr, dy) || 1; nrm.push([dy / l, -dr / l]); vv.push(vv[i] + l); }
    if (sharp) for (let i = 0; i < prof.length - 1; i++) { const a = ring(prof[i][0], prof[i][1], ...nrm[i], vv[i]), b = ring(prof[i + 1][0], prof[i + 1][1], ...nrm[i], vv[i + 1]); this._strip(a, b, seg); }
    else {
      const rings = prof.map((p, i) => { const a = nrm[Math.max(0, i - 1)], b = nrm[Math.min(nrm.length - 1, i)]; let n = [a[0] + b[0], a[1] + b[1]]; const l = Math.hypot(...n) || 1; return ring(p[0], p[1], n[0] / l, n[1] / l, vv[i]); });
      for (let i = 0; i < rings.length - 1; i++) this._strip(rings[i], rings[i + 1], seg);
    }
  }
  _strip(a, b, seg) { for (let i = 0; i < seg; i++) { this.tri(a + i, b + i, b + i + 1); this.tri(a + i, b + i + 1, a + i + 1); } }
  /** Extrude a 2D polyline profile (x,y) along local Z from z0 to z1 (open or closed), outward = left of travel. */
  extrude(pts, z0, z1, { closed = false, caps = false, smooth = false, under = null } = {}) { // under: material of the sides that look down
    const n = pts.length, m = closed ? n : n - 1; let u = 0; const nr = [];
    for (let i = 0; i < m; i++) { const a = pts[i], b = pts[(i + 1) % n], l = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; nr.push([(b[1] - a[1]) / l, -(b[0] - a[0]) / l, l]); }
    for (let i = 0; i < m; i++) {
      const a = pts[i], b = pts[(i + 1) % n]; const [nx, ny, l] = nr[i]; let na = [nx, ny], nb = [nx, ny];
      if (smooth) { const p = nr[(i - 1 + m) % m], q = nr[(i + 1) % m]; if (i > 0 || closed) { const s = [nx + p[0], ny + p[1]], k = Math.hypot(...s) || 1; if (nx * p[0] + ny * p[1] > 0.4) na = [s[0] / k, s[1] / k]; } if (i < m - 1 || closed) { const s = [nx + q[0], ny + q[1]], k = Math.hypot(...s) || 1; if (nx * q[0] + ny * q[1] > 0.4) nb = [s[0] / k, s[1] / k]; } }
      const m0 = this.mt, a0 = this.ca, dn = under && ny < -0.5; if (dn) { this.setMat(under); this.ca = a0; } this.grow(4, 6);
      const k = this.v(a[0], a[1], z0, na[0], na[1], 0, z0, u); this.v(b[0], b[1], z0, nb[0], nb[1], 0, z0, u + l); this.v(b[0], b[1], z1, nb[0], nb[1], 0, z1, u + l); this.v(a[0], a[1], z1, na[0], na[1], 0, z1, u);
      this.tri(k, k + 1, k + 2); this.tri(k, k + 2, k + 3); u += l; if (dn) { this.setMat(m0); this.ca = a0; }
    }
    if (caps) for (const [z, s] of [[z0, -1], [z1, 1]]) {
      this.grow(n, n * 3); const k = this.n; for (const p of pts) this.v(p[0], p[1], z, 0, 0, s, p[0], p[1]);
      const tris = tris2(pts), area = area2(pts) > 0;
      for (const t of tris) (s > 0) === area ? this.tri(k + t[0], k + t[1], k + t[2]) : this.tri(k + t[0], k + t[2], k + t[1]);
    }
  }
  /** Append prefab arrays {P,N,T,C,X,I} transformed by the current frame. tint multiplies where X.w flag >= 128. */
  mesh(d, sc = 1, tint = null, sy = sc) {
    const nv = d.P.length / 3; this.grow(nv, d.I.length); const b = this.n;
    const m = this.m;
    for (let i = 0; i < nv; i++) {
      const p = i * 3, q = i * 4, o = this.n++, P = o * 3, Q = o * 4; const x = d.P[p] * sc, y = d.P[p + 1] * sy, z = d.P[p + 2] * sc;
      this.P[P] = m[0] * x + m[3] * y + m[6] * z + m[9]; this.P[P + 1] = m[1] * x + m[4] * y + m[7] * z + m[10]; this.P[P + 2] = m[2] * x + m[5] * y + m[8] * z + m[11];
      const nx = d.N[q], ny = d.N[q + 1], nz = d.N[q + 2];
      this.N[Q] = m[0] * nx + m[3] * ny + m[6] * nz; this.N[Q + 1] = m[1] * nx + m[4] * ny + m[7] * nz; this.N[Q + 2] = m[2] * nx + m[5] * ny + m[8] * nz;
      this.T[o * 2] = d.T[i * 2] + this.uo; this.T[o * 2 + 1] = d.T[i * 2 + 1] + this.vo;
      const tn = tint && d.X[q + 3] >= 128;
      this.C[Q] = tn ? d.C[q] * tint[0] : d.C[q]; this.C[Q + 1] = tn ? d.C[q + 1] * tint[1] : d.C[q + 1]; this.C[Q + 2] = tn ? d.C[q + 2] * tint[2] : d.C[q + 2]; this.C[Q + 3] = d.C[q + 3];
      this.X[Q] = d.X[q]; this.X[Q + 1] = d.X[q + 1]; this.X[Q + 2] = d.X[q + 2]; this.X[Q + 3] = this.md;
      if (this.S) this.S[o] = d.S ? d.S[i] : this.sway;
    }
    for (let i = 0; i < d.I.length; i++) this.I[this.ni++] = d.I[i] + b;
  }
  /** Raw arrays (a prefab usable by mesh()). */
  raw() {
    return { P: this.P.slice(0, this.n * 3), N: this.N.slice(0, this.n * 4), T: this.T.slice(0, this.n * 2), C: this.C.slice(0, this.n * 4), X: this.X.slice(0, this.n * 4), I: this.I.slice(0, this.ni), S: this.S?.slice(0, this.n), loose: this.loose /* stalls.js */ };
  }
}

