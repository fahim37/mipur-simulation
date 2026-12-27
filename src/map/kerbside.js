// What you bump into beside a main road keeps 0.35 m off the carriageway: trunks and posts of a slim median stand right behind the kerb stone,
// and a car close to the kerb caught on them. Only the round thing to bump into moves (0.45 m at most) or gets slimmer, not what is drawn.
const GAP = 0.35, MOST = 0.45;
export function kerbside(M, x, z, r) {
  if (r > 0.6 || !M.eBins) return null; const A = M.A; let a = null, b = null, l = null, n = 0;
  for (let i = -1; i <= 1; i += 2) for (let j = -1; j <= 1; j += 2) {
    const q = M.eBins.get(M.idx(Math.floor((x + i * 9) / 256), Math.floor((z + j * 9) / 256))); if (!q || q === l) continue; l = q;
    for (const e of q) { if (A.eK[e] > 3 || A.eF[e] & 2) continue; const h = A.eW[e] / 20;
      for (let k = M.eO[e]; k < M.eO[e + 1] - 1; k++) { const x0 = A.eXZ[k * 2], z0 = A.eXZ[k * 2 + 1], dx = A.eXZ[k * 2 + 2] - x0, dz = A.eXZ[k * 2 + 3] - z0, t = ((x - x0) * dx + (z - z0) * dz) / (dx * dx + dz * dz || 1); if (t < 0 || t > 1) continue; const u = x - x0 - dx * t, v = z - z0 - dz * t, d = Math.hypot(u, v), g = d - h - r; if (d < 0.1 || g > GAP * 2 + MOST) continue; const c = { g, x: u / d, z: v / d }; n++; if (!a || g < a.g) { b = a && a.x * c.x + a.z * c.z < -0.5 ? a : b; a = c; } else if (a.x * c.x + a.z * c.z < -0.5 && (!b || g < b.g)) b = c; } } }
  if (!a || a.g >= GAP || a.g < -0.35) return null; /* far enough, or it really stands in the road: that is a fault of its own */
  let s = Math.min(MOST, GAP - a.g), R = r; if (b) { const m = (b.g - a.g) / 2; if (b.g - s < GAP) { s = Math.max(0, Math.min(s, m)); R = Math.max(Math.min(r, 0.1), r - Math.max(0, GAP - a.g - s)); } }
  return [x + a.x * s, z + a.z * s, R];
}
