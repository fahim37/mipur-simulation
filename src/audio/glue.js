// Joins the sound to the game: who makes which noise, where the ears are, what the place sounds like.
import { Voice } from './voice.js'; import { createAudio } from './audio.js';
const GEARS = { sedan: [9, 17, 27, 40], sports: [14, 25, 38, 60], bus: [5, 10, 16, 24], truck: [5, 10, 16, 25], moto: [9, 17, 26, 38], cng: [7.5, 15, 25.5], easybike: [17], erick: [14], rickshaw: [9], bicycle: [10] }, OPEN = ['rickshaw', 'erick', 'bicycle', 'moto'], cl = (x, a, b) => (x < a ? a : x > b ? b : x), R = Math.random;
export function hookAudio(g) {
  const A = (g.audio = createAudio({ low: g.Q.low })); g.voice = new Voice(g); g.say = (e, w, t) => g.voice.say(e, w, t); A.decode = (u8) => A.ctx.decodeAudioData(u8.slice().buffer);
  const go = () => { A.unlock(); }; for (const e of ['pointerdown', 'keydown', 'touchend']) addEventListener(e, go, { passive: true }); let me = null, meKind = ''; const pool = new Map();
  g.audioEngine = (b) => { if (me) { me.stop(); me = null; } if (b) { meKind = b.s[6]; me = A.engine(meKind); if (!g.radioOn && !OPEN.includes(meKind)) { g.radioOn = true; if (A.radio.current < 0) A.radio.set((R() * A.radio.stations.length) | 0); } } A.radio.duck(!b); };
  const E = { x: 0, y: 0, z: 0, rpm: 0, load: 0, speed: 0, inside: false }, AM = { traffic: 0.4, crowd: 0.3, night: 0, rain: 0, water: 0, wind: 0.1, bazaar: 0, echo: 0 }, C = { x: 0, y: 0, z: 0 }; let amb = 0, folk = 0, crowd = 0, run = 0, cryT = 0, sqT = 0, whT = 8, dt = 0.016;
  /** Revolutions 0..1 from the speed: up through the gears, back down later, and the throttle comes off for a moment at every change. */
  const rev = (kind, v, gas, b) => { const G = GEARS[kind] || GEARS.sedan, s = Math.abs(v), was = b.gr ?? 0; let i = Math.min(was, G.length - 1); while (i < G.length - 1 && s > G[i] * 0.94) i++; while (i && s < G[i - 1] * 0.74) i--; if (i > was) b.shT = 0.16; b.gr = i; b.shT = Math.max(0, (b.shT || 0) - dt); const lo = i ? G[i - 1] * 0.62 : 0, r = cl((s - lo) / (G[i] - lo), 0, 1.05), want = 0.12 + r * 0.8 + (i === 0 ? gas * 0.16 : 0) - (b.shT ? 0.1 : 0); b.rpmS ??= 0.12; b.rpmS += (want - b.rpmS) * (1 - Math.exp(-dt * 8)); return cl(b.rpmS, 0.08, 1); };
  /** Somebody else's vehicle: pulls when it gains speed, coasts when it does not; hard brakes squeal, a bus lets off air when it stops. */
  const other = (b, e) => {
    const v = Math.abs(b.speed), k = b.s[6], a = cl((v - (b.sndV ?? v)) / dt, -12, 12); b.sndV = v; b.sndA = (b.sndA || 0) + (a - (b.sndA || 0)) * Math.min(1, dt * 5); E.x = b.x; E.y = b.y + 0.6; E.z = b.z; E.speed = v; E.load = cl(0.22 + b.sndA * 0.32, 0.03, 0.95) * (b.shT ? 0.2 : 1); E.rpm = rev(k, b.speed, E.load, b); E.inside = false; e.set(E);
    if (b.sndA < -4.5 && v > 3 && (b.sqT || 0) < g.time && sqT < g.time && !OPEN.includes(k)) { b.sqT = g.time + 9; sqT = g.time + 2.5; g.sfx('brake_squeal', b, cl(-b.sndA / 11, 0.3, 0.8)); } if (k === 'bus' || k === 'truck') { if (v > 3) b.airT = true; else if (v < 0.4 && b.airT) { b.airT = false; g.sfx('airbrake', b, 0.7); } }
  };
  /** Vehicles that the player's car has thrown (b.fl, cars.js): the blow, somebody shouts, and the clatter when they come down. */
  const thrown = (b) => { if (b.fl !== b.sndF) { b.sndF = b.fl; if (b.fl) { b.sndVy = 0; g.sfx('smash', b, 1); if (R() < 0.6) g.after(0.35, () => g.sfx('shout_m', b, 0.7)); } } if (!b.fl) return; const v = b.vy || 0; if (b.sndVy < -1.4 && v > b.sndVy + 0.9) g.sfx('clatter', b, cl(-b.sndVy / 3, 0.4, 1)); b.sndVy = v; };
  /** Gun up to the eye and down again. */
  let aimed = false; const sights = () => { const a = g.arms, on = !!(a && a.sight && a.gun && g.player.st === 'foot'); if (on !== aimed) { aimed = on; if (a.gun && !g.player.dead) g.sfx(on ? 'sight_up' : 'sight_down', g.player, 1); } };
  /** Ten times a second: people who fall, people who run, a scream or two when there is shooting, the whistle at the crossing. */
  const people = () => {
    const P = g.player; let n = 0, f = 0, x = 0, z = 0, cry = null, cop = null, q = 0; for (const p of g.peds.list) { const c = p.c, d = Math.abs(c.x - P.x) + Math.abs(c.z - P.z); if (p.st === 'down') { if (!p.sndDn && d < 45) g.after(0.32, () => g.sfx('body_fall', c, 0.9)); p.sndDn = true; } else p.sndDn = false; if (d > 75) continue; if (d < 45) n++; if (p.st === 'flee' && !p.dead) { const w = d < 40 ? 1 : 0.4; f += w; x += c.x * w; z += c.z * w; if (d > 10 && R() * ++q < 1) cry = p; } else if (p.model === 'traffic_police' && !p.dead) cop = p; }
    crowd = n; run += ((f > 2 ? cl(f / 14, 0, 1) ** 0.7 : 0) - run) * 0.35; if (f > 2) { C.x = x / f; C.y = P.y; C.z = z / f; } if (run > 0.05) A.loop('run', 'run', run, C.x, C.y, C.z, 1);
    if (f > 3 && g.arms?.hot > 0 && cryT < g.time && cry && !A.talking) { cryT = g.time + 2.6 + R() * 4; A.play(cry.woman ? 'scream' : 'shout_m', { x: cry.c.x, y: cry.c.y + 1.5, z: cry.c.z, vol: 0.75 }); }
    if (cop && !g.police.stars && whT < g.time && g.U.uNight.value < 0.5) { whT = g.time + 14 + R() * 18; g.sfx('whistle', cop.c, 0.4); }
  };
  /** Twice a second: what the place sounds like. */
  const place = () => {
    const P = g.player, W = g.world, n = g.U.uNight.value, k = g.graph.nearest(P.x, P.z, 120, (e) => g.map.A.eF[e] & 16), d = k ? k.d : 120; AM.traffic = cl(1 - d / 130, 0.12, 1) * (n > 0.5 ? 0.6 : 1); AM.crowd = cl(crowd / 45, 0, 0.8) * (n > 0.5 ? 0.45 : 1); AM.night = n; AM.rain = g.rain; AM.wind = cl((P.y - 4) / 12, 0.08, 0.6); AM.bazaar = cl(0.7 - d / 60, 0, 0.6) * (n > 0.8 ? 0.4 : 1);
    AM.water = 0; for (let r = 5, v = 1; r < 32 && !AM.water; r += 9, v -= 0.3) for (let i = 0; i < 8; i++) if (W.kind(P.x + Math.cos(i * 0.785) * r, P.z + Math.sin(i * 0.785) * r) === 6) { AM.water = v; break; } AM.echo = W.ceiling(P.x, P.z, P.y + 2) < 20 ? 0.8 : 0; A.ambience(AM);
    A.tension(g.police.stars ? (0.25 + g.police.stars * 0.15) * (g.police.seen ? 1 : 0.7 - 0.5 * g.police.fade) : 0); let b = null, m = 14; for (const s of g.jobs?.tea?.L || []) { const l = Math.hypot(s.q.x - P.x, s.q.z - P.z); if (l < m) { m = l; b = s.q; } } if (b) A.loop('stall', 'stall', 1, b.x, P.y + 1, b.z);
  };
  /** A bullet of somebody else that goes past the player's ears. */
  const past = (id, from, s) => { if (from === 'player') return; const P = g.player, x = P.x - s.x, y = P.y + 1.4 - s.y, z = P.z - s.z, t = x * s.dx + y * s.dy + z * s.dz; if (t < 5 || t > 60) return; const ex = s.x + s.dx * t, ey = s.y + s.dy * t, ez = s.z + s.dz * t; if (Math.hypot(ex - P.x, ey - P.y - 1.4, ez - P.z) < 2.6 && pastT < g.time) { pastT = g.time + 0.22; A.play('whizz', { x: ex, y: ey, z: ez, vol: 0.9 }); } }; let hooked = false, pastT = 0;
  g.sound = (step) => {
    dt = Math.max(0.001, step); if (A.paused) A.pause(false); /* this only runs while the game does */ if (!hooked && g.arms) { hooked = true; g.arms.hooks.shot.push(past); } const c = g.camera.matrixWorld.elements, P = g.player; A.setListener(c[12], c[13], c[14], g.cam.yaw);
    if (me && P.car) { const b = P.car, gas = g.input.gas; E.x = P.x; E.y = P.y + 0.6; E.z = P.z; E.speed = Math.abs(P.speed); E.rpm = rev(meKind, P.speed, gas, b); E.load = b.shT ? gas * 0.15 : gas; E.inside = !OPEN.includes(meKind); if (b.boost > 0.05) E.rpm = Math.min(1.1, E.rpm + b.boost * 0.22); /* the motor whines */ me.set(E); A.skid('me', b.air ? 0 : cl((b.slip - 1.6) / 5, 0, 1), P.x, P.y, P.z); if (meKind === 'bus' || meKind === 'truck') { if (E.speed > 3) b.airT = true; else if (E.speed < 0.4 && b.airT) { b.airT = false; g.sfx('airbrake', P, 0.7); } } } else A.skid('me', 0, 0, 0, 0);
    // engines of the nearest moving vehicles
    const N = (g._near ??= []); N.length = 0; sights(); for (const b of g.cars.list) { if (b.fl || b.sndF) thrown(b); if (b === P.car || b.asleep || b.hp <= 0) continue; const d = Math.abs(b.x - c[12]) + Math.abs(b.z - c[14]); if (d < 70) { b.sd = d; N.push(b); } } N.sort((a, b) => a.sd - b.sd); const max = g.Q.low ? 3 : 5; for (let i = 0; i < N.length && i < max; i++) { const b = N[i]; let e = pool.get(b); if (!e) { pool.set(b, e = A.engine(b.s[6])); b.sndV = undefined; } e.mark = g.time; other(b, e); } for (const [b, e] of pool) if (e.mark !== g.time) { e.stop(); pool.delete(b); }
    if ((folk -= dt) < 0) { folk = 0.1; people(); } if ((amb -= dt) < 0) { amb = 0.5; place(); } g.voice.step(dt); A.update(dt);
  };
}
