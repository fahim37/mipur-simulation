// Anek Bangla as one family. 700 and 800 come from assets/fonts; 500, for small reading text, from the installed font package.
import { FONTS } from '../assets.js'; import b5 from '../../node_modules/@fontsource/anek-bangla/files/anek-bangla-bengali-500-normal.woff2'; import l5 from '../../node_modules/@fontsource/anek-bangla/files/anek-bangla-latin-500-normal.woff2';
const LAT = 'U+0000-00FF,U+0131,U+0152-0153,U+02C6,U+02DA,U+02DC,U+2000-200B,U+200E-206F,U+20AC,U+2122,U+2212', BEN = 'U+0951-0952,U+0964-0965,U+0980-09FE,U+1CD0-1CF9,U+200C-200D,U+20B9,U+25CC';
let done; export function loadFonts() {
  return done ||= Promise.all([[b5, '500', BEN], [l5, '500', LAT], [FONTS['anek-bangla-bengali-700'], '700', BEN], [FONTS['anek-bangla-latin-700'], '700', LAT], [FONTS['anek-bangla-bengali-800'], '800', BEN], [FONTS['anek-bangla-latin-800'], '800', LAT]].map(([d, weight, unicodeRange]) => { const f = new FontFace('Anek Bangla', d, { weight, unicodeRange }); document.fonts.add(f); return f.load().catch(() => null); }));
}
/** The lettering is painted and nobody paints on canvas c again: once texture t is on the graphics card, the copy in memory goes (a sheet of 1024 x 2400 is 9 MB). */
export function lastPaint(t, c) { t.onUpdate = () => { t.onUpdate = null; t.image = { width: 1, height: 1 }; c.width = c.height = 0; }; t.needsUpdate = true; }
