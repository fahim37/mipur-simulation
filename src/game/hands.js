// The player's hand takes a thing and gives it away: he steps up, reaches, grips, pulls it to himself and swings it on his back; or the same way back into somebody's hand. Nothing jumps: until the grip the thing is where it was, then it hangs in his fist, then it lies where wear() keeps it.
// The body is a clip of his own (snatch, pickup, unsling in actors/anim.js), the right arm is led along a path (Hero.hold type 'at'), the thing swings under the hand like a weight on a cord.
import { NP, RB, LB, HD, PALM, BONES, Rig, bakeClips, sample } from '../actors/anim.js';
const cl = (x, a, b) => (x < a ? a : x > b ? b : x), sm = (a, b, x) => { x = cl((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); }, wrap = (a) => a - Math.PI * 2 * Math.round(a / (Math.PI * 2)), hyp = Math.hypot, Q = { x: 0, z: 0 }, PT = [0, 0, 0], V = [0, 0, 0], B0 = { x: 0, y: 0, z: 0, yaw: 0, pitch: 0, roll: 0 };
/** Ways of the wrist in the space of the figure (right +x, ahead -z): seconds, x, y, z. null: where the thing is. */
const PATH = {
  snatch: { grip: 0.42, T: 1.5, back: [1.0, 1.38], let: [1.3, 1.5], keys: [[0.42, null], [0.54, null], [0.80, 0.46, 0.96, 0.14], [1.0, 0.52, 1.14, 0.26], [1.18, 0.36, 1.50, 0.08], [1.34, 0.20, 1.40, -0.17]] },
  pickup: { grip: 0.46, T: 1.7, back: [1.18, 1.56], let: [1.48, 1.7], keys: [[0.46, null], [0.58, null], [0.95, 0.44, 0.92, -0.04], [1.18, 0.52, 1.14, 0.26], [1.36, 0.36, 1.50, 0.08], [1.52, 0.20, 1.40, -0.17]] },
  away: { grip: 0.46, T: 1.4, let: [1.2, 1.4], keys: [[0.46, null], [0.58, null], [0.90, 0.32, 1.02, -0.20], [1.20, 0.30, 0.98, 0.16]] }, // small things: behind the belt
  unsling: { T: 1.6, off: [0.22, 0.60], let: [1.24, 1.6], pass: 1.2, keys: [[0, 0.22, 1.30, -0.16], [0.22, 0.20, 1.44, -0.12], [0.42, 0.44, 1.34, 0.12], [0.62, 0.50, 1.08, 0.10], [0.92, null], [1.24, null]] },
};
export class Hands {
  constructor(g) { this.g = g; this.on = null; this.rig = new Rig(); this.v = new Float32Array(NP); this.clips = bakeClips(false).byName; this.grip = { type: 'at', L: [0, 0, 0, 0], R: [0, 0, 0, 0] }; }
  /** The fist of somebody in the crowd, in the world. side: 0 right, 1 left. */
  fist(c, side, o) { const n = c.clip === 'idle' ? c._idle || 'idle' : c.clip, q = this.clips[n], R = this.rig, b = (side ? LB : RB) + 4, j = BONES[b], g = side ? -1 : 1, s = Math.sin(c.yaw), k = Math.cos(c.yaw); if (!q) return null; R.set(sample(this.v, q, q.loop ? c.phase * q.dur : Math.min(1, c.phase) * q.dur)).fk(); R.point(PT, b, j[2] + HD[0] * g * 0.072 + PALM[0] * g * 0.03, j[3] + HD[1] * 0.072 + PALM[1] * 0.03, j[4] + HD[2] * 0.072 + PALM[2] * 0.03); o[0] = c.x + PT[0] * k + PT[2] * s; o[1] = c.y + PT[1]; o[2] = c.z - PT[0] * s + PT[2] * k; return o; }
  /** The thing hangs from this hand of his. hang: from the fist down to its origin. */
  carry(p, prop, side = 1, hang = 0.32) { if (!this.fist(p.c, side, V)) return; prop.at(V[0], V[1] - hang, V[2], p.c.yaw + Math.PI / 2); }
  /** Where a bag lies on his back; the one place that knows it. */
  back(o) { const P = this.g.player, s = (this.spine ??= P.hero.socket('back')), y = P.st === 'foot' ? P.yaw : P.hero.group.rotation.y; s.updateWorldMatrix(true, false); const e = s.matrixWorld.elements; o.x = e[12] + Math.sin(y) * 0.13; o.y = e[13] - 0.07; o.z = e[14] + Math.cos(y) * 0.13; o.yaw = y; o.pitch = 0.15; o.roll = 0.42; return o; }
  wear(prop) { const o = this.back(B0); prop.at(o.x, o.y, o.z, o.yaw, o.pitch, o.roll); }
  /** Where he has to stand to reach a point: on his own side of it, not inside the man who holds it nor in a wall. */
  stand(h, man, r) { const P = this.g.player, W = this.g.world, a = Math.atan2(P.x - h[0], P.z - h[2]); for (let i = 0; i < 19; i++) { const b = a + (i & 1 ? 1 : -1) * (i + 1 >> 1) * 0.32, x = h[0] + Math.sin(b) * r, z = h[2] + Math.cos(b) * r; if (man) { const c = man.c, dx = c.x - x, dz = c.z - z, t = cl((dx * (h[0] - x) + dz * (h[2] - z)) / (r * r), 0, 1); if (hyp(dx, dz) < 0.56 || hyp(x + (h[0] - x) * t - c.x, z + (h[2] - z) * t - c.z) < 0.17) continue; } Q.x = x; Q.z = z; if (W.push(Q, 0.3, P.y + 0.3, 1.4) && hyp(Q.x - x, Q.z - z) > 0.08) continue; return [x, z]; } return null; }
  /** Take a thing. o: { prop, hang, at(v): fills in the point to grip, man: who holds it, low: from the ground, away: small, goes behind the belt, onGrip, done, gone }. False when he cannot now. */
  take(o) {
    const g = this.g, P = g.player; if (this.on || P.st !== 'foot' || P.air || P.dead || P.out || g.locked) return false; o.at(V); const s = this.stand(V, o.man, o.low ? 0.5 : 0.66); if (!s) return false; this.start(o, o.away ? 'away' : o.low ? 'pickup' : 'snatch', s, V); return true;
  }
  /** Give the bag on his back away. o: { prop, hang, at(v): the fist or the place it goes to, man, onPass, done, gone }. */
  give(o) { const g = this.g, P = g.player; if (this.on || P.st !== 'foot' || P.air || P.dead || P.out || g.locked) return false; o.at(V); const s = this.stand(V, o.man, 0.62); if (!s) return false; this.start(o, 'unsling', s, V); return true; }
  start(o, k, s, h) {
    const g = this.g, P = g.player, d = hyp(s[0] - P.x, s[1] - P.z); if (g.arms?.cur !== 'fist') g.arms?.select('fist'); const yaw = Math.atan2(-(h[0] - s[0]), -(h[2] - s[1])); this.on = { ...o, k, M: PATH[k], s, h: [...h], yaw, hang: o.hang ?? 0.32, t: 0, walk: cl(d / 2.3, 0.1, 1.1), x0: P.x, z0: P.z, ph: 'walk', off: 0, pend: null, side: this.side(yaw) }; this.on.hold = P.hold = { x: P.x, z: P.z, yaw, v: d > 0.25 ? 2 : 0 }; P.vx = P.vz = 0; this.grip.R[3] = 0; P.grab = this.grip;
  }
  /** From which side one sees the arm: the right one, unless a wall is there. */
  side(yaw) { const P = this.g.player, r = (e) => this.g.world.ray(P.x, P.z, Math.sin(yaw + e), Math.cos(yaw + e), 4, P.y + 1.4); return r(0.9) > 2.6 || r(0.9) >= r(-0.6) ? 0.9 : -0.6; }
  /** Before the grip a thumb pulling away lets it be; afterwards the movement is finished. */
  leaves(q, inp, dt) { const P = this.g.player, m = hyp(inp.mx, inp.my); if (m < 0.6) { q.off = 0; return false; } const a = this.g.cam.yaw + Math.atan2(-inp.mx, inp.my); q.off = (-Math.sin(a) * (q.h[0] - P.x) - Math.cos(a) * (q.h[2] - P.z)) / (hyp(q.h[0] - P.x, q.h[2] - P.z) || 1) < -0.3 ? q.off + dt : 0; return q.off > 0.14; }
  end(ok) { const q = this.on, P = this.g.player; if (!q) return; this.on = null; if (P.hold === q.hold) P.hold = null; if (P.grab === this.grip) P.grab = null; if (!ok && P.st === 'foot') P.hero.play(null, { fade: 0.2 }); (ok ? q.done : q.gone)?.(!!q.has); }
  /** World to the space of the figure. */
  local(x, y, z, o) { const P = this.g.player, s = Math.sin(P.yaw), c = Math.cos(P.yaw), dx = x - P.x, dz = z - P.z; o[0] = dx * c - dz * s; o[1] = y - P.y; o[2] = dx * s + dz * c; return o; }
  step(dt, inp) {
    const q = this.on, g = this.g, P = g.player; if (!q) return; if (P.st !== 'foot' || P.dead || g.locked || P.hold !== q.hold) return this.end(false); q.t += dt; const C = g.cam; P.inv = Math.max(P.inv, 0.1);
    if (C.idle > 0.12) { const w = wrap(q.yaw + q.side - C.yaw), k = 1 - Math.exp(-dt * 3.6); C.yaw += w * k; C.pitch += (-0.1 - C.pitch) * k; }
    if (q.ph === 'walk') { if (!q.has && q.k !== 'unsling' && this.leaves(q, inp, dt)) return this.end(false); const u = cl(q.t / q.walk, 0, 1); q.hold.x = q.x0 + (q.s[0] - q.x0) * u; q.hold.z = q.z0 + (q.s[1] - q.z0) * u; if (u >= 1 && (Math.abs(wrap(q.yaw - P.yaw)) < 0.35 || q.t > q.walk + 0.5)) { q.ph = 'act'; q.t = 0; q.hold.v = 0; P.hero.play(q.k === 'away' ? 'pickup' : q.k, { fade: 0.14, speed: q.k === 'away' ? 1.15 : 1 }); g.sfx('swish', P, 0.35); } return; }
    const t = q.t, M = q.M, R = this.grip.R; if (!q.has) { q.at(q.h); if (M.grip && t < M.grip && this.leaves(q, inp, dt)) return this.end(false); } else if (!M.grip && t < M.pass) q.at(q.h);
    // the way of the wrist: a smooth line through the points; the hand reaches a palm's length further than the wrist
    this.local(q.h[0], q.h[1], q.h[2], V); { const l = hyp(V[0] - 0.17, V[2]) || 1, f = Math.max(0, l - 0.085) / l; V[0] = 0.17 + (V[0] - 0.17) * f; V[2] *= f; if (!q.low) V[1] += 0.02; } const K = M.keys, at = (i) => { const k = K[cl(i, 0, K.length - 1)]; return k[1] === null ? (q.has && M.grip ? q.h0 : V) : [k[1], k[2], k[3]]; };
    if (M.grip && t < M.grip) { const r = sm(0.04, M.grip - 0.04, t); R[0] = V[0]; R[1] = V[1]; R[2] = V[2]; R[3] = r; q.h0 = [...V]; }
    else { let i = 0; while (i < K.length - 2 && t > K[i + 1][0]) i++; const a = at(i - 1), b = at(i), c = at(i + 1), d = at(i + 2), T = K[i + 1][0] - K[i][0], u = cl((t - K[i][0]) / T, 0, 1), t0 = K[Math.max(0, i - 1)][0], t3 = K[Math.min(K.length - 1, i + 2)][0]; for (let j = 0; j < 3; j++) { const m1 = i ? (c[j] - b[j] === 0 ? 0 : (c[j] - a[j]) / (K[i + 1][0] - t0)) : 0, m2 = i + 2 < K.length ? (d[j] - b[j]) / (t3 - K[i][0]) : 0, u2 = u * u, u3 = u2 * u; R[j] = (2 * u3 - 3 * u2 + 1) * b[j] + (u3 - 2 * u2 + u) * T * m1 + (3 * u2 - 2 * u3) * c[j] + (u3 - u2) * T * m2; } R[3] = (M.grip ? 1 : sm(0, 0.2, t)) * (1 - sm(M.let[0], M.let[1], t)); }
    if (M.grip && !q.has && t >= M.grip) { q.has = true; q.h0 = [...R.slice(0, 3)]; g.sfx('pickup', P); q.onGrip?.(); }
    if (q.has || !M.grip) this.lead(q, t, dt); if (t >= M.T) this.end(true);
  }
  /** The thing itself, once he has it. */
  lead(q, t, dt) {
    const g = this.g, P = g.player, M = q.M, B = q.prop, l = q.hang; if (q.k === 'unsling' && t < M.off[0]) { this.wear(B); return; } if (q.k === 'unsling' && t >= M.pass) { if (!q.gave) { q.gave = true; q.onPass?.(); } return; }
    const o = (this.sock ??= P.hero.socket('handR')); o.updateWorldMatrix(true, false); const e = o.matrixWorld.elements; let X = e[12], Y = e[13], Z = e[14]; if (M.grip && t < M.grip + 0.1) { const k = sm(M.grip, M.grip + 0.1, t); X = q.h[0] + (X - q.h[0]) * k; Y = q.h[1] + (Y - q.h[1]) * k; Z = q.h[2] + (Z - q.h[2]) * k; }
    let p = q.pend; if (!p) { if (M.grip) p = [X, Y - l, Z, X, Y - l, Z]; else { this.back(B0); p = [B0.x, B0.y, B0.z, B0.x, B0.y, B0.z]; } q.pend = p; } // a weight on a cord of length l
    for (let j = 0; j < 3; j++) { const v = (p[j] - p[j + 3]) * 0.985; p[j + 3] = p[j]; p[j] += v - (j === 1 ? 11 * dt * dt : 0); } let dx = p[0] - X, dy = p[1] - Y, dz = p[2] - Z, d = hyp(dx, dy, dz) || 1; if (dy > -0.12) dy = -0.12; d = hyp(dx, dy, dz) || 1; dx /= d; dy /= d; dz /= d; p[0] = X + dx * l; p[1] = Y + dy * l; p[2] = Z + dz * l;
    // its upper side points to the fist, its length the way he looks
    const yaw = P.yaw + Math.PI / 2, s = Math.sin(yaw), c = Math.cos(yaw), ux = -dx * c + dz * s, uz = -dx * s - dz * c; let x = p[0], y = p[1], z = p[2], a = yaw, pi = Math.atan2(uz, -dy), ro = -Math.asin(cl(ux, -1, 1)); if (q.yaw0 !== undefined && M.grip) a = q.yaw0 + wrap(yaw - q.yaw0) * sm(M.grip, M.grip + 0.35, t);
    const k = M.back ? sm(M.back[0], M.back[1], t) : M.off ? 1 - sm(M.off[0], M.off[1], t) : 0; if (k > 0) { const w = this.back(B0), h = Math.sin(Math.PI * k) * 0.12, sy = Math.sin(P.yaw), cy = Math.cos(P.yaw); x += (w.x - x) * k + sy * h; y += (w.y - y) * k; z += (w.z - z) * k + cy * h; a += wrap(w.yaw - a) * k; pi += wrap(w.pitch - pi) * k; ro += wrap(w.roll - ro) * k; }
    if (q.away && t > 1.18) B.hide(); else B.at(x, y, z, a, pi, ro);
  }
}
