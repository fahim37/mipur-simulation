// The structures of the first map (metro line, flyover, landmarks: some 90 MB on the graphics card, 220 MB on the high level) go when the player is far from all of them, and come back before he can see them. Only their pictures: walls, floors, lamps and routes stay.
// The first time he is far away they are copied from the card into a Blob, a slice at a time, and read back once as a check; only then does the card let go of them. Chrome on phones keeps a Blob of that size on disk; on a computer it lies in ordinary memory, so there a worker presses every slice first, to a quarter. If it cannot be read later, the worker of structs.js builds them again.
// ?away=0 keeps them always, ?away=1 lets them go on every device.
import * as THREE from 'three'; import { url } from '../core/quality.js'; import { spent } from './meshes.js'; import squeeze from './squeeze.worker.js?worker';
/** The worker that presses: there only while somebody asks it something. */
class Press {
  constructor() { this.wait = new Map(); this.n = 0; this.w = null; }
  /** bytes (they go away) -> Blob, or Blob -> bytes. */
  ask(d) { if (!this.w) { const w = this.w = new Worker(this.url ??= URL.createObjectURL(new Blob([squeeze], { type: 'text/javascript' }))), all = (e) => { for (const q of this.wait.values()) q[1](e); this.rest(); }; w.onmessage = ({ data }) => { const q = this.wait.get(data.i); this.wait.delete(data.i); data.err ? q?.[1](new Error(data.err)) : q?.[0](data.u || data.b); }; w.onerror = (e) => all(new Error('press: ' + e.message)); } return new Promise((ok, no) => { const i = this.n++; this.wait.set(i, [ok, no]); if (d instanceof Blob) this.w.postMessage({ i, b: d }); else this.w.postMessage({ i, u: d }, [d.buffer]); }); }
  rest() { this.w?.terminate(); this.w = null; this.wait.clear(); }
}
/** Metres beyond the view at which they come back and at which they go; bytes of one slice, one a frame. */
export const BACK = 700, GO = 880; const STEP = 1 << 20, CELL = 64;
const GLT = { Float32Array: 5126, Int16Array: 5122, Uint16Array: 5123, Int8Array: 5120, Uint8Array: 5121, Uint32Array: 5125 }, SIZE = { 5126: 4, 5122: 2, 5123: 2, 5120: 1, 5121: 1, 5125: 4 };
const sum = (u) => { const w = new Uint32Array(u.buffer, u.byteOffset, u.byteLength >> 2); let a = u.byteLength | 0; for (let i = 0; i < w.length; i++) a = (Math.imul(a, 31) + w[i]) | 0; return a; };
export class Home {
  /** again(): asks the worker for everything once more, resolves to its list of meshes. */
  static for(city, meshes, again) { const on = url.get('away'); const small = city.Q.low && city.Q.touch, can = typeof CompressionStream !== 'undefined'; if (city.parts && on !== '0' && (on === '1' || small || can)) return new Home(city, meshes, again, !small && can); for (const m of meshes) if (m.name === 'structures' && m.tR) { city.send(m, Infinity); m.bufs = null; } /* everywhere the same kind of buffers */ return null; }
  constructor(city, meshes, again, press) {
    this.press = press ? new Press() : null;
    this.city = city; this.again = again; this.st = 'here'; this.want = true; this.log = { saved: 0, back: 0, rebuilt: 0 }; this.list = []; const cells = new Set();
    meshes.forEach((m, no) => { if (m.name !== 'structures' || !m.tR) return; for (let i = 0; i < m.tB.length; i += 6) for (let x = Math.floor(m.tB[i] / CELL); x <= Math.floor(m.tB[i + 3] / CELL); x++) for (let z = Math.floor(m.tB[i + 2] / CELL); z <= Math.floor(m.tB[i + 5] / CELL); z++) cells.add(x * 4096 + z);
      const g = m.geometry, own = new Map(), add = (k, a) => { const q = a.data || a; if (!own.has(q)) own.set(q, { k, t: k ? 34962 : 34963, type: GLT[q.array.constructor.name], n: a.data ? q.stride : a.itemSize, norm: a.normalized, bytes: q.array.byteLength }); }; for (const k in g.attributes) add(k, g.attributes[k]); add(null, g.index); city.send(m, Infinity); const E = [...own.values()]; E.forEach((e, i) => { e.b = m.bufs[i]; e.S = []; }); m.bufs = null; this.list.push({ m, no, E, ball: g.boundingSphere }); });
    this.cells = Int32Array.from([...cells].flatMap(v => { const x = Math.floor((v + 2048) / 4096); return [x * CELL, (v - x * 4096) * CELL]; })); this.bytes = this.list.reduce((s, o) => s + o.E.reduce((t, e) => t + e.bytes, 0), 0);
  }
  dist(x, z) { const C = this.cells; let b = 1e18; for (let i = 0; i < C.length; i += 2) { const dx = Math.max(C[i] - x, 0, x - C[i] - CELL), dz = Math.max(C[i + 1] - z, 0, z - C[i + 1] - CELL), d = dx * dx + dz * dz; if (d < b) b = d; } return Math.sqrt(b); }
  /** x, z: here; ax, az: where the player will soon be. */
  update(x, z, ax, az) { const V = this.city.Q.view, d = Math.min(this.dist(x, z), this.dist(ax, az)); this.d = d; if (d < V + BACK) this.want = true; else if (d > V + GO) this.want = false; if (this.want && this.st === 'away') { this.st = 'coming'; this.asked = [performance.now(), d]; this.run = this.fetch(); } }
  /** Must be waited for: near and not there. */
  get lacks() { return this.want && (this.st === 'away' || this.st === 'coming'); }
  /** Once a frame. all: as much as there is (somebody is waiting). */
  step(all = false) {
    if (this.st === 'here' && !this.want && !this.off) { this.city.onHome?.(false); /* what hangs on these meshes goes, broken things are whole again: before they are copied */ if (this.saved) this.release(); else this.st = 'saving'; } if (this.st === 'saving') { if (this.want) this.st = 'here'; /* what is saved stays saved */ else this.save(); }
    if (this.st === 'coming') { for (let left = all ? 1e9 : Math.max(STEP, this.city.want); left > 0 && this.ready?.length;) { const f = this.ready.shift(); left -= f(); } this.wake?.(); }
  }
  // ---- away
  /** The next slice: from the mesh's buffer into a small one, and out of that when the card has done it, so that no picture waits. */
  save() {
    const gl = this.city.R.getContext(); if (gl.isContextLost() || this.checking || this.press?.wait.size > 6) return; if (this.fence) { const s = gl.getSyncParameter(this.fence, gl.SYNC_STATUS); if (s !== gl.SIGNALED) return; gl.deleteSync(this.fence); this.fence = null; const { e, n } = this.now, u = new Uint8Array(n); gl.bindBuffer(gl.COPY_WRITE_BUFFER, this.tmp); gl.getBufferSubData(gl.COPY_WRITE_BUFFER, 0, u); gl.bindBuffer(gl.COPY_WRITE_BUFFER, null); gl.deleteBuffer(this.tmp); this.tmp = null; const q = { b: null, n, c: sum(u) }; e.S.push(q); if (this.press) q.w = this.press.ask(u).then((b) => { q.b = b; this.log.kept = (this.log.kept || 0) + b.size; }, () => { }); else { q.b = new Blob([u]); spent(u); } this.log.saved += n; }
    for (const o of this.list) for (const e of o.E) { const at = e.S.length * STEP; if (at >= e.bytes) continue; const n = Math.min(STEP, e.bytes - at); this.tmp = gl.createBuffer(); this.bind(gl, e, this.tmp); gl.bindVertexArray(null); /* its first use decides whether it may take an index buffer's bytes */ gl.bindBuffer(gl.COPY_WRITE_BUFFER, this.tmp); gl.bufferData(gl.COPY_WRITE_BUFFER, n, gl.STREAM_COPY); /* never STREAM_READ: Chrome keeps such buffers ready for reading in a way of its own, and with an index buffer in one it took the graphics context away */ gl.bindBuffer(gl.COPY_READ_BUFFER, e.b); gl.copyBufferSubData(gl.COPY_READ_BUFFER, gl.COPY_WRITE_BUFFER, at, 0, n); gl.bindBuffer(gl.COPY_READ_BUFFER, null); gl.bindBuffer(gl.COPY_WRITE_BUFFER, null); this.fence = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0); gl.flush(); this.now = { e, n }; return; }
    this.checking = this.check().then((ok) => { this.checking = null; this.press?.rest(); if (this.st === 'saving') this.st = 'here'; if (ok) this.saved = true; else { this.off = true; for (const o of this.list) for (const e of o.E) e.S = []; console.warn('structures: no copy could be kept, they stay'); } });
  }
  async read(s) { const u = this.press ? await this.press.ask(s.b) : new Uint8Array(await s.b.arrayBuffer()); if (u.length !== s.n || sum(u) !== s.c) throw new Error('copy damaged'); return u; }
  async check() { try { for (const o of this.list) for (const e of o.E) for (const s of e.S) { await s.w; spent(await this.read(s)); } return true; } catch { return false; } }
  release() { const gl = this.city.R.getContext(); for (const { m, E } of this.list) { m.visible = false; m.geometry.dispose(); for (const e of E) { gl.deleteBuffer(e.b); e.b = null; } m.geometry = new THREE.BufferGeometry(); } this.st = 'away'; this.log.away = performance.now(); }
  // ---- and back
  async fetch() {
    const gl = this.city.R.getContext(); this.ready = []; const put = (e, at, u) => () => { if (!e.b) { e.b = gl.createBuffer(); this.bind(gl, e); gl.bufferData(e.t, e.bytes, 35044); } else this.bind(gl, e); gl.bufferSubData(e.t, at, u); gl.bindVertexArray(null); const n = u.byteLength; spent(u); return n; }, room = () => new Promise(r => { this.wake = () => { if (this.ready.length < 8) { this.wake = null; r(); } }; });
    try { for (const o of this.list) for (const e of o.E) { let at = 0; for (const s of e.S) { const u = await this.read(s); this.ready.push(put(e, at, u)); at += s.n; if (this.ready.length >= 8) await room(); } } }
    catch (x) { console.warn('structures: built again,', String(x)); for (;;) { this.ready = []; try { const L = await this.again(); this.log.rebuilt++; for (const o of this.list) { const d = L[o.no]; for (const e of o.E) { const a = e.k ? d.A[e.k][0] : d.I, v = new Uint8Array(a.buffer, a.byteOffset, a.byteLength); if (v.length !== e.bytes) throw new Error('other size'); e.S = []; this.saved = false; for (let i = 0; i < v.length; i += STEP) this.ready.push(put(e, i, v.subarray(i, Math.min(v.length, i + STEP)))); } } break; } catch (y) { console.error('structures', y); await new Promise(r => setTimeout(r, 3000)); } } }
    this.ready.push(() => { for (const o of this.list) this.show(o); this.city.onHome?.(true); this.st = 'here'; this.ready = null; this.press?.rest(); this.log.back++; this.log.took = Math.round(performance.now() - this.asked[0]); this.log.from = Math.round(this.asked[1]); this.log.at = Math.round(this.d); return 0; });
  }
  bind(gl, e, b = e.b) { gl.bindVertexArray(this.vao ??= gl.createVertexArray()); /* the index buffer belongs to whichever vertex array is bound: not one of three.js's */ gl.bindBuffer(e.t, b); }
  show({ m, E, ball }) { const g = new THREE.BufferGeometry(); for (const e of E) { const z = SIZE[e.type], a = new THREE.GLBufferAttribute(e.b, e.type, e.n, z, e.bytes / z / e.n, e.norm); if (e.k) g.setAttribute(e.k, a); else g.setIndex(a); } g.boundingSphere = ball; m.geometry = g; m.visible = true; }
}
