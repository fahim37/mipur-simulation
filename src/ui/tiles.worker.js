import { Painter, T, PAD } from './tilepaint.js';
let P = null; const N = T + PAD * 2, c = new OffscreenCanvas(N, N), g = c.getContext('2d', { alpha: false, willReadFrequently: true });
onmessage = ({ data: m }) => { if (m.init) { P = new Painter(m.init, m.k); return; } const t = performance.now(); P.paint(g, m.L, m.ix, m.iz); const b = c.transferToImageBitmap(); postMessage({ key: m.key, b, ms: performance.now() - t }, [b]); };
