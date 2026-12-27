// How a small motor boat moves: it pushes its bow up, comes to lie flat on the water when it is fast, slides on in a bend, rocks a little, and glances off banks, jetties, piers and other boats without ever climbing on them.
// The surface is flat (WATER). Three circles along the keel stand for the hull. The nose is -z, as with the vehicles.
import { WATER } from '../game/swim.js';
const cl = (x, a, b) => (x < a ? a : x > b ? b : x), wrap = (a) => a - Math.PI * 2 * Math.round(a / (Math.PI * 2)), Q = { x: 0, z: 0 }, N8 = Array.from({ length: 8 }, (_, i) => [Math.cos(i * Math.PI / 4), Math.sin(i * Math.PI / 4)]);
/** m/s: 14.6 is 52 km/h. acc: first pull. */
export const BOAT = { top: 14.6, acc: 5.4, back: 4.2, len: 5.7, wid: 1.9, hei: 1.0, rows: [[-1.95, 0.62], [0, 0.95], [1.75, 0.92]] };
export function makeBoat(kind, x, z, yaw) { return { type: 'boat', boat: true, kind, x, z, y: WATER, yaw, vx: 0, vz: 0, w: 0, steer: 0, speed: 0, side: 0, pl: 0, pit: 0, roll: 0, pitV: 0, rollV: 0, gas: 0, hp: 100, t: Math.random() * 9, cap: BOAT.top, beta: 0, drift: 0, air: false, knock: 0, jam: 0, ok: [x, z, yaw], ok0: [x, z, yaw], okT: 0, s: [BOAT.top, 0, 0, 0, 0, 900, 'cng', 0], f: { cr: 0.0006 }, M: { len: BOAT.len, wid: BOAT.wid, hei: BOAT.hei, cam: { dist: 8, h: 1.1 } } }; }
/** One step. c: { gas 0..1, brake 0..1, steer -1 right .. 1 left, slip }. W: the world or null (far away, nothing is asked), wet(x, z): open water, hit(b, v, x, z): it has knocked against something. */
export function stepBoat(b, dt, c, W, wet, hit) {
  b.t += dt; const sy = Math.sin(b.yaw), cy = Math.cos(b.yaw), fx = -sy, fz = -cy; let v = b.vx * fx + b.vz * fz, r = b.vx * cy - b.vz * sy; const dead = b.hp <= 0, gas = dead ? 0 : c.gas || 0, brk = dead ? 0 : c.brake || 0, v0 = v;
  b.gas += (gas - b.gas) * Math.min(1, dt * 4); const top = b.cap; // the push fades towards top speed, let go it glides on for a while
  if (gas && !brk) v += v < top ? BOAT.acc * b.gas * (1 - Math.pow(cl(v / top, 0, 1), 1.7)) * (v < -0.2 ? 1.5 : 1) * dt : -(v - top) * dt * 0.8; if (brk) v += v > 0.4 ? -6.2 * brk * dt : v > -BOAT.back * brk ? -2.7 * brk * dt : 0; if (!gas || brk) v -= (v * 0.09 + v * Math.abs(v) * 0.013) * dt; if (!gas && !brk) v -= cl(v, -0.35 * dt, 0.35 * dt);
  const av = Math.abs(v), pl = cl((av - 5) / 5.5, 0, 1); b.pl += (pl - b.pl) * Math.min(1, dt * 2.2); r *= Math.exp(-(c.slip ? 0.75 : 1.5 + 1.5 * b.pl) * dt); /* the keel holds better when it is fast; it always slides on a little */ if (Math.abs(r) > 2) v -= Math.sign(v) * Math.abs(r) * 0.14 * dt * 3;
  // the screw pushes the stern round, so it turns on the spot with a little gas; full lock is calmer at speed
  const way = v < -0.25 ? -1 : 1, bite = cl(av / 4.5, 0, 1), max = (0.16 + 0.5 * Math.max(b.gas, brk * 0.7) * (1 - bite) + 1.02 * bite) * (1 - 0.24 * b.pl) * (c.slip ? 1.25 : 1); b.steer += cl((c.steer || 0) - b.steer, -dt * 6, dt * 6); b.w += (b.steer * way * max - b.w) * (1 - Math.exp(-dt * 3.1)); b.yaw = wrap(b.yaw + b.w * dt);
  b.vx = fx * v + cy * r; b.vz = fz * v - sy * r; b.x += b.vx * dt; b.z += b.vz * dt; b.knock = Math.max(0, b.knock - dt); if (W) touch(b, dt, W, wet, hit);
  { const s = -Math.sin(b.yaw), k = -Math.cos(b.yaw); b.speed = b.vx * s + b.vz * k; b.side = -b.vx * k + b.vz * s; } b.beta = b.speed > 2.5 ? cl(Math.atan2(b.side, b.speed), -0.8, 0.8) : 0; b.drift = c.slip ? 0.8 : 0;
  // bow up while it climbs onto its own wave, flat when it planes; leans into the bend; rocks on small waves, two waves of different length
  const q = b.t, u = Math.abs(b.speed), sea = 1 - 0.55 * b.pl, hump = Math.exp(-(((u - 5.8) / 2.9) ** 2)) * (b.speed > 0 ? 0.105 * (0.45 + 0.55 * b.gas) : -0.02), P = hump + 0.028 * b.pl + cl((b.speed - v0) / Math.max(dt, 1e-3), -8, 8) * 0.0022 + (Math.sin(q * 1.25 + b.x * 0.11) * 0.011 + Math.sin(q * 2.1 + b.z * 0.13) * 0.006) * sea + Math.sin(q * 7.3) * 0.006 * b.pl, O = b.w * (0.05 + 0.13 * b.pl) + (Math.sin(q * 1.6 + b.z * 0.09) * 0.02 + Math.sin(q * 0.93 + 1) * 0.013) * sea;
  b.pitV += ((P - b.pit) * 26 - b.pitV * 6.5) * dt; b.pit += b.pitV * dt; b.rollV += ((O - b.roll) * 30 - b.rollV * 6) * dt; b.roll += b.rollV * dt; b.y = WATER + Math.max(0, b.pit) * 1.5 + 0.05 * b.pl + Math.sin(q * 1.45) * 0.022 * sea + Math.sin(q * 8.1) * 0.008 * b.pl - (b.sunk || 0);
}
/** Everything it can knock against: water that ends, walls and piers. Afterwards it is always on open water again. */
function touch(b, dt, W, wet, hit) {
  let max = 0, hx = 0, hz = 0, any = false; for (let i = 0; i < 3; i++) for (const [l, r] of BOAT.rows) {
    const s = Math.sin(b.yaw), c = Math.cos(b.yaw), x = b.x + l * s, z = b.z + l * c; let nx = 0, nz = 0, d = 0, n = 0; if (!i) { Q.x = x; Q.z = z; if (W.push(Q, r * 0.86, WATER + 0.15, 0.9)) { nx = Q.x - x; nz = Q.z - z; d = Math.hypot(nx, nz); if (d > 1e-4) { nx /= d; nz /= d; any = true; move(b, l, nx, nz, d); const q = blow(b, l, nx, nz); if (q > max) { max = q; hx = x; hz = z; } } } }
    nx = nz = 0; for (const [a, e] of N8) if (!free(W, wet, b.x + l * s + a * r, b.z + l * c + e * r, l)) { nx -= a; nz -= e; n++; } if (!n) continue; any = true; d = Math.hypot(nx, nz); if (d < 0.2) continue; nx /= d; nz /= d; move(b, l, nx, nz, 0.05 + 0.05 * Math.min(n, 4)); const q = blow(b, l, nx, nz); if (q > max) { max = q; hx = x - nx * r; hz = z - nz * r; }
  }
  if (!any) { if ((b.okT -= dt) < 0) { b.okT = 0.4; if (Math.hypot(b.x - b.ok[0], b.z - b.ok[1]) > 3) { b.ok0 = b.ok; b.ok = [b.x, b.z, b.yaw]; } } } else if (!wet(b.x, b.z)) { /* never on land */ const o = b.ok; b.x += (o[0] - b.x) * 0.25; b.z += (o[1] - b.z) * 0.25; b.vx *= 0.5; b.vz *= 0.5; if (!wet(b.x, b.z)) { b.x = o[0]; b.z = o[1]; b.vx = b.vz = 0; } }
  if (max > 0.7 && b.knock <= 0) { b.knock = 0.35; hit?.(b, max, hx, hz); }
}
const free = (W, wet, x, z, l) => wet(x, z) && (l > 1 || W.ceiling(x, z, WATER + 0.1) > WATER + 2.3 /* a low bridge is a wall for it */);
/** Shifts it away from what it touches; the end that touches gives way most. */
function move(b, l, nx, nz, d) { b.x += nx * d; b.z += nz * d; const s = Math.sin(b.yaw), c = Math.cos(b.yaw), t = (l * c * nx - l * s * nz) /* l along (s, c), turning it by +yaw moves it along (c, -s) * l */; b.yaw += cl(t * d * 0.12, -0.03, 0.03); }
/** Takes the speed towards it away, gives a little back, brushes along. Returns how hard it was. */
function blow(b, l, nx, nz) { const v = b.vx * nx + b.vz * nz; if (v >= 0) return 0; const k = -v * 1.22; b.vx += nx * k; b.vz += nz * k; b.vx *= 0.985; b.vz *= 0.985; const s = Math.sin(b.yaw), c = Math.cos(b.yaw); b.w = cl(b.w + (l * c * nx - l * s * nz) * -v * 0.16, -1.6, 1.6); return -v; }
/** Two boats against each other: they part, the push goes over to the other. Returns how hard they met. */
export function bump(a, b) {
  if (Math.abs(a.x - b.x) + Math.abs(a.z - b.z) > 9) return 0; const sa = Math.sin(a.yaw), ca = Math.cos(a.yaw), sb = Math.sin(b.yaw), cb = Math.cos(b.yaw); let m = 0;
  for (const [l, r] of BOAT.rows) for (const [k, q] of BOAT.rows) { const x = a.x + l * sa - b.x - k * sb, z = a.z + l * ca - b.z - k * cb, d = Math.hypot(x, z), o = r + q - d; if (o <= 0 || d < 1e-4) continue; const nx = x / d, nz = z / d; a.x += nx * o * 0.5; a.z += nz * o * 0.5; b.x -= nx * o * 0.5; b.z -= nz * o * 0.5; const v = (a.vx - b.vx) * nx + (a.vz - b.vz) * nz; if (v < 0) { const j = -v * 0.6; a.vx += nx * j; a.vz += nz * j; b.vx -= nx * j; b.vz -= nz * j; m = Math.max(m, -v); } }
  return m;
}
/** The helm of the others: along a list of points, from b.k on, round again from `loop`. Returns the metres to the last point. */
export function helm(b, way, c, loop = -1) { let p = way[b.k]; while (p && Math.hypot(p[0] - b.x, p[1] - b.z) < 9 + Math.abs(b.speed) * 0.6) { b.k++; if (b.k >= way.length && loop >= 0) b.k = loop; p = way[b.k]; } if (!p) { c.gas = 0; c.brake = b.speed > 0.6 ? 1 : 0; c.steer = 0; return 0; } aim(b, p[0], p[1], c); return Math.hypot(p[0] - b.x, p[1] - b.z) + (way.length - 1 - b.k) * 60; }
export function aim(b, x, z, c) { const d = wrap(Math.atan2(b.x - x, b.z - z) - b.yaw); c.steer = cl(d * 2.1 - b.w * 0.35, -1, 1); c.gas = Math.abs(d) > 1.2 ? 0.45 : 1; c.brake = 0; c.slip = false; return d; }
/** It has not moved for a while although he wants to: open water is this way. */
export function open(b, wet) { let x = 0, z = 0; for (let i = 0; i < 16; i++) { const a = i / 16 * Math.PI * 2, s = Math.sin(a), c = Math.cos(a); let k = 0; for (let r = 2; r < 13; r += 2) { if (!wet(b.x + s * r, b.z + c * r)) break; k++; } x += s * k; z += c * k; } const d = Math.hypot(x, z); return d < 0.5 ? null : [x / d, z / d]; }
