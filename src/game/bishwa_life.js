// What waits at the known places of Airport Road while the player is near: ambulances before the hospital, relatives under its porch, customers at the medicine shops, passengers on the platform. The buildings: world/bishwa_places.js.
// One place at a time, looked at twice a second. Everything here is an ordinary vehicle or walker of the game: it can be driven, it runs away; when he is gone it is taken away again.
const SPOTS = [
  { x: 4160, z: -1318, near: 150, far: 200, /* type, x, z, yaw: nose to -z at 0 */
    cars: [['ambulance', 4186, -1319.5, 1.571], ['ambulance', 4212, -1346, 0], ['cng', 4111, -1318, 1.571], ['ambulance', 4212, -1356, 0], ['micro', 4212, -1368, 3.142]],
    folk: [[4141, -1332.5, 0.2, 'talk'], [4142.4, -1332.3, -1.2, 'idle'], [4157, -1332.7, 0.3, 'phone'], [4163, -1322, -1.6, 'idle2'], [4182, -1330, 2.9, 'talk'], [4183.3, -1329.4, 1.4, 'idle'], [4118, -1330.2, 3, 'idle'], [4119.2, -1330.5, -2.7, 'phone'], [4176, -1330, 1.2, 'idle2'], [4124, -1329.6, 2, 'idle']] },
  { x: 4262, z: -1121, near: 120, far: 160, cars: [['cng', 4231, -1116.6, 1.5], ['rickshaw', 4224.5, -1116.9, 1.5]], folk: [[4261.5, -1123, 0.1, 'idle'], [4270.6, -1122.8, -0.2, 'phone'], [4279, -1122.9, 0.2, 'talk'], [4285.6, -1121.6, 0.9, 'idle2'], [4257.5, -1121, 2, 'idle']] },
  { x: 4270, z: -985, near: 130, far: 170, y: 0.8, cars: [], folk: [[4246.6, -974.7, -2.5, 'idle'], [4248, -975.9, 0.6, 'talk'], [4264.5, -986.4, 2.2, 'phone'], [4277, -996.2, 2.4, 'idle2'], [4284, -1000.6, 2.2, 'idle'], [4299, -1011.6, 2.6, 'idle']] }];
const MEN = ['man_shirt', 'old_man', 'man_panjabi', 'labourer', 'office'], WOMEN = ['woman_sari', 'woman_salwar', 'woman_burqa', 'woman_kurti'];
export class BishwaLife {
  constructor(g) { this.g = g; this.t = 0; this.on = null; this.cars = []; this.folk = []; }
  step(dt) {
    if ((this.t -= dt) > 0) return; this.t = 0.5; const g = this.g, P = g.player, d = (s) => Math.hypot(P.x - s.x, P.z - s.z); if (this.on && d(this.on) > this.on.far) this.clear(); if (P.st === 'metro') return;
    if (!this.on) { let b = null; for (const s of SPOTS) if (d(s) < s.near && (!b || d(s) < d(b))) b = s; if (!b) return; this.fill(b); return; }
    for (const s of SPOTS) if (s !== this.on && d(s) < s.near * 0.6 && d(s) < d(this.on) * 0.5) { this.clear(); return; }
    for (const b of this.cars) if (b === P.car) b.keep = false; /* his now */
  }
  fill(s) {
    const g = this.g, P = g.player, low = g.Q.low; this.on = s; let n = s.cars.length; if (low) n = Math.min(n, 2);
    for (const [type, x, z, yaw] of s.cars.slice(0, n)) { if (Math.hypot(P.x - x, P.z - z) < 8 || g.cars.near(x, z, 3)) continue; const b = g.cars.add(type, x, z, yaw); b.keep = b.asleep = true; b.stolen = false; this.cars.push(b); }
    const m = low ? Math.ceil(s.folk.length * 0.5) : s.folk.length; g.peds.room(m); s.folk.slice(0, m).forEach(([x, z, yaw, clip], i) => { if (Math.hypot(P.x - x, P.z - z) < 3) return; const L = i % 2 ? WOMEN : MEN, p = g.peds.make(x, z, null, L[(Math.random() * L.length) | 0]); if (!p) return; p.keep = true; p.st = 'bus'; p.t = 1e6; p.c.clip = clip; p.c.yaw = yaw; p.c.y = s.y || 0; this.folk.push(p); });
  }
  clear() {
    const g = this.g; for (const b of this.cars) { if (b.dead) continue; b.keep = false; if (b !== g.player.car && b.asleep) g.cars.remove(b); } for (const p of this.folk) { if (p.gone) continue; p.keep = false; if (p.st === 'bus') { p.st = 'walk'; p.path = null; p.t = 6; p.v = 1; p.c.clip = p.woman ? 'walkF' : 'walk'; } } this.cars = []; this.folk = []; this.on = null;
  }
}
