// Where people walk: on the footpath where there is one, round the corner, over the road when there is a gap. Mixed into Peds.
// A walker's path p.path = { e, s, dir, sd }: road e, metres along it, direction, side (+1 right of the road's own direction).
// p.cr: 0 walks along, 1 on his way to the kerb or waiting there, 2 on the road. p.tx p.tz: the far side. p.cu p.cw: his way over, a unit vector.
const O = {}, C1 = {}, P0 = { x: 0, z: 0 }, TAU = Math.PI * 2, wrap = (a) => a - TAU * Math.round(a / TAU), cl = (x, a, b) => (x < a ? a : x > b ? b : x);
const STEP = 4, TRY_BIG = [1.3, 1.7, 1.0, 2.2, 0.7, 2.8], TRY = [0.65, 0.9, 0.45, 1.2, 1.6], lane = (k) => k === 1 || k === 2;
export const isRoad = lane;
export const WALK = {
  /** Metres from the rim of the carriageway to the line where people walk beside road e at s; below zero there is no footpath and they keep to the rim. Looked up once per 4 m, remembered. */
  breadth(e, sd, s) {
    const G = this.graph, k = e * 2 + (sd > 0 ? 1 : 0), n = Math.ceil(G.len[e] / STEP) + 1, i = cl(Math.round(s / STEP), 0, n - 1); let T = this.ways.get(k); if (!T) this.ways.set(k, T = new Int8Array(n).fill(-128)); let v = T[i]; if (v !== -128) return v / 10;
    const W = this.world, big = this.map.A.eF[e] & 16, w = G.width(e) / 2, q = Math.min(G.len[e], i * STEP); G.pos(e * 2, q, 0, O); const x = O.x, z = O.z, rx = -O.dz * sd, rz = O.dx * sd; if (!W.city?.ch.get(this.map.idx(Math.floor(x / 256), Math.floor(z / 256)))?.grid) return big ? 1.35 : 0.5;
    v = -5; const L = big ? TRY_BIG : TRY; for (let j = 0; j < L.length; j++) { const px = x + rx * (w + L[j]), pz = z + rz * (w + L[j]), g = W.kind(px, pz); if (lane(g) || g === 15 || g === 6 || g === 4) continue; P0.x = px; P0.z = pz; W.push(P0, 0.27, 0.1, 1.4); if (Math.abs(P0.x - px) + Math.abs(P0.z - pz) > 0.05 || this.inStall(px, pz)) continue; v = Math.round(L[j] * 10); break; }
    T[i] = v; return v / 10;
  },
  /** The tea stall whose counter covers a point, or null. */
  inStall(x, z) { const L = this.g.jobs?.tea?.L; if (L) for (let i = 0; i < L.length; i++) { const s = L[i]; if (!s.put) continue; const dx = x - s.x, dz = z - s.z; if (Math.abs(dx) > 3 || Math.abs(dz) > 3) continue; const lx = dx * s.c - dz * s.s, lz = dx * s.s + dz * s.c; if (Math.abs(lx) < 1.35 && lz > -1.2 && lz < 0.86) return s; } return null; },
  side(e, dir, sd, s = 0) { return sd * (this.graph.width(e) / 2 + this.breadth(e, sd, s)); },
  /** What comes at the end of his road: the next road round the corner on his side. Sets p.nf (road, -1 none), p.ns side, p.nt0 where he starts on it, p.end where he leaves this one. */
  corner(p) {
    const a = p.path, G = this.graph, A = this.map.A, e = a.e, L = G.len[e], n = a.dir > 0 ? A.eB[e] : A.eA[e], out = a.dir > 0 ? e * 2 + 1 : e * 2; p.ck = e * 4 + (a.dir > 0 ? 2 : 0) + (a.sd > 0 ? 1 : 0); p.nf = -1; p.go = -1;
    const at = (d) => { G.pos(d, Math.min(5, G.len[d >> 1] * 0.6), 0, O); return Math.atan2(O.z - A.nXZ[n * 2 + 1], O.x - A.nXZ[n * 2]); }, a0 = at(out), hand = a.sd * (out & 1 ? -1 : 1); let best = 7, f = -1; /* clockwise when he is on the right of the road seen from the junction */
    for (let j = G.off[n]; j < G.off[n + 1]; j++) { const d = G.adj[j], q = d >> 1; if (d === out || A.eF[q] & 2 || A.eK[q] > 8) continue; let t = (at(d) - a0) * hand; t -= TAU * Math.floor(t / TAU); if (t < 0.12) t += TAU; if (t < best) { best = t; f = d; } }
    if (f < 0) { p.end = a.dir > 0 ? L - 1 : 1; return; } const q = f >> 1, sd = -hand * (f & 1 ? -1 : 1); if (A.eF[q] & 16 && A.eF[q] & 1 && sd > 0) { p.end = a.dir > 0 ? L - 1 : 1; return; }
    const oe = Math.abs(this.side(e, 0, a.sd, a.dir > 0 ? L : 0)), of = Math.abs(this.side(q, 0, sd, f & 1 ? G.len[q] : 0)); let te = 0, tf = 0; if (best < 2.7) { const s = Math.max(0.25, Math.sin(best)), c = Math.cos(best); te = cl((of + oe * c) / s, 0, Math.min(16, L * 0.45)); tf = cl((oe + of * c) / s, 0, Math.min(16, G.len[q] * 0.45)); }
    p.nf = q; p.ns = sd; p.nt0 = f & 1 ? G.len[q] - tf : tf; p.nd = f & 1 ? -1 : 1; p.end = a.dir > 0 ? L - te : te;
    /* what he does there: round the corner, over the side street and straight on, or over his own street first */ const r = Math.random(); p.go = p.over ? 0 : best > 2.7 && best < 3.6 ? (r < 0.86 ? 0 : 1) : r < 0.34 ? 0 : r < 0.8 ? 2 : 1; p.over = false; if (G.len[q] < 9 && p.go === 2) p.go = 0; if (L < 9 && p.go === 1) p.go = 0;
  },
  /** At the end of the road: round the corner. */
  turn(p) { const a = p.path; if (p.nf < 0) { a.dir = -a.dir; p.ck = -1; return; } a.e = p.nf; a.sd = p.ns; a.dir = p.nd; a.s = p.nt0; const g = p.go; this.corner(p); if (g === 2) p.xs = a.s + a.dir * (2 + p.nt * 2); },
  /** Over the road from where he is on his path. back: afterwards he goes the other way along it (straight on over a side street). False when there is no way over here. */
  over(p, back) {
    const a = p.path, c = p.c, G = this.graph, W = this.world, A = this.map.A, e = a.e, sd = a.sd; p.xs = undefined; G.pos(e * 2, a.s, 0, O); const ux = O.dz * sd, uz = -O.dx * sd, w = G.width(e), rim = (c.x - O.x) * -ux + (c.z - O.z) * -uz - w / 2; if (rim > 6 || rim < -2.5) return false; let l = 0, to = null; const X = c.x, Z = c.z;
    if (!(A.eF[e] & 16)) { l = rim + w + Math.max(0.3, this.breadth(e, -sd, a.s)); if (lane(W.kind(X + ux * l, Z + uz * l)) && this.breadth(e, -sd, a.s) > 0) return false; }
    else { let run = 0, seen = 0; for (let q = 0.5; q < 46; q += 0.5) { const k = W.kind(X + ux * q, Z + uz * q); if (lane(k)) { seen = q; run = 0; } else if (k === 15) return false; else if (seen > 3 && k !== 4 && k !== 10 && (run += 0.5) >= 1.5) { l = q - 0.4; break; } } if (!l) return false; }
    if (W.ray(X, Z, ux, uz, l, 0.8) < l) return false; const tx = X + ux * l, tz = Z + uz * l; P0.x = tx; P0.z = tz; W.push(P0, 0.25, 0.1, 1.4); if (Math.abs(P0.x - tx) + Math.abs(P0.z - tz) > 0.6) return false;
    if (A.eF[e] & 16) { to = G.nearest(tx, tz, 22, (q) => !(A.eF[q] & 2) && A.eK[q] < 9); if (!to) return false; G.pos(to.e * 2, to.s, 0, O); const s2 = Math.sign((tx - O.x) * -O.dz + (tz - O.z) * O.dx) || 1; if (A.eF[to.e] & 16 && A.eF[to.e] & 1 && s2 > 0) return false; const same = O.dx * uz - O.dz * ux; a.e = to.e; a.s = to.s; a.sd = s2; void same; }
    else a.sd = -sd; if (back) { a.dir = -a.dir; p.over = true; } this.corner(p); this.cross(p, P0.x, P0.z); return true;
  },
  /** Start on a straight way to x, z with a road in between (or out of one). */
  cross(p, x, z) { const c = p.c, dx = x - c.x, dz = z - c.z, l = Math.hypot(dx, dz) || 1; p.tx = x; p.tz = z; p.cu = dx / l; p.cw = dz / l; p.cr = lane(this.world.kind(c.x, c.z)) ? 2 : 1; p.crossing = p.cr === 2; p.wt = 0; p.gapT = 0; p.hur = 1; p.x0 = 0; p.st = 'walk'; p.ckT = 1.4; p.ckX = c.x; p.ckZ = c.z; },
  uncross(p) { p.tries = 0; p.cr = 0; p.crossing = false; p.hur = 1; p.wt = 0; p.stand = false; },
  /** Is there a gap? 0 yes, 1 only if somebody brakes for him, 2 no. l: metres of road before him. */
  gap(x, z, ux, uz, l, v) {
    const L = this.g.cars.list, nx = -uz, nz = ux; let r = 0; for (let i = 0; i < L.length; i++) { const b = L[i], dx = b.x - x, dz = b.z - z; if (dx * dx + dz * dz > 3600 || Math.abs(b.y - 0.2) > 2) continue; const vn = b.vx * nx + b.vz * nz, s = Math.abs(vn); if (s < 0.5) continue; const q = dx * nx + dz * nz, hl = b.M.len / 2 + 0.6, hw = b.M.wid / 2 + 0.55, on = Math.abs(q) < hl; if (!on && q * vn > 0) continue; const t0 = on ? 0 : (Math.abs(q) - hl) / s; if (t0 > 12) continue; const t1 = (hl + (q * vn > 0 ? -Math.abs(q) : Math.abs(q))) / s, al = dx * ux + dz * uz + (b.vx * ux + b.vz * uz) * Math.min(t0, 3); if (al < -hw || al > l + hw) continue;
      const a = Math.max(0, al - hw) / v, e = (al + hw) / v; if (t0 > e + 0.5 || t1 < a - 0.3) continue; const vb = Math.hypot(b.vx, b.vz); if (b.ai && vb < 7.5 && vb * vb / 8 + vb * 0.4 < Math.abs(q) - hl) r = 1; else return 2; } return r;
  },
  /** One step of somebody on his way over a road. */
  crossStep(p, c, dt) {
    const W = this.world, dx = p.tx - c.x, dz = p.tz - c.z, l = Math.hypot(dx, dz) || 1, here = lane(W.kind(c.x, c.z)); let v = this.wv * p.pace; const ux = p.cu, uz = p.cw; if (l < 0.7 || (l < 1.6 && !here && p.cr === 2) || dx * ux + dz * uz < -0.3) { this.uncross(p); if (p.st === 'walk') c.clip = this.gait(p); return; }
    p.gapT -= dt; if (p.cr === 1) { if (lane(W.kind(c.x + ux * 0.75, c.z + uz * 0.75)) || here) { /* at the kerb: look both ways */
          if (!p.stand) { p.stand = true; p.v = 0; } if (p.gapT < 0) { p.gapT = 0.25 + p.nt * 0.1; let m = 1; for (let k = 0; m < 16; m += 1) if (lane(W.kind(c.x + ux * m, c.z + uz * m))) k = 1; else if (k) break; const g = this.gap(c.x, c.z, ux, uz, m, v * 1.1); if (!g || (g === 1 && p.wt > (here ? 1 : 2.5 + p.nt * 6))) { p.cr = 2; p.crossing = true; p.hand = g === 1; p.hur = g || p.nt > 0.6 ? 1.25 : 1.05; p.stand = false; c.look = 0; p.wt = 0; } }
          if (p.stand) { p.wt += dt; if (c.clip !== 'idle') { c.clip = 'idle'; c.speed = 1; } c.yaw += wrap(Math.atan2(-ux, -uz) - c.yaw) * Math.min(1, dt * 5); p.lk += (Math.sin(p.wt * 1.7 + p.nt * 6) * 1.05 - p.lk) * Math.min(1, dt * 4); c.look = p.lk; if (p.wt > (here ? 5 : 26)) { /* no way over here today */ this.uncross(p); this.resume(p); } return; } } }
    else { if (p.gapT < 0) { p.gapT = 0.3; const g = this.gap(c.x, c.z, ux, uz, Math.min(l, 5), v * p.hur); p.hur = g === 2 ? 1.9 : g ? 1.4 : Math.max(1.05, p.hur - 0.1); } if (!here && p.x0 && l > 3 && lane(W.kind(c.x + ux * 0.9, c.z + uz * 0.9))) { p.cr = 1; p.crossing = false; p.gapT = 0; p.x0 = 0; return; } /* half way, on the median: look again */ if (here) p.x0 = 1; }
    v *= p.hur; const want = Math.atan2(-dx, -dz); if ((this.k + p.n) % 6 === 0) this.steer(p, want, v); p.av += cl(p.at - p.av, -dt * 5, dt * 5); p.v += (v * Math.max(p.cr === 2 ? 0.3 : 0.12, p.slow) - p.v) * Math.min(1, dt * 6); const go = want + p.av; c.yaw += wrap(go - c.yaw) * Math.min(1, dt * 7); c.x -= Math.sin(go) * p.v * dt; c.z -= Math.cos(go) * p.v * dt; const cp = this.gait(p); if (c.clip !== cp) c.clip = cp;
    if ((this.k + p.n) % 3 === 0) { P0.x = c.x; P0.z = c.z; if (W.push(P0, 0.24, c.y, 1.4)) { c.x += cl(P0.x - c.x, -0.08, 0.08); c.z += cl(P0.z - c.z, -0.08, 0.08); } } if ((p.ckT -= dt) < 0) { p.ckT = 1.2; const m = (c.x - p.ckX) ** 2 + (c.z - p.ckZ) ** 2; p.ckX = c.x; p.ckZ = c.z; if (m < 0.16) { /* a post, a tree, a parked cart where he wants to step up: a little further along, else back */
        const a = p.path, n = (p.tries = (p.tries || 0) + 1); if (n > 3) { this.uncross(p); this.resume(p, true); return; } a.s = cl(a.s + (n & 1 ? 2.6 : -4.4) * a.dir, 0, this.graph.len[a.e]); this.graph.pos(a.e * 2, a.s, this.side(a.e, 0, a.sd, a.s), O); this.cross(p, O.x, O.z); p.ckT = 1.4; return; } }
  },
  /** The clip for his pace. */
  gait(p) { const c = p.c, k = p.limp > this.t ? 'limp' : p.cr === 2 && p.v > 2.35 ? 'run' : p.cr === 2 && p.hand ? 'walkstop' : this.wet && p.nt * 9.7 % 1 < 0.6 ? 'walkcover' : p.nt > 0.52 && p.nt < 0.58 ? 'walkphone' : p.woman ? 'walkF' : 'walk'; c.prop = k === 'walkphone' ? 1 : 0; return k; },
  /** Along the footpath. */
  walkStep(p, c, dt, near) {
    const a = p.path, G = this.graph, W = this.world, B = this.B, big = this.map.A.eF[a.e] & 16; if (p.ck !== a.e * 4 + (a.dir > 0 ? 2 : 0) + (a.sd > 0 ? 1 : 0)) this.corner(p); if (p.l < 2.6) a.s += a.dir * p.v * dt; p.v += (this.wv * p.pace * (p.limp > this.t ? 0.6 : this.wet ? 1.35 : 1) * p.slow - p.v) * Math.min(1, dt * 5); if ((this.k + p.n) % 24 === 0) { const g = this.gait(p); if (c.clip !== g) c.clip = g; }
    if (p.xs !== undefined && (a.s - p.xs) * a.dir > 0) { if (p.l < 2.2) { if (this.over(p, true)) return; } else a.s = p.xs; } else if (p.go === 1 && (p.end - a.s) * a.dir < 3 + p.nt * 3 && p.l < 2.2) { p.go = 0; if (this.over(p, false)) return; } if ((a.s - p.end) * a.dir >= 0) this.turn(p);
    const s1 = p.nf < 0 ? a.s + a.dir * 1.6 : (p.end - a.s) * a.dir > 1.6 ? a.s + a.dir * 1.6 : p.end; G.pos(a.e * 2, s1, this.side(a.e, 0, a.sd, s1) - a.sd * p.inn + p.jit * (this.map.A.eF[a.e] & 16 ? 0.8 : 0.3), O); this.round(O);
    const tx = O.x - c.x, tz = O.z - c.z, l = (p.l = Math.hypot(tx, tz) || 1), want = Math.atan2(-tx, -tz); if ((this.k + p.n) % 6 === 0) this.steer(p, want, this.wv * p.pace); p.av += cl(p.at - p.av, -dt * 5, dt * 5); const go = want + p.av, v = p.v * (l > 4 ? Math.min(1.5, 1 + (l - 4) * 0.2) : l < 0.9 ? 0.3 + l * 0.78 : 1); c.yaw += wrap(go - c.yaw) * Math.min(1, dt * 6); c.x -= Math.sin(go) * v * dt; c.z -= Math.cos(go) * v * dt;
    if ((this.k + p.n) % 4 === 0) { const s = this.inStall(c.x, c.z); if (s) { c.x += s.s * 0.12; c.z += s.c * 0.12; } } /* walked into it before it was there, or far away where nobody looks: out by the front */
    if (near && (this.k + p.n) % 4 === 0) { P0.x = c.x; P0.z = c.z; if (W.push(P0, 0.25, c.y, 1.4)) { p.wx = cl((P0.x - c.x) / 4, -0.035, 0.035); p.wz = cl((P0.z - c.z) / 4, -0.035, 0.035); p.inn = Math.min(3, p.inn + 0.08); } else { p.wx = p.wz = 0; p.inn = Math.max(0, p.inn - 0.006); } } c.x += p.wx; c.z += p.wz; /* walls: eased out, and the way itself moves off them */
    if ((p.ckT = (p.ckT ?? 1.4) - dt) < 0) { p.ckT = 1.4; const m = (c.x - p.ckX) ** 2 + (c.z - p.ckZ) ** 2; p.ckX = c.x; p.ckZ = c.z; if (m < 0.3) { a.dir = -a.dir; a.s = cl(a.s + a.dir * 3, 0, G.len[a.e]); p.inn = 0; p.at = 0; p.xs = undefined; } } /* no headway for a moment, something solid is in the way: he turns round, or everybody behind him piles into him */
    if (p.slow < 0.3) { p.wait += dt; if (p.wait > 0.6 && p.road) { p.wait = 0; a.dir = -a.dir; p.at = 0; p.xs = undefined; } else if (p.wait > 0.6) { p.wait = 0; p.st = 'idle'; p.t = 0.8 + Math.random() * 1.6; c.clip = 'idle'; c.speed = 1; } } else p.wait = 0;
    if (p.t < 0) { if (p.road || lane(W.kind(c.x, c.z)) || (p.end - a.s) * a.dir < 4) p.t = 1.5; /* nobody stops in a lane or in the way at a corner */ else if (near && Math.random() < 0.3 && this.aside(p, 'rest')) return; else if (!near && Math.random() < 0.3 && B.free(c.x, c.z, c.y, 0.95, p)) { p.st = 'idle'; p.t = 4 + Math.random() * 14; c.clip = this.stand(); c.speed = 1; } else p.t = 6 + Math.random() * 15; }
  },
  /** Back to a path from wherever he is: beside the nearest road, on the side he stands on. From the middle of a road he leaves it first. flip: the other side. */
  resume(p, flip) {
    const c = p.c, A = this.map.A, k = this.graph.nearest(c.x, c.z, 40, (e) => !(A.eF[e] & 2) && A.eK[e] < 9); if (!k) { p.t = 2; p.st = 'idle'; c.clip = 'idle'; return; } this.graph.pos(k.e * 2, k.s, 0, C1); const dual = A.eF[k.e] & 16 && A.eF[k.e] & 1; let sd = Math.sign((c.x - C1.x) * -C1.dz + (c.z - C1.z) * C1.dx) || 1; if (flip && !dual) sd = -sd; if (dual) sd = -1;
    p.path ??= { e: 0, s: 0, dir: 1, sd: 1 }; const a = p.path; a.e = k.e; a.s = k.s; a.dir = Math.random() < 0.5 ? 1 : -1; a.sd = sd; p.st = 'walk'; p.t = 5 + Math.random() * 8; p.v = 1; p.l = 1; p.over = false; p.xs = undefined; p.inn = 0; c.clip = p.woman ? 'walkF' : 'walk'; this.uncross(p); this.corner(p);
    const off = this.side(k.e, 0, sd, k.s); this.graph.pos(k.e * 2, k.s, off, C1); if (Math.abs(c.y) < 1 && (lane(this.world.kind(c.x, c.z)) || dual) && Math.hypot(C1.x - c.x, C1.z - c.z) > 1.5 && this.world.ray(c.x, c.z, 0, 0, 0.1, 0.8) > 0) this.cross(p, C1.x, C1.z);
  },
};
