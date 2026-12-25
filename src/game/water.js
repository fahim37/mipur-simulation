// A man with cold water at the traffic light. He stands on the footpath before a crossing the player drives towards. Whoever stops near him can buy a bottle with one key: it comes flying through the window. In between he throws one to somebody else who waits.
// He never sets foot on the road, so he is in nobody's way and nothing can run him over there. Words only on the screen.
import { K, mat } from '../world/kit.js'; import { dig } from '../ui/text.js'; import { Prop, piece } from './props.js'; import { clip, face, go } from './games.js'; import { isRoad } from './life_walk.js';
const R = Math.random, L = (bn, en) => ({ bn, en }), O = {}, PRICE = 20, GAIN = 20, REACH = 9.5, FLY = 0.62;
export class Water {
  constructor(g, F) {
    this.g = g; this.F = F; this.p = null; this.t = 25; this.look = 0; this.fly = null;
    const pet = mat(K.plastic('#bfe3f2').layer, '#bfe3f2', { rough: 0.5, dirt: 0 }), bottle = (u, x, y, z) => { u.setMat(pet); u.lathe(x, y, z, [[0.001, 0], [0.034, 0.004], [0.036, 0.15], [0.014, 0.2], [0.014, 0.215]], 7); u.setMat(K.plastic('#1766c2')); u.lathe(x, y, z, [[0.0365, 0.06], [0.0365, 0.11]], 7); u.lathe(x, y, z, [[0.016, 0.212], [0.016, 0.232], [0.001, 0.232]], 6); };
    this.box = new Prop(g, piece(g, (u) => { u.setMat(K.plastic('#e8eef0')); u.box(-0.27, 0, -0.18, 0.27, 0.3, 0.18); u.setMat(K.plastic('#d8302a')); u.box(-0.275, 0.1, -0.185, 0.275, 0.2, 0.185); for (let i = 0; i < 4; i++) for (let j = 0; j < 2; j++) bottle(u, -0.19 + i * 0.126, 0.13, -0.08 + j * 0.16); })); this.one = new Prop(g, piece(g, (u) => bottle(u, 0, -0.11, 0)));
  }
  /** The footpath, dry ground, nothing on it. */
  walkable(x, z) { const g = this.g; if (!g.city.ch.get(g.map.idx(Math.floor(x / 256), Math.floor(z / 256)))?.grid) return false; /* not loaded yet */ const k = g.world.kind(x, z); return (k === 3 || k === 0) && !isRoad(k) && g.world.height(x, z, 0.6, 0.6) < 0.5; }
  /** The next traffic light on the way of this car: where he can stand before it, 75 to 150 m ahead. */
  find(b) {
    const g = this.g, G = g.graph, A = g.map.A, fx = -Math.sin(b.yaw), fz = -Math.cos(b.yaw), k = G.on(b.x, b.z, 9, (e) => !(A.eF[e] & 2) && A.eK[e] < 6, b.yaw, b.y); if (!k) return null; G.pos(k.e * 2, k.s, 0, O); let d = O.dx * fx + O.dz * fz > 0 ? k.e * 2 : k.e * 2 + 1; if (!G.ok(d)) return null; let far = d & 1 ? k.s : G.len[k.e] - k.s;
    for (let h = 0; h < 6 && far < 170; h++) { const e = d >> 1, n = G.end(d); if (far > 75 && g.cars.signal(n) && G.width(e) >= 6 && !(A.eF[e] & 6)) { for (const back of [9, 13, 17, 22, 28]) { const s = G.len[e] - back; if (s < 3 || far - back < 65) continue; for (const out of [0.8, 1.2]) { G.pos(d, s, -(G.width(e) / 2 + out), O); const x = O.x, z = O.z; if (!this.walkable(x, z) || !this.walkable(x - O.dx * 1.5, z - O.dz * 1.5) || !g.bodies.free(x, z, 0, 0.6) || g.world.ray(x, z, O.dz * -1, O.dx, 3, 1.2) < 2.9 && g.world.ray(x, z, O.dz, -O.dx, 3, 1.2) < 2.9) continue; return { x, z, dx: O.dx, dz: O.dz, d }; } } return null; }
      G.pos(d, G.len[e] - 0.5, 0, O); const ux = O.dx, uz = O.dz; let q = -1, c = 0.75; for (let j = G.off[n]; j < G.off[n + 1]; j++) { const w = G.adj[j]; if (w >> 1 === e || !G.ok(w) || A.eF[w >> 1] & 2 || A.eK[w >> 1] > 6) continue; G.pos(w, 0.5, 0, O); const l = O.dx * ux + O.dz * uz; if (l > c) { c = l; q = w; } } if (q < 0) return null; d = q; far += G.len[q >> 1]; } return null;
  }
  come(q) { const g = this.g, p = this.F.actor(q.x, q.z, ['labourer', 'puller'][(R() * 2) | 0], 'idle2', 0); if (!p) return false; if (Math.hypot(p.c.x - q.x, p.c.z - q.z) > 0.4) { g.peds.remove(p); return false; } this.p = p; this.q = q; this.sold = 0; this.still = 0; this.npc = 3 + R() * 4; this.busy = 0; this.rest = 0; /* he looks at the road: its middle lies on his other side */ const y = g.world.height(q.x, q.z, 0.5, 0.6), s = 0.55; this.box.at(q.x - q.dx * s, y, q.z - q.dz * s, Math.atan2(-q.dx, -q.dz) + Math.PI / 2); return true; }
  leave(wait = 80 + R() * 70) { if (this.p) this.F.free(this.p); this.p = null; this.box.hide(); this.t = wait; }
  /** Where the bottle goes in at this vehicle, or null: too far, or something tall in between. */
  window(b) {
    const g = this.g, c = this.p.c, s = Math.sin(b.yaw), k = Math.cos(b.yaw), side = (c.x - b.x) * k - (c.z - b.z) * s > 0 ? 1 : -1; O.x = b.x + side * b.M.wid * 0.38 * k; O.z = b.z - side * b.M.wid * 0.38 * s; O.y = b.y + Math.min(1.25, b.M.hei * 0.68); const dx = O.x - c.x, dz = O.z - c.z, l = Math.hypot(dx, dz); if (l > REACH || Math.abs(b.y - c.y) > 1) return null; if (g.world.ray(c.x, c.z, dx / l, dz / l, l, 1.7) < l - 0.3) return null; for (let i = 0.8; i < l - 0.6; i += 0.7) { const q = g.bodies.carAt(c.x + dx / l * i, c.z + dz / l * i, b.y, 0.15, b); if (q && q.M.hei > 1.95) return null; } return O;
  }
  throw(b, mine) { const w = this.window(b); if (!w) return false; const c = this.p.c; c.clip = clip(this.g, 'give', 'wave'); c.phase = 0; face(this.p, w.x, w.z); this.busy = 1.5; this.fly = { b, mine, t: -0.35, x: c.x, y: c.y + 1.35, z: c.z, lx: w.x - b.x, ly: w.y - b.y, lz: w.z - b.z }; return true; }
  flight(dt) {
    const f = this.fly, g = this.g; if ((f.t += dt) < 0) return; const u = f.t / FLY, b = f.b; if (b.dead || Math.hypot(b.x - f.x, b.z - f.z) > 16) { this.one.hide(); this.fly = null; if (f.mine) g.player.money += PRICE; /* driven off: his money back */ return; }
    if (u < 1) { this.one.at(f.x + (b.x + f.lx - f.x) * u, f.y + (b.y + f.ly - f.y) * u + 1.1 * 4 * u * (1 - u), f.z + (b.z + f.lz - f.z) * u, f.t * 9, f.t * 11, 0); return; } this.one.hide(); this.fly = null; if (!f.mine) return; const P = g.player; P.health = Math.min(100, P.health + GAIN); g.sfx('slurp', P, 0.5); g.stat('water'); g.toast('ঠান্ডা পানি, কলিজা ঠান্ডা', 'Cold water, just in time');
  }
  step(dt, inp) {
    const g = this.g, P = g.player, F = this.F, J = F.jobs, p = this.p, b = P.st === 'drive' ? P.car : null; if (this.fly) this.flight(dt);
    if (!p) { if ((this.t -= dt) > 0 || (this.look -= dt) > 0) return; this.look = 1; if (!b || P.y > 1.5 || g.U.uNight.value > 0.5 || g.rain > 0.35 || g.police.stars || Math.abs(P.speed) < 4) return; const q = this.find(b); if (q) this.come(q); return; }
    const c = p.c, d = Math.hypot(c.x - P.x, c.z - P.z); if (p.gone || p.st !== 'act') { this.p = null; this.box.hide(); this.t = 120; return; } if (d > 175 || g.police.stars || (g.arms?.hot > 0 && d < 60)) return this.leave(); if ((this.busy -= dt) > 0) { c.speed = 1; return; } const q = this.q;
    /* the player's car stands near: he walks level with it, on the footpath */
    this.rest -= dt; /* after a sale the others have their turn */ const calm = b && this.sold < 3 && !J.cur && !F.ev?.goal && !J.bus.on && Math.abs(P.speed) < 0.7; this.still = calm ? this.still + dt : 0; let want = 0, mine = null; if (calm && d < 26) { const a = (b.x - q.x) * q.dx + (b.z - q.z) * q.dz; if (a > -16 && a < 6) { want = a; mine = this.rest > 0 || !this.window(b) ? null : b; } }
    if (this.still < 0.6) want = 0; const tx = q.x + q.dx * want, tz = q.z + q.dz * want, l = Math.hypot(tx - c.x, tz - c.z); if (l > 0.5 && !mine) { const x = c.x, z = c.z; go(F, p, tx, tz, 1.7, dt); if (!this.walkable(c.x, c.z)) { c.x = x; c.z = z; c.clip = 'idle2'; } return; } /* not one step onto the road */
    if (mine) { face(p, b.x, b.z, dt * 6); c.clip = clip(g, 'wave', 'talk'); c.speed = 1; if (this.still > 0.5 && !this.fly) { F.near = { text: L(`ঠান্ডা পানি ৳${dig(PRICE)}`, `Cold water, ${PRICE}`) }; if (inp.hit('action')) { inp.eat('action'); if (P.money < PRICE) { g.sfx('ui_back', P, 0.6); g.toast('পানির ট্যাকাও নাই!', 'Not even enough for water'); this.busy = 1; } else if (this.throw(b, true)) { P.money -= PRICE; this.sold++; this.rest = 14; this.npc = 2; } } } return; }
    c.speed = 1; face(p, q.x + q.dz * -5 * this.sideOf(q), q.z + q.dx * 5 * this.sideOf(q), dt * 4); if (c.clip !== 'idle2' && !c.clip.startsWith('idle')) c.clip = 'idle2'; if (d < 80 && (this.npc -= dt) < 0 && !this.fly) { this.npc = 7 + R() * 8; for (const o of g.cars.list) if (o !== b && o.ai && o.ai.v < 0.2 && o.M.hei < 2.3 && Math.hypot(o.x - c.x, o.z - c.z) < 9 && this.throw(o, false)) break; }
  }
  /** On which side of him the road lies. */
  sideOf(q) { if (q.sd) return q.sd; const W = this.g.world; return (q.sd = isRoad(W.kind(q.x - q.dz * 2.6, q.z + q.dx * 2.6)) ? 1 : -1); }
}
