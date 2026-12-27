// What people notice and how it shows: shots, a gun in the hand, a fight, a fall, vehicles that come too close, horns and sirens. All of it with the body, nobody says more than before. Mixed into Peds.
// p.skT: he has heard a shot and reacts then (sound and shock take a moment, so a street never jumps as one). p.sx p.sz: where. p.scT: until then he is scared and keeps away from p.fx p.fz.
import { isRoad } from './life_walk.js';
const R = Math.random, wrap = (a) => a - Math.PI * 2 * Math.round(a / (Math.PI * 2)), cl = (x, a, b) => (x < a ? a : x > b ? b : x), P0 = { x: 0, z: 0 }, TURN = [0, 0.45, -0.45, 0.95, -0.95, 1.5, -1.5, 2.1, -2.1];
/** By kind of person: courage, curiosity, temper, how fast he runs. What is not listed is 1. */
const NATURE = { man_tee: [1.2, 1.35, 1, 1.06], man_panjabi: [0.9, 0.8, 1.1, 0.95], labourer: [1.45, 1, 1.15, 1.04], puller: [1.35, 0.9, 1.25, 1.05], office: [0.7, 1.15, 0.8, 1], old_man: [0.9, 0.6, 1.8, 0.62], tea_seller: [1.1, 0.9, 1.3, 0.95], woman_sari: [1, 0.9, 1, 0.86], woman_burqa: [1, 0.9, 1, 0.9] }, ANY = [1, 1, 1, 1];
// How people take what happens near them: run, film it, shout, stop and look, cheer, laugh. Each is weighed with his nature; what is left over walks on.
const MOODS = ['flee', 'film', 'angry', 'watch', 'cheer', 'laugh'], TRAIT = [0, 1, 2, 1, 1, 1], REACT = { crash: [0.16, 0.24, 0.18, 0.24, 0.02, 0.04], fight: [0.24, 0.24, 0.08, 0.28, 0.06, 0.04], hit: [0.28, 0.20, 0.32, 0.14, 0, 0], stunt: [0.05, 0.24, 0.06, 0.20, 0.34, 0.06], cops: [0.10, 0.42, 0.04, 0.34, 0.04, 0], fall: [0, 0.16, 0.03, 0.12, 0.02, 0.55], bumpy: [0.02, 0.10, 0.12, 0.16, 0, 0.42], lies: [0.04, 0.20, 0.04, 0.44, 0, 0] };
const LAUGH = ['laugh', 'laughpt', 'belly'];
export const SENSE = {
  nature(p) { return NATURE[p.model] || ANY; },
  /** Belongs to a job, a game, the police or a fight of his own: nothing in here touches him. */
  bound(p) { return p.keep || p.cop || p.en || p.thief || p.dead || p.gone || p.st === 'act' || p.st === 'enemy'; },
  /** Turns the way a man turns: at a limited rate. True while there is far to go (then he takes steps). */
  face(c, yaw, dt, k = 5) { const a = wrap(yaw - c.yaw), m = cl(a * k, -3.6, 3.6) * dt; c.yaw += Math.abs(m) > Math.abs(a) ? a : m; return Math.abs(a) > 0.7; },
  // ---------------------------------------------------------------- running away
  /** Everyone near x, z gets scared. A large radius is a shot or an explosion. */
  scare(x, z, r, hard = 1) {
    if (r > 30) return this.shock(x, z, r);
    for (const p of this.list) { if (p.st === 'down' || p.fg || this.bound(p) || p.job === 'hide' || p.st === 'cower') continue; const d = Math.hypot(p.c.x - x, p.c.z - z); if (d < r && R() < hard) { if (p.sells) this.cower(p, x, z, 2 + R() * 2); else if (d < 4 && R() < 0.12) this.back(p, x, z, null, 2.5, 9); else this.bolt(p, x, z, 4 + R() * 5); } }
  },
  shock(x, z, r) {
    this.hotT = this.t + 20; const q = this.g.player, mine = this.g.arms?.gun && (q.x - x) ** 2 + (q.z - z) ** 2 < 9; /* who fights with his fists only stops for the player's own gun */ for (const p of this.list) {
      if (this.bound(p) || p.st === 'down' || p.st === 'up') continue; const d = Math.hypot(p.c.x - x, p.c.z - z); if (d > r * 1.9) continue;
      if (p.st === 'flee' || p.st === 'cower' || p.job === 'hide') { if (d < r) { p.fx = x; p.fz = z; p.t = Math.max(p.t, 2.5 + p.nt * 2.5); p.scT = this.t + 20; } continue; }
      if (p.fg) { if (mine && p.nt < 0.7) this.g.brawl.end(p, true); continue; } if (!p.skT) { p.skT = this.t + 0.06 + d / 340 + p.nt * (d < 12 ? 0.22 : 0.55); p.sx = x; p.sz = z; p.told2 = false; } }
  },
  /** The shock has reached him: down on his heels, behind a car, away, or a look from afar. */
  startle(p, c) {
    p.skT = 0; if (this.bound(p) || p.fg || p.st === 'down' || p.st === 'up' || p.st === 'flee' || p.st === 'hands' || p.st === 'cower') return; const x = p.sx, z = p.sz, d = Math.hypot(c.x - x, c.z - z), q = (p.nt * 3.7 + 0.11) % 1; p.scT = this.t + 20; p.dayT = this.t + 18; p.fx = x; p.fz = z;
    if (p.told2) { p.told2 = false; if (!p.sells) this.bolt(p, x, z, 3 + R() * 2); return; }
    if (p.sells) { if (d < 45) this.cower(p, x, z, 4 + R() * 5); return; }
    if (d > 42) { if (q < 0.6) { this.stare(p, x, z, 'watch', 1.6 + R() * 1.8, null, 60); p.scT = this.t + 20; } else this.hurry(p); return; }
    if (d < 17 && !p.road && q < (p.model === 'old_man' ? 0.62 : 0.36)) return this.cower(p, x, z, 2.2 + R() * 2.6);
    if (d > 5 && q > 0.74 && this.hide(p, x, z)) return; this.bolt(p, x, z, 5 + R() * 5);
  },
  bolt(p, x, z, t) { if (p.job) this.quit(p); p.st = 'flee'; p.t = t; p.fx = x; p.fz = z; p.src = null; p.v = Math.min(p.v, 1); p.c.clip = 'flee'; p.c.rate = 1; if (t > 2.4) p.scT = Math.max(p.scT || 0, this.t + t + 8); },
  /** Down on his heels, arms over the head. */
  cower(p, x, z, t) { if (p.job) this.quit(p); p.st = 'cower'; p.t = t; p.fx = x; p.fz = z; p.v = 0; p.src = null; p.c.clip = this.clips.cower ? 'cower' : 'duck'; p.c.speed = p.c.rate = 1; },
  cowerStep(p, c) { if (p.t > 0) return; if (p.sells) { p.st = 'idle'; p.t = 1e6; c.clip = 'idle'; return; } this.bolt(p, p.fx, p.fz, 4 + R() * 4); },
  /** On along the street, quickly and away from it. */
  hurry(p) { if (p.job) this.quit(p); p.src = null; this.resume(p); },
  /** The way out: roughly away from the danger, but where there is room to run, so nobody runs into a wall and stops there. */
  wayFrom(p, c) {
    const ax = c.x - p.fx, az = c.z - p.fz, base = Math.atan2(-ax, -az), old = p.hX === p.fx && p.hZ === p.fz; p.hX = p.fx; p.hZ = p.fz; if (p.t < 1.7) { p.fh = base; return; } const W = this.world; let best = -9, h = base;
    for (let i = 0; i < 9; i++) { const a = base + TURN[i], ux = -Math.sin(a), uz = -Math.cos(a), l = W.ray(c.x, c.z, ux, uz, 13, c.y + 0.8); let s = l / 13 * 1.6 + Math.cos(TURN[i]) * 0.9; if (old) s -= Math.abs(wrap(a - p.fh)) * 0.16; if (isRoad(W.kind(c.x + ux * 4, c.z + uz * 4))) s -= 0.45; if (s > best) { best = s; h = a; } } p.fh = h;
  },
  fleeStep(p, c, dt) {
    if (p.hX !== p.fx || p.hZ !== p.fz || (p.t > 1.7 && (this.k + p.n) % 32 === 0)) this.wayFrom(p, c); const v = this.fv * p.pace * this.nature(p)[3] * (p.limp > this.t ? 0.5 : 1), want = p.fh + (p.t > 1.7 ? Math.sin(this.t * 1.3 + p.n) * 0.16 : 0); p.v += (v * Math.max(0.4, p.slow) - p.v) * Math.min(1, dt * 5); if ((this.k + p.n) % 5 === 0) this.steer(p, want, v); if ((this.k + p.n) % 5 === 1 && c.y < 0.4 && this.g.swim?.wet(c.x - Math.sin(want) * 1.8, c.z - Math.cos(want) * 1.8)) { p.fh += p.n & 1 ? 0.7 : -0.7; p.v *= 0.7; } /* along the bank, not into the water */ p.av += cl(p.at - p.av, -dt * 9, dt * 9);
    const go = want + p.av; c.yaw += cl(wrap(go - c.yaw) * 8, -9, 9) * dt; c.x -= Math.sin(go) * p.v * dt; c.z -= Math.cos(go) * p.v * dt; P0.x = c.x; P0.z = c.z; this.world.push(P0, 0.3, c.y); c.x = P0.x; c.z = P0.z; if (c.clip === 'flee' && p.scT > this.t && p.nt * 11 % 1 < 0.4 && this.clips.panic) c.clip = 'panic'; if (p.t < 0 && !(p.missed && this.close(p))) this.resume(p);
  },
  // ---------------------------------------------------------------- a gun in the hand
  /** A few people a step look round. Whoever has the gun before his eyes knows it, nobody else. */
  aware() {
    const g = this.g, A = g.arms, q = g.player, L = this.list, n = L.length; if (!A || q.dead || !n) return; const up = A.gun && (A.aiming || A.raise > 0.4), k = q.st === 'foot' ? (up ? 22 : A.gun ? 12 : A.cur === 'knife' ? 7 : 0) : q.st === 'drive' && up ? 20 : 0; if (!k) return;
    for (let j = g.Q.low ? 2 : 3; j--;) {
      const p = L[this.ai = ((this.ai || 0) + 1) % n], c = p.c; if ((p.gnT || 0) > this.t || this.bound(p) || p.fg || (p.st !== 'walk' && p.st !== 'idle' && p.st !== 'gawk' && p.st !== 'spar') || p.job === 'talk' || p.job === 'follow' || p.job === 'hide' || p.job === 'out' || p.job === 'door') continue;
      const dx = q.x - c.x, dz = q.z - c.z, d = Math.hypot(dx, dz) || 1; if (d > k || Math.abs(q.y - c.y) > 3 || this.world.ray(c.x, c.z, dx / d, dz / d, d, c.y + 1.4) < d - 0.2) continue;
      if (d > 2.2 && Math.abs(wrap(Math.atan2(-dx, -dz) - c.yaw)) > 1.45) { if (this.panT > this.t && d < 15 && p.st !== 'spar' && p.nt > 0.15) { this.stare(p, q.x, q.z, 'watch', 1, q, 60); p.dl = 0.2 + p.nt * 0.4; p.gnT = this.t + 0.7; } continue; } /* behind his back; but where others run he turns round */ this.sawGun(p, c, d, up); }
  },
  sawGun(p, c, d, up) {
    const q = this.g.player, N = this.nature(p), u = (p.nt * 5.7 + 0.3) % 1 * N[0]; p.gnT = this.t + 7 + R() * 5; this.panT = this.t + 3; if (p.sells) { if (up || d < 5) this.cower(p, q.x, q.z, 3 + R() * 3); return; } p.scT = this.t + 16; p.dayT = this.t + 16; p.fx = q.x; p.fz = q.z;
    if (up) { if (d < 6 && u < 0.2 && !p.road) this.cower(p, q.x, q.z, 2.5 + R() * 2); else if (d < 11 && u > 0.55) this.back(p, q.x, q.z, q, 2.5 + R() * 2, 15); else this.bolt(p, q.x, q.z, 4 + R() * 4); }
    else if (d < 6.5) { if (u > 0.45) this.back(p, q.x, q.z, q, 2 + R() * 2, 10); else this.bolt(p, q.x, q.z, 3 + R() * 2); } else if (u < 0.65) this.hurry(p); else { this.stare(p, q.x, q.z, 'watch', 1.5 + R() * 1.5, q, 60); p.scT = this.t + 16; }
    for (const o of this.list) if (o !== p && !o.skT && (o.gnT || 0) < this.t && (o.st === 'walk' || o.st === 'idle') && !o.sells && !this.bound(o) && (o.c.x - c.x) ** 2 + (o.c.z - c.z) ** 2 < 12) { o.skT = this.t + 0.5 + R() * 0.5; o.sx = q.x; o.sz = q.z; o.told2 = true; o.gnT = this.t + 8; break; } /* the one next to him is pulled along */
  },
  /** Hands half up, backwards, eyes on the danger; then he turns and runs. */
  back(p, x, z, src, t, far) { this.stare(p, x, z, 'back', t, src, far); p.dl = 0.1; p.gc = 'handsup'; },
  // ---------------------------------------------------------------- vehicles that come too close
  /** The player's vehicle, or one that has got loose, comes at him: out of the way in good time, with a leap when it is late, and a start when it goes by close. */
  carComes(p, c, cars, mine) {
    for (const b of cars) {
      if (b !== mine && !(b.loose > 0)) continue; const v = Math.hypot(b.vx, b.vz); if (v < 3.2) continue; const ex = c.x - b.x, ez = c.z - b.z, f = (ex * b.vx + ez * b.vz) / v; if (f < 0 || f > 4 + v * 0.7) continue; const q = (ex * b.vz - ez * b.vx) / v, off = Math.abs(q), s = Math.sign(q) || 1; if (off > b.r + 2.3) continue;
      if (off < b.r + 0.7) { if (p.st === 'flee' && p.missed === b) return; if (p.fg) this.g.brawl.end(p, true); p.missed = b; if (f / v < 0.6 && !p.keep && p.nt > 0.35) { p.st = 'shove'; p.t = 0.6; p.sb = undefined; p.kx = b.vz / v * s * 7; p.kz = -b.vx / v * s * 7; c.clip = 'jump'; c.phase = 0; c.rate = 1; return; } p.st = 'flee'; p.t = 1.6; p.fx = c.x - b.vz / v * s * 3 - b.vx / v; p.fz = c.z + b.vx / v * s * 3 - b.vz / v; c.clip = 'flee'; return; }
      if (v > 7 && f < v * 0.45 && !p.keep && !p.sells && !p.fg && (p.st === 'walk' || p.st === 'idle' || p.st === 'gawk') && (p.shT || 0) < this.t) { p.shT = this.t + 5; this.recoil(p, c, b.vz / v * s, -b.vx / v * s); return; } }
  },
  /** One step back with the hands up, away along ux uz, looking at what gave him the start. */
  recoil(p, c, ux, uz) { p.st = 'shove'; p.t = 0.6; p.kx = p.kz = 0; p.sb = Math.atan2(ux, uz); c.phase = 0; c.rate = 1; c.clip = 'stepback'; },
  // ---------------------------------------------------------------- anger
  /** The player ran into him and he stands again: the first time a gesture, then he pushes back, then he fights. How readily depends on the man. */
  huff(p, c) {
    const P = this.g.player, n = p.bumpN || 0, w = this.g.brawl?.info(p), u = (p.nt * 7.13 + 0.37) % 1, bold = w && u < w[0]; if (!n || this.bound(p) || p.sells || P.st !== 'foot' || P.dead || (this.g.arms?.gun && this.g.arms.raise > 0.4) || (P.x - c.x) ** 2 + (P.z - c.z) ** 2 > 36) return false;
    if (n > 2 && bold) { this.g.brawl.start(p, true); return true; } if (n > 1 && bold && this.clips.push) { this.stare(p, P.x, P.z, 'push', 2.6, P, 1); p.dl = 0.15; p.js = 0; return true; } if (bold || u > 0.8 || n > 1) { this.stare(p, P.x, P.z, 'angry', 1.5 + R(), P, 1.5); p.dl = 0.1; return true; } return false;
  },
  pushStep(p, c, dt, dx, dz, d) {
    const g = this.g, P = g.player; if (p.js > 0) { const a = p.js; p.js += dt; if (a < 0.24 && p.js >= 0.24 && d < 1.35 && P.st === 'foot' && !P.dead) { P.vx += dx / d * 3.4; P.vz += dz / d * 3.4; P.hero.play('hit', { layer: 'upper', fade: 0.06, speed: 1.3 }); g.cam.bump(0.14); g.sfx?.('thud', P, 0.3); } if (p.js > 0.8) { p.how = 'angry'; p.gc = 'angry'; p.t = 1.4; p.far = 1.8; } return; }
    if (d < 1.12) { p.js = 0.001; c.clip = 'push'; c.phase = 0; c.speed = c.rate = 1; return; } if (d > 6 || P.st !== 'foot') { p.t = -1; return; } this.goBy(p, c, dx / d, dz / d, 2, dt); c.clip = this.gait(p); c.speed = 2; c.rate = 1;
  },
  /** One step along ux uz, never into a wall or a vehicle. Returns the metres made. */
  goBy(p, c, ux, uz, v, dt) { const x = c.x, z = c.z; P0.x = x + ux * v * dt; P0.z = z + uz * v * dt; this.world.push(P0, 0.3, c.y, 1.4); if (this.world.kind(P0.x, P0.z) !== 15 && !this.B.carAt(P0.x, P0.z, c.y, 0.5)) { c.x = P0.x; c.z = P0.z; } return Math.hypot(c.x - x, c.z - z); },
  // ---------------------------------------------------------------- looking on, laughing
  /** Something happens at x, z: everybody within r makes up his own mind. src: whom they look at (moves), otherwise the place itself. */
  react(x, z, r, kind, src) {
    const T = REACT[kind] || REACT.crash, C = this.clips; let films = 0; for (const p of this.list) if (p.st === 'gawk' && p.how === 'film') films++;
    for (const p of this.list) {
      if (this.bound(p) || p.sells || (p.st !== 'walk' && p.st !== 'idle') || p.job === 'talk' || p.job === 'follow' || p.job === 'help' || p.job === 'hide' || p.job === 'door' || p.job === 'out' || p.cr === 2) continue; const c = p.c, d = Math.hypot(c.x - x, c.z - z); if (d > r || Math.abs(c.y) > 5 || (p.rcT || 0) > this.t || p.skT) continue;
      const N = this.nature(p); let q = (p.nt + this.nid * 0.137 + (kind.length * 0.31)) % 1, how = ''; for (let i = 0; i < 6 && !how; i++) if ((q -= T[i] * (i ? N[TRAIT[i]] : 1 / N[0])) < 0) how = MOODS[i]; if (!how || (d > r * 0.6 && R() < 0.4)) continue; if (how === 'film' && (p.model === 'old_man' || p.model === 'woman_sari' || films > (this.g.Q.low ? 3 : 6))) how = p.model === 'old_man' ? 'angry' : 'watch'; if (how === 'film') films++; p.rcT = this.t + 5 + R() * 6;
      if (how === 'flee') { this.bolt(p, x, z, 3 + R() * 4); continue; } p.st = 'gawk'; p.how = how; p.kd = kind; p.src = src || null; p.gx = x; p.gz = z; p.dl = 0.12 + R() * 0.7; p.t = p.dl + (how === 'angry' ? 2 + R() * 2 : 3.5 + R() * 4.5); p.far = how === 'film' ? 4 + p.nt * 3 : how === 'angry' ? 2.4 + p.nt * 2 : 5 + p.nt * 4; if (kind === 'fight') p.far = 3.4 + p.nt * 2.6; else if (how === 'laugh') p.far = Math.max(2.5, Math.min(d, 7)); else if (kind === 'cops') p.far = 50; /* a hunted man gets room: nobody steps into his way */ c.speed = c.rate = 1;
      p.gc = how === 'film' ? (C.film2 && p.nt * 23 % 1 < 0.4 ? 'film2' : 'film') : how === 'angry' ? 'angry' : how === 'laugh' ? this.laughs(p) : how === 'cheer' ? (p.nt < 0.6 ? 'clap' : 'cheer') : p.nt < 0.3 ? 'point' : 'watch'; }
    const s = this.g.jobs?.tea?.near, m = s?.mama; if (m && kind !== 'stunt' && Math.hypot(s.x - x, s.z - z) < 7) { m.clip = kind === 'fight' ? 'handsup' : kind === 'fall' ? 'laugh' : 'angry'; this.g.after(3, () => { if (s.mama === m && m.clip !== 'vend') m.clip = 'idle2'; }); }
  },
  laughs(p) { const k = LAUGH[(p.nt * 37 | 0) % 3]; return this.clips[k] ? k : 'laugh'; },
  /** The player has made a fool of himself: he fell, or bumped into something at walking pace. */
  slips() {
    const g = this.g, q = g.player, S = (this.sl ??= { st: '', v: 0, due: 0, next: 0, k: '', dead: false, air: 0 }), v = q.st === 'drive' ? Math.abs(q.speed || 0) : 0, air = q.air ? q.airT || 0 : 0; if (q.dead && !S.dead && g.brawl?.foes.length && !(g.arms?.hot > 0)) { S.due = this.t + 0.2; S.k = 'fall'; } /* beaten in a fist fight */ if (!q.dead && this.t > S.next && !(g.arms?.hot > 0) && !g.police?.stars) { if (q.st === 'down' && S.st === 'foot') { S.due = this.t + 0.8; S.k = 'fall'; S.next = this.t + 5; } else if (!air && S.air > 0.95 && q.st === 'foot') { S.due = this.t + 0.4; S.k = 'fall'; S.next = this.t + 12; } else if (S.st === 'drive' && q.st === 'drive' && S.v - v > 2.2 && S.v < 13) { S.due = this.t + 0.4; S.k = 'bumpy'; S.next = this.t + 9; } } S.st = q.st; S.v = v; S.air = air; S.dead = q.dead; if (S.due && this.t > S.due) { S.due = 0; this.react(q.x, q.z, 20, S.k, q); }
  },
  /** Standing and staring: turns to it, keeps the distance he likes (backwards, not turned away), then goes on. */
  gawk(p, c, dt) {
    if (this.gkK !== this.k) { this.gkK = this.k; this.gkN = 0; } const go = p.road && !p.keep && (p.kd !== 'fight' || ++this.gkN > 2); if (go && p.t > 2.2) p.t = 2.2; /* a short look in the lane, then on; at a quarrel two may stay */
    const x = p.src ? p.src.x : p.gx, z = p.src ? p.src.z : p.gz, dx = x - c.x, dz = z - c.z, d = Math.hypot(dx, dz) || 1, big = this.face(c, Math.atan2(-dx, -dz), dt), walk = p.woman ? 'walkF' : 'walk'; if ((p.dl -= dt) > 0) { c.clip = big ? walk : 'idle'; c.speed = big ? 0.6 : 1; return; } if (p.how === 'push' && p.t > 0) return this.pushStep(p, c, dt, dx, dz, d);
    if (!go && p.kd === 'fight' && p.t < 0.8 && d < 13 && (this.g.brawl.foes.length || this.sc)) p.t = 0.8 + p.nt * 1.6; const off = d - p.far, m = p.how === 'back' ? (off < 0 ? -1.15 : 0) : p.t > 1.2 && off > 1.5 && d < 22 ? 1.35 : p.far > 40 ? (d < 5 ? -1.3 : 0) : off < -1.2 ? -0.9 : 0;
    if (m) { const l = this.goBy(p, c, dx / d, dz / d, m, dt), on = l > dt * 0.4; if (p.how === 'back') { if (!on && p.t > 0.5) p.t = 0.5; c.clip = on && this.clips.backoff ? 'backoff' : p.gc; } else c.clip = on ? walk : p.gc; c.speed = on ? Math.abs(m) : 1; c.rate = on && m < 0 ? -1 : 1; }
    else { c.rate = 1; if (big && p.gc !== 'film' && p.gc !== 'film2') { c.clip = walk; c.speed = 0.6; } else { if (c.clip !== p.gc && !(c.done && p.gc === 'point')) { c.clip = p.gc; c.phase = p.nt; } c.speed = 1; } }
    if (p.t < 0) { c.rate = 1; const s = p.src; p.src = null; p.kd = ''; if (p.how === 'back') this.bolt(p, s ? s.x : p.gx, s ? s.z : p.gz, 3 + R() * 3); else this.resume(p); }
  },
  /** Heads turn: after a horn or a siren, else after the player, when he comes close, runs, or drives past fast. */
  heads(p, c, d2, dt, v) {
    if (p.stand) return; let w = 0; const E = this.ear, st = p.st; if (st !== 'flee' && st !== 'down' && st !== 'cower' && st !== 'up') { let x = 0, z = 0, on = false; if (E && E.t > this.t && p.nt > 0.15) { const s = E.src || E, l = (s.x - c.x) ** 2 + (s.z - c.z) ** 2; if (l < E.r * E.r && l > 2) { x = s.x; z = s.z; on = true; } } if (!on && p.nt > 0.28 && d2 < (v > 3 ? 90 : 26)) { const P = this.g.player; x = P.x; z = P.z; on = true; } if (on) { const a = wrap(Math.atan2(-(x - c.x), -(z - c.z)) - c.yaw); if (Math.abs(a) < 1.9) w = cl(a, -1.05, 1.05); } }
    p.lk += (w - p.lk) * Math.min(1, dt * (3 + p.nt * 4)); c.look = Math.abs(p.lk) < 0.02 ? 0 : p.lk;
  },
  /** Something is loud there: heads turn for t seconds. src: a thing that moves. */
  listen(x, z, r, t, src) { const E = (this.ear ??= { x: 0, z: 0, r: 0, t: 0, src: null }); E.x = x; E.z = z; E.r = r; E.t = this.t + t; E.src = src || null; },
  // ---------------------------------------------------------------- two strangers fall out with each other
  /** Now and then, not far from the player: they argue, push, sometimes fists fly; a ring forms and breaks up. */
  quarrel(P) {
    const g = this.g; if (this.sc || this.t < (this.scN ??= this.t + 60 + R() * 60) || g.police?.stars || g.brawl?.foes.length || this.hotT > this.t || g.jobs?.cur || g.arms?.enemies.length || this.wet) return; const ok = (p) => this.calm(p) && !p.job && !p.woman && p.model !== 'old_man' && !p.road && p.st === 'walk' && !p.mem; let a = null, b = null, m = 100;
    for (const p of this.list) { if (!ok(p)) continue; const d = Math.hypot(p.c.x - P.x, p.c.z - P.z); if (d > 9 && d < 28 && !this.unseen(p.c.x, p.c.z)) { a = p; break; } } if (!a) { this.scN = this.t + 5; return; } for (const p of this.list) { if (p === a || !ok(p)) continue; const d = (p.c.x - a.c.x) ** 2 + (p.c.z - a.c.z) ** 2; if (d < m) { m = d; b = p; } } if (!b) { this.scN = this.t + 5; return; } this.spar(a, b);
  },
  spar(a, b) { a.st = b.st = 'spar'; a.t = b.t = 60; a.v = b.v = 0; this.sc = { a, b, ph: 'go', t: 6, n: 0, k: 0, rT: 0, slide: 0, sx: 0, sz: 0, hit: null, who: a, last: false, fists: R() < 0.6 }; },
  sparEnd() { const S = this.sc; this.sc = null; this.scN = this.t + 130 + R() * 150; for (const p of [S.a, S.b]) if (!p.gone && p.st === 'spar') { p.st = 'idle'; p.t = 0.3 + R(); p.c.clip = 'idle'; p.c.speed = p.c.rate = 1; } },
  /** Once a step for both. */
  sparStep(dt) {
    const S = this.sc, { a, b } = S, g = this.g; if (a.gone || b.gone || a.st !== 'spar' || b.st !== 'spar') return this.sparEnd(); const ca = a.c, cb = b.c, dx = cb.x - ca.x, dz = cb.z - ca.z, d = Math.hypot(dx, dz) || 1, ux = dx / d, uz = dz / d; S.t -= dt; this.face(ca, Math.atan2(-dx, -dz), dt, 7); this.face(cb, Math.atan2(dx, dz), dt, 7); const set = (p, k) => { p.c.clip = k; p.c.phase = 0; p.c.speed = p.c.rate = 1; };
    if (S.ph === 'go') { if (d > 1.05) { const v = 1.5; this.goBy(a, ca, ux, uz, v, dt); this.goBy(b, cb, -ux, -uz, v, dt); ca.clip = this.gait(a); cb.clip = this.gait(b); ca.speed = cb.speed = v; if (S.t < 0) this.sparEnd(); return; } S.ph = 'talk'; S.t = 3; set(a, 'angry'); set(b, 'watch'); return; }
    if (d > 2.6) return this.sparEnd(); if ((S.rT -= dt) < 0) { S.rT = 2.4; this.react((ca.x + cb.x) / 2, (ca.z + cb.z) / 2, 13, 'fight'); } if (S.slide > 0) { S.slide -= dt; this.goBy(S.hit, S.hit.c, S.sx, S.sz, 2.3, dt); } else if (d > 1.0 && S.ph !== 'talk') { this.goBy(S.who, S.who.c, S.who === a ? ux : -ux, S.who === a ? uz : -uz, 1.5, dt); } /* he comes after him */
    if (S.ph === 'blow' && S.k > 0 && (S.k -= dt) <= 0) {
      const w = S.who, o = w === a ? b : a, s = w === a ? 1 : -1; S.hit = o; S.slide = 0.28; S.sx = ux * s; S.sz = uz * s; g.sfx?.(S.n > 3 ? 'punch' : 'thud', o.c, 0.45); if (!S.last) { set(o, 'hit'); return; }
      this.mute = true; this.hit(o, ux * s * 2.4, uz * s * 2.4, 0); this.mute = false; o.mem = 0; this.sparEnd(); this.stare(w, o.c.x, o.c.z, 'angry', 2, null, 60); w.fx = o.c.x; w.fz = o.c.z; w.scT = this.t + 12; return; }
    if (S.t > 0) return; if (S.ph === 'talk') { if (S.n++ < 1) { set(a, 'angry'); set(b, 'angry'); S.t = 2; return; } S.ph = 'blow'; S.n = 1; } else { set(a, S.n > 2 ? 'guard' : 'angry'); set(b, S.n > 2 ? 'guard' : 'angry'); S.n++; }
    if (S.n > 3 && !S.fists) { const w = R() < 0.5 ? a : b, l = w === a ? b : a; this.sparEnd(); this.stare(w, l.c.x, l.c.z, 'angry', 2.2, l.c, 60); this.bolt(l, w.c.x, w.c.z, 3); return; } S.who = S.who === a ? b : a; const f = S.n > 3; S.last = S.n > 6 + R() * 4; set(S.who, f ? (S.last || S.n & 1 ? 'punchR' : 'punchL') : this.clips.push ? 'push' : 'punchR'); S.k = f ? 0.24 : 0.2; S.t = f ? 0.75 + R() * 0.4 : 1.1;
  },
};
