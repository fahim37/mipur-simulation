// Stalls, carts, stools and crates on the footpath give way to a vehicle: they break up and fly, it goes on almost as fast as before. Which things these are, and where their triangles lie, comes with every square and every part of the map (world/stalls.js).
// On a hit the triangles are taken out of the big index buffer on the graphics card itself: they are copied into a small one, the place they came from is filled with zeros. The flying pieces are drawn from the same corners with the small buffer. Nothing is read back, nothing is sent again.
// They have no solid part any more and are gone after some seconds. Out of sight, after a minute and a half, the thing stands there again.
import * as THREE from 'three'; import { PIECES, FEET, FOOT } from '../world/stalls.js'; import { TileMesh } from '../world/meshes.js'; const bufOf = (ix) => ix?.buffer || ix?.glb;
const R = Math.random, cl = (x, a, b) => (x < a ? a : x > b ? b : x), CELL = 16, LIFE = 7.5, BACK = 90, ONE = { R: new Uint32Array([0, 3, 3, 3, 3, 3]), B: new Float32Array([-1, -1, -1, 1, 1, 1]), I: new Uint16Array(3) };
const y0 = (W, p) => W.height(p[0], p[2], 0.5, 0.6);
const M1 = new THREE.Matrix4(), M2 = new THREE.Matrix4(), V1 = new THREE.Vector3(), Q1 = new THREE.Quaternion(), S1 = new THREE.Vector3(), AX = new THREE.Vector3();
/** One piece of one mesh: drawn like the tiled mesh it comes from, with the same material and the same corners. */
class Bit extends TileMesh { constructor(src, g, at, n) { super(g, src.material, ONE); this.bytes = src.bytes; this._multiDrawStarts = new Int32Array([at]); this._multiDrawCounts = new Int32Array([n]); this._multiDrawCount = 1; this.name = 'bit'; this.frustumCulled = false; this.matrixAutoUpdate = false; this.renderOrder = src.renderOrder; this.layers.mask = src.layers.mask; Object.assign(this.userData, { depth: src.userData.depth, casc: src.userData.casc }); } pick() { this._multiDrawCount = 1; return true; } }
export class Stalls {
  constructor(g) { this.g = g; this.sets = new Map(); this.fly = []; this.gone = []; this.max = g.Q.lite ? 3 : g.Q.low ? 5 : 7; this.n = 0; g.world.stalls = this; const C = g.city; C.onPart = (q) => this.forget(q); C.onHome = (here) => { if (!here) for (const e of [...this.gone]) if (e.set.key === g.out) this.restore(e); }; }
  // ---------------------------------------------------------------- where they stand
  /** The things of a square (c: city.ch), of the first map (g.out) or of a part (q: city.parts.P), prepared once. */
  set(key, S, L, ox = 0, oz = 0) {
    let s = this.sets.get(key); if (s && s.S === S) return s; s = { key, S, L, ox, oz, bins: new Map(), d0: new Int32Array(S.n + 1), out: new Set(), hold: null }; for (let i = 0; i < S.D.length; i += 4) s.d0[S.D[i] + 1] = i + 4; for (let i = 0; i < S.n; i++) if (!s.d0[i + 1]) s.d0[i + 1] = s.d0[i];
    for (let i = 0; i < S.n; i++) { const x = S.H[i * 3], z = S.H[i * 3 + 1], k = Math.floor(x / CELL) * 65536 + Math.floor(z / CELL); (s.bins.get(k) || s.bins.set(k, []).get(k)).push(i); } s.tall = new Uint8Array(S.n); for (let i = 0; i < S.n * PIECES; i++) if (S.B[i * 3 + 1] > 3.2) s.tall[i / PIECES | 0] = 1; /* poles and street lamps */ this.sets.set(key, s); return s;
  }
  /** Everything round x, z that may hold such things: f(set). */
  round(x, z, f) {
    const g = this.g, C = g.city; for (let i = Math.floor((x - 9) / 256); i <= Math.floor((x + 9) / 256); i++) for (let j = Math.floor((z - 9) / 256); j <= Math.floor((z + 9) / 256); j++) { const k = g.map.idx(i, j), c = C.ch.get(k); if (c?.stalls /* also while its pictures are being made again: the solid parts are there */) f(this.set(c, c.stalls, null, i * 256, j * 256)); const q = C.parts?.owner.get(k); if (q?.stalls && q.L) f(this.set(q, q.stalls, q.L)); }
    if (g.out.stalls) f(this.set(g.out, g.out.stalls, g.lm.meshes)); for (const s of g.jobs?.tea.L || []) if (s.stalls && Math.abs(s.x - x) + Math.abs(s.z - z) < 12 && !this.wanted(s)) f(this.set(s, s.stalls, s.mesh));
  }
  /** A stall at which something is going on for the player stays where it is. */
  wanted(s) { const J = this.g.jobs, c = J.cur; return J.tea.cur === s || J.tea.drink && J.tea.near === s || !!c && !c.gig && (J.P[c.at] === s.q && J.i < 1); }
  /** Called for a vehicle that moves freely, before it bumps into anything: whatever light thing it is about to touch flies. */
  sweep(b, dt) {
    const v = Math.hypot(b.vx, b.vz); if (v < 0.25 || b.y > 1.4) return; const s = Math.sin(b.yaw), c = Math.cos(b.yaw), go = dt * 1.5 + 0.02; this.round(b.x, b.z, (T) => { const x = b.x - T.ox, z = b.z - T.oz, H = T.S.H, D = T.S.D, r = b.rad + 3; for (let i = Math.floor((x - r) / CELL); i <= Math.floor((x + r) / CELL); i++) for (let j = Math.floor((z - r) / CELL); j <= Math.floor((z + r) / CELL); j++) { const l = T.bins.get(i * 65536 + j); if (l) for (const id of l) { if (T.out.has(id) || T.tall[id] && (v < 2.2 || b.s[5] < 150)) continue; /* a pole holds against a bicycle and against someone parking */ const q = H[id * 3 + 2] + b.rad + v * go, dx = H[id * 3] - x, dz = H[id * 3 + 1] - z; if (dx * dx + dz * dz > q * q) continue;
      let hit = false; for (let k = T.d0[id]; k < T.d0[id + 1] && !hit; k += 4) for (const cz of b.cz) { const px = x + s * cz, pz = z + c * cz, m = D[k + 3] + b.r + 0.05; if ((D[k + 1] - px) ** 2 + (D[k + 2] - pz) ** 2 < m * m || (D[k + 1] - px - b.vx * go) ** 2 + (D[k + 2] - pz - b.vz * go) ** 2 < m * m) { hit = true; break; } } if (hit) this.hit(T, id, b, v); } } });
  }
  // ---------------------------------------------------------------- a hit
  hit(T, id, b, v) {
    const g = this.g, P = g.player, me = b === P.car, H = T.S.H, x = H[id * 3] + T.ox, z = H[id * 3 + 1] + T.oz, big = cl(H[id * 3 + 2] / 1.1, 0.35, 1.2), m = b.s[5], far = Math.hypot(x - P.x, z - P.z); this.break(T, id, b.vx, b.vz, b); this.n++;
    // a car hardly notices, a bicycle does; many at once are not many times as bad
    const t = g.time; if ((b.stT || 0) < t) { b.stT = t + 0.5; b.stL = 0; } const k = Math.min(cl(0.065 * Math.sqrt(1300 / m), 0.008, 0.2) * big, Math.max(0, (m > 1000 ? 0.11 : 0.24) - b.stL)); b.stL += k; b.vx *= 1 - k; b.vz *= 1 - k; if (b.s[7]) b.w += (R() - 0.5) * 0.5 * big; else b.pitV -= 0.25 * big * Math.min(1, v / 10);
    if (far < 80) { const y = g.world.height(x, z, b.y + 0.2) + 0.3; if ((this.sT || 0) < t) { this.sT = t + 0.07; g.sfx(R() < 0.5 && v > 5 ? 'smash' : 'crash_small', { x, y, z }, cl(v / 16, 0.25, 0.8) * Math.min(1, big + 0.2)); if (R() < 0.45) g.after(0.12, () => g.sfx('tea_glass', { x, y, z }, 0.35)); } for (let i = 0; i < (g.Q.low ? 3 : 6); i++) g.fx.dust(x + (R() - 0.5) * 1.2, y, z + (R() - 0.5) * 1.2, 0.9); }
    if (me) { g.cam.bump(cl(v * 0.012, 0.03, 0.22) * big); g.stat?.('stalls'); } g.peds.scare(x, z, 4.5, 0.7);
  }
  /** Takes the thing out of the picture and out of the way, and sends its pieces off with about the speed vx, vz. */
  break(T, id, vx, vz, b) {
    if (T.out.has(id)) return; T.out.add(id); const g = this.g, e = { set: T, id, t: g.time, x: T.S.H[id * 3] + T.ox, z: T.S.H[id * 3 + 1] + T.oz, cut: [], solid: [], lamp: [] }; this.gone.push(e); this.open(T, id, e); this.dark(T, e); if (this.fly.length >= this.max) this.land(this.fly[0]); const F = { e, t: 0, L: [] }; this.cut(T, id, e, F, vx, vz, b); if (F.L.length) this.fly.push(F);
    if (T.key.folk) g.jobs.tea.knocked(T.key);
  }
  /** Its solid part. */
  open(T, id, e) {
    const S = T.S, W = this.g.world; if (T.key.own) return; /* tea.js, knocked() */
    if (!T.L) { const L = T.key.circles; for (let i = 0; i < S.C.length; i += 2) if (S.C[i + 1] === id) { const k = S.C[i] * 5 + 2; e.solid.push([L, k, L[k]]); L[k] = 0; } return; }
    for (let i = T.d0[id]; i < T.d0[id + 1]; i += 4) { const x = S.D[i + 1], z = S.D[i + 2]; for (let u = -1; u <= 1; u++) for (let v = -1; v <= 1; v++) for (const c of (u || v) && Math.floor((x + u * 0.01) / CELL) === Math.floor(x / CELL) && Math.floor((z + v * 0.01) / CELL) === Math.floor(z / CELL) ? [] : W.circ.get(W.key(x + u * 0.01, z + v * 0.01)) || []) if (Math.abs(c[0] - x) < 0.004 && Math.abs(c[1] - z) < 0.004 && c[4] > -50) { e.solid.push([c, 3, c[3]], [c, 4, c[4]]); c[3] = -99; c[4] = -98; } }
  }
  /** The bulb that hung over it. */
  dark(T, e) { const L = T.key.lamps, r = 1.7; if (T.tall[e.id]) { for (let i = 0; !T.L && L && i < L.length; i += 4) if (L[i + 1] > 4.5 && Math.hypot(L[i] - e.x, L[i + 2] - e.z) < 2.4) { e.lamp.push([L, i, L[i]]); L[i] = -1e6; } return; } if (!T.L && L) { for (let i = 0; i < L.length; i += 4) if (Math.abs(L[i] - e.x) < r && Math.abs(L[i + 2] - e.z) < r && L[i + 1] > 1.8 && L[i + 1] < 2.3) { e.lamp.push([L, i, L[i]]); L[i] = -1e6; } } else for (const l of T.key.lamps || []) if (Math.abs(l[0] - e.x) < r && Math.abs(l[2] - e.z) < r && l[1] > 1.8 && l[1] < 2.3) { e.lamp.push([l, 0, l[0]]); l[0] = -1e6; } }
  mesh(T, key) { return T.L ? T.L[key] : T.key.det?.find(m => m.name === 'det-' + key); }
  /** gl calls in between leave three.js's own vertex arrays alone. */
  with(f) { const gl = this.gl ??= this.g.R.getContext(), was = gl.getParameter(gl.VERTEX_ARRAY_BINDING); gl.bindVertexArray(this.vao ??= gl.createVertexArray()); const r = f(gl); gl.bindBuffer(gl.COPY_READ_BUFFER, null); gl.bindBuffer(gl.COPY_WRITE_BUFFER, null); gl.bindVertexArray(was); return r; }
  /** Zeros as an index buffer, long enough for n bytes. */
  zeros(gl, n) { if (this.zn >= n) return this.zb; if (this.zb) gl.deleteBuffer(this.zb); this.zb = gl.createBuffer(); this.zn = Math.max(n, 65536); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, this.zb); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint8Array(this.zn), gl.STATIC_DRAW); return this.zb; }
  cut(T, id, e, F, vx, vz, b) {
    const g = this.g, S = T.S, low = g.Q.low, P = []; for (let p = 0; p < PIECES; p++) P.push(null); const lo = id * 8, hi = lo + 8;
    for (const key in S.runs) {
      const src = this.mesh(T, key), A = S.runs[key], ix = bufOf(src?.geometry.index); if (!ix) continue; const by = src.bytes, L = []; let n = 0; for (let i = 0; i < A.length; i += 3) if (A[i] >= lo && A[i] < hi) { L.push([A[i] & 7, A[i + 1], A[i + 2]]); n += A[i + 2]; } if (!n) continue; L.sort((a, c) => a[0] - c[0]);
      const small = this.with((gl) => { const z = this.zeros(gl, n * by), to = gl.createBuffer(); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, to); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, n * by, gl.STATIC_DRAW); gl.bindBuffer(gl.COPY_READ_BUFFER, ix); let o = 0; for (const r of L) { gl.copyBufferSubData(gl.COPY_READ_BUFFER, gl.ELEMENT_ARRAY_BUFFER, r[1] * by, o * by, r[2] * by); r.push(o); o += r[2]; } gl.bindBuffer(gl.COPY_READ_BUFFER, z); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ix); for (const r of L) gl.copyBufferSubData(gl.COPY_READ_BUFFER, gl.ELEMENT_ARRAY_BUFFER, 0, r[1] * by, r[2] * by); return to; }); e.cut.push({ key, L, by, small });
      const G = new THREE.BufferGeometry(); for (const a in src.geometry.attributes) G.setAttribute(a, src.geometry.attributes[a]); G.setIndex(new THREE.GLBufferAttribute(small, by === 4 ? 5125 : 5123, 1, by, n)); G.boundingSphere = src.geometry.boundingSphere; e.geo = (e.geo || []).concat(G);
      for (let i = 0; i < L.length;) { const p = L[i][0], at = L[i][3]; let m = 0; while (i < L.length && L[i][0] === p) m += L[i++][2]; const bit = new Bit(src, G, at * by, m), q = (P[p] ??= { L: [] }); q.L.push(bit); bit.src = src.matrixWorld; g.scene.add(bit); }
    }
    const sp = Math.hypot(vx, vz), ux = vx / (sp || 1), uz = vz / (sp || 1), y0 = g.world.height(e.x, e.z, 0.4, 0.6); P.forEach((q, p) => { if (!q) return; const o = (id * PIECES + p) * 3, B = S.B, c = [B[o] + T.ox, B[o + 1], B[o + 2] + T.oz], K = q.K = S.K.subarray((id * PIECES + p) * FOOT, (id * PIECES + p + 1) * FOOT); q.c = c; q.p = [...c]; q.r = 0; for (let i = 0; i < FEET * 3; i += 3) q.r = Math.max(q.r, Math.hypot(K[i], K[i + 1], K[i + 2]) / 1000); q.n = K.subarray(FEET * 3); q.q = new THREE.Quaternion(); q.k = 1; q.dead = false;
      // away to the side he passes it, over the bonnet when it is tall; light things go further
      const dx = c[0] - (b?.x ?? e.x - ux), dz = c[2] - (b?.z ?? e.z - uz), side = -dx * uz + dz * ux, f = sp * (0.55 + R() * 0.5), l = cl(side, -1, 1) * (1.2 + sp * 0.18) + (R() - 0.5) * 2.4, hi2 = c[1] > 1 ? 0.7 : 1; q.v = [ux * f - uz * l, (1.6 + R() * 2 + sp * 0.11) * hi2, uz * f + ux * l]; q.w = [(R() - 0.5) * 9, (R() - 0.5) * 7, (R() - 0.5) * 9]; if (T.tall[id]) { q.v[0] *= 0.6; q.v[1] *= 0.5; q.v[2] *= 0.6; const t = 1 + R() * 1.4; q.w = [uz * t, (R() - 0.5) * 1.5, -ux * t]; } /* heavy: it topples the way he drives */ q.y0 = y0; this.put(q); F.L.push(q); }); void low;
  }
  /** Matrix of a piece: turned about its own middle. */
  put(q) { V1.set(-q.c[0], -q.c[1], -q.c[2]); M1.makeTranslation(V1.x, V1.y, V1.z); M2.compose(V1.set(q.p[0], q.p[1], q.p[2]), q.q, S1.setScalar(Math.max(0.001, q.k))).multiply(M1); for (const m of q.L) { m.matrix.multiplyMatrices(M2, m.src); m.matrixWorld.copy(m.matrix); m.matrixWorldNeedsUpdate = true; } }
  land(F) { const i = this.fly.indexOf(F); if (i >= 0) this.fly.splice(i, 1); for (const q of F.L) for (const m of q.L) this.g.scene.remove(m); F.L.length = 0; for (const G of F.e.geo || []) { for (const a in G.attributes) G.deleteAttribute(a); /* the corners belong to the square */ G.index = null; G.dispose(); } F.e.geo = null; }
  /** Near the ground: stands on its outermost corners, each with the ground below it, and tips over until it lies on its broad side, along the slope or the kerb. */
  rest(q, dt, w, W) {
    const g = this.g, K = q.K, v = q.v, p = q.p, e = M2.makeRotationFromQuaternion(q.q).elements, gy = y0(W, p); let up = -1, xx = 0.02, zz = 0.02, xz = 0, xh = 0, zh = 0;
    for (let i = 0; i < FEET; i++) { const a = K[i * 3] / 1000, b = K[i * 3 + 1] / 1000, c = K[i * 3 + 2] / 1000, x = e[0] * a + e[4] * b + e[8] * c, y = e[1] * a + e[5] * b + e[9] * c, z = e[2] * a + e[6] * b + e[10] * c; let h = W.height(p[0] + x, p[2] + z, 0.5, 0.6); if (Math.abs(h - gy) > 0.45) h = gy; h -= gy; up = Math.max(up, h + gy - y - p[1]); xx += x * x; zz += z * z; xz += x * z; xh += x * h; zh += z * h; }
    if (up < 0) return; const s = Math.hypot(v[0], v[2]); let flat = true; p[1] += Math.min(up, 0.02 + dt * 6); if (v[1] < -1.2) { v[1] *= -0.28; if (s > 2 && R() < 0.4) g.fx.dust(p[0], gy, p[2], 0.6); } else v[1] = 0; const f = Math.exp(-dt * 7); v[0] *= f; v[2] *= f; for (let j = 0; j < 3; j++) q.w[j] *= Math.exp(-dt * 9);
    const D = xx * zz - xz * xz, sx = cl((xh * zz - zh * xz) / D, -0.4, 0.4), sz = cl((zh * xx - xh * xz) / D, -0.4, 0.4), l = Math.hypot(sx, 1, sz), N = q.n; V1.set(N[0], N[1], N[2]).normalize().applyQuaternion(q.q); S1.set(-sx / l, 1 / l, -sz / l); if (V1.dot(S1) < 0) V1.negate(); AX.crossVectors(V1, S1); const n = AX.length(); if (n > 0.03) { q.q.premultiply(Q1.setFromAxisAngle(AX.divideScalar(n), Math.min(Math.atan2(n, V1.dot(S1)), dt * (2.2 + 5 * n)))); flat = false; }
    if (flat && s < 0.15 && Math.abs(v[1]) < 0.3 && w < 0.5 && up < 0.02) q.dead = true;
  }
  // ---------------------------------------------------------------- whole again
  restore(e) { const i = this.gone.indexOf(e); if (i < 0) return; for (const F of [...this.fly]) if (F.e === e) this.land(F); this.gone.splice(i, 1); const T = e.set; this.with((gl) => { for (const c of e.cut) { const ix = bufOf(this.mesh(T, c.key)?.geometry.index); if (ix) { gl.bindBuffer(gl.COPY_READ_BUFFER, c.small); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, ix); for (const r of c.L) gl.copyBufferSubData(gl.COPY_READ_BUFFER, gl.ELEMENT_ARRAY_BUFFER, r[3] * c.by, r[1] * c.by, r[2] * c.by); } gl.deleteBuffer(c.small); } }); for (const [a, k, v] of e.solid) a[k] = v; for (const [a, k, v] of e.lamp) a[k] = v; T.out.delete(e.id); if (T.key.folk) { T.key.away = false; this.g.jobs.tea.solid(T.key, true); } }
  /** A square or part goes, with all its buffers: only what is ours is thrown away. */
  forget(key) { const T = this.sets.get(key); if (!T) return; this.sets.delete(key); for (const F of [...this.fly]) if (F.e.set === T) this.land(F); for (let i = this.gone.length - 1; i >= 0; i--) { const e = this.gone[i]; if (e.set !== T) continue; this.gone.splice(i, 1); const gl = this.gl; for (const c of e.cut) gl?.deleteBuffer(c.small); } }
  step(dt) {
    { const P = this.g.player, b = P.st === 'drive' ? P.car : null, v = b ? Math.hypot(b.vx, b.vz) : 0; if (v > 5) for (const s of this.g.jobs.tea.L) { if (!s.on || !s.stalls) continue; const dx = s.x - b.x, dz = s.z - b.z, a = (dx * b.vx + dz * b.vz) / v; if (a > 0 && a < v * 1.25 + 3 && Math.abs(dx * b.vz - dz * b.vx) / v < 2.1 && !this.wanted(s)) this.g.jobs.tea.startle(s); } }
    if (!this.zb && this.g.city.R) this.with((gl) => this.zeros(gl, 4)); /* not at the first hit */
    const g = this.g, W = g.world; for (let i = this.fly.length - 1; i >= 0; i--) { const F = this.fly[i]; F.t += dt; if (F.t > LIFE) { this.land(F); continue; } const k = cl((LIFE - F.t) / 0.7, 0, 1);
      for (const q of F.L) { if (q.dead && k === 1) continue; if (!q.dead) { const v = q.v, p = q.p; v[1] -= 11 * dt; const d = 1 - dt * 0.35; v[0] *= d; v[2] *= d; const x = p[0] + v[0] * dt, z = p[2] + v[2] * dt; if (W.kind(x, z) === 15) { v[0] *= -0.3; v[2] *= -0.3; } else { p[0] = x; p[2] = z; } p[1] += v[1] * dt; const w = Math.hypot(...q.w); if (w > 0.01) { AX.set(q.w[0] / w, q.w[1] / w, q.w[2] / w); q.q.premultiply(Q1.setFromAxisAngle(AX, w * dt)); }
          if (p[1] < y0(W, p) + q.r + 0.02) this.rest(q, dt, w, W); }
        q.k = k; this.put(q); } }
    if ((this.bT = (this.bT || 0) - dt) < 0) { this.bT = 1.1; const P = g.player; for (const e of [...this.gone]) if (g.time - e.t > (e.set.key.folk ? BACK * 0.6 : BACK) && Math.hypot(e.x - P.x, e.z - P.z) > 60 && !g.police.shown(e.x, e.z, 60) && !g.cars.near(e.x, e.z, 2.5)) { this.restore(e); break; } }
  }
}

