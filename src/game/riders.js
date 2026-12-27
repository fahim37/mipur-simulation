// Bullets and vehicles: the real shape of the body (its middle level of detail), so that a shot goes through the open sides of a tempo, a CNG or a rickshaw and through window glass, and the people who sit inside.
import { stepBody } from '../vehicles/drive.js'; import { isBus } from './buswork.js';
const CTL = { gas: 0, brake: 0, steer: 0, hand: false, hold: true }, GLASS = 4, SEAT = { x: 0, y: 0, z: 0, yaw: 0, pitch: 0, roll: 0, scale: 1 }, L = new Float64Array(6);
/** Solid and glass triangles of a vehicle type: a corner and two edges each. Made at the first shot that comes near one. */
function shape(T) {
  if (T.solid) return T; const g = T.b[1].meshes[0].geometry, p = g.attributes.position.array, m = g.attributes.aM.array, ix = g.index.array, S = [], G = []; let lo = [9, 9, 9], hi = [-9, -9, -9];
  for (let i = 0; i < ix.length; i += 3) { const a = ix[i] * 3, b = ix[i + 1] * 3, c = ix[i + 2] * 3; (m[ix[i] * 4] === GLASS ? G : S).push(p[a], p[a + 1], p[a + 2], p[b] - p[a], p[b + 1] - p[a + 1], p[b + 2] - p[a + 2], p[c] - p[a], p[c + 1] - p[a + 1], p[c + 2] - p[a + 2]); for (const q of [a, b, c]) for (let k = 0; k < 3; k++) { lo[k] = Math.min(lo[k], p[q + k]); hi[k] = Math.max(hi[k], p[q + k]); } }
  T.lo = lo; T.hi = hi; T.pane = new Float32Array(G); T.solid = new Float32Array(S); return T;
}
/** Nearest triangle on the ray, or max. */
function tris(A, x, y, z, dx, dy, dz, max) {
  for (let i = 0; i < A.length; i += 9) { const ax = A[i + 3], ay = A[i + 4], az = A[i + 5], bx = A[i + 6], by = A[i + 7], bz = A[i + 8], px = dy * bz - dz * by, py = dz * bx - dx * bz, pz = dx * by - dy * bx, det = ax * px + ay * py + az * pz; if (det < 1e-9 && det > -1e-9) continue; const f = 1 / det, sx = x - A[i], sy = y - A[i + 1], sz = z - A[i + 2], u = (sx * px + sy * py + sz * pz) * f; if (u < 0 || u > 1) continue; const qx = sy * az - sz * ay, qy = sz * ax - sx * az, qz = sx * ay - sy * ax, v = (dx * qx + dy * qy + dz * qz) * f; if (v < 0 || u + v > 1) continue; const t = (bx * qx + by * qy + bz * qz) * f; if (t > 0.03 && t < max) max = t; } return max;
}
/** The ray in the space of the vehicle, which leans on its springs. */
function local(b, x, y, z, dx, dy, dz) { const h = b.h, sy = Math.sin(b.yaw), cy = Math.cos(b.yaw), sp = Math.sin(h.pitch || 0), cp = Math.cos(h.pitch || 0), sr = Math.sin(h.roll || 0), cr = Math.cos(h.roll || 0); for (let k = 0; k < 2; k++) { const X = k ? dx : x - b.x, Y = k ? dy : y - (h.y ?? b.y), Z = k ? dz : z - b.z, lx = X * cy - Z * sy, lz = X * sy + Z * cy, v = Y * cp + lz * sp, w = lz * cp - Y * sp; L[k * 3] = lx * cr + v * sr; L[k * 3 + 1] = v * cr - lx * sr; L[k * 3 + 2] = w; } return L; }
/** Does a shot meet this vehicle before h.t? Fills h: k 'car' with v, or 'rider' with v and seat; h.pane is the way to the first window it went through. */
export function meet(cars, b, x, y, z, dx, dy, dz, h) {
  const T = b.h._T && shape(b.h._T); if (!T) return false; local(b, x, y, z, dx, dy, dz); const ox = L[0], oy = L[1], oz = L[2], vx = L[3], vy = L[4], vz = L[5]; let t0 = 0, t1 = h.t; for (let j = 0; j < 3; j++) { const o = L[j], d = L[j + 3], a = T.lo[j] - 0.35, e = T.hi[j] + (j === 1 ? 0.9 : 0.35); if (Math.abs(d) < 1e-7) { if (o < a || o > e) return false; continue; } const p = (a - o) / d, q = (e - o) / d; t0 = Math.max(t0, Math.min(p, q)); t1 = Math.min(t1, Math.max(p, q)); } if (t0 > t1) return false;
  let t = tris(T.solid, ox, oy, oz, vx, vy, vz, h.t), seat = -1, head = false; const l2 = dx * dx + dz * dz || 1e-9;
  for (let i = 0; i < b.occ.length; i++) { const c = b.occ[i]; if (!c) continue; SEAT.scale = 1; const s = cars.seat(b, i, SEAT), rx = s.x - x, rz = s.z - z, q = (rx * dx + rz * dz) / l2; /* somebody seated: hips at the seat, 0.85 m up to the top of the head, the knees in front of him */ const fx = -Math.sin(s.yaw), fz = -Math.cos(s.yaw); for (let k = 0; k < 2; k++) { const e = k ? ((rx + fx * 0.3) * dx + (rz + fz * 0.3) * dz) / l2 : q; if (e < 0.05 || e > t) continue; const cx = x + dx * e - s.x - (k ? fx * 0.3 : 0), cz = z + dz * e - s.z - (k ? fz * 0.3 : 0), cy = y + dy * e - s.y, r = Math.hypot(cx, cz); if (k ? r < 0.2 && cy > -0.1 && cy < 0.16 : r < (cy > 0.56 ? 0.14 : 0.23) && cy > -0.12 && cy < 0.86) { const w = Math.max(0.04, e - 0.15); if (w < t) { t = w; seat = i; head = !k && cy > 0.58; } } } }
  if (t >= h.t) return false; const pane = T.pane.length ? tris(T.pane, ox, oy, oz, vx, vy, vz, t) : t; h.t = t; h.p = null; h.v = b; h.k = seat < 0 ? 'car' : 'rider'; h.seat = seat; h.head = head; h.pane = pane < t ? pane : 0; return true;
}
/** Has this vehicle a cabin in which a dead driver stays on his seat? From the others he falls on the road. */
const cabin = (b) => isBus(b.type) || !!b.M.leaves;
/** Does somebody of its own drive this vehicle? Not when the driver was shot, dragged out or thrown off, and not when the player has the wheel. Whoever steers a vehicle for a job, a race or the police asks this first. */
export const driven = (g, b) => !!b && !b.dead && b.hp > 0 && !!b.occ[0] && b !== g.player.car;
/** Nobody steers it any more: from now on it is an ordinary vehicle that rolls out and stands (cars.js). */
export function idle(g, b) { if (!b || b.dead) return; b.ai = null; b.fo = null; b.chase = b.ride = false; if (b !== g.player.car && !b.limp && (Math.hypot(b.vx, b.vz) > 0.1 || b.air)) b.asleep = false; }
/** Those who must not die on their seats: whoever is with the player, and the people of a job in a standing vehicle that the job still needs. The bullet goes into the metal beside them. */
export const spared = (g, b, i) => b === g.player.car || !!b.shut || !!(b.mission && !b.chase && !b.slain && i > 0);
/** One step of a vehicle whose driver has just died: foot off the pedal, the wheel half turned by the weight on it, the brake only little by little. b.limp: { t, s }. When it is slow the others get out and run. */
export function rollOut(g, b, dt) {
  const q = b.limp, v = Math.hypot(b.vx, b.vz); q.t += dt; CTL.brake = Math.min(0.55, 0.1 + q.t * 0.11); CTL.steer = q.s * Math.min(1, q.t * 0.8) * Math.min(1, v / 5); stepBody(b, dt, CTL, g.world, g.cars.mu, g.cars.onHit); if (v > 2) g.peds.carHits(b); b.loose = Math.max(b.loose, 0.1); /* others feel it when it runs into them */
  if (!q.out && v < 3.4 && q.t > 0.5) { q.out = true; if (isBus(b.type)) { if (q.all) g.jack.oust(b); g.jobs?.bus.abandon(b); } else if (!g.police.units.includes(b)) { if (q.all && b.occ[0]) g.jack.leave(b, 0, 0.05); g.jack.empty(b); } } if (v < 0.15 && Math.abs(b.w) < 0.05 && !b.air && q.t > 0.8) { b.limp = null; b.loose = 0; b.vx = b.vz = b.w = b.speed = 0; b.steer = 0; b.asleep = true; }
}
/** The driver is dead. In a cabin he sinks over the wheel and stays there as b.body until somebody pulls him out; the seat counts as empty (b.occ[0]) for everything that asks for a driver. */
function slump(g, b) { const c = b.occ[0]; b.occ[0] = null; if (b.body) g.crowd.remove(b.body); b.body = c; c.clip = 'slump'; c.phase = 0; c.rate = 0.62; c.look = 0; c.hp = 0; }
/** Somebody in a vehicle is hit: the driver dies on his seat, others fall out. */
export function woundRider(arms, h, d, by, dx, dz, again) {
  const g = arms.g, b = h.v, i = h.seat, c = b.occ[i], me = by === 'player', cop = c?.model === 'police'; if (!c) return; if (!again) { g.fx?.dust(c.x, c.y + 0.4, c.z, 0.3); g.sfx('thud', c, 0.5); for (const f of arms.hooks.hit) f(b, by, d); if (me && cop) arms.crimeCop(null); } c.hp = (c.hp ?? 85) - d * (h.pane ? 0.95 : 1.1) * (me ? 1 : 0.4); /* stray shots of the police and of gangs do not empty the street */
  if (b.ai) { b.ai.cruise = Math.max(b.ai.cruise, 13); b.ai.mood = 1; b.ai.dwell = 0; } if (c.hp > 0) return; if (i === 0 && cabin(b)) slump(g, b); else out(g, b, i, dx, dz, by); if (me) { g.stat('shot'); g.police.crime(cop ? Math.max(0.2, 3.05 - g.police.heat) : 0.55, cop ? 'cop' : 'hit', null); }
  if (i === 0) lose(g, b);
}
/** Shot to pieces or on fire while somebody drives: it rolls out, and everybody gets out and runs before it blows up. */
export function forsake(g, b) { idle(g, b); b.asleep = false; b.limp = { t: 0, s: 0, out: false, all: true }; }
/** Without a driver from now on. */
export function lose(g, b) { idle(g, b); b.keep = b === g.player.car; b.asleep = false; b.slain = true; b.limp = { t: 0, s: (Math.random() < 0.5 ? -1 : 1) * (0.05 + Math.random() * 0.12), out: false }; }
/** It blows up: whoever is still inside dies. */
export function burn(arms, b) { const g = arms.g, was = b.occ[0]; for (let i = b.occ.length - 1; i >= 0; i--) { if (!b.occ[i]) continue; if (i === 0 && cabin(b)) slump(g, b); else out(g, b, i, Math.random() - 0.5, Math.random() - 0.5, 'blast'); } if (was && !b.occ[0]) lose(g, b); }
/** Off the seat: down on the road beside the vehicle, or away on his own feet. */
function out(g, b, i, dx, dz, dead) {
  const c = b.occ[i], S = b.M.seats[i] || b.M.seats[0], s = Math.sin(b.yaw), k = Math.cos(b.yaw), w = b.M.wid / 2 + 0.55; let e = dead ? (dx * k - dz * s < 0 ? -1 : 1) : S.x < 0 ? -1 : 1, x = 0, z = 0, ok = false; const inside = b.occ.length > 11 && !S.out; for (let n = 0; n < 2 && !ok; n++, e = -e) { x = b.x + e * w * k + S.z * s; z = b.z - e * w * s + S.z * k; ok = g.bodies.free(x, z, b.y, 0); if (ok) break; }
  if (!ok || inside) { g.crowd.remove(c); b.occ[i] = null; return null; } /* sinks down between the seats */ const p = g.jack.take(b, i); if (!p) return null; p.c.x = x; p.c.z = z; p.c.y = b.y; p.c.yaw = b.yaw; p.c.pitch = p.c.roll = 0; p.st = 'idle'; p.keep = false; g.jack.swing(b, g.jack.doorOf(b, i, e), 1, 6, 0, { flap: true }); if (dead) { p.shot = true; g.peds.hit(p, e * k * 1.6 + b.vx * 0.5, -e * s * 1.6 + b.vz * 0.5, 0); p.hp = 0; if (!p.dead) g.brawl.die(p); for (const f of g.arms.hooks.kill) f(p, dead); } else { p.st = 'flee'; p.t = 7; p.fx = b.x; p.fz = b.z; p.v = 1; p.c.clip = 'flee'; } return p;
}

