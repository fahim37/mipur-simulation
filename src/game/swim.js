// Water: the player swims, dives and climbs out by himself; vehicles that get into it sink; people and officers find their way to the bank.
// The surface is flat at WATER and opaque. Whatever of the hero is below it is drawn by his own material as a dark shape in the surface (uSub, people.js), so no ground ever cuts him off.
// For others: g.swim.level, wet(x, z), bank(x, z, far), enter(x, z, vx, vz, yaw), leave(), under, dive. A vehicle with b.boat never sinks.
import * as THREE from 'three'; import { U, GLSL_LIGHT, outGLSL } from '../render/shade.js';
export const WATER = -0.5; const LOW = 0.95 /* the swimming clips have the surface this far above the group's origin */, DEEP = 1.35, AIR = 13, SHORE = -0.45, RINGS = 28, R = Math.random, cl = (v, a, b) => (v < a ? a : v > b ? b : v), wrap = (a) => a - Math.PI * 2 * Math.round(a / (Math.PI * 2)), sm = (a, b, x) => { x = cl((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); }, Q = { x: 0, z: 0 };
export class Swim {
  constructor(g) {
    this.g = g; this.level = WATER; const P = g.player; P.s_swim = (dt, inp, cam) => this.step(dt, inp, cam); this.uSub = P.hero.mat.uniforms.uSub.value; this.uSub.set(WATER, 0, 0, 0); this.br = 1; this.dive = false; this.vy = this.t = this.low = 0;
    // rings on the surface: one small mesh for all of them
    const q = new THREE.InstancedBufferGeometry(); q.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, 0, -1, 1, 0, -1, 1, 0, 1, -1, 0, 1]), 3)); q.setIndex([0, 2, 1, 0, 3, 2]); this.ra = new THREE.InstancedBufferAttribute(new Float32Array(RINGS * 4), 4).setUsage(THREE.DynamicDrawUsage); q.setAttribute('iR', this.ra); q.instanceCount = 0;
    const m = new THREE.ShaderMaterial({ name: 'ripples', glslVersion: THREE.GLSL3, toneMapped: false, transparent: true, depthWrite: false, uniforms: {}, vertexShader: `in vec4 iR; out vec2 v; out float a; out vec3 w; void main() { v = position.xz; a = iR.w; w = vec3( iR.x + position.x * iR.z, ${WATER + 0.012}, iR.y + position.z * iR.z ); gl_Position = projectionMatrix * viewMatrix * vec4( w, 1.0 ); }`,
      fragmentShader: `precision highp float; precision highp int; layout( location = 0 ) out vec4 o;\n${GLSL_LIGHT()}\n${outGLSL()}\nin vec2 v; in float a; in vec3 w; void main() { float r = length( v ); if ( r > 1.0 ) discard; float n = 0.75 + 0.25 * sin( atan( v.y, v.x ) * 5.0 + w.x * 2.0 + w.z ), b = smoothstep( 0.62, 0.86, r ) * smoothstep( 1.0, 0.88, r ) + 0.35 * smoothstep( 0.30, 0.46, r ) * smoothstep( 0.62, 0.50, r ); o = vec4( OUT( haze( vec3( 0.42, 0.50, 0.48 ) * ( uAmbSky + uSunCol * 0.18 + localLight( w, vec3( 0., 1., 0. ) ) ), w ) ), a * b * n ); }` });
    for (const k in U) m.uniforms[k] = U[k]; this.rm = new THREE.Mesh(q, m); this.rm.frustumCulled = false; this.rm.renderOrder = 9; this.rm.visible = false; g.scene.add(this.rm); this.rings = []; this.rt = 0;
  }
  // ---------------------------------------------------------------- what is where
  /** Open water here (no jetty, step or low bridge at this height)? */
  wet(x, z) { const W = this.g.world; return W.kind(x, z) === 6 && W.height(x, z, 0.6, 0.5) < SHORE; }
  /** Kind 0 is bare ground as well as a square that is not there yet. */
  there(x, z) { const W = this.g.world; return !!W.city?.ch.get(W.map.idx(Math.floor(x / 256), Math.floor(z / 256)))?.grid; }
  /** Room to stand on dry ground that can be climbed from the water. */
  dry(x, z) { const W = this.g.world, k = W.kind(x, z); if (k === 15 || k === 255 || !k && !this.there(x, z)) return false; const h = W.height(x, z, 0.7, 0.5); if (h < SHORE || h > 1.2) return false; Q.x = x; Q.z = z; W.push(Q, 0.3, h + 0.3, 1.4); return Math.abs(Q.x - x) + Math.abs(Q.z - z) < 0.08 && !this.g.bodies.carAt(x, z, h, 0.34) && W.ceiling(x, z, h + 0.2) > h + 1.7; }
  /** Nearest place on the bank, or null. */
  bank(x, z, far = 40) { for (let r = 0.6; r < far; r += r < 8 ? 0.6 : 1.5) { const n = Math.min(36, 8 + r * 3 | 0); for (let i = 0; i < n; i++) { const a = i / n * 6.2832 + r, u = x + Math.sin(a) * r, v = z + Math.cos(a) * r; if (this.dry(u, v)) return { x: u, z: v, d: r }; } } return null; }
  /** Where a game saved in the water goes on. */
  home(P) { if (P.st !== 'swim') return null; const b = this.bank(P.x, P.z, 160); if (!b) return null; for (const k of [1.2, 0.6]) { const x = b.x + (b.x - P.x) / b.d * k, z = b.z + (b.z - P.z) / b.d * k; if (this.dry(x, z)) { b.x = x; b.z = z; break; } } return { x: b.x, z: b.z, yaw: Math.atan2(P.x - b.x, P.z - b.z) }; }
  get under() { return this.g.player.st === 'swim' && this.g.player.y < WATER - LOW - 0.5; }
  // ---------------------------------------------------------------- the player
  /** Into the water from anywhere else (out of a boat). */
  enter(x, z, vx = 0, vz = 0, yaw) { const P = this.g.player; P.x = x; P.z = z; P.y = WATER - LOW + 0.3; P.vx = vx; P.vz = vz; if (yaw !== undefined) P.yaw = yaw; if (P.st === 'swim') return; P.st = 'foot'; this.start(-2); }
  /** Out of it into something else; the caller sets the new state. */
  leave() { if (this.g.player.st !== 'swim') return; this.cl = null; this.dryoff(); this.g.player.hero.play(null, { fade: 0.2 }); }
  start(vy = 0) {
    const g = this.g, P = g.player; if (P.st === 'swim') return; P.outNow?.(); P.st = 'swim'; P.car = null; P.out = P.hold = P.grab = null; P.air = P.gu = P.roofed = false; P.over = P.atk = 0; this.vy = Math.max(vy, -9); this.t = 0; this.br = 1; this.dive = this.held = false; this.push = this.stuck = this.tilt = this.ph = this.bored = 0; this.cl = null; this.clip = ''; P.hero.hold?.(null); P.hero.locomotion(0, 0, 0); P.hero.group.rotation.set(0, P.yaw, 0);
    this.stroke('tread', vy < -3 ? 0.22 : 0.45); const k = cl(-vy / 7, 0.18, 1); g.sfx('splash', P, 0.35 + 0.65 * k); this.splash(P.x, P.z, k);
  }
  stroke(c, fade = 0.35) { if (this.clip === c) return; this.clip = c; this.g.player.hero.play(c, { fade, hold: true }); }
  step(dt, inp, cam) {
    const g = this.g, P = g.player, W = g.world; this.t += dt; if (P.bat) P.bat.visible = false; if (this.cl) return this.climbing(dt);
    const still = P.dead || g.locked, mag = still ? 0 : Math.min(1, Math.hypot(inp.mx, inp.my)), sprint = !still && inp.held('sprint') && mag > 0.5 && P.stam > (P.puffed ? 0.2 : 0.02); P.puffed = !sprint && P.stam < 0.2; P.stam = cl(P.stam + dt * (sprint ? -0.045 : 0.14), 0, 1);
    // down and up: a tap stays under until the next one or until the air is out; held longer, it lasts as long as the button
    if (!still && inp.hit('jump')) { inp.eat('jump'); if (this.dive) this.dive = this.held = false; else if (this.br > 0.12) { this.dive = this.held = true; this.hot = 0; this.vy -= 1.5; g.sfx('swimstroke', P, 1); this.splash(P.x - Math.sin(P.yaw) * 0.4, P.z - Math.cos(P.yaw) * 0.4, 0.3); } }
    if (this.dive) { if (this.held && inp.held('jump')) this.hot += dt; else if (this.held) { this.held = false; if (this.hot > 0.6) this.dive = false; } if (P.dead) this.dive = false; }
    const base = P.dead ? -0.68 : WATER - LOW + Math.sin(this.t * 2.1) * 0.022, deep = P.y < WATER - LOW - 0.4; if (deep && !P.dead) { this.br = Math.max(0, this.br - dt / AIR); if (this.br <= 0) { if (this.held && P.health > 25) { /* he is kept under */ if ((this.hurtT = (this.hurtT || 0) - dt) < 0) { this.hurtT = 0.5; P.hurt(3, 'water'); } } else this.dive = this.held = false; } } else this.br = Math.min(1, this.br + dt / 4);
    const goal = this.dive ? base - DEEP : base, was = P.y; if (P.y > base + 0.55) this.vy -= 14 * dt; else this.vy += ((goal - P.y) * 15 - this.vy * 5.2) * dt; P.y += this.vy * dt; if (was < WATER - LOW - 0.35 && P.y >= WATER - LOW - 0.35 && this.t > 0.8) { this.splash(P.x, P.z, 0.25); g.sfx('swimstroke', P, 1); }
    const a = cam.yaw + Math.atan2(-inp.mx, inp.my), top = mag < 0.05 ? 0 : deep ? (sprint ? 3.1 : 2.3) : sprint ? 3.2 : 1.9 * Math.max(0.55, mag), k = Math.min(1, dt * (top ? 3 : 1.7)); P.vx += (-Math.sin(a) * top - P.vx) * k; P.vz += (-Math.cos(a) * top - P.vz) * k; if (top) P.yaw += cl(wrap(a - P.yaw) * 5, -3.6, 3.6) * dt;
    // the way ahead: walls and the bank stop him, and pushing against them takes him out
    const x0 = P.x, z0 = P.z; Q.x = x0 + P.vx * dt; Q.z = z0 + P.vz * dt; const H = W.push(Q, 0.3, WATER + 0.12, 0.9), nx = Q.x, nz = Q.z; let stop = !!H; if (H) { const vn = P.vx * H.nx + P.vz * H.nz; if (vn < 0) { P.vx -= H.nx * vn; P.vz -= H.nz * vn; } }
    const ln = Math.hypot(P.vx, P.vz) || 1; if (top && !this.wet(nx + P.vx / ln * 0.6, nz + P.vz / ln * 0.6)) stop = true; /* an arm's length from the edge */ else if (stop && !H) stop = false; if (stop && !H && this.wet(nx, nz)) { P.vx *= 0.8; P.vz *= 0.8; } if (this.wet(nx, nz)) { P.x = nx; P.z = nz; } else { stop = true; if (this.wet(nx, z0)) { P.x = nx; P.vz *= 0.5; } else if (this.wet(x0, nz)) { P.z = nz; P.vx *= 0.5; } else { P.vx *= 0.3; P.vz *= 0.3; if (!this.wet(x0, z0) && this.there(x0, z0)) this.lost(); } } const x1 = P.x, z1 = P.z; P.offCars(); if (!this.wet(P.x, P.z)) { P.x = x1; P.z = z1; }
    if (stop && mag > 0.25 && (H || this.there(nx + P.vx / ln * 0.6, nz + P.vz / ln * 0.6) && this.there(nx - Math.sin(a) * 0.6, nz - Math.cos(a) * 0.6))) { /* (a square that is still loading, or the end of the map: he only waits) */ this.push += dt; if (this.push > (deep ? 0.35 : 0.1)) { this.out(a, dt); if (this.cl) return this.pose(dt); } } else { this.push = Math.max(0, this.push - dt * 2); this.stuck = Math.max(0, this.stuck - dt); }
    if (P.st !== 'swim') return; const v = (P.speed = Math.hypot(P.vx, P.vz)); this.look(dt, v, deep, sprint); this.waves(dt, v, deep); this.pose(dt);
  }
  /** Which stroke, how fast, and the tilt while going down or up. */
  look(dt, v, deep) {
    const P = this.g.player, h = P.hero; if (P.dead) { this.stroke('lie', 0.5); this.tilt -= this.tilt * Math.min(1, dt * 4); return; } const fast = this.clip === 'crawl' ? v > 2.0 : v > 2.35, go = this.clip === 'tread' ? v > 0.55 : v > 0.35;
    if (P.y < WATER - LOW + 0.5) this.stroke(deep || this.dive ? 'dive' : fast ? 'crawl' : go ? 'breast' : 'tread', deep ? 0.3 : 0.4); if (h.act) h.act.speed = this.clip === 'crawl' ? cl(v / 3.0, 0.7, 1.15) : this.clip === 'breast' ? cl(v / 1.7, 0.6, 1.15) : this.clip === 'dive' ? cl(0.55 + v * 0.22, 0.55, 1.2) : 1;
    const want = this.clip === 'dive' ? cl(Math.atan2(-this.vy, Math.max(1.1, v)), -0.75, 0.95) : 0; this.tilt += (want - this.tilt) * Math.min(1, dt * 5);
  }
  pose(dt) { const P = this.g.player, h = P.hero, g = h.group, t = this.tilt, b = 0.94 * Math.sin(t); /* tilted about the hips */ g.position.set(P.x + Math.sin(P.yaw) * b, P.y + 0.94 * (1 - Math.cos(t)), P.z + Math.cos(P.yaw) * b); g.rotation.set(-t, P.yaw, 0, 'YXZ'); g.visible = !this.g.cam.hid; h.hold?.(null); h.update(dt); }
  /** Rings, drops and sounds of the strokes. */
  waves(dt, v, deep) {
    const g = this.g, P = g.player, a = P.hero.act, s = Math.sin(P.yaw), c = Math.cos(P.yaw); if (deep) { if (R() < dt * (this.dive ? 5 : 9)) this.bubble(P.x - s * 0.6 + (R() - 0.5) * 0.3, P.z - c * 0.6 + (R() - 0.5) * 0.3); if ((this.bored -= dt) < 0) { this.bored = 1.5 + R(); g.sfx('bubbles', P, 0.5); this.ring(P.x - s * 0.5, P.z - c * 0.5, 0.12, 0.8, 1.3, 0.22); } return; }
    if (!a || P.dead) return; const p = (a.t / a.c.dur) % 1, was = this.ph; this.ph = p; const at = (q) => (was <= p ? was < q && p >= q : was < q || p >= q);
    if (this.clip === 'crawl') { for (let i = 0; i < 2; i++) if (at(i ? 0.5 : 0.98)) { const q = i ? -0.18 : 0.18, x = P.x - s * 1.02 + c * q, z = P.z - c * 1.02 - s * q; this.drops(x, z, 3, 0.9); this.ring(x, z, 0.12, 0.9, 1.1, 0.4); g.sfx('swimstroke', P, 0.85); } if (R() < dt * 16) this.drops(P.x + s * 0.85 + (R() - 0.5) * 0.2, P.z + c * 0.85 + (R() - 0.5) * 0.2, 1, 0.7); }
    else if (this.clip === 'breast') { if (at(0.5)) { this.ring(P.x - s * 0.5, P.z - c * 0.5, 0.3, 1.5, 1.7, 0.36); g.sfx('swimstroke', P, 0.5); } } else if ((this.rt -= dt) < 0) { this.rt = 1.1; this.ring(P.x, P.z, 0.3, 1.2, 1.9, 0.26); } if (v > 0.8 && (this.rt -= dt) < 0) { this.rt = 0.32; this.ring(P.x + s * 0.5, P.z + c * 0.5, 0.25, 0.9 + v * 0.2, 1.6, 0.2); }
  }
  // ---------------------------------------------------------------- out of it
  /** He swims against something: up the bank where it can be climbed, else to the nearest place where it can. */
  out(a, dt) {
    const P = this.g.player, W = this.g.world; for (const l of [0.7, 0.95, 1.25, 1.6, 2.1]) for (const t of [0, 0.35, -0.35, 0.75, -0.75, 1.15, -1.15]) { const s = -Math.sin(a + t), c = -Math.cos(a + t), x = P.x + s * l, z = P.z + c * l; if (this.dry(x, z) && W.ray(P.x, P.z, s, c, l, 1.15) > l - 0.02) { const m = l + 0.3; return this.dry(P.x + s * m, P.z + c * m) && W.ray(P.x, P.z, s, c, m, 1.15) > m - 0.02 ? this.climb(P.x + s * m, P.z + c * m, m) : this.climb(x, z, l); } }
    this.stuck += dt; if (this.stuck < 0.7) return; for (let r = 0.6; r < 3.6; r += 0.4) for (let i = 0; i < 16; i++) { const t = a + (i & 1 ? 1 : -1) * (i + 1 >> 1) * 0.3927, s = -Math.sin(t), c = -Math.cos(t), x = P.x + s * r, z = P.z + c * r; if (this.dry(x, z) && W.ray(P.x, P.z, s, c, r, 1.6) > r - 0.02) return this.climb(x, z, r); } if (this.stuck > 1.6) this.lost();
  }
  climb(x, z, l) { const P = this.g.player, y = this.g.world.height(x, z, 0.7, 0.5), T = 0.55 + l * 0.12 + Math.max(0, y) * 0.15; this.dive = this.held = false; this.cl = { t: 0, T, x0: P.x, y0: P.y, z0: P.z, x, y, z, yaw: Math.atan2(P.x - x, P.z - z) }; this.clip = 'climbout'; P.hero.play('climbout', { fade: 0.16, hold: true, speed: 0.78 / T }); this.g.sfx('swimstroke', P, 1); this.splash(P.x, P.z, 0.22); }
  climbing(dt) {
    const g = this.g, P = g.player, c = this.cl; c.t += dt; const u = cl(c.t / c.T, 0, 1), k = sm(0.22, 0.82, u); P.x = c.x0 + (c.x - c.x0) * k; P.z = c.z0 + (c.z - c.z0) * k; P.y = c.y0 + (c.y - c.y0) * sm(0, 0.55, u); P.yaw += wrap(c.yaw - P.yaw) * Math.min(1, dt * 14); this.tilt *= 1 - Math.min(1, dt * 10); P.vx = P.vz = 0; P.speed = 1; if (R() < dt * 20) g.fx.puff(P.x + (R() - 0.5) * 0.4, P.y + 0.7 + R() * 0.6, P.z + (R() - 0.5) * 0.4, 0, -0.6, 0, 0.02, 0, 0.4, 0.7, 0.8, 0.8, 0.7);
    if (u < 1) return this.pose(dt); this.cl = null; this.dryoff(); P.x = c.x; P.z = c.z; P.y = c.y; P.vx = -Math.sin(P.yaw) * 1.2; P.vz = -Math.cos(P.yaw) * 1.2; P.hero.play(null, { fade: 0.2 }); g.sfx('footstep_road', P, 0.6); P.pose(dt);
  }
  dryoff() { const P = this.g.player; P.st = 'foot'; P.air = false; P.vy = 0; P.last = null; this.dive = this.held = false; this.tilt = 0; this.uSub.y = 0; P.hero.sh.visible = true; P.hero.group.rotation.set(0, P.yaw, 0); }
  /** Boxed in by walls, or not in open water at all: a short dark moment, then the nearest free place on land. */
  lost() { const g = this.g, P = g.player; if (this.fadeT > g.time) return; this.fadeT = g.time + 1.5; this.lostAt = [P.x, P.z, P.yaw]; g.ui?.fade?.(1, 0.2); g.after(0.25, () => { g.ui?.fade?.(0, 0.35); if (P.st !== 'swim' || P.dead) return; const b = this.bank(P.x, P.z, 160); this.cl = null; this.dryoff(); if (b) P.place(b.x, b.z, P.yaw); else P.rescue(); P.vx = P.vz = 0; P.hero.play(null, { fade: 0 }); this.jumps = (this.jumps || 0) + 1; }); }
  // ---------------------------------------------------------------- once per picture
  /** V is what the camera follows: it stays at the surface while he is under it. */
  view(V, dt = 0) {
    const g = this.g, P = g.player, on = P.st === 'swim'; if (on) { this.low += ((this.under ? -0.55 : 0) - (this.low || 0)) * Math.min(1, dt * 4); V.y = Math.max(V.y, WATER - 0.62) + this.low; } else this.low = 0; const u = on ? 1 : 0; if (this.uSub.y !== u) this.uSub.y = u; if (on) P.hero.sh.visible = !this.under; else if (this.was) P.hero.sh.visible = true; this.was = on;
    const L = this.rings; if (L.length || this.rm.visible) { const A = this.ra.array; let n = 0; for (let i = L.length - 1; i >= 0; i--) { const r = L[i]; r.t += dt; if (r.t >= r.T) { L.splice(i, 1); continue; } const u = r.t / r.T, k = n++ * 4; A[k] = r.x; A[k + 1] = r.z; A[k + 2] = r.a + (r.b - r.a) * (1 - (1 - u) ** 1.7); A[k + 3] = r.o * (1 - u) * Math.min(1, r.t * 8); } this.rm.geometry.instanceCount = n; this.rm.visible = n > 0; if (n) this.ra.needsUpdate = true; }
    const deep = on && this.under && !P.dead, d = this.dom ??= this.page(); if (d) { const s = deep ? 1 : 0; if (s !== d.s) { d.s = s; d.b.classList.toggle('on', !!s); d.h.classList.toggle('on', !!s); } if (s) { const q = Math.ceil(this.br * 50); if (q !== d.q) { d.q = q; d.i.style.transform = `scaleX(${q / 50})`; d.b.classList.toggle('low', q < 14); } } }
  }
  page() { const r = this.g.ui?.root; if (!r) return null; const mk = (c, h = '') => { const e = document.createElement('div'); e.className = c; e.innerHTML = h; r.insertBefore(e, r.firstChild); return e; }, h = mk('underw'), b = mk('breath', '<i></i>'); return { h, b, i: b.firstChild, s: 0, q: -1 }; }
  // ---------------------------------------------------------------- water effects
  ring(x, z, a, b, T, o) { if (this.rings.length >= RINGS) this.rings.shift(); this.rings.push({ x, z, a, b, T, o, t: 0 }); }
  drops(x, z, n, k) { for (let i = 0; i < n; i++) this.g.fx.puff(x + (R() - 0.5) * 0.2, WATER + 0.03, z + (R() - 0.5) * 0.2, (R() - 0.5) * 1.1 * k, 0.5 + R() * 1.1 * k, (R() - 0.5) * 1.1 * k, 0.03 + R() * 0.035, 0.1, 0.25 + R() * 0.2, 0.72, 0.82, 0.8, 0.5); }
  splash(x, z, k) { const n = 4 + k * 16 | 0; for (let i = 0; i < n; i++) { const a = R() * 6.28, v = (0.5 + R()) * (0.6 + k * 1.7); this.g.fx.puff(x + Math.sin(a) * 0.25, WATER + 0.05, z + Math.cos(a) * 0.25, Math.sin(a) * v, (0.8 + R() * 2.6) * (0.4 + k), Math.cos(a) * v, 0.03 + R() * 0.05 * (1 + k), 0.14 + k * 0.3, 0.4 + R() * 0.35, 0.72, 0.82, 0.8, 0.4 + k * 0.2); } this.ring(x, z, 0.25, 1.2 + k * 1.8, 1.5 + k, 0.3 + k * 0.35); this.ring(x, z, 0.1, 0.7 + k, 1.2 + k * 0.6, 0.3 + k * 0.3); }
  bubble(x, z, k = 1) { this.g.fx.puff(x, WATER + 0.02, z, 0, 0.05, 0, 0.03 + R() * 0.05 * k, 0.02, 0.35 + R() * 0.4, 0.75, 0.85, 0.84, 0.55); }
  // ---------------------------------------------------------------- vehicles
  /** From the step of the cars, for every vehicle whose middle is below the road: true while it is sinking and must not be driven any more. */
  car(b, dt) {
    const g = this.g, P = g.player; let s = b.sink; if (!s) { if (b.boat || !this.wet(b.x, b.z)) return false; s = this.launch(b); } s.t += dt; const mine = P.car === b;
    const f = Math.exp(-dt * (1.5 + s.t)); b.vx *= f; b.vz *= f; b.w *= Math.exp(-dt * 2.2); b.speed = -b.vx * Math.sin(b.yaw) - b.vz * Math.cos(b.yaw); b.beta = 0; const x = b.x + b.vx * dt, z = b.z + b.vz * dt; if (this.wet(x, z)) { b.x = x; b.z = z; } else b.vx = b.vz = 0; b.yaw += b.w * dt;
    const u = cl(s.t / s.T, 0, 1), d = u < 0.22 ? u * 0.9 : 0.2 + (u - 0.22) * 1.03, y = -0.42 - (b.M.hei + 0.45) * d + Math.sin(s.t * 3.2) * 0.03 * (1 - u); /* it floats for a moment, then it goes */ b.y += (y - b.y) * Math.min(1, dt * 6); b.vy = 0; b.air = false; b.gp += (s.nose * sm(0.05, 0.7, u) - b.gp) * Math.min(1, dt * 3); b.roll = (b.roll || 0) + (s.lean * sm(0.1, 0.8, u) - (b.roll || 0)) * Math.min(1, dt * 3); b.h.brake = b.h.reverse = 0; if (s.t > 1.4) b.lightsOn = false;
    if (s.t < s.T + 2.5) { const k = s.t < s.T ? 1 : 0.5; if (R() < dt * 26 * k) this.bubble(b.x + (R() - 0.5) * b.M.wid * 1.2, b.z + (R() - 0.5) * b.M.len * 0.7, 2.4); if ((s.r -= dt) < 0) { s.r = 0.5; this.ring(b.x + (R() - 0.5) * b.M.wid * 0.5, b.z + (R() - 0.5) * b.M.len * 0.5, 0.6, b.M.len * (0.45 + R() * 0.25), 2, 0.34 * k); } if ((s.b -= dt) < 0) { s.b = 0.9 + R() * 0.5; g.sfx('bubbles', b, 0.9 * k); } }
    if (mine && (P.st === 'drive' || P.st === 'ride') && s.t > (s.open ? 0.12 : 1.15) && !P.dead) this.eject(b); if (!s.left && s.t > (s.open ? 0.1 : 1.3)) { s.left = true; this.empty(b, s.open ? 3 : 2); }
    if (s.t > s.T + 3 && P.car !== b && (!b.mission || s.t > s.T + 8)) { if (g.mine === b) g.mine = null; g.cars.remove(b); } return true;
  }
  launch(b) {
    const g = this.g, P = g.player, v = Math.hypot(b.vx || 0, b.vz || 0), s = (b.sink = { t: 0, T: 3 + Math.min(2, b.M.len * 0.2), r: 0, b: 0.2, open: !!b.M.open || !!b.s[7] || /rickshaw|van|bicycle|motorbike|easybike|erick/.test(b.type), nose: (R() < 0.8 ? -1 : 1) * (0.14 + R() * 0.12), lean: (R() - 0.5) * 0.24, left: false }); if (P.car === b && P.st === 'enter') P.abort(); b.vx ||= 0; b.vz ||= 0; b.w ||= 0; b.gp ||= 0; b.fl = null; b.loose = 0; b.ai = null; b.park = null; b.asleep = true; b.keep = true; b.hp = 0; b.wreck = true; g.audio?.siren?.(b.id, false); if (P.car === b) g.audioEngine?.(null);
    const k = cl(0.45 + v / 16, 0.45, 1), c = Math.cos(b.yaw), n = Math.sin(b.yaw); g.sfx('splash', b, 1); this.splash(b.x, b.z, k); for (const e of [-0.4, 0.4]) this.splash(b.x + n * b.M.len * e, b.z + c * b.M.len * e, k * 0.7); if (P.car === b) g.cam?.bump(0.4); return s;
  }
  /** The player gets out of a sinking vehicle and swims beside it. */
  eject(b) {
    const g = this.g, P = g.player, hire = P.hire, c = Math.cos(b.yaw), s = Math.sin(b.yaw), away = b.M.wid / 2 + 0.55; let x = b.x, z = b.z; for (const [u, v] of [[1, 0], [-1, 0], [1, 1.2], [-1, 1.2], [1, -1.2], [-1, -1.2], [0, 0]]) { x = b.x + u * away * c + v * s; z = b.z - u * away * s + v * c; if (this.wet(x, z) && (!u || g.world.ray(b.x, b.z, u * c, -u * s, away, 0) > away - 0.05)) break; }
    P.car = null; P.last = null; b.me = false; P.hire = false; P.x = x; P.z = z; P.y = WATER - LOW - 0.15; P.yaw = b.yaw; P.vx = b.vx * 0.5; P.vz = b.vz * 0.5; P.st = 'foot'; g.onExit?.(b, hire); this.start(-1); this.vy = 1; if (!this.wet(x, z)) this.lost();
  }
  /** Those who sat in it come up beside it; more than n are not worth the work. */
  empty(b, n) { const g = this.g, C = g.cars; for (let i = 0; i < b.occ.length; i++) { const c = b.occ[i]; if (!c) continue; const m = c.model; b.occ[i] = null; C.crowd.remove(c); if (!m || n-- <= 0) continue; const e = i & 1 ? 1 : -1, x = b.x + Math.cos(b.yaw) * e * (b.M.wid / 2 + 0.7), z = b.z - Math.sin(b.yaw) * e * (b.M.wid / 2 + 0.7) + i * 0.6; if (!this.wet(x, z)) continue; const p = g.peds.make(x, z, null, m); if (!p) continue; p.c.x = p.ox = x; p.c.z = p.oz = z; p.c.y = -1.6; this.ped(p, p.c, 0); } }
  /** Someone at a wheel who is not the player: brake before the water. */
  brake(b, C, HOLD) { const v = b.speed || 0; if (v < -0.4 || C.gas <= 0 && v < 1) return C; const L = b.M.len / 2, d = L + 1.6 + v * 0.35 + v * v / 15, s = -Math.sin(b.yaw), c = -Math.cos(b.yaw); for (let l = L; ; l += 2.5) { const e = Math.min(l, d); if (this.wet(b.x + s * e, b.z + c * e)) return HOLD; if (l >= d) return C; } }
  // ---------------------------------------------------------------- people
  /** For everybody on foot near the player. True: he is in the water and this has moved him. */
  ped(p, c, dt) {
    const g = this.g, s = p.sw; if (!s) { if (c.y > 0.4 || !this.wet(c.x, c.z)) return false; if ((p.keep || p.job) && p.st !== 'down' && p.st !== 'flee' && !p.cop) return false; const b = this.bank(c.x, c.z, 60); p.sw = { x: b ? b.x : p.ox, z: b ? b.z : p.oz, t: 0, r: 0, vx: p.st === 'down' ? p.kx || 0 : 0, vz: p.st === 'down' ? p.kz || 0 : 0 }; if (p.fg) g.brawl.end(p, true); if (p.job) g.peds.quit?.(p); if (c.y > -1) { this.splash(c.x, c.z, 0.5); g.sfx('splash', c, 0.6); } return true; }
    s.t += dt; if (p.dead) { c.y += (-0.66 - c.y) * Math.min(1, dt * 3); p.ox = c.x; p.oz = c.z; return true; } let dx = s.x - c.x, dz = s.z - c.z; const d = Math.hypot(dx, dz) || 1; dx /= d; dz /= d; p.st = 'flee'; p.t = 2; p.fx = c.x - dx * 3; p.fz = c.z - dz * 3; p.vy = 0; p.v = 0; if (c.clip !== 'walk') { c.clip = 'walk'; c.phase = R(); } c.rate = 1; c.speed = 0.9;
    c.yaw += wrap(Math.atan2(-dx, -dz) - c.yaw) * Math.min(1, dt * 4); { const f = Math.exp(-dt * 2), x = c.x + s.vx * dt, z = c.z + s.vz * dt; s.vx *= f; s.vz *= f; if (this.wet(x, z)) { c.x = x; c.z = z; } } if (s.t > 1.3 && (d < 1.3 || !this.wet(c.x + dx * 0.5, c.z + dz * 0.5)) || s.t > 70) { /* the bank: up and away */ s.o = (s.o || 0) + dt; const k = Math.min(1, dt * 6), h = g.world.height(s.x, s.z, 0.7, 0.5); if (d < 2.6 || s.t > 70) { c.x += (s.x - c.x) * k; c.z += (s.z - c.z) * k; c.y += (h - c.y) * k; } else { const b = this.bank(c.x, c.z, 20); if (b) { s.x = b.x; s.z = b.z; } } if (s.o > 0.8 && d < 0.4) { p.sw = null; c.y = h; } } else { c.x += dx * 0.95 * dt; c.z += dz * 0.95 * dt; c.y += (-1.62 * (c.scale || 1) + Math.sin(s.t * 2.4) * 0.03 - c.y) * Math.min(1, dt * 4); }
    p.ox = c.x; p.oz = c.z; if ((s.r -= dt) < 0) { s.r = 0.8; this.ring(c.x, c.z, 0.25, 1.1, 1.6, 0.28); } return true;
  }
}
