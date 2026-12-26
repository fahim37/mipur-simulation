// Web build: the game starts with a very small copy of every picture (assets/tiny/tiny.bin, made by tools/ui/tiny_tex.py) and puts the real ones in as they arrive, one step per frame.
// Whoever has the real pictures in time (browser's cache, fast net, the build of one file) never sees the small ones.
import pack from '../../assets/tiny/tiny.bin';
const wait = (ms) => new Promise((r) => setTimeout(r, ms)), L = []; let P = null;
const index = () => P ??= (async () => { const u = pack && await pack; if (!u) return null; const n = new DataView(u.buffer, u.byteOffset).getUint32(0, true); return { H: JSON.parse(new TextDecoder().decode(u.subarray(4, 4 + n))), u, o: 4 + n }; })().catch(() => null);
export const unpack = (b) => createImageBitmap(new Blob([b], { type: 'image/webp' }), { premultiplyAlpha: 'none', colorSpaceConversion: 'none' });
/** Pictures that belong together, all real or all small: { b: bytes of each, small, full: [width, height] of the real one (small only) }. */
export async function pictures(names, files) {
  if (files.some((f) => f?.late)) { const I = await index(); if (I && names.every((n) => I.H[n])) while (!files.every((f) => f.here)) { if (globalThis.WEB.left() > 1.5) return { small: true, b: names.map((n) => { const [o, z] = I.H[n]; return I.u.subarray(I.o + o, I.o + o + z); }), full: names.map((n) => I.H[n].slice(2)) }; await wait(80); } }
  return { small: false, b: await Promise.all(files) };
}
/** run(bytes): puts the real pictures in; awaits pause() between heavy steps. */
export const later = (files, run) => { L.push([files, run]); };
export const pause = () => new Promise((r) => { const t = setTimeout(r, 200); /* a hidden page has no frames */ requestAnimationFrame(() => { clearTimeout(t); setTimeout(r); }); });
/** After the first picture. Resolves when every picture is the real one. */
export async function sharpen() {
  const N = L.splice(0), come = []; let n = N.length, wake = null; for (const [f, run] of N) Promise.all(f).then((b) => { come.push([b, run]); wake?.(); });
  while (n) { if (!come.length) { await new Promise((r) => { wake = r; }); wake = null; continue; } const [b, run] = come.shift(); n--; await pause(); try { await run(b); } catch (e) { console.warn('picture', e); } } P = null;
}
