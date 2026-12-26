// Arranges and mixes the radio songs, bar by bar, into a continuous stereo stream; also renders the pursuit score stems.
import { TAU, clamp, db, rng, hash, Svf, bq, filt, finish, soft, mtof } from './dsp.js';
import { Bank, INST, Line } from './instruments.js';
import { STATIONS, JINGLES, MODES, parseMelody, parseChords, parseForm, degree } from './songs.js';

// mix per style: instrument: [level dB, pan, reverb, delay, ducked by the kick]
const SOFT = { kickS: [-5.5, 0, .02, 0, 0], snrL: [-9, .04, .14, 0, 0], snrC: [-9, 0, .26, 0, 0], brs: [-12, .14, .12, 0, 0], ride: [-18, .28, .1, 0, 0], rim: [-14, -.15, .22, .06, 0], hat: [-13, .24, .03, 0, 0], ohat: [-16, .2, .06, 0, 0], shk: [-18, -.34, .06, 0, 0], clap: [-14, .05, .24, 0, 0], tom: [-13, 0, .2, 0, 0], ge: [-11, -.1, .14, 0, 0], na: [-19, .18, .24, 0, 0], crackle: [-25, 0, 0, 0, 0], whoosh: [-27, 0, .2, 0, 0], imp: [-17, 0, .2, 0, 0],
  ep: [-11, 0, .2, .05, .35], gtr: [-8, .1, .26, .14, .12], koto: [-8.5, -.08, .4, .2, 0], kal: [-10, -.16, .36, .26, .1], vib: [-9.5, .08, .32, .14, .12], flute: [-12.5, .05, .46, .18, .08], saw: [-14, 0, .34, .24, .12], bel: [-14, .12, .42, .3, .1], chop: [-16, .32, .12, .08, .2], arp: [-15.5, 0, .22, .3, .35], ub: [-6.5, 0, .02, 0, .3], fb: [-7.5, 0, 0, 0, .35], wpd: [-19, 0, .28, 0, .4], str: [-22, 0, .4, 0, .3] };
export const MIX = {
  lofi: { kickS: [-5, 0, .02, 0, 0], snrL: [-7, .04, .12, 0, 0], rim: [-12, -.15, .14, 0, 0], hat: [-8, .2, .03, 0, 0], shk: [-15, -.3, .05, 0, 0], ohat: [-10, .2, .05, 0, 0], crackle: [-23, 0, 0, 0, 0], ep: [-10, -.06, .2, .04, .4], bass: [-5, 0, 0, 0, .45], gtr: [-7, .16, .28, .2, .15], bel: [-7, -.2, .4, .3, .2], pad: [-19, 0, .3, 0, .4], flute: [-11, .05, .45, .2, .1] },
  dust: SOFT, mati: SOFT,
  drift: { ...SOFT, wpd: [-16.5, 0, .4, 0, .15], kal: [-14, -.2, .5, .34, 0], ub: [-8.5, 0, .05, 0, .1], kickS: [-11, 0, .1, 0, 0], koto: [-7, -.06, .46, .24, 0] },
  city: { ...SOFT, kickS: [-4.5, 0, .02, 0, 0], ep: [-12, 0, .18, .05, .3] },
  drive: { ...SOFT, kickS: [-5, 0, .03, 0, 0], snrC: [-10, 0, .4, 0, 0], wpd: [-16, 0, .32, 0, .5], fb: [-8, 0, 0, 0, .6], ep: [-14, 0, .3, .1, .4] },
  rock: { ...SOFT, kick: [-6, 0, .03, 0, 0], snrR: [-7, .03, .2, 0, 0], hat: [-10.5, .28, .03, 0, 0], ohat: [-9.5, .28, .06, 0, 0], ride: [-14.5, .3, .08, 0, 0], crash: [-15, -.25, .16, 0, 0], tom: [-10, -.1, .16, 0, 0], pw: [-8, 0, .05, 0, 0], ldg: [-13.5, .04, .2, .2, 0], gtr: [-9, -.2, .26, .2, 0], fb: [-9, 0, 0, 0, .12], wpd: [-20, 0, .3, 0, 0], ep: [-14, 0, .2, 0, 0], str: [-20, 0, .34, 0, 0] },
  pop: { ...SOFT, kick: [-5.5, 0, .01, 0, 0], clap: [-8.5, .04, .16, 0, 0], snap: [-12, -.1, .14, 0, 0], snrC: [-11, 0, .2, 0, 0], hat: [-9.5, .24, .03, 0, 0], ohat: [-8.5, .2, .05, 0, .2], shk: [-13, -.3, .05, 0, 0], stab: [-13, 0, .16, .06, .7], pad: [-18, 0, .3, 0, .7], bsyn: [-9, 0, 0, 0, .55], plk: [-9, .1, .2, .22, .3], vox: [-13, 0, .26, .18, .15], mar: [-9, -.12, .22, .2, .15], str: [-18, 0, .34, 0, .4], arp: [-16, 0, .2, .3, .5], ep: [-12, 0, .2, .05, .4], riser: [-24, 0, .1, 0, 0], crash: [-16.5, .2, .2, 0, 0], saw: [-13, 0, .26, .2, .2] },
  trap: { ...SOFT, kick: [-6.5, 0, 0, 0, 0], b8: [-5.5, 0, 0, 0, .25], b8u: [-5.5, 0, 0, 0, .25], snrT: [-8, 0, .16, 0, 0], clap: [-13, .05, .24, 0, 0], hatT: [-11, .16, .02, 0, 0], ohat: [-12.5, .2, .05, 0, 0], rim: [-15, -.3, .2, .1, 0], bel: [-10.5, .12, .4, .28, .1], koto: [-9, -.1, .3, .22, .1], flute: [-10.5, 0, .4, .22, .1], str: [-17, 0, .36, 0, .15], pad: [-18, 0, .36, 0, .2], wpd: [-18, 0, .36, 0, .2], ep: [-12, 0, .3, .12, .2], imp: [-14, 0, .2, 0, 0], riser: [-26, 0, .1, 0, 0], ub: [-8, 0, 0, 0, 0] },
};
// makes the kept songs play at -18 LUFS; the new ones have their own trim on top
export const TRIM = 12.8;
const ROOM = { megh: { sec: 2.1, damp: .3, lp: 7600, wow: 1 }, neon: { sec: 1.9, damp: .4, lp: 10500, wow: .4 }, jonaki: { sec: 2.1, damp: .3, lp: 7200, wow: 1 } }; // size of the room, tape
/** Newer styles are brighter and steadier than the old tape. */
const TONE = { rock: { lp: 13000, wow: .06 }, pop: { lp: 15000, wow: .05 }, trap: { lp: 13500, wow: .12 } };

const near = (pc, m) => { let x = m - ((m - pc) % 12 + 12) % 12; if (m - x > 6) x += 12; return x; };
const scaleMove = (m, dir, key, mode) => { const S = MODES[mode].map((i) => (i + key) % 12); do m += dir; while (!S.includes(((m % 12) + 12) % 12)); return m; };

/** Second time round: passing notes and turns on long notes. The strong beats stay. */
function vary(notes, r, amt, key, mode) {
  const o = []; notes.forEach((n, i) => { const x = notes[i + 1]; if (n.d >= 4 && x && x.t === n.t + n.d && r() < amt) { const gap = x.m - n.m, dir = gap > 0 ? 1 : -1; if (Math.abs(gap) >= 3) { o.push({ ...n, d: n.d - 2 }, { t: n.t + n.d - 2, d: 2, m: scaleMove(x.m, -dir, key, mode), v: .8 }); return; } if (n.d >= 6) { o.push({ ...n, d: n.d - 4 }, { t: n.t + n.d - 4, d: 2, m: scaleMove(n.m, 1, key, mode), v: .8 }, { t: n.t + n.d - 2, d: 2, m: n.m, v: .8 }); return; } } o.push(n); }); return o;
}

// ------------------------------------------------------------------ arrangers. E(inst, step, midi, velocity, length in steps)
/** Rootless voicings of a chord list; every chord moves as little as possible from the one before. */
function voicings(bars) {
  let prev = null; return bars.map((ch) => ch.map((k) => {
    const pcs = k.pcs.length > 4 ? k.pcs.slice(1) : k.pcs, n = pcs.length, S = [...new Set(pcs)].sort((a, b) => a - b); let best = null, bc = 1e9;
    for (let r = 0; r < n; r++) for (const lo of [48, 60]) for (const drop of [0, 1]) { const v = []; let x = lo + S[r]; for (let i = 0; i < n; i++) { const p = lo + S[(r + i) % n] + (r + i >= n ? 12 : 0); v.push(p); x = p; } if (drop) v[n - 2] -= 12; v.sort((a, b) => a - b); if (v[0] < 51 || x > 77) continue; let c = Math.abs((v[0] + v[n - 1]) / 2 - 62) * .7; for (let i = 1; i < n; i++) if (v[i] - v[i - 1] === 1) c += v[i] < 60 ? 9 : 6; for (let i = 0; i < n; i++) for (let j = i + 2; j < n; j++) if (v[j] - v[i] === 13) c += 7; if (v[1] - v[0] < 3 && v[0] < 55) c += 4; if (prev) for (let i = 0; i < n; i++) c += Math.abs(v[i] - (prev[i] ?? prev[prev.length - 1])) * .8; if (c < bc) { bc = c; best = v; } }
    return prev = best;
  }));
}
/** Takes the note out of the chord that would rub against the tune, a semitone away or an octave more. */
const clear = (v, notes) => v.filter((x) => !notes.some((n) => { const q = ((n.m - x) % 12 + 12) % 12; return (q === 1 || q === 11) && n.d >= 2; }));
const comp = (E, i, v, t, d, vel, roll = .1, spread = .45) => v.forEach((m, j) => E(i, t + j * roll, m, vel, d, { pan: v.length > 1 ? (j / (v.length - 1) - .5) * 2 * spread * (j & 1 ? 1 : -1) : 0 }));
const lead = (E, c, k = 1) => { const S = c.sec.name, L = c.lead && (c.pass && c.lead[S + 2] || c.lead[S]); if (L) for (const [i, o, v] of L) for (const n of c.notes) E(i, n.t, n.m + o, v * k * (n.v || 1) * (n.t % 8 ? .92 : 1), n.d * .97, i === 'flute' || i === 'saw' || i === 'ldg' ? { glide: n.d >= 4 ? .07 : .045 } : null); };
/** A small answer in the gap that the tune leaves at the end of a bar. */
const reply = (E, c, i, vel, p = .75) => { const l = c.notes[c.notes.length - 1], end = l ? l.t + l.d : 0; if (end > 10 || c.r() > p) return; const v = clear(c.v[c.v.length - 1], c.notes).map((m) => m + 12), n = v.length, up = c.bar & 1; [10, 12, 13].forEach((s, k) => E(i, s, v[up ? (k + 1) % n : (n * 2 - 1 - k) % n], vel * (1 - k * .15), 3)); };
const crackle = (E, c) => { if (c.bar % Math.max(1, Math.round(6 / (c.stepSec * c.steps))) === 0) E('crackle', 0, 0, 1); };
const under = (E, c, i, P) => { const [a, b = a] = c.ch, R = near(a.root, 40), R2 = near(b.root, 40), f = near(a.pcs[2], R + 7); for (const [s, w, v, d] of P) E(i, s, s >= 8 && c.ch.length > 1 ? R2 : w === 5 ? f : w === 8 ? R + 12 : R, v, d); };

/** Lo-fi: hop (dusty drums), jazz (brushes, ride, walking bass), slow (rim shots). */
function dust(E, c) {
  const { sec, bar: b, r, nx, ch, pass, feel } = c, S = sec.name, out = S === 'out', end = out && c.last, thin = S === 'c' || S === 'intro' && b < 2 || out && b >= 2, V = c.v.map((v) => clear(v, c.notes)); c.cut = S === 'intro' ? 1100 + b * 1600 : out ? 5200 - b * 1100 : S === 'c' ? 3000 : 16000; crackle(E, c);
  if (end) { comp(E, 'ep', c.v[0], 0, 12, .7, .35); E('ub', 0, near(ch[0].root, 40), .7, 11); E('kal', 6, c.v[0][3] + 12, .35, 6); return; }
  if (feel === 'jazz') {
    if (!thin || S === 'c') { for (const [s, v] of [[0, .8], [4, 1], [7, .5], [8, .8], [12, 1], [15, .5]]) E('ride', s, 0, v * (S === 'c' ? 1 : .8)); E('brs', 4.05, 0, .8); E('brs', 12.05, 0, .9); if (r() < .35) E('brs', 9, 0, .35); }
    if (!thin) { E('kickS', 0, 0, .7); if (b % 2) E('kickS', 10, 0, .55); if (r() < .3) E('rim', 14, 0, .5); }
  } else if (feel === 'slow') {
    if (!thin) { E('kickS', 0, 0, .85); E('kickS', b % 2 ? 7 : 10, 0, .6); E('rim', 4.1, 0, .8); E('rim', 12.1, 0, .9); if (b % 4 === 3) E('rim', 15, 0, .4); } if (!(S === 'intro' && b < 2)) for (let s = 0; s < 16; s += 2) E('shk', s, 0, s % 4 ? .8 : .5);
  } else {
    if (!thin) { for (const [s, v] of [[[0, 1], [10, .8]], [[0, 1], [7, .6], [10, .75]], [[0, 1], [10, .8], [15, .4]], [[0, 1], [6, .55], [10, .7]]][b % 4]) E('kickS', s, 0, v); E('snrL', 4.14, 0, .85); E('snrL', 12.2, 0, .95); if (r() < .3) E('snrL', 15, 0, .22); if (r() < .25) E('snrL', 7, 0, .18); } else if (S === 'c') { E('rim', 4, 0, .7); E('rim', 12, 0, .8); }
    if (!(S === 'intro' && b < 1)) for (let s = 0; s < 16; s += 2) { E('hat', s, 0, (s % 4 ? .85 : .5) + r() * .15); if (r() < .16) E('hat', s + 1, 0, .3); } if (S === 'b' && b % 4 === 3) E('ohat', 14, 0, .55);
  }
  // Rhodes: laid back, rolled from below, never twice the same bar
  if (ch.length > 1) { comp(E, 'ep', V[0], 0, 6, .8); comp(E, 'ep', V[1], 8, 6, .75); }
  else if (feel === 'jazz') { const P = [[[0, 5, .75], [7, 4, .5]], [[3, 3, .55], [10, 4, .65]], [[0, 9, .75]], [[4, 2, .5], [7, 6, .65]]][b % 4]; for (const [s, d, v] of P) comp(E, 'ep', V[0], s, d, v, .07); }
  else { comp(E, 'ep', V[0], .1, b % 2 ? 6 : 9, .85, .13); if (b % 2) comp(E, 'ep', V[0], 10, 5, .55, .08); else if (r() < .5) comp(E, 'ep', V[0].slice(1), 11, 4, .4, .06); }
  if (S === 'b' || S === 'c' || pass > 1) V.forEach((v, i) => { for (const m of v) E('wpd', i * 8, m, .75, 16 / V.length); });
  // bass
  const R = near(ch[0].root, 40), N2 = near(nx.root, 40); if (feel === 'jazz' && !thin) { const q = ch[ch.length - 1], t3 = near(q.pcs[1], R + 4), t5 = near(q.pcs[2], R + 7), L = ch.length > 1 ? near(q.root, 40) : t5; const w4 = [near(q.pcs[1], N2), near(q.pcs[2], N2), near(q.root, N2)].filter((m) => m !== N2).sort((x, y) => Math.abs(x - N2) - Math.abs(y - N2))[0]; E('ub', 0, R, .9, 3.6); E('ub', 4, ch.length > 1 ? near(ch[0].pcs[2], R + 7) : t3, .7, 3.4); E('ub', 8, L, .8, 3.6); E('ub', 12, w4, .7, b % 2 ? 1.8 : 3.4); if (b % 2) E('ub', 15, N2 - 1, .4, .8); }
  else { under(E, c, 'ub', thin ? [[0, 1, .75, 12]] : ch.length > 1 ? [[0, 1, .9, 6], [8, 1, .85, 5]] : b % 2 ? [[0, 1, .9, 5.5], [7, 1, .5, 2], [10, 5, .65, 3]] : [[0, 1, .9, 7], [10, 8, .5, 2.5]]); if (!thin && b % 2) E('ub', 14, N2 + (r() < .5 ? 2 : -1), .45, 1.7); }
  lead(E, c); if (S !== 'intro' || b > 1) reply(E, c, 'kal', S === 'b' ? .3 : .42); if (S === 'intro' && b < 2) [4, 6, 10].forEach((s, k) => E('kal', s, c.v[0][k + 1 & 3] + 12, .4, 4));
}
/** Ambient: long pads, a kalimba that turns slowly, koto. */
function drift(E, c) {
  const { sec, bar: b, r, ch, pass } = c, S = sec.name, end = S === 'out' && c.last, V = clear(c.v[0], c.notes); c.cut = S === 'intro' ? 900 + b * 700 : S === 'b' ? 9000 : 5200; crackle(E, c);
  for (const m of V) E('wpd', 0, m, S === 'intro' && !b ? .7 : .9, 16); E('ub', 0, near(ch[0].root, 40), .75, end ? 14 : 13); if (end) { comp(E, 'koto', c.v[0], 0, 12, .55, 1); return; }
  if (S !== 'a' || pass) comp(E, 'ep', V, 8.1, 7, .45, .3);
  const up = V.map((m) => m + 12), n = up.length, P = S === 'c' ? [0, 3, 6, 8, 11, 14] : S === 'b' ? [2, 6, 10, 14] : [2, 6, 11, 14]; P.forEach((s, i) => { if (r() > .1) E('kal', s, up[(i * (b & 1 ? 1 : n - 1) + b) % n] + (S === 'c' && i === 4 ? 12 : 0), .42 + .2 * r(), 5); });
  if (S === 'c' || S === 'b' && pass || S === 'a' && pass) { E('kickS', 0, 0, .7); if (b & 1) E('kickS', 10, 0, .4); E('rim', 12, 0, .4); for (let s = 2; s < 16; s += 4) E('shk', s, 0, .55); }
  if (S === 'c') [0, 4, 7].forEach((s, k) => { if (!(b & 1)) E('koto', s, c.v[0][3 - k] + 12, .55 - k * .08, 6); }); lead(E, c);
}
/** City pop, and its softer sister (feel soul): round syncopated bass, guitar chops, electric piano, warm chords. */
function city(E, c) {
  const { sec, bar: b, r, ch, nx, pass, feel, last } = c, S = sec.name, soul = feel === 'soul', end = S === 'out' && last, thin = S === 'c' && b < 4 || S === 'intro' && b < sec.bars / 2 || S === 'out' && b >= sec.bars / 2, V = c.v.map((v) => clear(v, c.notes)); c.cut = S === 'intro' ? 1300 + b * 1100 : S === 'c' ? 3600 : S === 'out' ? 7000 - b * 600 : 16000;
  if (end) { comp(E, 'ep', c.v[0], 0, 12, .75, .3); E('fb', 0, near(ch[0].root, 40), .7, 9); return; }
  if (!thin) { for (const [s, v] of soul ? (b & 1 ? [[0, 1], [7, .6], [10, .8]] : [[0, 1], [10, .75]]) : b & 1 ? [[0, 1], [6, .6], [8, .85], [14, .4]] : [[0, 1], [8, .9], [10, .5]]) E('kickS', s, 0, v); E('snrC', 4.04, 0, .85); E('snrC', 12.06, 0, .92); if (S === 'b') { E('clap', 4.05, 0, .7); E('clap', 12.05, 0, .8); } if (r() < .4) E('snrC', 15, 0, .16); if (last && S !== 'out') { E('tom', 13, 50, .5); E('tom', 14, 47, .55); E('tom', 15, 43, .6); } }
  if (!(S === 'intro' && b < 1)) for (let s = 0; s < 16; s++) if (soul ? s % 2 === 0 || r() < .2 : s % 4 !== 3 || r() < .5) E('hat', s, 0, (s % 4 === 2 ? .85 : s % 2 ? .3 : .55) + r() * .1); if (S === 'b' && b & 1 && !thin) E('ohat', 14, 0, .6);
  const two = ch.length > 1; if (thin) { V.forEach((v, i) => comp(E, 'ep', v, i * 8, two ? 7 : 13, .75, .15)); } else if (two) { comp(E, 'ep', V[0], 0, 5, .8, .06); comp(E, 'ep', V[1], 7, 6, .75, .06); } else if (soul) { comp(E, 'ep', V[0], 0, 5, .8, .08); comp(E, 'ep', V[0], b & 1 ? 7 : 10, 4, .55, .06); } else { comp(E, 'ep', V[0], 0, 3, .8, .05); comp(E, 'ep', V[0], 6, 2, .6, .04); if (b & 1) comp(E, 'ep', V[0], 11, 3, .55, .04); }
  if (!thin && (S !== 'a' || pass || b >= 8)) for (const [s, v] of soul ? [[4, .7], [11, .5], [14, .6]] : [[2, .6], [3, .4], [7, .7], [10, .55], [14, .7], [15, .4]]) { const k = V[two && s >= 8 ? 1 : 0].map((m) => m < 60 ? m + 12 : m); k.slice(-3).forEach((m, j) => E('chop', s + j * .04, m, v, .8)); }
  if (S === 'b' || S === 'c' || S === 'intro') V.forEach((v, i) => { for (const m of v) E('wpd', i * 8, m, .8, 16 / V.length); }); if (S === 'b' && pass) { const t = V[0][V[0].length - 1] + 12; E('str', 0, t > 83 ? t - 12 : t, .7, two ? 7 : 15); }
  under(E, c, 'fb', thin ? [[0, 1, .75, 10]] : two ? [[0, 1, .95, 3], [6, 8, .5, 1], [8, 1, .9, 3.5]] : soul ? b & 1 ? [[0, 1, .95, 4], [7, 1, .6, 1.5], [10, 5, .7, 2.5]] : [[0, 1, .95, 5], [8, 8, .5, 1], [10, 1, .75, 3]] : b & 1 ? [[0, 1, .95, 2.4], [3, 8, .5, .8], [6, 1, .8, 1.6], [8, 5, .8, 2], [11, 8, .55, .9]] : [[0, 1, .95, 2.4], [3, 1, .5, .8], [6, 8, .7, 1], [8, 1, .85, 1.8], [10, 5, .65, 1.6]]); if (!thin) E('fb', 14, near(nx.root, 40) + (b & 1 ? -1 : 2), .55, 1.5);
  lead(E, c); if (S === 'a' || S === 'c') reply(E, c, 'kal', .34, .6); if (S === 'intro' && !thin) [0, 3, 6, 10].forEach((s, k) => E('vib', s, c.v[0][3 - k & 3] + 12, .42, 3));
}
/** Late drive: a pulse in the bass, slow broken chords, wide pads, one long line on top. */
function drive(E, c) {
  const { sec, bar: b, r, ch, pass, last } = c, S = sec.name, end = S === 'out' && last, dr = S === 'a' || S === 'b' || S === 'intro' && b >= 4 || S === 'c' && b >= 4 || S === 'out' && b < 4, V = clear(c.v[0], c.notes); c.cut = S === 'intro' ? 700 + b * 500 : S === 'c' ? 1800 + b * 700 : S === 'out' ? 5200 - b * 550 : S === 'b' ? 12000 : 6500;
  for (const m of V) E('wpd', 0, m, .9, 16); const R = near(ch[0].root, 40); if (end) { E('fb', 0, R, .7, 12); comp(E, 'ep', c.v[0], 0, 12, .6, .4); return; }
  if (dr) { E('kickS', 0, 0, 1); E('kickS', 8, 0, .85); if (b & 1) E('kickS', 10, 0, .5); if (S !== 'intro') { E('snrC', 4, 0, .85); E('snrC', 12, 0, .92); } for (let s = 0; s < 16; s += 2) E('hat', s, 0, s % 4 ? .8 : .45); if (last && S !== 'out') { E('tom', 12, 48, .5); E('tom', 14, 43, .6); } }
  if (dr) for (let s = 0; s < 16; s += 2) E('fb', s, s === 14 && b & 1 ? R + 12 : R, s % 4 ? .75 : .6, 1.5); else E('fb', 0, R, .7, 13);
  const A = [...V, ...V.map((m) => m + 12)].filter((m) => m >= 59).slice(0, 6), n = A.length, k = b >> 1 & 1; for (let s = 0; s < 16; s += S === 'c' || S === 'intro' && b < 4 ? 2 : 1) { if (s % 4 === 3 && r() < .45) continue; const q = (k ? s * 2 : s) % (n * 2 - 2), m = A[q < n ? q : n * 2 - 2 - q]; E('arp', s, m, (s % 4 ? .5 : .75) * (S === 'b' ? .75 : 1), 1.4, { pan: s & 1 ? .4 : -.4 }); }
  if (S === 'b' || S === 'c') comp(E, 'ep', V, 0, 9, .6, .12); if (S === 'b' && pass) { const t = V[V.length - 1] + 12; E('str', 0, t > 83 ? t - 12 : t, .7, 15); } lead(E, c); if (S === 'c' || S === 'a' && pass) reply(E, c, 'bel', .3, .8);
}
/** The old tunes in new clothes: plucked guitar, soft pads, bamboo flute, fingertips on a tabla. */
function mati(E, c) {
  const { sec, bar: b, r, ch, pass, steps, last } = c, S = sec.name, six = steps === 12, end = S === 'out' && last, V = clear(c.v[0], c.notes), R = near(ch[0].root, 40); c.cut = S === 'intro' ? 1500 + b * 1200 : S === 'out' ? 5000 : 14000; crackle(E, c);
  E('ub', 0, R, .8, end ? steps - 2 : six ? 5 : 7); if (end) { comp(E, 'gtr', c.v[0], 0, steps - 2, .55, .5); return; } if (S !== 'intro') E('ub', six ? 6 : 8, near(ch[0].pcs[2], R + 7), .5, six ? 4 : 5);
  const P = six ? [[0, 0], [2, 2], [4, 1], [6, 3], [8, 2], [10, 1]] : [[0, 0], [3, 2], [6, 1], [8, 3], [11, 2], [14, 1]]; for (const [s, k] of P) if (r() > .08) E('gtr', s, c.v[0][k] && V.includes(c.v[0][k]) ? c.v[0][k] : V[k % V.length], (s ? .36 : .5) * (S === 'intro' ? 1.3 : 1), 4, { pan: -.3 }); if (S !== 'a' || pass) for (const m of V) E('wpd', 0, m, .85, steps); if (S === 'b' || S === 'c') comp(E, 'ep', V, 0, steps * .6, .5, .2);
  if (S !== 'intro' && S !== 'out' && (pass || S !== 'a' || b >= 4)) { E('kickS', 0, 0, .7); for (const [s, i, v] of six ? [[4, 'na', .5], [6, 'ge', .5], [10, 'na', .6]] : [[4, 'na', .6], [7, 'ge', .4], [10, 'ge', .5], [12, 'na', .7]]) if (r() > .08) E(i, s, 0, v); E('rim', six ? 6 : 12, 0, .45); for (let s = 0; s < steps; s += 2) E('shk', s, 0, s % 4 ? .7 : .45); }
  const o = c.lead; if (o) lead(E, c); if (!six) reply(E, c, 'kal', .34, .7); else if (!c.notes.length || c.notes[c.notes.length - 1].t + c.notes[c.notes.length - 1].d <= 8) E('kal', 10, V[V.length - 1] + 12, .35, 4);
}
function lofi(E, c) {
  const { sec, bar: b, last, r, ch, nx, notes, pass } = c, S = sec.name, dr = !(S === 'intro' && b < 2) && !(S === 'out' && b > 1), thin = S === 'brk'; c.cut = S === 'intro' ? 900 + b * 1500 : thin ? 1900 : 18000;
  if (b % Math.max(1, Math.round(6 / (c.stepSec * 16)) - 0) === 0) E('crackle', 0, 0, 1);
  if (dr && !thin) { E('kickS', 0, 0, 1); if (b % 2) { E('kickS', 7, 0, .7); E('kickS', 10, 0, .85); } else { E('kickS', 10, 0, .9); if (r() < .4) E('kickS', 15, 0, .5); } E('snrL', 4.12, 0, .85); E('snrL', 12.16, 0, .95); if (r() < .35) E('snrL', 15, 0, .25); if (r() < .3) E('snrL', 7, 0, .2); }
  if (dr || S === 'brk') for (let s = 0; s < 16; s += 2) { E('hat', s, 0, (s % 4 ? .9 : .55) + r() * .2); if (r() < .22) E('hat', s + 1, 0, .4); } if (S === 'b' && b % 2) E('ohat', 14, 0, .6); if (thin) { E('rim', 4, 0, .8); E('rim', 10, 0, .5); E('rim', 12, 0, .8); }
  // chords: rootless voicings, played a little late and rolled
  const half = ch.length > 1; ch.forEach((k, i) => { const t0 = i * 8, v = clear(c.v[i], notes), roll = .10; const hit = (s, len, vel) => v.forEach((m, j) => E('ep', s + j * roll, m, vel * (.85 + r() * .2), len)); hit(t0, half ? 6 : b % 2 ? 6 : 9, .85); if (!half) { if (b % 2) { hit(7, 2, .5); hit(10, 5, .7); } else if (r() < .7) hit(10, 5, .6); } });
  if (S === 'b' || S === 'brk') for (const m of clear(c.v[0], notes)) E('pad', 0, m, .8, 16);
  const R = near(ch[0].root, 38), R2 = near(ch[ch.length - 1].root, 38); if (!thin || b % 2 === 0) { E('bass', 0, R, .95, half ? 6 : 6.5); if (half) { E('bass', 8, R2, .85, 5); } else { if (b % 2) E('bass', 7, R, .6, 2); E('bass', 10, b % 2 ? R + 7 : R + 12, .65, 3); } if (!thin) E('bass', 14, near(nx.root, 38) + (r() < .5 ? 1 : -2), .5, 1.8); }
  const o = c.low ? 12 : 0; for (const n of notes) { if (S === 'a') { E('gtr', n.t, n.m + o, .85 * (n.v || 1), n.d); if (n.d >= 6 && r() < .5) E('gtr', n.t + .12, near(ch[0].pcs[1], n.m + o - 4), .4, n.d); if (pass > 1) E('bel', n.t, n.m + 12, .4, n.d); } else if (S === 'b') { E(pass ? 'flute' : 'bel', n.t, n.m + (pass ? o : 12), .8, n.d * .95, { glide: .06, orn: null }); if (pass) E('gtr', n.t, n.m + o, .35, n.d); } }
}
const fill = (E, k = 1) => [[12, 52, .7], [13, 52, .5], [14, 47, .8], [15, 43, .9]].forEach(([s, m, v]) => E('tom', s, m, v * k));
/** Rock: a clean guitar in the verse, then the wall of guitars. */
function rock(E, c) {
  const { sec, bar: b, r, ch, pass, last } = c, S = sec.name, end = S === 'out' && last, soft = S === 'a' || S === 'intro' || S === 'out'; c.cut = soft ? 7000 : 18000;
  const R = near(ch[0].root, 46), L = R - 12 < 29 ? R : R - 12; if (end) { E('pw', 0, R, 1, 14); E('fb', 0, L, .9, 14); E('crash', 0, 0, .9); E('kick', 0, 0, 1); return; }
  if (soft) {
    const V = clear(c.v[0], c.notes), n = V.length; for (let s = 0; s < 16; s += 2) E('gtr', s, V[[0, 2, 1, 2, 0, 2, 1, 2][s >> 1] % n] + (s === 6 && n < 4 ? 12 : 0), s % 8 ? .5 : .7, 4, { pan: s & 2 ? .25 : -.2 }); if (pass || S !== 'a') for (const m of V) E('wpd', 0, m, .8, 16);
    if (S !== 'intro' || b >= 2) { E('fb', 0, L, .7, 14); E('kick', 0, 0, .7); if (b & 1) E('kick', 10, 0, .5); E('rim', 8, 0, .8); for (let s = 0; s < 16; s += 4) E('hat', s, 0, .6); } if (last) fill(E, .9); lead(E, c, .9); return;
  }
  for (const [s, d, v] of [[0, 7.7, 1], [8, 5.7, .9], [14, 1.8, .8]]) E('pw', s, R, v, d); for (let s = 0; s < 16; s += 2) E('fb', s, L, s % 4 ? .72 : .9, 1.7);
  if (b % 4 === 0) E('crash', 0, 0, .85); E('kick', 0, 0, 1); E('kick', b & 1 ? 7 : 10, 0, .8); E('snrR', 4, 0, .9); E('snrR', 12, 0, 1);
  for (let s = 0; s < (last ? 12 : 16); s += 2) E(S === 'c' ? 'ride' : 'ohat', s, 0, s % 4 ? .55 : .85); if (last) fill(E); else if (r() < .3) E('snrR', 15, 0, .25); lead(E, c);
}
/** Pop. Sections a verse, p the climb, b the hook, c the quiet middle. feel: dance (four on the floor), synth (eighties), bright (sunny, wooden bars), soft. */
function pop(E, c) {
  const { sec, bar: b, r, ch, nx, pass, feel, last } = c, S = sec.name, half = sec.bars / 2, end = S === 'out' && last, V = c.v.map((v) => clear(v, c.notes)), up = S === 'p', hook = S === 'b', thin = S === 'c' && b < half || S === 'intro' && b < half || S === 'out' && b >= half, left = sec.bars - b; c.cut = S === 'intro' ? 1500 + b * 1400 : S === 'c' ? 3200 + b * 900 : up ? 3500 + b * 1300 : S === 'a' ? 8000 : 18000;
  const B = near(ch[0].root, 40), B2 = near(ch[ch.length - 1].root, 40); if (end) { comp(E, 'ep', c.v[0], 0, 12, .8, .3); E('bsyn', 0, B, .8, 8); E('kick', 0, 0, .9); return; }
  // drums
  if (!thin) {
    if (up && last) { for (let s = 0; s < 16; s += b & 1 || sec.bars < 8 ? 2 : 4) if (s < 14) E('snrC', s, 0, .45 + s * .035); }
    else if (feel === 'dance') { for (const s of [0, 4, 8, 12]) E('kick', s, 0, S === 'a' ? .85 : 1); if (!up || b >= half) { E('clap', 4, 0, .9); E('clap', 12, 0, .95); } for (const s of [2, 6, 10, 14]) E(S === 'a' && !pass ? 'hat' : 'ohat', s, 0, .8); }
    else if (feel === 'synth') { E('kick', 0, 0, 1); E('kick', 8, 0, .95); if (b & 1) E('kick', 10, 0, .7); E('snrC', 4, 0, .95); E('snrC', 12, 0, 1); if (hook) { E('clap', 4, 0, .7); E('clap', 12, 0, .75); } for (let s = 0; s < 16; s += 2) E('hat', s, 0, s % 4 ? .9 : .55); }
    else if (feel === 'bright') { for (const [s, v] of [[0, 1], [6, .75], [8, .5], [12, .85]]) if (hook || s !== 8) E('kick', s, 0, v); E(hook ? 'clap' : 'snap', 4, 0, .95); E(hook ? 'clap' : 'snap', 12, 0, 1); for (let s = 0; s < 16; s++) E('shk', s, 0, s % 4 === 2 ? .95 : s & 1 ? .35 : .6); }
    else { E('kick', 0, 0, .95); E('kick', b & 1 ? 7 : 10, 0, .7); E(hook ? 'clap' : 'snap', 4, 0, .9); E(hook ? 'clap' : 'snap', 12, 0, .95); for (let s = 0; s < 16; s += 2) E('hat', s, 0, (s % 4 ? .8 : .5) + r() * .1); }
    if (feel !== 'dance' && last && !up && S !== 'out') { E('tom', 13, 52, .5); E('tom', 14, 47, .6); E('tom', 15, 43, .7); }
  } else for (const s of [4, 12]) E('snap', s, 0, .7);
  if (hook && b % 8 === 0) E('crash', 0, 0, .8); if (up && left === Math.min(sec.bars, Math.ceil(4 / (c.stepSec * 16)))) E('riser', 0, 0, .8);
  // bass
  if (thin) E('bsyn', 0, B, .6, 7); else if (up) for (let s = 0; s < 16; s += 2) E('bsyn', s, s < 8 ? B : B2, .6 + (s % 4 ? 0 : .12), 1.5);
  else if (feel === 'dance') for (const s of [2, 6, 10, 14]) { E('bsyn', s, s < 8 ? B : B2, .95, 1.5); if (hook) E('bsyn', s + 1, (s < 8 ? B : B2) + 12, .5, .8); }
  else if (feel === 'synth') for (let s = 0; s < 16; s += 2) E('bsyn', s, (s < 8 ? B : B2) + (s % 8 === 6 ? 12 : 0), s % 4 ? .75 : .95, 1.5);
  else for (const [s, d, v] of feel === 'bright' ? [[0, 2.6, 1], [3, 2.4, .8], [6, 1.6, .8], [8, 2.6, .9], [12, 3, .85]] : [[0, 5.5, 1], [b & 1 ? 7 : 10, 3.5, .8]]) E('bsyn', s, s < 8 ? B : B2, v, d); if (!thin && !up && b & 1 && feel !== 'dance') E('bsyn', 15, near(nx.root, 40) - 1, .5, .8);
  // chords
  V.forEach((v, i) => { const w = 16 / V.length; if (S !== 'a' || pass || feel === 'soft') for (const m of v) E('pad', i * w, m, hook ? .8 : .95, w); });
  if (hook) { const P = feel === 'dance' ? [0, 3, 6, 8, 11, 14] : feel === 'synth' ? [0, 6, 10] : feel === 'bright' ? [2, 6, 10, 14] : [0, 10]; for (const s of P) for (const m of V[V.length > 1 && s >= 8 ? 1 : 0]) E('stab', s, m, s ? .75 : .9, feel === 'dance' ? 1.6 : feel === 'bright' ? 1 : 3); }
  else if (!up) comp(E, 'ep', V[0], 0, thin ? 13 : 6, .75, .1), !thin && comp(E, 'ep', V[V.length - 1], feel === 'bright' ? 6 : 8, 5, .6, .06);
  if (feel === 'synth' && !thin || up) { const A = [...V[0], ...V[0].map((m) => m + 12)].filter((m) => m >= 60).slice(0, 5), n = A.length; for (let s = 0; s < 16; s++) E('arp', s, A[(s * 2 + (s >> 3)) % n], s % 4 ? .5 : .8, 1.2, { pan: s & 1 ? .4 : -.4 }); }
  if (hook && pass) { const t = V[0][V[0].length - 1] + 12; E('str', 0, t > 83 ? t - 12 : t, .8, 15); } lead(E, c); if (S === 'a' || S === 'c') reply(E, c, 'plk', .34, .6);
}
/** Trap. Half-time drums with rolling hats over a tuned 808. feel: dark, cloud (soft and wide), drill (sliding bass, crooked hats). */
function trap(E, c) {
  const { sec, bar: b, r, ch, pass, feel, last } = c, S = sec.name, half = sec.bars / 2, end = S === 'out' && last, hook = S === 'b', dr = S === 'a' || hook || S === 'out' && b < half, V = clear(c.v[0], c.notes), k4 = b & 3; c.cut = S === 'intro' ? 1100 + b * 700 : S === 'c' ? 2200 + b * 900 : S === 'a' ? 7000 : 15000;
  const B = near(ch[0].root, 38); if (S === 'intro' && !b || S === 'c' && !b) E('imp', 0, 0, .7); if (end) { E('b8', 0, B, .9, 14); comp(E, 'bel', c.v[0].map((m) => m + 12), 0, 10, .4, .5); return; }
  // the 808 and the kick, together
  if (dr) { const P = feel === 'drill' ? [[[0, 5.5], [6, 4.5], [11, 4.7]], [[0, 3], [3, 6.6], [10, 5.6]], [[0, 5.5], [6, 4.5], [11, 4.7]], [[0, 6], [7, 3], [10, 5.7]]][k4] : feel === 'cloud' ? [[[0, 9.5], [10, 5.6]], [[0, 6.5], [7, 8.6]], [[0, 9.5], [10, 5.6]], [[0, 9.5], [11, 2], [13, 2.6]]][k4] : [[[0, 6.5], [7, 2.6], [10, 5.6]], [[0, 2.6], [3, 6.6], [10, 5.6]], [[0, 6.5], [7, 2.6], [10, 5.6]], [[0, 5.6], [6, 3.6], [10, 2.6], [13, 2.7]]][k4]; P.forEach(([s, d], i) => { const slide = d > 4 && (feel === 'drill' ? i === P.length - 1 : hook && k4 === 3 && i === 0); E(slide ? 'b8u' : 'b8', s, B, i ? .85 : 1, d); E('kick', s, 0, i ? .8 : 1); }); }
  else E('b8', 0, B, S === 'c' ? .7 : .45, 12);
  // snare, hats
  if (dr) { if (feel === 'drill') { E('snrT', 8, 0, 1); E('snrT', 14, 0, .85); } else E('snrT', 8, 0, 1); if (hook) E('clap', 8, 0, .9); if (last && S !== 'out') for (let s = 12; s < 16; s++) E('snrT', s, 0, .35 + (s - 12) * .14); }
  else { E('rim', 8, 0, .7); if (S === 'intro' && b >= half) for (let s = 0; s < 16; s += 4) E('hatT', s, 0, .6); }
  if (dr) { const D = feel === 'drill' ? [0, 3, 6, 8, 11, 14] : null, roll = [null, [14, 6], [6, 4], [12, 8]][(b * 5 + (r() * 2 | 0)) & 3]; for (let s = 0; s < 16; s += D ? 1 : 2) { if (D && !D.includes(s) || roll && s >= roll[0] && s < roll[0] + (roll[1] > 6 ? 4 : 2)) continue; E('hatT', s, 0, s % 4 ? .7 : .95); } if (roll) { const [t0, n] = roll, len = n > 6 ? 4 : 2; for (let i = 0; i < n; i++) E('hatT', t0 + i * len / n, 0, .4 + .5 * (i / n), 1, { pan: (i / n - .5) * .5 }); } if (k4 & 1) E('ohat', feel === 'drill' ? 12 : 6, 0, .7); if (hook && r() < .6) E('rim', [3, 5, 11, 13][(r() * 4) | 0], 0, .6); }
  // harmony
  if (feel === 'cloud') { for (const m of V) E('wpd', 0, m, .95, 16); if (hook || S === 'c') comp(E, 'ep', V, 0, 10, .6, .25); } else if (hook || S === 'c' || S === 'intro') for (const m of V) E('pad', 0, m, S === 'intro' ? .7 : .8, 16);
  if (hook && pass) { const t = V[V.length - 1] + 12; E('str', 0, t > 83 ? t - 12 : t, .8, 15); } if (S === 'c' && last) E('riser', Math.max(0, 16 - 4 / c.stepSec), 0, .7);
  lead(E, c, S === 'intro' ? .8 : 1);
}
const STYLE = { lofi, dust, drift, city, drive, mati, rock, pop, trap };

// ------------------------------------------------------------------ song preparation
function prep(song, style) { const steps = song.steps || 16, f = parseForm(song.form), mel = {}, chs = {}; for (const k in song.mel) mel[k] = parseMelody(song.mel[k], song.key, song.mode, steps); for (const k in song.ch) chs[k] = parseChords(song.ch[k]); const vc = {}, lead = song.lead && {}; for (const k in chs) vc[k] = voicings(chs[k]); for (const k in song.lead) lead[k] = song.lead[k].split(' ').map((s) => { const [i, o, v] = s.split(':'); return [i, +o, +v]; }); const main = mel.a, avg = main.reduce((s, n) => s + n.m, 0) / main.length; return { song, steps, form: f, mel, chs, vc, lead, low: avg < 64, stepSec: 60 / song.bpm / 4 * (steps === 12 ? 4 / 6 * 1.0 : 1), style }; }
/** All events of one bar: [{ i, t steps, m, v, d steps, o }]. pass = how many times the playlist has gone round. */
export function barEvents(p, bar, seed = 0) {
  const { song, steps, form, mel, chs } = p; let sec = form.list[0]; for (const s of form.list) if (bar >= s.at) sec = s; const b = bar - sec.at, nm = sec.name, cn = chs[nm] ? nm : 'a', C = chs[cn], ch = C[b % C.length]; const lastOfSec = b === sec.bars - 1, nsec = form.list[sec.i + 1], C2 = lastOfSec && nsec ? chs[nsec.name] || C : C, nx = C2[lastOfSec ? 0 : (b + 1) % C2.length][0];
  const M = mel[nm] || [], len = (song.mel[nm] || '|').split('|').length, round = Math.floor(b / len) + sec.pass, r0 = rng(hash(song.name + nm) + round * 977 + seed * 131), all = round > 0 || seed ? vary(M, r0, Math.min(.55, .22 * (round + seed)), song.key, song.mode) : M, t0 = (b % len) * steps, notes = all.filter((n) => n.t >= t0 && n.t < t0 + steps).map((n) => ({ ...n, t: n.t - t0 }));
  const out = [], r = rng(hash(song.name) + bar * 7331 + seed * 17), c = { sec, bar: b, last: lastOfSec, r, ch, nx, notes, pass: sec.pass, steps, key: song.key, mode: song.mode, stepSec: p.stepSec, low: p.low, cut: 18000, v: p.vc[cn][b % C.length], lead: p.lead, feel: song.feel };
  const E = (i, t, m = 0, v = 1, d = 1, o = null) => { const drum = INST[i]?.drum, h = (r() + r() - 1) * (drum ? .0035 : .007), sw = song.swing && Math.floor(t) % 2 === 1 ? song.swing : 0; out.push({ i, t: t + sw + h / p.stepSec, st: t, m, v: clamp(v * (1 + (r() - .5) * .14), .05, 1.15), d, o }); }; STYLE[p.style](E, c); out.cut = c.cut; out.sec = nm; out.chord = ch; return out;
}
export const prepStation = (i) => STATIONS[i].songs.map((s) => prep(s, s.style || STATIONS[i].style));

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
    if (i !== this.station) this.bank.clear(); this.station = i; const st = STATIONS[i]; this.songs = prepStation(i); this.vo = []; this.pos = 0; const sr = this.sr, room = this.room = ROOM[st.id]; this.dress(this.songs[0]); this.wow = this.wowT; this.rev = new Reverb(sr, room.sec, room.damp); this.fl = new Line(sr, 'flute'); this.sw = new Line(sr, 'saw'); this.lg = new Line(sr, 'ldg');
    this.dN = 0; this.sc = 0; this.scT = 0; this.kicks = []; this.f1 = new Svf(sr); this.f2 = new Svf(sr); this.cut = 18000; this.cutT = 18000; this.dl = new Float32Array(sr * 1.2 | 0); this.dr = new Float32Array(sr * 1.2 | 0); this.dp = 0; this.dz = [0, 0]; this.env = 0; this.hp = [[0, 0], [0, 0]]; this.lp = [[0, 0], [0, 0]]; this.w = new Float32Array(2 * 2048); this.wp = 0; this.ww = 0; this.sin = 0;
    // find the item that is on the air
    let t = sec, k = 0; for (;;) { const d = this.itemLen(k); if (t < d) break; t -= d; if (++k > 4000) { k = 0; t = 0; break; } } this.item = k; const it = this.itemAt(k); this.bar = Math.min(it.bars - 1, Math.floor(t / it.barSec)); this.next = Math.round(.02 * sr); this.section = null; return { song: it.name, bar: this.bar };
  }
  dress(p, bar = 9) { this.mix = MIX[p.style]; this.trim = (p.song.trim || 0) - ([4, 1][bar] || 0); /* a song comes in softly */ const T = TONE[p.style] || this.room; this.lpc = bq('lp', T.lp, .7, this.sr); this.wowT = T.wow; }
  itemAt(k) { const st = STATIONS[this.station]; if (k & 1) return { jingle: 1, bars: 2, barSec: 60 / st.songs[0].bpm * 4, name: st.name }; const n = k >> 1, N = this.songs.length, p = this.songs[n % N], pass = Math.floor(n / N); return { p, pass, tr: [0, 2, -2, 1][pass % 4], bars: p.form.bars + 1, barSec: p.stepSec * p.steps, name: p.song.name }; }
  itemLen(k) { const i = this.itemAt(k); return i.bars * i.barSec; }
  schedule() {
    const it = this.itemAt(this.item), sr = this.sr, B = this.next;
    this.dress(it.p || this.songs[0], it.jingle ? 9 : this.bar); if (it.jingle) { if (this.bar === 0) this.jingle(B, it.barSec * 2); }
    else { const p = it.p; if (!this.bar && this.bank.bytes > 4.5e7) this.bank.clear(); /* memory: no song keeps the notes of the one before */ if (this.bar < p.form.bars) { const ev = barEvents(p, this.bar, it.pass), S = p.stepSec * sr; this.cutT = ev.cut; this.section = ev.sec; this.dly = Math.round(S * 3) % this.dl.length; for (const e of ev) this.voice(e, B + e.t * S, e.d * p.stepSec, it.tr); } else this.cutT = 18000; }
    this.next += Math.round(it.barSec * sr); if (++this.bar >= it.bars) { this.bar = 0; this.item++; }
  }
  voice(e, at, dur, tr) {
    const M = this.mix[e.i]; if (!M) throw new Error('no mix for ' + e.i); if (this.solo && this.solo !== e.i) return; at = Math.max(this.pos, Math.round(at)); const drum = INST[e.i]?.drum;
    if (e.i === 'flute' || e.i === 'saw' || e.i === 'ldg') { (e.i === 'flute' ? this.fl : e.i === 'saw' ? this.sw : this.lg).add(at, at + Math.round(dur * this.sr), e.m + tr, e.v, e.o?.glide ?? .035, e.o?.orn); return; }
    if (e.i === 'kick' || e.i === 'kickS') this.kicks.push(at); const v = drum && !/crackle|riser|whoosh/.test(e.i) ? (at >> 3) % 3 : 0, b = this.bank.get(e.i, e.i === 'tom' ? e.m : drum ? 0 : e.m + tr, dur, e.v, v), g = db(M[0] + this.trim) * (drum ? e.v ** 1.4 : e.v ** 1.2), a = (clamp(M[1] + (e.o?.pan || 0), -1, 1) + 1) * Math.PI / 4; this.vo.push({ l: b[0], r: b[1] || b[0], at, p: 0, gl: g * Math.cos(a) * 1.414, gr: g * Math.sin(a) * 1.414, rv: M[2], dl: M[3], dk: M[4] });
  }
  jingle(B, len) { const st = STATIONS[this.station], sp = len / 2 / 16, V = (i, t, m, v, d, pan = 0) => this.voice({ i, m, v, o: { pan } }, B + t * sp * this.sr, d * sp, 0), K = this.mix.kal ? 'kal' : 'bel'; this.cutT = 9000; for (const [t, d] of JINGLES[st.id]) V(K, t, degree(d, 74, 'maj'), .6, 4); [57, 61, 64, 66].forEach((m, j) => V('ep', 12 + j * .4, m, .6, 12, j * .3 - .45)); V(this.mix.ub ? 'ub' : 'bass', 12, 38, .6, 10); }
  /** Next n samples (a multiple of 4096 is best). */
  render(n) { const L = new Float32Array(n), R = new Float32Array(n); for (let o = 0; o < n; o += BLOCK) this.block(L, R, o, Math.min(BLOCK, n - o)); return [L, R]; }
  block(OL, OR, off, n) {
    const { sr } = this, { dl, dr, ml, mr, rl, rr, el, er } = this.b, pos = this.pos; for (const k in this.b) this.b[k].fill(0); while (this.next < pos + n + sr * .06) this.schedule();
    let sc = this.sc, scT = this.scT; const duck = this.dbuf || (this.dbuf = new Float32Array(BLOCK)), fall = Math.exp(-1 / (sr * .09)); let kk = Infinity; const next = () => { kk = Infinity; for (const k of this.kicks) if (k >= pos && k < kk) kk = k; }; next(); for (let i = 0; i < n; i++) { if (pos + i >= kk) { scT = 1; this.kicks = this.kicks.filter((k) => k > pos + i); next(); } scT *= fall; sc += (scT - sc) * .012; duck[i] = sc; } this.sc = sc; this.scT = scT; // eased pump after every kick
    const vo = this.vo; let w = 0; for (let q = 0; q < vo.length; q++) { const v = vo[q]; if (v.at >= pos + n) { vo[w++] = v; continue; } const i0 = Math.max(0, v.at - pos), m = Math.min(n - i0, v.l.length - v.p), l = v.l, r = v.r, p = v.p, { gl, gr, rv, dl: dd, dk } = v, tl = dk ? ml : dl, trr = dk ? mr : dr; for (let i = 0; i < m; i++) { const g = 1 - dk * duck[i0 + i], a = l[p + i] * gl * g, b = r[p + i] * gr * g, j = i0 + i; tl[j] += a; trr[j] += b; rl[j] += a * rv; rr[j] += b * rv; if (dd) { el[j] += a * dd; er[j] += b * dd; } } v.p += m; if (v.p < v.l.length) vo[w++] = v; } vo.length = w;
    for (const [ln, nm] of [[this.fl, 'flute'], [this.sw, 'saw'], [this.lg, 'ldg']]) { const M = this.mix[nm]; if (!M || (!ln.q.length && !ln.cur)) continue; const a = this.t1 || (this.t1 = new Float32Array(BLOCK)), b = this.t2 || (this.t2 = new Float32Array(BLOCK)); a.fill(0); b.fill(0); ln.run(a, b, n, pos, db(M[0] - 9 + this.trim)); for (let i = 0; i < n; i++) { const x = a[i] * (1 - M[4] * duck[i]); dl[i] += x * (1 - M[1]); dr[i] += x * (1 + M[1]); rl[i] += x * M[2]; rr[i] += x * M[2]; el[i] += x * M[3]; er[i] += x * M[3]; } }
    // the band behind the tune opens and closes with the section
    const f1 = this.f1, f2 = this.f2; for (let i = 0; i < n; i++) { if ((i & 63) === 0) { this.cut += (this.cutT - this.cut) * .0016; f1.set(this.cut, .8); f2.set(this.cut, .8); } dl[i] += f1.run(ml[i]); dr[i] += f2.run(mr[i]); }
    // tempo echo, left and right in turn
    { const A = this.dl, B = this.dr, D = this.dly || 9000, N = A.length; let p = this.dp; const z = this.dz; for (let i = 0; i < n; i++) { let q = p - D; if (q < 0) q += N; const a = A[q], b = B[q]; z[0] += (a - z[0]) * .33; z[1] += (b - z[1]) * .33; A[p] = (el[i] + er[i]) * .5 + z[1] * .42; B[p] = z[0] * .85; dl[i] += a; dr[i] += b; rl[i] += a * .15; rr[i] += b * .15; if (++p === N) p = 0; } this.dp = p; }
    this.rev.run(rl, rr, dl, dr, n);
    { const W = this.w, N = 2048, K = 1 - Math.exp(-1 / (sr * .3)); for (let i = 0; i < n; i++) { this.ww += 1 / sr; const k = this.wow += (this.wowT - this.wow) * K; /* glides, a jump would click */ const d = sr * (.0062 + k * (.0011 * Math.sin(TAU * .53 * this.ww) + .00016 * Math.sin(TAU * 6.3 * this.ww))); W[this.wp] = dl[i]; W[N + this.wp] = dr[i]; let q = this.wp - d; if (q < 0) q += N; const a = q | 0, f = q - a, b = (a + 1) % N; dl[i] = W[a] + (W[b] - W[a]) * f; dr[i] = W[N + a] + (W[N + b] - W[N + a]) * f; this.wp = (this.wp + 1) % N; } filt(dl, this.lpc, this.lp[0], 0, n); filt(dr, this.lpc, this.lp[1], 0, n); } // tape
    this.hpc ||= bq('hp', 34, .7, sr); filt(dl, this.hpc, this.hp[0], 0, n); filt(dr, this.hpc, this.hp[1], 0, n);
    // gentle bus compressor, then a soft ceiling
    const G = db(TRIM) * .5; let e = this.env; const at = 1 - Math.exp(-1 / (sr * .012)), re = 1 - Math.exp(-1 / (sr * .16)); let g = this.cg ?? 1; for (let i = 0; i < n; i++) { const a = dl[i] * G, b = dr[i] * G, x = (a * a + b * b) * .5; e += (x - e) * (x > e ? at : re); if ((i & 15) === 0) { const l = 10 * Math.log10(e + 1e-9), over = l + 17; g = db(over > 0 ? -over * .5 : 0); } OL[off + i] = soft(a * g); OR[off + i] = soft(b * g); } this.env = e; this.cg = g; this.pos += n;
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
