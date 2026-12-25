// Small scenes: somebody sweeps in front of his shop, somebody sleeps on his van at noon. Mixed into Peds.
import { K } from '../world/kit.js'; import { piece, Prop } from './props.js';
const R = Math.random, wrap = (a) => a - Math.PI * 2 * Math.round(a / (Math.PI * 2));
export const SEE = {
  /** Once a second. */
  scenes(P) {
    const g = this.g, h = g.hour, S = (this.sleepers ??= []); this.brooms ??= g.Q.low ? [this.broom()] : [this.broom(), this.broom()]; for (let i = S.length - 1; i >= 0; i--) { const s = S[i], b = s.b, d = (b.x - P.x) ** 2 + (b.z - P.z) ** 2; if (b.dead || d > 9000 || g.rain > 0.3 || b.occ[0] || b === g.player.car || Math.abs(b.speed) > 0.2) this.wake(i, d < 9000 && !b.dead); }
    if (h > 11.8 && h < 15.8 && !(g.rain > 0.3) && S.length < (g.Q.low ? 1 : 2) && (g.people?.crowd.free.length ?? 0) > 30) for (const b of g.cars.list) { if (b.type !== 'van' || !b.asleep || b.occ[0] || b.occ[1] || b.keep || b.mission || b.hp <= 0) continue; const d = (b.x - P.x) ** 2 + (b.z - P.z) ** 2; if (d < 300 || d > 6000 || S.some((s) => s.b === b)) continue; const c = this.crowd.add(this.crowd.names.has('puller') ? 'puller' : this.model(), (R() * 1e6) | 0); if (!c) break; c.clip = 'sleep'; c.visible = true; S.push({ b, c }); this.lay(b, c); break; }
  },
  lay(b, c) { const s = Math.sin(b.yaw), k = Math.cos(b.yaw), z = 0.72; c.x = b.x + z * s; c.z = b.z + z * k; c.y = b.y + 0.80; c.yaw = b.yaw + Math.PI; c.pitch = b.h.pitch || 0; },
  wake(i, up) { const { b, c } = this.sleepers[i], m = c.model, P = this.g.player; this.sleepers.splice(i, 1); this.crowd.remove(c); if (!up) return; const p = this.make(b.x + Math.cos(b.yaw) * 1.3, b.z - Math.sin(b.yaw) * 1.3, null, m); if (!p) return; if (b === P.car) { this.remember(p, -1); this.stare(p, b.x, b.z, 'angry', 4, b, 60); this.g.voice?.touch('stolen', p); } },
  /** Sweeping in front of the houses, while a broom is free. */
  sweep(p) { let B = null; for (const b of this.brooms || []) if (!b.who) B = b; if (!B || !this.aside(p, 'sweep')) return false; B.who = p; p.jo = B; p.t = 5; return true; },
  /** Made once at the start: one on a phone, two elsewhere. */
  broom() { return { o: new Prop(this.g, piece(this.g, (u) => { u.setMat(K.bamboo); u.rod([0, 0.18, 0], [0, -0.42, 0], 0.013, 6); u.setMat(K.wood); for (let q = 0; q < 9; q++) { const a = q * 0.698, r = 0.035 + (q % 3) * 0.02; u.rod([Math.cos(a) * 0.008, -0.36, Math.sin(a) * 0.008], [Math.cos(a) * r * 1.7, -0.86, Math.sin(a) * r], 0.007, 4); } })), who: null }; },
  sweepStep(p, c, dt) { const B = p.jo; if (!B || B.who !== p || p.jt > 14 + p.nt * 16) return this.quit(p); if (c.clip !== 'sweep') { c.clip = 'sweep'; c.phase = 0; } c.yaw += wrap(p.ey + Math.sin(p.jt * 0.21 + p.nt * 6) * 0.9 - c.yaw) * Math.min(1, dt * 2); const s = Math.sin(c.yaw), k = Math.cos(c.yaw), a = Math.sin(c.phase * Math.PI * 2), x = 0.10 + 0.07 * a, z = -0.44, q = c.scale || 1; B.o.at(c.x + (x * k + z * s) * q, c.y + 0.74 * q, c.z + (-x * s + z * k) * q, c.yaw, 0.5, 0.42 * a); },
};
