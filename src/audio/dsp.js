// Pure sound maths over Float32Array: no DOM, no WebAudio. Runs in the audio worker and in Node (tools/audio/check.mjs).
export const TAU = Math.PI * 2;
export const clamp = (x, a, b) => x < a ? a : x > b ? b : x;
export const lerp = (a, b, t) => a + (b - a) * t;
export const mtof = (m) => 440 * 2 ** ((m - 69) / 12);
export const db = (d) => 10 ** (d / 20);
export const toDb = (x) => 20 * Math.log10(Math.max(x, 1e-9));
export function rng(seed) { let s = (seed >>> 0) || 1; return () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
export function hash(str) { let h = 2166136261; for (let i = 0; i < str.length; i++) h = Math.imul(h ^ str.charCodeAt(i), 16777619); return h >>> 0; }

// ------------------------------------------------------------------ filters
/** Biquad coefficients [b0 b1 b2 a1 a2]; type lp hp bp pk (peaking, g dB) hs ls. */
export function bq(type, f, q, sr, g = 0) {
  f = Math.min(f, sr * .48); const w = TAU * f / sr, c = Math.cos(w), s = Math.sin(w), al = s / (2 * q); let b0, b1, b2, a0, a1, a2;
  if (type === 'lp') { b1 = 1 - c; b0 = b2 = b1 / 2; a0 = 1 + al; a1 = -2 * c; a2 = 1 - al; }
  else if (type === 'hp') { b1 = -(1 + c); b0 = b2 = -b1 / 2; a0 = 1 + al; a1 = -2 * c; a2 = 1 - al; }
  else if (type === 'bp') { b0 = al; b1 = 0; b2 = -al; a0 = 1 + al; a1 = -2 * c; a2 = 1 - al; }
  else if (type === 'pk') { const A = 10 ** (g / 40); b0 = 1 + al * A; b1 = a1 = -2 * c; b2 = 1 - al * A; a0 = 1 + al / A; a2 = 1 - al / A; }
  else { const A = 10 ** (g / 40), r = 2 * Math.sqrt(A) * al, k = type === 'hs' ? 1 : -1; b0 = A * ((A + 1) + k * (A - 1) * c + r); b1 = -2 * k * A * ((A - 1) + k * (A + 1) * c); b2 = A * ((A + 1) + k * (A - 1) * c - r); a0 = (A + 1) - k * (A - 1) * c + r; a1 = 2 * k * ((A - 1) - k * (A + 1) * c); a2 = (A + 1) - k * (A - 1) * c - r; }
  return [b0 / a0, b1 / a0, b2 / a0, a1 / a0, a2 / a0];
}
/** Filters x in place. st keeps the state between blocks. */
export function filt(x, c, st = [0, 0], from = 0, to = x.length) { let z1 = st[0], z2 = st[1]; const [b0, b1, b2, a1, a2] = c; for (let i = from; i < to; i++) { const v = x[i], y = b0 * v + z1; z1 = b1 * v - a1 * y + z2; z2 = b2 * v - a2 * y; x[i] = y; } st[0] = Math.abs(z1) < 1e-20 ? 0 : z1; st[1] = Math.abs(z2) < 1e-20 ? 0 : z2; return x; }
export const flt = (x, sr, type, f, q = .707, g = 0) => filt(x, bq(type, f, q, sr, g));
/** State variable filter for moving cutoffs. */
export class Svf {
  constructor(sr) { this.sr = sr; this.a = this.b = 0; this.set(1000, .7); }
  set(f, q) { const g = Math.tan(Math.PI * Math.min(f, this.sr * .45) / this.sr), k = this.k = 1 / q; this.a1 = 1 / (1 + g * (g + k)); this.a2 = g * this.a1; this.a3 = g * this.a2; }
  run(v) { const v3 = v - this.b, v1 = this.a1 * this.a + this.a2 * v3, v2 = this.b + this.a2 * this.a + this.a3 * v3; this.a = 2 * v1 - this.a; this.b = 2 * v2 - this.b; this.lp = v2; this.bp = v1 * this.k; this.hp = v - this.k * v1 - v2; return v2; }
}

// ------------------------------------------------------------------ band limited wavetables, one per octave
const TN = 2048, tables = {};
export function wave(shape) {
  if (tables[shape]) return tables[shape]; const set = [];
  for (let o = 0; o < 11; o++) {
    const t = new Float32Array(TN + 1), H = Math.max(1, Math.floor(1000 / 2 ** o)); // table o serves fundamentals up to 20 Hz * 2^o
    for (let h = 1; h <= H; h++) { let a = 0; const lan = Math.sin(Math.PI * h / (H + 1)) / (Math.PI * h / (H + 1));
      if (shape === 'saw') a = 1 / h; else if (shape === 'sq') a = h & 1 ? 1.27 / h : 0; else if (shape === 'tri') a = h & 1 ? ((h >> 1) & 1 ? -1 : 1) / (h * h) : 0; else if (shape === 'pulse') a = Math.sin(Math.PI * h * .22) * 1.1 / h; else if (shape === 'reed') a = (h & 1 ? 1 : .55) / h ** .75 * (h > 12 ? .5 : 1) * .5;
      if (!a) continue; a *= lan * .6; const w = TAU * h / TN; let s0 = 0, s1 = Math.sin(w); const k = 2 * Math.cos(w); for (let i = 0; i < TN; i++) { t[i] += a * s0; const s2 = k * s1 - s0; s0 = s1; s1 = s2; } }
    t[TN] = t[0]; set.push(t);
  }
  return tables[shape] = set;
}
export const tableFor = (set, f) => set[clamp(Math.ceil(Math.log2(Math.max(f, 1) / 20)), 0, 10)];
/** Reads a table; p is a phase in 0..1. */
export const rd = (t, p) => { const x = p * TN, i = x | 0; return t[i] + (t[i + 1] - t[i]) * (x - i); };

// ------------------------------------------------------------------ building blocks used by the recipes
/** Attack a seconds (raised cosine), then exponential fall that is 60 dB down after d seconds. */
export const env = (t, a, d) => t < 0 ? 0 : t < a ? .5 - .5 * Math.cos(Math.PI * t / a) : Math.exp(-6.9 * (t - a) / d);
/** Attack, hold, release. */
export const ahr = (t, a, h, r) => t < 0 ? 0 : t < a ? .5 - .5 * Math.cos(Math.PI * t / a) : t < a + h ? 1 : t < a + h + r ? .5 + .5 * Math.cos(Math.PI * (t - a - h) / r) : 0;

/** A sound under construction: mono buffer with helpers that add layers. */
export class Snd {
  constructor(sr, sec, seed) { this.sr = sr; this.n = Math.round(sr * sec); this.d = new Float32Array(this.n); this.r = rng(seed); }
  rr(a, b) { return a + this.r() * (b - a); }
  /** Sine that slides f0 to f1. */
  sine(t, d, f0, f1, amp, a = .002, slide = d) { const { sr, d: o } = this; let p = 0; const i0 = Math.round(t * sr), n = Math.min(this.n - i0, Math.round((a + d) * sr)); for (let i = 0; i < n; i++) { const s = i / sr; p += (f0 * (f1 / f0) ** Math.min(1, s / slide)) / sr; o[i0 + i] += Math.sin(TAU * p) * amp * env(s, a, d); } return this; }
  /** Filtered noise burst; mode lp bp hp. */
  noise(t, d, mode, f0, f1, q, amp, a = .001, e = null) { const { sr, d: o, r } = this, v = new Svf(sr), i0 = Math.round(t * sr), n = Math.min(this.n - i0, Math.round((a + d) * sr)); for (let i = 0; i < n; i++) { const s = i / sr; if ((i & 31) === 0) v.set(f0 * (f1 / f0) ** Math.min(1, s / d), q); v.run(r() * 2 - 1); o[i0 + i] += v[mode] * amp * (e ? e(s) : env(s, a, d)); } return this; }
  /** Struck object: list of [Hz, decay s, level]. */
  modes(t, list, amp, a = .0006) { for (const [f, d, l] of list) { if (f > this.sr * .46) continue; const { sr, d: o } = this, i0 = Math.round(t * sr), n = Math.min(this.n - i0, Math.round(d * 1.15 * sr)), ph = this.r() * TAU, w = TAU * f / sr, k = Math.exp(-6.9 / (d * sr)); let e = amp * l; const A = Math.max(1, a * sr); for (let i = 0; i < n; i++) { o[i0 + i] += Math.sin(w * i + ph) * e * (i < A ? i / A : 1); e *= k; } } return this; }
  /** Tone from a wavetable with pitch and level functions of time. */
  osc(shape, t, d, f, amp) { const { sr, d: o } = this, set = wave(shape), i0 = Math.round(t * sr), n = Math.min(this.n - i0, Math.round(d * sr)); let p = this.r(), tb = set[0], hz = 0; for (let i = 0; i < n; i++) { const s = i / sr; if ((i & 15) === 0) { hz = typeof f === 'function' ? f(s) : f; tb = tableFor(set, hz); } p += hz / sr; p -= p | 0; o[i0 + i] += rd(tb, p) * (typeof amp === 'function' ? amp(s) : amp); } return this; }
  add(b, t = 0, g = 1) { const i0 = Math.round(t * this.sr), n = Math.min(b.length, this.n - i0); for (let i = 0; i < n; i++) this.d[i0 + i] += b[i] * g; return this; }
  filt(type, f, q, g) { flt(this.d, this.sr, type, f, q, g); return this; }
  drive(k) { const d = this.d; let m = 0; for (const v of d) m = Math.max(m, Math.abs(v)); if (!m) return this; for (let i = 0; i < d.length; i++) d[i] = Math.tanh(d[i] / m * k); return this; }
  /** Human or animal voice: glottal pulses into parallel formants. f0(t) Hz, form(t) gives [f1,f2,f3], amp(t). */
  voice(t, d, f0, form, amp, { breath = .08, rough = .01, oq = .6, scale = 1, sub = 0, bw = 1 } = {}) {
    const { sr, d: o, r } = this, i0 = Math.round(t * sr), n = Math.min(this.n - i0, Math.round(d * sr)), F = [new Svf(sr), new Svf(sr), new Svf(sr), new Svf(sr), new Svf(sr)], lv = [1, .75, .5, .28, .16]; let p = r(), g1 = 0, jit = 1, sh = 1, alt = 1, hz = 0, A = 0;
    for (let i = 0; i < n; i++) {
      const s = i / sr; if ((i & 31) === 0) { hz = f0(s); A = amp(s); const q = form(s), f = [q[0], q[1], q[2], q[2] * 1.38 + 150, q[2] * 1.75 + 300]; for (let k = 0; k < 5; k++) F[k].set(f[k] * scale, [5.5, 9, 12, 12, 11][k] / bw); }
      p += hz * jit / sr; if (p >= 1) { p -= 1; jit = 1 + (r() - .5) * 2 * rough; sh = 1 + (r() - .5) * 6 * rough; alt = -alt; }
      const u = p / oq, g = u < .7 ? .5 - .5 * Math.cos(Math.PI * u / .7) : u < 1 ? Math.cos(Math.PI / 2 * (u - .7) / .3) : 0, x = (g - g1) * sr / Math.max(hz, 60) * .12 * sh * (1 + sub * alt) + (r() * 2 - 1) * breath * (.25 + g); g1 = g; let y = 0; for (let k = 0; k < 5; k++) { F[k].run(x); y += F[k].bp * lv[k] * (k & 1 ? -1 : 1); } o[i0 + i] += y * A;
    } return this;
  }
}

// ------------------------------------------------------------------ plucked string (Karplus-Strong with fractional tuning)
export function pluck(sr, f, sec, { bright = .6, damp = .5, decay = .996, pos = .18, bend = 0, bendT = .12, seed = 7, buzz = 0 } = {}) {
  const n = Math.round(sr * sec), o = new Float32Array(n), r = rng(seed), L = Math.ceil(sr / f * 1.6) + 8, line = new Float32Array(L), P = sr / f, ex = Math.round(P); let e0 = 0; const x = new Float32Array(ex);
  for (let i = 0; i < ex; i++) { e0 += (r() * 2 - 1 - e0) * bright; x[i] = e0; } const k = Math.max(1, Math.round(ex * pos)); let m = 0; for (let i = 0; i < ex; i++) m += x[i] / ex; const y = new Float32Array(ex); for (let i = 0; i < ex; i++) y[i] = x[i] - m - (x[(i - k + ex) % ex] - m) * .9;
  let w = 0, z = 0; for (let i = 0; i < n; i++) {
    const D = Math.max(1.01, P / (1 + bend * Math.exp(-i / sr / bendT)) - damp); let rp = w - D; while (rp < 0) rp += L; const a = rp | 0, fr = rp - a, v0 = line[a % L], v = v0 + (line[(a + 1) % L] - v0) * fr; let s = (v * (1 - damp) + z * damp) * decay; z = v; if (buzz && s > .2) s = .2 + (s - .2) * (1 - buzz);
    if (i < ex) s += y[i]; line[w] = s; w = (w + 1) % L; o[i] = s;
  } return o;
}

// ------------------------------------------------------------------ measuring and finishing
export function kWeight(x, sr) { const y = Float32Array.from(x); { const K = Math.tan(Math.PI * 1681.974450955533 / sr), Vh = 10 ** (3.999843853973347 / 20), Vb = Vh ** .4996667741545416, Q = .7071752369554196, a0 = 1 + K / Q + K * K; filt(y, [(Vh + Vb * K / Q + K * K) / a0, 2 * (K * K - Vh) / a0, (Vh - Vb * K / Q + K * K) / a0, 2 * (K * K - 1) / a0, (1 - K / Q + K * K) / a0]); } { const K = Math.tan(Math.PI * 38.13547087602444 / sr), Q = .5003270373238773, a0 = 1 + K / Q + K * K; filt(y, [1, -2, 1, 2 * (K * K - 1) / a0, (1 - K / Q + K * K) / a0]); } return y; }
/** Integrated loudness (gated, ITU 1770). chans = [L] or [L, R]; a mono sound is panned at constant power, so it counts once. */
export function lufs(chans, sr) { const c = chans.map((x) => kWeight(x, sr)), B = Math.round(sr * .4), H = Math.round(sr * .1), z = []; for (let i = 0; i + B <= c[0].length; i += H) { let e = 0; for (const x of c) for (let j = i; j < i + B; j++) e += x[j] * x[j]; z.push(e / B); } const L = (v) => -.691 + 10 * Math.log10(Math.max(v, 1e-12)), avg = (a) => a.reduce((s, v) => s + v, 0) / Math.max(1, a.length), a = z.filter((v) => L(v) > -70), t = L(avg(a)) - 10; return L(avg(a.filter((v) => L(v) > t))); }
/** Loudest 100 ms, K weighted: how loud a one shot feels. */
export function punchy(chans, sr, win = .1) { let best = 1e-12; const B = Math.min(chans[0].length, Math.round(sr * win)), H = Math.max(1, B >> 2), c = chans.map((x) => kWeight(x, sr)), full = Math.round(sr * win); for (let i = 0; i + B <= c[0].length; i += H) { let e = 0; for (const x of c) for (let j = i; j < i + B; j++) e += x[j] * x[j]; best = Math.max(best, e / full); } return -.691 + 10 * Math.log10(best); }
export const peak = (chans) => { let m = 0; for (const x of chans) for (let i = 0; i < x.length; i++) { const a = Math.abs(x[i]); if (a > m || a !== a) m = a; } return m; };
export function gain(chans, g) { for (const x of chans) for (let i = 0; i < x.length; i++) x[i] *= g; return chans; }
export const soft = (x) => { const a = Math.abs(x); return a < .7 ? x : Math.sign(x) * (.7 + .28 * Math.tanh((a - .7) / .28)); };
/** Cuts silence off the end, removes DC, fades both ends, sets the level. */
export function finish(chans, sr, level, { loop = false, fadeIn = .0008, ceil = .89, trim = true } = {}) {
  if (!loop) { for (const x of chans) flt(x, sr, 'hp', 22, .707); const p = peak(chans) * .0012; let e = chans[0].length - 1; if (trim) while (e > sr * .02) { let m = 0; for (const x of chans) m = Math.max(m, Math.abs(x[e])); if (m > p) break; e--; } const n = Math.min(chans[0].length, e + Math.round(sr * .012)), F = Math.round(sr * Math.min(.03, n / sr * .15)), A = Math.max(4, Math.round(sr * fadeIn)); chans = chans.map((x) => { const y = x.slice(0, n); for (let i = 0; i < F; i++) y[n - 1 - i] *= .5 - .5 * Math.cos(Math.PI * i / F); for (let i = 0; i < A; i++) y[i] *= .5 - .5 * Math.cos(Math.PI * i / A); return y; }); }
  else for (const x of chans) { let m = 0; for (const v of x) m += v; m /= x.length; for (let i = 0; i < x.length; i++) x[i] -= m; }
  let g = db(level - (loop ? lufsLoop(chans, sr) : punchy(chans, sr))); const pk = peak(chans) * g; gain(chans, g); if (pk > ceil) { const over = Math.min(pk, ceil * 1.6), k = over / pk; gain(chans, k); for (const x of chans) for (let i = 0; i < x.length; i++) x[i] = soft(x[i] / ceil * .98) * ceil; } return chans;
}
export function lufsLoop(chans, sr) { const c = chans.map((x) => { const y = new Float32Array(x.length * 2); y.set(x); y.set(x, x.length); return kWeight(y, sr).subarray(x.length); }); let e = 0; for (const x of c) for (let i = 0; i < x.length; i++) e += x[i] * x[i]; return -.691 + 10 * Math.log10(Math.max(1e-12, e / c[0].length)); }
/** For the small speaker of a phone, which gives nothing below 300 Hz: the low part of the sound is bent until it has overtones, and as much of them is added
 *  that not more than `loss` dB of the loudness is lost there. The ear hears the low note again from its overtones. The loudness as a whole stays. */
export function phoneBody(x, sr, loss, loop) {
  const run = (y, fn) => { if (loop) return circular(y, fn); const z = Float32Array.from(y); fn(z); return z; }, two = (z, t, f) => { flt(z, sr, t, f, .54); flt(z, sr, t, f, 1.3); }, loud = (y) => loop ? lufsLoop([y], sr) : punchy([y], sr), hp = (y) => run(y, (z) => two(z, 'hp', 300)), pw = (d) => 10 ** (d / 10);
  const L0 = loud(x), have = loud(hp(x)), want = L0 - loss; if (have >= want) return x; const lo = run(x, (z) => two(z, 'lp', 260)); let m = 0; if (loop) { for (const v of lo) m += v * v; m = 2 * Math.sqrt(m / lo.length); } else m = peak([lo]); if (!m) return x;
  const h = run(lo.map((v) => Math.tanh(v / m * 2.6 + .5) - .4621), (z) => { two(z, 'hp', 330); two(z, 'lp', 1500); }), g = Math.sqrt((pw(want) - pw(have)) / pw(loud(hp(h)))), y = x.map((v, i) => v + h[i] * g); gain([y], db(L0 - loud(y))); const p = peak([y]); if (p > .89) gain([y], .89 / p); return y;
}
/** Runs fn on a doubled copy and keeps the second half, so a periodic input gives a seamless loop. */
export function circular(x, fn) { const n = x.length, y = new Float32Array(n * 2); y.set(x); y.set(x, n); fn(y); return y.slice(n); }
