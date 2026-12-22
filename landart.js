/* SILENT NIGHT '96 - the towns, painted in the same bright style as the world map
   Ground colours follow the real climate zone, trees are leafy pixel canopies, water gets lighter toward the shore. */
const NIGHT_A = 0.15; // how much night lies over a town (0 = broad daylight)
const REG_BIO = { LAPLAND: 9, ASIA: 7, AUSTRALIA: 7, EUROPE: 8, 'SOUTH AMERICA': 1, 'NORTH AMERICA': 8 };
function landTheme(reg) { // which climate palette this stop uses
  const snowy = reg.ground[0][2] > 220 && reg.ground[0][0] > 180; let b = REG_BIO[reg.name];
  if (reg.pole) b = 9; else if (!b) { const w = WM.ready ? wmAt(WM.bio, ...wmXY(reg.lat, reg.lon).map(Math.round)) : 0; b = snowy ? 9 : reg.biome === 'DESERT' ? (w === 3 || w === 4 ? w : 4) : w && w < 8 ? w : reg.biome === 'TROPICAL' ? 1 : reg.biome === 'BEACH' ? 6 : 7; }
  const sn = b >= 8, ds = b === 3 || b === 4; reg.bio = b; reg.ground = BIO[b].rgb.slice(0, 3); reg.dark = [30, 34, 104];
  Object.assign(reg, { road: sn ? '#66708e' : ds ? '#6e6672' : '#5c6480', edge: sn ? '#b8c8e0' : '#f2e2b8', lane: '#fff2c0', drive: sn ? '#aab8d0' : ds ? '#e8d6b0' : '#d8ccb4', pond: sn ? ['#a8d8f4', '#e8f8ff'] : ['#3ab4ee', '#a6ecf0'] });
}
function landRGB(b, x, y) { // one ground pixel, same recipe as the map
  const B = BIO[b], X = x >> 1, Y = y >> 1, n1 = WN[((Y & 255) << 8) | (X & 255)], n2 = WN[(((Y * 3 + 40) & 255) << 8) | ((X * 3 + 91) & 255)], by = BAY[(y & 3) * 4 + (x & 3)]; let P = B.rgb;
  if (B.thaw && wn(X + 60, Y + 9) + (n2 - 128) * 0.35 < 92) P = THAW; else if (B.frost && wn(X + 20, Y) > 214) P = BIO[3].rgb;
  const v = n1 + (by - 8) * 3; let c = v < 76 ? P[1] : v > 186 ? P[2] : P[0]; if (v > 226 && n2 > 150) c = P[3]; if (B.dune && ((y + (WN[(((Y >> 1) & 255) << 8) | (X & 255)] >> 3)) % 22) < 2 && n2 > 120) c = P[1]; if (B.dune && wn(X + 128, Y + 30) > 216) c = P[3];
  const r = wmHash(x, y, 1); return r < 0.018 ? P[2] : r > 0.982 ? P[1] : c;
}
function landPattern(b) { const t = document.createElement('canvas'); t.width = t.height = 512; const g = t.getContext('2d'), id = g.createImageData(512, 512), d = id.data; for (let y = 0, o = 0; y < 512; y++) for (let x = 0; x < 512; x++, o += 4) { const c = landRGB(b, x, y); d[o] = c[0]; d[o + 1] = c[1]; d[o + 2] = c[2]; d[o + 3] = 255; } g.putImageData(id, 0, 0); return ctx.createPattern(t, 'repeat'); }
const GRASS = ['#5cb846', '#48a03e', '#7acc54', '#98d65c'].map(hx), PARKG = ['#46a83e', '#349038', '#60be4a', '#86cc50'].map(hx), WOODG = ['#2f8a3c', '#227436', '#419c42', '#1a6034'].map(hx);
const tone4 = (P, x, y) => { const v = WN[(((y >> 1) & 255) << 8) | ((x >> 1) & 255)] + (BAY[(y & 3) * 4 + (x & 3)] - 8) * 3, r = wmHash(x, y, 2); return r < 0.03 ? P[3] || P[2] : v < 84 ? P[1] : v > 180 ? P[2] : P[0]; };
const CROPS = [['#64c44a', '#42a03e'], ['#f4c850', '#cc9838'], ['#b0763c', '#885630'], ['#92d454', '#68aa44'], ['#dca646', '#b48034']].map(q => q.map(hx)), CROPSN = [['#e8eff8', '#c4d2e6'], ['#cfbe98', '#ae9c74'], ['#dbe6f2', '#b4c6dc']].map(q => q.map(hx));
function landFarm(x, y, sn) { const i = Math.floor(x / 92), j = Math.floor(y / 92), A = sn ? CROPSN : CROPS, h = wmHash(i, j, 6), P = A[h * A.length | 0], a = ((x % 92) + 92) % 92, b = ((y % 92) + 92) % 92; if (a < 2 || b < 2) return sn ? [150, 168, 190] : [44, 118, 56]; return ((wmHash(i, j, 7) < 0.5 ? a : b) % 6) < 2 ? P[1] : P[0]; }
function shoreDist(Lb, W) { // rough distance from the bank for every water pixel
  const n = WS, D = new Uint8Array(n * n); for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const i = y * n + x; if (Lb[i] !== W) continue; D[i] = Math.min(250, 1 + Math.min(x ? D[i - 1] : 250, y ? D[i - n] : 250)); }
  for (let y = n - 1; y >= 0; y--) for (let x = n - 1; x >= 0; x--) { const i = y * n + x; if (!D[i]) continue; D[i] = Math.min(D[i], 1 + Math.min(x < n - 1 ? D[i + 1] : 250, y < n - 1 ? D[i + n] : 250)); } return D;
}
function seaRGB(d, x, y, ice) { const n = WN[(((y >> 1) & 255) << 8) | ((x >> 1) & 255)], by = BAY[(y & 3) * 4 + (x & 3)]; if (ice && n + (by - 8) * 2 > 96) return n > 170 ? PACK[0] : PACK[1]; const k = clamp(Math.floor(1 + d / 11 + (n - 128) / 90 + (by / 16 - 0.5) * 0.9), 1, 6); if (d < 3) return SEA[0]; if (wmHash(x >> 3, y, 5) < 0.012) return SEA[Math.max(1, k - 2)]; return SEA[k]; }

/* ---- trees seen from above: canopies instead of voxel stacks ---- */
const TART = {}; let TARTN = null;
function treeArt() {
  const mk = (w, h, fn) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); fn((x, y, col) => { if (x >= 0 && y >= 0 && x < w && y < h) { g.fillStyle = col; g.fillRect(x | 0, y | 0, 1, 1); } }); return c; };
  const canopy = (P, r, seed) => mk(r * 2 + 12, r * 2 + 12, px => { const cx = r + 2, cy = r + 1, blobs = [[0, 0, r * 0.8]]; for (let i = 0; i < 7; i++) { const a = i / 7 * TAU + wmHash(i, seed, 70), q = r * 0.56; blobs.push([Math.cos(a) * q, Math.sin(a) * q * 0.86, r * (0.36 + 0.14 * wmHash(i, seed, 71))]); }
    const inS = (x, y) => { let best = null; for (const b of blobs) { const d = Math.hypot(x - cx - b[0], (y - cy - b[1]) * 1.1) / b[2]; if (d < 1 && (!best || b[1] + b[2] * 0.4 > best[1][1] + best[1][2] * 0.4)) best = [d, b]; } return best; };
    for (let y = 0; y < r * 2 + 12; y++) for (let x = 0; x < r * 2 + 12; x++) { const b = inS(x, y); if (!b) { if (inS(x - 5, y - 7)) px(x, y, 'rgba(14,22,60,.38)'); else if (Math.abs(x - cx) < 2 && y > cy + r * 0.6 && y < cy + r + 5) px(x, y, x < cx ? '#8a5e38' : '#5e3c28'); continue; }
      const [d, q] = b, l = -(x - cx - q[0]) / q[2] * 0.6 - (y - cy - q[1]) / q[2] * 0.75 + (-(x - cx) - (y - cy)) / r * 0.28 + (wmHash(x >> 1, y >> 1, seed) - 0.5) * 0.75; px(x, y, !inS(x + 1, y + 1) || !inS(x, y + 1) ? P[3] : l > 0.6 ? P[0] : l > 0.14 ? P[1] : l > -0.4 ? P[2] : P[3]); } });
  const cone = (P, w, h, seed) => mk(w + 10, h + 8, px => { const cx = (w >> 1) + 1; for (let y = 0; y < h; y++) { const s = (y % 8) / 8, half = Math.max(1, (y / h) * w * 0.5 * (0.7 + s * 0.5)); for (let x = 0; x < w + 2; x++) { const dx = x - cx; if (Math.abs(dx) <= half) px(x, y, y % 8 < 2 && dx < half * 0.5 ? P[0] : dx < -half * 0.25 + (wmHash(x, y >> 1, seed) - 0.5) * 3 ? P[1] : dx < half * 0.35 ? P[2] : P[3]); else if (dx > half && dx < half + 7 && y > h * 0.4) px(x + 2, y + 5, 'rgba(14,22,60,.3)'); } } for (let y = h; y < h + 4; y++) for (let x = cx - 1; x < cx + 2; x++) px(x, y, '#5e3c28'); });
  const L = { oak: ['#a0e060', '#5fbe46', '#35943c', '#1a6236'], lime: ['#dcf284', '#aad854', '#72b042', '#3f8238'], orange: ['#ffdc74', '#ffa63e', '#ea6e22', '#a03a1c'], jungle: ['#7cda50', '#3aa644', '#1c7e38', '#0c5230'], cherry: ['#ffe4f0', '#ffb4d2', '#ee7eae', '#a84a7c'], snow: ['#ffffff', '#e6f0fb', '#a4bcd6', '#4c7a62'], olive: ['#c6da7a', '#94b456', '#688a42', '#445f36'] };
  const C = { pine: ['#74cc78', '#359a5a', '#207250', '#124842'], pinesnow: ['#ffffff', '#e2ecf8', '#3f8c6a', '#1c5650'] };
  for (const k in L) TART[k] = [9, 11, 12, 13, 14].map((r, i) => canopy(L[k], r, i * 7 + k.length)); for (const k in C) TART[k] = [0, 1, 2, 3].map(i => cone(C[k], 15 + (i >> 1) * 4, 27 + i * 3, i));
  TART.bush = [5, 6].map((r, i) => canopy(L.oak, r, i + 40)); TART.bushsnow = [5, 6].map((r, i) => canopy(L.snow, r, i + 40)); TART.bushflower = [5, 6].map((r, i) => canopy(L.cherry, r, i + 44));
}
const TREEOF = { broadleaf: b => b === 1 ? ['jungle', 'jungle', 'oak'] : b === 6 ? ['olive', 'oak', 'orange'] : b >= 8 ? ['snow'] : b === 3 || b === 4 || b === 5 ? ['olive', 'olive', 'oak'] : ['oak', 'oak', 'lime', 'orange', 'oak'], pine: b => b >= 8 ? ['pinesnow'] : ['pine'], cherry: () => ['cherry'], bush: () => ['bush'], bush_snow: () => ['bushsnow'], bush_flower: () => ['bushflower'] };
function treeAt(kind, x, y) { const f = TREEOF[kind]; if (!f) return null; if (!TART.oak) treeArt(); const L = f(R.bio || 7), A = TART[L[wmHash(x | 0, y | 0, 80) * L.length | 0]]; return A[wmHash(x | 0, y | 0, 81) * A.length | 0]; }
// groves: clumps of trees wherever there is open ground, thicker in green climates
function landTrees(free) {
  const B = BIO[R.bio], want = Math.round(({ 1: 620, 2: 150, 3: 40, 4: 60, 5: 150, 6: 300, 7: 480, 8: 330, 9: 420 }[R.bio] || 200) * (R.kit === 'pole' ? 0.6 : 1)), kinds = R.trees.filter(k => k !== 'boulder'), g = new Map(), key = (x, y) => (x >> 5) * 4096 + (y >> 5);
  for (const o of statics) { const k = key(o.x, o.y); let a = g.get(k); if (!a) g.set(k, a = []); a.push(o); }
  const ok = (x, y) => { for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) for (const o of g.get(key(x + i * 32, y + j * 32)) || []) if (Math.hypot(o.x - x, o.y - y) < (o.house ? 31 : o.grove ? 9 : 10 + (o.r || 6) * 0.7)) return false; return true; };
  let n = 0; for (let t = 0; t < want * 7 && n < want; t++) { const cx = rnd() * WS, cy = rnd() * WS; if (wn(cx >> 2, (cy >> 2) + 30) < 104) continue; for (let q = 0; q < 5 && n < want; q++) { const x = cx + (rnd() - 0.5) * 62, y = cy + (rnd() - 0.5) * 62; if (x < 6 || y < 6 || x > WS - 6 || y > WS - 6 || !free(x, y) || !ok(x, y)) continue; const o = { kind: kinds[rnd() * kinds.length | 0], x, y, h: rnd() * TAU, r: 6, grove: true }; statics.push(o); const k = key(x, y); let a = g.get(k); if (!a) g.set(k, a = []); a.push(o); n++; } }
}
// rooftop clutter for the big real buildings: vents, skylights, a parapet that catches the light
function landRoofs(Lb, isRoof) {
  const sn = R.bio >= 8, box1 = (x, y, w, h, top, side) => { gctx.fillStyle = 'rgba(30,30,70,.35)'; gctx.fillRect(x + 2, y + 2, w, h); gctx.fillStyle = side; gctx.fillRect(x, y, w, h); gctx.fillStyle = top; gctx.fillRect(x, y, w, h - 2); };
  for (let j = 0; j < WS / 30; j++) for (let i = 0; i < WS / 30; i++) { const x = Math.round(i * 30 + 4 + wmHash(i, j, 95) * 14), y = Math.round(j * 30 + 4 + wmHash(i, j, 96) * 14), v = Lb[y * WS + x]; if (!isRoof(v)) continue; let all = true; for (const [a, b] of [[-5, -5], [17, -5], [-5, 15], [17, 15]]) { const X = x + a, Y = y + b; if (X < 0 || Y < 0 || X >= WS || Y >= WS || Lb[Y * WS + X] !== v) all = false; } if (!all) continue;
    const h = wmHash(i, j, 97); if (h < 0.3) box1(x, y, 9, 8, sn ? '#ffffff' : '#eef2fa', '#7c88a8'); else if (h < 0.5) { box1(x, y, 12, 6, '#7cc8f4', '#3a78b8'); gctx.fillStyle = '#d8f4ff'; gctx.fillRect(x + 1, y + 1, 4, 1); } else if (h < 0.66) { box1(x, y, 5, 5, '#c8d0e4', '#606c90'); box1(x + 7, y + 3, 5, 5, '#c8d0e4', '#606c90'); } else if (h < 0.76) { gctx.fillStyle = '#3f9a40'; gctx.fillRect(x, y, 13, 9); gctx.fillStyle = '#7ad058'; gctx.fillRect(x + 1, y + 1, 5, 4); gctx.fillStyle = '#58b84a'; gctx.fillRect(x + 7, y + 3, 5, 4); } }
}
