// The small round-cornered map. Turned with the camera, painted from ready-made squares, so a frame is a handful of drawImage calls.
import { T, PAD } from './tiles.js'; import { BLIPS, drawIcon } from './icons.js'; import { canvas, INK, CREAM } from './paint.js'; import { clamp } from './text.js';
BLIPS.copdot = ['#3d6df2', null]; BLIPS.caller = ['#ffb524', 'phone', '#14201f']; const sprites = new Map();
/** Round map mark for a blip kind, cached. px is its size in device pixels. */
export function mark(kind, px) {
  const key = kind + px; let c = sprites.get(key); if (c) return c; const [col, ic, fg] = BLIPS[kind] || BLIPS.dot; c = canvas(px, px); const g = c.getContext('2d'), r = px / 2;
  if (kind === 'waypoint') drawPin(g, px); else { g.beginPath(); g.arc(r, r, r * (ic ? .98 : .62), 0, 7); g.fillStyle = INK; g.fill(); g.beginPath(); g.arc(r, r, r * (ic ? .84 : .44), 0, 7); g.fillStyle = col; g.fill(); if (ic) drawIcon(g, ic, r, r, px * .56, fg || '#fff'); }
  sprites.set(key, c); return c;
}
function drawPin(g, px) { drawIcon(g, 'pin', px / 2 + px * .02, px / 2 + px * .02, px, INK); g.save(); g.lineWidth = px * .14; g.restore(); g.beginPath(); g.arc(px / 2, px * .40, px * .17, 0, 7); g.fillStyle = CREAM; g.fill(); drawIcon(g, 'pin', px / 2, px / 2, px * .86, '#ff2f8e'); }
export function arrow(g, x, y, s, a) { g.save(); g.translate(x, y); g.rotate(a); g.beginPath(); g.moveTo(0, -s); g.lineTo(s * .74, s * .82); g.lineTo(0, s * .42); g.lineTo(-s * .74, s * .82); g.closePath(); g.lineJoin = 'round'; g.strokeStyle = INK; g.lineWidth = s * .52; g.stroke(); g.fillStyle = '#fff'; g.fill(); g.restore(); }
/** Traces the parts of a route [x, z, ...] that pass within r of cx, cz. */
export function trace(g, R, cx, cz, r) { g.beginPath(); let on = false; for (let i = 0, n = R.length - 2; i < n; i += 2) { const ax = R[i], az = R[i + 1], bx = R[i + 2], bz = R[i + 3], out = (ax < cx - r && bx < cx - r) || (ax > cx + r && bx > cx + r) || (az < cz - r && bz < cz - r) || (az > cz + r && bz > cz + r); if (out) { on = false; continue; } if (!on) { g.moveTo(ax, az); on = true; } g.lineTo(bx, bz); } }
export class Minimap {
  constructor(tiles, wm, zones = []) { this.t = tiles; this.wm = wm; this.zones = zones; this.near = []; this.nt = 0; this.pen = wm && Object.assign(Object.create(wm), { sp: new Map(), d: 1 }); this.sg = tiles.map.h.stations; this.c = document.createElement('canvas'); this.g = this.c.getContext('2d', { alpha: false }); this.ppm = 1.2; this.ay = .5; this.lag = 0; this.L = 1; this.w = this.h = 0; this.ms = 0; this.n = 0; this.st = tiles.map.h.stations.map((s) => tiles.metroAt(s.s)); }
  size(w, h, dpr) { const W = Math.round(w * dpr), H = Math.round(h * dpr); if (W === this.c.width && H === this.c.height) return; this.c.width = W; this.c.height = H; this.w = w; this.h = h; this.d = dpr; this.lag = 1; }
  draw(st, dt) {
    this.lag += dt; if (this.lag < (this.slow ? .045 : .0125) || !this.w) return; const el = Math.min(this.lag, .1); this.lag = 0; const t0 = performance.now();
    const g = this.g, d = this.d, W = this.c.width, H = this.c.height, wheels = st.mode === 'fly' || st.mode === 'drive' || st.mode === 'ride' || st.mode === 'metro', v = Math.abs(st.speed || 0), k = wheels ? clamp((v - 12) / 78, 0, 1) : 0, unit = this.w / 232, e = 1 - Math.exp(-el * 1.6);
    this.ppm += ((wheels ? .98 - k * .56 : 1.3) - this.ppm) * e; this.ay += ((wheels ? .60 + k * .1 : .5) - this.ay) * e;
    const s = this.ppm * unit * d, x = st.x, z = st.z, a = st.camYaw, ox = W / 2, oy = H * this.ay, c = Math.cos(a), q = Math.sin(a), want = Math.log2(s); if (want > this.L + .12 || want < this.L - 1.1) this.L = clamp(Math.ceil(want - .1), -1, 1);
    const L = this.L, TW = T / 2 ** L, R = Math.hypot(ox, Math.max(oy, H - oy)) / s, half = TW * .7072 * s;
    g.setTransform(1, 0, 0, 1, 0, 0); g.fillStyle = '#0d2023'; g.fillRect(0, 0, W, H); g.setTransform(s * c, s * q, -s * q, s * c, ox - s * (x * c - z * q), oy - s * (x * q + z * c));
    for (let i = Math.floor((x - R) / TW); i <= Math.floor((x + R) / TW); i++) for (let j = Math.floor((z - R) / TW); j <= Math.floor((z + R) / TW); j++) { const mx = (i + .5) * TW - x, mz = (j + .5) * TW - z, px = ox + s * (mx * c - mz * q), py = oy + s * (mx * q + mz * c); if (px < -half || px > W + half || py < -half || py > H + half) continue; this.t.draw(g, L, i, j); }
    // look ahead: ask for the square we are heading into
    if (wheels && v > 10) { const f = R + v * .6, ax = x - Math.sin(st.yaw) * f, az = z - Math.cos(st.yaw) * f; this.t.get(L, Math.floor(ax / TW), Math.floor(az / TW)); }
    const r = st.route; if (r && r.length > 3) { g.lineJoin = g.lineCap = 'round'; trace(g, r, x, z, R); g.strokeStyle = INK; g.lineWidth = 7.4 * d * unit / s; g.stroke(); g.strokeStyle = '#ff2f8e'; g.lineWidth = 4.6 * d * unit / s; g.stroke(); }
    const w = st.law; if (w && w.stars) this.law(g, w, s, d * unit);
    g.setTransform(1, 0, 0, 1, 0, 0); const bx0 = this.bx = [], foot = this.foot = (unit < .75 ? 15 : 20) * d; /* the strip with the area's name covers this much */ const P = (wx, wz, kind, px, edge) => { let bx = s * ((wx - x) * c - (wz - z) * q), by = s * ((wx - x) * q + (wz - z) * c); const m = px * .56, hx = W / 2 - m, up = oy - m, dn = H - foot - oy - m, over = Math.max(Math.abs(bx) / hx, by < 0 ? -by / up : by / dn); if (over > 1) { if (!edge) { if (over > 1 + px / Math.min(hx, up)) return; } else { bx /= over; by /= over; } } bx0.push([ox + bx, oy + by, px * .5, px * .5]); const S = mark(kind, px); g.drawImage(S, Math.round(ox + bx - px / 2), Math.round(oy + by - (kind === 'waypoint' && over <= 1 ? px * .92 : px / 2))); };
    const B = Math.round(21 * d * Math.max(unit, .8)); for (let i = 0; i < this.st.length; i++) P(this.st[i][0], this.st[i][1], 'metro', Math.round(B * .8), false);
    const b = st.blips; if (b) for (let i = 0; i < b.length; i++) { const o = b[i]; P(o.x, o.z, o.kind, o.kind === 'dot' ? Math.round(B * .7) : B, o.edge); } if (w && w.stars) { const p = Math.round(B * .92), q = Math.round(B * .5); for (let i = 0; i < w.units.length; i++) if (w.units[i].occ[0]) P(w.units[i].x, w.units[i].z, 'police', p, true); for (let i = 0; i < w.men.length; i++) if (w.men[i].st === 'cop') P(w.men[i].c.x, w.men[i].c.z, 'copdot', q, false); } if (w && w.call && w.call.p) P(w.call.p.c.x, w.call.p.c.z, 'caller', Math.round(B * .8), true); if (st.waypoint) P(st.waypoint.x, st.waypoint.z, 'waypoint', Math.round(B * 1.2), true);
    // north needle on the rim
    { const nx = q, ny = -c, m = 10 * d, t = Math.min((W / 2 - m) / (Math.abs(nx) + 1e-6), (ny < 0 ? oy - m : H - foot - oy - m) / (Math.abs(ny) + 1e-6)); const S = this.north || (this.north = this.needle(Math.round(17 * d))); g.drawImage(S, ox + nx * t - S.width / 2, oy + ny * t - S.height / 2); bx0.push([ox + nx * t, oy + ny * t, S.width / 2, S.height / 2]); }
    if (this.wm) this.names(g, st, s, c, q, ox, oy, R, unit, el);
    arrow(g, ox, oy, 8.6 * d * Math.max(unit, .85), a - st.yaw); this.ms += performance.now() - t0; this.n++;
  }
  /** Named roads with a place for the name every 130 m, where the road runs straight. */
  signs() { const W = this.wm, out = []; for (const r of W.roads) { if (r.len < 70) continue; const n = Math.max(1, Math.round(r.len / 130)), e = Math.min(40, r.len * .4); for (let i = 0; i < n; i++) { const m = r.len * (i + .5) / n, a = W.along(r, m - e), b = W.along(r, m + e), p = W.along(r, m); if (Math.hypot((a[0] + b[0]) / 2 - p[0], (a[1] + b[1]) / 2 - p[1]) < 5) out.push({ id: r.en + r.bn + i + '|' + (p[0] | 0), n: r.en || r.bn, bn: /^[\d০-৯]+$/.test(r.bn) ? 'রোড ' + r.bn : r.bn, en: r.bn ? '' : r.en, x: p[0], z: p[1], dir: Math.atan2(b[1] - a[1], b[0] - a[0]), v: 1 + r.k * .1, k: 'road', rk: r.k }); } } return out; }
  /** Which names lie near: the area's neighbours (out of the picture: at the rim, in their direction), metro stations, main roads. Asked twice a second; a name already shown keeps its place. */
  around(st, R, small, foot) {
    const old = new Map(this.near.map((o) => [o.id, o])), L = [], put = (o) => { const e = old.get(o.id); L.push(e ? Object.assign(e, o) : { ...o, a: 0, f: 0 }); }, inr = (x, z) => Math.abs(x - st.x) < R && Math.abs(z - st.z) < R, here = st.zone?.en, seen = new Set([here]);
    const far = (z) => Math.hypot(z[2] - st.x, z[3] - st.z) * (old.has('z' + z[0]) ? .85 : 1); let m = 0; for (const z of this.zones.filter((z) => z[4] > 0 && far(z) < R + 900).sort((a, b) => far(a) - far(b))) { if (seen.has(z[0])) continue; seen.add(z[0]); if (++m > 5) break; put({ id: 'z' + z[0], bn: z[1], en: z[0], x: z[2], z: z[3], v: m * .1, k: 'area' }); }
    for (let i = 0; i < this.st.length; i++) { const p = this.st[i], s = this.sg[i]; if (inr(p[0], p[1])) put({ id: 'm' + i, bn: s.b, en: s.n, x: p[0], z: p[1], v: .6, k: 'metro' }); }
    if (!small) for (const o of this.sign || (this.sign = this.signs())) if ((foot || o.rk < 4) && inr(o.x, o.z)) put(o); this.near = L;
  }
  /** Writes them, areas and stations upright however the map is turned, roads along the road. None over another, none over him, none cut off at the rim; they fade, so nothing flickers. */
  names(g, st, s, c, q, ox, oy, R, unit, el) {
    const d = this.d, W = this.c.width, H = this.c.height, small = unit < .75, foot = this.foot, N = this.pen; N.d = d; if ((this.nt -= el) < 0) { this.nt = .5; this.around(st, R, small, this.ppm > .8); }
    const u = clamp(unit, .82, 1.4), box = this.bx; box.push([ox, oy, (small ? 8 : 12) * d * u, (small ? 9 : 12) * d * u]); if (this.fps) box.push([(small ? 30 : 34) * d * u, H - foot - 13 * d * u, (small ? 30 : 34) * d * u, 13 * d * u]); let n = 0, na = 0; const roads = new Set(); this.near.sort((a, b) => (b.a > .3) - (a.a > .3) || a.v - b.v);
    for (const o of this.near) {
      const C = o.k === 'area' ? N.label(o.bn, o.en, Math.round((small ? 10.5 : 11.5) * u), '#ffe9b8') : o.k === 'metro' ? N.label(o.bn, o.en, Math.round(10.5 * u), '#8ff0c4') : N.label(o.bn, o.en, Math.round(10.5 * u), '#fff6e0'), dx = o.x - st.x, dz = o.z - st.z; let x = ox + s * (dx * c - dz * q), y = oy + s * (dx * q + dz * c) + (o.k === 'metro' ? 10 * d * u + C.height / 2 : 0), t = 0, own = null;
      if (o.k === 'area') { /* beyond the rim: slides along it */ const mx = W / 2 - C.width / 2 - 3 * d, up = oy - C.height * .4 - 3 * d, dn = H - foot - oy - C.height * .4 - 3 * d, over = Math.max(Math.abs(x - ox) / mx, y < oy ? (oy - y) / up : (y - oy) / dn); if (over > 1) { x = ox + (x - ox) / over; y = oy + (y - oy) / over; } if (na >= (small ? 2 : 3)) own = false; }
      if (o.k === 'road') { t = o.dir + st.camYaw; const k = Math.cos(t); if (o.f ? k > .12 : k < -.12) o.f = o.f ? 0 : 1; if (o.f) t += Math.PI; }
      const cs = Math.abs(Math.cos(t)), sn = Math.abs(Math.sin(t)), w = (C.width * cs + C.height * .8 * sn) / 2, h = (C.width * sn + C.height * .8 * cs) / 2, free = (x) => x - w > 2 * d && x + w < W - 2 * d && y - h > 2 * d && y + h < H - foot && !box.some((b) => Math.abs(b[0] - x) < b[2] + w && Math.abs(b[1] - y) < b[3] + h);
      let on = own !== false && n < (small ? 3 : 7) && !(o.k === 'road' && roads.has(o.n)) && free(x);
      if (o.k === 'area') { /* no room: a little to the side, where it was last time first */ if (!on && own !== false) for (const j of [o.j || 0, .16, -.16, .3, -.3, .44, -.44]) { const v = clamp(x + j * W, w + 3 * d, W - w - 3 * d); if (free(v)) { on = true; o.j = j; x = v; break; } } if (o.a > .05) x = o.lx += (x - o.lx) * Math.min(1, el * 9); else o.lx = x; }
      if (on) { n++; box.push([x, y, w, h]); if (o.k === 'road') roads.add(o.n); else if (o.k === 'area') na++; } o.a = clamp(o.a + (on ? el * 4 : -el * 7), 0, 1); if (o.a < .02) continue;
      g.globalAlpha = o.a; if (t) { g.setTransform(Math.cos(t), Math.sin(t), -Math.sin(t), Math.cos(t), x, y); g.drawImage(C, -C.width / 2, -C.height / 2); g.setTransform(1, 0, 0, 1, 0, 0); } else g.drawImage(C, Math.round(x - C.width / 2), Math.round(y - C.height / 2));
    } g.globalAlpha = 1; this.shown = n;
  }
  /** The law: the circle they are searching, and which way each of them looks. */
  law(g, w, s, u) {
    this.lt = (this.lt || 0) + .016; const L = w.last, r = w.rad; if (r && !w.seen) { g.beginPath(); g.arc(L.x, L.z, r, 0, 6.2832); g.fillStyle = 'rgba(61,109,242,.24)'; g.fill(); g.strokeStyle = Math.sin(this.lt * 7) > 0 ? '#8fb0ff' : '#3d6df2'; g.lineWidth = 2.6 * u / s; g.stroke(); }
    g.fillStyle = w.seen ? 'rgba(255,82,66,.42)' : 'rgba(143,176,255,.42)'; const R = Math.min(34, 46 * u / s); for (let k = 0; k < 2; k++) { const A = k ? w.men : w.units; for (let i = 0; i < A.length; i++) { const b = k ? A[i].c : A[i]; if (k ? A[i].st !== 'cop' : !b.occ[0]) continue; const a = -b.yaw - 1.5708, q = k ? R * .7 : R; g.beginPath(); g.moveTo(b.x, b.z); g.arc(b.x, b.z, q, a - .62, a + .62); g.fill(); } }
  }
  needle(px) { const c = canvas(px, px), g = c.getContext('2d'), r = px / 2; g.beginPath(); g.arc(r, r, r, 0, 7); g.fillStyle = INK; g.fill(); g.beginPath(); g.arc(r, r, r * .82, 0, 7); g.fillStyle = '#d8302a'; g.fill(); g.fillStyle = '#fff'; g.font = `800 ${px * .8}px "Anek Bangla",sans-serif`; g.textAlign = 'center'; g.textBaseline = 'alphabetic'; g.fillText('N', r, r + px * .265); return c; }
}
