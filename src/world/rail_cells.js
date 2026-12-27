// Where each board lies on the sheet of rail_mat.js: [x, y, w, h] in pixels.
export const RW = 512, RH = 256, RS = { stop: [0, 0, 180, 92], look: [184, 0, 200, 100], walk: [0, 104, 220, 74], hut: [388, 0, 124, 48], train: [224, 104, 288, 42], dest: [224, 150, 220, 34], whistle: [448, 150, 64, 48], num: [0, 206, 32, 48], cross: [330, 206, 40, 40] };
export const RUV = (n, i = 0) => { const [x, y, w, h] = RS[n], e = 1; return [(x + i * w + e) / RW, 1 - (y + h - e) / RH, (x + i * w + w - e) / RW, 1 - (y + e) / RH]; };
