// From the fingers to the controls of an aircraft. One place for all of it: keys that are pressed or not become a hand that moves a stick, a thumb gets a curve that is fine in the middle, the mouse is either a point in the sky to fly to (easy) or a stick (real pilot).
// No imports: wip and tests run it without a browser.
// Out: x roll (right +), y throttle, up pitch (nose up +), ped pedals (right +), land: he holds "down" to land, bank and gam: where the mouse wants the wings and the path (rad), or null, mix: no pedals on this device.
const cl = (x, a, b) => (x < a ? a : x > b ? b : x), wrap = (a) => a - Math.PI * 2 * Math.round(a / (Math.PI * 2)), curve = (x) => { const a = Math.min(1, Math.abs(x)); return Math.sign(x) * (0.38 * a + 0.62 * a * a * a); };
/** A key: the hand goes out in a quarter of a second and comes back in a tenth; the other way it goes at once through the middle. */
const hand = (v, to, dt, out = 6.5, back = 10) => { if (!to || v * to < 0) { v = Math.abs(v) <= dt * back ? 0 : v - Math.sign(v) * dt * back; if (!to) return v; } return cl(v + cl(to - v, -dt * out, dt * out), -1, 1); };
const soft = (v) => Math.sign(v) * Math.abs(v) ** 1.5;
export class Hands {
  constructor() { this.c = { x: 0, y: 0, up: 0, ped: 0, land: false, bank: null, gam: null, mix: 0 }; this.clear(); }
  clear() { const c = this.c; this.x = this.u = this.p = this.sx = this.sy = this.y = this.held = this.vx = this.vy = 0; this.on = false; c.x = c.y = c.up = c.ped = 0; c.land = false; c.bank = c.gam = null; }
  /** i: { last: 'key' | 'touch' | 'arrows' | 'pad', x, y (throttle), u (buttons up and down), sy (pitch of a stick, up +), ped, mx, my (mouse, rad), down (the landing button), home }. o: { real, sens, inv }. */
  step(b, dt, i, o) {
    const c = this.c, K = b.K, plane = !!K.vs, keys = i.last === 'key' || i.last === 'arrows', s = o.sens || 1; c.mix = i.last === 'touch' || i.last === 'arrows' ? 1 : 0;
    // roll and pedals
    if (keys) { this.x = hand(this.x, i.x, dt); this.sx = this.x; } else { this.sx += cl(i.x - this.sx, -dt * 16, dt * 16); this.x = this.sx; } c.x = cl((keys ? soft(this.x) : curve(this.x)) * s, -1, 1); this.p = hand(this.p, i.ped || 0, dt, 4, 8); c.ped = this.p;
    // pitch: buttons and a stick; the helicopter's stick is ahead and back
    this.u = hand(this.u, i.u, dt, plane ? 4.6 : 7, plane ? 10 : 7); this.sy += cl((i.sy || 0) - this.sy, -dt * 16, dt * 16); let y = i.y;
    if (plane && !b.air && !keys && i.sy > 0.35 && (!o.real || b.speed < K.vr * 0.6)) y = Math.max(y, i.sy); /* on the ground the stick ahead is the throttle, so that everybody gets off */
    c.up = plane ? cl((soft(this.u) + (b.air || i.sy < 0 || o.real ? curve(this.sy) * (o.inv ? -1 : 1) : 0)) * s, -1, 1) : this.u; const e = keys ? 5 : 14; this.y += cl(y - this.y, -dt * e, dt * e); c.y = this.y;
    // "down": a short press lowers the nose, held on without throttle it means landing
    this.held = i.u < 0 && i.down !== false ? this.held + dt : 0; const fast = K.ab && !i.home; c.land = plane && b.air && this.held > (i.home ? 0 : fast ? 0.9 : 0.45) && !(y > 0.1);
    // the mouse
    const dx = i.mx || 0, dy = (i.my || 0) * (o.inv ? -1 : 1); c.bank = c.gam = null; if (!plane || !b.air || i.x || i.u || i.last !== 'key') { this.on = false; this.vx = this.vy = 0; return c; }
    if (o.real) { const k = Math.exp(-dt * 2.2); this.vx = cl(this.vx * k + dx * 5 * s, -1, 1); this.vy = cl(this.vy * k - dy * 5 * s, -1, 1); c.x = cl(c.x + this.vx, -1, 1); c.up = cl(c.up + this.vy, -1, 1); return c; }
    const V = Math.hypot(b.vx, b.vy, b.vz) || 1, to = Math.atan2(-b.vx, -b.vz), gm = Math.asin(cl(b.vy / V, -1, 1)); if (dx || dy) { if (!this.on) { this.on = true; this.yaw = to; this.gam = gm; } this.yaw -= dx * 1.1 * s; this.gam = cl(this.gam - dy * 1.1 * s, -K.dive, K.climb); }
    if (this.on) aimAt(c, b, (this.yaw = to + cl(wrap(this.yaw - to), -1.2, 1.2)), this.gam); return c;
  }
}
/** Bank and path that bring a plane to point at yaw, gam: the further off, the steeper, and out of the bend again in time. nose: it is the nose that has to point there, for the gun, not the path. k: how firmly. */
export function aimAt(c, b, yaw, gam, nose, k = 1) { const V = Math.hypot(b.vx, b.vy, b.vz) || 1, gm = Math.asin(cl(b.vy / V, -1, 1)), e = wrap(yaw - (nose ? b.yaw : Math.atan2(-b.vx, -b.vz))); c.bank = Math.atan(V * cl(e * (nose ? 2 : 1.7), -1.1, 1.1) * k / 9.8); const g = nose ? gam - cl(b.pit - gm, -0.04, 0.12) * Math.max(0, Math.cos(b.roll)) : gam; c.gam = gm + (g - gm) * k; }
