// People: the player character (Hero) and the crowd. See docs/DESIGN.md, "People".
//   const people = await createPeople({ scene, Q });  people.hero, people.crowd, people.clips (timing and ground speed of every clip), people.models (crowd names)
import * as THREE from 'three';
import { parseDhk } from '../core/dhk.js';
import { worldMat, depthMat } from '../render/shade.js';
import { cast, CAST } from '../render/shadows.js'; import { pictures, later, pause } from '../render/first.js';
import { NB, NP, F, AR, AL, LR, LL, RB, LB, BI, BONES, Rig, bakeClips, sample, gait, strideTime, STYLE, SEATS, HD, PALM, RADIAL, ANKLE, basePose, M3 } from './anim.js';
import { Crowd, FRAG_PARS, SURF, PAT } from './crowd.js';

const clamp = (x, a, b) => x < a ? a : x > b ? b : x, sm = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }, wrap = (a) => a - 360 * Math.round(a / 360), D = Math.PI / 180;

// ------------------------------------------------------------------ loading
/** One model at one level of detail from its parts [first vertex, vertices, first index, indices, 1 = mirrored too]. */
function geometry(H, parts) {
  const A = H.A, L = parts.flatMap(p => p[4] ? [[...p, 0], [...p, 1]] : [[...p, 0]]), n = L.reduce((a, p) => a + p[1], 0), ni = L.reduce((a, p) => a + p[3], 0), e = [0, 1, 2].map(i => (H.hi[i] - H.lo[i]) / 65535), R = RB, Q = LB, P = new Float32Array(n * 3), N = new Int8Array(n * 4), T = new Uint16Array(n * 2), M = new Uint8Array(n * 4), J = new Uint8Array(n * 4), W = new Uint8Array(n * 4), F = new Uint16Array(n), I = new Uint16Array(ni); let o = 0, q = 0;
  for (const [v0, k, i0, m, , mir] of L) {
    N.set(A.nrm.subarray(v0 * 4, (v0 + k) * 4), o * 4); T.set(A.uv.subarray(v0 * 2, (v0 + k) * 2), o * 2); M.set(A.mat.subarray(v0 * 4, (v0 + k) * 4), o * 4); J.set(A.joints.subarray(v0 * 4, (v0 + k) * 4), o * 4); W.set(A.weights.subarray(v0 * 4, (v0 + k) * 4), o * 4); F.set(A.face.subarray(v0, v0 + k), o); for (let i = 0; i < k * 3; i++) P[o * 3 + i] = H.lo[i % 3] + A.pos[v0 * 3 + i] * e[i % 3];
    if (mir) { for (let i = 0; i < k; i++) { P[(o + i) * 3] *= -1; N[(o + i) * 4] *= -1; } for (let i = o * 4; i < (o + k) * 4; i++) J[i] = J[i] < R ? J[i] : J[i] < Q ? J[i] + Q - R : J[i] - Q + R; } for (let i = 0; i < m; i += 3) { I[q + i] = A.idx[i0 + i] + o; I[q + i + 1] = A.idx[i0 + i + (mir ? 2 : 1)] + o; I[q + i + 2] = A.idx[i0 + i + (mir ? 1 : 2)] + o; } o += k; q += m;
  }
  const g = new THREE.BufferGeometry(), at = (name, arr, s, norm) => g.setAttribute(name, new THREE.BufferAttribute(arr, s, norm)); at('position', P, 3); at('normal', N, 4, true); at('uv', T, 2, true); at('aM', M, 4, false); at('aJ', J, 4, false); at('aW', W, 4, true); at('aF', F, 1, false); g.setIndex(new THREE.BufferAttribute(I, 1)); g.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, .9, 0), 2); return g;
}
/** Face table: offsets of head vertices and normals, one row per face, two texels per vertex. */
function faceTexture(H) {
  const { cols, rows } = H.faces, k = Math.ceil(cols / 1024), D = new Uint8Array(2048 * k * rows * 4).fill(128), F = H.A.faces; for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) { const o = (r * k + (c >> 10)) * 8192 + (c & 1023) * 8, i = (r * cols + c) * 6; for (let a = 0; a < 3; a++) { D[o + a] = F[i + a] + 128; D[o + 4 + a] = F[i + 3 + a] + 128; } }
  const t = new THREE.DataTexture(D, 2048, k * rows); t.minFilter = t.magFilter = THREE.NearestFilter; t.generateMipmaps = false; t.needsUpdate = true; return [t, new THREE.Vector2(k, H.faces.k / 127)];
}
const bitmap = (bytes) => createImageBitmap(new Blob([bytes], { type: 'image/webp' }), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
function setup(t, aniso) { t.flipY = false; t.premultiplyAlpha = false; t.colorSpace = THREE.NoColorSpace; t.anisotropy = aniso; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t; }
const swap = (t, o) => { if (!t) return o; t.dispose(); t.source = o.source; t.onUpdate = o.onUpdate; t.needsUpdate = true; return t; }; /* the real picture into a texture that has shown the small one */
const texture = async (bytes, aniso, old) => { const b = await bitmap(bytes), t = setup(new THREE.Texture(b), aniso); t.onUpdate = () => b.close(); /* on the graphics card now: the unpacked picture need not stay in memory */ return swap(old, t); };
/** Normal sheet: grey planes side by side (slope u, slope v; below at half size occlusion, second colour) become one RGBA texture. */
async function planes(bytes, aniso, old) {
  const b = await bitmap(bytes), W = b.width / 2, H = b.height / 1.5, O = new Uint8Array(W * H * 4), w2 = W * 2, h = W / 2, n = old ? 128 : H /* while the game runs: a strip per frame */, get = (y, k) => { const c = typeof OffscreenCanvas !== 'undefined' ? new OffscreenCanvas(w2, k) : Object.assign(document.createElement('canvas'), { width: w2, height: k }), x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(b, 0, -y); return x.getImageData(0, 0, w2, k).data; };
  for (let y = 0, o = 0; y < H; y += n) { const S = get(y, n), D = get(H + (y >> 1), n >> 1); for (let v = 0; v < n && y + v < H; v++) { const r = v * w2, r2 = (v >> 1) * w2; for (let u = 0; u < W; u++, o += 4) { O[o] = S[(r + u) * 4]; O[o + 1] = S[(r + W + u) * 4]; O[o + 2] = D[(r2 + (u >> 1)) * 4]; O[o + 3] = D[(r2 + h + (u >> 1)) * 4]; } } if (old) await pause(); }
  b.close(); const t = setup(new THREE.DataTexture(O, W, H), aniso); t.onUpdate = () => { t.image.data = null; }; return swap(old, t); /* 18 MB nobody reads again once they are on the graphics card */
}

// ------------------------------------------------------------------ what people wear (sRGB)
const rnd = (s) => { let a = (s * 2654435761 >>> 0) ^ 0x9e3779b9; return () => { a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; };
const SKIN = [0x8f6850, 0x7d5844, 0x9c7459, 0x6c4a39, 0xa67d62, 0x86604a, 0x946c53, 0x5f4133, 0x8a644d, 0x755140, 0xad856a], BLACK = [0x15110f, 0x1b1512, 0x100d0c], GREY = [0x8e8a86, 0xb4b0ab, 0x6a6561], SHIRT = [0xb9c4cf, 0x6f8fae, 0xd9d6cc, 0x8c9a86, 0x3f5c7a, 0xa8705a, 0x7d3b3b, 0xc7b48c, 0x55606b, 0x9db0a0, 0xe4e0d6, 0x2f4a43], TEE = [0x24282d, 0xa9322c, 0x2c4c7c, 0xd6d3ca, 0x2f6a4a, 0xc58a2e, 0x565b60, 0x7a2f4d, 0x1f5a66], TROUSER = [0x23262b, 0x3a3f46, 0x4b4238, 0x2c3440, 0x6a604f, 0x1c1d20], JEANS = [0x33475f, 0x27364a, 0x4a617c, 0x1f2733], WHITE = [0xcfccc2, 0xc4c1b6, 0xd6d3ca];
const SARI = [0xa3262e, 0x1f6b57, 0xc7762a, 0x5b2a63, 0x2b4c86, 0xc04a6c, 0x7f8b32, 0x8e3f22], KAMEEZ = [0xb23a48, 0x2f7f86, 0xd49a3a, 0x7b4a8c, 0x3f6fa8, 0xd27a8e, 0x4e8a55, 0x86503a, 0xc9c0ae], LUNGI = [0x2d4d73, 0x6e2f35, 0x2f5a45, 0x6b6f78, 0x7a5a34], GAM = [0xb5272d, 0x2f6d4a, 0xc26a1e, 0x31528c];
const pick = (r, a) => a[Math.floor(r() * a.length)], RULES = {
  man_shirt: r => ({ top: pick(r, SHIRT), pTop: pick(r, [0, 0, PAT.check, PAT.stripe, PAT.pin]), alt: pick(r, [0xe6e2d8, 0x2b3440, 0x7a2f2f, 0x3a5a7a]), bot: pick(r, TROUSER) }), man_tee: r => ({ top: pick(r, TEE), bot: pick(r, JEANS), pBot: PAT.denim, alt: 0xe8e6e0, pTop: r() < .25 ? PAT.stripe : 0 }), man_panjabi: r => ({ top: pick(r, [...WHITE, 0xb9cbd6, 0xd8c9a4, 0x7f8f7c, 0x4d2b32]), bot: pick(r, WHITE), scarf: 0xf2f0ea, alt: 0xb59a5a }),
  puller: r => ({ top: pick(r, [0xd9d6cb, 0x9aa7ad, 0xc9b98f, 0x7b8c74]), bot: pick(r, LUNGI), pBot: PAT.check, scarf: pick(r, GAM), pScarf: PAT.gamcha, alt: pick(r, [0xd8d2c0, 0x1c2430]), shoe: 0x3a2c22, skin: pick(r, SKIN.slice(1, 4)) }), old_man: r => ({ hair: pick(r, GREY), top: pick(r, [...WHITE, 0xaeb7ba]), bot: pick(r, WHITE), scarf: pick(r, [0x7a5a3c, 0x6b6e70, 0x8a3b32]), alt: 0x9a8a60 }), labourer: r => ({ top: pick(r, [0x8c5a3a, 0x55665a, 0x6d6a62, 0x7d2f2b, 0x3e566e]), bot: pick(r, LUNGI), pBot: PAT.check, scarf: pick(r, GAM), pScarf: PAT.gamcha, alt: 0xcfc8b4, shoe: 0x2e2620, skin: pick(r, [0x6d4c3c, 0x7d5946, 0x745140]) }),
  office: r => ({ top: pick(r, [0xced2d6, 0xa9bccd, 0xc4bac2, 0xc6ccbd]), pTop: r() < .4 ? PAT.pin : 0, alt: 0x4a6a94, bot: pick(r, [0x1d2026, 0x2b303a, 0x3c3a36]), scarf: pick(r, [0x7a1f28, 0x1f3357, 0x2f4a3a]), shoe: 0x14110f }), woman_salwar: r => { const a = pick(r, KAMEEZ), b = pick(r, KAMEEZ); return { top: a, bot: r() < .5 ? b : 0xe2ddd0, scarf: r() < .6 ? b : 0xe6dfcf, pTop: r() < .6 ? PAT.print : 0, pScarf: r() < .3 ? PAT.dots : 0, alt: pick(r, [0xf0e2c0, 0xd8b04a, 0x7a2436, 0x1f3f56]), shoe: 0x5a3a28 }; }, woman_sari: r => ({ ...((c) => ({ top: c, bot: c }))(pick(r, SARI)), scarf: 0, pTop: PAT.dots, alt: pick(r, [0xd8b24c, 0xe8dcc0, 0xa3262e]), shoe: 0x5a3a28 }),
  woman_burqa: r => { const c = pick(r, [0x15161a, 0x1c1a20, 0x2a2024, 0x1b2430, 0x2e2a28]); return { top: c, bot: c, scarf: pick(r, [c, 0x15161a, 0x4a4040, 0x5a5f6a]), alt: 0x6a5a3a, shoe: 0x1c1816 }; }, woman_kurti: r => ({ top: pick(r, KAMEEZ), pTop: pick(r, [0, PAT.print]), alt: pick(r, [0xf0e2c0, 0x23303c]), bot: pick(r, JEANS), pBot: PAT.denim, scarf: pick(r, KAMEEZ), shoe: 0xb9a58a }), police: () => ({ top: 0x5f7f96, bot: 0x1d2a3f, scarf: 0x1a2436, alt: 0xc9ccd0, shoe: 0x0f0d0c, hair: 0x15110f }), traffic: () => ({ top: 0xcdd1d2, bot: 0x1d2a3f, scarf: 0xb6d420, alt: 0xf0f2f2, shoe: 0x0f0d0c, hair: 0x15110f }), tea_seller: r => ({ top: pick(r, [0xcfcabb, 0x8fa0a8, 0xa88a5c]), pTop: PAT.check, bot: pick(r, LUNGI), pBot: PAT.check, scarf: pick(r, GAM), pScarf: PAT.gamcha, alt: 0x51606b, shoe: 0x3a2c22 }) };
const TALL = { woman: [.90, .97], old_man: [.93, .98], man: [.95, 1.03] };
/** Colours, patterns and height of person `seed` of a model. */
export function dress(name, seed) { const r = rnd(seed + 11), l = { skin: pick(r, SKIN), hair: pick(r, BLACK), top: 0x888888, bot: 0x333333, scarf: 0x888888, shoe: pick(r, [0x1d1714, 0x3a281c, 0x2a2522, 0x4a3626]), alt: 0xdddddd, ...(RULES[name] ? RULES[name](r) : {}) }, t = name.startsWith('woman') ? TALL.woman : TALL[name] || TALL.man; l.scale = t[0] + (t[1] - t[0]) * r(); return l; }
/** Face, hair, beard, glasses, build of person `seed`: H is the header of people.dhk. */
function identity(H, name, seed, l) {
  const r = rnd(seed * 3 + 77), kind = H.head[name], [f0, n] = H.faces[kind], opt = H.opt[name] || [], has = (k) => opt.includes(k), bit = (k) => 1 << (H.parts[k] - 8), old = kind === 'old', fem = kind === 'fem', holy = name === 'man_panjabi'; let m = 0; const on = (k) => { if (has(k)) m |= bit(k); };
  l.face = f0 + Math.floor(r() * n); l.face2 = f0 + Math.floor(r() * n); l.faceMix = r() < .4 ? 0 : r() * .45; l.girth = l.girth ?? clamp((r() + r() + r() - 1.5) * .95, -1, 1);
  if (fem) { if (name === 'woman_burqa') m |= bit('hijab'); else if (has('hijab') && r() < .42) on('hijab'); else { on('bare'); const h = r(), sari = name === 'woman_sari'; on(h < (sari ? .55 : .3) ? 'bun' : h < (sari ? .8 : .58) ? 'braid' : 'long'); } if (r() < .10) on('glasses'); return Object.assign(l, { mask: m, stubble: 0 }); }
  const cap = has('cap') && r() < (old ? .55 : .5), h = r(); if (cap) on('cap'); on(old || cap || (h > .78 && has('crop')) ? 'crop' : h < .42 && has('quiff') ? 'quiff' : 'side'); const b = r(); if (b < (old ? .62 : holy ? .6 : .13)) on('beard'); else if (b < (old ? .8 : .42)) on('mous');
  if (r() < (old ? .4 : name === 'office' ? .3 : .12)) on('glasses'); l.stubble = old ? r() * .3 : r() * .95; if (!old && l.hair !== undefined && r() < .10) l.hair = 0x3a3532; if (old && r() < .14) l.hair = 0x7a3512; return Object.assign(l, { mask: m });
}
/** The hero's outfits, in the order setOutfit() takes them. */
export const OUTFITS = [
  { name: 'tee', mesh: 'hero_tee', skin: 0x8e6750, hair: 0x14100e, top: 0x8d2a26, bot: 0x2f425a, pBot: PAT.denim, scarf: 0xe8e6e0, shoe: 0xd8d5cc, alt: 0xe9e2d0 },
  { name: 'shirt', mesh: 'hero_shirt', skin: 0x8e6750, hair: 0x14100e, top: 0x3d5f78, pTop: PAT.check, bot: 0x35322d, scarf: 0xb5272d, pScarf: PAT.gamcha, shoe: 0x3a281c, alt: 0xe4dcc6 },
  { name: 'panjabi', mesh: 'hero_panjabi', skin: 0x8e6750, hair: 0x14100e, top: 0x24564c, bot: 0xe6e2d6, scarf: 0xc9a657, shoe: 0x4a3020, alt: 0xc9a657 },
  { name: 'hoodie', mesh: 'hero_hoodie', skin: 0x8e6750, hair: 0x14100e, top: 0x565b62, bot: 0x202329, scarf: 0xd9d6cc, shoe: 0xc9c9c6, alt: 0xb5342c }];

// ------------------------------------------------------------------ the player character
const UP = new Set([6, 7, 8, 9, 10, 11, 12, 13, 14]), _P = new Float32Array(NP), _Q = new Float32Array(NP), _m = new THREE.Matrix4(), _v = new THREE.Vector3(), _w = new THREE.Vector3(), _pt = [0, 0, 0], _FR = new Float64Array(9), _HR = new Float64Array(9), _d9 = new Float64Array(9);
const VERT_H = 'uniform vec4 uB[ NBV ]; in vec4 aM; in vec4 aJ; in vec4 aW;', SKIN_H = 'vec4 h0 = vec4( 0.0 ), h1 = h0, h2 = h0; for ( int i = 0; i < 4; i++ ) { int j = int( aJ[i] + 0.5 ) * 3; h0 += aW[i] * uB[j]; h1 += aW[i] * uB[j + 1]; h2 += aW[i] * uB[j + 2]; } vec4 hb = vec4( pos, 1.0 ); pos = vec3( dot( h0, hb ), dot( h1, hb ), dot( h2, hb ) ); nrm = vec3( dot( h0.xyz, nrm ), dot( h1.xyz, nrm ), dot( h2.xyz, nrm ) );';
const SOCK = { // bone, position and axes in the bind pose. Hand sockets: +y runs up a stick held in the fist, -z is the way the palm faces.
  handR: [BI.handR, 1, .072, .034], handL: [BI.handL, -1, .072, .034] };
const CALM = { ...STYLE, roll: .5, twist: .68 }; // the player is seen from behind all the time: quiet hips and shoulders
export class Hero {
  constructor(lib, Q) {
    this.lib = lib; this.low = Q.low; this.group = new THREE.Group(); this.group.name = 'hero'; this.rig = new Rig(); this.clips = bakeClips().byName; this.pal = new Float32Array(NB * 12); this.col = Array.from({ length: 8 }, () => new THREE.Color()); this.pat = new THREE.Vector4();
    const uniforms = { uB: { value: this.pal }, uC: { value: this.col }, uPat: { value: this.pat }, uTexA: { value: lib.heroA || lib.texA }, uTexN: { value: lib.heroN || lib.texN }, uMetre: { value: lib.heroMetre || lib.metre } }, defines = { NBV: NB * 3, HAIRCUT: 1 };
    this.mat = worldMat({ name: 'hero', uniforms, defines, side: THREE.DoubleSide, vertPars: VERT_H + 'uniform vec3 uC[8]; uniform vec4 uPat; out vec3 vCol; out vec3 vAlt; out vec4 vMat;', vert: SKIN_H + 'int sl = int( aM.x + 0.5 ); vCol = uC[ sl ]; vAlt = uC[6]; vMat = vec4( aM.xy, aM.z / 255.0, sl == 2 ? uPat.x : sl == 3 ? uPat.y : sl == 4 ? uPat.z : sl == 0 ? 0.35 : 0.0 );', fragPars: FRAG_PARS + 'uniform vec2 uMetre;', surf: SURF(Q.low) }); this.depth = depthMat({ name: 'hero', uniforms, defines, vertPars: VERT_H, vert: SKIN_H });
    this.mesh = new THREE.Mesh(lib.models[OUTFITS[0].mesh].lods[0], this.mat); this.mesh.frustumCulled = false; this.sh = new THREE.Mesh(this.mesh.geometry, this.mat); this.sh.frustumCulled = false; cast(this.sh, this.depth, 3).layers.set(CAST); this.group.add(this.mesh, this.sh); // the shadow comes from the simplest model this.outfit = -1;
    this.cur = basePose(); this.out = basePose(); this.off = new Float32Array(NP); this.offT = 1; this.offD = .2; this.lay = basePose(); this.phase = 0; this.v = 0; this.turn = 0; this.vv = 0; this.bank = 0; this.trn = 0; this.acc = 0; this.t = 0; this.act = null; this.up = null; this.upW = 0; this.stepY = 0; this.lastY = NaN; this.fy = [0, 0]; this.yawL = 0; this.pitL = 0; this.lookW = 0; this.lookP = new THREE.Vector3(); this.looking = false; this.hipW = new THREE.Vector3(); this.yawW = 0; this.rebase = false; this.steps = []; this.grip = null; this.seatPose = null;
    /** Height of the ground under a world point: (x, z, yNow) => y. Leave null for flat ground. */ this.ground = null; this.scale = 1; this.sockets = {}; this.update(0); this.setOutfit(0);
  }
  setOutfit(i) { i = ((i % OUTFITS.length) + OUTFITS.length) % OUTFITS.length; const o = OUTFITS[i], c = this.col; this.outfit = i; { const l = (this.lib.models[o.mesh] || this.lib.models[OUTFITS[0].mesh]).lods; this.mesh.geometry = (this.low && l[1]) || l[0]; this.sh.geometry = l[l.length - 1]; } [o.skin, o.hair, o.top, o.bot, o.scarf, o.shoe, o.alt, 0xffffff].forEach((h, k) => c[k].setHex(h)); this.pat.set(o.pTop || 0, o.pBot || 0, o.pScarf || 0, 0); return o; }
  /** Play a clip. layer 'full' (default) or 'upper' (arms and chest over whatever the legs do). One-shots hand back to locomotion by themselves unless hold is set; a clip that loops goes on for ever on the upper layer: give it sec. play(null) stops. */
  play(name, { fade = .18, speed = 1, layer = 'full', hold = false, from = 0, sec = 0 } = {}) {
    if (layer === 'upper') { if (!name) { if (this.up) this.up.stop = true; this.upF = fade; return null; } this.up = { c: this.clips[name], t: from, speed, hold, end: sec, stop: false, done: false }; this.upF = fade; return this.up; }
    this.offD = Math.max(.001, fade); this.rebase = true; this.act = name ? { c: this.clips[name], t: from * 1, speed, hold: hold || name === 'knock', done: false } : null; this.fresh = true; return this.act;
  }
  /** Walk, run, stand: call every step while on foot. speed in m/s along the way the group faces, turnRate in rad/s (left +). */
  locomotion(speed, turnRate = 0, dt = 0) { if (dt > 0) this.acc += (clamp((speed - this.v) / dt, -9, 9) - this.acc) * Math.min(1, dt * 6); this.v = speed; this.turn = turnRate; }
  /** Look at a world point, or null. */
  lookAt(p) { this.looking = !!p; if (p) this.lookP.copy(p); }
  /** Hands on the controls of the thing the hero sits on. All in the space of the group (seat clip origin = seat surface).
   *  { type: 'wheel', x, y, z, r, tilt(deg), turn(rad, left +) }  { type: 'bar', L: [x, y, z], R: [x, y, z] }  { type: 'at', L: [x, y, z, weight] or null, R } a wrist at a point, the rest from the clip; any other grip may have at: [x, y, z, weight, 0 right | 1 left] for one hand that is elsewhere.  null lets go. pedal: crank angle in rad for the 'pedal' clip, pegs/feet stay as baked. */
  hold(g) { this.grip = g; }
  get playing() { return this.act ? this.act.c.name : this.v > .1 ? 'locomotion' : 'idle'; }
  loco(o, dt) {
    const v = Math.max(0, this.v), tw = Math.min(1, Math.abs(this.turn) / 2.2) * (1 - sm(.2, .8, v)), w = Math.max(sm(.04, .55, v), tw * .8); this.t += dt; if (w > .001) { const n = this.phase + dt / strideTime(Math.max(v, .6 * tw)), a = Math.floor(n * 2); if (v > .3 && a !== Math.floor(this.phase * 2)) this.steps.push(a & 1); this.phase = n; } else this.phase = 0;
    if (w < 1) sample(o, this.clips.idle, this.t); if (w > 0) { gait(_Q, v, this.phase, CALM); if (w < 1) for (let i = 0; i < NP; i++) o[i] += (_Q[i] - o[i]) * w; else o.set(_Q); }
    const back = this.v < -.05; if (back) { gait(o, Math.min(2, -this.v), this.phase = this.phase - dt / strideTime(-this.v), CALM); }
  }
  update(dt = 0) {
    const g = this.group, P = _P, R = this.rig, k = Math.min(1, dt * 9); let a = this.act, onFoot = !a; this.steps.length = 0;
    if (a) { a.t += dt * a.speed; if (!a.c.loop && a.t >= a.c.dur) { a.t = a.c.dur; if (!a.done) { a.done = true; if (!a.hold) { this.act = a = null; onFoot = true; this.offD = .22; this.fresh = true; } } } } if (a) sample(P, a.c, a.t); else this.loco(P, dt);
    // hand over from whatever was showing: keep the difference and let it die away, in world space for the hips so that moving the group does not show
    if (this.fresh) { this.fresh = false; const O = this.off; for (let i = 0; i < NP; i++) O[i] = i < 3 ? this.cur[i] - P[i] : wrap(this.cur[i] - P[i]); if (this.rebase && this.was) { g.updateWorldMatrix(true, false); _v.copy(this.hipW); g.worldToLocal(_v); const dx = _v.x - this.cur[0], dy = _v.y - this.cur[1] - .94, dz = _v.z - this.cur[2] - .004; if (Math.hypot(dx, dy, dz) < 2.5) { O[0] += dx; O[1] += dy; O[2] += dz; O[4] = wrap(O[4] + (this.yawW - this.worldYaw()) / D); } } this.rebase = false; this.offT = 0; }
    if (this.offT < 1) { this.offT = Math.min(1, this.offT + dt / this.offD); const u = 1 - this.offT, w = u * u * (3 - 2 * u); for (let i = 0; i < NP; i++) P[i] += this.off[i] * w; } this.cur.set(P);
    // upper body layer
    const u = this.up; if (u) { u.t += dt * u.speed; if (!u.c.loop && u.t >= u.c.dur) { u.t = u.c.dur; u.done = true; if (!u.hold) u.stop = true; } if (u.end && u.t >= u.end) u.stop = true; this.upW = clamp(this.upW + dt / Math.max(.02, this.upF) * (u.stop ? -1 : 1), 0, 1); sample(_Q, u.c, u.t); const w = this.upW * this.upW * (3 - 2 * this.upW); for (let i = 6; i < 12; i++) P[i] += (_Q[i] + (i === 7 || i === 10 ? _Q[4] * .5 : 0) - P[i]) * w * (i < 9 ? .75 : 1); P[12] += (_Q[12] - P[12]) * w * .5; P[13] += (_Q[13] - P[13]) * w * .8; for (let i = 15; i < 37; i++) P[i] += (_Q[i] - P[i]) * w; if (u.stop && this.upW === 0) this.up = null; }
    // lean into turns and into speeding up
    this.trn += ((onFoot ? this.turn : 0) - this.trn) * Math.min(1, dt * 6); const want = onFoot ? clamp(this.v * this.trn * .2, -4.5, 4.5) : 0; this.bank += (want - this.bank) * Math.min(1, dt * 5); if (!onFoot || dt === 0) this.acc *= 1 - k; const pit = onFoot ? clamp(this.acc * .8, -5, 6) : 0; M3.rAxis(R.root, 0, 0, 0, 1, this.bank); M3.then(R.root, 0, 1, 0, 0, -pit); P[8] -= this.bank * .18; P[14] -= this.bank * .45; P[13] += clamp(this.trn * 6, -16, 16); P[12] += pit * -.6;
    // kerbs: the body follows a step smoothly, each foot stands on its own ground
    g.updateWorldMatrix(true, false); const e = g.matrixWorld.elements, gy = e[13]; if (onFoot && this.lastY === this.lastY && Math.abs(gy - this.lastY) < .45) this.stepY += this.lastY - gy; else this.stepY = 0; this.lastY = gy; this.stepY *= Math.exp(-dt * 11); R.rt[1] = this.stepY; R.set(P).fk(); if (onFoot) this.feet(P, e, gy, dt);
    this.head(P, e, k); this.hands(P); R.palette(this.pal); this.mat.uniformsNeedUpdate = true; this.out.set(P); const T = R.T; this.hipW.set(T[0], T[1], T[2]).applyMatrix4(g.matrixWorld); this.yawW = this.worldYaw() + P[4] * D * 0; this.was = true; for (const n in this.sockets) this.place(n);
  }
  worldYaw() { const e = this.group.matrixWorld.elements; return Math.atan2(e[8], e[10]); }
  feet(P, e, gy, dt) {
    const R = this.rig, q = this.fy, kd = 1 - Math.exp(-dt * 16); let any = false; for (let s = 0; s < 2; s++) { let y = 0; if (this.ground) { const t = ((s ? LB : RB) + 11) * 3, x = R.T[t], z = R.T[t + 2]; y = clamp(this.ground(e[0] * x + e[8] * z + e[12], e[2] * x + e[10] * z + e[14], gy) - gy, -.4, .4); } q[s] += (y - q[s]) * kd; if (Math.abs(q[s]) > .002 || Math.abs(this.stepY) > .002) any = true; } if (!any) return;
    const drop = Math.min(q[0], q[1], 0), ank = this._ank || (this._ank = [0, 0, 0, 0, 0, 0]); for (let s = 0; s < 2; s++) { const t = ((s ? LB : RB) + 10) * 3; for (let i = 0; i < 3; i++) ank[s * 3 + i] = R.T[t + i]; } R.rt[1] = this.stepY + drop; R.fk(0, 1); // hips go down with the lower foot, legs reach for their own ground
    for (let s = 0; s < 2; s++) { const f = (s ? LB : RB) + 10, o = s ? LL : LR; for (let i = 0; i < 9; i++) _FR[i] = R.R[f * 9 + i]; R.legTo(P, s, ank[s * 3], ank[s * 3 + 1] - this.stepY + q[s], ank[s * 3 + 2], _FR, P[o + 2]); R.leg(P, s); } R.fk();
  }
  head(P, e, k) {
    const R = this.rig, h = 4; let yw = 0, pt = 0; if (this.looking) { _m.copy(this.group.matrixWorld).invert(); _w.copy(this.lookP).applyMatrix4(_m); const dx = _w.x - R.T[12], dy = _w.y - R.T[13] - .09, dz = _w.z - R.T[14], c = 6; const bx = -R.R[c * 0 + 2 * 9 + 2], bz = -R.R[2 * 9 + 8]; let y = Math.atan2(-dx, -dz) - Math.atan2(-bx, -bz); y -= 2 * Math.PI * Math.round(y / (2 * Math.PI)); if (Math.abs(y) < 2.1) { yw = clamp(y / D, -72, 72); pt = clamp(Math.atan2(dy, Math.hypot(dx, dz)) / D, -38, 32); this.lookW += (1 - this.lookW) * k; } else this.lookW *= 1 - k; } else this.lookW *= 1 - k;
    this.yawL += (yw - this.yawL) * k; this.pitL += (pt - this.pitL) * k; const w = this.lookW; if (w < .01) return; P[13] += (this.yawL - P[13]) * w; P[12] += (-this.pitL - P[6] - P[9] - P[3] - P[12]) * w * .9; P[14] *= 1 - w * .6; R.trunk(P); R.fk(3, 5);
  }
  hands(P) {
    const a = this.grip, R = this.rig; if (!a) return; for (let s = 0; s < 2; s++) { const g = s ? -1 : 1, far = a.type === 'at' ? (s ? a.L : a.R) : a.at && a.at[4] === s ? a.at : null; if (far) { if (far[3] > .01) R.armTo(s, far[0], far[1], far[2], g * .6, -1, .35, null, far[3]); continue; } if (a.type === 'at') continue; let x, y, z, tx, ty, tz, nx, ny, nz; // t: along the bar towards the thumb, n: the way the palm faces
      if (a.type === 'gun') { const p = s ? a.L : a.R, c = Math.cos(a.a), n = Math.sin(a.a); x = p[0]; y = p[1]; z = p[2]; if (s && a.long) { tx = 0; ty = n; tz = -c; nx = .35; ny = c * .94; nz = n * .94; } else { tx = 0; ty = c; tz = n; nx = -g; ny = 0; nz = 0; } /* the grip stands in the fist, the palm lies against its side; under a long barrel the left hand is open upwards */ }
      else if (a.type === 'wheel') { const q = g * 1.05 - (a.turn || 0), t = (a.tilt || 25) * D, c = Math.cos(q), n = Math.sin(q); x = a.x + n * a.r; y = a.y + c * a.r * Math.cos(t); z = a.z - c * a.r * Math.sin(t); tx = -g * c; ty = g * n * Math.cos(t); tz = -g * n * Math.sin(t); nx = -n * .75; ny = -c * .75 * Math.cos(t) - .3 * Math.sin(t); nz = c * .75 * Math.sin(t) - .3; }
      else { const p = s ? a.L : a.R, o = s ? a.R : a.L; x = p[0]; y = p[1]; z = p[2]; tx = o[0] - x; ty = 0; tz = (o[2] - z) * .4; const l = Math.hypot(tx, tz) || 1; tx /= l; tz /= l; nx = 0; ny = -.72; nz = -.69; }
      const k = nx * tx + ny * ty + nz * tz; nx -= k * tx; ny -= k * ty; nz -= k * tz; const l = Math.hypot(nx, ny, nz) || 1; nx /= l; ny /= l; nz /= l; M3.basis(_HR, tx, ty, tz, nx, ny, nz); M3.basis(_d9, RADIAL[0] * g, RADIAL[1], RADIAL[2], PALM[0] * g, PALM[1], PALM[2]); M3.mulT(_HR, _HR, _d9);
      const m = _HR, h = [HD[0] * g, HD[1], HD[2]], d = .074, q = .030; const wx = x - (m[0] * h[0] + m[1] * h[1] + m[2] * h[2]) * d - nx * q, wy = y - (m[3] * h[0] + m[4] * h[1] + m[5] * h[2]) * d - ny * q, wz = z - (m[6] * h[0] + m[7] * h[1] + m[8] * h[2]) * d - nz * q; R.armTo(s, wx, wy, wz, g * (a.type === 'wheel' ? .45 : .8), -1, .35, m, s && a.wl !== undefined ? a.wl : a.w === undefined ? 1 : a.w); }
  }
  /** An Object3D that follows a bone: 'handR', 'handL', 'head', 'hips', 'chest', 'back'. Add props to it. In the hand +y is the direction of a held stick (thumb side up), -z is where the palm faces. */
  socket(name) { let o = this.sockets[name]; if (!o) { o = this.sockets[name] = new THREE.Object3D(); o.name = 'socket:' + name; o.matrixAutoUpdate = false; this.group.add(o); this.place(name); } return o; }
  place(name) {
    const R = this.rig, o = this.sockets[name], s = SOCK[name], r = R.R; if (s) { const [b, g, d, q] = s, x = [RADIAL[0] * g, RADIAL[1], RADIAL[2]], n = [PALM[0] * g, PALM[1], PALM[2]], j = BONES[b]; R.point(_pt, b, j[2] + HD[0] * g * d + n[0] * q, j[3] + HD[1] * d + n[1] * q, j[4] + HD[2] * d + n[2] * q); const k = b * 9, m = (u, i) => r[k + i * 3] * u[0] + r[k + i * 3 + 1] * u[1] + r[k + i * 3 + 2] * u[2]; const y0 = m(x, 0), y1 = m(x, 1), y2 = m(x, 2), z0 = -m(n, 0), z1 = -m(n, 1), z2 = -m(n, 2); o.matrix.set(y1 * z2 - y2 * z1, y0, z0, _pt[0], y2 * z0 - y0 * z2, y1, z1, _pt[1], y0 * z1 - y1 * z0, y2, z2, _pt[2], 0, 0, 0, 1); }
    else { const b = name === 'back' ? 2 : BI[name], k = b * 9, j = BONES[b], y = name === 'head' ? .20 : name === 'back' ? .08 : 0, z = name === 'back' ? .13 : 0; R.point(_pt, b, j[2], j[3] + y, j[4] + z); o.matrix.set(r[k], r[k + 1], r[k + 2], _pt[0], r[k + 3], r[k + 4], r[k + 5], _pt[1], r[k + 6], r[k + 7], r[k + 8], _pt[2], 0, 0, 0, 1); } o.matrixWorldNeedsUpdate = true;
  }
}

// ------------------------------------------------------------------ everything together
export async function makePeople({ scene, Q, bytes, images, real, max }) {
  const H = parseDhk(bytes), aniso = Q.aniso || 4, [texA, texN, heroA, heroN] = await Promise.all(images.map((b, i) => (i & 1 ? planes : texture)(b, aniso).then((t) => { if (real) later([real[i]], ([u]) => (i & 1 ? planes : texture)(u, aniso, t)); return t; }))), lib = { models: {}, texA, texN, heroA, heroN, metre: new THREE.Vector2(...(H.metre || [4, 4])), ...((q) => ({ face: q[0], faceS: q[1] }))(faceTexture(H)), heroMetre: new THREE.Vector2(...(H.heroMetre || H.metre || [4, 4])) };
  for (const k in H.models) lib.models[k] = { crowd: !k.startsWith('hero'), lods: H.models[k].lods.map(l => geometry(H, l)), tris: H.models[k].lods.map(l => l.reduce((a, p) => a + p[3] / 3 * (1 + p[4]), 0)) };
  const hero = new Hero(lib, Q); scene.add(hero.group); const crowd = new Crowd({ scene, Q, lib, dress: (n, s) => identity(H, n, s, dress(n, s)), max }); const c = bakeClips(), clips = {}; for (const q of c.list) clips[q.name] = { dur: q.dur, loop: q.loop, speed: q.speed, ev: q.ev, end: q.end, seat: q.seat };
  return { hero, crowd, lib, clips, models: Object.keys(lib.models).filter(k => lib.models[k].crowd), seats: SEATS, outfits: OUTFITS.map(o => o.name) };
}
import bytes from '../../assets/models/people.dhk';
import imgA from '../../assets/textures/people_a.webp';
import imgN from '../../assets/textures/people_n.webp';
import imgHA from '../../assets/textures/people_hero_a.webp';
import imgHN from '../../assets/textures/people_hero_n.webp';
/** createPeople({ scene, Q, max }) -> { hero, crowd, clips, models, seats, outfits, lib } */
export const createPeople = async (o) => { const u = await bytes, I = [imgA, imgN, imgHA, imgHN], p = await pictures(['people_a', 'people_n', 'people_hero_a', 'people_hero_n'], I); return makePeople({ bytes: u, images: p.b, real: p.small && I, ...o }); }; // in the web build these may still be arriving: small copies first
