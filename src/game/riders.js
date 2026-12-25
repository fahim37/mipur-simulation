// Bullets and vehicles: the real shape of the body (its middle level of detail), so that a shot goes through the open sides of a tempo, a CNG or a rickshaw and through window glass, and the people who sit inside.
const GLASS = 4, SEAT = { x: 0, y: 0, z: 0, yaw: 0, pitch: 0, roll: 0, scale: 1 }, L = new Float64Array(6);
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
/** Somebody in a vehicle is hit. Drivers of missions, races and police cars stay in their seats: there the vehicle suffers instead. */
export function woundRider(arms, h, d, by, dx, dz, again) {
  const g = arms.g, b = h.v, i = h.seat, c = b.occ[i], me = by === 'player', P = g.player; if (!c) return; if (!again) { g.fx?.dust(c.x, c.y + 0.4, c.z, 0.3); g.sfx('thud', c, 0.5); for (const f of arms.hooks.hit) f(b, by, d); } c.hp = (c.hp ?? 85) - d * 1.1; const bound = b === P.car || b.mission || b.chase || b.type === 'police' || (i === 0 && b.keep);
  if (b.ai && !bound) { b.ai.cruise = Math.max(b.ai.cruise, 13); b.ai.mood = 1; b.ai.dwell = 0; } if (c.hp > 0) return; if (bound) { c.hp = 30; b.hp -= i ? 0 : 12; if (b.ai && !i) b.ai.lim = 0; return; } out(g, b, i, dx, dz, by); if (me) { g.stat('shot'); g.police.crime(0.55, 'hit', null); }
  if (i === 0) { /* nobody at the wheel: it rolls out, and whoever can runs */ b.ai = null; b.asleep = false; b.keep = false; if (b.occ.length < 12) for (let k = 1; k < b.occ.length; k++) if (b.occ[k]) out(g, b, k, dx, dz, null); }
}
/** Off the seat: down on the road beside the vehicle, or away on his own feet. */
function out(g, b, i, dx, dz, dead) {
  const c = b.occ[i], S = b.M.seats[i] || b.M.seats[0], s = Math.sin(b.yaw), k = Math.cos(b.yaw), w = b.M.wid / 2 + 0.55; let e = dead ? (dx * k - dz * s < 0 ? -1 : 1) : S.x < 0 ? -1 : 1, x = 0, z = 0, ok = false; const inside = b.occ.length > 11 && !S.out; for (let n = 0; n < 2 && !ok; n++, e = -e) { x = b.x + e * w * k + S.z * s; z = b.z - e * w * s + S.z * k; ok = g.bodies.free(x, z, b.y, 0); if (ok) break; }
  const m = c.model; g.crowd.remove(c); b.occ[i] = null; if (!ok || inside) return null; /* sinks down between the seats */ const p = g.peds.make(x, z, null, m); if (!p) return null; p.c.y = b.y; p.keep = false; if (dead) { p.shot = true; g.peds.hit(p, e * k * 1.6 + b.vx * 0.5, -e * s * 1.6 + b.vz * 0.5, 0); p.hp = 0; if (!p.dead) g.brawl.die(p); for (const f of g.arms.hooks.kill) f(p, dead); } else { p.st = 'flee'; p.t = 7; p.fx = b.x; p.fz = b.z; p.v = 1; p.c.clip = 'flee'; } return p;
}

