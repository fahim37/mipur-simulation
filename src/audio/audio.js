// All game sound. Nothing is loaded: a worker synthesises every sound at start-up and streams the radio.
//
//   const A = createAudio({ low });              start it early (while loading): the worker needs a few seconds
//   await A.unlock();                             from a click or a key press. Everything before that is silent but safe to call
//   A.setListener(x, y, z, yaw);  A.setVolumes({ master, sfx, radio });  A.update(dt);     every frame; volumes 0..1
//   const e = A.engine(kind);  e.set({ x, y, z, rpm, load, speed, inside });  e.stop();    keep one object and reuse it, or write e.x, e.rpm ... directly
//        kinds: sedan cng bus moto truck easybike erick (battery rickshaw) sports rickshaw (pedals: the flat van) bicycle.  rpm 0..1, load 0..1, speed m/s.  inside = the player is in or on it
//   A.horn(kind, x, y, z, seconds, seed, vol);    calling again for the same vehicle while it sounds makes it longer. seed keeps one vehicle on one pitch
//   A.siren(id, on, x, y, z);   A.skid(id, amount, x, y, z);   A.metro(id, { x, y, z, speed });   call each frame while they last
//   A.loop(id, key, amount, x, y, z, rate);       any loop of sfx.js at a place (run, stall ...), call again within 0.8 s to keep it up
//   A.play(name, { x, y, z, vol, rate });         without x it plays in the middle, dry. Names: A.names. Guns bring their echo and their far sound by themselves
//   const h = A.voice(buffer, at, radio);  A.voiceEnd(h);     speech. at = something with x y z that may move. Everything else steps back while somebody speaks
//   A.ambience({ traffic, crowd, night, rain, water, wind, bazaar, echo });   0..1 each, any subset. echo = under a flyover
//        distant horns, bells, crows and dogs are made from these values by themselves
//   A.radio.stations / set(i) / next() / off() / duck(on) / current / song;    duck(true) = heard from outside the car, small(true) = the little speaker of a three-wheeler or a phone, off(true) = dies away
//   A.tension(v);   pursuit score 0..1          A.pause(on);   A.info();   A.ready (promise)   A.progress 0..1
import workerSrc from './worker.js?worker';
import { SFX, HORNS, LOOPS, BEDS } from './sfx.js';
import { ENGINES, ANCHORS, cycAt } from './engines.js';
import { JETS, fanRate } from './jets.js'; import { STATIONS } from './songs.js';

const clamp = (x, a, b) => x < a ? a : x > b ? b : x, db = (d) => 10 ** (d / 20);
const BED_NAMES = ['traffic', 'crowd', 'night', 'rain', 'water', 'wind', 'bazaar'], KINDS = Object.keys(ENGINES), JETKINDS = Object.keys(JETS);
const CUES = { mission_start: 3, mission_pass: 4.6, mission_fail: 3.4, busted: 4.2, wasted: 5.2, wanted_up: 1.2 }, TUNED = /^(coin|cash|pickup|mission|wanted|busted|wasted|ui_|phone|metrochime|rickshaw_bell|whistle)/;
/** The user's mix: what the player does (engine, fists, guns, crashes) in front, voices and the street behind it. */
const LOUD = { punch: 1.55, kick: 1.5, hit_body: 1.4, stab: 1.3, bat_hit: 1.35, swish: 1.4, thud: 1.35, body_fall: 1.3, shot: 1.3, shot_smg: 1.4, shot_big: 1.25, gun_tail: 1.2, gun_pump: 1.3, gun_in: 1.3, gun_out: 1.3, crash_small: 1, crash_big: 1, smash: 1, clatter: .9, glass: 1, /* he hits something all the time: quieter than fists and guns */ brake_squeal: 1.2, car_start: 1.4, shout_m: .42, shout_f: .42, scream: .42, whistle: .6, dog: .55, crow: .5, pigeons: .85, rickshaw_bell: .65 };
const RADIO = .5; // the radio at full slider
const AMB_HORNS = ['sedan', 'cng', 'sedan', 'moto', 'cng', 'bus', 'sedan', 'truck', 'cng', 'easybike', 'moto', 'bus'];

export function createAudio({ low = false, ctx: given = null, worker: useWorker = true, seed = 0, from = null } = {}) {
  const MAX = low ? 20 : 32, ENG = low ? 4 : 9, STRIPS = MAX, CH = low ? 32768 : 32768, SR = low ? 32000 : 44100;
  let ctx = given, built = false, seedN = (seed || (Math.random() * 1e9)) >>> 0; const rnd = () => { seedN = (Math.imul(seedN, 1664525) + 1013904223) >>> 0; return seedN / 4294967296; };
  const bufs = from ? from._bufs : new Map(), waiting = []; let doneR, got = 0, total = 1; const ready = new Promise((r) => { doneR = r; });
  const L = { x: 0, y: 0, z: 0, rx: 1, rz: 0, fx: 0, fz: -1 }, vol = { master: 1, sfx: 1, radio: 1 };
  let g = null, strips = [], used = 0, reserved = 0, now = 0, tick = 0, cabin = 0, cueEnd = -1, sfxCalls = 0;

  // ---- worker -----------------------------------------------------------------------------------------------
  let W = null; const csr0 = given ? given.sampleRate : 48000; const count = () => { let n = 1 + 3; for (const k in SFX) n += low ? Math.min(3, Math.ceil(SFX[k].n / 2)) : SFX[k].n; for (const k of KINDS) n += ANCHORS(k).length; return n + Object.keys(LOOPS).length + Object.keys(BEDS).length; }; total = count();
  const onmsg = (e) => { const m = e.data; if (m.t === 'buf') { const b = new AudioBuffer({ length: m.ch[0].length, numberOfChannels: m.ch.length, sampleRate: m.sr }); for (let c = 0; c < m.ch.length; c++) b.copyToChannel(m.ch[c], c); let a = bufs.get(m.key); if (!a) bufs.set(m.key, a = []); a[m.v] = { b, ...m.meta }; got++; if (m.key === 'ir' && g?.conv && m.sr === ctx.sampleRate) g.conv.buffer = b; for (let i = waiting.length - 1; i >= 0; i--) if (waiting[i].name === m.key) { const w = waiting[i]; waiting.splice(i, 1); if (ctx && ctx.currentTime - w.t < .25) A.play(w.name, w.o); } } else if (m.t === 'chunk') onChunk(m); else if (m.t === 'done') { stat.renderMs = m.ms; got = total; doneR(); } };
  const spawn = (thread = useWorker) => { try { if (!thread) throw 0; const u = URL.createObjectURL(new Blob([workerSrc], { type: 'text/javascript' })); W = new Worker(u); W.onmessage = onmsg; W.onerror = (e) => { console.warn('audio worker', e.message); if (!got && !from) spawn(false); }; } catch { const box = { postMessage: (d) => setTimeout(() => onmsg({ data: d }), 0) }; new Function('self', workerSrc)(box); W = { postMessage: (d) => setTimeout(() => box.onmessage({ data: d }), 0) }; } W.postMessage({ t: 'init', sr: SR, csr: csr0, low, plan: !from }); }; // no worker allowed: same code, in small slices on this thread
  const stat = { renderMs: 0, chunkMs: 0, steals: 0, drops: 0, late: 0, revived: 0 };

  // ---- graph ------------------------------------------------------------------------------------------------
  const G = (v, to) => { const n = ctx.createGain(); n.gain.value = v; if (to) n.connect(to); return n; };
  function build() {
    if (built) return; built = true; g = {};
    // limiter with its hidden make-up gain undone, then a soft ceiling at 0.98: the output cannot clip whatever arrives
    g.out = G(vol.master, ctx.destination); const curve = new Float32Array(4097); for (let i = 0; i < 4097; i++) { const x = (i / 2048 - 1) * 4, a = Math.abs(x); curve[i] = Math.sign(x) * (a < .75 ? a : .75 + .23 * Math.tanh((a - .75) / .23)); }
    g.shape = ctx.createWaveShaper(); g.shape.curve = curve; g.shape.connect(g.out); g.pre = G(.25 * db(-(4 - 4 / 20) * .6), g.shape); g.lim = ctx.createDynamicsCompressor(); g.lim.threshold.value = -4; g.lim.knee.value = 0; g.lim.ratio.value = 20; g.lim.attack.value = .002; g.lim.release.value = .14; g.lim.connect(g.pre); g.sum = G(1, g.lim);
    g.sfx = G(vol.sfx, g.sum); g.vox = G(1, g.sfx); g.duck = G(1, g.sfx); /* everything but speech */ g.near = G(1, g.duck); g.world = ctx.createBiquadFilter(); g.world.type = 'lowpass'; g.world.frequency.value = 19000; g.world.Q.value = -3; g.world.connect(g.duck); g.bed = G(.26, g.world); /* the user wants the city in the background quieter */
    g.wet = G(1); g.conv = ctx.createConvolver(); g.conv.normalize = false; const ir = bufs.get('ir')?.[0]?.b; if (ir && ir.sampleRate === ctx.sampleRate) g.conv.buffer = ir; else if (ir || ctx.sampleRate !== csr0) W.postMessage({ t: 'ir', csr: ctx.sampleRate }); g.wet.connect(g.conv); g.echo = G(.5, g.world); g.conv.connect(g.echo);
    g.rvol = G(vol.radio * RADIO, g.sum); g.rduck = G(1, g.rvol); g.rlp = ctx.createBiquadFilter(); g.rlp.type = 'lowpass'; g.rlp.frequency.value = 16000; g.rlp.Q.value = -3; g.rlp.connect(g.rduck); g.rin = G(1, g.rlp); g.ten = G(.85, g.duck);
    for (let i = 0; i < STRIPS; i++) { const s = { i, busy: false, end: 0, score: 0, cost: 0, tag: '', near: false, flip: 0, x: 0, y: 0, z: 0, pos: false, base: 1, ref: 5, fc: 20000, vd: -1, dop: 1, lg: -1, lp: -1, lf: -1, src: null, own: null, rate: 1 }; s.pan = ctx.createStereoPanner(); s.pan.connect(g.world); s.lev = G(0, s.pan); s.send = G(0, g.wet); s.lev.connect(s.send); s.f = ctx.createBiquadFilter(); s.f.type = 'lowpass'; s.f.Q.value = -3; s.f.connect(s.lev); s.env = [G(0, s.f), G(0, s.f)]; strips.push(s); }
  }
  const setT = (p, v, tc) => p.setTargetAtTime(v, now, tc);

  // ---- voices: a fixed set of channel strips. A strip counts the sources it runs; the quietest one is given up when they run out ------------
  function free(s, fade = .012) { if (!s.busy) return; const e = s.env[s.flip]; e.gain.cancelScheduledValues(now); e.gain.setTargetAtTime(0, now, fade / 3); if (s.src) { try { s.src.stop(now + fade * 2.5); } catch { /* over */ } s.src = null; } if (s.own) { if (s.own.s) engCut(s.own, now + fade * 2.5); s.own.strip = null; s.own = null; } used -= s.cost; s.cost = 0; s.busy = false; s.end = now + fade * 2.5; }
  function grab(score, cost) {
    while (used + reserved + cost > MAX) { let w = null; for (let i = 0; i < STRIPS; i++) { const s = strips[i]; if (s.busy && (!w || s.score < w.score)) w = s; } if (!w || w.score >= score) return null; stat.steals++; free(w); }
    let b = null; for (let i = 0; i < STRIPS; i++) { const s = strips[i]; if (!s.busy && (!b || s.end < b.end)) b = s; } if (!b) return null; b.busy = true; b.horn = false; b.cost = cost; used += cost; b.score = score; b.flip ^= 1; b.vd = -1; b.dop = 1; b.lg = b.lp = b.lf = -1; b.t0 = Math.max(now, b.end); b.end = Infinity; const e = b.env[b.flip].gain; e.cancelScheduledValues(now); e.setValueAtTime(0, now); return b;
  }
  const squeeze = () => { while (used + reserved > MAX) { let w = null; for (let i = 0; i < STRIPS; i++) { const s = strips[i]; if (s.busy && (!w || s.score < w.score)) w = s; } if (!w) return; stat.steals++; free(w); } };
  const falloff = (d, ref) => { if (d <= ref) return 1; const m = ref * 28; return d >= m ? 0 : (ref / d) ** 1.1 * Math.min(1, (m - d) / (m * .35)); };
  const dist = (x, y, z) => Math.sqrt((x - L.x) ** 2 + (y - L.y) ** 2 + (z - L.z) ** 2);
  /** Level, side and dullness from where the thing is. hard = at once (a new voice). */
  function place(s, hard, dt) {
    let gn = s.base, pan = 0, fc = s.fc, wet = 0; if (s.pos) { const dx = s.x - L.x, dz = s.z - L.z, d = Math.max(.01, dist(s.x, s.y, s.z)), side = (dx * L.rx + dz * L.rz) / d, front = (dx * L.fx + dz * L.fz) / d; gn *= falloff(d, s.ref) * (front < 0 ? 1 + .22 * front : 1); pan = side * Math.min(1, d / 2.5) * .88; fc = Math.min(fc, 21000 / (1 + d / 26)) * (front < 0 ? 1 + .3 * front : 1); wet = Math.min(.8, .07 + d / 130) * s.wet; if (dt > 0 && s.vd >= 0) { const fast = s.own?.jet /* a fly-past */, v = clamp((d - s.vd) / dt, fast ? -110 : -45, fast ? 130 : 45), k = 343 / (343 + v); if (Math.abs((d - s.vd) / dt) < (fast ? 330 : 90)) s.dop += (k - s.dop) * .35; } s.vd = d; }
    if (!(gn + pan + fc + wet < 1e9)) { gn = pan = wet = 0; fc = 1000; } // a bad position makes silence, not an exception
    if (hard) { s.lev.gain.cancelScheduledValues(now); s.lev.gain.setValueAtTime(gn, s.t0); s.pan.pan.cancelScheduledValues(now); s.pan.pan.setValueAtTime(pan, s.t0); s.f.frequency.cancelScheduledValues(now); s.f.frequency.setValueAtTime(fc, s.t0); s.send.gain.cancelScheduledValues(now); s.send.gain.setValueAtTime(wet, s.t0); }
    else if (s.own?.air) { /* measured against what was really set, so a slow change arrives too (below, for the others, the last wish counts and slow changes are lost; their mix was tuned that way) */ if (Math.abs(gn - s.lg) > .01 * s.lg + 1e-4) setT(s.lev.gain, s.lg = gn, .03); if (Math.abs(pan - s.lp) > .01) setT(s.pan.pan, s.lp = pan, .03); if (Math.abs(fc - s.lf) > .03 * s.lf) { setT(s.f.frequency, s.lf = fc, .05); setT(s.send.gain, wet, .05); } s.amp = gn; return gn; }
    else { if (Math.abs(gn - s.lg) > .01 * s.lg + 1e-4) setT(s.lev.gain, gn, .03); if (Math.abs(pan - s.lp) > .01) setT(s.pan.pan, pan, .03); if (Math.abs(fc - s.lf) > .03 * s.lf) { setT(s.f.frequency, fc, .04); setT(s.send.gain, wet, .05); } } s.lg = gn; s.lp = pan; s.lf = fc; s.amp = gn; return gn;
  }
  function route(s, near) { if (s.near === near) return; s.near = near; s.pan.disconnect(); s.pan.connect(near ? g.near : g.world); }
  const source = (b, to, rate, loop, at) => { const n = ctx.createBufferSource(); n.buffer = b.b; n.playbackRate.value = rate; if (loop) { n.loop = true; if (b.le) { n.loopStart = b.ls; n.loopEnd = b.le; } } n.connect(to); n.start(at, loop && !b.le ? rnd() * b.b.duration : 0); return n; };

  // ---- one shots ----------------------------------------------------------------------------------------------
  const mute = () => !given && ctx.state !== 'running'; /* a context that stands still would play everything at once later */
  const lastV = {}, lastT = {}, NONE = {}, GUNS = { shot: [1, 1], shot_smg: [1.18, .72], shot_big: [.8, 1.3] } /* pitch and size of echo and far sound */, GAP = { hit_wall: low ? .11 : .06, hit_ground: low ? .11 : .06, hit_metal: low ? .11 : .06, hit_body: .05, whizz: .2 }, LATE = /^(shot|gun_far|gun_tail|explosion|crash_big)/, gp = { x: 0, y: 0, z: 0, vol: 1, rate: 1 }; let tailT = -1, farT = -1;
  /** A shot: crack near by, a dull thump with rolling echo far off, and the walls of the street answering. Fast fire shares its echoes. */
  function play(name, o = NONE) {
    const q = GUNS[name]; if (!q || !built || o.x === undefined) return one(name, o); const v = o.vol ?? 1, d = dist(o.x, o.y ?? L.y, o.z), u = clamp((d - 30) / 80, 0, 1), f = u * u * (3 - 2 * u); gp.x = o.x; gp.y = o.y ?? L.y; gp.z = o.z; let ok = true; const t = ctx.currentTime; if (f < .95) { gp.vol = v * (1 - f); gp.rate = o.rate ?? 1; ok = one(name, gp); }
    gp.rate = q[0]; if (t - tailT > (low ? .7 : .4) || t < tailT) { tailT = t; gp.vol = v * q[1] * (.8 + .7 * amb.echo); one('gun_tail', gp); } if (f > .06 && (t - farT > (low ? .3 : .16) || t < farT)) { farT = t; gp.vol = v * q[1] * f; one('gun_far', gp); } return ok;
  }
  function one(name, o = NONE) {
    const d = SFX[name]; if (!d || !built || mute()) return false; const list = bufs.get(name); if (!list) { if (waiting.length < 8) waiting.push({ name, o: { ...o }, t: ctx.currentTime }); W.postMessage({ t: 'want', key: name }); return false; }
    now = ctx.currentTime; if (now - lastT[name] < (GAP[name] || .02) && now >= lastT[name]) return false; /* eight pellets in one wall are one sound */ if (name === 'crash_small' && (now - lastT.crash_big < .12 || now - lastT.smash < .12)) return false; /* one crash, not three */ const pos = o.x !== undefined, v0 = (o.vol ?? 1) * (LOUD[name] || 1), ref = d.ref || 5, y = o.y ?? L.y; let score = v0 * db(d.lvl + 24); if (pos) { const f = falloff(dist(o.x, y, o.z), ref); if (!(f * v0 >= .004)) return false; score *= f; } if (CUES[name] || !pos) score = 9; if (o.amb || name === 'gun_tail') score *= .3;
    const s = grab(score, 1); if (!s) { stat.drops++; return false; } lastT[name] = now; const late = pos && LATE.test(name) ? Math.min(.6, Math.max(0, dist(o.x, y, o.z) - 15) / 343) : 0; /* sound is slower than light */ let v = (rnd() * list.length) | 0; if (list.length > 1 && v === lastV[name]) v = (v + 1) % list.length; lastV[name] = v; const b = list[v] || list[0], rate = (o.rate ?? 1) * (TUNED.test(name) ? 1 : 1 + (rnd() - .5) * .07);
    s.pos = pos; s.x = o.x ?? 0; s.y = y; s.z = o.z ?? 0; s.base = v0; s.ref = ref; s.wet = d.ref ? 1 : 0; s.fc = 20000; s.tag = name; s.rate = rate; s.loop = false; route(s, !pos); place(s, true, 0); const e = s.env[s.flip].gain; e.setValueAtTime(1, s.t0); s.src = source(b, s.env[s.flip], rate, false, s.t0 + late); s.end = s.t0 + late + b.b.duration / rate + .02; if (CUES[name]) cueEnd = Math.max(cueEnd, now + CUES[name]); sfxCalls++; return true;
  }
  // ---- horns --------------------------------------------------------------------------------------------------
  function hornFor(s, sec, n = 1, gap = 0) { const e = s.env[s.flip].gain; let t = s.t0; e.cancelScheduledValues(now); e.setValueAtTime(0, now); for (let i = 0; i < n; i++) { e.setValueAtTime(0, t); e.linearRampToValueAtTime(1, t + .007); e.setValueAtTime(1, t + sec); e.linearRampToValueAtTime(0, t + sec + .05); t += sec + .05 + gap; } s.src.stop(t - gap + .01); s.end = t - gap + .015; }
  function hornMore(s, end) { const e = s.env[s.flip].gain; if (e.cancelAndHoldAtTime) e.cancelAndHoldAtTime(now); else { e.cancelScheduledValues(now); e.setValueAtTime(1, now); } e.linearRampToValueAtTime(1, now + .012); e.setValueAtTime(1, end); e.linearRampToValueAtTime(0, end + .05); s.src.stop(end + .06); s.end = end + .065; }
  function horn(kind, x, y, z, sec = .4, sd = -1, vol = 1, amb = false, n = 1, gap = .08) {
    if (!built || mute()) return; now = ctx.currentTime; if (kind === 'rickshaw' || kind === 'bicycle') { if (kind === 'bicycle') bell.rate = 1.28; else bell.rate = sd >= 0 ? .94 + (sd * .137 % 1) * .12 : 1; bell.x = x; bell.y = y; bell.z = z; bell.vol = vol * (kind === 'bicycle' ? .7 : 1); play('rickshaw_bell', bell); return; }
    const h = HORNS[kind] ? kind : 'sedan', u = sd >= 0 ? (sd * .6180339) % 1 : rnd(), key = 'horn_' + (h === 'bus' && (sd >= 0 ? sd & 1 : u > .5) ? 'bus2' : h); if (!amb) for (let i = 0; i < STRIPS; i++) { const s = strips[i]; if (s.busy && s.tag === key && s.pos && Math.abs(s.x - x) + Math.abs(s.z - z) < 4) { s.x = x; s.y = y; s.z = z; if (s.end < now + sec) hornMore(s, now + sec); return; } }
    if (sd >= 0 || amb) { let n1 = 0; for (let i = 0; i < STRIPS; i++) if (strips[i].busy && strips[i].horn) n1++; if (n1 >= (amb ? 1 : low ? 2 : 3)) return; } // never a din; the player's own horn always sounds
    if (!amb && sd >= 0) { if (h === 'bus' || h === 'erick') sec = Math.max(sec, .46); else if (sec < .3 && rnd() < .45) n = 2; timer.horn = Math.max(timer.horn, 2.5); }
    const l = bufs.get(key); if (!l) { W.postMessage({ t: 'want', key }); return; } const ref = HORNS[h].ref, f = falloff(dist(x, y, z), ref) * vol; if (!(f >= .004)) return; const s = grab(f * (amb ? .35 : 1.6), 1); if (!s) { stat.drops++; return; } s.pos = true; s.x = x; s.y = y; s.z = z; s.base = vol * (cabin && sd >= 0 ? .75 : 1); s.ref = ref; s.wet = amb ? 1.5 : 1; s.fc = 20000; s.tag = key; s.horn = true; s.rate = .955 + u * .09; s.loop = true; route(s, false); place(s, true, 0); s.src = source(l[0], s.env[s.flip], s.rate, true, s.t0); hornFor(s, Math.max(.06, sec), n, gap);
  }
  const bell = { x: 0, y: 0, z: 0, vol: 1, rate: 1 };

  // ---- engines: any number of handles, the loudest few get a voice --------------------------------------------------
  const engines = []; class Engine {
    constructor(k) { this.jet = !!JETS[k]; this.kind = this.jet || ENGINES[k] ? k : 'sedan'; this.K = this.jet ? JETS[k] : ENGINES[this.kind]; this.air = !!this.K.cab; this.vol = 1; this.n = this.th = 0; /* jets: shaft and thrust */ this.x = this.y = this.z = 0; this.rpm = 0; this.load = 0; this.speed = 0; this.inside = false; this.strip = null; this.score = 0; this.even = 0; this.r0 = 0; this.r = 0; this.l = 0; this.on = true; const a = this.jet ? ['air_body', 'air_rush', this.K.fan, 'air_burn'] : ANCHORS(this.kind); this.an = a; this.g = a.map(() => null); this.s = a.map(() => null); this.q = a.map(() => 0); this.zero = a.map(() => 0); this.wob = rnd() * 9; this.pedal = this.K.pedal || this.K.free; }
    set(o) { if (o.x !== undefined) { this.x = o.x; this.y = o.y ?? this.y; this.z = o.z; } if (o.rpm !== undefined) this.rpm = o.rpm; if (o.load !== undefined) this.load = o.load; if (o.speed !== undefined) this.speed = o.speed; if (o.inside !== undefined) this.inside = o.inside; }
    stop() { if (!this.on) return; if (this.jet && this.strip) { /* it runs down by itself, engUpdate takes it away */ this.on = false; this.rpm = this.load = 0; return; } this.off(); }
    off() { this.on = false; const i = engines.indexOf(this); if (i >= 0) engines.splice(i, 1); if (this.strip) engOff(this, .12); }
  }
  function engCut(e, at) { for (let j = 0; j < e.s.length; j++) drop(e, j, at); } function drop(e, j, at) { const n = e.s[j], q = e.g[j]; if (!n) return; n.onended = () => q.disconnect(); n.stop(at); e.s[j] = e.g[j] = null; }
  const engOff = (e, fade) => free(e.strip, fade);
  const engLevel = (e) => { const K = e.K, r = clamp(e.jet ? e.th : e.r, 0, 1.1); let l = K.lvl[0] + (K.lvl[1] - K.lvl[0]) * r ** .8; if (e.jet) l += 20 * Math.log10(Math.max(.001, Math.min(1, e.n / .22))); else if (!e.pedal && !K.motor) l += -5 + 5 * e.l; else if (Math.abs(e.speed) < .3 && e.r < .03) l = -90; return l; };
  /** Jets: four layers (jets.js) on one strip. Roar and rush follow the thrust, the fan follows the shaft, which is always late; coming towards him the fan is heard, going away the fire. */
  let burnV = 0, burnT = -9; const dB = (c, u) => db(c[0] + (c[1] - c[0]) * u ** c[2]); function jetStep(e, dt) {
    let s = e.strip; const K = e.K, a = e.an; for (let j = 0; j < 3; j++) if (!bufs.has(a[j])) { if (!e.asked) { e.asked = true; for (const k of a) W.postMessage({ t: 'want', key: k }); } return; }
    if (!s) { s = grab(e.score, 1); if (!s) return; e.strip = s; s.own = e; s.src = null; s.tag = 'eng_' + e.kind; s.wet = .5; s.ref = K.ref; s.loop = true; s.env[s.flip].gain.setTargetAtTime(1, s.t0, .04); s.fresh = true; }
    const near = !!e.inside, cab = near && A.cockpit, n = clamp(e.n, 0, 1.12), q = clamp(e.th, 0, 1.05); if (s.fresh) route(s, near); else if (s.near !== near) { /* he gets in or out: fades over to a new strip, no click */ engOff(e, .2); return; } s.score = e.score * 1.35 + (near ? 50 : 0); s.pos = !near; s.x = e.x; s.y = e.y; s.z = e.z; const f = cab ? K.cab : K.fc; s.fc = f[0] + (f[1] - f[0]) * q; s.base = (near ? 1.6 * (cab ? K.cab[2] : 1) : cabin ? .68 : 1.1) * (1 - .11 * e.even) * e.vol; place(s, s.fresh, dt); s.fresh = false;
    const lit = clamp(n / .2, 0, 1), d = near ? 1 : s.dop, to = clamp((d - 1) * 2, -.5, .7), ab = K.burn && e.on && near && now - burnT < .3 ? burnV : e.burn * +e.on || 0, pit = (K.pitch[0] + (K.pitch[1] - K.pitch[0]) * q) * d, w = 1 + .004 * Math.sin(tick * .7 + e.wob); let cost = 0; for (let j = 0; j < 4; j++) {
      const v = j === 0 ? dB(K.body, q) * lit * lit * (1 - .5 * to) : j === 1 ? dB(K.rush, q) * lit * lit : j === 2 ? dB(K.sing, n) * Math.min(1, n * 7) * (1 + to) * (cab ? .8 : 1) : ab > .02 ? ab * db(K.burn) * (1 - .5 * to) : 0, rate = j === 2 ? fanRate(n) * w * d : j === 3 ? .96 * d : pit, on = v > .003 && bufs.has(a[j]);
      if (on) { e.zero[j] = 0; if (!e.s[j]) { if (used + reserved >= MAX && cost) continue; const gn = ctx.createGain(); gn.gain.value = 0; gn.connect(s.env[s.flip]); e.g[j] = gn; e.s[j] = source(bufs.get(a[j])[0], gn, rate, true, Math.max(now, s.t0)); e.q[j] = 0; } } else if (e.s[j] && (e.zero[j] += dt) > .4) { drop(e, j, now); continue; }
      if (e.s[j]) { cost++; const x = on ? v : 0; if (Math.abs(x - e.q[j]) > .006) { setT(e.g[j].gain, x, .05); e.q[j] = x; } setT(e.s[j].playbackRate, rate, .05); } }
    cost = Math.max(1, cost); used += cost - s.cost; s.cost = cost;
  }
  function engStep(e, dt) {
    if (e.jet) return jetStep(e, dt);
    let s = e.strip; const list = bufs.get('eng_' + e.kind); if (!s) { if (!list || list.length < e.an.length) return; s = grab(e.score, 1); if (!s) return; e.strip = s; s.own = e; s.src = null; s.tag = 'eng_' + e.kind; s.wet = .35; s.ref = e.K.ref; s.loop = true; s.env[s.flip].gain.setTargetAtTime(1, s.t0, .04); s.fresh = true; }
    const near = !!e.inside, K = e.K; route(s, near); s.score = e.score * 1.35 + (near ? 50 : 0); s.pos = !near; s.x = e.x; s.y = e.y; s.z = e.z; const w = 1 + .008 * Math.sin(tick * .9 + e.wob) + .005 * Math.sin(tick * 2.3 + e.wob * 2), cyc = Math.max(.05, cycAt(e.kind, clamp(e.r, 0, 1.15))) * w, h = K.hiss; s.fc = near && K.closed ? (low ? 1000 : 700) + 1500 * e.l + 500 * e.r : near && K.cab && A.cockpit ? K.cab[0] + (K.cab[1] - K.cab[0]) * e.l : h[0] + (h[1] - h[0]) * clamp(e.l * .7 + e.r * .5, 0, 1); s.base = (near ? (K.closed ? 1.9 : 1.6) * (K.cab && A.cockpit ? K.cab[2] : 1) : cabin ? .68 : 1.1) * (1 - (e.air ? .11 : .32) * e.even); place(s, s.fresh, dt); s.fresh = false;
    const a = e.an, lf = Math.log(cyc), L0 = engLevel(e); let cost = 0; for (let j = 0; j < a.length; j++) { // only the loop nearest in speed plays; two while they cross
      let k = 1; if (j > 0) k *= xf((lf - Math.log(a[j - 1])) / Math.log(a[j] / a[j - 1])); if (j < a.length - 1) k *= xf(1 - (lf - Math.log(a[j])) / Math.log(a[j + 1] / a[j])); const Lj = K.lvl[0] + (K.lvl[1] - K.lvl[0]) * (j / (a.length - 1)) ** .8, v = k < .002 || L0 < -80 ? 0 : k * db(L0 - Lj), rate = clamp(cyc / list[j].cyc * (near ? 1 : s.dop), .2, 4);
      if (v > 0) { e.zero[j] = 0; if (!e.s[j]) { if (used + reserved >= MAX && cost) continue; const gn = ctx.createGain(); gn.gain.value = 0; gn.connect(s.env[s.flip]); e.g[j] = gn; e.s[j] = source(list[j], gn, rate, true, Math.max(now, s.t0)); e.q[j] = 0; } } else if (e.s[j] && (e.zero[j] += dt) > .4) { drop(e, j, now); continue; }
      if (e.s[j]) { cost++; if (Math.abs(v - e.q[j]) > .008) { setT(e.g[j].gain, v, .035); e.q[j] = v; } setT(e.s[j].playbackRate, rate, .035); } }
    cost = Math.max(1, cost); used += cost - s.cost; s.cost = cost;
  }
  const xf = (u) => { u = clamp((u - .3) / .4, 0, 1); return Math.sin(u * Math.PI / 2); };
  const top = new Array(ENG).fill(null);
  function engUpdate(dt) {
    let n = 0; cabin = 0; let mine = null; for (let i = engines.length - 1; i >= 0; i--) { const e = engines[i]; if (e.jet) { const x = clamp((+e.rpm || 0) / .94, 0, 1.12), y = clamp(((+e.load || 0) - .1) / .9, 0, 1.05); e.n += (x - e.n) * (1 - Math.exp(-dt / e.K.spool[x > e.n ? 0 : 1])); e.th += (y - e.th) * (1 - Math.exp(-dt / .38)); if (!e.on && e.n < .045) { e.off(); continue; } } const sp = Math.abs(e.speed) || 0, want = e.pedal ? clamp(sp / (e.K.free ? 8 : 5.5), 0, 1.1) : +e.rpm || 0; e.r += (want - e.r) * Math.min(1, dt * 14); e.l += ((+e.load || 0) - e.l) * Math.min(1, dt * 12); e.r0 += (e.r - e.r0) * Math.min(1, dt * 1.2); e.even = clamp(e.even + (Math.abs(e.r - e.r0) < .035 ? dt / 5 : -dt * 1.6), 0, 1); if (e.inside) { if (!e.K.cab) mine = e; /* an aircraft has no tyres on the road */ if (e.K.closed) cabin = 1; } e.score = e.inside ? 99 : falloff(dist(e.x, e.y, e.z), e.K.ref) * db(engLevel(e) + 24) * (e.strip ? 1.3 : 1); if (!(e.score >= .004)) continue; let j = n < ENG ? n++ : (top[ENG - 1].score < e.score ? ENG - 1 : -1); if (j < 0) continue; while (j > 0 && top[j - 1].score < e.score) { top[j] = top[j - 1]; j--; } top[j] = e; }
    for (let i = 0; i < engines.length; i++) { const e = engines[i]; if (!e.strip) continue; let keep = false; for (let j = 0; j < n; j++) if (top[j] === e) { keep = true; break; } if (!keep) engOff(e, .09); } for (let j = 0; j < n; j++) engStep(top[j], dt); for (let j = 0; j < ENG; j++) top[j] = null;
    const ts = mine ? Math.abs(mine.speed) || 0 : 0; loopSet('tyre', 'tyre', ts > 1.5 ? clamp(ts / 24, 0, 1.2) ** 1.3 : 0, 0, 0, 0, .65 + ts / 45, .5, true);
  }
  // ---- things that sound for as long as they are kept up: skids, sirens, trains --------------------------------------------
  const held = new Map(), kSkid = new Map(), kScrub = new Map(), kSiren = new Map(), kScr = new Map(), keyOf = (m, id, pre) => { let k = m.get(id); if (!k) m.set(id, k = pre + id); return k; }; function loopSet(id, key, amt, x, y, z, rate, stay, near = false) {
    let h = held.get(id); if (!h) { if (amt <= .01) return null; h = { id, key, strip: null, amt: 0, x, y, z, rate: 1, seen: 0, stay, near, wet: 1 }; held.set(id, h); } h.amt = amt; h.key = key; h.x = x; h.y = y; h.z = z; h.rate = rate; h.seen = now; h.stay = stay; return h; }
  function heldStep(h, dt) {
    if (now - h.seen > h.stay) h.amt = 0; const D = LOOPS[h.key], l = bufs.get(h.key), f = h.amt * (h.near ? 1 : falloff(dist(h.x, h.y, h.z), D.ref)); let s = h.strip; if (s && s.tag !== h.key) { s.own = null; h.strip = null; free(s, .06); s = null; }
    if (!(f >= .004)) { if (s) { s.own = null; h.strip = null; free(s, .08); } if (h.amt <= .01 && now - h.seen > .5) held.delete(h.id); return; } if (!l) return;
    if (!s) { s = grab(f * db(D.lvl + 24), 1); if (!s) return; h.strip = s; s.own = h; s.tag = h.key; s.pos = !h.near; s.ref = D.ref; s.wet = 1; s.fc = 20000; s.loop = true; s.x = h.x; s.y = h.y; s.z = h.z; s.base = h.amt; route(s, h.near); place(s, true, 0); s.src = source(l[0], s.env[s.flip], h.rate, true, s.t0); s.env[s.flip].gain.setTargetAtTime(1, s.t0, .025); }
    s.x = h.x; s.y = h.y; s.z = h.z; s.base = h.amt * (h.siren && talk && !talk.radio ? .6 : 1); /* words lie where the siren lies */ s.score = f * db(D.lvl + 24) * 1.3; place(s, false, dt); setT(s.src.playbackRate, h.rate * (h.near ? 1 : s.dop), .04);
  }
  let s1 = null, s2 = null; const sirenFind = (h) => { if (!h.siren || !h.on) return; h.d = dist(h.x, h.y, h.z); if (!s1 || h.d < s1.d) { s2 = s1; s1 = h; } else if (!s2 || h.d < s2.d) s2 = h; }, sirenSet = (h) => { if (h.siren) h.amt = !h.on ? 0 : h === s1 ? 1 : h === s2 ? .45 : 0; }, sirens = () => { s1 = s2 = null; held.forEach(sirenFind); held.forEach(sirenSet); };
  const trains = new Map(); function metro(id, o) {
    if (!built) return; now = ctx.currentTime; let t = trains.get(id); if (!t) { t = { k: ['mr' + id, 'mm' + id, 'mb' + id], v: o.speed || 0, a: 0, run: 0 }; trains.set(id, t); } const v = Math.abs(o.speed || 0), dt = Math.max(.001, now - (t.t ?? now)); if (dt > .02 || t.t === undefined) { t.a += (clamp((v - t.v) / dt, -3, 3) - t.a) * .2; t.v = v; t.t = now; t.run += v * dt; }
    loopSet(t.k[0], 'metro', v < .1 ? 0 : clamp(v / 19, 0, 1.1) ** .8, o.x, o.y, o.z, .72 + v / 55, 1); loopSet(t.k[1], 'metromotor', v < .1 ? 0 : clamp(.25 + Math.abs(t.a) * .7, 0, 1) * clamp(v / 3, 0, 1), o.x, o.y, o.z, clamp(.35 + v / 13, .3, 2.6), 1); loopSet(t.k[2], 'metrobrake', t.a < -.25 && v < 7 && v > .4 ? clamp(-t.a, 0, 1) * clamp(v / 2, 0, 1) * clamp((7 - v) / 3, 0, 1) : 0, o.x, o.y, o.z, .92 + v / 60, 1);
    if (t.run > 12.5) { t.run %= 12.5; click.x = o.x; click.y = o.y; click.z = o.z; click.vol = clamp(v / 14, .2, 1); play('railclick', click); }
  } const click = { x: 0, y: 0, z: 0, vol: 1 };

  // ---- ambience --------------------------------------------------------------------------------------------------
  const amb = { traffic: 0, crowd: 0, night: 0, rain: 0, water: 0, wind: 0, bazaar: 0, echo: 0, high: 0 /* he flies: no crows, horns or dogs round his ears */ }, beds = BED_NAMES.map((k) => ({ k, src: null, g: null, v: 0, lv: 0 })), timer = { horn: 1, bell: 2, crow: 3, dog: 4, pig: 20 }, ap = { x: 0, y: 0, z: 0, vol: 1, amb: true };
  let alive = false; const around = (lo, hi) => { const a = rnd() * Math.PI * 2, d = lo + (hi - lo) * rnd(); ap.x = L.x + Math.cos(a) * d; ap.z = L.z + Math.sin(a) * d; ap.y = L.y + 1; return ap; };
  const wait = (rate) => rate < 1e-4 ? 9 : Math.min(30, -Math.log(1 - rnd() * .999) / rate);
  function ambStep(dt) {
    const cap = low ? 3 : 7; let n = 0; for (let i = 0; i < beds.length; i++) { const b = beds[i]; let want = amb[b.k]; if (b.k === 'night') want *= 1 - .8 * amb.rain; if (want < .02) want = 0; b.v += (want - b.v) * Math.min(1, dt * 1.4); if (b.v < .004) b.v = 0; if (b.v > 0) n++; }
    while (n > cap) { let w = null; for (let i = 0; i < beds.length; i++) if (beds[i].v > 0 && (!w || beds[i].v < w.v)) w = beds[i]; w.v = 0; n--; } // phones: three beds at most
    for (let i = 0; i < beds.length; i++) { const b = beds[i], l = bufs.get(b.k); if (b.v > 0 && !b.src && l && used + reserved < MAX) { b.g = G(0, g.bed); b.src = source(l[0], b.g, 1, true, now); reserved++; b.lv = 0; } if (!b.src) continue; if (b.v === 0) { b.g.gain.setTargetAtTime(0, now, .05); b.src.stop(now + .4); b.src = null; reserved--; continue; } const v = b.v ** 1.25; if (Math.abs(v - b.lv) > .004) { setT(b.g.gain, v, .12); b.lv = v; } }
    if (!alive) return; const t = amb.traffic, day = (1 - amb.night) * (1 - amb.high), dry = 1 - amb.rain * .8; // life on its own
    if ((timer.horn -= dt) < 0) { timer.horn = wait(t * t * .1 + t * .035); if (t > .03) { const k = AMB_HORNS[(rnd() * 12) | 0], p = around(28, 60 + 170 * (1 - t * .4)), m = k === 'bus' || k === 'easybike' ? 1 : 1 + ((rnd() * rnd() * 4) | 0), len = k === 'bus' ? .7 + rnd() * .9 : m > 1 ? .09 + rnd() * .12 : .15 + rnd() ** 2 * 1.3; horn(k, p.x, p.y, p.z, len, (rnd() * 997) | 0, .26 + rnd() * .3, true, m, .04 + rnd() * .1); } }
    if ((timer.bell -= dt) < 0) { timer.bell = wait(t * .15 + amb.bazaar * .18); if (t + amb.bazaar > .05) { const p = around(9, 48); p.vol = .5 + rnd() * .5; p.rate = .94 + rnd() * .14; play('rickshaw_bell', p); p.rate = 1; } }
    if ((timer.crow -= dt) < 0) { timer.crow = wait(.13 * day * dry); if (day * dry > .35) { const p = around(14, 90); p.y += 9; p.vol = .5 + rnd() * .5; play('crow', p); } } if ((timer.pig -= dt) < 0) { timer.pig = wait(.018 * day * dry); if (day * dry > .5) { const p = around(9, 30); p.y += 6; p.vol = .7; play('pigeons', p); } }
    if ((timer.dog -= dt) < 0) { timer.dog = wait(.085 * amb.night * dry); if (amb.night > .4) { const p = around(35, 170); p.vol = .8; play('dog', p); } }
  }

  // ---- radio: the worker sends 0.7 s pieces, they are laid end to end on exact samples -----------------------------------------
  const R = { cur: -1, gen: 0, next: 0, live: 0, k: 0, t0: 0, pool: [], ducked: false, small: false, song: '', jingle: false, fade: null, epoch: 0 }; const AHEAD = 7; // pieces kept ready: the first bars of a new song take a slow phone several seconds
  function onChunk(m) {
    if (m.gen !== R.gen || R.cur < 0 || !built) return; stat.chunkMs = m.ms; R.song = m.jingle ? '' : m.song; const t = ctx.currentTime; if (R.k === 0) R.t0 = Math.ceil(Math.max(R.t0, t + .06) * ctx.sampleRate) / ctx.sampleRate; let at = R.t0 + R.k * CH / ctx.sampleRate; if (at < t + .004) { stat.late++; R.t0 = Math.ceil((t + .05) * ctx.sampleRate) / ctx.sampleRate - R.k * CH / ctx.sampleRate; at = R.t0 + R.k * CH / ctx.sampleRate; }
    const b = R.pool.pop() || ctx.createBuffer(2, CH, ctx.sampleRate); b.copyToChannel(m.ch[0], 0); b.copyToChannel(m.ch[1], 1); const s = ctx.createBufferSource(); s.buffer = b; s.connect(R.fade); const gen = R.gen; s.onended = () => { s.disconnect(); if (R.pool.length < 8 && b.sampleRate === ctx.sampleRate) R.pool.push(b); if (gen === R.gen && R.cur >= 0) W.postMessage({ t: 'more', gen, n: CH }); }; s.start(at); R.k++;
  }
  function radioSet(i, soft) {
    if (!built) { R.want = i; return; } now = ctx.currentTime; i = i < 0 ? -1 : i % STATIONS.length; if (i === R.cur) return; const was = R.cur; R.gen++; R.cur = i; if (R.fade) { const f = R.fade; f.gain.cancelScheduledValues(now); f.gain.setTargetAtTime(0, now, soft ? .45 : .03); setTimeout(() => f.disconnect(), soft ? 3000 : 400); R.fade = null; } if (was < 0 !== i < 0) { reserved += i < 0 ? -1 : 1; squeeze(); } R.song = ''; if (i < 0) { W.postMessage({ t: 'free' }); return; }
    const st = bufs.get('tunestatic'); let gap = .12; if (st && !soft) { const n = ctx.createBufferSource(), q = st[(rnd() * st.length) | 0]; n.buffer = q.b; n.connect(g.rin); n.start(now + .02); gap = .62; } R.fade = G(0, g.rin); R.fade.gain.setValueAtTime(0, now); R.fade.gain.setTargetAtTime(1, now + gap, soft ? .5 : .07); R.k = 0; R.t0 = now + gap; R.at = now; if (!R.epoch) R.epoch = 37 + rnd() * 700; W.postMessage({ t: 'radio', i, sec: (R.epoch + now + i * 211) % 5000, gen: R.gen, n: CH, pre: AHEAD, sr: ctx.sampleRate }); // each station keeps broadcasting while nobody listens
  }
  const radio = { stations: STATIONS.map((s, i) => ({ i, id: s.id, name: s.name, bn: s.bn, freq: s.freq, about: s.about })), set: radioSet, next: () => radioSet(R.cur + 1 >= STATIONS.length ? 0 : R.cur + 1), off: (soft) => radioSet(-1, soft), duck: (on) => { R.ducked = !!on; }, small: (on) => { R.small = !!on; R.ducked = false; }, get current() { return R.cur; }, get song() { return R.song; } };

  // ---- pursuit score ------------------------------------------------------------------------------------------------
  const T = { v: 0, s: 0, src: null, g: null, off: 0 }; function tenStep(dt) {
    T.s += (T.v - T.s) * Math.min(1, dt * (T.v > T.s ? 1.3 : .5)); const l = bufs.get('tension'); if (T.v > .02 && !T.src && l && l[2]) { T.g = [G(0, g.ten), G(0, g.ten), G(0, g.ten)]; T.src = T.g.map((q, i) => { const n = ctx.createBufferSource(); n.buffer = l[i].b; n.loop = true; n.connect(q); n.start(now + .05); return n; }); reserved += 3; } if (!T.src) return;
    if (T.v <= .02 && T.s < .02) { for (let i = 0; i < 3; i++) { T.g[i].gain.setTargetAtTime(0, now, .1); T.src[i].stop(now + .6); } T.src = null; reserved -= 3; return; } const car = R.cur >= 0 && !R.ducked, k = car ? .6 : 1, v = T.s; setT(T.g[0].gain, k * clamp(v / .3, 0, 1) * 1.1, .15); setT(T.g[1].gain, k * clamp((v - .25) / .4, 0, 1), .15); setT(T.g[2].gain, car ? 0 : clamp((v - .5) / .45, 0, 1), .15); // the harmony stays out while the radio plays in another key
  }

  // ---- speech: goes past the ducked bus. While it lasts everything else is turned down --------------------------------------------
  let talk = null; const VOX = .85 /* the user wants the talking low */, DUCK = low ? .42 : .46 /* speech turns the rest down a little, engine, fists and guns stay clear */, hush = () => { const v = !talk ? 1 : talk.radio ? .95 : 1 - (1 - DUCK) * Math.min(1, 2 * (talk.k ?? 1)); /* the street comes back when he is far away */ if (v !== lastHush) { setT(g.duck.gain, v, v < lastHush ? .045 : .3); lastHush = v; } }; let lastHush = 1;
  function voicePlace(h, hard) { if (!h.at) return; const o = h.at, dx = o.x - L.x, dz = o.z - L.z, d = Math.max(.01, dist(o.x, (o.y || 0) + 1.5, o.z)), k = Math.min(1, Math.pow(6 / d, 1.35)) * clamp((36 - d) / 16, 0, 1) /* the ear is the camera, 5 m behind him: full beside him, half at 10 m, a fifth at 20, gone at 36 */, v = VOX * k, pan = (dx * L.rx + dz * L.rz) / d * Math.min(1, d / 2.5) * .8; if (!(v + pan < 9)) return; const q = Math.round(k * 6) / 6; if (q !== h.k) { h.k = q; if (!hard && talk === h) hush(); } if (hard) { h.v.gain.value = v; h.p.pan.value = pan; } else { setT(h.v.gain, v, .05); setT(h.p.pan, pan, .05); } }
  function voice(b, at, radio) {
    if (!built || ctx.state !== 'running' && !given) return null; now = ctx.currentTime; const s = ctx.createBufferSource(), v = G(radio ? .6 : VOX), h = { s, v, p: null, at: radio ? null : at, radio: !!radio, until: 0 }; s.buffer = b; s.connect(v); if (h.at) { h.p = ctx.createStereoPanner(); v.connect(h.p); h.p.connect(g.vox); voicePlace(h, true); } else v.connect(radio ? g.rduck : g.vox); if (radio) setT(g.rin.gain, .22, .12);
    s.onended = () => { v.disconnect(); h.p?.disconnect(); if (radio) { now = ctx.currentTime; setT(g.rin.gain, 1, .4); } if (talk === h) { talk = null; now = ctx.currentTime; hush(); } }; s.start(); talk = h; hush(); return h;
  }
  const voiceEnd = (h) => { now = ctx.currentTime; setT(h.v.gain, 0, .04); try { h.s.stop(now + .2); } catch { /* over */ } };

  // ---- when the device or the browser drops the context ------------------------------------------------------------------
  // Asleep: wake it. Broken, closed or stuck: close it, open a new one and build the graph again. The sounds (bufs), the engines, the volumes and the station stay.
  // One context at a time, one try in 5 s, longer pauses when it does not help. A new one that the browser keeps asleep waits for the next touch (unlock).
  let dead = false, failed = false, ran = false, tries = 0, triedAt = -1e9, still = 0, okFor = 0, seenAt = 0, wokeAt = 0, lastCt = -1; const nop = () => { }, wake = () => ctx.resume().catch(nop), sleep = () => ctx.suspend().catch(nop);
  function open(again) { const C = window.AudioContext || window.webkitAudioContext; if (!C) return null; let c; try { c = new C({ latencyHint: low || again ? 'balanced' : 'interactive' }); } catch { return null; } c.onerror = () => { if (c === ctx) dead = true; }; return c; }
  function revive(gap) {
    const t = performance.now(); if (t - triedAt < gap) return; triedAt = t; tries++; const old = ctx, was = R.cur, end = old.currentTime || 0; old.onerror = null; if (old.state !== 'closed') old.close().catch(nop); const c = open(true); if (!c) return; ctx = c; dead = failed = ran = built = false; still = okFor = 0; lastCt = -1; stat.revived++;
    strips.length = waiting.length = R.pool.length = 0; used = reserved = 0; cueEnd = tailT = farT = lastDuck = lastCab = lastEcho = -1; lastHush = 1; talk = null; for (const k in lastT) lastT[k] = -1; for (const e of engines) { e.strip = null; e.s.fill(null); e.g.fill(null); e.q.fill(0); e.zero.fill(0); } held.forEach((h) => { h.strip = null; h.seen = 0; }); trains.forEach((q) => { q.t = undefined; }); for (const b of beds) { b.src = b.g = null; b.lv = 0; } T.src = T.g = null;
    R.gen++; R.cur = -1; R.fade = null; if (R.epoch) R.epoch += end; build(); mix(); if (was >= 0) radioSet(was); wake();
  }
  /** Every frame while the game runs: is the sound alive? Clock time that was really seen: a long frame, a menu or a hidden tab does not count as silence. */
  function watch() {
    const t = performance.now(), d = Math.min(200, t - seenAt); seenAt = t; if (paused || hidden) { still = 0; return; } const st = ctx.state, ct = ctx.currentTime, gap = 5000 * 2 ** clamp(tries - 1, 0, 4); if (dead || st === 'closed') return revive(gap);
    if (st === 'running' && ct !== lastCt) { lastCt = ct; still = 0; ran = true; failed = false; if ((okFor += d) > 30000) tries = 0; return; } okFor = 0; if ((still += d) < 1500) return;
    if (st !== 'running' && t - wokeAt > 3000) { wokeAt = t; wake(); } if (still > 5000) { failed = true; if (ran) revive(gap); }
  }

  // ---- public ----------------------------------------------------------------------------------------------------------
  let stepDt = .033; const stepHeld = (h) => heldStep(h, stepDt); let acc = 0, hidden = false, paused = false, primed = false, lastSm = false, lastDuck = -1, lastCab = -1, lastEcho = -1; const mix = () => { if (!built) return; now = ctx.currentTime; setT(g.out.gain, vol.master, .03); setT(g.sfx.gain, vol.sfx, .03); setT(g.rvol.gain, vol.radio * RADIO, .03); };
  const A = {
    ready, names: Object.keys(SFX).filter((k) => !SFX[k].hidden), kinds: [...KINDS, ...JETKINDS], radio, get progress() { return Math.min(1, got / total); }, get ctx() { return ctx; },
    async unlock() { if (!ctx) { if (!(ctx = open())) return false; document.addEventListener('visibilitychange', () => { hidden = document.hidden; if (hidden) sleep(); else if (!paused) wake(); }); } else if (primed && !given && !paused && !hidden && (dead || failed || ctx.state === 'closed')) revive(5000); /* a touch: now the browser allows a new start */ build(); if (!given && ctx.state !== 'running' && !(primed && (paused || hidden))) { await Promise.race([wake(), new Promise((r) => setTimeout(r, 1500))]); if (ctx.state === 'running') { primed = true; failed = false; if (paused || hidden) sleep(); } else if (primed && !paused && !hidden) failed = true; } mix(); if (R.want !== undefined) { const w = R.want; R.want = undefined; radioSet(w); } return ctx.state === 'running'; },
    setListener(x, y, z, yaw) { if (!(Math.abs(x + y + z + yaw) < 1e9)) return; L.x = x; L.y = y; L.z = z; const s = Math.sin(yaw), c = Math.cos(yaw); L.fx = -s; L.fz = -c; L.rx = c; L.rz = -s; },
    setVolumes(v) { if (v.master !== undefined) vol.master = clamp(v.master, 0, 1); if (v.sfx !== undefined) vol.sfx = clamp(v.sfx, 0, 1); if (v.radio !== undefined) vol.radio = clamp(v.radio, 0, 1); mix(); },
    engine(kind) { const e = new Engine(kind); engines.push(e); return e; }, horn(kind, x, y, z, sec, sd, v) { horn(kind, x, y, z, sec, sd ?? -1, v ?? 1); }, play,
    siren(id, on, x, y, z) { if (!built) return; now = ctx.currentTime; const k = keyOf(kSiren, id, 'siren'); if (!on) { const h = held.get(k); if (h) { h.amt = 0; h.stay = 1e9; h.on = false; } return; } let q = held.get(k); const m = (now + (q?.phase || 0)) % 11; q = loopSet(k, m < 7.2 ? 'wail' : 'yelp', Math.max(.02, q?.amt || 0), x, y, z, 1, 1e9); if (!q.siren) { q.siren = true; q.phase = rnd() * 11; q.rate0 = .97 + rnd() * .06; } q.rate = q.rate0; q.on = true; },
    scrape(id, amount, x, y, z) { if (!built) return; now = ctx.currentTime; const k = keyOf(kScr, id, 'scr'); if (amount > .02 || held.has(k)) loopSet(k, 'metrobrake', amount > .02 ? clamp(amount, 0, 1) : 0, x, y, z, .5 + .25 * clamp(amount, 0, 1), .3); },
    /** amount 0..1, pitch: heavy vehicles lower, dry: 0 on earth and in the rain (scrubs, does not scream). */
    skid(id, amount, x, y, z, pitch = 1, dry = 1) { if (!built) return; now = ctx.currentTime; const a = clamp(amount, 0, 1), k = keyOf(kSkid, id, 'skid'), u = keyOf(kScrub, id, 'scrub'), hi = clamp((a - .16) / .6, 0, 1) ** .8 * dry, lo = a > .02 ? a ** .6 * (1 - .45 * hi) : 0; if (hi > .02 || held.has(k)) loopSet(k, 'skid', hi, x, y, z, (.84 + .3 * a) * pitch, .3); if (lo > .02 || held.has(u)) loopSet(u, 'scrub', lo, x, y, z, (.8 + .4 * a) * pitch, .3); },
    voice, voiceEnd, voiceMove() { /* update() does it */ }, get talking() { return !!talk; }, get paused() { return paused; },
    /** The pilot sits in the cockpit view: engines of aircraft are duller and softer. */ cockpit: false,
    loop(id, key, amount, x, y, z, rate = 1) { if (!built) return; now = ctx.currentTime; if (id === 'burner') { /* base.js: .35 + .6 x flame. The fire is a layer of the jet he sits in, not a loop of its own */ burnV = clamp((amount - .35) / .6, 0, 1); burnT = now; return; } loopSet(id, key, clamp(amount, 0, 1), x, y, z, rate, .8); },
    metro, metroEnd(id) { trains.delete(id); },
    ambience(o) { alive = true; for (const k in amb) if (o[k] !== undefined) amb[k] = clamp(o[k], 0, 1); },
    tension(v) { T.v = clamp(v, 0, 1); if (T.v > 0 && !bufs.has('tension')) W.postMessage({ t: 'want', key: 'tension' }); },
    pause(on) { paused = !!on; if (!ctx || given) return; if (paused) sleep(); else if (!hidden) wake(); },
    update(dt) {
      if (primed && !given) watch();
      if (!built || (ctx.state !== 'running' && !given)) return; acc += dt; if (acc < .03) return; dt = stepDt = Math.min(.25, acc); acc = 0; tick += dt; now = ctx.currentTime;
      for (let i = 0; i < STRIPS; i++) { const s = strips[i]; if (s.busy && s.end <= now) { s.src = null; used -= s.cost; s.cost = 0; s.busy = false; } } engUpdate(dt); sirens(); held.forEach(stepHeld); if (talk) voicePlace(talk, false); ambStep(dt); tenStep(dt);
      for (let i = 0; i < STRIPS; i++) { const s = strips[i]; if (s.busy && !s.own) { place(s, false, dt); if (s.src && s.pos && Math.abs(s.dop - 1) > .004) setT(s.src.playbackRate, s.rate * s.dop, .05); } }
      squeeze(); const cue = now < cueEnd ? .32 : 1, sm = R.small && !R.ducked, d = (R.ducked ? .17 : sm ? .85 : 1) * cue * (talk && !talk.radio ? .3 : 1); if (d !== lastDuck || sm !== lastSm) { lastDuck = d; lastSm = sm; setT(g.rduck.gain, d, .12); const F = g.rlp, ty = sm ? 'bandpass' : 'lowpass'; if (F.type !== ty) { F.type = ty; F.Q.value = sm ? .3 : -3; F.channelCount = sm ? 1 : 2; F.channelCountMode = sm ? 'explicit' : 'max'; } /* one speaker: no width, no bass, nothing sharp */ setT(F.frequency, R.ducked ? 950 : sm ? 1250 : 16000, .1); } const cb = cabin; if (cb !== lastCab) { lastCab = cb; setT(g.world.frequency, cb ? 2100 : 19000, .08); setT(g.bed.gain, cb ? .24 : .45, .1); } if (Math.abs(amb.echo - lastEcho) > .02) { lastEcho = amb.echo; setT(g.echo.gain, .5 + 1.3 * amb.echo, .2); }
    },
    info() { let v = 0; for (const s of strips) if (s.busy) v++; return { state: ctx ? ctx.state : 'locked', voices: v, sources: used + reserved, max: MAX, engines: engines.length, engineVoices: engines.filter((e) => e.strip).length, held: held.size, progress: A.progress, station: R.cur, song: R.song, ...stat }; },
    _g: () => g, _bufs: bufs, _strips: strips, _radio: R,
  };
  spawn(); return A;
}
