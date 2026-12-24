// Which facade tiles each kind of building uses. Shared by the shader (as a small table texture) and the chunk worker (for balconies, signs and shades that must line up).
export const FLOOR = 3.2, BAY = 3.2, SLOTS = 16;
export const h32 = (a) => { a = a ^ (a >>> 16); a = Math.imul(a, 0x7feb352d); a = a ^ (a >>> 15); a = Math.imul(a, 0x846ca68b); return (a ^ (a >>> 16)) >>> 0; }; // same bits in GLSL
export const cellHash = (seed, c, f) => h32((seed * 73856093 ^ c * 19349663 ^ f * 83492791) >>> 0);
export const PAINT = ['#dcd5c4', '#e2dfd6', '#d2cec3', '#c3beb2', '#b3aea3', '#a39e94', '#dccfb8', '#e0d2ab', '#cfc8b8', '#c9c3b6', '#bdb9ae', '#d9d6cc', '#aaa69c', '#ddd0bd', '#d3c2a4', '#c9b79a', '#b9cfc0', '#a9c7b5', '#b2c3cb', '#cdab96', '#c48f78', '#cfa85f', '#c06a50', '#a9583f', '#8fb0a0', '#8aa5b8', '#d8b9b0', '#9b9790', '#d0cbbd', '#e6e2d8', '#8d877c', '#c5b48f'];
/** House colour in E-Block for each of the 32 general paint colours: cream, cement, faded pink, a little green, blue and ochre; 0 = bare brick. sp_data.js paints the map's own walls with it, street_front.js the new fronts. */
export const LIVE = ['#d8ccb2', '#dedacf', '#cfbfa6', '#cfb0a4', '#c2b8a4', 0, '#d3c6ab', '#cbbd9f', '#adc4a8', '#d6cbb8', 0, '#afbec6', 0, '#cfb49f', '#c4b494', 0, '#a9bfae', '#a9a59b', '#d4c193', '#d2b0a4', '#c3a191', '#c4ab7c', '#b89283', 0, '#90b3a0', '#94a5b4', '#d0a097', '#b5ac9c', '#d4cbb9', '#dcd8cc', '#a9857a', '#c6b28c'];
/** One house in four in E-Block is bare or washed-out cement with dark damp streaks. q = how many of a hundred; h = seedOf the house. */
export const damp = (h) => h32((h ^ 0x5bd1) >>> 0) % 100 < 27, CEMENT = '#b3aca0';
/** kind -> layer indexes, filled from facade.json. */
export function makeStyles(layers) {
  const by = (re) => layers.filter(l => re.test(l.kind + ' ' + l.name)).map(l => l.i), or = (a, b) => (a.length ? a : b), all = layers.map(l => l.i);
  const win = or(by(/^window/i), all), bal = or(by(/^balcon/i), win), side = or(by(/^(plain|side)/i), win), com = or(by(/^commerc/i).filter(i => !/showroom/i.test(layers[i].name)), win), showroom = by(/showroom/i), shop = or(by(/^ground.*(shop|shutter|grocer|pharm|tea|cloth|hardware|phone|restaur)/i), win), home = or(by(/^ground.*(gate|garage|stair|entr|wall)/i), win), oth = by(/^(other|shed|slum|site|mosque)/i);
  const brick = or(side.filter(i => /brick/i.test(layers[i].name)), side), plas = or(side.filter(i => /plaster|cement/i.test(layers[i].name)), side), shed = or(oth.filter(i => /tin|slum|bamboo/i.test(layers[i].name)), side), site = or(oth.filter(i => /concrete|unfinish|frame|site/i.test(layers[i].name)), brick), mosq = or(oth.filter(i => /mosque|arch/i.test(layers[i].name)), win), glass = or(com.filter(i => /curtain|ribbon|panel/i.test(layers[i].name)), com);
  const small = or(win.filter(i => /small|bath|high/i.test(layers[i].name)), win); let r = 7; const pick = (a) => a[h32(r++ * 2654435761 >>> 0) % a.length]; const rows = [], set = {}; const add = (type, n, f) => { set[type] = [rows.length, n]; for (let i = 0; i < n; i++) rows.push(f(i)); };
  const home2 = () => [pick(home), pick(home)], res = (i) => { const w = pick(win), w2 = pick(win), b = pick(bal), b2 = pick(bal); return [...[[w, b, w, b, w2, b, w, b], [b, w, b, b, w, b, w2, b], [w, w2, b, w, w, b, w2, w], [b, b, w, b, b, w, b, b2]][i % 4], pick(shop), pick(shop), pick(shop), pick(shop), ...home2(), i % 3 ? pick(brick) : pick(plas), pick(small)]; };
  const flat = (L, s = brick, g = shop) => () => { const a = pick(L), b = pick(L), c = pick(L); return [a, a, b, a, a, c, a, b, pick(g), pick(g), pick(g), pick(g), ...home2(), pick(s), pick(small)]; };
  add('res', 16, res); add('comm', 8, (i) => flat(i % 3 === 0 ? win : com, plas, i % 2 && showroom.length ? [...shop, showroom[0], showroom[0]] : shop)()); add('slum', 4, () => { const a = pick(shed), b = pick(shed); return [a, b, a, a, b, a, b, a, a, b, a, b, a, b, a, b]; }); add('shed', 3, () => { const a = shed[0]; return Array(16).fill(a); }); add('mosque', 2, flat(mosq, plas, mosq)); add('school', 3, flat(win, plas, home)); add('site', 3, flat(site, site, site)); add('hospital', 2, flat(com, plas)); add('glass', 4, flat(glass, plas, showroom.length ? [showroom[0], showroom[0], ...shop] : shop)); add('house', 6, (i) => { const w = pick(win), b = pick(win), g = pick(bal); return [w, b, w, w, b, g, w, b, pick(shop), pick(shop), pick(home), pick(home), ...home2(), pick(i % 2 ? brick : plas), pick(small)]; });
  const fronts = layers.filter(l => /^(shop_|com_showroom)/.test(l.name)).map(l => l.i); add('cell', Math.ceil(layers.length / 8), (i) => [...Array(8).keys()].map(j => all[(i * 8 + j) % all.length]).concat([0, 1, 2, 3].map(j => (fronts.length ? fronts[(i * 4 + j) % fronts.length] : 0)), [all[0], all[0], all[0], all[0]])); // every tile in some slot: street_front.js picks single tiles through these rows (the table holds 64 rows)
  const isBal = layers.map(l => (/^balcon/i.test(l.kind) ? 1 : 0)), isShop = layers.map(l => (/^ground/i.test(l.kind) && shop.includes(l.i) ? 1 : 0)), isWin = layers.map(l => (/^window/i.test(l.kind) ? 1 : 0));
  return { rows, set, isBal, isShop, isWin };
}
/** Tile for a cell of a wall. role 0 touching neighbour, 1 open side, 2 lane front, 3 main road front. Mirrors cellLayer() in walls.js. */
export function cellLayer(row, seed, role, shop, c, f, n) {
  const h = cellHash(seed, c, f), hc = cellHash(seed, n < 7 ? Math.min(c, n - 1 - c) : c % 4, 77); // small walls are symmetric
  if (role === 0) return row[14]; if (role === 1) return f === 0 ? row[14] : (hc % 5 < 2 ? row[15] : hc % 5 < 4 ? row[hc % 8] : row[14]);
  if (f === 0) return shop && role !== 4 ? row[8 + h % 4] : (c === seed % Math.min(n, 7) ? row[12] : c % 3 === 1 ? row[13] : row[15]);
  return row[hc % 8];
}
