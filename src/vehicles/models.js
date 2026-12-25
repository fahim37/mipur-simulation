// Vehicle models: unpacks assets/models/vehicles.dhk (written by tools/vehicles/build.py) into ready geometries.
// Body, wheels, steering and cranks are merged into one geometry per type and LOD; aM.y says which moving part a vertex belongs to
// and the vertex shader in fleet.js moves it, so a whole vehicle is one instanced draw (plus one for see-through glass up close).
import * as THREE from 'three';
import { parseDhk } from '../core/dhk.js';
import bytes from '../../assets/models/vehicles.dhk';
import atlasBytes from '../../assets/models/vehicles_atlas.webp';
import dirtBytes from '../../assets/models/vehicles_dirt.webp';
import livBytes from '../../assets/models/vehicles_livery.webp';

const image = async (b) => createImageBitmap(new Blob([await b], { type: 'image/webp' }), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
async function tex(b, srgb, wrap, aniso) {
  const i = await image(b), t = new THREE.Texture(i); t.onUpdate = () => i.close(); /* on the graphics card now */ t.flipY = false; t.premultiplyAlpha = false; t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.wrapS = t.wrapT = wrap; t.anisotropy = aniso;
  t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.needsUpdate = true; return t;
}
/** Bus paint schemes: four grey planes (distance fields, see tools/vehicles/livery.py) become one RGBA sheet, half size on phones. */
async function planes(b, low, aniso) {
  const i = await image(b), n = low ? 1024 : 2048, h = n / 2, c = typeof OffscreenCanvas !== 'undefined' ? new OffscreenCanvas(n, n) : Object.assign(document.createElement('canvas'), { width: n, height: n }), x = c.getContext('2d', { willReadFrequently: true }); x.imageSmoothingQuality = 'high'; x.drawImage(i, 0, 0, n, n); i.close?.();
  const S = x.getImageData(0, 0, n, n).data, O = new Uint8Array(h * h * 4); for (let v = 0, o = 0; v < h; v++) for (let u = 0; u < h; u++, o += 4) for (let k = 0; k < 4; k++) O[o + k] = S[((v + (k >> 1) * h) * n + u + (k & 1) * h) * 4];
  const t = new THREE.DataTexture(O, h, h); t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = THREE.LinearMipmapLinearFilter; t.generateMipmaps = true; t.anisotropy = aniso; t.needsUpdate = true; t.onUpdate = () => { t.image.data = null; }; return t;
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
    const D = parseDhk(await bytes), types = {};
    for (const k in D.types) { const t = D.types[k]; types[k] = { ...t, lods: t.lods.map(ch => ({ body: assemble(D, t, ch, false), glass: assemble(D, t, ch, true) })) }; }
    return { types, livery: await planes(livBytes, low, aniso), atlas: await tex(atlasBytes, true, THREE.ClampToEdgeWrapping, aniso), dirt: await tex(dirtBytes, false, THREE.RepeatWrapping, 2) };
  })();
}
