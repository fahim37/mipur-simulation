// Reader for the .dhk container: 'DHK1', header length, JSON header, raw typed arrays.
const TY = { f32: Float32Array, i16: Int16Array, u8: Uint8Array, i8: Int8Array, u16: Uint16Array, u32: Uint32Array };
export function parseDhk(bytes) {
  const b = bytes.byteOffset % 4 || !(bytes instanceof Uint8Array) ? new Uint8Array(bytes).slice().buffer : bytes.buffer, base = b === bytes.buffer ? bytes.byteOffset : 0;
  const n = new DataView(b).getUint32(base + 4, true), h = JSON.parse(new TextDecoder().decode(new Uint8Array(b, base + 8, n))), A = {};
  for (const k in h.arrays) { const a = h.arrays[k]; A[k] = new TY[a.t](b, base + 8 + n + a.o, a.n); }
  h.A = A; return h;
}
