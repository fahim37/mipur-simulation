// Signs that float over places in the street: where to go next (with the distance, held at the edge when it is out of view) and, close by, jobs, tea, shops, bus stands and stations.
// Six reused elements, moved with transforms only.
import { svg, BLIPS } from './icons.js'; import { el, dist, dig, live } from './text.js';
const GOAL = { objective: 5, person: 4, vehicle: 4, waypoint: 3, job: 1 }, NEAR = { job: 170, tea: 55, shop: 55, bus: 90, metro: 130, arms: 130, garage: 150, bank: 150, rob: 45, fun: 95, goat: 95, race: 95, eggs: 95, cricket: 95, stunt: 120 }, N = 6, V = [0, 0, 0];
export class Pins {
  constructor(root, ctx) { this.x = ctx; const r = this.r = el('div', 'pins', null); root.prepend(r); this.p = Array.from({ length: N }, () => { const e = el('div', 'pin off', '<em></em><b></b><s></s>', r); return { e, ic: e.firstChild, t: live(e.children[1]), on: false, kind: '', goal: null, x: -99, y: -99, d: 0, sx: 0, sy: 0, edge: '' }; }); this.L = []; this.t = 0; }
  /** To the screen: pixels in V, false when behind the eye. */
  put(c, x, y, z) { const m = c.matrixWorldInverse.elements, q = c.projectionMatrix.elements, a = m[0] * x + m[4] * y + m[8] * z + m[12], b = m[1] * x + m[5] * y + m[9] * z + m[13], d = -(m[2] * x + m[6] * y + m[10] * z + m[14]); V[0] = innerWidth / 2 * (1 + a * q[0] / Math.abs(d)); V[1] = innerHeight / 2 * (1 - b * q[5] / Math.abs(d)); V[2] = d; return d > .3; }
  update(s, dt) {
    const c = s.cam, L = this.L; if (!c || s.scene || s.mode === 'cut' || s.mode === 'metro' || this.x.cur) { if (this.any) { for (const p of this.p) this.hide(p); this.any = false; } return; }
    if ((this.t -= dt) <= 0) { // which places: six times a second is enough
      this.t = .16; L.length = 0; let g = null, gr = 0; const add = (o, goal) => { const d = Math.hypot(o.x - s.x, o.z - s.z); L.push({ x: o.x, y: (o.y || 0) + (o.kind === 'vehicle' ? 2.5 : 2.9), z: o.z, kind: o.kind, d, goal }); };
      for (const o of s.blips || []) { const r = o.edge ? GOAL[o.kind] || 0 : 0; if (r > gr) { gr = r; g = o; } } if (s.waypoint && gr < 3) { g = { x: s.waypoint.x, z: s.waypoint.z, kind: 'waypoint' }; gr = 3; } if (gr === 1 && !s.guide) g = null; if (g) add(g, true);
      for (const o of s.blips || []) { const m = NEAR[o.kind]; if (!m || o === g || L.length >= N || o.kind === 'job' && s.first || o.kind === 'rob' && !s.armed) continue; /* the first errand stands alone; a counter is only of interest with a gun */ if (Math.abs(o.x - s.x) + Math.abs(o.z - s.z) < m * 1.4 && Math.hypot(o.x - s.x, o.z - s.z) < m) add(o, false); }
    }
    this.any = true; const W = innerWidth, H = innerHeight, tch = this.x.root.classList.contains('t'), ml = W * (tch ? .24 : .06), mr = W * (tch ? s.mode === 'drive' ? .36 : .26 : .06), mt = H * (tch ? .3 : .16);
    for (let i = 0; i < N; i++) { const p = this.p[i], o = L[i]; if (!o) { this.hide(p); continue; } const near = Math.hypot(o.x - s.x, o.z - s.z); let ok = this.put(c, o.x, o.y, o.z), x = V[0], y = V[1], edge = ''; if (near < (s.mode === 'drive' ? 7 : 3.2)) { this.hide(p); continue; }
      if (o.goal) { if (!ok) { x = x < W / 2 ? W : 0; y = H * .42; } if (x < ml) { x = ml; edge = 'l'; } else if (x > W - mr) { x = W - mr; edge = 'r'; } y = Math.max(mt, Math.min(H * .62, y)); if (edge) y = H * (tch ? s.mode === 'drive' ? .64 : .54 : .42); } else if (!ok || x < (tch ? ml * .9 : 20) || x > W - (tch ? mr * .8 : 20) || y < mt * .6 || y > H * .7) { this.hide(p); continue; }
      if (p.kind !== o.kind || p.goal !== o.goal) { p.kind = o.kind; p.goal = o.goal; const B = BLIPS[o.kind] || BLIPS.dot; p.ic.innerHTML = B[1] ? svg(B[1]) : ''; p.ic.style.background = B[0]; p.ic.style.color = B[2] || '#fff'; p.e.classList.toggle('goal', o.goal); } if (edge !== p.edge) { p.edge = edge; p.e.dataset.e = edge; }
      const k = near < 95 ? Math.max(1, Math.round(near / 5)) * 5 : Math.round(near / 10) * 10; if (k !== p.d || o.goal !== p.dg) { p.d = k; p.dg = o.goal; p.t(!o.goal && near < 25 ? '' : k < 95 ? dig(k) + ' m' : dist(near)); } const a = o.goal ? 1 : Math.round(Math.min(1, (NEAR[o.kind] - near) / 12) * 5) / 5; if (a !== p.a) { p.a = a; p.e.style.opacity = a; } if (!p.on) { p.on = true; p.e.classList.remove('off'); } x = Math.round(x * 2) / 2; y = Math.round(y * 2) / 2; if (x !== p.x || y !== p.y) { p.x = x; p.y = y; p.e.style.transform = `translate(${x}px,${y}px)`; } }
  }
  hide(p) { if (p.on) { p.on = false; p.e.classList.add('off'); } }
}
