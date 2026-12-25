// Small helpers: Bangla numerals, money, bilingual labels, DOM building.
const BN = '০১২৩৪৫৬৭৮৯'; export const opt = { bn: false, en: false }; /* bn: Bangla numerals, en: English only */
export const dig = (s) => opt.bn ? String(s).replace(/[0-9]/g, (d) => BN[+d]) : String(s);
/** 1234567 -> 12,34,567 as written in Bangladesh. */
export function group(n) { n = Math.round(Math.abs(n)); let s = String(n), o = s.slice(-3); s = s.slice(0, -3); while (s.length) { o = s.slice(-2) + ',' + o; s = s.slice(0, -2); } return o; }
export const taka = (n) => (n < 0 ? '−' : '') + '৳' + dig(group(n));
export const mmss = (t) => { t = Math.max(0, Math.ceil(t)); return dig(Math.floor(t / 60) + ':' + String(t % 60).padStart(2, '0')); };
export const dist = (m) => m < 950 ? dig(Math.round(m / 10) * 10) + ' m' : dig((m / 1000).toFixed(1)) + ' km';
export const PARTS = [[4, 'রাত'], [6, 'ভোর'], [12, 'সকাল'], [15, 'দুপুর'], [18, 'বিকাল'], [20, 'সন্ধ্যা'], [25, 'রাত']];
export const part = (h) => opt.en ? (h % 24 < 12 ? 'am' : 'pm') : PARTS.find((p) => h < p[0])[1];
export const clock = (h) => { const m = Math.floor(h * 60 + .001) % 1440, a = Math.floor(m / 60); return dig((a % 12 || 12) + ':' + String(m % 60).padStart(2, '0')); };
const ESC = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }; export const safe = (s) => String(s ?? '').replace(/[&<>"]/g, (c) => ESC[c]);
/** A label may be a string or { bn, en }. Bangla leads, English follows. */
export const two = (v, sep = ' ') => { if (v == null) return ''; if (typeof v === 'string') return safe(v); const { bn, en } = v; return bn && en && bn !== en ? `<b lang="bn">${safe(bn)}</b>${sep}<i>${safe(en)}</i>` : bn ? `<b lang="bn">${safe(bn)}</b>` : `<b>${safe(en)}</b>`; };
export const lab = (bn, en) => `<b lang="bn">${bn}</b><i>${en}</i>`;
export function el(tag, cls, html, parent) { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; if (parent) parent.append(e); return e; }
/** Text setter that touches the page only when the text changed. */
export function live(node) { let v = null; const t = document.createTextNode(''); node.append(t); return (s) => { if (s !== v) { v = s; t.data = s; } }; }
export const clamp = (x, a, b) => x < a ? a : x > b ? b : x;
