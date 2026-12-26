// Musical instruments and drums for the radio and the pursuit score. Each returns mono samples or [left, right].
import { Snd, TAU, clamp, mtof, env, ahr, pluck, flt, Svf, wave, tableFor, rd, rng, punchy, db, circular } from './dsp.js';

const N = (sr, s) => Math.round(sr * s);
/** Detuned wavetable voices through a moving low pass. cut(t) Hz, amp(t). */
function synth(sr, midi, sec, { shape = 'saw', det = [0], cut, q = .8, amp, sub = 0, vib = 0, drift = .003 }, seed = 1) {
  const n = N(sr, sec), o = new Float32Array(n), r = rng(seed * 31 + midi), set = wave(shape), f0 = mtof(midi), ph = det.map(() => r()), v = new Svf(sr); let sp = 0, A = 0, dv = 1;
  for (let i = 0; i < n; i++) { const t = i / sr; if ((i & 15) === 0) { v.set(cut(t), q); A = amp(t); dv = 1 + (vib ? vib * Math.min(1, t / .5) * Math.sin(TAU * 5.3 * t + seed) : 0) + drift * .3 * Math.sin(t * 2.1 + seed); } let x = 0; for (let k = 0; k < det.length; k++) { const f = f0 * (1 + det[k] * .000578) * dv; ph[k] += f / sr; ph[k] -= ph[k] | 0; x += rd(tableFor(set, f), ph[k]); } if (sub) { sp += f0 * .5 / sr; x += Math.sin(TAU * sp) * sub * det.length; } o[i] = v.run(x / det.length) * A; }
  return o;
}
const rel = (t, d, r = .08) => t < d ? 1 : Math.max(0, 1 - (t - d) / r);
const wide = (sr, m, sec, o, s) => [synth(sr, m, sec, { ...o, det: o.det.map((x) => x * 1.0 + 1.5) }, s), synth(sr, m, sec, { ...o, det: o.det.map((x) => -x * 1.07 - 1.5) }, s + 5)];
const kit = (f, sec) => ({ f, sec, drum: 1 });
const D = (sec, fn) => kit((sr, m, d, v, seed) => { const s = new Snd(sr, sec, seed * 77 + 5); fn(s, v, m); return s.d; }, sec);

/** Strings (semitones above m) through one overdriven amplifier: high pass, two stages of drive, cabinet. k = which of the two guitarists. */
function amp(sr, iv, m, sec, o, k, drive, d, r) {
  let x = null; iv.forEach((s, i) => { const y = pluck(sr, mtof(m) * (s === 7 ? 1.5 : 2 ** (s / 12)) * (k ? 1.0007 : .9994), sec, { ...o, pos: o.pos + k * .03, seed: m * 7 + s + k * 911 }); if (!x) x = y; else for (let j = 0; j < x.length; j++) x[j] += y[j] * (i > 1 ? .55 : .85); });
  flt(x, sr, 'hp', 95, .7); flt(x, sr, 'pk', 850, .8, 4); let p = 1e-6; for (let i = 0; i < x.length; i++) p = Math.max(p, Math.abs(x[i])); const g = drive / p; for (let i = 0; i < x.length; i++) x[i] = Math.tanh(x[i] * g + .12) - .119; flt(x, sr, 'lp', 5200, .8); for (let i = 0; i < x.length; i++) x[i] = Math.tanh(x[i] * 1.5);
  flt(x, sr, 'hp', 85, .8); flt(x, sr, 'pk', 430, .9, -4); flt(x, sr, 'pk', 2600, .9, 5); flt(x, sr, 'lp', 5000, .8); flt(x, sr, 'lp', 6200, .6); for (let i = 0; i < x.length; i++) x[i] *= rel(i / sr, d, r) * Math.min(1, i / (sr * .001)); return x;
}
function sub808(sr, m, d, up) {
  const n = N(sr, d + .06), o = new Float32Array(n), f = mtof(m), a = d * .5; let p = 0; for (let i = 0; i < n; i++) { const t = i / sr, u = up ? up * clamp((t - a) / .09, 0, 1) : 0; p += f * 2 ** (u / 12) * (1 + 1.6 * Math.exp(-t / .012)) / sr; const w = TAU * p; o[i] = Math.tanh((Math.sin(w) + .1 * Math.sin(2 * w)) * (1.9 + 2 * Math.exp(-t * 7))) * env(t, .003, 2.6) * rel(t, d, .05); } return flt(o, sr, 'lp', 2600, .7);
}

export const INST = {
  // melodic -----------------------------------------------------------------
  plk: { ref: 74, f: (sr, m, d) => synth(sr, m, d + .3, { det: [-7, 0, 8], cut: (t) => 420 + 5200 * Math.exp(-t / .09) + m * 6, q: 1.1, amp: (t) => env(t, .002, 1.1) * rel(t, d, .22) }) },
  bel: { ref: 81, f: (sr, m, d) => { const n = N(sr, 1.3), o = new Float32Array(n), w = TAU * mtof(m) / sr; for (let i = 0; i < n; i++) { const t = i / sr; o[i] = (Math.sin(w * i + 1.7 * Math.exp(-t * 9) * Math.sin(w * 3.0 * i)) + .3 * Math.sin(w * 2 * i) * Math.exp(-t * 6)) * env(t, .002, 1.25); } return o; } },
  stab: { ref: 67, st: 1, f: (sr, m, d) => wide(sr, m, d + .16, { det: [-11, -4, 5, 12], cut: (t) => 1200 + 3600 * Math.exp(-t / .13), q: .8, amp: (t) => ahr(t, .004, d, .14) * (.55 + .45 * Math.exp(-t / .1)) }, 3) },
  pad: { ref: 64, st: 1, f: (sr, m, d) => wide(sr, m, d + .7, { det: [-9, 0, 10], cut: (t) => 900 + 500 * Math.min(1, t / 1.5), q: .6, amp: (t) => ahr(t, .28, Math.max(.05, d - .28), .68) }, 4) },
  str: { ref: 72, st: 1, f: (sr, m, d) => wide(sr, m, d + .35, { det: [-8, 2, 9], cut: () => 2700, q: .6, vib: .0045, amp: (t) => ahr(t, .11, Math.max(.05, d - .11), .33) }, 6) },
  harm: { ref: 64, f: (sr, m, d) => synth(sr, m, d + .25, { shape: 'reed', det: [-3, 4], cut: () => 2300, q: .6, amp: (t) => ahr(t, .09, Math.max(.05, d - .09), .22) * (1 + .06 * Math.sin(TAU * 4.1 * t)) }) },
  bsyn: { ref: 40, f: (sr, m, d) => { const x = synth(sr, m, d + .07, { det: [-4, 4], cut: (t) => 190 + 1500 * Math.exp(-t / .07), q: 1.1, amp: (t) => rel(t, d, .06) * (t < .003 ? t / .003 : 1) * (.65 + .35 * Math.exp(-t / .15)) }), w = TAU * mtof(m) / sr; for (let i = 0; i < x.length; i++) { const t = i / sr; x[i] = Math.tanh(x[i] * 1.5 + Math.sin(w * i) * .5 * rel(t, d, .06) * Math.min(1, t / .004)); } return x; } },
  acid: { ref: 40, f: (sr, m, d, v) => { const x = synth(sr, m, d + .05, { det: [0], cut: (t) => 160 + (500 + 3400 * v) * Math.exp(-t / .085), q: 4.2, amp: (t) => rel(t, d, .045) * (t < .002 ? t / .002 : 1) }), w = TAU * mtof(m) / sr; for (let i = 0; i < x.length; i++) { const t = i / sr; x[i] = Math.tanh(x[i] * 1.9 + Math.sin(w * i) * .45 * rel(t, d, .045)); } return x; } },
  bass: { ref: 40, f: (sr, m, d) => { const n = N(sr, d + .1), o = new Float32Array(n), f = mtof(m); let p = 0; for (let i = 0; i < n; i++) { const t = i / sr; p += f * (1 + .012 * Math.exp(-t * 40)) / sr; const w = TAU * p; o[i] = Math.tanh((Math.sin(w) + .42 * Math.sin(2 * w) * Math.exp(-t * 5) + .22 * Math.sin(3 * w) * Math.exp(-t * 9)) * 1.25) * env(t, .005, 3.2) * rel(t, d, .09); } return o; } },
  ep: { ref: 64, f: (sr, m, d) => { const n = N(sr, d + .35), o = new Float32Array(n), f = mtof(m), w = TAU * f / sr, k = clamp(1.4 - (m - 50) * .018, .5, 1.4); for (let i = 0; i < n; i++) { const t = i / sr; o[i] = (Math.sin(w * i + k * Math.exp(-t * 2.6) * Math.sin(w * i + .2)) + .11 * Math.sin(w * 14 * i) * Math.exp(-t * 22) + .12 * Math.sin(w * 2.003 * i) * Math.exp(-t * 1.5)) * env(t, .003, 4.5) * rel(t, d, .3); } return o; } },
  gtr: { ref: 69, f: (sr, m, d) => { const o = pluck(sr, mtof(m), d + .5, { bright: .38, damp: .5, decay: .9955, pos: .25, seed: m }); for (let i = 0; i < o.length; i++) o[i] *= rel(i / sr, d + .15, .35); return flt(o, sr, 'pk', 420, .8, 4); } },
  dot: { ref: 67, f: (sr, m, d) => { const o = pluck(sr, mtof(m), Math.min(1.5, d + .55), { bright: .8, damp: .32, decay: .994, pos: .13, seed: m + 100, buzz: .25, bend: .004, bendT: .02 }); for (let i = 0; i < o.length; i++) o[i] *= rel(i / sr, d + .1, .45); flt(o, sr, 'pk', 640, 1.4, 6); flt(o, sr, 'pk', 2300, 1.2, 4); return flt(o, sr, 'hp', 110, .7); } },
  ekt: { ref: 50, f: (sr, m, d) => { const o = pluck(sr, mtof(m), Math.min(1.6, d + .8), { bright: .7, damp: .28, decay: .9935, pos: .3, seed: m + 200, buzz: .5, bend: .055, bendT: .07 }); for (let i = 0; i < o.length; i++) o[i] *= rel(i / sr, d + .25, .5); flt(o, sr, 'pk', 330, 1.2, 6); return flt(o, sr, 'pk', 1250, 2, 5); } },
  tum: { ref: 74, f: (sr, m, d) => { const o = pluck(sr, mtof(m), .62, { bright: .95, damp: .2, decay: .985, pos: .09, seed: m + 300, buzz: .45, bend: .012, bendT: .015 }); for (let i = 0; i < o.length; i++) o[i] *= rel(i / sr, d + .06, .3); flt(o, sr, 'pk', 1650, 1.3, 6); return flt(o, sr, 'hp', 260, .7); } },
  kal: { ref: 76, f: (sr, m, d) => { const n = N(sr, 1.15), o = new Float32Array(n), w = TAU * mtof(m) / sr, r = rng(m), hi = mtof(m) * 5.4 < sr * .4 ? .16 : 0; for (let i = 0; i < n; i++) { const t = i / sr, a = Math.exp(-t * 24); o[i] = (Math.sin(w * i) + .16 * Math.sin(w * 2 * i) * Math.exp(-t * 5) + (a > .002 ? hi * Math.sin(w * 5.4 * i) * a + (r() - .5) * .1 * a * a : 0)) * env(t, .003, 1.35) * Math.min(1, (1.15 - t) * 8); } return o; } },
  vib: { ref: 74, f: (sr, m, d) => { const n = N(sr, d + .55), o = new Float32Array(n), w = TAU * mtof(m) / sr; for (let i = 0; i < n; i++) { const t = i / sr, a = Math.exp(-t * 7); o[i] = (Math.sin(w * i) + (a > .002 ? .24 * Math.sin(w * 3.98 * i) * a : 0)) * env(t, .004, 3) * rel(t, d, .5) * (1 - .13 * (1 + Math.sin(TAU * 4.4 * t - 1))); } return o; } },
  koto: { ref: 69, f: (sr, m, d) => { const o = pluck(sr, mtof(m), Math.min(2, d + .8), { bright: .5, damp: .36, decay: .9955, pos: .12, seed: m + 400, bend: .007, bendT: .03 }); for (let i = 0; i < o.length; i++) o[i] *= rel(i / sr, d + .15, .6) * Math.min(1, i / (sr * .0015)); flt(o, sr, 'pk', 1500, 1.1, 4); flt(o, sr, 'hp', 120, .7); return flt(o, sr, 'lp', 5600, .7); } },
  chop: { ref: 66, f: (sr, m, d) => { const o = pluck(sr, mtof(m), d + .12, { bright: .5, damp: .42, decay: .991, pos: .22, seed: m + 500 }); for (let i = 0; i < o.length; i++) o[i] *= rel(i / sr, d, .07); flt(o, sr, 'pk', 1100, .8, 4); return flt(o, sr, 'hp', 220, .7); } },
  ub: { ref: 40, f: (sr, m, d) => { const n = N(sr, d + .12), o = new Float32Array(n), w = TAU * mtof(m) / sr, r = rng(m); let z = 0; for (let i = 0; i < n; i++) { const t = i / sr; z += (r() - .5 - z) * .12; o[i] = Math.tanh((Math.sin(w * i) + .5 * Math.sin(2 * w * i) * Math.exp(-t * 3.2) + .3 * Math.sin(3 * w * i) * Math.exp(-t * 5) + .16 * Math.sin(5 * w * i) * Math.exp(-t * 9) + z * 1.6 * Math.exp(-t * 60)) * 1.15) * env(t, .007, 3.4) * rel(t, d, .1); } return o; } },
  fb: { ref: 42, f: (sr, m, d) => { const x = synth(sr, m, d + .06, { det: [0], cut: (t) => 340 + 2100 * Math.exp(-t / .045), q: 1.3, amp: (t) => rel(t, d, .05) * Math.min(1, t / .002) * (.5 + .5 * Math.exp(-t / .22)), drift: 0 }), w = TAU * mtof(m) / sr; for (let i = 0; i < x.length; i++) { const t = i / sr; x[i] = Math.tanh(x[i] * 1.5 + Math.sin(w * i) * .6 * rel(t, d, .05) * Math.min(1, t / .004)); } return x; } },
  arp: { ref: 72, f: (sr, m, d) => synth(sr, m, d + .24, { det: [-6, 6], cut: (t) => 420 + 1900 * Math.exp(-t / .11), q: .9, amp: (t) => env(t, .004, .8) * rel(t, d, .2) }) },
  wpd: { ref: 62, st: 1, f: (sr, m, d) => [1, -1].map((s) => synth(sr, m, d + .8, { shape: 'reed', det: [-6 * s, 5 * s + 1], cut: (t) => 620 + 380 * Math.min(1, t / 1.6), q: .6, amp: (t) => ahr(t, .38, Math.max(.05, d - .38), .78) }, 8 + s)) },
  // rock: strings into an overdriven amplifier and a guitar cabinet. pw = open power chord, two guitars, left and right
  pw: { ref: 45, st: 1, f: (sr, m, d) => [0, 1].map((k) => amp(sr, [0, 7, 12], m, d + .1, { bright: .75, damp: .24, decay: .9985, pos: .16 }, k, 9, d, .09)) },
  // pop: a sung "ah" cut from a synthesiser; a plucked wooden bar
  vox: { ref: 72, f: (sr, m, d) => { const x = synth(sr, m, d + .16, { det: [-5, 0, 6], cut: () => 5200, q: .6, vib: .004, amp: (t) => ahr(t, .018, Math.max(.03, d - .02), .13) }, 9), o = new Float32Array(x.length), F = [[760, 6, 1], [1240, 8, .75], [2650, 9, .4], [3500, 9, .2]].map(([f, q, g]) => { const v = new Svf(sr); v.set(f, q); return [v, g]; }); for (let i = 0; i < x.length; i++) { let y = x[i] * .22; for (const [v, g] of F) { v.run(x[i]); y += v.bp * g; } o[i] = y; } return o; } },
  mar: { ref: 72, f: (sr, m, d) => { const n = N(sr, .7), o = new Float32Array(n), w = TAU * mtof(m) / sr; for (let i = 0; i < n; i++) { const t = i / sr; o[i] = (Math.sin(w * i) + .35 * Math.sin(w * 3.93 * i) * Math.exp(-t * 26)) * env(t, .002, .62); } return o; } },
  // trap: the long tuned bass drum, driven so that a small speaker hears it too. b8 stays, b8u slides up an octave in its second half
  b8: { ref: 38, f: (sr, m, d) => sub808(sr, m, d, 0) },
  b8u: { ref: 38, f: (sr, m, d) => sub808(sr, m, d, 12) },
  // drums -------------------------------------------------------------------
  kick: D(.42, (s) => { s.sine(0, .34, 172, 47, 1, .001, .075).sine(0, .05, 420, 120, .35, .0005).noise(0, .012, 'bp', 3200, 2000, .8, .3); s.drive(1.7); }),
  kickS: D(.4, (s) => { s.sine(0, .3, 120, 50, 1, .002, .06).noise(0, .03, 'lp', 900, 300, .8, .5); s.drive(1.5); s.filt('lp', 3000, .7); }),
  snr: D(.32, (s) => { s.modes(0, [[186, .11, .8], [331, .07, .5]], .9).noise(0, .2, 'bp', 3300, 2500, .5, 1.1, .0008).noise(0, .06, 'hp', 4200, 3600, .7, .6); s.drive(1.3); }),
  snrL: D(.3, (s) => { s.modes(0, [[205, .1, .8], [298, .06, .5]], .9).noise(0, .14, 'bp', 1900, 1400, .6, 1.2, .001).noise(0, .2, 'lp', 3400, 1500, .6, .4); s.filt('lp', 5200, .7); }),
  snrC: D(.36, (s) => { s.modes(0, [[182, .12, .8], [322, .07, .4]], .9).noise(0, .2, 'bp', 2300, 1700, .6, 1.1, .001); s.drive(1.2); s.filt('lp', 6500, .7); }),
  brs: D(.3, (s) => { s.noise(0, .22, 'bp', 3000, 2300, .6, .8, .04).noise(.03, .05, 'bp', 2100, 1700, .8, .5, .004); }),
  ride: D(.7, (s) => { s.modes(0, [[3320, .5, .4], [4470, .42, .4], [5830, .3, .35], [6900, .2, .25]], .4, .001).noise(0, .16, 'hp', 5600, 5400, .7, .22); }),
  clap: D(.34, (s) => { for (const t of [0, .010, .021]) s.noise(t, .014, 'bp', 1500, 1300, 1.1, 1.1, .0006); s.noise(.031, .19, 'bp', 1650, 1250, .9, .9, .001); s.filt('hp', 480, .7); }),
  snrR: D(.4, (s) => { s.modes(0, [[192, .14, 1], [336, .09, .5], [505, .05, .25]], 1).noise(0, .24, 'bp', 3600, 2300, .5, 1.1, .0006).noise(0, .05, 'hp', 5200, 4600, .7, .5); s.drive(1.6); }),
  snrT: D(.26, (s) => { s.modes(0, [[232, .07, .8], [410, .04, .4]], .8).noise(0, .13, 'hp', 2600, 2200, .7, 1, .0005); for (const t of [0, .009, .019]) s.noise(t, .012, 'bp', 1700, 1400, 1, .8, .0006); s.drive(1.4); }),
  hatT: D(.05, (s) => { s.noise(0, .028, 'hp', 8600, 8200, .8, .9, .0004).modes(0, [[9100, .016, .25]], .4); }),
  snap: D(.12, (s) => { s.noise(0, .05, 'bp', 2300, 1900, 2.2, 1.2, .0006).noise(.004, .07, 'bp', 1250, 1100, 1.6, .5, .001); }),
  hat: D(.09, (s) => { s.noise(0, .05, 'hp', 7600, 7200, .8, .8, .0005).modes(0, [[8200, .03, .2], [10400, .03, .2]], .4); }),
  ohat: D(.32, (s) => { s.noise(0, .27, 'hp', 7000, 6600, .7, .7, .001).modes(0, [[7900, .16, .2], [9700, .14, .2]], .3); }),
  shk: D(.11, (s) => { s.noise(0, .07, 'bp', 6200, 5600, 1.2, .9, .022); }),
  rim: D(.09, (s) => { s.modes(0, [[1680, .03, 1], [820, .035, .7]], 1).noise(0, .006, 'hp', 2500, 2500, .8, .5); }),
  tom: D(.5, (s, v, m) => { const f = mtof(m || 45); s.sine(0, .4, f * 1.6, f, 1, .001, .08).noise(0, .03, 'lp', 1500, 500, .7, .6); s.drive(1.4); }),
  crash: D(2.4, (s) => { s.noise(0, 2.3, 'hp', 4600, 3700, .6, .8, .001).noise(0, .5, 'bp', 7600, 5600, .8, .5); const l = []; for (let i = 0; i < 12; i++) l.push([s.rr(3000, 9500), s.rr(.6, 1.6), s.rr(.1, .4)]); s.modes(0, l, .16); }),
  dhum: D(.46, (s) => { s.sine(0, .4, 122, 66, 1, .001, .07).sine(0, .12, 240, 150, .28, .001).noise(0, .02, 'lp', 1500, 600, .7, .6); s.drive(1.4); }),
  ge: D(.42, (s) => { s.osc('tri', 0, .36, (t) => 78 + 46 * Math.min(1, t / .17), (t) => env(t, .004, .38) * 1.4).noise(0, .02, 'lp', 1100, 500, .7, .4); s.filt('lp', 1300, .7); }),
  tak: D(.14, (s) => { s.modes(0, [[430, .055, .7], [705, .045, .8], [1120, .035, .5], [1790, .02, .3]], .9).noise(0, .02, 'bp', 3100, 2100, .8, .9, .0004); }),
  na: D(.36, (s) => { s.modes(0, [[392, .26, .9], [787, .16, .4], [1182, .1, .25], [1610, .05, .15]], .9).noise(0, .008, 'bp', 2700, 2100, .9, .6, .0004); }),
  manj: D(.9, (s) => { s.modes(0, [[3150, .75, .7], [3174, .7, .6], [5230, .4, .4], [7420, .25, .3]], .5, .0008); }),
  riser: D(4, (s) => { s.noise(0, 4, 'bp', 500, 7200, 1.1, 1, .01, (t) => (t / 4) ** 2.2 * (t > 3.97 ? (4 - t) / .03 : 1)); }),
  imp: D(2.2, (s) => { s.sine(0, 1.4, 88, 34, 1, .002, .4).noise(0, 1.8, 'lp', 1800, 140, .7, .7, .002); s.drive(1.3); }),
  whoosh: D(1.3, (s) => { s.noise(0, 1.3, 'bp', 700, 3900, .9, 1, .01, (t) => Math.sin(Math.PI * clamp(t / 1.3, 0, 1)) ** 2); }),
  hey: D(.42, (s) => { for (let i = 0; i < 6; i++) { const f = [150, 168, 190, 236, 262, 142][i], k = i > 2 ? 1.14 : 1; s.voice(.004 + s.r() * .022, .34, (t) => f * (1.35 + .2 * Math.sin(Math.PI * t / .3) - t * .7), (t) => t < .09 ? [560, 1750, 2500] : [430, 1980, 2700], (t) => ahr(t, .02, .1, .2) * .3, { scale: k, breath: .3, rough: .02 }); } s.filt('hp', 260, .7); }),
  crackle: { drum: 1, f: (sr, m, d, v, seed) => { const n = N(sr, 6), x = new Float32Array(n), r = rng(seed + 9); for (let i = 0; i < 230; i++) { const p = (r() * n) | 0, a = r() ** 4 * .9 + .05, k = 6 + r() * 22; for (let j = 0; j < k * 4 && p + j < n; j++) x[p + j] += (r() * 2 - 1) * a * Math.exp(-j / k); } const h = new Float32Array(n); for (let i = 0; i < n; i++) h[i] = r() * 2 - 1; const y = circular(h, (q) => { flt(q, sr, 'bp', 3000, .5); }); for (let i = 0; i < n; i++) x[i] += y[i] * .018; return flt(x, sr, 'bp', 2600, .4); } },
};

/** Renders on demand, keeps what it made, levels every instrument to the same loudness at velocity 1. */
export class Bank {
  constructor(sr) { this.sr = sr; this.m = new Map(); this.g = {}; this.bytes = 0; }
  clear() { this.m.clear(); this.bytes = 0; }
  get(inst, midi, dur, vel = 1, v = 0) {
    const I = INST[inst], q = I.drum ? 0 : Math.max(1, Math.round(dur * 24)), vq = inst === 'acid' ? Math.round(vel * 4) : 0, key = inst + '|' + midi + '|' + q + '|' + vq + '|' + v; let b = this.m.get(key); if (b) return b;
    if (!(inst in this.g)) { const x = I.f(this.sr, I.ref || 0, .4, .6, 0), c = Array.isArray(x) ? x : [x]; this.g[inst] = db(-16 - punchy(c, this.sr)); }
    const x = I.f(this.sr, midi, q / 24, vq / 4, v), c = Array.isArray(x) ? x : [x], g = this.g[inst]; for (const y of c) for (let i = 0; i < y.length; i++) y[i] *= g; const F = Math.min(200, c[0].length >> 2); for (const y of c) for (let i = 0; i < F; i++) y[y.length - 1 - i] *= i / F; b = c; if (this.bytes > 9e7) this.clear(); this.bytes += c.length * c[0].length * 4; this.m.set(key, b); return b;
  }
}

/** One instrument that slides between notes: bamboo flute, a soft synth lead or an overdriven guitar. Notes are queued in absolute samples. */
export class Line {
  constructor(sr, kind) { this.sr = sr; this.k = kind; this.q = []; this.f = 0; this.a = 0; this.p = this.p2 = 0; this.on = 0; this.t = 0; this.vib = 1; this.cur = null; this.r = rng(99); this.nf = new Svf(sr); this.lf = new Svf(sr); this.saw = wave('saw'); this.wet = 0; if (kind === 'ldg') { this.pre = new Svf(sr); this.pre.set(1500, .9); this.cab = new Svf(sr); this.cab.set(3600, .8); this.lo = new Svf(sr); this.lo.set(210, .8); } }
  /** at, end in samples; from = pitch ratio where the note slides in, orn = [[offset s, length s, semitones], ...] short ornaments. */
  add(at, end, midi, vel, glide = .05, orn = null) { this.q.push({ at, end, hz: mtof(midi), vel, glide, orn }); }
  clear() { this.q.length = 0; this.cur = null; this.a = 0; }
  run(L, R, n, pos, gain) {
    const { sr } = this, fl = this.k === 'flute'; for (let i = 0; i < n; i++) {
      const s = pos + i; while (this.q.length && this.q[0].at <= s) { const e = this.q.shift(), legato = this.cur && s - this.cur.end < sr * .05 && this.a > .05; if (!legato) this.f = e.hz * (fl ? .972 : .99); this.cur = e; this.on = s; this.att = legato ? .55 : 1; }
      const e = this.cur; if (!e) continue; const t = (s - this.on) / sr, held = s < e.end;
      if ((i & 7) === 0) { let hz = e.hz; if (e.orn) for (const [o, l, st] of e.orn) if (t >= o && t < o + l) hz *= 2 ** (st / 12); const k = 1 - Math.exp(-8 / sr / (e.glide * .42)); this.f += (hz - this.f) * k; const depth = clamp((t - .22) * 1.5, 0, 1) * (fl ? .0075 : .005); this.vib = 1 + depth * Math.sin(TAU * 5.1 * s / sr); const dip = this.att < 1 && t < .03 ? .8 : 1, want = held ? e.vel * dip * (.86 + .14 * Math.sin(Math.PI * clamp((s - e.at) / (e.end - e.at), 0, 1))) : 0; this.a += (want - this.a) * (1 - Math.exp(-8 / sr / (held ? (fl ? .028 : .012) : .055))); if (!held && this.a < 1e-4) { this.cur = null; this.a = 0; continue; } this.nf.set(this.f * 2, 2.2); this.lf.set(700 + 2600 * this.a, .8); }
      const hz = this.f * this.vib; this.p += hz / sr; this.p2 = (this.p2 + hz * 1.0042 / sr) % 1; if (this.p > 1e4) this.p -= 1e4; const w = TAU * this.p; let x;
      if (fl) { const nz = this.r() * 2 - 1; this.nf.run(nz); x = Math.sin(w) + (.16 + .2 * this.a) * Math.sin(2 * w + .4) + .09 * this.a * Math.sin(3 * w) + .025 * Math.sin(4 * w) + this.nf.bp * (.34 + .5 * Math.exp(-t * 28)) * .55; x *= .5; }
      else { const T = tableFor(this.saw, hz), a = this.p % 1, b = this.p2; x = this.lf.run((rd(T, a) + rd(T, b)) * .75); }
      if (this.pre) { const y = Math.tanh(this.pre.run(x) * 7 * (.45 + .55 * this.a)); this.lo.run(this.cab.run(y)); x = this.lo.hp * .62; }
      x *= this.a * gain; L[i] += x; R[i] += x;
    }
  }
}
