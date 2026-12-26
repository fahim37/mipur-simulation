// "Set up the buttons": every control of the touch screen can be dragged to where the player wants it and made bigger or smaller, on foot, in vehicles and in the air.
// Kept in the settings as pads = { foot|car|steer|fly: { button: [x, y, size] } }: x and y are shares of the screen, measured from the standard place, before left-handed mirroring; size is a factor.
import { el, lab, clamp } from './text.js'; import { svg } from './icons.js';
const TABS = [['foot', 'হাঁটা', 'On foot'], ['drive', 'গাড়ি', 'Driving'], ['fly', 'উড়া', 'Flying']], MIN = .7, MAX = 1.6;
/** These share a place with another button and go where it goes. */
const WITH = { reload: 'jump' };
const groupOf = (b) => ['steer', 'foot', 'car', 'fly'].find((k) => b.parentElement.classList.contains(k)), nameOf = (b) => b.dataset.b;
export const movable = (t) => [...t.r.querySelectorAll('.set:is(.foot,.car,.steer,.fly) .tb')].filter((b) => !WITH[nameOf(b)]);
/** Puts all buttons where the settings say. */
export function applyPads(t, set) {
  const P = set.pads || {}; if (P.foot && P.v !== 2) { const st = P.foot.stick; delete P.foot; if (st) P.foot = { stick: st }; } /* moved before 27 Dec 2026, when the buttons on foot stood elsewhere: the distances no longer fit */ const ts = +getComputedStyle(t.x.root).getPropertyValue('--ts') || 1, W = innerWidth / ts, H = innerHeight / ts; let own = false;
  for (const b of t.r.querySelectorAll('.set:is(.foot,.car,.steer,.fly) .tb')) { const g = groupOf(b), n = nameOf(b), q = P[g]?.[WITH[n] || n]; if (q) own = true; b.style.translate = q && (q[0] || q[1]) ? `${((g === 'steer' && t.left ? -1 : 1) * q[0] * W).toFixed(1)}px ${(q[1] * H).toFixed(1)}px` : ''; b.style.scale = q && q[2] !== 1 ? q[2] : ''; }
  const s = P.foot?.stick; if (s) own = true; const S = t.r.style; for (const [k, v] of [['--stx', s && (t.left ? -1 : 1) * s[0] * innerWidth + 'px'], ['--sty', s && s[1] * innerHeight + 'px'], ['--stk', s && s[2]]]) v ? S.setProperty(k, v) : S.removeProperty(k);
  t.r.classList.toggle('own', own);
}
export class Setup {
  constructor(x) {
    this.x = x; this.kind = 'setup'; this.r = el('div', 'scr setup', `<div class="bar"><nav>${TABS.map(([k, bn, en]) => `<button data-t="${k}">${lab(bn, en)}</button>`).join('')}</nav><p>${lab('বোতাম টেনে সরাও', 'Drag a button to move it')}</p><div class="row"><button data-k="less" aria-label="Smaller">−</button><em>100%</em><button data-k="more" aria-label="Bigger">+</button><button data-k="reset">${lab('আগের মতো', 'Reset')}</button><button data-k="cancel">${lab('বাদ', 'Cancel')}</button><button data-k="save" class="keep">${lab('সেভ', 'Save')}</button></div></div>`);
    this.r.addEventListener('click', (e) => { const b = e.target.closest('[data-t],[data-k]'); if (!b) return; x.sound('ui_ok'); b.dataset.t ? this.tab(b.dataset.t) : this[b.dataset.k](); });
  }
  get t() { return this.x.touch; }
  open(d) { this.from = d?.from || null; this.old = JSON.stringify(this.x.set.pads || {}); this.P = JSON.parse(this.old); this.x.set.pads = this.P; const t = this.t; this.was = t.mode; t.edit = this; t.r.classList.add('edit'); this.id = null; this.tab(this.was === 'drive' || this.was === 'fly' ? this.was : 'foot'); }
  close() { const t = this.t; if (!t.edit) return; if (!this.kept) { this.x.set.pads = JSON.parse(this.old); } this.kept = false; this.pick(null); t.edit = null; t.r.classList.remove('edit'); t.setMode(this.was || 'foot'); applyPads(t, this.x.set); }
  tab(m) { this.pick(null); this.t.setMode(m); this.m = m; for (const b of this.r.querySelectorAll('[data-t]')) b.classList.toggle('on', b.dataset.t === m); applyPads(this.t, this.x.set); }
  save() { this.kept = true; this.x.setS('pads', this.P); this.back(); }
  cancel() { this.back(); }
  reset() { for (const g of { foot: ['foot'], drive: ['car', 'steer'], fly: ['fly', 'steer'] }[this.m]) delete this.P[g]; this.pick(null); applyPads(this.t, this.x.set); }
  back() { this.x.open('settings', { from: this.from }); }
  less() { this.size(-.1); } more() { this.size(.1); }
  size(d) { const q = this.q; if (!q) return; q.v[2] = clamp(Math.round((q.v[2] + d) * 10) / 10, MIN, MAX); this.keep(); applyPads(this.t, this.x.set); this.fix(); this.show(); }
  show() { this.r.querySelector('em').textContent = Math.round((this.q?.v[2] ?? 1) * 100) + '%'; for (const k of ['less', 'more']) this.r.querySelector(`[data-k=${k}]`).disabled = !this.q; }
  /** e: a button or the stick */
  pick(e) { this.q?.e.classList.remove('sel'); if (!e) { this.q = null; this.show(); return; } const st = e === this.t.st, g = st ? 'foot' : groupOf(e), n = st ? 'stick' : nameOf(e), v = this.P[g]?.[n]; this.q = { e, g, n, st, v: v ? [...v] : [0, 0, 1] }; e.classList.add('sel'); this.show(); }
  keep() { const q = this.q; this.P.v = 2; if (q.v[0] || q.v[1] || q.v[2] !== 1) (this.P[q.g] ??= {})[q.n] = q.v; else if (this.P[q.g]) delete this.P[q.g][q.n]; }
  /** Which way x counts: everything of a left-handed player is mirrored, so the same settings fit when he changes sides. */
  sign() { return this.t.left ? -1 : 1; }
  move(dx, dy) { const v = this.q.v; v[0] += dx / innerWidth * this.sign(); v[1] += dy / innerHeight; this.keep(); applyPads(this.t, this.x.set); }
  /** Back inside the screen if it hangs over the edge. */
  fix() { const b = this.q.e.getBoundingClientRect(), dx = b.left < 2 ? 2 - b.left : b.right > innerWidth - 2 ? innerWidth - 2 - b.right : 0, dy = b.top < 2 ? 2 - b.top : b.bottom > innerHeight - 2 ? innerHeight - 2 - b.bottom : 0; if (dx || dy) this.move(dx, dy); }
  // fingers, handed over by Touch
  start(e) { if (e.cancelable) e.preventDefault(); if (this.id !== null && [...e.touches].some((q) => q.identifier === this.id)) return; const t = e.changedTouches[0], x = t.clientX, y = t.clientY; let best = null, d = 1e9; for (const b of [...movable(this.t), this.t.st]) { if (!b.getClientRects().length) continue; const r = b.getBoundingClientRect(), out = Math.hypot(Math.max(r.left - x, 0, x - r.right), Math.max(r.top - y, 0, y - r.bottom)), k = out * 100 + Math.hypot((r.left + r.right) / 2 - x, (r.top + r.bottom) / 2 - y); if (out < 14 && k < d) { d = k; best = b; } } this.pick(best); this.id = best ? t.identifier : null; this.px = x; this.py = y; if (best) this.x.buzz(); }
  drag(e) { if (e.cancelable) e.preventDefault(); for (let i = 0; i < e.changedTouches.length; i++) { const t = e.changedTouches[i]; if (t.identifier !== this.id || !this.q) continue; this.move(t.clientX - this.px, t.clientY - this.py); this.px = t.clientX; this.py = t.clientY; } }
  end(e) { if (e.cancelable) e.preventDefault(); for (let i = 0; i < e.changedTouches.length; i++) if (e.changedTouches[i].identifier === this.id) { this.id = null; if (this.q) { this.fix(); this.show(); } } }
}
