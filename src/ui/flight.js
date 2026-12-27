// The instruments of an aircraft: horizon, speed, height, climb, heading, throttle, stall. Small, for phones too; only transforms and short texts change, about twenty times a second.
import { el, live, dig, clamp } from './text.js';
const WAY = ['উ', 'উপ', 'প', 'দপ', 'দ', 'দপূ', 'পূ', 'উপূ'], EN = ['N', 'NW', 'W', 'SW', 'S', 'SE', 'E', 'NE'];
export class Flight {
  constructor(root) {
    const r = this.r = el('div', 'fl off', `<div class="fl-n"><b></b><i>km/h</i></div><div class="fl-h"><div class="fl-b"><s></s><s></s><s></s></div><u></u><em></em></div><div class="fl-n r"><b></b><i>m <q></q></i></div><div class="fl-g"></div><div class="fl-t"><s></s></div><div class="fl-m" data-b="pilot"></div><strong>${'গতি কম!'}</strong>`, root);
    const n = r.querySelectorAll('.fl-n b'); this.v = live(n[0]); this.a = live(n[1]); this.ball = r.querySelector('.fl-b'); this.h = live(r.querySelector('em')); this.c = live(r.querySelector('q')); this.t = r.querySelector('.fl-t'); this.ts = this.t.firstChild; this.at = 0; this.p = {}; this.g = live(r.querySelector('.fl-g')); this.m = r.querySelector('.fl-m'); this.mt = live(this.m);
  }
  update(b, dt, en, real = globalThis.G?.air?.env.real) {
    const p = this.p, on = !!b; if (on !== p.on) { p.on = on; this.r.classList.toggle('off', !on); p.v = p.a = p.h = p.c = p.k = p.g = p.m = null; } if (!on || (this.at -= dt) > 0) return; this.at = 0.05;
    const o = b.mesh?.rotation || { x: b.pit, z: b.roll }; this.ball.style.transform = `rotate(${(o.z * 57.3).toFixed(1)}deg) translateY(${clamp(o.x * 57.3 * 0.9, -42, 42).toFixed(1)}%)`;
    const v = Math.round(Math.hypot(b.vx, b.vy, b.vz) * 3.6), a = Math.max(0, Math.round(b.alt)), h = ((Math.round(b.yaw / (Math.PI / 4)) % 8) + 8) % 8, deg = ((Math.round(-b.yaw * 57.3 / 5) * 5 % 360) + 360) % 360, c = Math.round(b.vy); if (v !== p.v) this.v(dig((p.v = v))); if (a !== p.a) this.a(dig((p.a = a))); if (deg !== p.h) { p.h = deg; this.h((en ? EN : WAY)[h] + ' ' + dig(deg) + '°'); } { const q = b.K.vs && b.air ? Math.round(b.load * 10) / 10 : null; if (q !== p.g) { p.g = q; this.g(q === null ? '' : dig(q.toFixed(1)) + ' G'); } const m = real ? 1 : 0; if (m !== p.m) { p.m = m; this.mt(en ? (m ? 'REAL' : 'EASY') : m ? 'আসল' : 'সহজ'); this.m.classList.toggle('on', !!m); } } if (c !== p.c) { p.c = c; this.c(c ? (c > 0 ? '▲' : '▼') + dig(Math.abs(c)) : ''); }
    if (b.kind !== p.k) { p.k = b.kind; this.t.style.display = b.K.vs ? '' : 'none'; } if (b.K.vs) this.ts.style.transform = `scaleX(${b.thr.toFixed(2)})`; const s = !!b.stall && b.air; if (s !== p.s) { p.s = s; this.r.classList.toggle('stall', s); }
  }
}
