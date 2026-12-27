// What moves at the Mosquito Control Air Base (world/base_site.js): the boom at the gate, which breaks when a car goes through, the radar dish, three guards who mind the jet, and what is special about flying it: the afterburner and the bang.
// Called from air.js: step() every step, enter() when he gets into an aircraft, burn() before the jet is moved, place() for the maps.
import * as THREE from 'three'; import { Hull, airMats } from '../vehicles/air_models.js'; import { CAST } from '../render/shadows.js'; import { GATE, HUT, JET, RADAR, RUN, place } from '../world/base_data.js'; import { man, ok, clip, walk } from './crime_kit.js';
const L = (bn, en) => ({ bn, en }), R = Math.random, cl = (x, a, b) => (x < a ? a : x > b ? b : x), wrap = (a) => a - Math.PI * 2 * Math.round(a / (Math.PI * 2)), GUARD = L('গার্ড', 'Guard'), pick = (a) => a[(R() * a.length) | 0];
/** Yaw of a craft on the apron: nose to the strip. */
export const FACE = Math.atan2(-RUN.uz, RUN.ux);
/** Its line in PADS of air.js: kind, x, z, yaw, metres of free ground ahead, 2 = this base. */
export const JETPADS = [['baaj', ...place(...JET), FACE, 420, 2], ['machranga', ...place(221, 72), FACE, 420, 2]];
/** Where it stands when he has got in: at the north end, nose down the strip. */
export const LINE = [...place(9, RUN.t), RUN.yaw];
export const JETNAMES = { baaj: L('বাজ', 'Baaj'), machranga: L('মাছরাঙা', 'Machranga') };
const MARK = { x: JETPADS[0][1], z: JETPADS[0][2], kind: 'plane', edge: false, label: L('কালবৈশাখী বিমান ঘাঁটি: ফাইটার জেট', 'Kalboishakhi Air Base: fighter jets') };
const STOP = [['এই! ওইটা আমগো জেট!', 'Hey! That is our jet!'], ['নামেন ভাই! ওইটার কিস্তি এখনও শেষ হয় নাই!', 'Get down! We are still paying it off!'], ['স্যার ঘুমায়! আওয়াজ কইরেন না!', 'The boss is asleep! No noise!']], CRASH = [['বাঁশটা নতুন লাগাইছিলাম!', 'That boom was brand new!'], ['থামতে কইছি, ভাঙতে কই নাই!', 'I said stop, not break it!']], HELLO = [['পাস আছে? না থাকলেও সমস্যা নাই, আমি তো দেখি নাই।', 'Got a pass? Never mind, I saw nothing.'], ['জেটে হাত দিবেন না। চাবি ভিতরেই আছে, তাই কইলাম।', 'Do not touch the jet. The key is inside, that is why I say it.']];
/** On the job the guards know him. */
const g_dog = (g) => g.jobs?.dog?.mine;
export class Base {
  constructor(air) {
    const g = (this.g = air.g), m = airMats(g.Q); this.air = air; this.folk = []; this.t = 0; this.boom = { a: 0, w: 0, off: 0, y: 1.05 }; this.bang = 0; this.near = false; const add = (h, x, y, z) => { const q = new THREE.Mesh(h.geo(), m.body); q.layers.enable(CAST); q.userData.depth = m.depth; q.position.set(x, y, z); q.rotation.order = 'YXZ'; q.visible = false; g.scene.add(q); return q; };
    // the boom, hinged at the guard hut: x runs along it
    { const h = new Hull(), l = GATE.h * 2 - 2.6; for (let i = 0; i < 8; i++) { h.mat(i & 1 ? 0xf3efe4 : 0xb3202b, 'paint'); h.rod([i / 8 * l, 0, 0], [(i + 1) / 8 * l, 0, 0], 0.055, 0.055, 6, i === 7); } h.mat(0x2a2d30, 'matt'); h.box(-0.9, -0.16, -0.12, -0.15, 0.16, 0.12); h.mat(0xff2a1a, 'red'); h.box(l * 0.55, 0.06, -0.05, l * 0.55 + 0.1, 0.16, 0.05); const [x, z] = place(GATE.s + GATE.h - 0.75, GATE.t); this.bar = add(h, x, 1.05, z); this.bar.rotation.y = this.by = Math.atan2(RUN.uz, -RUN.ux); this.at = place(GATE.s + 0.6, GATE.t); }
    // the dish on its mast
    { const h = new Hull(), n = g.Q.low ? 10 : 16, k = 3, F = (i, j) => { const a = i / n * 2 * Math.PI, r = j / k; return [Math.cos(a) * r * 2.5, 1.5 + Math.sin(a) * r * 1.35, 0.55 - r * r * 0.75]; }; for (const s of [1, -1]) { h.mat(s > 0 ? 0xe9e6da : 0x6f8a5a, 'matt'); for (let i = 0; i < n; i++) for (let j = 0; j < k; j++) { const q = [F(i, j), F(i + 1, j), F(i + 1, j + 1), F(i, j + 1)], nn = [0, 0, -s]; s > 0 ? h.quad(q[0], q[3], q[2], q[1], nn) : h.quad(q[0], q[1], q[2], q[3], nn); } } h.mat(0x9aa0a3, 'metal'); h.rod([0, -0.1, 0.3], [0, 1.5, 0.5], 0.12, 0.09, 7); h.rod([0, 1.5, 0.5], [0, 1.5, -1.1], 0.04, 0.03, 5); h.mat(0xb3202b, 'paint'); h.rod([0, 1.5, -1.05], [0, 1.5, -1.35], 0.13, 0.1, 7); h.mat(0x44503a, 'matt'); h.box(-0.5, -0.1, -0.3, 0.5, 0.35, 1.0); const [x, z] = place(...RADAR); this.dish = add(h, x, 5.0, z); }
  }
  /** Anywhere near: the marks for the maps. */
  blips(l) { if (this.jets.some((b) => b.st === 'park' && b !== this.air.cur && Math.hypot(b.x - b.home[0], b.z - b.home[1]) < 3)) l.push(MARK); }
  get jets() { return (this._j ??= this.air.list.filter((b) => b.K.ab)); }
  say(L0, now = true) { this.g.jobs?.crime?.talk?.say([[GUARD, ...pick(L0)]], now); }
  /** He has got into something: the guards shout, and it counts like a stolen police car. */
  enter(b) {
    if (!b.K.ab || g_dog(this.g) || Math.hypot(b.x - b.home[0], b.z - b.home[1]) > 40) return; const g = this.g; this.angry = 14; this.say(STOP); g.sfx('whistle', b, 0.9); g.after(0.9, () => g.sfx('shout_m', b, 1)); g.after(2.2, () => g.sfx('whistle', b, 0.7)); g.police?.crime(1.2, 'cop');
  }
  // ---------------------------------------------------------------- the jet
  /** The flame: while he holds the gas with the throttle all the way open. c: what he does. */
  burn(b, dt, c) {
    const g = this.g, on = c.y > 0.5 && b.thr > 0.96 && b.hp > 0 && !(c.up < -0.4), was = b.ab || 0; b.ab = cl(was + (on ? dt / (b.air ? 0.5 : 1.3) : -dt * 2.2), 0, 1); const v = Math.hypot(b.vx, b.vy, b.vz);
    if (was < 0.05 && b.ab >= 0.05) { g.sfx('thunder', b, 0.45); g.cam.bump(0.35); }
    if (b.ab > 0.05) g.audio?.loop?.('burner', 'airflow', 0.35 + 0.6 * b.ab, b.x, b.y + 1.5, b.z, 0.4 + 0.12 * b.ab);
    if (v > 116 && b.air && !(this.bang > g.time)) { /* through the wall of sound, or so it feels at 420 km/h */ this.bang = g.time + 25; g.sfx('explosion', b, 0.5); g.cam.bump(0.9); for (let i = 0; i < (g.Q.low ? 12 : 22); i++) { const a = i / (g.Q.low ? 12 : 22) * 6.283, x = Math.cos(a), y = Math.sin(a), s = Math.sin(b.yaw), k = Math.cos(b.yaw); g.fx.puff(b.x + x * k * 2.4, b.y + 1.5 + y * 2.4, b.z - x * s * 2.4, b.vx * 0.8 + x * k * 9, b.vy + y * 9, b.vz * 0.8 - x * s * 9, 0.5, 2.6, 0.55, 0.95, 0.96, 1, 0.4); } if (b.alt < 60) g.peds.scare(b.x, b.z, 45, 0.7); }
  }
  // ---------------------------------------------------------------- every step
  step(dt) {
    const g = this.g, P = g.player, d = Math.hypot(P.x - MARK.x, P.z - MARK.z), near = d < 420; this.t += dt; for (const b of this.jets) { if (b !== this.air.cur && b.ab) b.ab = Math.max(0, b.ab - dt * 2); if (!b.mesh.visible) continue; const v = Math.hypot(b.vx, b.vy, b.vz); b.mesh.burn(b.ab || 0, this.t, b.air ? cl(1 - Math.abs(v - 114) / 9, 0, 1) * cl(b.alt / 20, 0, 1) : 0); b.mesh.wheels(!b.air || b.alt < 14 && v < 60, dt); }
    if (near !== this.near) { this.near = near; this.dish.visible = this.bar.visible = near; if (near) { this.dish.updateMatrix(); this.bar.updateMatrix(); } } if (near) { this.dish.rotation.y = this.t * 0.9; this.gate(dt, P); } this.guards(dt, P, d);
  }
  /** The boom breaks off its hinge and tumbles; somebody ties a new one on later. */
  gate(dt, P) {
    const g = this.g, B = this.boom, o = this.bar, [x, z] = this.at; if (!B.off) { for (const b of g.cars.list) { const v = Math.hypot(b.vx || 0, b.vz || 0); if (v < 1 || Math.abs(b.x - x) + Math.abs(b.z - z) > 16) continue; const f = (b.x - x) * RUN.uz - (b.z - z) * RUN.ux, s = (b.x - x) * RUN.ux + (b.z - z) * RUN.uz; if (Math.abs(f) < b.M.len / 2 + 0.25 && Math.abs(s) < GATE.h) { B.off = this.t; const k = 1 / v; B.vx = b.vx * k * Math.min(v, 14) * 0.8; B.vz = b.vz * k * Math.min(v, 14) * 0.8; B.vy = 3.2 + v * 0.16; B.x = o.position.x; B.z = o.position.z; B.y = 1.05; B.r = 0; g.sfx('smash', o.position, 0.8); g.sfx('clatter', o.position, 0.9); g.fx.sparks(b.x, 1.1, b.z, 6); if (b === P.car) { g.cam.bump(0.25); this.angry = 8; this.say(CRASH); g.after(0.5, () => g.sfx('whistle', { x, y: 0, z }, 0.9)); } break; } } if (!B.off) return; }
    const t = this.t - B.off; if (t < 3) { B.vy -= 11 * dt; B.x += B.vx * dt; B.z += B.vz * dt; B.y += B.vy * dt; if (B.y < 0.08) { B.y = 0.08; if (B.vy < -1) g.sfx('clatter', { x: B.x, y: 0, z: B.z }, 0.4); B.vy *= -0.3; B.vx *= 0.5; B.vz *= 0.5; } else B.r += dt * 5; o.position.set(B.x, B.y, B.z); o.rotation.set(0, this.by + B.r * 0.5, B.y > 0.1 ? Math.sin(B.r) * 0.4 : 0); } else if (t > 45 && Math.hypot(P.x - x, P.z - z) > 70) { B.off = 0; const [X, Z] = place(GATE.s + GATE.h - 0.75, GATE.t); o.position.set(X, 1.05, Z); o.rotation.set(0, this.by, 0); }
  }
  guards(dt, P, d) {
    const g = this.g, F = this.folk; if (d > 190 || !g.jobs?.fun) { if (F.length && d > 210) { for (const k of F) if (!k.p.gone) g.peds.remove(k.p); F.length = 0; } return; }
    if (!F.length) { if ((this.fT = (this.fT || 0) - dt) > 0 || P.st === 'fly' && P.y > 40) return; this.fT = 6; const q = (s, t, yaw, c) => { const [x, z] = place(s, t), p = man(g, { x, z, yaw: 0, s: 0, c: 1 }, 0, 0, 'man_shirt', c, yaw - Math.PI); if (p) F.push({ p, x, z, yaw, c, t: 3 + R() * 5 }); }; q(HUT[0] - 2.6, HUT[1] + 2.4, FACE + Math.PI, 'idle2'); q(JET[0] - 9, JET[1] + 6, FACE, 'phone'); q(JET[0] + 10, JET[1] - 5, FACE + 0.8, 'idle'); return; }
    this.angry = Math.max(0, (this.angry || 0) - dt); for (let i = 0; i < F.length; i++) { const k = F[i], p = k.p, c = p.c; if (!ok(p) || p.st !== 'act') continue; const pd = Math.hypot(P.x - c.x, P.z - c.z), low = P.st !== 'fly' || P.y < 6;
      if (this.angry > 0 && low && pd < 70) { if (pd > 5) walk(g, p, P.x, P.z, 3.6, dt, 'run'); else { c.yaw += wrap(Math.atan2(c.x - P.x, c.z - P.z) - c.yaw) * Math.min(1, dt * 6); clip(p, 'angry'); } k.back = true; }
      else if (k.back) { if (walk(g, p, k.x, k.z, 1.4, dt) < 0.3 || (k.bt = (k.bt || 0) + dt) > 60) { k.back = false; k.bt = 0; clip(p, k.c); } }
      else { if (pd < 7 && P.st === 'foot') { c.yaw += wrap(Math.atan2(c.x - P.x, c.z - P.z) - c.yaw) * Math.min(1, dt * 4); if (!(this.hiT > g.time) && !g.jobs.crime?.talk?.busy) { this.hiT = g.time + 40; this.say(i ? [HELLO[1]] : [HELLO[0]], false); } } else c.yaw += wrap(k.yaw - c.yaw) * Math.min(1, dt * 2); } }
  }
}
