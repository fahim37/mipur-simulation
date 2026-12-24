// Arranges and mixes the radio songs, bar by bar, into a continuous stereo stream; also renders the pursuit score stems.
import { TAU, clamp, db, rng, hash, Svf, bq, filt, finish, soft, mtof } from './dsp.js';
import { Bank, INST, Line } from './instruments.js';
import { STATIONS, JINGLES, MODES, parseMelody, parseChords, parseForm, degree } from './songs.js';

// mix per style: instrument: [level dB, pan, reverb, delay, ducked by the kick]
export const MIX = {
  pop: { kick: [-3.5, 0, 0, 0, 0], clap: [-7, .06, .16, 0, 0], snr: [-9, 0, .12, 0, 0], hat: [-13, .22, 0, 0, 0], ohat: [-9, -.2, .03, 0, .4], shk: [-15, -.35, .03, 0, 0], manj: [-20, .45, .2, 0, 0], dhum: [-6, -.12, .06, 0, 0], tak: [-7, .18, .1, 0, 0], na: [-11, .28, .1, 0, 0], ge: [-10, -.1, .05, 0, 0], tom: [-7, 0, .1, 0, 0], crash: [-14, .1, .2, 0, 0], riser: [-15, 0, .15, 0, .2], imp: [-9, 0, .2, 0, 0], hey: [-13, 0, .3, .1, 0],
    bsyn: [-6, 0, 0, 0, .75], stab: [-11, 0, .14, .04, .65], pad: [-16.5, 0, .25, 0, .7], str: [-14.5, 0, .3, 0, .45], plk: [-4.5, 0, .16, .24, .12], bel: [-14, .1, .28, .25, .2], dot: [-11, -.28, .18, .15, .1], tum: [-11.5, .3, .15, .2, .1], saw: [-15, 0, .2, .2, .15] },
  folk: { dhum: [-4.5, -.08, .1, 0, 0], ge: [-5.5, -.08, .1, 0, 0], tak: [-10, .14, .14, 0, 0], na: [-9, .14, .15, 0, 0], manj: [-16.5, .4, .25, 0, 0], shk: [-17, -.4, .1, 0, 0], ekt: [-6, -.3, .14, 0, 0], dot: [-6, .28, .18, .05, 0], bass: [-9, 0, .02, 0, 0], harm: [-16.5, -.1, .25, 0, 0], flute: [-7.5, .05, .36, .1, 0], imp: [-14, 0, .2, 0, 0], str: [-20, 0, .3, 0, 0], whoosh: [-22, 0, .2, 0, 0], bel: [-18, 0, .3, .2, 0] },
  lofi: { kickS: [-5, 0, .02, 0, 0], snrL: [-7, .04, .12, 0, 0], rim: [-12, -.15, .14, 0, 0], hat: [-8, .2, .03, 0, 0], shk: [-15, -.3, .05, 0, 0], ohat: [-10, .2, .05, 0, 0], crackle: [-20, 0, 0, 0, 0], ep: [-10, -.06, .2, .04, .4], bass: [-5, 0, 0, 0, .45], gtr: [-7, .16, .28, .2, .15], bel: [-7, -.2, .4, .3, .2], pad: [-19, 0, .3, 0, .4], flute: [-11, .05, .45, .2, .1], whoosh: [-24, 0, .2, 0, 0], imp: [-14, 0, .2, 0, 0] },
  chase: { kick: [-1.5, 0, 0, 0, 0], clap: [-8, .05, .14, 0, 0], snr: [-7, 0, .12, 0, 0], hat: [-12, .25, 0, 0, 0], ohat: [-10, -.22, .03, 0, .4], shk: [-18, -.3, 0, 0, 0], dhum: [-5, -.15, .06, 0, 0], ge: [-7, -.12, .05, 0, 0], tak: [-7, .2, .1, 0, 0], na: [-12, .25, .1, 0, 0], tom: [-10, 0, .1, 0, 0], crash: [-13, -.1, .2, 0, 0], riser: [-13, 0, .15, 0, .2], imp: [-6, 0, .2, 0, 0], hey: [-9, 0, .26, .12, 0], acid: [-1.5, 0, 0, 0, .7], bsyn: [-6, 0, 0, 0, .7], stab: [-9.5, 0, .15, .08, .6], pad: [-17, 0, .3, 0, .6], str: [-11.5, 0, .3, 0, .4], tum: [-6, .12, .16, .2, .1], plk: [-7, -.15, .16, .22, .15], saw: [-8.5, 0, .2, .22, .15], bel: [-15, 0, .3, .2, 0], whoosh: [-18, 0, .2, 0, 0] },
};
// makes every station play at -18 LUFS; measured by tools/audio/check.mjs --full
export const TRIM = { pop: 7.7, folk: 8.1, lofi: 12.8, chase: 6.6 };

const inWin = (pcs, lo) => pcs.map((p) => lo + ((p - lo) % 12 + 12) % 12).sort((a, b) => a - b); // chord tones inside one octave above lo: smooth voice leading for free
const near = (pc, m) => { let x = m - ((m - pc) % 12 + 12) % 12; if (m - x > 6) x += 12; return x; };
const scaleMove = (m, dir, key, mode) => { const S = MODES[mode].map((i) => (i + key) % 12); do m += dir; while (!S.includes(((m % 12) + 12) % 12)); return m; };

/** Second time round: passing notes and turns on long notes. The strong beats stay. */
function vary(notes, r, amt, key, mode) {
  const o = []; notes.forEach((n, i) => { const x = notes[i + 1]; if (n.d >= 4 && x && x.t === n.t + n.d && r() < amt) { const gap = x.m - n.m, dir = gap > 0 ? 1 : -1; if (Math.abs(gap) >= 3) { o.push({ ...n, d: n.d - 2 }, { t: n.t + n.d - 2, d: 2, m: scaleMove(x.m, -dir, key, mode), v: .8 }); return; } if (n.d >= 6) { o.push({ ...n, d: n.d - 4 }, { t: n.t + n.d - 4, d: 2, m: scaleMove(n.m, 1, key, mode), v: .8 }, { t: n.t + n.d - 2, d: 2, m: n.m, v: .8 }); return; } } o.push(n); }); return o;
}

// ------------------------------------------------------------------ arrangers. E(inst, step, midi, velocity, length in steps)
const dholFill = (E, from, r) => { for (let s = from; s < 16; s++) { const u = (s - from) / (16 - from); E(s % 3 === 0 ? 'dhum' : 'tak', s, 0, .5 + u * .5); if (r() < .4) E('tak', s + .5, 0, .35 + u * .3); } };
function pop(E, c) {
  const { sec, bar: b, last, r, ch, nx, notes, pass } = c, S = sec.name, L = { intro: 1, v: 2, pre: 3, ch: 4, link: 3, br: 1, out: 2 }[S], q8 = b % 8, root = near(ch[0].root, 41), chd = ch[0], final = S === 'ch' && pass > 1;
  c.cut = S === 'intro' ? 700 + b * 900 : S === 'pre' ? 2500 + b % 8 * 1500 : S === 'br' ? 2600 : 18000; if (b === 0 && L >= 3 && S !== 'pre') { E('crash', 0, 0, .9); E('imp', 0, 0, .5); }
  const drums = !(S === 'br' && b < 6) && !(S === 'intro' && b < 4) && !(S === 'out' && b >= 6), drop = S === 'pre' && last;
  if (drums && !drop) { for (const s of [0, 4, 8, 12]) E('kick', s, 0, S === 'v' && s % 8 ? .8 : 1); if (S === 'ch' && q8 === 7) E('kick', 14, 0, .7); }
  if (L >= 2 && drums && !drop) { E('clap', 4, 0, .9); E('clap', 12, 0, 1); for (const s of [2, 6, 10, 14]) E('ohat', s, 0, S === 'ch' ? .85 : .5); for (let s = 0; s < 16; s++) if (s % 4 !== 2) E('hat', s, 0, (s % 2 ? .35 : .6) + r() * .15); }
  if (S === 'intro' && b >= 2) for (let s = 0; s < 16; s += 2) E('shk', s, 0, s % 4 ? .8 : .5);
  if ((L >= 2 || b >= 4) && !drop && S !== 'br') { for (const [s, i, v] of (b % 2 ? [[0, 'dhum', .8], [3, 'tak', .5], [6, 'dhum', .7], [7, 'tak', .4], [10, 'ge', .7], [12, 'tak', .7], [14, 'na', .6], [15, 'tak', .4]] : [[0, 'dhum', .9], [3, 'tak', .6], [6, 'dhum', .6], [8, 'na', .5], [10, 'dhum', .7], [11, 'tak', .45], [14, 'tak', .6]])) if (r() > .06) E(i, s, 0, v * (S === 'v' ? .75 : 1)); }
  if (S === 'ch' || S === 'link') for (const s of [0, 8]) E('manj', s, 0, .7);
  if (last && S !== 'pre' && S !== 'out') { dholFill(E, 12, r); E('tom', 14, 48, .7); E('tom', 15, 43, .8); }
  if (S === 'pre') { if (b % 8 === sec.bars - 2 || (sec.bars > 4 && b === sec.bars - 2)) E('riser', 0, 0, 1); const u = b / sec.bars; for (let s = 0; s < 16; s += b >= sec.bars - 2 ? 1 : b >= sec.bars / 2 ? 2 : 4) E('snr', s, 0, .25 + u * .55 + (s / 16) * .12); if (drop) E('hey', 12, 0, .8); }
  if (S === 'br' && b >= 6) { if (b === 6) E('riser', 0, 0, .9); for (let s = 0; s < 16; s += b === 7 ? 1 : 2) E('snr', s, 0, .3 + (b - 6) * .25 + s / 40); }
  // bass
  if (S === 'v') { E('bsyn', 0, root, .9, 3); E('bsyn', 6, root, .7, 2); E('bsyn', 10, root + (b % 2 ? 7 : 12), .75, 2); E('bsyn', 12, root, .7, 2); if (nx.root !== chd.root) E('bsyn', 14, near(nx.root, 41) - (b % 2 ? 1 : -2), .55, 2); }
  else if (S === 'ch' || S === 'link' || (S === 'out' && b < 6) || (S === 'pre' && !drop)) for (const s of [2, 6, 10, 14]) { E('bsyn', s, root, .95, 2); if (S === 'ch' && s % 8 === 6) E('bsyn', s + 1, root + 12, .6, 1); }
  else if (S === 'br' || (S === 'intro' && b >= 4)) E('bsyn', 0, root, .7, 14);
  // chords
  const v = inWin(chd.pcs, 60); if (S === 'v') { for (const s of b % 2 ? [3, 6, 11, 14] : [0, 3, 6, 11]) for (const m of v) E('stab', s, m, .5 + r() * .1, 1); }
  else if (S === 'ch' || S === 'link') { for (const s of [0, 3, 6, 10, 12]) for (const m of v) E('stab', s, m, s ? .75 : .95, s === 0 ? 2.5 : 1.6); for (const m of inWin(chd.pcs, 55)) E('pad', 0, m, .8, 16); const top = inWin(chd.pcs, 67); E('str', 0, top[(b >> 1) % 3], .85, 8); E('str', 8, top[((b >> 1) + 1 + b) % 3], .85, 8); }
  else if (S === 'intro' || S === 'out') { [0, 3, 6, 8, 11, 14].forEach((s, i) => E('plk', s, v[i % 3] + (i > 3 ? 12 : 0), .4, 1.5)); if (b >= 4) for (const m of v) E('pad', 0, m, .7, 16); }
  else { for (const m of v) E('pad', 0, m, 1, 16); if (S === 'pre') for (let s = 0; s < 16; s += 2) E('plk', s, v[(s / 2) % 3], .32 + b * .03, 1); }
  // tune
  for (const n of notes) { if (S === 'intro' || S === 'out' || S === 'link') continue; const k = S === 'ch' ? 1 : S === 'br' ? .8 : .9; if (S === 'br') { E('saw', n.t, n.m, k, n.d); E('bel', n.t, n.m + 12, .5, n.d); } else { E('plk', n.t, n.m, k * (n.v || 1), n.d); if (S === 'ch') { E('plk', n.t, n.m + 12, .55, n.d); E('saw', n.t, n.m, .7, n.d); if (final) E('bel', n.t, n.m + 12, .6, n.d); } else if (pass > 0 && S === 'v') E('dot', n.t, n.m + 12, .45, n.d); } }
  if (c.riff && (S === 'intro' ? b >= 4 || b === 3 : S === 'link' || (S === 'v' && b % 8 >= 4 && notes.length < 5) || (S === 'out' && b < 7))) for (const n of c.riff[b % 2]) { const m = near((n.m + 0) % 12, chd.pcs.includes(n.m % 12) ? 76 : 74); E(b % 4 < 2 ? 'tum' : 'dot', n.t, m, .7, n.d); }
}
function folk(E, c) {
  const { sec, bar: b, last, r, ch, nx, notes, pass, steps } = c, S = sec.name, chd = ch[0], six = steps === 12, sa = near(c.key % 12, 50), pa = sa + 7, full = !(S === 'alap' || S === 'out'), first = c.sec.i === 1; c.cut = 18000;
  // ektara: the bouncing drone under everything
  for (const [s, m, v] of six ? [[0, sa, .9], [4, pa, .5], [6, sa + 12, .7], [10, sa, .5]] : [[0, sa, .9], [3, sa + 12, .5], [6, pa, .6], [8, sa, .8], [11, sa + 12, .5], [14, pa, .55]]) if (r() > .05) E('ekt', s, m, v * (S === 'alap' ? .8 : 1), 3);
  // dotara picking on the chord
  if (full && !(first && b < 4)) { const t = inWin(chd.pcs, 55), up = inWin(chd.pcs, 64), P = six ? [[0, t[0], .9], [2, up[1], .55], [3, up[0], .4], [4, t[2], .55], [6, t[1], .8], [8, up[2], .55], [9, up[1], .4], [10, up[0], .55]] : [[0, t[0], .9], [2, up[1], .55], [3, up[0], .4], [4, t[2], .75], [6, up[1], .6], [7, up[2], .4], [8, t[1], .85], [10, up[0], .55], [11, up[1], .4], [12, t[2], .7], [14, up[2], .55], [15, up[1], .4]]; if (S !== 'dot') for (const [s, m, v] of P) if (r() > .07) E('dot', s + (s % 4 === 3 ? .15 : 0), m, v * .8, 2); if (b % 4 === 3 && S !== 'dot') { E('dot', steps - 2, scaleMove(near(nx.root, 60), 1, c.key, c.mode), .7, 1); E('dot', steps - 1, scaleMove(near(nx.root, 60), -1, c.key, c.mode), .7, 1); } }
  // dhol: comes in after the first tune, breathes with the section
  const dh = full && !(first && b < 8); if (dh) { const heavy = S === 'b' || S === 'dot' || pass > 1; for (const [s, i, v] of six ? [[0, 'dhum', .9], [2, 'na', .45], [4, 'na', .55], [6, 'tak', .6], [7, 'tak', .35], [8, 'ge', .65], [10, 'na', .55]] : [[0, 'dhum', .95], [2, 'ge', .5], [4, 'na', .6], [6, 'tak', .5], [7, 'tak', .35], [8, 'na', .55], [10, 'tak', .45], [11, 'ge', .6], [12, 'dhum', .75], [14, 'na', .6], [15, 'tak', .4]]) if (r() > .05) E(i, s, 0, v * (heavy ? 1 : .7)); for (const s of six ? [0, 6] : [4, 12]) E('manj', s, 0, .8); if (heavy) for (let s = 0; s < steps; s += 2) E('shk', s, 0, s % 4 ? .8 : .5); if (last || b % 8 === 7) { const a = steps - 6; for (let s = a; s < steps; s++) { E(s % 3 === 2 ? 'dhum' : 'tak', s, 0, .4 + (s - a) * .09); if (s > a + 2) E('tak', s + .5, 0, .4); } } }
  if (full && !(first && b < 4)) { E('bass', 0, near(chd.root, 41), .8, six ? 5 : 7); E('bass', six ? 6 : 8, near(chd.pcs[2], 41), .6, six ? 4 : 6); }
  if (S === 'b' || S === 'c' || S === 'alap' || (S === 'a' && pass > 0)) for (const m of inWin(chd.pcs, 57)) E('harm', 0, m, S === 'alap' ? .6 : .85, steps);
  // tune: flute, dotara takes the break and doubles later verses
  const fl = (n, o = 0, v = 1) => { const sp = c.stepSec, d = n.d * sp, orn = []; const up = scaleMove(n.m, 1, c.key, c.mode) - n.m, dn = scaleMove(n.m, -1, c.key, c.mode) - n.m; if (n.d >= 4 && r() < .5) orn.push([0, .05, r() < .6 ? up : dn]); if (d > .7 && r() < .55) orn.push([d * .45, .055, up], [d * .45 + .11, .055, dn]); E('flute', n.t, n.m + o, (.8 + r() * .15) * v, n.d * .96, { glide: n.d >= 4 && r() < .4 ? .13 : .045, orn: orn.length ? orn : null }); };
  if (S === 'dot') { for (const n of notes) { E('dot', n.t, n.m, 1, n.d); E('dot', n.t + .06, n.m - 12, .45, n.d); } if (b % 4 === 3) for (const n of c.answer || []) fl(n, 12, .85); }
  else for (const n of notes) { fl(n, (c.low ? 12 : 0)); if (pass > 0 && S === 'a') E('dot', n.t, n.m, .7, n.d); }
  if (S === 'out' && b === sec.bars - 1) { for (const m of inWin(chd.pcs, 62)) E('dot', (m % 5) * .2, m, .8, 10); E('manj', 0, 0, .9); }
}
function lofi(E, c) {
  const { sec, bar: b, last, r, ch, nx, notes, pass } = c, S = sec.name, dr = !(S === 'intro' && b < 2) && !(S === 'out' && b > 1), thin = S === 'brk'; c.cut = S === 'intro' ? 900 + b * 1500 : thin ? 1900 : 18000;
  if (b % Math.max(1, Math.round(6 / (c.stepSec * 16)) - 0) === 0) E('crackle', 0, 0, 1);
  if (dr && !thin) { E('kickS', 0, 0, 1); if (b % 2) { E('kickS', 7, 0, .7); E('kickS', 10, 0, .85); } else { E('kickS', 10, 0, .9); if (r() < .4) E('kickS', 15, 0, .5); } E('snrL', 4.12, 0, .85); E('snrL', 12.16, 0, .95); if (r() < .35) E('snrL', 15, 0, .25); if (r() < .3) E('snrL', 7, 0, .2); }
  if (dr || S === 'brk') for (let s = 0; s < 16; s += 2) { E('hat', s, 0, (s % 4 ? .9 : .55) + r() * .2); if (r() < .22) E('hat', s + 1, 0, .4); } if (S === 'b' && b % 2) E('ohat', 14, 0, .6); if (thin) { E('rim', 4, 0, .8); E('rim', 10, 0, .5); E('rim', 12, 0, .8); }
  // chords: rootless voicings, played a little late and rolled
  const half = ch.length > 1; ch.forEach((k, i) => { const t0 = i * 8, v = inWin(k.pcs.length > 3 ? k.pcs.slice(1) : k.pcs, 55), roll = .10; const hit = (s, len, vel) => v.forEach((m, j) => E('ep', s + j * roll, m, vel * (.85 + r() * .2), len)); hit(t0, half ? 6 : b % 2 ? 6 : 9, .85); if (!half) { if (b % 2) { hit(7, 2, .5); hit(10, 5, .7); } else if (r() < .7) hit(10, 5, .6); } });
  if (S === 'b' || S === 'brk') for (const m of inWin(ch[0].pcs, 60)) E('pad', 0, m, .8, 16);
  const R = near(ch[0].root, 38), R2 = near(ch[ch.length - 1].root, 38); if (!thin || b % 2 === 0) { E('bass', 0, R, .95, half ? 6 : 6.5); if (half) { E('bass', 8, R2, .85, 5); } else { if (b % 2) E('bass', 7, R, .6, 2); E('bass', 10, b % 2 ? R + 7 : R + 12, .65, 3); } if (!thin) E('bass', 14, near(nx.root, 38) + (r() < .5 ? 1 : -2), .5, 1.8); }
  const o = c.low ? 12 : 0; for (const n of notes) { if (S === 'a') { E('gtr', n.t, n.m + o, .85 * (n.v || 1), n.d); if (n.d >= 6 && r() < .5) E('gtr', n.t + .12, near(ch[0].pcs[1], n.m + o - 4), .4, n.d); if (pass > 1) E('bel', n.t, n.m + 12, .4, n.d); } else if (S === 'b') { E(pass ? 'flute' : 'bel', n.t, n.m + (pass ? o : 12), .8, n.d * .95, { glide: .06, orn: null }); if (pass) E('gtr', n.t, n.m + o, .35, n.d); } }
}
function chase(E, c) {
  const { sec, bar: b, last, r, ch, nx, notes, pass } = c, S = sec.name, chd = ch[0], root = near(chd.root, 38), up = S === 'up', B = S === 'b', full = S === 'a' || B || (S === 'intro' && b >= 4) || (S === 'out' && b < 6) || (S === 'c' && b >= 8), drop = up && last; c.cut = S === 'intro' ? 600 + b * 1100 : up ? 1100 + (b / sec.bars) * 7000 : S === 'c' && b < 8 ? 3800 : 18000;
  if (b === 0 && (S === 'a' || B || S === 'c')) { E('crash', 0, 0, 1); E('imp', 0, 0, .8); if (B) E('hey', 0, 0, .7); }
  if (full) { for (const s of [0, 4, 8, 12]) E('kick', s, 0, 1); if (B && b % 2) E('kick', 14, 0, .8); E('clap', 4, 0, .9); E('clap', 12, 0, 1); for (let s = 0; s < 16; s++) E(s % 4 === 2 ? 'ohat' : 'hat', s, 0, s % 4 === 2 ? .85 : s % 2 ? .4 : .65); }
  // bhangra: bass drum side on 1, late 3 and 4, a shuffled treble side
  if (!drop && !(S === 'c' && b < 4)) { const k = S === 'intro' && b < 4 ? .7 : 1; for (const [s, i, v] of b % 2 ? [[0, 'dhum', 1], [2, 'tak', .6], [3, 'tak', .45], [4, 'tak', .9], [6, 'na', .6], [8, 'tak', .7], [10, 'dhum', .9], [11, 'tak', .5], [12, 'dhum', .9], [14, 'tak', .7], [15, 'tak', .5]] : [[0, 'dhum', 1], [2, 'tak', .6], [4, 'tak', .9], [6, 'tak', .6], [7, 'tak', .4], [8, 'ge', .7], [10, 'dhum', .9], [12, 'dhum', .9], [14, 'tak', .8]]) E(i, s, 0, v * k); }
  if ((B || S === 'a') && b % 4 === 3) E('hey', 12, 0, .8); if (last && !up) dholFill(E, 8, r); else if (b % 4 === 3 && full) { E('tom', 13, 50, .7); E('tom', 14, 45, .8); E('tom', 15, 41, .9); }
  if (up) { const u = b / sec.bars; if (b === Math.max(0, sec.bars - 2)) E('riser', 0, 0, 1); if (!drop) for (const s of [0, 4, 8, 12]) E('kick', s, 0, .9); for (let s = 0; s < 16; s += u >= .5 ? 1 : 2) E('snr', s, 0, .25 + u * .4 + s / 50); }
  // bass line: sixteenths that leave room for the kick
  if (full || up) { const P = B ? [2, 3, 6, 7, 10, 11, 14, 15] : [2, 3, 5, 6, 7, 10, 11, 13, 14, 15]; if (!drop) for (const s of P) { const m = root + (s % 8 === 7 ? 12 : s === 13 ? 7 : 0); E('acid', s, m, (.35 + .3 * Math.sin(b * .8 + s * .4) ** 2) * (up ? .6 + b / sec.bars * .5 : 1), 1); } } else if (S === 'c') { E('bsyn', 0, root, .9, 12); E('bsyn', 12, root + 7, .7, 4); }
  const v = inWin(chd.pcs, 62); if (B) { for (const s of [0, 3, 6, 9, 12, 14]) for (const m of v) E('stab', s, m, s ? .7 : .95, 1.4); E('str', 0, inWin(chd.pcs, 72)[b % 3], .8, 16); } else if (S === 'c' || up || (S === 'intro' && b < 4)) for (const m of inWin(chd.pcs, 55)) E('pad', 0, m, 1, 16); if (S === 'a' && pass > 0) for (const s of [2, 6, 10, 14]) for (const m of v) E('stab', s, m, .5, 1);
  if (S === 'c' && b >= 8) for (let s = 0; s < 16; s += 2) E('plk', s, inWin(chd.pcs, 74)[(s / 2) % 3], .5, 1.5);
  const o = c.low ? 12 : 0; for (const n of notes) { if (S === 'a' || B) { E('tum', n.t, n.m + 12 + o - (n.m + o > 74 ? 12 : 0), .95 * (n.v || 1), n.d); E('plk', n.t, n.m + o, .6, n.d); if (B) E('saw', n.t, n.m + o, .8, n.d); } else if (S === 'c') { E('saw', n.t, n.m + o, .9, n.d); if (b >= 8) E('str', n.t, n.m + 12 + o, .6, n.d); } }
  if (S === 'intro' && c.riff && b >= 2) for (const n of c.riff[b % 4]) E('tum', n.t, n.m + 12 + o, .5 + b * .05, n.d);
}
const STYLE = { pop, folk, lofi, chase };

// ------------------------------------------------------------------ song preparation
function prep(song, style) { const steps = song.steps || 16, f = parseForm(song.form), mel = {}, chs = {}; for (const k in song.mel) mel[k] = parseMelody(song.mel[k], song.key, song.mode, steps); for (const k in song.ch) chs[k] = parseChords(song.ch[k]); const main = mel.v || mel.a, avg = main.reduce((s, n) => s + n.m, 0) / main.length; return { song, steps, form: f, mel, chs, low: avg < 64, stepSec: 60 / song.bpm / 4 * (steps === 12 ? 4 / 6 * 1.0 : 1), style }; }
/** All events of one bar: [{ i, t steps, m, v, d steps, o }]. pass = how many times the playlist has gone round. */
export function barEvents(p, bar, seed = 0) {
  const { song, steps, form, mel, chs } = p; let sec = form.list[0]; for (const s of form.list) if (bar >= s.at) sec = s; const b = bar - sec.at, nm = sec.name, C = chs[nm] || chs[nm === 'link' || nm === 'intro' || nm === 'out' ? (chs.v ? 'v' : 'a') : 'a'], ch = C[b % C.length]; const lastOfSec = b === sec.bars - 1, nsec = form.list[sec.i + 1], C2 = lastOfSec && nsec ? chs[nsec.name] || C : C, nx = C2[lastOfSec ? 0 : (b + 1) % C2.length][0];
  const M = mel[nm] || [], len = (song.mel[nm] || '|').split('|').length, round = Math.floor(b / len) + sec.pass, r0 = rng(hash(song.name + nm) + round * 977 + seed * 131), all = round > 0 || seed ? vary(M, r0, Math.min(.55, .22 * (round + seed)), song.key, song.mode) : M, t0 = (b % len) * steps, notes = all.filter((n) => n.t >= t0 && n.t < t0 + steps).map((n) => ({ ...n, t: n.t - t0 }));
  const out = [], r = rng(hash(song.name) + bar * 7331 + seed * 17), c = { sec, bar: b, last: lastOfSec, r, ch, nx, notes, pass: sec.pass, steps, key: song.key, mode: song.mode, stepSec: p.stepSec, low: p.low, cut: 18000, riff: mel.riff ? [0, 1].map((i) => mel.riff.filter((n) => n.t >= i * 16 && n.t < i * 16 + 16).map((n) => ({ ...n, t: n.t - i * 16 }))) : p.style === 'chase' ? [0, 1, 2, 3].map((i) => mel.a.filter((n) => n.t >= i * 16 && n.t < i * 16 + 16).map((n) => ({ ...n, t: n.t - i * 16 }))) : null, answer: null };
  if (nm === 'dot') { const S = mel.b.filter((n) => n.t < steps && n.t >= steps / 2); c.answer = S; }
  const E = (i, t, m = 0, v = 1, d = 1, o = null) => { const drum = INST[i]?.drum, h = (r() + r() - 1) * (drum ? .0035 : .007), sw = song.swing && Math.floor(t) % 2 === 1 ? song.swing : 0; out.push({ i, t: t + sw + h / p.stepSec, st: t, m, v: clamp(v * (1 + (r() - .5) * .14), .05, 1.15), d, o }); }; STYLE[p.style](E, c); out.cut = c.cut; out.sec = nm; out.chord = ch; return out;
}
export const prepStation = (i) => STATIONS[i].songs.map((s) => prep(s, STATIONS[i].style));

// ------------------------------------------------------------------ streaming mixer
class Reverb { // eight delay lines in a loop, darkening as they ring
  constructor(sr, sec, damp) { this.T = [1117, 1361, 1559, 1777, 1999, 2207, 2411, 2647].map((x) => Math.round(x * sr / 48000)); this.L = this.T.map((x) => new Float32Array(x)); this.g = this.T.map((x) => 10 ** (-3 * x / sr / sec)); this.p = new Int32Array(8); this.z = new Float64Array(8); this.k = damp; }
  run(inL, inR, oL, oR, n) { const { T, L, g, p, z, k } = this, v = this.v || (this.v = new Float64Array(8)); for (let i = 0; i < n; i++) { let s = 0; for (let j = 0; j < 8; j++) { const x = L[j][p[j]]; z[j] += (x - z[j]) * k; v[j] = z[j] * g[j]; s += v[j]; } s *= .25; oL[i] += (v[0] - v[2] + v[4] - v[6]) * .6; oR[i] += (v[1] - v[3] + v[5] - v[7]) * .6; const a = inL[i], b = inR[i]; for (let j = 0; j < 8; j++) { L[j][p[j]] = (j & 1 ? b : a) * .5 + v[j] - s + 1e-18; if (++p[j] === T[j]) p[j] = 0; } } }
}
const BLOCK = 4096;
export class Radio {
  constructor(sr) { this.sr = sr; this.bank = new Bank(sr); const f = () => new Float32Array(BLOCK); this.b = { dl: f(), dr: f(), ml: f(), mr: f(), rl: f(), rr: f(), el: f(), er: f() }; this.station = -1; }
  /** Tunes in to a station at a moment of its endless programme. Starts on a bar line. */
  tune(i, sec) {
    if (i !== this.station) this.bank.clear(); this.station = i; const st = STATIONS[i]; this.style = st.style; this.songs = prepStation(i); this.vo = []; this.pos = 0; const s = this.style, sr = this.sr; this.rev = new Reverb(sr, { pop: 1.3, folk: 1.9, lofi: 2.1, chase: 1.1 }[s], { pop: .5, folk: .45, lofi: .3, chase: .5 }[s]); this.fl = new Line(sr, 'flute'); this.sw = new Line(sr, 'saw');
    this.dN = 0; this.sc = 0; this.scT = 0; this.kicks = []; this.f1 = new Svf(sr); this.f2 = new Svf(sr); this.cut = 18000; this.cutT = 18000; this.dl = new Float32Array(sr * 1.2 | 0); this.dr = new Float32Array(sr * 1.2 | 0); this.dp = 0; this.dz = [0, 0]; this.env = 0; this.hp = [[0, 0], [0, 0]]; this.lp = [[0, 0], [0, 0]]; this.w = new Float32Array(2 * 2048); this.wp = 0; this.ww = 0; this.sin = 0;
    // find the item that is on the air
    let t = sec, k = 0; for (;;) { const d = this.itemLen(k); if (t < d) break; t -= d; if (++k > 4000) { k = 0; t = 0; break; } } this.item = k; const it = this.itemAt(k); this.bar = Math.min(it.bars - 1, Math.floor(t / it.barSec)); this.next = Math.round(.02 * sr); this.section = null; return { song: it.name, bar: this.bar };
  }
  itemAt(k) { const st = STATIONS[this.station]; if (k & 1) return { jingle: 1, bars: 2, barSec: 60 / st.songs[0].bpm * (this.style === 'folk' ? 3 : 4), name: st.name }; const n = k >> 1, p = this.songs[n % 3], pass = Math.floor(n / 3); return { p, pass, tr: [0, 2, -2, 1][pass % 4], bars: p.form.bars + 1, barSec: p.stepSec * p.steps, name: p.song.name }; }
  itemLen(k) { const i = this.itemAt(k); return i.bars * i.barSec; }
  schedule() {
    const it = this.itemAt(this.item), sr = this.sr, B = this.next;
    if (it.jingle) { if (this.bar === 0) this.jingle(B, it.barSec * 2); }
    else { const p = it.p; if (this.bar < p.form.bars) { const ev = barEvents(p, this.bar, it.pass), S = p.stepSec * sr; this.cutT = ev.cut; this.section = ev.sec; this.dly = Math.round(S * 3) % this.dl.length; for (const e of ev) this.voice(e, B + e.t * S, e.d * p.stepSec, it.tr); } else this.cutT = 18000; }
    this.next += Math.round(it.barSec * sr); if (++this.bar >= it.bars) { this.bar = 0; this.item++; }
  }
  voice(e, at, dur, tr) {
    const M = MIX[this.style][e.i]; if (!M) throw new Error('no mix for ' + e.i); if (this.solo && this.solo !== e.i) return; at = Math.max(this.pos, Math.round(at)); const drum = INST[e.i]?.drum;
    if (e.i === 'flute' || e.i === 'saw') { (e.i === 'flute' ? this.fl : this.sw).add(at, at + Math.round(dur * this.sr), e.m + tr, e.v, e.o?.glide ?? .035, e.o?.orn); return; }
    if (e.i === 'kick' || e.i === 'kickS') this.kicks.push(at); const v = drum && !/crackle|riser|whoosh/.test(e.i) ? (at >> 3) % 3 : 0, b = this.bank.get(e.i, e.i === 'tom' ? e.m : drum ? 0 : e.m + tr, dur, e.v, v), g = db(M[0]) * (drum ? e.v ** 1.4 : e.v ** 1.2), a = (M[1] + 1) * Math.PI / 4; this.vo.push({ l: b[0], r: b[1] || b[0], at, p: 0, gl: g * Math.cos(a) * 1.414, gr: g * Math.sin(a) * 1.414, rv: M[2], dl: M[3], dk: M[4] });
  }
  jingle(B, len) { const st = STATIONS[this.station], s = this.style, sr = this.sr, sp = len / 2 / 16, V = (i, t, m, v, d) => this.voice({ i, m, v, o: null }, B + t * sp * sr, d * sp, 0), key = 62, lead = { pop: 'plk', folk: 'dot', lofi: 'bel', chase: 'tum' }[s]; this.cutT = 18000; for (const [t, d] of JINGLES[st.id]) { const m = degree(d, key, 'maj'); V(lead, t, m + (s === 'folk' ? 0 : 12), .9, 4); if (s !== 'lofi') V(s === 'folk' ? 'ekt' : 'bel', t, m, .6, 4); } if (MIX[s].whoosh) V('whoosh', 0, 0, .9, 1); V('imp', 16, 0, .7, 1); const c = s === 'lofi' ? [57, 61, 66, 69] : [57, 62, 66, 69]; for (const m of c) V({ pop: 'stab', folk: 'harm', lofi: 'ep', chase: 'stab' }[s], 16, m, .8, 9); V(s === 'folk' || s === 'lofi' ? 'bass' : 'bsyn', 16, 38, .8, 8); if (s !== 'lofi') { V('dhum', 12, 0, .7, 1); V('tak', 14, 0, .7, 1); V('dhum', 16, 0, 1, 1); } V('bel', 18, 86, .5, 6); V('bel', 20, 93, .5, 6); }
  /** Next n samples (a multiple of 4096 is best). */
  render(n) { const L = new Float32Array(n), R = new Float32Array(n); for (let o = 0; o < n; o += BLOCK) this.block(L, R, o, Math.min(BLOCK, n - o)); return [L, R]; }
  block(OL, OR, off, n) {
    const { sr } = this, { dl, dr, ml, mr, rl, rr, el, er } = this.b, pos = this.pos; for (const k in this.b) this.b[k].fill(0); while (this.next < pos + n + sr * .06) this.schedule();
    let sc = this.sc, scT = this.scT; const duck = this.dbuf || (this.dbuf = new Float32Array(BLOCK)), fall = Math.exp(-1 / (sr * (this.style === 'lofi' ? .09 : .07))); let kk = Infinity; const next = () => { kk = Infinity; for (const k of this.kicks) if (k >= pos && k < kk) kk = k; }; next(); for (let i = 0; i < n; i++) { if (pos + i >= kk) { scT = 1; this.kicks = this.kicks.filter((k) => k > pos + i); next(); } scT *= fall; sc += (scT - sc) * .012; duck[i] = sc; } this.sc = sc; this.scT = scT; // eased pump after every kick
    const vo = this.vo; let w = 0; for (let q = 0; q < vo.length; q++) { const v = vo[q]; if (v.at >= pos + n) { vo[w++] = v; continue; } const i0 = Math.max(0, v.at - pos), m = Math.min(n - i0, v.l.length - v.p), l = v.l, r = v.r, p = v.p, { gl, gr, rv, dl: dd, dk } = v, tl = dk ? ml : dl, trr = dk ? mr : dr; for (let i = 0; i < m; i++) { const g = 1 - dk * duck[i0 + i], a = l[p + i] * gl * g, b = r[p + i] * gr * g, j = i0 + i; tl[j] += a; trr[j] += b; rl[j] += a * rv; rr[j] += b * rv; if (dd) { el[j] += a * dd; er[j] += b * dd; } } v.p += m; if (v.p < v.l.length) vo[w++] = v; } vo.length = w;
    for (const [ln, nm] of [[this.fl, 'flute'], [this.sw, 'saw']]) { const M = MIX[this.style][nm]; if (!M || (!ln.q.length && !ln.cur)) continue; const a = this.t1 || (this.t1 = new Float32Array(BLOCK)), b = this.t2 || (this.t2 = new Float32Array(BLOCK)); a.fill(0); b.fill(0); ln.run(a, b, n, pos, db(M[0] - 9)); for (let i = 0; i < n; i++) { const x = a[i] * (1 - M[4] * duck[i]); dl[i] += x * (1 - M[1]); dr[i] += x * (1 + M[1]); rl[i] += x * M[2]; rr[i] += x * M[2]; el[i] += x * M[3]; er[i] += x * M[3]; } }
    // the band behind the tune opens and closes with the section
    const f1 = this.f1, f2 = this.f2; for (let i = 0; i < n; i++) { if ((i & 63) === 0) { this.cut += (this.cutT - this.cut) * .0016; f1.set(this.cut, .8); f2.set(this.cut, .8); } dl[i] += f1.run(ml[i]); dr[i] += f2.run(mr[i]); }
    // tempo echo, left and right in turn
    { const A = this.dl, B = this.dr, D = this.dly || 9000, N = A.length; let p = this.dp; const z = this.dz; for (let i = 0; i < n; i++) { let q = p - D; if (q < 0) q += N; const a = A[q], b = B[q]; z[0] += (a - z[0]) * .33; z[1] += (b - z[1]) * .33; A[p] = (el[i] + er[i]) * .5 + z[1] * .42; B[p] = z[0] * .85; dl[i] += a; dr[i] += b; rl[i] += a * .15; rr[i] += b * .15; if (++p === N) p = 0; } this.dp = p; }
    this.rev.run(rl, rr, dl, dr, n);
    if (this.style === 'lofi') { const W = this.w, N = 2048; for (let i = 0; i < n; i++) { this.ww += 1 / sr; const d = sr * (.0062 + .0011 * Math.sin(TAU * .53 * this.ww) + .00016 * Math.sin(TAU * 6.3 * this.ww)); W[this.wp] = dl[i]; W[N + this.wp] = dr[i]; let q = this.wp - d; if (q < 0) q += N; const a = q | 0, f = q - a, b = (a + 1) % N; dl[i] = W[a] + (W[b] - W[a]) * f; dr[i] = W[N + a] + (W[N + b] - W[N + a]) * f; this.wp = (this.wp + 1) % N; } this.lpc ||= bq('lp', 7200, .7, sr); filt(dl, this.lpc, this.lp[0], 0, n); filt(dr, this.lpc, this.lp[1], 0, n); } // tape
    this.hpc ||= bq('hp', 34, .7, sr); filt(dl, this.hpc, this.hp[0], 0, n); filt(dr, this.hpc, this.hp[1], 0, n);
    // gentle bus compressor, then a soft ceiling
    const G = db(TRIM[this.style]) * .5; let e = this.env; const at = 1 - Math.exp(-1 / (sr * .012)), re = 1 - Math.exp(-1 / (sr * .16)); let g = this.cg ?? 1; for (let i = 0; i < n; i++) { const a = dl[i] * G, b = dr[i] * G, x = (a * a + b * b) * .5; e += (x - e) * (x > e ? at : re); if ((i & 15) === 0) { const l = 10 * Math.log10(e + 1e-9), over = l + 17; g = db(over > 0 ? -over * .5 : 0); } OL[off + i] = soft(a * g); OR[off + i] = soft(b * g); } this.env = e; this.cg = g; this.pos += n;
  }
}

// ------------------------------------------------------------------ pursuit score: three stems in D that loop together
export function tension(sr) {
  const bank = new Bank(sr), bpm = 132, sp = 60 / bpm / 4, bars = 8, n = Math.round(bars * 16 * sp * sr), mk = () => new Float32Array(n), put = (o, i, t, m, d, g, v = 0, side = 0) => { const b = bank.get(i, m, d * sp, g, v), x = side ? b[1] || b[0] : b[0], G = g; let p = Math.round(((t % (bars * 16)) + bars * 16) % (bars * 16) * sp * sr) % n; for (let k = 0; k < x.length; k++) { o[p] += x[k] * G; if (++p === n) p = 0; } }, r = rng(4242), A = mk(), B = mk(), L = mk(), R = mk(), roots = [38, 38, 38, 38, 39, 39, 36, 38];
  for (let b = 0; b < bars; b++) { const T = b * 16, q = roots[b];
    for (let s = 0; s < 16; s += 2) put(A, 'bsyn', T + s, q, 1.5, s % 8 ? .45 : .75); put(A, 'imp', T, 0, 1, .28); put(A, 'dhum', T, 0, 1, .55); put(A, 'dhum', T + 3, 0, 1, .32); // heartbeat
    for (let s = 0; s < 16; s++) put(B, s % 4 === 2 ? 'tak' : 'hat', T + s, 0, 1, s % 4 === 2 ? .5 : .28 + (s % 2 ? 0 : .12), s % 3); for (const [s, i, v] of [[0, 'dhum', .9], [3, 'dhum', .6], [6, 'dhum', .8], [8, 'tak', .8], [10, 'dhum', .8], [11, 'tak', .5], [12, 'ge', .9], [14, 'tak', .8], [15, 'tak', .6]]) put(B, i, T + s, 0, 1, v * .8, (s + b) % 3); if (b % 4 === 3) for (let s = 8; s < 16; s++) put(B, 'tom', T + s, 55 - s, 1, .3 + s * .035);
    const O = [[62, 65, 69, 65], [62, 65, 70, 65], [62, 65, 69, 65], [62, 65, 74, 69], [63, 67, 70, 67], [63, 67, 75, 70], [60, 63, 67, 72], [61, 64, 69, 73]][b]; for (let s = 0; s < 16; s++) { const m = O[s % 4], v = (s % 4 ? .5 : .8) * .55; put(L, 'stab', T + s, m, .8, v); put(R, 'stab', T + s, m, .8, v, 0, 1); } for (const m of [74 + (b >> 1), 75 + (b >> 1)]) { put(L, 'str', T, m, 16, .34); put(R, 'str', T, m, 16, .34, 0, 1); } }
  return [finish([A], sr, -26, { loop: true, ceil: .8 }), finish([B], sr, -25, { loop: true, ceil: .8 }), finish([L, R], sr, -26, { loop: true, ceil: .8 })];
}
