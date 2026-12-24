// Turns one map square into geometry. No three.js here: this runs in the chunk workers.
import earcut from 'three/src/extras/lib/earcut.js'; import { FLOOR, BAY, PAINT, h32, cellLayer } from './styles.js'; import { coreOf } from './sp_data.js'; import { medianKind } from './kerb.js';
const hex = (h) => { const n = parseInt(h.slice(1), 16); return [n >> 16, (n >> 8) & 255, n & 255]; }, PAL = PAINT.map(hex), TIN = ['#a9a49b', '#8f7f70', '#7d8f97', '#9a7660', '#b5afa4', '#6f7d78', '#a08b74', '#8a8a86'].map(hex);
class Buf { constructor(f, cap = 4096) { this.f = f; this.n = 0; this.ni = 0; this.I = new Uint32Array(cap * 2); this.cap = cap; for (const k in f) this[k] = new f[k][0](cap * f[k][1]); }
  need(nv, ni) { if (this.n + nv > this.cap) { this.cap = Math.max(this.cap * 2, this.n + nv); for (const k in this.f) { const b = new this.f[k][0](this.cap * this.f[k][1]); b.set(this[k]); this[k] = b; } } if (this.ni + ni > this.I.length) { const b = new Uint32Array(Math.max(this.I.length * 2, this.ni + ni)); b.set(this.I); this.I = b; } }
  tri(a, b, c) { this.I[this.ni++] = a; this.I[this.ni++] = b; this.I[this.ni++] = c; }
  out() { const o = { n: this.n, I: this.n > 65535 ? this.I.slice(0, this.ni) : Uint16Array.from(this.I.subarray(0, this.ni)) }; for (const k in this.f) o[k] = this[k].slice(0, this.n * this.f[k][1]); return o; } }
const cl8 = (v) => (v < 0 ? 0 : v > 255 ? 255 : v | 0);

// ------------------------------------------------------------------ ground: kinds as in the map file, plus 10 kerb, 11 marks white, 12 marks yellow
export const KERB = 10, MARK = 11, MARKY = 12;
const RAISE = { 3: 0.16, 4: 0.24 }, WATERY = -0.5;
export function buildGround(M, k, cx, cz) {
  const A = M.A, g = new Buf({ P: [Int16Array, 4], N: [Int8Array, 4], K: [Uint8Array, 4], T: [Int16Array, 2] }); const v = (x, y, z, nx, ny, nz, kind, a, u, w) => { const i = g.n++, p = i * 4; g.P[p] = x; g.P[p + 1] = y; g.P[p + 2] = z; g.N[p] = nx * 127; g.N[p + 1] = ny * 127; g.N[p + 2] = nz * 127; g.K[p] = kind; g.K[p + 1] = a; g.T[i * 2] = u; g.T[i * 2 + 1] = w; return i; };
  // a base sheet a little lower hides hairline gaps between pieces
  g.need(4, 6); { const i = v(0, -5, 0, 0, 1, 0, 0, 200, 0, 0); v(16384, -5, 0, 0, 1, 0, 0, 200, 0, 0); v(16384, -5, 16384, 0, 1, 0, 0, 200, 0, 0); v(0, -5, 16384, 0, 1, 0, 0, 200, 0, 0); if (!hasWater(M, k)) { g.tri(i, i + 2, i + 1); g.tri(i, i + 3, i + 2); } }
  for (let q = A.gStart[k]; q < A.gStart[k + 1]; q++) {
    const kind = A.gKind[q], y = kind === 6 ? WATERY * 64 : (RAISE[kind] || 0) * 64, r0 = M.gO[q], r1 = M.gO[q + 1], p0 = M.rO[r0], np = M.rO[r1] - p0, co = new Array(np * 2), holes = []; for (let i = 0; i < np * 2; i++) co[i] = A.gXZ[p0 * 2 + i]; for (let r = r0 + 1; r < r1; r++) holes.push(M.rO[r] - p0);
    const t = earcut(co, holes.length ? holes : null, 2); g.need(np, t.length); const b = g.n; for (let i = 0; i < np; i++) v(co[i * 2], y, co[i * 2 + 1], 0, 1, 0, kind, 255, 0, 0);
    for (let i = 0; i < t.length; i += 3) { const [a, c, d] = [t[i], t[i + 1], t[i + 2]], s = (co[c * 2] - co[a * 2]) * (co[d * 2 + 1] - co[a * 2 + 1]) - (co[d * 2] - co[a * 2]) * (co[c * 2 + 1] - co[a * 2 + 1]); s < 0 ? g.tri(b + a, b + c, b + d) : g.tri(b + a, b + d, b + c); }
    if (RAISE[kind] || kind === 6) for (let r = r0; r < r1; r++) { // kerbs and banks
      const a0 = M.rO[r], n = A.gLen[r]; let s = 0; for (let i = 0; i < n; i++) { const a = a0 + i, c = a0 + (i + 1) % n, ax = A.gXZ[a * 2], az = A.gXZ[a * 2 + 1], bx = A.gXZ[c * 2], bz = A.gXZ[c * 2 + 1], dx = bx - ax, dz = bz - az, l = Math.hypot(dx, dz); if (l < 1 || (ax === bx && (ax <= 0 || ax >= 16384)) || (az === bz && (az <= 0 || az >= 16384))) { s += l; continue; }
        const w = kind === 6 ? -1 : 1, nx = dz / l * w, nz = -dx / l * w, y1 = kind === 6 ? 0 : y, y0 = kind === 6 ? y - 10 : -3, K = kind === 4 ? KERB : kind === 6 ? 7 : 3; g.need(4, 6); const u0 = s % 512, u1 = u0 + l; const e = v(ax, y0, az, nx, 0, nz, K, 150, u0, 0); v(bx, y0, bz, nx, 0, nz, K, 150, u1, 0); v(bx, y1, bz, nx, 0, nz, K, 255, u1, 1); v(ax, y1, az, nx, 0, nz, K, 255, u0, 1); if (w > 0) { g.tri(e, e + 2, e + 1); g.tri(e, e + 3, e + 2); } else { g.tri(e, e + 1, e + 2); g.tri(e, e + 2, e + 3); } s += l; } }
  }
  return g;
}
const hasWater = (M, k) => { for (let q = M.A.gStart[k]; q < M.A.gStart[k + 1]; q++) if (M.A.gKind[q] === 6) return true; return false; };
/** Polyline helper: points (relative) with running length. */
export function polyline(M, e, ox, oz) { const P = M.A.eXZ, o = []; let L = 0; for (let i = M.eO[e]; i < M.eO[e + 1]; i++) { const x = P[i * 2] - ox, z = P[i * 2 + 1] - oz; if (o.length) L += Math.hypot(x - o[o.length - 1][0], z - o[o.length - 1][1]); o.push([x, z, L, M.A.eH[i]]); } return o; }
export function at(o, s) { let i = 0; while (i < o.length - 2 && o[i + 1][2] < s) i++; const a = o[i], b = o[i + 1], l = b[2] - a[2] || 1, t = (s - a[2]) / l, dx = (b[0] - a[0]) / l, dz = (b[1] - a[1]) / l; return [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, dx, dz, a[3] + (b[3] - a[3]) * t]; }
/** Painted lines, zebra crossings and arrows on the bigger roads. */
export const DUST = 13, TRACKS = 14, PATCH = 15, COVER = 16; // worn things painted with the lines
const FONT = { B: ['1110', '1001', '1110', '1001', '1110'], U: ['1001', '1001', '1001', '1001', '0110'], S: ['0111', '1000', '0110', '0001', '1110'], T: ['1111', '0110', '0110', '0110', '0110'], O: ['0110', '1001', '1001', '1001', '0110'], P: ['1110', '1001', '1110', '1000', '1000'] };
export function buildMarks(M, k, cx, cz, fly, D = 2) {
  const A = M.A, C = M.CH, ox = cx * C, oz = cz * C, g = new Buf({ P: [Int16Array, 4], N: [Int8Array, 4], K: [Uint8Array, 4], T: [Int16Array, 2] }, 1024), S = 64;
  const strip = (o, off, w, s0, s1, kind, y = 0.012, ta = 0, tb = 64) => { if (s1 - s0 < 0.2) return; const cuts = [s0]; for (const q of o) if (q[2] > s0 + 0.05 && q[2] < s1 - 0.05) cuts.push(q[2]); cuts.push(s1); let pv = -1; g.need(cuts.length * 2, cuts.length * 6); for (const s of cuts) { const p = at(o, s), nx = -p[3], nz = p[2], yy = (y + p[4]) * S, i = g.n; for (const d of [off - w / 2, off + w / 2]) { const j = g.n++, q = j * 4; g.P[q] = (p[0] + nx * d) * S; g.P[q + 1] = yy; g.P[q + 2] = (p[1] + nz * d) * S; g.N[q + 1] = 127; g.K[q] = kind; g.K[q + 1] = 255; g.T[j * 2] = s * 16; g.T[j * 2 + 1] = d < off ? ta : tb; } if (pv >= 0) { g.tri(pv, pv + 1, i + 1); g.tri(pv, i + 1, i); } pv = i; } };
  const rect = (o, s, off, len, wid, kind) => { const p = at(o, s), nx = -p[3], nz = p[2], i = g.n; g.need(4, 6); for (const [a, b] of [[0, 0], [0, 1], [1, 1], [1, 0]]) { const j = g.n++, q = j * 4, u = (a - 0.5) * len, v = off + (b - 0.5) * wid; g.P[q] = (p[0] + p[2] * u + nx * v) * S; g.P[q + 1] = 0.012 * S; g.P[q + 2] = (p[1] + p[3] * u + nz * v) * S; g.N[q + 1] = 127; g.K[q] = kind; g.K[q + 1] = 255; g.K[q + 2] = (s * 37) & 255; g.T[j * 2] = a * 16; g.T[j * 2 + 1] = b * 64; } g.tri(i, i + 1, i + 2); g.tri(i, i + 2, i + 3); };
  for (const e of M.eBins.get(k) || []) {
    const f = A.eF[e], fl = f & 2; if (!!fl !== !!fly || !(f & 16) && !fl || f & 4) continue; const o = polyline(M, e, ox, oz), L = o[o.length - 1][2], w = fl ? 7.6 : A.eW[e] / 10, one = f & 1; const m = at(o, L / 2); if (m[0] < 0 || m[0] >= C || m[1] < 0 || m[1] >= C) continue; // each piece belongs to the square holding its middle
    const ja = M.main[A.eA[e]] > 2, jb = M.main[A.eB[e]] > 2, s0 = ja && !fl ? 7 : 0, s1 = L - (jb && !fl ? 7 : 0); if (w < 5.4) continue; const base = Math.round(A.eXZ[M.eO[e] * 2] + A.eXZ[M.eO[e] * 2 + 1]);
    const lanes = one ? Math.max(1, Math.round(w / 3.4)) : Math.max(2, Math.round(w / 3.4)); 
    if (!fl) { const q = (n) => h32((e * 7919 + n * 104729) >>> 0) / 4294967296; if (D > 1) for (let i = 0; i < lanes; i++) strip(o, -w / 2 + w * (i + 0.5) / lanes, w / lanes - 0.5, s0, s1, TRACKS); // polished wheel lines, patches and iron covers under the paint
      for (let i = 0, n = Math.floor(L / 16); i < n; i++) { const wd = 1 + q(i * 5) * 1.7, off = (q(i * 5 + 1) - 0.5) * (w - wd - 0.6), s = s0 + 3 + q(i * 5 + 2) * (s1 - s0 - 6); if (s1 - s0 < 12) break; rect(o, s, off, 1.4 + q(i * 5 + 3) * 4.6, wd, PATCH); if (q(i * 5 + 4) < 0.4) rect(o, Math.max(s0 + 1, s - 5), off * 0.8, 0.86, 0.86, COVER); } }
    for (const d of [-1, 1]) strip(o, d * (w / 2 - 0.32), 0.13, s0, s1, MARK);
    for (let i = 1; i < lanes; i++) { if (!fl && one && medianKind(M, e) === 3 && ((base % 100) + 100) % 100 > 14) break; /* the avenue has lost its lane paint */ const d = -w / 2 + w * i / lanes; if (!one && lanes % 2 === 0 && i === lanes / 2) { strip(o, d, 0.13, s0, s1, MARKY); continue; } for (let s = s0 + ((base % 9) + 9) % 9; s < s1 - 1; s += 9) strip(o, d, 0.12, s, Math.min(s1, s + 3), MARK); }
    if (!fl && one && L > 48 && w > 6.4 && e % 5 === 2) { const b0 = L * 0.35, of = -w / 2 + 2.75, px = 0.115; for (let s = b0; s < b0 + 20; s += 2.5) strip(o, of, 0.14, s, s + 1.5, MARK); for (const s of [b0, b0 + 21]) strip(o, -w / 2 + 1.45, 2.6, s - 0.08, s + 0.08, MARK); ['BUS', 'STOP'].forEach((t, li) => { const W0 = (t.length * 5 - 1) * px; [...t].forEach((c, ci) => FONT[c].forEach((r, ri) => { for (let i = 0; i < 4; i++) if (r[i] === '1') { let j = i; while (j < 3 && r[j + 1] === '1') j++; strip(o, -w / 2 + 1.45 - W0 / 2 + (ci * 5 + (i + j + 1) / 2) * px, (j - i + 1) * px, b0 + 6.6 + li * 2.8 - ri * 0.4, b0 + 7.0 + li * 2.8 - ri * 0.4, MARK); i = j; } })); }); }
    if (!fl) { const wd = Math.min(3.3, w * (one ? 0.36 : 0.26)); strip(o, -w / 2 + wd / 2 - 0.05, wd, s0, s1, DUST, 0.012, 64, 0); if (!one) strip(o, w / 2 - wd / 2 + 0.05, wd, s0, s1, DUST, 0.012, 0, 64); else strip(o, w / 2 - 0.4, 0.9, s0, s1, DUST, 0.012, 0, 52); }
    if (!fl && w > 6.5 && L > 24) for (const [j, s] of [[ja, 4.5], [jb, L - 4.5]]) if (j) { const n = Math.floor((w - 0.8) / 1.0); for (let i = 0; i < n; i++) strip(o, -w / 2 + 0.65 + i, 0.5, s - 1.6, s + 1.6, MARK, 0.014); strip(o, 0, w - 0.7, s + (s < L / 2 ? 2.6 : -2.6) - 0.16, s + (s < L / 2 ? 2.6 : -2.6) + 0.16, MARK, 0.014); }
  }
  return g;
}

// ------------------------------------------------------------------ buildings
export const OPEN = new Set(['comm', 'glass', 'hospital', 'school', 'mosque', 'site']); // windows on every free side
export const seedOf = (M, b) => { const o = M.bO[b] * 2; return h32((M.A.bXZ[o] * 7919 ^ M.A.bXZ[o + 1] * 104729) >>> 0); };
export function info(M, S, b) { // everything both the walls and the trimmings need to agree on
  const A = M.A, h = seedOf(M, b), t0 = M.h.btypes[A.bTy[b]], ty = A.bLv[b] > 4 && (t0 === 'shed' || t0 === 'slum') ? 'comm' : t0, st = S.set[ty], style = st[0] + (h >>> 3) % st[1], lv = A.bLv[b], seed = (h >>> 9) & 255, sh = A.bShop[b], shop = lv > 0 && ty !== 'slum' && ty !== 'shed' && ty !== 'mosque' && ty !== 'site' && ty !== 'school' && (sh === 3 ? h % 16 < 15 : sh === 2 ? h % 8 < 6 : sh === 1 ? h % 2 : h % 9 === 0); return { h, ty, style, lv, seed, shop: shop ? 1 : 0, paint: M.paint?.get(b) || (ty === 'slum' || ty === 'shed' ? TIN[(h >>> 17) % TIN.length] : PAL[ty === 'glass' ? 16 + (h >>> 17) % 3 : (h >>> 17) % PAL.length]), H: lv * FLOOR + (ty === 'slum' ? -0.6 : ty === 'shed' ? 1.4 * (lv > 1) : 0) };
}
/** Walls: one quad per wall. T = bays, floors; W = style, role + shop*8, seed, floors; C = paint. */
export function buildWalls(M, S, k) {
  const A = M.A, g = new Buf({ P: [Int16Array, 4], N: [Int8Array, 4], T: [Int16Array, 2], W: [Uint8Array, 4], C: [Uint8Array, 4] }, 16384), r = new Buf({ P: [Int16Array, 4], N: [Int8Array, 4], K: [Uint8Array, 4], T: [Int16Array, 2] }, 8192);
  for (let b = A.bStart[k]; b < A.bStart[k + 1]; b++) {
    if (M.skip[b]) continue; const q = info(M, S, b), o = M.bO[b], n = A.bN[b], tin = q.ty === 'slum' || q.ty === 'shed', par = tin ? 0 : 0.95, H = q.H, top = (H + par) * 64, fl = q.lv, vt = (H + par) / FLOOR * 256; let hi = 0;
    g.need(n * 8, n * 12); r.need(n * 6, n * 12); const V = coreOf(M, b), px = V ? (i) => V[(i % n) * 2] : (i) => A.bXZ[(o + i % n) * 2] * 2, pz = V ? (i) => V[(i % n) * 2 + 1] : (i) => A.bXZ[(o + i % n) * 2 + 1] * 2;
    for (let i = 0; i < n; i++) { const ax = px(i), az = pz(i), bx = px(i + 1), bz = pz(i + 1), dx = bx - ax, dz = bz - az, l = Math.hypot(dx, dz); if (l < 6) continue; const nx = dz / l, nz = -dx / l, nb = Math.max(1, Math.round(l / 64 / BAY)), r0 = A.bRole[o + i], role = r0 === 1 && OPEN.has(q.ty) ? 4 : r0, u = nb * 256; hi++;
      const put = (x, y, z, s, uu, vv) => { const j = g.n++, p = j * 4; g.P[p] = x; g.P[p + 1] = y; g.P[p + 2] = z; g.N[p] = nx * 127 * s; g.N[p + 2] = nz * 127 * s; g.T[j * 2] = uu; g.T[j * 2 + 1] = vv; g.W[p] = q.style; g.W[p + 1] = role + q.shop * 8 + (s < 0 ? 16 : 0) + Math.min(nb, 7) * 32; g.W[p + 2] = q.seed; g.W[p + 3] = fl; g.C[p] = q.paint[0]; g.C[p + 1] = q.paint[1]; g.C[p + 2] = q.paint[2]; g.C[p + 3] = q.h >>> 24; return j; };
      const e = put(ax, 0, az, 1, 0, 0); put(bx, 0, bz, 1, u, 0); put(bx, top, bz, 1, u, vt); put(ax, top, az, 1, 0, vt); g.tri(e, e + 2, e + 1); g.tri(e, e + 3, e + 2);
      if (par) { const f = put(ax, H * 64, az, -1, 0, vt - par / FLOOR * 256); put(bx, H * 64, bz, -1, u, vt - par / FLOOR * 256); put(bx, top, bz, -1, u, vt); put(ax, top, az, -1, 0, vt); g.tri(f, f + 1, f + 2); g.tri(f, f + 2, f + 3); } }
    const co = []; for (let i = 0; i < n; i++) co.push(px(i), pz(i)); const t = earcut(co), b0 = r.n, y = H * 64; for (let i = 0; i < n; i++) { const j = r.n++, p = j * 4; r.P[p] = co[i * 2]; r.P[p + 1] = y; r.P[p + 2] = co[i * 2 + 1]; r.N[p + 1] = 127; r.K[p] = tin ? 21 : 20; r.K[p + 1] = q.h >>> 24; r.K[p + 2] = q.seed; }
    for (let i = 0; i < t.length; i += 3) { const a = t[i], c = t[i + 1], d = t[i + 2], s = (co[c * 2] - co[a * 2]) * (co[d * 2 + 1] - co[a * 2 + 1]) - (co[d * 2] - co[a * 2]) * (co[c * 2 + 1] - co[a * 2 + 1]); s < 0 ? r.tri(b0 + a, b0 + c, b0 + d) : r.tri(b0 + a, b0 + d, b0 + c); }
  }
  return { walls: g, roofs: r };
}
