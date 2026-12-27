// Stones and boards of the railway: one material, made on the page (structs.js); the builder in the worker (rail_bed.js) only names it 'rail'. Two small pictures drawn here: a repeating bed of broken stones (256 px = 1.7 m) and a sheet of boards (512 x 256).
// Vertex colour = colour of the ground, its fourth number how much of the stones shows (0 = a board; under 0.1 the ground runs out in patches). All names are invented.
import * as THREE from 'three'; import { worldMat } from '../render/shade.js'; import { loadFonts, lastPaint } from '../ui/fonts.js'; import { RW, RH, RS } from './rail_cells.js';
function stones() {
  const c = document.createElement('canvas'), N = c.width = c.height = 256, g = c.getContext('2d'); let q = 77; const r = () => (q = (q * 16807) % 2147483647) / 2147483647; g.fillStyle = '#5a5650'; g.fillRect(0, 0, N, N);
  for (let i = 0; i < 1500; i++) { const x = r() * N, y = r() * N, s = 2.6 + r() * r() * 5.2, a = r() * 6.3, n = 5 + (r() * 3 | 0), k = 0.72 + r() * 0.36 + i / 9000, w = r(), P = []; for (let j = 0; j < n; j++) { const t = a + j / n * 6.283, m = s * (0.72 + r() * 0.4); P.push([Math.cos(t) * m, Math.sin(t) * m * 0.8]); }
    const col = (e) => `rgb(${[128 + w * 14, 124, 118 - w * 12].map(v => Math.min(255, v * k * e) | 0).join()})`; for (const u of [-N, 0, N]) for (const v of [-N, 0, N]) { if (x + u < -9 || x + u > N + 9 || y + v < -9 || y + v > N + 9) continue; const D = (dx, dy, e, f) => { g.fillStyle = e; g.beginPath(); P.forEach(([a, b], j) => g[j ? 'lineTo' : 'moveTo'](x + u + dx + a * f, y + v + dy + b * f)); g.fill(); }; D(0.8, 1.1, 'rgba(30,27,24,.42)', 1.06); D(0, 0, col(0.86), 1); D(-0.5, -0.7, col(1.06), 0.66); } }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; return t;
}
function paint(c) {
  const g = c.getContext('2d'); g.textAlign = 'center'; g.textBaseline = 'middle'; const box = (n, bg, bd, bw = 4) => { const [x, y, w, h] = RS[n]; g.fillStyle = bg; g.fillRect(x, y, w, h); if (bd) { g.strokeStyle = bd; g.lineWidth = bw; g.strokeRect(x + bw, y + bw, w - bw * 2, h - bw * 2); } return [x + w / 2, y, w, h, x]; }, T = (t, x, y, s, col, max, w = 800) => { g.font = `${w} ${s}px "Anek Bangla","Noto Sans Bengali","Nirmala UI",sans-serif`; g.fillStyle = col; g.fillText(t, x, y, max); };
  { const [m, y, w] = box('stop', '#c2201c', '#fff', 5); T('থামুন', m, y + 34, 46, '#fff', w - 20); T('ট্রেন আসছে', m, y + 72, 26, '#ffe9a0', w - 20); }
  { const [m, y, w] = box('look', '#f3c51c', '#17181a', 4); T('সামনে রেলক্রসিং', m, y + 28, 30, '#17181a', w - 18); T('দেখে শুনে পার হোন', m, y + 60, 22, '#b3221f', w - 18, 700); T('হর্ন দিলে ট্রেন থামে না', m, y + 85, 18, '#17181a', w - 18, 700); }
  { const [m, y, w] = box('walk', '#f3f1e8', '#b3221f', 4); T('লাইনের উপর হাঁটবেন না', m, y + 28, 24, '#b3221f', w - 16); T('সেলফিও তুলবেন না', m, y + 56, 20, '#17181a', w - 16, 700); }
  { const [m, y, w] = box('hut', '#1f5b3b', '#e7d9a8', 3); T('গেট ঘর', m, y + 25, 28, '#fff3cf', w - 16); }
  { const [m, y, w] = box('train', '#efe9d2'); T('মেঘবালিকা এক্সপ্রেস', m, y + 21, 28, '#1d4d8f', w - 14); }
  { const [m, y, w] = box('dest', '#17181a'); T('ঢাকা  -  কাশবন', m, y + 17, 20, '#ffb52e', w - 14, 700); }
  { const [m, y] = box('whistle', '#f3f1e8', '#17181a', 4); T('বাঁশি', m, y + 24, 26, '#17181a', 56); }
  const B = '০১২৩৪৫৬৭৮৯'; for (let i = 0; i < 10; i++) { const [x, y, w, h] = RS.num, X = x + i * w; g.fillStyle = '#f3f1e8'; g.fillRect(X, y, w, h); T(B[i], X + w / 2, y + h / 2 + 2, 34, '#17181a', w); }
  { const [x, y, w, h] = RS.cross; g.fillStyle = '#ddd9cc'; g.fillRect(x, y, w, h); }
}
export function railMat() {
  const c = document.createElement('canvas'); c.width = RW; c.height = RH; paint(c); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4; loadFonts().then(() => { paint(c); lastPaint(t, c); });
  return worldMat({ name: 'rail', uniforms: { uG: { value: stones() }, uB: { value: t } }, vertPars: 'in vec4 aCol; out vec4 vCo;', vert: 'vCo = aCol;', fragPars: 'in vec4 vCo; uniform sampler2D uG, uB;', surf: 'vec3 b = texture( uB, vUv ).rgb, g = texture( uG, vUv ).rgb, l = texture( uG, vUv * 0.047 ).rgb; float k = step( 0.01, vCo.a ); if ( vCo.a > 0.01 && ( vCo.a - 0.02 ) * 12.5 < texture( uG, vUv * 0.23 ).g * 2.2 - 0.15 ) discard; s.alb = mix( b * 0.85, vCo.rgb * mix( vec3( 1.0 ), g * 4.9, max( vCo.a, 0.15 ) ) * ( 0.72 + 1.25 * l.g ), k ); s.rough = mix( 0.5, mix( 0.97, 0.6, uWet ), k ); float pane = ( 1.0 - k ) * step( vCo.r, 0.5 ); s.alb = mix( s.alb, vec3( 0.012, 0.016, 0.018 ), pane ); s.rough = mix( s.rough, 0.15, pane ); s.emis = mix( b * ( 1.0 - k ) * 0.22, vec3( 1.0, 0.70, 0.36 ) * 0.8, pane ) * uNight;' });
}
