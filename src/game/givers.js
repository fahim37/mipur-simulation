// The people of the jobs: whoever gives one stands beside its circle, turns to the player, talks and points while his lines run; whoever gets something comes for it. And the things that go from hand to hand: tea flasks, parcels, the lunch box, a file, the bag.
// Nothing here decides anything: missions.js and story.js count and pay as before, and everything goes on when somebody has been knocked down or a hand was not free. Ways in and out of vehicles are cast.js.
import { R, ok, face, clip, walk, hyp, cl, pick, free, Prop, piece, P0 } from './crime_kit.js'; import { K, mat } from '../world/kit.js';
import { isBus } from './buswork.js';
const CLERK = 'স্টেশনের ভাই', O = {}, V = [0, 0, 0], S = { scale: 1 }, UN = 'রঙ্গিলা চাচা', OST = 'ওস্তাদ', TEA = 'চা মামা', sm = (a, b, x) => { x = cl((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); }, wrap = (a) => a - Math.PI * 2 * Math.round(a / (Math.PI * 2));
/** Who he is: figure and the number of his face and clothes, so that he is the same man every time. */
const WHO = { 'বাবুর্চি': ['labourer', 41], 'জামাই': ['man_panjabi', 12], 'হেলপার': ['man_tee', 23], 'কিস্তি স্যার': ['office', 7], 'পাড়ার ভাই': ['man_tee', 58], 'বরের মামা': ['man_panjabi', 91], 'বাসের মালিক': ['man_shirt', 34], 'ডাক্তার আপা': ['woman_salwar', 15], 'অফিস ভাই': ['office', 66], 'ভেকু ওস্তাদ': ['labourer', 77], 'বাড়িওয়ালা': ['old_man', 5], [OST]: ['labourer', 29] };
/** A calm person may be moved by his words, somebody with his hands up may not. */
const CALM = new Set(['idle', 'idle2', 'idleB', 'idleF', 'talk', 'watch', 'phone', 'tea', 'laugh', 'laughpt', 'wave', 'point', 'salam', 'vend', 'clap', 'cheer', 'film', 'give']);
const pl = (c, o = {}) => mat(14, c, { dirt: 0.1, ...o }), STEEL = pl('#b9c0c2', { rough: 0.45, metal: 0.6 });
/** Origin: the bottom; the handle is HANG above it. */
const THING = {
  flask: [0.36, (u, i = 0) => { u.setMat(pl(['#c8322c', '#1c7a5a', '#2a5fae'][i % 3], { rough: 0.45 })); u.cyl(0, 0, 0, 0.058, 0.058, 0.24, 11, ''); u.setMat(STEEL); u.cyl(0, 0.24, 0, 0.05, 0.045, 0.06, 10, 't'); u.cyl(0, 0, 0, 0.06, 0.06, 0.015, 11, ''); u.setMat(pl('#22262a')); u.rod([-0.045, 0.27, 0], [-0.04, 0.355, 0], 0.007, 5); u.rod([0.045, 0.27, 0], [0.04, 0.355, 0], 0.007, 5); u.rod([-0.045, 0.355, 0], [0.045, 0.355, 0], 0.009, 6); }],
  parcel: [0.24, (u) => { u.setMat(pl('#e9e2d0', { rough: 1.2 })); u.box(-0.09, 0, -0.07, 0.09, 0.11, 0.07); u.setMat(pl('#c8322c')); u.box(-0.091, 0.04, -0.071, 0.091, 0.07, 0.071, 'xXzZ'); u.setMat(pl('#f4f4f0', { rough: 0.6 })); for (const e of [-1, 1]) { u.rod([e * 0.07, 0.11, 0], [e * 0.022, 0.235, 0], 0.006, 5); } u.rod([-0.024, 0.236, 0], [0.024, 0.236, 0], 0.008, 5); }],
  lunch: [0.33, (u) => { u.setMat(STEEL); for (const y of [0, 0.075, 0.15]) { u.cyl(0, y, 0, 0.07, 0.07, 0.068, 13, ''); u.cyl(0, y + 0.068, 0, 0.073, 0.073, 0.008, 13, 't'); } u.lathe(0, 0.224, 0, [[0.072, 0], [0.06, 0.014], [0.001, 0.022]], 12); u.setMat(pl('#8e979a', { metal: 0.6, rough: 0.5 })); for (const e of [-1, 1]) { u.rod([e * 0.078, 0.01, 0], [e * 0.078, 0.26, 0], 0.006, 5); u.rod([e * 0.078, 0.26, 0], [e * 0.04, 0.325, 0], 0.006, 5); } u.rod([-0.042, 0.325, 0], [0.042, 0.325, 0], 0.009, 6); }],
  file: [0.3, (u) => { u.setMat(pl('#2c6f9e', { rough: 0.9 })); u.box(-0.12, 0, -0.012, 0.12, 0.31, 0.012); u.setMat(pl('#f2efe4')); u.box(-0.112, 0.008, -0.008, 0.124, 0.302, 0.008); u.setMat(pl('#c8322c')); u.box(-0.02, -0.001, -0.014, 0, 0.311, 0.014); }],
  sweets: [0.32, (u) => { u.setMat(pl('#d9453a', { rough: 1.1 })); u.box(-0.13, 0, -0.08, 0.13, 0.22, 0.08); u.setMat(pl('#f3c33a')); u.box(-0.131, 0.07, -0.081, 0.131, 0.15, 0.081, 'xXzZ'); u.setMat(pl('#e8dcc0')); for (const e of [-0.05, 0.05]) { u.rod([-0.05, 0.22, e], [-0.035, 0.315, 0], 0.006, 5); u.rod([0.05, 0.22, e], [0.035, 0.315, 0], 0.006, 5); } u.rod([-0.04, 0.316, 0], [0.04, 0.316, 0], 0.008, 5); u.setMat(pl('#8fae7a')); u.box(-0.07, 0.2, -0.03, 0.02, 0.25, 0.03); }],
  cash: [0.03, (u) => { for (let i = 0; i < 3; i++) { u.setMat(pl(['#7fa884', '#8f7fa8', '#7fa884'][i])); u.box(-0.065, i * 0.013, -0.031, 0.065, i * 0.013 + 0.011, 0.031); } u.setMat(pl('#e6d9a8')); u.box(-0.012, -0.001, -0.032, 0.012, 0.04, 0.032); }],
  ring: [0.012, (u) => { u.setMat(pl('#d9a02c', { rough: 0.35, metal: 0.8 })); u.push(); u.translate(0, 0.04, 0); u.rotX(Math.PI / 2); u.lathe(0, 0, 0, [[0.032, -0.006], [0.039, 0], [0.032, 0.006], [0.027, 0], [0.032, -0.006]], 14); u.pop(); }],
};
export const HANG = Object.fromEntries(Object.entries(THING).map(([k, v]) => [k, v[0]]));
export const thing = (g, k, i = 0) => new Prop(g, piece(g, (u) => THING[k][1](u, i)));
/** Several of them in one hand or on one seat: parts 1.. are the single ones, the first is what holds them. */
const LOAD = { flask: { n: 3, hang: 0.46, at: (i) => [(i - 1) * 0.135, 0.02, 0], frame: (u) => { u.setMat(STEEL); for (const z of [-0.075, 0.075]) { u.rod([-0.21, 0.02, z], [0.21, 0.02, z], 0.006, 5); u.rod([-0.21, 0.16, z], [0.21, 0.16, z], 0.006, 5); } for (const x of [-0.21, 0.21]) { u.rod([x, 0.01, -0.075], [x, 0.16, -0.075], 0.006, 5); u.rod([x, 0.01, 0.075], [x, 0.16, 0.075], 0.006, 5); u.rod([x, 0.16, 0], [x * 0.3, 0.46, 0], 0.007, 5); u.rod([x, 0.02, -0.075], [x, 0.02, 0.075], 0.006, 5); u.rod([x, 0.16, -0.075], [x, 0.16, 0.075], 0.006, 5); } u.rod([-0.065, 0.46, 0], [0.065, 0.46, 0], 0.01, 6); } },
  parcel: { n: 5, hang: 0.5, at: (i) => [i < 4 ? (i & 1 ? 0.095 : -0.095) : 0, i < 4 ? (i >> 1) * 0.125 + 0.015 : 0.265, 0], frame: (u) => { u.setMat(pl('#e0752a', { rough: 0.8 })); u.box(-0.2, 0, -0.085, 0.2, 0.014, 0.085); for (const z of [-0.085, 0.085]) u.box(-0.2, 0, z - 0.004, 0.2, 0.09, z + 0.004); u.setMat(pl('#2a2d30')); for (const e of [-1, 1]) u.rod([e * 0.19, 0.05, 0], [e * 0.06, 0.5, 0], 0.008, 5); u.rod([-0.062, 0.5, 0], [0.062, 0.5, 0], 0.011, 6); } } };
const load = (g, k) => { const L = LOAD[k], parts = [piece(g, L.frame)]; for (let i = 0; i < L.n; i++) { const m = piece(g, (u) => THING[k][1](u, i)), a = L.at(i); m.position.set(...a); parts.push(m); } const p = new Prop(g, ...parts); p.kind = k; p.left = L.n; return p; };
/** What a job is about: load: goods for its stops; box: one thing that is carried. */
const JOB = { tea: { load: 'flask' }, biryani: { load: 'parcel' } }, GETS = ['man_shirt', 'woman_salwar', 'labourer', 'old_man', 'office', 'woman_kurti', 'man_tee'];
export class Givers {
  constructor(g, J) { this.g = g; this.J = J; this.now = null; this.said = null; this.tasks = []; this.held = null; this.goods = null; this.rec = null; this.gone = []; this.bench = []; }
  // ================================================================ who is it
  /** The person of this name who already lives somewhere: Uncle, Ostad, the men at the counters. */
  known(n) { const C = this.J.crime, k = C.clerks || {}, st = C.story.v; return n === UN ? C.garage.unc : n === OST ? C.garage.boss : n === 'হার্ডওয়্যার মামা' ? k.gun1?.p : n === 'মিষ্টির চাচা' ? k.sweet?.p : n === 'জুয়েলার চাচা' ? k.gold?.p : n === 'লাইট বাবু' ? st.sur || null : n === 'গার্ড' && !C.heist?.on ? C.heist?.who('guard')?.p || null : null; }
  /** The one who speaks: a person of peds.js, or { c } for the man of the tea stall. */
  who(n) { if (n === TEA) { const m = this.J.P.tea.stall?.mama; return m ? { c: m, st: 'act', stall: true } : null; } const w = this.now; if (w && w.who === n && ok(w.p)) return w.p; const p = this.known(n), P = this.g.player; return p && ok(p) && p.c && hyp(p.c.x - P.x, p.c.z - P.z) < 16 ? p : null; }
  /** Free ground beside a point: r metres off, best on the side of the footpath. */
  room(q, r = 1.25, not) { const g = this.g, W = g.world, a = Math.atan2(q.x - q.rx, q.z - q.rz); for (const l of [r, r + 0.5, r + 1.1]) for (let i = 0; i < 13; i++) { const b = a + (i & 1 ? 1 : -1) * (i + 1 >> 1) * 0.5, x = q.x + Math.sin(b) * l, z = q.z + Math.cos(b) * l; P0.x = x; P0.z = z; const k = W.kind(x, z); if (k === 15 || k === 1 || k === 0 || W.push(P0, 0.3, 0.3, 1.4) && hyp(P0.x - x, P0.z - z) > 0.06 || !g.bodies.free(x, z, 0, 0.35) || not && hyp(x - not.x, z - not.z) < 0.8 || g.world.ray(q.x, q.z, Math.sin(b), Math.cos(b), l, 1) < l - 0.1) continue; return [x, z]; } return null; }
  make(q, model, seed, c, r, not) { const g = this.g, s = this.room(q, r, not); if (!s) return null; const p = g.jobs.fun.actor(s[0], s[1], model, c, 0); if (!p) return null; p.c.x = s[0]; p.c.z = s[1]; p.c.y = g.world.height(s[0], s[1], 0.6, 0.5); if (seed) { const cr = g.people.crowd, l = cr.dress(model, seed); p.c.seed = seed; p.c.scale = l.scale; cr.paint(p.c, l); } face(p, q.x, q.z); return p; }
  /** He is needed at this circle. */
  bring(n, q) { const w = this.now; if (w && w.who === n && w.q === q && ok(w.p)) return w.p; if (!WHO[n] || this.known(n) && n !== OST || n === OST && hyp(q.x - this.J.P.uncle.x, q.z - this.J.P.uncle.z) < 25) return null; if (w) this.dismiss(); const p = this.make(q, ...WHO[n], 'idle2'); if (p) this.now = { p, who: n, q, t: 3, hi: false }; return p; }
  /** Back into the life of the street. */
  let(p) { if (!p || p.gone || p.dead) return; p.led = false; if (p.hold) { p.hold.prop.drop(); p.hold = null; } if (p.st === 'act') free(this.g, p); p.keep = false; }
  /** The giver himself goes on as a passenger (groom, uncle of the groom). */
  lend() { const w = this.now; if (!w || !ok(w.p) || w.p.st !== 'act') return null; this.now = null; w.p.led = false; return w.p; }
  dismiss() { const w = this.now; if (!w) return; this.now = null; this.let(w.p); if (w.mate) this.let(w.mate); }
  // ================================================================ between jobs
  /** Beside every circle that is offered and near enough to be seen there is somebody. One person, no more. */
  ambient(dt) {
    const g = this.g, J = this.J, P = g.player, w = this.now; let best = null, m = 46; if (J.idling && P.y < 4) for (const o of J.open()) { if (o.open) continue; const s = o.steps[0], q = J.P[o.at]; if (s?.t !== 'talk' || !q) continue; const d = hyp(P.x - q.x, P.z - q.z); if (d < m - 0.01) { m = d; best = [s.who, q, o]; } }
    if (w) { const d = hyp(P.x - w.q.x, P.z - w.q.z); if (!ok(w.p) || w.p.st !== 'act') { this.rest = g.time + 25; w.p.led = false; if (w.p.st === 'act') this.let(w.p); else w.p.keep = false; this.now = null; return; } if (d > 60 || best && (best[0] !== w.who || best[1] !== w.q) && !(w.after > 0) || !best && !(w.after > 0) && J.idling) { this.dismiss(); return; } if (w.after > 0) w.after -= dt; this.stand(w, dt); return; }
    if (best && WHO[best[0]] && !((this.rest || 0) > g.time) && (m > 14 || g.time < 5 || (this.near = (this.near || 0) + dt) > 0.2)) { this.near = 0; const q = best[1]; if (g.world.kind(q.x, q.z)) this.bring(best[0], q) || (this.rest = g.time + 4); }
  }
  /** He waits: looks about, and greets whoever comes. */
  stand(w, dt) { const g = this.g, P = g.player, p = w.p, d = hyp(P.x - p.c.x, P.z - p.c.z); if (p.led || this.said?.p === p) return; if (d < 13) { face(p, P.x, P.z, Math.min(1, dt * 4)); if (!w.hi) { w.hi = true; clip(p, 'wave'); w.t = 2.4; } } else if (d > 28) w.hi = false; if ((w.t -= dt) < 0) { w.t = 5 + R() * 5; clip(p, d < 13 ? 'idle2' : pick(['idle2', 'phone', 'idle'])); } }
  // ================================================================ a talk
  /** The talk step begins. */
  talk(s, m) {
    const g = this.g, J = this.J, P = g.player, q = J.P[m.at], n = s.who; let p = this.who(n); if (!p && q && hyp(P.x - q.x, P.z - q.z) < 12) p = this.bring(n, q); this.said = null; this.sp = { n, m, k: 0 }; if (P.st === 'foot' && g.arms && g.arms.cur !== 'fist' && !g.police.stars) g.arms.select('fist'); /* one does not talk to him with a pistol in the hand */
    if (!p && n === OST) { const b = J.crime.garage.boss; if (ok(b)) p = b; } if (n === OST && p && p === J.crime.garage.boss) this.lead(p, () => P, 1.5, null, 9);
    if (m.id === 'ambulance' && this.now?.p === p && !this.now.mate) { const a = this.make(q, 'old_man', 63, 'belly', 1.5, p.c); if (a) { this.now.mate = a; face(a, P.x, P.z); } }
    if (this.held?.kind === 'lunch' && p && J.i > 0) { const h = this.held; this.held = null; this.pass({ from: 'me', to: p, prop: h.prop, hang: h.hang, max: 4 }); }
    if (P.st === 'foot' && J.i === 0 && p) { P.hero.play('salam', { layer: 'upper', fade: 0.12 }); } if (this.goods?.id !== m.id) this.unload(); if (JOB[m.id]?.load && J.i === 0) { this.goods = { id: m.id, prop: load(g, JOB[m.id].load), kind: JOB[m.id].load, b: null, st: 'wait' }; }
  }
  /** He says one line, sec long. last: the last one of this step. */
  line(n, text, sec, last) { const p = this.who(n); if (this.sp?.m.id === 'pure' && this.J.i > 0 && !this.sp.k++ && p && ok(p) && p.st === 'act' && !p.led) { /* he looks at the ring */ clip(p, 'inspect'); p.led = 'pass'; this.said = { p, t: sec, pt: 0 }; this.J.crime.garage.uT = sec + 2; this.tasks.push({ k: 'look', p, B: thing(this.g, 'ring'), t: 0 }); } else this.speak(p, text, sec); if (last && this.goods?.st === 'wait') this.serve(p, sec); }
  /** Lines of crime_kit's Talk come here as well. n: the name. */
  spoke(n, text, sec) { if (n === 'আমি') { const P = this.g.player, A = this.g.arms; if (P.st === 'foot' && !P.dead && !P.hold && !P.grab && !A?.aiming && (P.speed || 0) < 1 && !P.hero.up && !this.busyMe) P.hero.play('talk', { layer: 'upper', fade: 0.25, sec: Math.max(0.8, sec - 0.5), from: R() * 2.5 }); return; } this.speak(this.who(n), text, sec); }
  speak(p, text, sec) {
    const g = this.g, C = this.J.crime; if (!p || !p.c || p.st !== 'act' || p.en || p.led === 'pass' || !CALM.has(p.c.clip) && p.c.clip !== 'walk') return; const c = p.c, two = this.said?.p === p || this.said?.p?.c === c; if (p === C.garage.unc) C.garage.uT = sec + 1.5; if (p === C.garage.boss) C.garage.cT = sec + 1.5; for (const k in C.clerks) if (C.clerks[k]?.p === p) C.clerks[k].t = sec + 1.5;
    this.said = { p, t: sec, pt: /ওই|যা[।,!]|যাও|ডিওএইচএস|পাশে/.test(text) ? 0.5 + R() * 0.6 : 0 }; if (!p.led) { if (!two || c.clip !== 'talk') { const w = /!/.test(text) && R() < 0.25; clip(p, w && !p.stall ? 'angry' : 'talk'); } c.rate = 1; }
  }
  // ================================================================ things
  /** The man of the stall puts the flasks on the counter, any other holds the goods out: he takes them. */
  serve(p, sec = 3) {
    const g = this.g, G = this.goods, B = G.prop, hang = LOAD[G.kind].hang; if (!p) return; G.st = 'give'; if (p.stall) { const s = this.J.P.tea.stall, T = g.tea || this.J.tea, a = T.w(s, 0.1, 0.40, {}), y = s.y + 0.92; clip(p, 'give'); this.tasks.push({ k: 'lay', p, B, hang, x: a.x, y, z: a.z, yaw: s.yaw, t: 0 }); } else { p.hold = { prop: B, hang }; this.pass({ from: p, to: 'me', prop: B, hang, wait: cl(sec - 1.9, 0.5, 2.6), done: () => { if (this.goods === G) { G.st = 'mine'; this.held = null; } } }); }
  }
  /** From hand to hand. from, to: a person or 'me'. The person steps up, both look at each other and reach out, in the middle it changes hands. done always comes. */
  pass(o) { const t = { k: 'pass', t: 0, ph: 'near', ...o }; const p = o.from === 'me' ? o.to : o.from; t.p = p; if (p.st === 'act') p.led = 'pass'; this.tasks.push(t); return t; }
  /** Goes to a point that may move, r metres before it. */
  lead(p, to, r, done, max = 7, v = 1.7) { if (!p) return; p.led = true; const t = { k: 'lead', p, to, r, done, max, v, t: 0 }; this.tasks.push(t); return t; }
  /** Puts a prop into the player's hand; the left one when the right holds a gun. */
  inHand(B, hang) { const P = this.g.player, A = this.g.arms, o = P.hero.socket(A && A.cur !== 'fist' ? 'handL' : 'handR'); o.updateWorldMatrix(true, false); const e = o.matrixWorld.elements; B.at(e[12], e[13] - hang, e[14], P.yaw + Math.PI / 2); }
  /** Beside the driver's door on his side, or in front of him when he is on foot. */
  before(p, r, o) { const P = this.g.player, b = P.car; if (b) { const s = Math.sin(b.yaw), c = Math.cos(b.yaw), dx = p.c.x - b.x, dz = p.c.z - b.z, e = dx * c - dz * s > 0 ? 1 : -1, z = b.M.seats[0]?.z || 0, l = b.M.wid / 2 + 0.45; o.x = b.x + e * l * c + z * s; o.z = b.z - e * l * s + z * c; o.r = 0.12; o.fx = b.x + z * s; o.fz = b.z + z * c; } else { o.x = P.x; o.z = P.z; o.r = r; o.fx = P.x; o.fz = P.z; } return o; }
  task(t, dt) {
    const g = this.g, P = g.player, H = this.J.hands, p = t.p, c = p?.c; t.t += dt; const fine = p && (p.stall ? !!this.J.P.tea.stall?.mama : ok(p) && p.st === 'act');
    if (t.k === 'toss') return this.toss(t, dt); if (t.k === 'reach') { if (!fine) return true; face(p, P.x, P.z, Math.min(1, dt * 6)); const q = H.on; if (q?.k === 'unsling' && q.ph === 'act' && q.t > 0.83 * (q.M.pass / 1.2) && !t.on) { t.on = true; clip(p, 'give'); p.c.phase = 0; } if (!q || t.t > 9) { if (p.led === 'pass') p.led = false; return true; } return false; }
    if (t.k === 'look') { if (!fine || t.t > 3.1) { t.B.drop(); if (p) p.led = false; if (fine) clip(p, 'talk'); return true; } face(p, P.x, P.z, Math.min(1, dt * 5)); if (t.t > 0.35) { H.fist(c, 0, V); t.B.at(V[0], V[1] + 0.02, V[2], c.yaw + Math.sin(t.t * 3) * 0.6); } return false; }
    if (t.k === 'down') { /* it hangs in his fist for a moment, then he bends and puts it down */ if (!fine) { t.B.drop(); return true; } p.led = 'pass'; if (t.t < 0.7) { H.carry(p, t.B, 0, 0.32); return false; } if (!t.f) { clip(p, 'setdown'); const s = Math.sin(c.yaw), k = Math.cos(c.yaw), x = c.x + 0.05 * k - 0.5 * s, z = c.z - 0.05 * s - 0.5 * k; t.f = [x, g.world.height(x, z, c.y + 0.6), z]; t.b0 = [...t.B.c]; } const v = sm(0.7, 1.44, t.t), b = t.b0; t.B.at(b[0] + (t.f[0] - b[0]) * v, b[1] + (t.f[1] - b[1]) * v, b[2] + (t.f[2] - b[2]) * v, b[3], b[4] * (1 - v), b[5] * (1 - v)); if (t.t < 2.05) return false; p.led = false; if (p.c.clip === 'setdown') clip(p, 'idle2'); this.lies?.drop(); this.lies = t.B; return true; }
    if (t.k === 'lead') { if (!fine) return true; const q = t.to(); face(p, q.x, q.z, Math.min(1, dt * 8)); const d = hyp(q.x - c.x, q.z - c.z); if (d < t.r || t.t > t.max) { p.led = false; clip(p, 'idle2'); if (this.said?.p === p) clip(p, 'talk'); t.done?.(); return true; } walk(g, p, q.x, q.z, t.v, dt); return false; }
    if (t.k === 'lay') { const u = cl((t.t - 0.5) / 0.4, 0, 1); if (!fine || t.t > 14 || this.goods?.prop !== t.B || P.car) return true; if (H.on?.prop === t.B) return false; if (u < 1) { H.fist(c, 0, V); const y = V[1] - t.hang; t.B.at(V[0] + (t.x - V[0]) * u, y + (t.y - y) * u + Math.sin(u * Math.PI) * 0.05, V[2] + (t.z - V[2]) * u, t.yaw); } else { t.B.at(t.x, t.y, t.z, t.yaw); if (P.st === 'foot' && hyp(P.x - t.x, P.z - t.z) < 2.2) H.take({ prop: t.B, way: 'gun', hang: t.hang, at: (o) => { o[0] = t.x; o[1] = t.y + t.hang; o[2] = t.z; }, done: () => { this.goods && (this.goods.st = 'mine'); } }); } return this.goods.st === 'mine'; }
    // from hand to hand
    const end = (yes) => { if (p && !p.gone) { p.led = false; if (p.st === 'act') clip(p, yes && t.to !== 'me' ? 'salam' : 'idle2'); } this.busyMe = false; if (!yes && p?.hold) { p.hold.prop.drop(); p.hold = null; } t.done?.(yes); return true; }; if (!fine || P.dead) return end(false); const car = P.st === 'drive', foot = P.st === 'foot';
    if (t.ph === 'near') { if (t.from !== 'me') H.carry(p, t.prop, 0, t.hang); if (t.t < (t.wait || 0)) return false; const q = this.before(p, 1.0, O), d = hyp(q.x - c.x, q.z - c.z); if (d > q.r + 0.1 && t.t < (t.max || 6)) { walk(g, p, q.x, q.z, d > 4 ? 3.2 : 1.8, dt); return false; } if (d < 1.9 && (foot || car) || t.t >= (t.max || 6)) { if (d > 2.4) { t.prop.hide(); return end(false); } t.ph = 'act'; t.t = 0; clip(p, 'give'); if (foot && !P.hold && !g.arms?.aiming) { this.busyMe = true; P.hero.play('give', { layer: 'upper', fade: 0.15 }); } g.sfx('swish', P, 0.25); } return false; }
    this.before(p, 1, O); face(p, O.fx, O.fz, Math.min(1, dt * 9)); if (foot && P.speed < 0.4) P.yaw += wrap(Math.atan2(-(c.x - P.x), -(c.z - P.z)) - P.yaw) * Math.min(1, dt * 9); const u = sm(0.40, 0.56, t.t), mine = t.from === 'me' ? 1 - u : u; if (foot) this.inHand(t.prop, t.hang); else if (P.car) t.prop.at(...this.seat(P.car, 0, V), P.yaw); const a = [...t.prop.c]; H.carry(p, t.prop, 0, t.hang); const b = t.prop.c; if (mine > 0) t.prop.at(b[0] + (a[0] - b[0]) * mine, b[1] + (a[1] - b[1]) * mine, b[2] + (a[2] - b[2]) * mine, b[3] + wrap(a[3] - b[3]) * mine); if (car && mine === 1) t.prop.hide();
    if (u === 1 && !t.over) { t.over = true; g.sfx('pickup', P, 0.7); if (t.from === 'me') { p.hold = { prop: t.prop, hang: t.hang }; if (this.held?.prop === t.prop) this.held = null; } else { p.hold = null; if (!t.free) this.held = { prop: t.prop, hang: t.hang }; } } return t.t > 1.25 ? end(true) : false;
  }
  /** A place on a seat, y on its surface. */
  seat(b, i, o) { this.g.cars.seat(b, b.M.seats?.[i] ? i : 0, S); o[0] = S.x; o[1] = S.y; o[2] = S.z; return o; }
  /** A thing that is his from now on: in his hand, beside him on the seat. bus: the helper at its door throws it over. */
  gives(kind, bus) {
    if (this.held) this.held.prop.drop(); const B = thing(this.g, kind), hang = HANG[kind], c = bus && !bus.dead ? bus.occ[bus.M.helper] : null; if (c && c.x !== undefined) { c.clip = 'throw'; c.phase = 0; c.done = false; this.tasks.push({ k: 'toss', c, b: bus, B, hang, kind, t: 0 }); this.g.sfx('swish', bus, 0.6); } else this.held = { prop: B, hang, kind };
  }
  toss(t, dt) {
    const P = this.g.player, b = t.b; t.t += dt; const u = cl((t.t - 0.5) / 0.55, 0, 1); if (!t.hit) { if (b.dead || b.occ[b.M.helper] !== t.c || !this.J.hands.fist(t.c, 0, V)) V.splice(0, 3, b.x, b.y + 1.6, b.z); } if (u > 0 && !t.hit) { t.hit = [...V]; } const a = t.hit || V; let e = [P.x, P.y + 1.0, P.z]; if (P.car) { e = this.seat(P.car, 1, [0, 0, 0]); e[1] += t.hang; } t.B.at(a[0] + (e[0] - a[0]) * u, a[1] + (e[1] - a[1]) * u - t.hang + Math.sin(Math.PI * u) * 0.8, a[2] + (e[2] - a[2]) * u, P.yaw + u * 6); if (u < 1) return false; this.held = { prop: t.B, hang: t.hang, kind: t.kind }; this.g.sfx('pickup', P, 0.9); if (t.c.clip === 'throw') t.c.clip = b.M.seats[b.M.helper]?.pose || 'idle'; return true;
  }
  // ================================================================ at the end of a way
  /** Called every step while he stands in the ring where a way ends. True: something changes hands first. It never lasts longer than some seconds. */
  arrive(s, dt) {
    const g = this.g, J = this.J, P = g.player, m = J.cur, C = J.crime, T = C.story; let A = this.arr; if (A && A.s !== s) A = this.arr = null; if (P.dead) return false; if (A) { A.t += dt; return !A.ok && A.t < A.max; }
    if (m.id === 'metro' && this.now?.who === CLERK && ok(this.now.p) && this.now.p.hold) { const p = this.now.p, h = p.hold; p.hold = null; A = this.arr = { s, t: 0, max: 7 }; clip(p, 'talk'); this.pass({ from: p, to: 'me', prop: h.prop, hang: h.hang, max: 5, done: () => { A.ok = true; } }); return true; }
    const u = C.garage.unc, B = T.worn; if (m.story && s.at === 'uncle' && B && ok(u) && u.st === 'act' && !B.given) return this.bagTo(u, B, T, s); return false;
  }
  /** Uncle gets the bag: off his back into the old man's hand, or out of the window of the car. Then it stands on the ground beside him. */
  bagTo(u, B, T, s) {
    const g = this.g, P = g.player, H = this.J.hands, C = this.J.crime; if (H.on) return true; const A = { s, t: 0, max: 9 }, over = () => { if (B.given) return; B.given = true; T.worn = null; const i = T.props.indexOf(B); if (i >= 0) T.props.splice(i, 1); A.ok = true; C.garage.uT = 9; this.tasks.push({ k: 'down', p: u, B, t: 0 }); };
    if (P.st === 'foot') { const c = u.c; u.led = 'pass'; clip(u, 'idle2'); const palm = (o) => { const s = Math.sin(c.yaw), k = Math.cos(c.yaw); o[0] = c.x + 0.07 * k - 0.52 * s; o[1] = c.y + 1.07; o[2] = c.z - 0.07 * s - 0.52 * k; return o; }; if (H.give({ prop: B, hang: 0.32, man: u, at: palm, onPass: over, done: over, gone: () => { u.led = false; if (this.arr === A) this.arr = null; } })) { this.arr = A; this.tasks.push({ k: 'reach', p: u, t: 0 }); return true; } u.led = false; return (this.noT = (this.noT || 0) + 1 / 60) < 3; }
    if (P.st === 'drive') { this.arr = A; T.worn = null; this.pass({ from: 'me', to: u, prop: B, hang: 0.32, max: 7, done: () => { u.hold = null; over(); } }); return true; } return false;
  }
  unload() { const G = this.goods; if (G) { G.prop.drop(); this.goods = null; } }
  /** The goods: in his hand, then on the seat behind him. */
  carry() {
    const g = this.g, P = g.player, G = this.goods, H = this.J.hands; const L = this.lies; if (L && hyp(L.c[0] - P.x, L.c[2] - P.z) > 40) { L.drop(); this.lies = null; } if (this.held) { const h = this.held; if (P.st === 'foot' && !P.dead && !P.hold) this.inHand(h.prop, h.hang); else if (P.car && P.st === 'drive') { const b = P.car, i = b.M.seats?.[1] ? 1 : 0; this.seat(b, i, V); h.prop.at(V[0], V[1] + (i ? 0.02 : 0.1), V[2], b.yaw); } else h.prop.hide(); }
    if (!G || G.st === 'done') return; const b = P.st === 'drive' && one2(this.J, P.car) ? P.car : G.b; if (P.st === 'drive' && b === P.car && b) { G.b = b; G.st = 'ride'; } if (G.st === 'mine' && P.st === 'foot' && !P.hold) this.inHand(G.prop, LOAD[G.kind].hang); else if (G.st === 'ride' && b && !b.dead) { this.seat(b, 1, V); G.prop.at(V[0], V[1] + 0.03, V[2], b.yaw); } else if ((G.st === 'mine' || G.st === 'ride') && H.on?.prop !== G.prop) G.prop.hide();
  }
  // ================================================================ the stops
  /** Somebody waits there; he waves when the vehicle comes. */
  waits(q, dt, model) {
    const g = this.g, P = g.player, r = this.rec, d = hyp(P.x - q.x, P.z - q.z); if (r && r.q !== q && r.ph === 'wait') { this.let(r.p); this.rec = null; } if (!this.rec && d < 70 && (this.rest2 || 0) < g.time) { const p = this.make(q, model || GETS[(q.x * 7 + q.z | 0) % GETS.length & 7] || 'man_shirt', 0, 'idle2', 0.3); if (!p) { this.rest2 = g.time + 1; return null; } this.rec = { p, q, ph: 'wait', t: 0 }; } const w = this.rec; if (!w || w.q !== q || w.ph !== 'wait') return w; const p = w.p; if (!ok(p) || p.st !== 'act') { p.keep = false; this.rec = null; this.rest2 = g.time + 3; return null; }
    if (d < 30) { face(p, P.x, P.z, Math.min(1, dt * 5)); if (d > 7) clip(p, 'wave'); } return w;
  }
  /** The player stopped: one of the goods is his. He comes for it; if the player is off already it is thrown to him. */
  deliver(q) {
    const g = this.g, G = this.goods, w = this.rec; if (!G) return; const i = G.prop.left--, part = G.prop.o.children[i]; if (part) part.visible = false; if (!w || w.q !== q || !ok(w.p) || !G.b) { this.last(); return; } this.rec = null; const one = thing(g, G.kind, i - 1), p = w.p, a = part ? LOAD[G.kind].at(i - 1) : [0, 0, 0], hang = HANG[G.kind], b = G.b, s0 = [0, 0, 0]; p.led = 'pass';
    this.gone.push({ p, prop: one, hang, t: 0, ph: 'come', at: () => { this.seat(b, 1, s0); const s = Math.sin(b.yaw), c = Math.cos(b.yaw); s0[0] += a[0] * c + a[2] * s; s0[1] += 0.03 + a[1]; s0[2] += -a[0] * s + a[2] * c; return s0; }, b }); this.last();
  }
  last() { const G = this.goods; if (G && G.prop.left <= 0) { G.st = 'done'; G.prop.hide(); } }
  /** People with something in their hands who go home with it. */
  homes(dt) {
    const g = this.g, P = g.player; for (let i = this.gone.length - 1; i >= 0; i--) {
      const w = this.gone[i], p = w.p, c = p.c; w.t += dt; if (!ok(p) || p.st !== 'act' || hyp(c.x - P.x, c.z - P.z) > 60 || w.t > 40) { w.prop?.drop(); p.hold = null; this.let(p); this.gone.splice(i, 1); continue; }
      if (w.ph === 'come') { const a = w.at(); w.prop.at(a[0], a[1], a[2], w.b.yaw); const s = Math.sin(w.b.yaw), k = Math.cos(w.b.yaw), e = (c.x - w.b.x) * k - (c.z - w.b.z) * s > 0 ? 1 : -1, l = w.b.M.wid / 2 + 0.42, z = w.b.M.seats[1]?.z || 0, x = w.b.x + e * l * k + z * s, y = w.b.z - e * l * s + z * k, d = hyp(x - c.x, y - c.z), off = Math.abs(w.b.speed) > 2.4 || w.b.dead; if (d < 0.3 || off || w.t > 3.5) { w.ph = 'take'; w.t = 0; w.off = off || d > 1; w.a = [...a]; clip(p, 'give'); g.sfx('swish', c, 0.3); } else walk(g, p, x, y, 3, dt); if (w.ph === 'come') continue; }
      if (w.ph === 'take') { face(p, w.b.x, w.b.z, Math.min(1, dt * 9)); const a = w.off ? w.a : w.at(), T0 = w.off ? 0.02 : 0.38, T1 = w.off ? 0.62 : 0.52, u = cl((w.t - T0) / (T1 - T0), 0, 1); g.jobs.hands.fist(c, 0, V); const h = w.off ? Math.sin(Math.PI * u) * 0.7 : 0; w.prop.at(a[0] + (V[0] - a[0]) * u, a[1] + (V[1] - w.hang - a[1]) * u + h, a[2] + (V[2] - a[2]) * u, w.b.yaw + (c.yaw + Math.PI / 2 - w.b.yaw) * u); if (u === 1 && !w.had) { w.had = true; g.sfx('pickup', c, 0.6); } if (w.t > 1.3) { w.ph = 'thank'; w.t = 0; clip(p, 'talk'); } continue; }
      g.jobs.hands.carry(p, w.prop, 0, w.hang); if (w.ph === 'thank') { if (w.t > 2.6) { w.ph = 'go'; w.t = 0; const q = this.room({ x: c.x, z: c.z, rx: w.b.x, rz: w.b.z }, 5) || [c.x, c.z]; w.to = q; } continue; } if (w.to && walk(g, p, w.to[0], w.to[1], 1.3, dt) < 0.4) { w.to = null; clip(p, 'idle2'); }
    }
  }
  // ================================================================ every step, after the hands
  step(dt) {
    const g = this.g, P = g.player, J = this.J, m = J.cur; if (m) this.extra(m, this.now, dt); const w = this.now; if (w?.p.hold && !this.tasks.some((t) => t.p === w.p)) J.hands.carry(w.p, w.p.hold.prop, 0, w.p.hold.hang); if (m) { if (w) { const d = hyp(P.x - w.p.c.x, P.z - w.p.c.z); if (!ok(w.p) || w.p.st !== 'act') { w.p.keep = w.p.led = false; if (w.mate) this.let(w.mate); this.now = null; } else if (d > 70) this.dismiss(); else this.stand(w, dt); } else if (/^(digger|boss)$/.test(m.id) && J.s?.t === 'goto' && J.s.at === m.at) { const q = J.P[m.at]; if (hyp(P.x - q.x, P.z - q.z) < 45) this.bring(m.steps[0].who, q); } }
    for (let i = this.tasks.length - 1; i >= 0; i--) if (this.task(this.tasks[i], dt)) this.tasks.splice(i, 1); this.homes(dt); this.carry(); const T = this.said; if (T) { const p = T.p, c = p.c; if ((T.t -= dt) <= 0 || p.gone || p.st !== 'act') { this.said = null; P.hero.lookAt(null); if (!p.gone && p.st === 'act' && !p.led && (c.clip === 'talk' || c.clip === 'angry' || c.clip === 'point')) clip(p, 'idle2'); } else { if (!p.stall && !p.led && !p.en) face(p, P.x, P.z, Math.min(1, dt * 6)); if (T.pt && (T.pt -= dt) <= 0 && !p.led && !p.stall) { T.pt = 0; clip(p, 'point'); } if (c.clip === 'point' && c.done && !p.led) clip(p, 'talk');
      if (P.st === 'foot' && hyp(c.x - P.x, c.z - P.z) < 6) { P.hero.lookAt(T.at ??= { x: 0, y: 0, z: 0 }); T.at.x = c.x; T.at.y = c.y + 1.6; T.at.z = c.z; P.hero.lookP.copy(T.at); if ((P.speed || 0) < 0.15 && !P.hold && !g.arms?.aiming && P.st === 'foot') P.yaw += wrap(Math.atan2(-(c.x - P.x), -(c.z - P.z)) - P.yaw) * Math.min(1, dt * 5); } else P.hero.lookAt(null); } }
  }
  /** What the people of single jobs do besides talking. */
  extra(m, w, dt) {
    const g = this.g, J = this.J, P = g.player, s = J.s, b = P.st === 'drive' ? P.car : null; if (m.id === 'metro') { const q = J.P.m10, near = hyp(P.x - q.x, P.z - q.z) < 45; if (s?.t === 'goto' && near && P.y < 4 && (!w || w.who !== CLERK) && !this.arr && !((this.rest || 0) > g.time)) { if (w) this.dismiss(); const p = this.make(q, 'office', 88, 'idle2'); if (p) { p.hold = { prop: thing(g, 'file'), hang: HANG.file }; this.now = { p, who: CLERK, q, t: 3 }; } else this.rest = g.time + 3; } }
    if (w && b && s?.t !== 'talk' && s?.t !== 'get') { /* those who come along */ if (m.id === 'ambulance' && b.type === 'ambulance' && w.mate) { const L = [w.mate, w.p]; this.now = null; for (const p of L) p.led = false; J.climb(b, L); return; } if ((m.id === 'bus' || m.id === 'busrace') && isBus(b.type) && !w.in) { this.now = null; J.climb(b, [w.p]); return; }
      if (s?.t === 'race' && hyp(w.p.c.x - P.x, w.p.c.z - P.z) < 40 && ok(w.p) && !w.p.led) { face(w.p, P.x, P.z, 0.1); w.t = 3; w.hi = true; clip(w.p, J.go > 0 ? 'stop' : 'cheer'); } }
    if (m.id === 'digger' && s?.t === 'goto' && !this.held && !this.tasks.some((t) => t.k === 'toss')) this.gives('lunch');
  }
  /** The job is over. won: he is pleased. */
  clean(won) {
    const g = this.g, P = g.player, D = this.tasks.filter((t) => t.k === 'down' && t.p && ok(t.p) && t.p.st === 'act'); /* a bag that is being put down is put down */ this.tasks = this.tasks.filter((t) => !D.includes(t)); for (const t of this.tasks) if (t.p) { t.p.led = false; t.B?.hide(); } this.arr = null; this.noT = 0; for (const t of this.tasks) if (t.k === 'down') { this.lies?.drop(); t.f && t.B.at(t.f[0], t.f[1], t.f[2], t.B.c[3]); this.lies = t.B; } else if (t.k === 'toss' || t.k === 'look') t.B.drop(); else if (t.k === 'pass' && t.prop) t.prop.hide(); this.tasks = D; this.busyMe = false; this.said = null; P.hero.lookAt(null); if (this.held) { this.held.prop.drop(); this.held = null; } this.unload(); if (this.rec) { this.let(this.rec.p); this.rec = null; } const w = this.now; if (w) { if (w.p.hold) { if (!won) { w.p.hold.prop.drop(); w.p.hold = null; } } if (w.mate) { this.let(w.mate); w.mate = null; } if (won && ok(w.p) && w.p.st === 'act') { w.after = 7; w.t = 4; clip(w.p, 'clap'); } }
  }
}
/** Is this the vehicle the step is about. */
const one2 = (J, b) => { const v = J.s?.veh; return !!b && (!v || v === 1 || (Array.isArray(v) ? v.includes(b.type) : v === b.type)); };
