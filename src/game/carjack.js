// Doors of vehicles, and people who are taken out of them: the driver who is dragged from his seat, passengers who get out by their own doors and run. The player's own part (walking to the door, opening, pulling, sitting down) is s_enter in player.js.
// Everybody who is moved here stands in this.men until he lies or runs; afterwards he is an ordinary person of peds.js. Nobody depends on the vehicle or on the player any more once he is on his way.
import { BI, LB, RB, NP, Rig, SEATS, bakeClips, sample } from '../actors/anim.js'; import { isBus } from './buswork.js';
const UP = SEATS.car, OFF = SEATS.door, cl = (x, a, b) => (x < a ? a : x > b ? b : x), sm = (x) => { x = cl(x, 0, 1); return x * x * (3 - 2 * x); }, S = { x: 0, y: 0, z: 0, yaw: 0, pitch: 0, roll: 0 }, D = {}, PT = [0, 0, 0], WAY = new Float32Array(15), P0 = { x: 0, z: 0 };
/** From the road beside the door of a bus to the driver's seat (u 0..1): fills o with x y z (vehicle), way (heading in the vehicle) and sit. ox oz: where he really starts, in the space of the vehicle. */
export function busWay(b, u, o, ox, oz) {
  const s = b.M.seats[0], h = b.M.hang, fl = b.M.floor ?? s.y - 0.48, w = b.M.wid / 2, A = WAY; A[0] = ox ?? -w - 0.42; A[1] = 0; A[2] = oz ?? h.z; A[3] = -w + 0.12; A[4] = Math.min(0.42, fl * 0.5); A[5] = h.z; A[6] = -w + 0.62; A[7] = fl; A[8] = h.z; A[9] = 0; A[10] = fl; A[11] = h.z - 0.3; A[12] = s.x - 0.2; A[13] = fl; A[14] = s.z + 0.3;
  const q = cl(u / 0.8, 0, 1) * 4, i = Math.min(3, q | 0), f = q - i, k = i * 3, sit = sm((u - 0.78) / 0.22), M = (j) => A[k + j] + (A[k + 3 + j] - A[k + j]) * f; o.x = M(0) + (s.x - M(0)) * sit; o.z = M(2) + (s.z - M(2)) * sit; o.y = M(1) + (s.y - M(1)) * sit; o.sit = sit; o.dx = A[k + 3] - A[k]; o.dz = A[k + 5] - A[k + 2]; return o;
}
export class Jack {
  constructor(g) { this.g = g; this.moving = []; this.men = []; this.rig = new Rig(); this.v = new Float32Array(NP); this.clips = bakeClips().byName; this.hold = { type: 'at', L: [0, 0, 0, 0], R: [0, 0, 0, 0] }; }
  /** One of my sounds, or the plain one as long as it does not exist. */
  sound(n, plain, at, vol) { const A = this.g.audio, k = n && (Array.isArray(A?.names) ? A.names.includes(n) : A?.names?.has?.(n)) ? n : plain; if (k) this.g.sfx(k, at, vol); }
  creak(b, i, open) { this.sound(this.leaf(b, i)?.s ? 'door_slide' : b.type === 'cng' ? (open ? 'cng_door_open' : 'cng_door_close') : null, open ? 'door_open' : 'door_close', b, 0.9); }
  // ---------------------------------------------------------------- doors
  /** Which door seat i uses on this side (1 right, -1 left): 0 front right, 1 front left, 2 rear right, 3 rear left, or -1: the vehicle has none there. */
  doorOf(b, seat, side) { const L = b.M.leaves; if (!L) return -1; const z = b.M.seats[seat]?.z ?? 0, front = !seat || Math.abs(z - b.M.seats[0].z) < 0.35, i = (front ? 0 : 2) + (side > 0 ? 0 : 1), l = this.leaf(b, i); return l && (l.s || z < l.h[1] + l.l + 0.35) ? i : -1; } /* not for those on the back of a pickup */
  leaf(b, i) { const l = i < 0 ? null : b.M.leaves?.[i >> 1]; return l && !(l.s && !(i & 1)) ? l : null; }
  /** Turn door i to `to` (0 shut, 1 open) at v per second after `wait` seconds. shut: with its sound. flap: it closes by itself as soon as the vehicle drives. */
  swing(b, i, to, v = 5, wait = 0, o) { if (!this.leaf(b, i)) return; const M = this.moving; let q = M.find((q) => q.b === b && q.i === i); if (!q) { if (M.length > 23) { const d = M.shift(); d.b.h.dr[d.i] = 0; } M.push(q = { b, i }); } q.to = to; q.v = v; q.w = wait; q.shut = !!o?.shut; q.flap = !!o?.flap; }
  /** The wrist at the handle of door i as it stands now, in the space of the vehicle. inside: at the arm rest. */
  handle(b, i, o, inside) { const l = this.leaf(b, i), s = i & 1 ? -1 : 1, a = b.h.dr[i]; if (l.s) { o[0] = l.p[0] - 0.1 * Math.min(1, a * 5); o[1] = l.p[1]; o[2] = l.p[2] + l.s[1] * a; return o; } const t = a * l.h[2], c = Math.cos(t), n = Math.sin(t), x = l.p[0] - l.h[0] + (inside ? -0.1 : 0.06), z = l.p[2] - l.h[1] - (inside ? 0.12 : 0); o[0] = s * (l.h[0] + c * x + n * z); o[1] = l.p[1] + (inside ? 0.02 : 0.01); o[2] = l.h[1] - n * x + c * z; return o; }
  /** Where one stands at door i: behind the swing of the leaf, never inside it. Vehicle space. */
  stand(b, i, o) { const l = this.leaf(b, i), s = i & 1 ? -1 : 1, x = b.M.wid / 2 + 0.42; o.lx = s * x; o.lz = l.s ? l.z : l.h[1] + Math.sqrt(Math.max(0.01, (l.l + 0.16) ** 2 - Math.max(0, x - l.h[0]) ** 2)); return o; }
  // ---------------------------------------------------------------- out of the seat
  /** The person in seat i belongs to nobody but this module from now on. st 'jack' is a state peds.js does nothing with. */
  take(b, i) {
    const g = this.g, body = !i && !b.occ[0] && b.body || null, c = b.occ[i] || body; if (!c) return null; if (body) b.body = null; b.occ[i] = null; g.peds.room(1); const p = g.peds.make(b.x, b.z, null, c.model); if (!p) { g.crowd.remove(c); return null; } g.crowd.remove(p.c); p.c = c; /* the very same man: his clothes and face stay */ c.seat = undefined; c.visible = true; c.look = 0; c.y = b.y; p.st = 'jack'; p.keep = true; p.owner = b; p.hl = null; p.v = 0; p.hp = Math.min(p.hp, c.hp ?? 100); p.body = !!body; /* the dead driver, see riders.js */ return p;
  }
  put(q) { if (this.men.length > 23) this.done(this.men[0]); this.men.push(q); return q; }
  /** Is there room beside the vehicle on this side, d metres from its flank at z? */
  room(b, side, lz, d) { const g = this.g, s = Math.sin(b.yaw), c = Math.cos(b.yaw), w = b.M.wid / 2, hx = b.x + side * w * c + lz * s, hz = b.z - side * w * s + lz * c, ux = side * c, uz = -side * s; if (g.world.ray(hx - ux * 0.2, hz - uz * 0.2, ux, uz, d + 0.3, b.y + 0.8) < d + 0.2) return false; for (let e = 0.45; e <= d; e += 0.55) if (!g.bodies.free(hx + ux * e, hz + uz * e, b.y, 0)) return false; return g.world.kind(hx + ux * d, hz + uz * d) !== 15; }
  /** The player drags the driver out on this side. Returns the record; the hands follow it (grab). */
  pull(b, side) { const p = this.take(b, 0); if (!p) return null; const c = p.c; c.clip = side > 0 ? 'pulledR' : 'pulledL'; c.rate = 0; if (!p.body) this.g.audio?.play(p.woman ? 'shout_f' : 'shout_m', { x: b.x, y: b.y + 1.4, z: b.z, vol: 0.9 }); this.sound('scuffle', null, b, 0.8); return this.put({ p, c, b, side, seat: 0, kind: 'pull', t: 0, T: this.clips.pulledR.dur, x: b.x, y: b.y, z: b.z, yaw: b.yaw }); }
  /** The dead driver without anybody's hands: he lies on the road beside the vehicle (no room to pull him out, or it is a bus). */
  lay(b, side = 1) { const g = this.g, p = this.take(b, 0); this.empty(b, side); if (!p) return; const s = Math.sin(b.yaw), k = Math.cos(b.yaw), w = b.M.wid / 2 + 0.6, z = (isBus(b.type) && b.M.hang?.z) ?? b.M.seats[0].z, at = (e, z) => { P0.x = b.x + e * w * k + z * s; P0.z = b.z - e * w * s + z * k; return g.bodies.free(P0.x, P0.z, b.y, 0); }; const l = b.M.len / 2; if (!at(-side, z || 0) && !at(-side, l * 0.6) && !at(side, l * 0.6) && !at(side, -l * 0.6)) return void g.peds.remove(p); const c = p.c; c.x = p.ox = P0.x; c.z = p.oz = P0.z; c.y = g.world.height(P0.x, P0.z, b.y + 0.2, 0.7); c.yaw = b.yaw + 1.3; c.pitch = c.roll = 0; this.dead(p); }
  /** The body from a driver's seat is an ordinary dead person now. */
  dead(p) { const c = p.c; p.keep = false; p.st = 'down'; p.hp = 0; p.kx = p.kz = 0; p.vy = undefined; c.rate = 1; c.clip = c._c = 'knock'; c._p = ''; c._b = 0; c.phase = 1; c.done = true; if (!p.dead) this.g.brawl.die(p); }
  /** Somebody gets out by himself and runs: by his own door if there is room, else on the other side, else over whatever stands there. */
  leave(b, i, wait = 0, not = 0) {
    const s = b.M.seats[i] || b.M.seats[0]; let side = Math.abs(s.x) < 0.1 ? -not || 1 : s.x < 0 ? -1 : 1; if (i === 0 && not) side = -not; const L = b.M.leaves, back = b.type === 'leguna' && i > 1, shut = (e) => L && i && this.doorOf(b, i, e) < 0 && this.doorOf(b, i, -e) >= 0; let ok = back; for (let n = 0; n < 2 && !ok; n++, side = -side) if (!shut(side) && this.room(b, side, this.at(b, i, side), 0.85)) { ok = true; break; }
    const q = this.put({ p: null, c: b.occ[i], b, side, seat: i, kind: 'out', t: -wait, T: 0.62, back, over: !ok, hop: L && !b.M.open && !back && this.doorOf(b, i, side) < 0 ? 0.55 : 0, /* over the side of the load bed */ x: b.x, y: b.y, z: b.z, yaw: b.yaw, lx: 0, lz: 0 }); if (!ok) { this.g.bodies.place(b.x, b.z, b.y, P0, 0.4); q.gx = P0.x; q.gz = P0.z; } return q;
  }
  /** How far back along the vehicle he steps out. */
  at(b, i, side) { const d = this.doorOf(b, i, side); return d >= 0 ? this.stand(b, d, D).lz : b.M.seats[i]?.z ?? 0; }
  /** Everybody but the driver, one after the other. A bus is taken with all who are in it. */
  empty(b, not) { if (isBus(b.type)) return; let n = 0; for (let i = 1; i < b.occ.length; i++) if (b.occ[i]) this.leave(b, i, 0.12 + 0.16 * n++, not); }
  /** The driver of a bus: up from his seat, along the gangway and out by the door, where he falls. */
  oust(b) { const p = this.take(b, 0); if (!p) return null; p.c.clip = 'flee'; p.c.speed = 3; return this.put({ p, c: p.c, b, side: -1, seat: 0, kind: 'bus', t: 0, T: 0.86, x: b.x, y: b.y, z: b.z, yaw: b.yaw }); }
  /** Where his body is, and the two places the hands take him by: the near upper arm and the collar. World, into o.L and o.R of the hold, seen from the figure at gx gy gz with heading yaw. */
  grab(q, G, w) {
    const c = q.c, n = c.clip === 'idle' ? c._idle : c.clip, R = this.rig, H = this.hold; R.set(sample(this.v, this.clips[n], c.phase * this.clips[n].dur)).fk(); const e = q.side > 0 ? RB : LB, f = q.side > 0 ? LB : RB, s = Math.sin(c.yaw), k = Math.cos(c.yaw), gs = Math.sin(G.yaw), gk = Math.cos(G.yaw);
    for (let j = 0; j < 2; j++) { const T = R.T, a = (e + 1) * 3, d = (e + 2) * 3, m = BI.neck * 3, h = (f + 1) * 3; for (let i = 0; i < 3; i++) PT[i] = j ? T[a + i] * 0.35 + T[d + i] * 0.65 : T[m + i] * 0.45 + T[a + i] * 0.45 + T[h + i] * 0.1; const x = c.x + PT[0] * k + PT[2] * s - G.x, y = c.y + PT[1] - G.y, z = c.z - PT[0] * s + PT[2] * k - G.z, o = (j ? 1 : -1) * q.side > 0 ? H.R : H.L; o[0] = x * gk - z * gs; o[1] = y; o[2] = x * gs + z * gk; o[3] = w; /* the wrist stays a hand's length short */ const l = Math.hypot(o[0], o[2]) || 1, t = Math.max(0, l - 0.09) / l; o[0] *= t; o[2] *= t; } return H;
  }
  // ---------------------------------------------------------------- every step, after the people have moved
  step(dt) {
    const M = this.moving; for (let i = M.length - 1; i >= 0; i--) { const q = M[i], d = q.b.h.dr; if (q.b.dead) { M.splice(i, 1); continue; } if (q.flap && Math.abs(q.b.speed) > 2) q.w = 0; if ((q.w -= dt) > 0) continue; const a = d[q.i], n = a + cl(q.to - a, -dt * q.v, dt * q.v); d[q.i] = n; if (n === q.to) { if (!n) { if (q.shut && a > 0) this.creak(q.b, q.i, false); M.splice(i, 1); } else if (!q.flap) M.splice(i, 1); else { q.to = 0; q.w = 2.2; q.shut = true; } } }
    for (let i = this.men.length - 1; i >= 0; i--) { const q = this.men[i]; if (this.move(q, dt)) { this.done(q); } }
  }
  /** One step of one man. True when he is on his own. */
  move(q, dt) {
    const b = q.b, g = this.g; q.t += dt; if (q.p && (q.p.gone || q.p.st !== 'jack')) return true; /* run over, shot, struck: that goes first */ if (!q.p) { if (b.dead || b.occ[q.seat] !== q.c) return (q.lost = true); if (q.t < 0) return false; if (Math.abs(b.speed) > 4) return (q.lost = true); /* too late, it drives: he stays in */ const p = (q.p = this.take(b, q.seat)); if (!p) return (q.lost = true); q.c = p.c; p.c.clip = this.outClip(q); p.c.rate = 0; const d = q.back || q.over ? -1 : this.doorOf(b, q.seat, q.side); if (d >= 0) { this.swing(b, d, 1, 6, 0, { flap: true }); this.creak(b, d, true); } }
    if (!b.dead) { q.x = b.x; q.y = b.y; q.z = b.z; q.yaw = b.yaw; } const c = q.c, u = cl(q.t / q.T, 0, 1), s = Math.sin(q.yaw), k = Math.cos(q.yaw), w = b.M.wid / 2;
    if (q.kind === 'bus') { busWay(b, 1 - u, D); c.x = q.x + D.x * k + D.z * s; c.z = q.z - D.x * s + D.z * k; c.y = q.y + D.y; c.yaw = q.yaw + Math.atan2(D.dx, D.dz) + Math.PI * sm((u - 0.72) / 0.28); /* pulled out by the collar he spins round */ c.speed = 3; return u >= 1; }
    let lx, lz; if (q.kind === 'pull') { lx = q.side * (w + 0.36); lz = b.M.seats[0].z; } else if (q.back) { lx = b.M.seats[q.seat].x * 0.4; lz = b.M.len / 2 + (b.M.cz || 0) + 0.5; } else { lx = q.side * (w + 0.42); lz = this.at(b, q.seat, q.side); }
    let X = q.x + lx * k + lz * s, Z = q.z - lx * s + lz * k; if (q.over) { X = q.gx; Z = q.gz; } const Y = g.world.height(X, Z, q.y + 0.2, 0.7); if (b.h._T && !b.dead) g.cars.seat(b, q.seat, S); else { S.x = q.x; S.y = q.y + 0.6; S.z = q.z; S.yaw = q.yaw; S.pitch = S.roll = 0; }
    const e = q.kind === 'pull' ? sm((q.t - 0.08) / 0.36) : sm((u - 0.2) / 0.62), ps = q.kind === 'pull' ? q.side : this.ps(q); const ox = X - Math.cos(S.yaw) * ps * OFF, oz = Z + Math.sin(S.yaw) * ps * OFF; c.x = S.x + (ox - S.x) * e; c.z = S.z + (oz - S.z) * e; c.y = S.y + (Y + UP - S.y) * e + (q.over ? 0.9 : q.hop || 0) * Math.sin(Math.PI * e); c.yaw = q.cy = S.yaw; c.pitch = S.pitch * (1 - e); c.roll = S.roll * (1 - e); c.phase = u; q.gy = Y; return u >= 1;
  }
  /** The side of the body his door is on (the bench may face the other way). */
  ps(q) { return q.side * (Math.cos(q.b.M.seats[q.seat]?.yaw || 0) < -0.5 ? -1 : 1); }
  outClip(q) { return this.ps(q) > 0 ? 'exitR' : 'exitL'; }
  /** He lies on the road, or stands and runs. Whatever happened to him, his place is now where his body really is. */
  done(q) { this.stand2(q); const p = q.p; if (p?.body && !p.gone && !p.dead) this.dead(p); }
  stand2(q) {
    const i = this.men.indexOf(q), g = this.g, p = q.p; if (i >= 0) this.men.splice(i, 1); if (!p) return; if (p.gone) return; const c = p.c, b = q.b; c.rate = 1; c.pitch = c.roll = 0; p.keep = false; p.fx = g.player.x; p.fz = g.player.z;
    if (q.kind === 'bus') { if (p.st === 'jack') { p.st = 'idle'; g.peds.hit(p, -Math.cos(q.yaw) * 2.6, Math.sin(q.yaw) * 2.6, 0); this.after(p); } return; }
    const C = this.clips[q.kind === 'pull' ? (q.side > 0 ? 'pulledR' : 'pulledL') : this.outClip(q)], T = this.rig.set(sample(this.v, C, cl(q.t, 0, q.T) / q.T * C.dur)).fk().T, s = Math.sin(q.cy ?? c.yaw), k = Math.cos(q.cy ?? c.yaw); const hx = T[0], hz = T[2]; c.x += hx * k + hz * s; c.z += -hx * s + hz * k; c.y = q.gy ?? b.y; if (p.st !== 'jack') return;
    const set = (clip, ph) => { c.clip = clip; c.phase = ph; c._c = clip; c._p = ''; c._b = 0; }; if (q.kind === 'pull' && q.t >= q.T) { c.yaw += C.end[3] * Math.PI / 180; set('knock', 1); c.done = true; p.st = 'down'; p.t = 0.5 + Math.random() * 0.7; p.vy = undefined; p.kx = p.kz = 0; this.after(p); } else { p.st = 'flee'; p.t = 6; p.v = 2.4; p.fx = b.x; p.fz = b.z; c.yaw += this.ps(q) * 1.1; set('flee', Math.random()); }
  }
  /** The robbed driver makes up his mind while he lies there (brawl.js): some come back for the thief, some run. */
  after(p) { const g = this.g; if (p.body) return; if (g.peds.mine(p)) g.peds.remember(p, -1); if (p.model === 'police' || p.dead || !g.brawl.plain(p)) return; const t = p.t; g.brawl.start(p); if (!p.dead) { p.st = 'down'; p.t = t; p.c.clip = 'knock'; } }
}
