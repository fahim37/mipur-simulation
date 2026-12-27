// Vehicles of the player's own: Ostad sells them, they wait on the open ground beside his workshop, stay in the save and come back whole when they are lost or wrecked. His boy brings one when it is asked for on the phone.
// Kept in the save as more.crime.yard = { own: { motorbike: paint, ... }, out: type of the one he drove last }; a save without it simply owns none.
import { L, at, hyp } from './crime_kit.js';
/** What a story or a side job brings is 150 to 400 taka a minute, so: ten minutes, twenty, the better part of an hour, more than an hour. */
export const STOCK = [
  { type: 'motorbike', paint: 0x2566c4, price: 2500, icon: 'bike', col: '#2566c4', bn: 'নীল মোটরসাইকেল', name: 'Blue motorbike', desc: L('জ্যামের ফাঁক গলে যায়', 'Slips through every jam') },
  { type: 'cng', paint: 0, price: 4500, icon: 'cng', col: '#2f9e4f', bn: 'নিজের সিএনজি', name: 'Your own CNG', desc: L('যাত্রী তুললে দাম উঠে আসে', 'Pays for itself with fares') },
  { type: 'suv', paint: 0x2f6b41, price: 9500, icon: 'car', col: '#2f6b41', bn: 'সবুজ জিপ', name: 'Green SUV', desc: L('ধাক্কা দিলে অন্যটা সরে', 'In a crash the other one moves') },
  { type: 'sports', paint: 0xe2662a, price: 21000, icon: 'car', col: '#e2662a', bn: 'কমলা স্পোর্টস কার', name: 'Orange sports car', desc: L('ওস্তাদ নিজেও চালাতে ভয় পায়', 'Even Ostad is afraid to drive it') },
];
const SLOT = [9.6, 11.5, 14.1, 17.1], DEEP = -1.5, HOME = 260, O = {}, S = Object.fromEntries(STOCK.map((q, i) => [q.type, { ...q, i }]));
export class Yard {
  constructor(shop) { this.G = shop; this.g = shop.g; this.C = shop.C; this.b = {}; this.marks = []; this.t = 0; this.first = true; this.callT = 0; }
  get sv() { return this.C.sv.yard; }
  has(type) { return this.sv?.own?.[type] !== undefined; }
  get list() { return STOCK.filter((q) => this.has(q.type)); }
  /** Where number i stands: beside the workshop, nose to the road. */
  slot(i) { const q = this.G.q; at(q, SLOT[i], DEEP, O); return { x: O.x, z: O.z, yaw: q.yaw + Math.PI }; }
  put(type, x, z, yaw) { const g = this.g, p = this.sv.own[type], b = g.cars.add(type, x, z, yaw, p ? { fleet: { paint: p } } : {}); return this.take(b, type); }
  take(b, type) { b.owned = type; b.keep = b.asleep = true; b.stolen = false; return (this.b[type] = b); }
  /** True while the player sits in one of his own on the selling side: nobody buys that. */
  step(d, dt) {
    const g = this.g, P = g.player, sv = this.sv; if (!sv?.own) return false;
    if (this.first) { this.first = false; const m = g.mine; if (m && !m.dead && !m.owned && m.type === sv.out && this.has(m.type)) this.take(m, m.type); } /* the one beside him when the game was saved */
    sv.out = g.mine && !g.mine.dead && g.mine.owned || 0;
    if ((this.t -= dt) < 0) { this.t = 0.4;
      for (const q of STOCK) { if (!this.has(q.type)) continue; let b = this.b[q.type]; if (b?.dead) b = this.b[q.type] = null; const his = b && (b === P.car || b.mission);
        if (b && !his) { const far = hyp(b.x - P.x, b.z - P.z); if (far > (b.hp <= 0 ? 60 : HOME)) { if (g.mine === b) g.mine = null; g.cars.remove(b); b = this.b[q.type] = null; } else b.keep = true; }
        if (b) { sv.own[q.type] = b.h.paint || 0; if (b === P.car && g.called === b) g.called = null; continue; }
        if (d < 130) { const s = this.slot(S[q.type].i), n = g.cars.list.find((c) => !c.owned && hyp(c.x - s.x, c.z - s.z) < c.rad + 1.2); if (hyp(s.x - P.x, s.z - P.z) < 3.5) continue; if (n) { if (n.keep || n.mission || n === P.car || n === g.mine) continue; g.cars.remove(n); } this.put(q.type, s.x, s.z, s.yaw); } } }
    this.marks.length = 0; for (const q of STOCK) if (this.has(q.type)) { const b = this.b[q.type], m = (S[q.type].mark ||= { x: 0, z: 0, kind: 'mine', edge: false, label: L(q.bn, q.name) }), s = b || this.slot(S[q.type].i); if (b && b === P.car) continue; m.x = s.x; m.z = s.z; this.marks.push(m); g.blips.push(m); }
    const b = P.st === 'drive' ? P.car : null; if (!b?.owned || d > 45 || this.G.busy || this.G.bay(b) !== 'sell') return false;
    if (Math.abs(P.speed) < 1.6 && b.hp < 92) this.C.offer(L('ঠিক করে দাও: ফ্রি', 'Repair it: free'), () => this.fix(b), 3); return true;
  }
  fix(b) { const g = this.g; this.G.work(b, 'fix', 2.1); g.locked = true; b.vx = b.vz = b.speed = 0; g.after(1.9, () => { g.locked = false; }); b.hp = 100; b.wreck = b.flat = false; b.h.damage = 0; b.h.hit[3] = 0; g.sfx('car_start', b, 0.6); this.G.say('নিজের গাড়ি, নিজের ভাইয়ের মতো। যাও, ফ্রি।', 'Your own car, like your own brother. Go, no charge.'); g.persist?.(); }
  // ---------------------------------------------------------------- the shop
  shop() { const g = this.g; g.input.free = true; document.exitPointerLock?.(); g.ui.open('shop', { title: L('ওস্তাদের গাড়ি', "Ostad's vehicles"), icon: 'wrench', items: STOCK.map((q) => ({ ...q, id: 'own_' + q.type, en: q.name, owned: this.has(q.type), act: (i) => this.buy(i) })), note: L('কিনলে উঠানে থাকে, ফোনেও ডাকা যায়।', 'It waits in my yard, or call it by phone.') }); }
  buy(i) { const g = this.g, P = g.player; if (P.money < i.price || this.has(i.type)) return false; P.money -= i.price; g.stat('spent', i.price); (this.C.sv.yard ||= { own: {}, out: 0 }).own[i.type] = i.paint; this.first = false; this.t = 0; if (this.G.boss) g.cast.owe(this.G.boss, 'salam'); const s = this.slot(S[i.type].i); g.sfx('car_start', { x: s.x, y: 0, z: s.z }, 0.7); g.persist?.(); return { ok: true, owned: true, msg: L('তোমার হলো! ডান পাশে দাঁড়ানো।', 'Yours! It stands on the right.') }; }
  // ---------------------------------------------------------------- the phone
  rides() { return this.list.map((q) => ({ id: 'own_' + q.type, icon: q.icon, col: q.col, bn: q.bn, en: q.name, note: L('ওস্তাদের ছেলে দিয়ে যাবে', "Ostad's boy brings it") })); }
  /** false: not one of his. Otherwise what to tell him: { ok, bn, en }. spot: finds a place at the kerb. */
  call(id, spot) {
    const g = this.g, P = g.player, type = id.slice(4); if (!id.startsWith('own_') || !this.has(type)) return false; const no = (bn, en) => ({ ok: false, bn, en }), b = this.b[type]; if (g.police.stars) return no('আগে পুলিশ খসাও', 'Lose the police first'); if (P.car === b && b) return no('তুমি তো এটাতেই বসা', 'You are sitting in it'); if (b?.mission) return no('ওটা এখন কাজে লাগছে', 'It is needed for the job'); if (this.callT > g.time) return no('ছেলেটা এখনও রাস্তায়', 'The boy is still on his way');
    this.callT = g.time + 40; g.after(4, () => { const s = P.dead ? null : spot(type); if (!s) return; const o = this.b[type]; if (o === P.car && o || o?.mission) return; if (o && !o.dead) { if (g.mine === o) g.mine = null; g.cars.remove(o); } const n = this.put(type, s.x, s.z, s.yaw); g.audio?.horn(n.s[6], n.x, 1, n.z, 0.4); g.called = n; }); return { ok: true };
  }
}
