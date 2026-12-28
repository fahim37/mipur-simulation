// Jet engines. Not one loop bent like a tape, but layers that each follow the engine in their own way: a deep body and a rush of air that grow with the thrust,
// the fan that sings behind the lever, and the fire of the afterburner. The noise loops are made once and shared by all jets; their lengths have nothing in common, so nothing is heard to come round again.
import { TAU, clamp, rng, flt, circular, finish } from './dsp.js';

/** spool: seconds the shaft needs up and down. Per layer [dB at idle, dB at full thrust, bend of the way between]. pitch: noise loops at idle and at full. fc: Hz the whole is cut at, idle and full; cab: the same in the cockpit and how much softer it is there. ref: metres of full loudness. */
export const JETS = {
  fighter: { jet: true, spool: [1.25, 1.5], fan: 'air_fan', body: [-18.5, -4.5, .42], rush: [-16, -8, .45], sing: [-15.5, -13.5, 1], burn: -1.5, pitch: [.84, 1.04], fc: [3600, 6400], cab: [520, 1150, .74], lvl: [-31, -18], ref: 24 },
  jet:     { jet: true, spool: [1.7, 2.1], fan: 'air_fan2', body: [-18.5, -10, .6], rush: [-16, -8.5, .6], sing: [-17.5, -15, 1], burn: 0, pitch: [.95, 1.12], fc: [2800, 3800], cab: [480, 900, .72], lvl: [-34, -22], ref: 17 },
};
/** Shaft speed 0..1 (idle .24) to the pitch of the fan loop. */
export const fanRate = (n) => .2 + .8 * clamp(n, 0, 1.15) ** .6;

const white = (n, seed) => { const r = rng(seed), w = new Float32Array(n); for (let i = 0; i < n; i++) w[i] = r() * 2 - 1; return w; };
const band = (n, sr, seed, ...f) => circular(white(n, seed), (q) => { for (const [t, hz, k] of f) flt(q, sr, t, hz, k); });
/** Slow chance: noise below f Hz with an rms of 1, for levels and pitches that wander. */
const drift = (n, sr, seed, f) => { const y = band(n, sr, seed, ['lp', f, .7], ['lp', f, .7]); let m = 0, e = 0; for (const v of y) m += v; m /= n; for (const v of y) e += (v - m) ** 2; e = Math.sqrt(e / n) || 1; return y.map((v) => (v - m) / e); };
const mix = (o, y, g, a, da, b, db) => { for (let i = 0; i < o.length; i++) o[i] += y[i] * g * clamp(1 + (a ? a[i] * da : 0) + (b ? b[i] * db : 0), .15, 2.2); };
/** Fan: a few partials, each a pair a hair apart, that never stand quite still, in a breath of noise. No raw oscillator, nothing above 2.5 kHz at full speed. */
function fan(sr, T, seed, parts, airy, wander) {
  const n = Math.round(sr * T), o = new Float32Array(n), slow = drift(n, sr, seed, 1.1), fast = drift(n, sr, seed + 1, 13);
  parts.forEach(([f, a, split], j) => { for (const s of [-1, 1]) { const am = drift(n, sr, seed + 10 + j * 2 + s, 5), own = drift(n, sr, seed + 40 + j * 2 + s, 22); let S = 0; const inc = new Float64Array(n); for (let i = 0; i < n; i++) S += inc[i] = f * (1 + s * split) / sr * (1 + wander * (slow[i] + .8 * fast[i] + .9 * own[i])); const k = Math.round(S) / S; let p = j * .37 + s * .21; for (let i = 0; i < n; i++) { p += inc[i] * k; o[i] += Math.sin(TAU * p) * a * clamp(.7 + .32 * am[i], .1, 1.5); } } });
  for (const [f, a] of parts) mix(o, band(n, sr, seed + 70 + (f | 0), ['bp', f, 7]), a * airy); return o;
}
const loop = (o, sr, lvl) => finish([o], sr, lvl, { loop: true, ceil: .85 }).concat({});
/** Level -20 for all: the gains stand in JETS. sr = the rate the worker makes them at (enough for what is in them). */
export const JETLOOPS = {
  air_body: { sr: 12000, lvl: -20, ref: 24, make(sr) { const n = Math.round(sr * 6.7), o = new Float32Array(n), a = drift(n, sr, 3, 2.3), b = drift(n, sr, 4, 11); mix(o, band(n, sr, 5, ['lp', 95, .8], ['hp', 36, .7]), 2.1, a, .24, b, .12); mix(o, band(n, sr, 6, ['bp', 170, .55]), 1.5, b, .2, a, .1); mix(o, band(n, sr, 7, ['bp', 420, .5], ['lp', 1100, .6]), .85, drift(n, sr, 8, 17), .24, a, -.1); return loop(o, sr, this.lvl); } },
  air_rush: { sr: 24000, lvl: -20, ref: 24, make(sr) { const n = Math.round(sr * 5.3), o = new Float32Array(n), a = drift(n, sr, 13, 3.1), b = drift(n, sr, 14, 19); mix(o, band(n, sr, 15, ['bp', 760, .45]), 1, a, .16, b, .16); mix(o, band(n, sr, 16, ['bp', 1700, .6], ['lp', 3600, .6]), .42, b, .2, a, -.12); return loop(o, sr, this.lvl); } },
  /** Fire: a rumble that heaves, and shocks that come in handfuls, steep in front and slow behind, no two alike. */
  air_burn: { sr: 24000, lvl: -20, ref: 24, make(sr) {
    const n = Math.round(sr * 7.3), o = new Float32Array(n), r = rng(23), a = drift(n, sr, 24, 5), c = drift(n, sr, 25, 2.6), k = new Float32Array(n); mix(o, band(n, sr, 26, ['lp', 80, .9], ['hp', 34, .7]), 2.3, a, .34); mix(o, band(n, sr, 27, ['bp', 260, .6]), .8, a, .3);
    for (let i = 0; i < n;) { i += Math.max(8, Math.round(-Math.log(1 - r() * .999) * sr / (75 * clamp(1 + .75 * c[i % n], .15, 3)))); const A = .25 + 1.9 * r() ** 3, d = (.0012 + r() * .0034) * sr, up = 2 + r() * 5; for (let j = 0; j < d * 5; j++) { const u = j / d; k[(i + j) % n] += A * Math.min(1, j / up) * Math.exp(-u) * (1 - .62 * u); } }
    const q = circular(k, (y) => { flt(y, sr, 'hp', 140, .7); flt(y, sr, 'lp', 2500, .6); }); for (let i = 0; i < n; i++) o[i] += q[i] * 1.6; return loop(o, sr, this.lvl); } },
  air_fan: { sr: 24000, lvl: -20, ref: 24, make(sr) { return loop(fan(sr, 4.1, 101, [[405, .5, .004], [790, .8, .003], [1185, .55, .0024], [1975, .2, .002]], 3.2, .0042), sr, this.lvl); } },
  air_fan2: { sr: 24000, lvl: -20, ref: 17, make(sr) { return loop(fan(sr, 4.7, 211, [[520, .4, .0035], [1040, .8, .0028], [1560, .28, .0022]], 3.4, .003), sr, this.lvl); } },
};
