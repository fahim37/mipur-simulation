// The phone took the graphics card away (another app needed the memory, the driver was restarted). Everything on it is gone and the copies in memory were
// dropped to save space, so the page starts again: progress is saved first, and the player comes back to the same spot without passing the title.
import { LOST } from '../core/tier.js';
const KEY = 'mirpur-lost', MANY = 3, SPAN = 240e3;
/** The web build tells its own server why it could not go on: kind, level, name of the graphics chip. One line in the server's log, nothing about the player. */
export function tell(kind, text = '') { if (!globalThis.WEB || !/^http/.test(location.protocol)) return; const Q = window.G?.Q || globalThis.WEB.pick || {}; try { fetch('./?' + new URLSearchParams({ e: kind, v: globalThis.WEB.v || '', q: Q.tier + (Q.lite ? '-lite' : ''), g: String(Q.gpu || '').slice(0, 90), t: Math.round(performance.now() / 1000), m: String(text).slice(0, 160) }), { method: 'HEAD', keepalive: true, cache: 'no-store' }).catch(() => { }); } catch { /* not told */ } }
export function onLost(canvas) {
  canvas.addEventListener('webglcontextlost', (e) => {
    e.preventDefault(); const g = window.G || {}; if (g.lost) return; g.lost = g.asleep = true; let n = 1;
    try { if (g.started) { g.persist?.(); sessionStorage.setItem('mirpur-go', '1'); } const L = JSON.parse(sessionStorage.getItem(KEY) || '[]').filter(t => Date.now() - t < SPAN); L.push(Date.now()); n = L.length; sessionStorage.setItem(KEY, JSON.stringify(L)); /* a computer that loses it soon after the start, or again: one level lower for a day, unless another level is chosen */ if (!g.Q?.touch && (n > 1 || performance.now() < 90e3)) localStorage.setItem(LOST, JSON.stringify({ l: g.Q?.low ? 'low' : 'mid', t: Date.now(), s: JSON.parse(localStorage.getItem('mirpur-set-1') || '{}').graphics || '' })); } catch { /* private window: it starts at the title */ }
    const again = () => { const u = new URL(location.href); if (g.started) u.searchParams.delete('new'); u.hash = ''; if (u.href === location.href) location.reload(); else location.replace(u); };
    if (n > MANY && window.BOOT?.fail) { try { sessionStorage.removeItem(KEY); } catch { /* nothing kept */ } window.BOOT.fail('ফোনের গ্রাফিক্স মেমোরি ফুরিয়ে গেছে। অন্য অ্যাপ বন্ধ করে আবার চেষ্টা করো।', 'The phone ran out of graphics memory. Close other apps, then try again. Your progress is saved.', again); return; }
    tell('lost', n); const soon = () => setTimeout(again, 1500); /* the driver needs a moment, asked too soon the browser refuses */ if (document.hidden) document.addEventListener('visibilitychange', () => { if (!document.hidden) soon(); }); else soon();
  });
}
