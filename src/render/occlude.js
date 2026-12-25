// What the houses hide. Once per frame the outlines of the houses near the camera are drawn into a small horizon: for every column of the picture and
// for growing distances, how steep one has to look up to see past the houses closer than that. A box is hidden when it is farther away than those
// houses and lower than their edge in every column it covers. Always on the safe side: a column counts only when a house covers it completely, with
// its lowest and farthest part. Main camera only; shadows need things the camera does not see. Off with ?noocc, or OCC.on = false.
const NR = 26, GROW = 1.19, R0 = 5, RD = new Float32Array(NR), LG = 1 / Math.log(GROW); for (let i = 0; i < NR; i++) RD[i] = R0 * GROW ** i;
const LOWEST = -1e9, STEP = 4, UPR = new Uint8Array(400 * STEP), DNR = new Uint8Array(400 * STEP); /* distance in quarter metres -> ring, rounded to the safe side: UPR for what hides, DNR for what may be hidden */ for (let i = 0; i < UPR.length; i++) { UPR[i] = Math.max(0, Math.ceil(Math.log((i + 1) / STEP / R0) * LG - 1e-6)); DNR[i] = Math.max(0, Math.min(NR - 1, Math.floor(Math.log(i / STEP / R0) * LG + 1e-6))); }
// Numbers go between the functions here in typed arrays, not as arguments: arguments with fractions cost memory every call.
export class Occluder {
  constructor(bins = 1024, reach = 330) { this.N = bins; this.reach = Math.min(reach, RD[NR - 1]); this.on = true; this.ok = false; this.H = new Float32Array(NR * bins); this.M = new Float32Array(NR * (bins >> 4)); this.tI = new Float32Array(bins); this.tA = new Float32Array(bins); this.stamp = new Int32Array(bins); this.n = 0; this.pa = new Float32Array(bins); this.pi = new Float32Array(bins); this.ph = new Float32Array(bins); this.qa = new Float32Array(bins); this.qi = new Float32Array(bins); this.qh = new Float32Array(bins); this.x = this.y = this.z = 0; this.sx = this.sz = 0; this.b = new Float64Array(6); this.w = new Float64Array(4); this.f = new Float64Array(9); this.stats = { houses: 0, ms: 0 }; }
  /** Fewer columns and a shorter reach for phones. */
  light() { Object.assign(this, new Occluder(512, 230)); }
  /** squares: Map of city squares; c.occ = houses as [number of corners, height, x0, z0, x1, z1, x, z, x, z ...] in metres inside the square. sun: direction to the sun. */
  build(cam, squares, size, sun) {
    this.ok = false; if (!this.on || !cam.isPerspectiveCamera || cam.matrixWorld.elements[13] > 40) return; /* so high up nothing hides behind houses */ const t0 = performance.now(), e = cam.matrixWorld.elements, P = cam.projectionMatrixInverse.elements, N = this.N; let fx = -e[8], fz = -e[10]; const l = Math.hypot(fx, fz); if (l < 0.2) return; fx /= l; fz /= l; const rx = -fz, rz = fx; let U = 0;
    for (let i = 0; i < 4; i++) { const a = (i & 1 ? 1 : -1) * P[0] + P[8], b = (i & 2 ? 1 : -1) * P[5] + P[9], dx = e[0] * a + e[4] * b - e[8], dz = e[2] * a + e[6] * b - e[10], q = dx * fx + dz * fz; if (q < 0.25) return; U = Math.max(U, Math.abs((dx * rx + dz * rz) / q)); } // corners of the picture; looking steeply up or down there is no sensible horizon
    U *= 1.004; if (U > 4) return; const X = this.x = e[12], h = this.y = e[13], Z = this.z = e[14]; this.fx = fx; this.fz = fz; this.rx = rx; this.rz = rz; this.U = U; const k = this.k = N / 2 / U; this.H.fill(LOWEST); this.pa.fill(2); this.qa.fill(-1); if (sun) { const s = 1 / Math.max(sun.y, 0.22); this.sx = -sun.x * s; this.sz = -sun.z * s; }
    this.size = size; this.stats.houses = 0; const F = this.f; F[0] = fx; F[1] = fz; F[2] = rx; F[3] = rz; F[4] = U;
    squares.forEach(this.each ??= (c) => { const o = c.occ, size = this.size, w = this.w, F = this.f; if (!o) return; const ox = F[5] = c.cx * size - this.x, oz = F[6] = c.cz * size - this.z; w[0] = ox; w[1] = oz; w[2] = ox + size; w[3] = oz + size; if (this.out()) return;
      for (let i = 0; i < o.length;) { const n = o[i], j = i + 6; F[7] = o[i + 1] - this.y; i = j + n * 2; const x0 = w[0] = o[j - 4] + ox, z0 = w[1] = o[j - 3] + oz, x1 = w[2] = o[j - 2] + ox, z1 = w[3] = o[j - 1] + oz; if ((x0 < 0.6 && x1 > -0.6 && z0 < 0.6 && z1 > -0.6) || this.out()) continue; this.stats.houses++; this.house(o, j, n); } });
    // nearer houses hide what is behind farther ones too; then the lowest of every sixteen columns, for quick answers
    const H = this.H, M = this.M, W = N >> 4; for (let r = 1; r < NR; r++) for (let i = r * N, q = i + N; i < q; i++) if (H[i - N] > H[i]) H[i] = H[i - N]; for (let r = 0, m = 0; r < NR; r++) for (let w = 0; w < W; w++) { let v = 1e9; for (let i = r * N + w * 16, q = i + 16; i < q; i++) if (H[i] < v) v = H[i]; M[m++] = v; }
    this.ok = true; this.stats.ms = performance.now() - t0;
  }
  /** Box this.w (relative to the camera) outside the wedge of the picture or out of reach? */
  out() { const F = this.f, w = this.w, x0 = w[0], z0 = w[1], x1 = w[2], z1 = w[3], fx = F[0], fz = F[1], rx = F[2], rz = F[3], U = F[4], dx = Math.max(x0, 0, -x1), dz = Math.max(z0, 0, -z1); if (dx * dx + dz * dz > this.reach * this.reach) return true; const ax = U * fx, az = U * fz, a = ax - rx, b = az - rz, c = ax + rx, d = az + rz; return a * (a > 0 ? x1 : x0) + b * (b > 0 ? z1 : z0) < 0 || c * (c > 0 ? x1 : x0) + d * (d > 0 ? z1 : z0) < 0; }
  /** One house: outline o[j ...], n corners. */
  house(o, j, n) {
    const { tI, tA, stamp, H, N, f: F } = this, k = this.k, fx = F[0], fz = F[1], rx = F[2], rz = F[3], ox = F[5], oz = F[6], top = F[7], id = ++this.n, half = N / 2; let lo = 1e9, hi = -1e9; let bx = o[j + n * 2 - 2] + ox, bz = o[j + n * 2 - 1] + oz, pd = bx * fx + bz * fz, ps = bx * rx + bz * rz;
    for (let i = 0; i < n; i++) { const cx = o[j + i * 2] + ox, cz = o[j + i * 2 + 1] + oz, cd = cx * fx + cz * fz, cs = cx * rx + cz * rz, ex = cx - bx, ez = cz - bz, face = ez * bx - ex * bz < 0; let d0 = pd, s0 = ps, d1 = cd, s1 = cs; bx = cx; bz = cz; pd = cd; ps = cs; if (!face) continue; // only walls that look at the camera
      if (d0 < 0.5 || d1 < 0.5) { if (d0 < 0.5 && d1 < 0.5) continue; const t = (0.5 - d0) / (d1 - d0), sm = s0 + (s1 - s0) * t; if (d0 < 0.5) { d0 = 0.5; s0 = sm; } else { d1 = 0.5; s1 = sm; } }
      let i0 = 1 / d0, i1 = 1 / d1, u0 = s0 * i0 * k + half, u1 = s1 * i1 * k + half; if (u0 > u1) { let t = u0; u0 = u1; u1 = t; t = i0; i0 = i1; i1 = t; } if (u1 <= 0 || u0 >= N) continue; if (u0 < lo) lo = u0; if (u1 > hi) hi = u1; const small = ex * ex + ez * ez < 0.0108, g = u1 - u0 > 1e-6 ? (i1 - i0) / (u1 - u0) : 0, mn = i0 < i1 ? i0 : i1, mx = i0 < i1 ? i1 : i0;
      for (let b = u0 < 0 ? 0 : u0 | 0, q = u1 >= N ? N : Math.ceil(u1); b < q; b++) { const a = i0 + (b - u0) * g, c = a + g; let m = a < c ? a : c, w = a < c ? c : a; if (m < mn) m = mn; if (w > mx) w = mx; if (small) m = 1e-9; if (stamp[b] !== id) { stamp[b] = id; tI[b] = m; tA[b] = w; } else { if (m < tI[b]) tI[b] = m; if (w > tA[b]) tA[b] = w; } } }
    if (hi <= lo) return; const a = lo <= 0 ? 0 : Math.ceil(lo), b = hi >= N ? N : Math.floor(hi);
    for (let i = a; i < b; i++) if (stamp[i] === id) { const v = tI[i], d = STEP / v; if (d >= 1599) continue; const r = UPR[d | 0]; if (r >= NR) continue; const sl = top * (top > 0 ? v : tA[i]), q = i + r * N; if (sl > H[q]) H[q] = sl; }
    // columns covered only in part: two neighbours together may close one
    if (lo > 0 && a > 0 && stamp[a - 1] === id && a - 1 < b + 1) { const w = this.w, i = a - 1; w[0] = lo - i; w[1] = 1; w[2] = tI[i]; w[3] = top * (top > 0 ? tI[i] : tA[i]); this.part(i); } if (hi < N && b >= a && stamp[b] === id) { const w = this.w; w[0] = 0; w[1] = hi - b; w[2] = tI[b]; w[3] = top * (top > 0 ? tI[b] : tA[b]); this.part(b); }
  }
  /** Column i is covered from share w[0] to share w[1] by one house (one of them is an edge of the column); w[2] 1/distance, w[3] steepness. */
  part(i) {
    const { pa, pi, ph, qa, qi, qh, w } = this, a = w[0], b = w[1], inv = w[2], slope = w[3]; let v = 0, s = 0; // p: covers the right end from share pa on; q: covers the left end up to share qa
    if (b >= 1) { if (qa[i] >= a - 1e-3) { v = Math.min(inv, qi[i]); s = Math.min(slope, qh[i]); } if (a < pa[i]) { pa[i] = a; pi[i] = inv; ph[i] = slope; } }
    else { if (pa[i] <= b + 1e-3) { v = Math.min(inv, pi[i]); s = Math.min(slope, ph[i]); } if (b > qa[i]) { qa[i] = b; qi[i] = inv; qh[i] = slope; } }
    if (v > 0) { const d = STEP / v; if (d < 1599) { const r = UPR[d | 0], q = i + r * this.N; if (r < NR && s > this.H[q]) this.H[q] = s; } }
  }
  /** Is this box (world metres) certainly hidden? */
  hidden(x0, y0, z0, x1, y1, z1) { const b = this.b; b[0] = x0; b[1] = y0; b[2] = z0; b[3] = x1; b[4] = y1; b[5] = z1; return this.hides(); }
  /** The same for the box in this.b. */
  hides() {
    if (!this.ok) return false; const { N, k, f: F, b: Q } = this, fx = F[0], fz = F[1], rx = F[2], rz = F[3], x0 = Q[0] - this.x, z0 = Q[2] - this.z, x1 = Q[3] - this.x, y1 = Q[4], z1 = Q[5] - this.z; const d0 = fx * (fx > 0 ? x0 : x1) + fz * (fz > 0 ? z0 : z1); if (d0 < R0 + 0.01) return false; const d1 = fx * (fx > 0 ? x1 : x0) + fz * (fz > 0 ? z1 : z0), top = y1 - this.y + 0.05, sl = top > 0 ? top / d0 : top / d1;
    // columns from the four corners
    let lo = 1e9, hi = -1e9; { const a = x0 * fx, b = x1 * fx, c = z0 * fz, d = z1 * fz, e = x0 * rx, f = x1 * rx, g = z0 * rz, h = z1 * rz; let u = (e + g) / (a + c); if (u < lo) lo = u; if (u > hi) hi = u; u = (f + g) / (b + c); if (u < lo) lo = u; if (u > hi) hi = u; u = (e + h) / (a + d); if (u < lo) lo = u; if (u > hi) hi = u; u = (f + h) / (b + d); if (u < lo) lo = u; if (u > hi) hi = u; }
    let a = Math.floor(lo * k + N / 2 - 0.05), b = Math.floor(hi * k + N / 2 + 0.05); if (a < 0) a = 0; if (b >= N) b = N - 1; if (b < a) return false; const r = d0 >= 399 ? NR - 1 : DNR[(d0 * STEP) | 0], H = this.H, M = this.M, o = r * N, w = r * (N >> 4);
    for (let i = a; i <= b;) { if (!(i & 15) && i + 15 <= b) { if (M[w + (i >> 4)] <= sl) return false; i += 16; } else { if (H[o + i] <= sl) return false; i++; } } return true;
  }
  /** The same for something standing at x, y, z (radius r, height h) together with the shadow it throws. */
  hiddenBody(x, y, z, r, h) { if (!this.ok) return false; const a = this.sx * (h + 0.3), b = this.sz * (h + 0.3), Q = this.b; Q[0] = x - r + (a < 0 ? a : 0); Q[1] = y - 0.1; Q[2] = z - r + (b < 0 ? b : 0); Q[3] = x + r + (a > 0 ? a : 0); Q[4] = y + h; Q[5] = z + r + (b > 0 ? b : 0); return this.hides(); }
}
export const OCC = new Occluder();
