// Vehicle models: unpacks assets/models/vehicles.dhk (written by tools/vehicles/build.py) into ready geometries.
// Body, wheels, steering and cranks are merged into one geometry per type and LOD; aM.y says which moving part a vertex belongs to
// and the vertex shader in fleet.js moves it, so a whole vehicle is one instanced draw (plus one for see-through glass up close).
import * as THREE from 'three';
import { parseDhk } from '../core/dhk.js';
import { pictures, later, pause } from '../render/first.js';
import bytes from '../../assets/models/vehicles.dhk';
import atlasBytes from '../../assets/models/vehicles_atlas.webp';
import dirtBytes from '../../assets/models/vehicles_dirt.webp';
import livBytes from '../../assets/models/vehicles_livery.webp';

const image = async (b) => createImageBitmap(new Blob([await b], { type: 'image/webp' }), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
const swap = (t, o) => { if (!t) return o; t.dispose(); t.source = o.source; t.onUpdate = o.onUpdate; t.needsUpdate = true; return t; }; /* the real picture into a texture that has shown the small one */
async function tex(b, srgb, wrap, aniso, old) {
  const i = await image(b), t = new THREE.Texture(i); t.onUpdate = () => i.close(); /* on the graphics card now */ t.flipY = false; t.premultiplyAlpha = false; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.wrapS = t.wrapT = wrap; t.anisotropy = aniso;
  t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return swap(old, t);
}
/** Bus paint schemes: four grey planes (distance fields, see tools/vehicles/livery.py) become one RGBA sheet, half size on phones. */
async function planes(b, low, aniso, old) {
  const i = await image(b), n = low ? 1024 : 2048, h = n / 2, O = new Uint8Array(h * h * 4), m = old ? 64 : h /* while the game runs: a strip per frame */, get = (y) => { const c = typeof OffscreenCanvas !== 'undefined' ? new OffscreenCanvas(n, m) : Object.assign(document.createElement('canvas'), { width: n, height: m }), x = c.getContext('2d', { willReadFrequently: true }); x.imageSmoothingQuality = 'high'; x.drawImage(i, 0, -y, n, n); return x.getImageData(0, 0, n, m).data; };
  for (let y = 0; y < h; y += m) { const S = [get(y), get(y + h)]; for (let v = 0, o = y * h * 4; v < m; v++) for (let u = 0; u < h; u++, o += 4) for (let k = 0; k < 4; k++) O[o + k] = S[k >> 1][(v * n + u + (k & 1) * h) * 4]; if (old) await pause(); } i.close?.();
  const t = new THREE.DataTexture(O, h, h); t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = aniso; t.needsUpdate = true; t.onUpdate = () => { t.image.data = null; }; return swap(old, t);
}
const LEFT = { 10: 13, 14: 15 }; /* doors: 10 front right, 13 front left, 14 rear right, 15 rear left; the file has the right ones only */
/** One geometry from the chunks with g === glass. Half chunks are mirrored, wheel chunks copied to every wheel that uses them. */
function assemble(D, type, chunks, glass) {
  const A = D.A, jobs = []; let nv = 0, ni = 0;
  for (const c of chunks) {
    if (!!c.g !== glass) continue;
    if (c.k === 'full') jobs.push([c, 1, 0, 0, 0, 0]);
    else if (c.k === 'half') jobs.push([c, 1, 0, 0, 0, 0], [c, -1, 0, 0, 0, 0]);
    else type.wheels.forEach((w, i) => { if (w.geo === c.k.slice(2)) jobs.push([c, w.x < 0 ? -1 : 1, w.x, w.y, w.z, i + 1]); });
  }
  for (const j of jobs) { nv += j[0].nv; ni += j[0].ni; }
  if (!nv) return null;
  const P = new Float32Array(nv * 3), N = new Int8Array(nv * 4), C = new Uint8Array(nv * 4), M = new Uint8Array(nv * 4), T = new Uint16Array(nv * 2), I = nv > 65535 ? new Uint32Array(ni) : new Uint16Array(ni); let v = 0, q = 0;
  for (const [c, s, ox, oy, oz, part] of jobs) {
    const e = [0, 1, 2].map(a => (c.hi[a] - c.lo[a]) / 65535);
    for (let i = 0; i < c.nv; i++) {
      const a = c.v0 + i, b = v + i;
      P[b * 3] = s * (c.lo[0] + A.p[a * 3] * e[0]) + ox; P[b * 3 + 1] = c.lo[1] + A.p[a * 3 + 1] * e[1] + oy; P[b * 3 + 2] = c.lo[2] + A.p[a * 3 + 2] * e[2] + oz;
      N[b * 4] = s * A.n[a * 3]; N[b * 4 + 1] = A.n[a * 3 + 1]; N[b * 4 + 2] = A.n[a * 3 + 2]; const q3 = A.c[a * 2] * 3, mv = A.m[a * 2]; for (let k = 0; k < 3; k++) C[b * 4 + k] = D.pal[q3 + k]; C[b * 4 + 3] = A.c[a * 2 + 1];
      M[b * 4] = mv & 15; M[b * 4 + 1] = part || (s < 0 && LEFT[A.m[a * 2 + 1]] || A.m[a * 2 + 1]); M[b * 4 + 2] = mv >> 4; if (i < c.nt) { T[b * 2] = A.t[(c.t0 + i) * 2]; T[b * 2 + 1] = A.t[(c.t0 + i) * 2 + 1]; } else { T[b * 2] = D.none[0] * 65535; T[b * 2 + 1] = D.none[1] * 65535; }
    }
    for (let i = 0; i < c.ni; i += 3) { const x = A.i[c.i0 + i], y = A.i[c.i0 + i + 1], z = A.i[c.i0 + i + 2]; I[q++] = v + x; I[q++] = v + (s < 0 ? z : y); I[q++] = v + (s < 0 ? y : z); }
    v += c.nv;
  }
  const G = { position: new THREE.BufferAttribute(P, 3), normal: new THREE.BufferAttribute(N, 4, true), uv: new THREE.BufferAttribute(T, 2, true), aC: new THREE.BufferAttribute(C, 4, true), aM: new THREE.BufferAttribute(M, 4, false) };
  return { attributes: G, index: new THREE.BufferAttribute(I, 1), tris: ni / 3, verts: nv };
}
let cache = null;
export function loadVehicles({ aniso = 4, low = false } = {}) {
  return cache ??= (async () => {
    const D = parseDhk(await bytes), types = {}, I = [livBytes, atlasBytes, dirtBytes], p = await pictures(['vehicles_livery', 'vehicles_atlas', 'vehicles_dirt'], I), make = [(b, t) => planes(b, low, aniso, t), (b, t) => tex(b, true, THREE.ClampToEdgeWrapping, aniso, t), (b, t) => tex(b, false, THREE.RepeatWrapping, 2, t)], T = await Promise.all(make.map((f, i) => f(p.b[i]).then((t) => { if (p.small) later([I[i]], ([u]) => f(u, t)); return t; })));
    for (const k in D.types) { const t = D.types[k]; types[k] = { ...t, lods: t.lods.map(ch => ({ body: assemble(D, t, ch, false), glass: assemble(D, t, ch, true) })) }; }
    return { types, livery: T[0], atlas: T[1], dirt: T[2] };
  })();
}
