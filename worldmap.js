/* SILENT NIGHT '96 - the world map
   A bright top-down pixel map of the real Earth. Coasts, rivers, borders, mountains, climate and cities come from
   geo/world.png + geo/world.json (tools/world_map.py: Natural Earth, public domain; climate zones after Rubel et al. 2016).
   Everything drawn on it (trees, farms, peaks, towns, clouds) is made by the code below, one 144 px chunk at a time. */
const WM = { ready: false, W: 7200, H: 4888, ppd: 20, CH: 144, chunks: new Map(), spr: null, cities: [], loading: null };
const wmMy = la => Math.asinh(Math.tan(la * Math.PI / 180)) * 180 / Math.PI;
const wmXY = (lat, lon) => [(lon + 180) * WM.ppd, (wmMy(84) - wmMy(clamp(lat, -59, 83.2))) * WM.ppd];
const wmMod = (v, m) => ((v % m) + m) % m;
const wmHash = (x, y, s = 0) => { let h = Math.imul(x | 0, 374761393) + Math.imul(y | 0, 668265263) + Math.imul(s + 11, 1274126177) | 0; h = Math.imul(h ^ (h >>> 13), 1274126177); return ((h ^ (h >>> 16)) >>> 0) / 4294967296; };
// a tileable 256 x 256 soft noise, used for every patch of colour
const WN = (() => {
  const out = new Uint8Array(65536), f = new Float32Array(65536); let tot = 0;
  for (const [n, a] of [[8, 1], [16, 0.6], [32, 0.4], [64, 0.25]]) { tot += a; const s = 256 / n;
    for (let y = 0; y < 256; y++) for (let x = 0; x < 256; x++) { const gx = x / s, gy = y / s, x0 = gx | 0, y0 = gy | 0; let u = gx - x0, v = gy - y0; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v); const h = (i, j) => wmHash((x0 + i) % n, (y0 + j) % n, n); f[y * 256 + x] += a * ((h(0, 0) * (1 - u) + h(1, 0) * u) * (1 - v) + (h(0, 1) * (1 - u) + h(1, 1) * u) * v); } }
  for (let i = 0; i < 65536; i++) out[i] = Math.max(0, Math.min(255, Math.round((f[i] / tot - 0.5) * 2.1 * 255 + 128))); return out;
})();
const wn = (x, y) => WN[((y & 255) << 8) | (x & 255)];
const BAY = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5];
const hx = h => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];

/* ---- the land, by climate: [main, dark, light, accent], what grows there, how much, farms, mountain look ---- */
const SNOWC = ['#e6eef8', '#cddaec', '#f8fbff', '#b4c6de'];
const BIO = [null,
  { c: ['#2f9440', '#227a36', '#46aa48', '#1a642e'], t: [['jungle', 7], ['palm', 1]], d: 0.72, farm: 0.06, m: 'green' },          // 1 rainforest
  { c: ['#b8b444', '#a09e3a', '#d2c758', '#84a03e'], t: [['acacia', 4], ['bush', 2], ['oak', 1]], d: 0.2, farm: 0.16, m: 'brown' }, // 2 savanna
  { c: ['#e2b266', '#d3a054', '#f0c980', '#cb7a44'], t: [['cactus', 2], ['shrub', 2]], d: 0.05, farm: 0, m: 'red', dune: 1 },        // 3 hot desert
  { c: ['#c4a872', '#b09462', '#d8bf8c', '#a08658'], t: [['shrub', 1]], d: 0.05, farm: 0.03, m: 'brown', frost: 0.3 },              // 4 cold desert
  { c: ['#c6b252', '#b0a046', '#dac868', '#98a64a'], t: [['shrub', 3], ['oak', 1], ['pine', 1]], d: 0.1, farm: 0.34, m: 'grey' },     // 5 dry grassland
  { c: ['#7fb046', '#6a9c40', '#9cc456', '#c0b85c'], t: [['olive', 4], ['cypress', 2], ['orange', 1]], d: 0.3, farm: 0.4, m: 'grey' }, // 6 Mediterranean
  { c: ['#4aa53e', '#378c3a', '#66ba48', '#8cc64e'], t: [['oak', 6], ['lime', 2], ['orange', 2], ['pine', 2]], d: 0.55, farm: 0.4, m: 'grey' }, // 7 green, mild winters
  { c: SNOWC, t: [['oaksnow', 3], ['bare', 2], ['pinesnow', 4]], d: 0.42, farm: 0.4, m: 'snow', thaw: 1 },                           // 8 snowy winters, bare fields showing
  { c: SNOWC, t: [['pinesnow', 8], ['bare', 1]], d: 0.62, farm: 0.02, m: 'snow' },                                                  // 9 northern forest
  { c: ['#dbe5f1', '#c0cfe2', '#f2f7fd', '#a9b7c6'], t: [['rock', 1]], d: 0.05, farm: 0, m: 'snow' },                              // 10 tundra
  { c: ['#edf4fc', '#d6e4f4', '#ffffff', '#b8d2ea'], t: [], d: 0, farm: 0, m: 'snow', ice: 1 },                                     // 11 ice cap
].map(b => b && Object.assign(b, { rgb: b.c.map(hx) }));
const THAW = ['#93b162', '#7f9c54', '#a8c076', '#b5a266'].map(hx);
const SEA = ['#fdf6d2', '#a6ecf0', '#62cbe8', '#3aa2e2', '#2a7fd4', '#1f62bf', '#184da6', '#133f90'].map(hx), SEAX = ['#2a6cc6', '#1a4c9e'].map(hx), PACK = ['#eaf4fd', '#d2e4f4', '#8fc0e4', '#2f7cc4'].map(hx);

/* ---- little sprites, drawn once ---- */
function wmSprites() {
  const S1 = {}, mk = (w, h, fn) => { const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'); const px = (x, y, col) => { if (col && x >= 0 && y >= 0 && x < w && y < h) { g.fillStyle = col; g.fillRect(x | 0, y | 0, 1, 1); } }; fn(px, w, h, g); return c; };
  // round leafy canopies, lit from the top left
  const canopy = (pal, r, sq, seed) => mk(r * 2 + 3, Math.ceil(r * 2 * sq) + 4, (px, w, h) => { const cx = w / 2 - 0.5, cy = (h - 2) / 2;
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const dx = (x - cx) / r, dy = (y - cy) / (r * sq), wob = 0.86 + 0.2 * wmHash(Math.round(Math.atan2(dy, dx) * 3), seed, 7), d = Math.hypot(dx, dy) / wob;
      if (d > 1) { if (Math.hypot((x - 1.4 - cx) / r, (y - 1.6 - cy) / (r * sq)) < wob) px(x, y, pal[4]); continue; }
      const l = -dx * 0.62 - dy * 0.78 + (wmHash(x >> 1, y >> 1, seed) - 0.5) * 0.7; px(x, y, l > 0.52 ? pal[0] : l > 0.08 ? pal[1] : l > -0.46 ? pal[2] : pal[3]); } });
  const LEAF = { oak: ['#8ed656', '#5cb843', '#35923a', '#1c6a38', 'rgba(16,52,40,.75)'], lime: ['#d2ec78', '#a4d052', '#6fae40', '#418438', 'rgba(16,52,40,.7)'], orange: ['#ffcf62', '#ff9c38', '#e8691f', '#a83c1c', 'rgba(50,30,20,.7)'], jungle: ['#6ccf4a', '#36a03e', '#1c7a36', '#0e5430', 'rgba(6,40,30,.8)'], olive: ['#b9cf6e', '#8cab52', '#64853f', '#445f36', 'rgba(40,44,24,.6)'], oaksnow: ['#ffffff', '#eaf2fb', '#a9c0d4', '#4f7a5c', 'rgba(70,94,130,.65)'], bush: ['#b8c84c', '#8caa3e', '#5f8436', '#44622e', 'rgba(60,54,20,.55)'] };
  for (const k in LEAF) S1[k] = [3, 4, 4, 5, 5, 6].map((r, i) => canopy(LEAF[k], k === 'bush' ? 2 + i % 2 : r, 0.86, i * 5 + k.length));
  // cone trees
  const cone = (pal, h, w, seed) => mk(w + 3, h + 2, px => { for (let y = 0; y < h - 1; y++) { const seg = (y % 4) / 4, half = Math.max(0.5, (y / h) * w * 0.5 * (0.72 + seg * 0.5)); for (let x = 0; x < w; x++) { const dx = x - (w - 1) / 2; if (Math.abs(dx) > half) continue; px(x, y, y % 4 === 0 && dx <= half * 0.4 ? pal[0] : dx < -half * 0.2 ? pal[1] : dx < half * 0.35 ? pal[2] : pal[3]); } } px((w - 1) / 2, h - 1, '#4a3222'); for (let i = 1; i < 4; i++) px(w / 2 + i, h, pal[4]); });
  const CONE = { pine: ['#5fb86a', '#2f8f56', '#1f6e4c', '#144c42', 'rgba(10,44,44,.7)'], pinesnow: ['#ffffff', '#dfeaf6', '#3f8a68', '#1e5a52', 'rgba(70,94,130,.65)'], cypress: ['#8cc05e', '#4f9448', '#33743e', '#1f5236', 'rgba(20,50,30,.6)'] };
  for (const k in CONE) S1[k] = [0, 1, 2, 3].map(i => cone(CONE[k], (k === 'cypress' ? 9 : 10) + i, k === 'cypress' ? 5 : 7 + (i >> 1) * 2, i));
  S1.bare = [0, 1].map(i => mk(9, 9, px => { for (let y = 3; y < 9; y++) px(4, y, '#7a5c48'); for (const [x, y] of i ? [[3, 4], [2, 3], [1, 2], [5, 3], [6, 2], [7, 1], [4, 1], [4, 2]] : [[5, 4], [6, 3], [7, 3], [3, 3], [2, 2], [4, 2], [5, 1], [1, 2]]) px(x, y, '#8f705a'); px(2, 1, '#fff'); px(6, 1, '#fff'); px(4, 0, '#fff'); px(5, 8, 'rgba(70,94,130,.6)'); px(6, 8, 'rgba(70,94,130,.6)'); }));
  S1.palm = [0, 1].map(i => mk(13, 12, px => { for (let y = 5; y < 11; y++) px(6 + (i && y > 8 ? 1 : 0), y, y & 1 ? '#a87a44' : '#8a5e34'); const F = [[-1, 0], [-1, -1], [1, 0], [1, -1], [0, -1], [-1, 0.7], [1, 0.7]]; for (const [dx, dy] of F) for (let k = 1; k < 6; k++) px(6 + dx * k, 4 + dy * k * 0.6 + k * k * 0.07, dy > 0 ? '#1c7a3c' : k < 3 ? '#8ade5a' : '#3faa44'); for (let k = 7; k < 11; k++) px(k, 11, 'rgba(40,40,30,.5)'); }));
  S1.acacia = [0, 1].map(i => mk(13, 10, px => { for (let x = 0; x < 12; x++) for (let y = 0; y < 4; y++) { const e = Math.abs(x - 5.5) / 6; if (e + Math.abs(y - 1.5) / 4 > 1.05) continue; px(x, y, y === 0 ? '#c4cf5e' : y === 1 ? '#94ae48' : y === 2 ? '#6c8a3c' : '#4a6632'); } for (let y = 4; y < 9; y++) px(5 + (i ? y > 6 : 0), y, '#6e4c2c'); px(4, 4, '#6e4c2c'); px(7, 4, '#6e4c2c'); for (let x = 6; x < 12; x++) px(x, 9, 'rgba(70,56,20,.5)'); }));
  S1.cactus = [0, 1].map(i => mk(8, 9, px => { for (let y = 1; y < 8; y++) { px(3, y, '#6abf56'); px(4, y, '#2f8544'); } px(1, 3, '#6abf56'); px(1, 4, '#4aa04c'); px(2, 4, '#4aa04c'); if (i) { px(6, 2, '#4aa04c'); px(6, 3, '#2f8544'); px(5, 3, '#2f8544'); } for (let x = 4; x < 8; x++) px(x, 8, 'rgba(96,56,24,.55)'); }));
  S1.shrub = [0, 1].map(i => mk(5, 4, px => { px(1, 0, '#c2c25e'); px(2, 0, '#a3a84c'); px(0, 1, '#a3a84c'); px(1, 1, '#8b9342'); px(2, 1, '#717a38'); if (i) px(3, 1, '#717a38'); px(1, 2, 'rgba(90,60,24,.5)'); px(2, 2, 'rgba(90,60,24,.5)'); px(3, 2, 'rgba(90,60,24,.5)'); }));
  S1.rock = [0, 1].map(i => mk(8, 6, px => { for (let y = 0; y < 5; y++) for (let x = Math.max(0, 3 - y); x < Math.min(7, 4 + y + i); x++) px(x, y, y === 0 ? '#ffffff' : x < 3 ? '#b4bfca' : x < 5 ? '#8a96a6' : '#606c80'); }));
  // peaks: jagged ridge, light on the left, deep shade on the right
  const MT = { grey: ['#c4c6ce', '#969aa8', '#6d7186', '#474a62', '#2f3148'], brown: ['#d9b98c', '#b48e62', '#8b6848', '#614636', '#40302c'], red: ['#eaa674', '#cc7a4c', '#a45438', '#743a30', '#4c2828'], green: ['#a6cf74', '#6fa656', '#4d7c4c', '#34584a', '#223c3c'], snow: ['#ffffff', '#dfe9f6', '#93a6c4', '#5d6e94', '#3c4868'] };
  for (const k in MT) S1['m_' + k] = [0, 1, 2, 3, 4, 5, 6, 7].map(i => { const w = 14 + (i >> 1) * 7, h = Math.round(w * (0.74 + (i & 1) * 0.16)), pal = MT[k], cap = i >= 4 && k !== 'green' && k !== 'red' || k === 'snow';
    return mk(w + 6, h + 3, (px) => { const pk = w * (0.42 + 0.14 * wmHash(i, 3, 5)); let r = pk;
      for (let y = 0; y < h; y++) { const t = y / h, L = pk - t * pk * (0.92 + 0.1 * wmHash(y >> 1, i, 1)) - wmHash(y >> 1, i, 2) * 1.6, Rr = pk + t * (w - pk) * (0.9 + 0.12 * wmHash(y >> 1, i, 3)) + wmHash(y >> 1, i, 4) * 1.6; r += (wmHash(y, i, 9) - 0.42) * 2.1; r = clamp(r, L + 2, Rr - 1);
        for (let x = Math.floor(L); x <= Rr; x++) { const cr = wmHash((x + (y >> 1)) >> 2, i, 13), lit = x < r, edge = x >= Rr - 1.5; let c = lit ? (cr > 0.68 ? pal[1] : cr < 0.2 ? pal[2] : pal[0]) : (cr > 0.6 ? pal[3] : pal[2]); if (lit && x < L + 1) c = pal[1]; if (edge) c = pal[4];
          if (cap && t < 0.36 + (wmHash(x >> 1, i, 21) - 0.5) * 0.24) c = lit ? '#ffffff' : k === 'snow' ? '#b8cae4' : '#c2d2ea'; if (y > h - 3 && !lit) c = pal[4]; px(x + 1, y, c); } }
      for (let x = Math.round(w * 0.5); x < w + 5; x++) { px(x, h, 'rgba(24,26,48,.5)'); if (x > w * 0.7) px(x, h + 1, 'rgba(24,26,48,.3)'); } }); });
  // towns: a clump of tiny blocks with lit windows. [size][snowy]
  S1.city = [1, 2, 3].map(sz => [0, 1].map(sn => [0, 1, 2].map(v => { const w = 12 + sz * 8, h = 12 + sz * 8; return mk(w, h, (px, W2, H2, g) => { const L = []; for (let i = 0; i < 5 + sz * 7; i++) { const a = wmHash(i, v, sz) * TAU, q = Math.sqrt(wmHash(i, v, sz + 5)), bx = Math.round(w / 2 - 2 + Math.cos(a) * q * (w / 2 - 5)), by = Math.round(h * 0.62 + Math.sin(a) * q * (h * 0.3)), tall = Math.round((3 + sz * 1.5 + wmHash(i, v, 40) * sz * 3) * (1.1 - q * 0.6)); L.push([bx, by, 3 + (wmHash(i, v, 41) * 2 | 0), Math.min(tall, by), wmHash(i, v, 42)]); } L.sort((a, b) => a[1] - b[1]);
    for (const [bx, by, bw, bh, r] of L) { const wall = r < 0.3 ? ['#f0e2c4', '#c0a888'] : r < 0.55 ? ['#c8ccd8', '#8c92a8'] : r < 0.8 ? ['#e0b48c', '#a87a60'] : ['#a4b4d0', '#64749c'], roof = sn ? '#ffffff' : r < 0.35 ? '#e8533c' : r < 0.6 ? '#f4ecd8' : r < 0.85 ? '#dc7a3c' : '#e8eaf2'; g.fillStyle = 'rgba(20,24,44,.55)'; g.fillRect(bx + bw, by - bh + 2, 2, bh); g.fillStyle = wall[0]; g.fillRect(bx, by - bh, bw, bh + 1); g.fillStyle = wall[1]; g.fillRect(bx + bw - 1, by - bh, 1, bh + 1); g.fillStyle = roof; g.fillRect(bx, by - bh - 1, bw, 2); for (let y = by - bh + 2; y < by; y += 2) if (wmHash(bx, y, v) < 0.7) px(bx + (y & 2 ? 0 : 1), y, r < 0.55 ? '#3a3e60' : '#ffe07a'); } }); })));
  S1.farm = [0, 1].map(sn => mk(9, 8, (px, w, h, g) => { g.fillStyle = 'rgba(20,30,40,.45)'; g.fillRect(2, 6, 7, 2); g.fillStyle = '#e8dcc4'; g.fillRect(1, 3, 5, 4); g.fillStyle = sn ? '#fff' : '#d8402c'; g.fillRect(0, 1, 7, 2); g.fillStyle = sn ? '#dfe9f6' : '#ff7a54'; g.fillRect(1, 0, 5, 1); g.fillStyle = '#5a3a34'; g.fillRect(3, 5, 1, 2); }));
  S1.pole = [mk(26, 34, (px, w, h, g) => { g.fillStyle = 'rgba(80,110,160,.45)'; g.fillRect(8, 30, 16, 3); for (let y = 6; y < 31; y++) for (let x = 0; x < 4; x++) px(9 + x, y, ((x + y) >> 2) & 1 ? '#f4f8ff' : x === 3 ? '#a8202c' : '#e8363e'); g.fillStyle = '#ffd24a'; g.fillRect(8, 1, 6, 5); g.fillStyle = '#fff6c0'; g.fillRect(9, 2, 2, 2); g.fillStyle = '#8a4a30'; g.fillRect(15, 22, 10, 9); g.fillStyle = '#fff'; g.fillRect(14, 18, 12, 4); g.fillRect(16, 16, 8, 2); g.fillStyle = '#ffe07a'; g.fillRect(17, 25, 2, 3); g.fillRect(21, 25, 2, 3); })];
  S1.sea = [mk(20, 12, (px, w, h, g) => { g.fillStyle = 'rgba(200,240,255,.7)'; g.fillRect(0, 9, 19, 1); g.fillRect(16, 10, 4, 1); g.fillStyle = '#c8342c'; g.fillRect(2, 7, 15, 2); g.fillStyle = '#8a2028'; g.fillRect(3, 9, 13, 1); ['#ffb03a', '#3aa0e0', '#e8e8f0', '#5cc05a'].forEach((c, i) => { g.fillStyle = c; g.fillRect(6 + i * 2.6 | 0, 5 - (i & 1), 2, 2 + (i & 1)); }); g.fillStyle = '#f4f4f8'; g.fillRect(3, 3, 3, 4); g.fillStyle = '#3a4060'; g.fillRect(4, 4, 1, 1); }),
    mk(18, 11, (px, w, h, g) => { g.fillStyle = '#12326e'; g.fillRect(3, 6, 10, 3); g.fillRect(12, 4, 2, 3); g.fillRect(14, 3, 3, 1); g.fillStyle = '#3f74c4'; g.fillRect(4, 5, 7, 2); g.fillStyle = '#e0f6ff'; g.fillRect(5, 1, 1, 3); g.fillRect(4, 0, 1, 1); g.fillRect(6, 0, 1, 1); g.fillRect(1, 9, 14, 1); }),
    mk(16, 13, (px, w, h, g) => { g.fillStyle = '#7ec4e8'; g.fillRect(1, 9, 14, 3); g.fillStyle = '#e8f6ff'; g.fillRect(3, 5, 9, 5); g.fillRect(5, 1, 4, 5); g.fillStyle = '#a8cce8'; g.fillRect(9, 3, 3, 7); })];
  // clouds: three soft tones, see-through
  S1.cloud = [0, 1, 2].map(i => mk(74, 34, px => { for (let y = 0; y < 34; y++) for (let x = 0; x < 74; x++) { let m = 0; for (let b = 0; b < 7; b++) { const cx = 14 + wmHash(b, i, 61) * 46, cy = 12 + wmHash(b, i, 62) * 11, r = 7 + wmHash(b, i, 63) * 7; m = Math.max(m, 1 - Math.hypot(x - cx, (y - cy) * 1.5) / r); } m += (wn(x * 5 + i * 60, y * 5) - 128) / 900; const b = BAY[(y & 3) * 4 + (x & 3)] / 40; if (m > 0.06 + b * 0.5) px(x, y, m > 0.42 + b ? 'rgba(255,255,255,.72)' : m > 0.2 + b ? 'rgba(238,246,255,.55)' : 'rgba(214,230,248,.4)'); } }));
  return S1;
}

/* ---- loading ---- */
function wmLoad() {
  if (WM.loading) return WM.loading;
  return WM.loading = (async () => {
    const [j, im] = await Promise.all([fetch('geo/world.json').then(r => r.json()), new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = 'geo/world.png'; })]);
    const w = im.naturalWidth, h = im.naturalHeight, n = w * h; WM.W = j.w; WM.H = j.h; WM.rw = w; WM.rh = h; WM.land = new Uint8Array(n); WM.bio = new Uint8Array(n); WM.mt = new Uint8Array(n);
    const c = document.createElement('canvas'), B = 256; c.width = w; c.height = B; const g = c.getContext('2d', { willReadFrequently: true }); // in strips, to stay light on phones
    for (let y = 0; y < h; y += B) { g.clearRect(0, 0, w, B); g.drawImage(im, 0, -y); const rows = Math.min(B, h - y), d = g.getImageData(0, 0, w, rows).data; for (let i = 0, o = y * w; i < rows * w; i++, o++) { WM.land[o] = d[i * 4]; WM.bio[o] = d[i * 4 + 1] >> 4; WM.mt[o] = d[i * 4 + 2]; } if (y % 1024 === 0) await new Promise(q => setTimeout(q, 0)); }
    c.width = 1;
    WM.cities = j.cities.map(q => ({ n: q[0], x: q[1], y: q[2], s: q[3], cap: !!q[4], co: q[5] }));
    // file every line and town under the chunks it touches
    const C = WM.CH, nx = WM.W / C, seg = WM.seg = new Map(), file = (x0, y0, x1, y1, o) => { for (let cy = Math.floor((Math.min(y0, y1) - 3) / C); cy <= Math.floor((Math.max(y0, y1) + 3) / C); cy++) for (let cx = Math.floor((Math.min(x0, x1) - 3) / C); cx <= Math.floor((Math.max(x0, x1) + 3) / C); cx++) { const k = wmMod(cx, nx) + cy * 1000; let a = seg.get(k); if (!a) seg.set(k, a = { r: [], b: [], c: [] }); a[o.t].push(o); } };
    const poly = (a, i, t, v) => { let x = a[i], y = a[i + 1]; for (i += 2; i < a.length; i += 2) { const X = x + a[i], Y = y + a[i + 1]; file(x, y, X, Y, { t, v, x0: x, y0: y, x1: X, y1: Y }); x = X; y = Y; } };
    for (const r of j.rivers) poly(r, 1, 'r', r[0]); for (const b of j.states) poly(b, 0, 'b', 0); for (const b of j.borders) poly(b, 0, 'b', 1);
    for (const c2 of WM.cities) file(c2.x - 24, c2.y - 24, c2.x + 24, c2.y + 24, Object.assign({ t: 'c' }, { c: c2 }));
    WM.spr = wmSprites(); WM.ready = true;
  })().catch(e => { console.warn('World map:', e); WM.loading = null; });
}
const wmAt = (A, x, y) => A[clamp(y >> 1, 0, WM.rh - 1) * WM.rw + wmMod(x >> 1, WM.rw)];
const wmIsLand = (x, y) => wmAt(WM.land, Math.round(x), Math.round(y)) > 127;
function wmLand2(X, Y) { // soft coverage, 0-255
  const fx = X / 2 - 0.5, fy = clamp(Y / 2 - 0.5, 0, WM.rh - 1.01), x0 = Math.floor(fx), y0 = fy | 0, u = fx - x0, v = fy - y0, a = wmMod(x0, WM.rw), b = a + 1 === WM.rw ? 0 : a + 1, r = y0 * WM.rw, s = r + WM.rw, L = WM.land; return (L[r + a] * (1 - u) + L[r + b] * u) * (1 - v) + (L[s + a] * (1 - u) + L[s + b] * u) * v;
}
const WMM = {};
function wmMiniAt(w, h) { const k = w + 'x' + h; if (WMM[k]) return WMM[k]; const c = document.createElement('canvas'); c.width = w; c.height = h; const g = c.getContext('2d'), sx = WM.W / w, sy = 4600 / h; for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { let n = 0; for (let j = 0; j < 3; j++) for (let i = 0; i < 3; i++) if (wmAt(WM.land, (x + (i + .5) / 3) * sx | 0, 180 + (y + (j + .5) / 3) * sy | 0) > 127) n++; g.fillStyle = '#1c56b4'; if (n > 3) { const b = wmAt(WM.bio, (x + .5) * sx | 0, 180 + (y + .5) * sy | 0); g.fillStyle = b >= 8 ? '#e2ecf8' : b === 3 || b === 4 ? '#e6bc6c' : b === 2 || b === 5 ? '#b8c04c' : (x + y) % 2 ? '#4cbc50' : '#38a446'; } g.fillRect(x, y, 1, 1); } return WMM[k] = c; }

/* ---- painting one chunk ---- */
const wmFarm = (X, Y) => wn(X >> 1, (Y >> 1) + 77) / 255; // where the farm country is
function wmField(g, X, Y, ox, oy, sn, b) { // one 18 px square of crops at map px X, Y
  const h = wmHash(X, Y, 3), k = 18, x = X - ox, y = Y - oy, PALS = sn ? [['#dbe5f2', '#bccade'], ['#c9b892', '#a8966e'], ['#eef4fb', '#cbd8ea'], ['#a9b87c', '#8c9c64']] : b === 5 || b === 2 ? [['#e8c455', '#c89c3a'], ['#b8863c', '#94672e'], ['#9cae44', '#7a8f38'], ['#d8b04a', '#b88a34']] : [['#5fc048', '#3c9a3e'], ['#f0c24c', '#c8923a'], ['#a86f36', '#80502a'], ['#8cd050', '#62a842'], ['#2f9a44', '#237c3a'], ['#d8a040', '#b07c30']];
  const P = PALS[h * PALS.length | 0], h2 = wmHash(X, Y, 4), split = h2 < 0.35, edge = sn ? '#93a6bc' : '#256e36';
  g.fillStyle = edge; g.fillRect(x, y, k, k);
  const part = (px, py, w, hh, Q, vert) => { g.fillStyle = Q[0]; g.fillRect(px, py, w, hh); g.fillStyle = Q[1]; if (vert) for (let i = 1; i < w; i += 3) g.fillRect(px + i, py, 1, hh); else for (let i = 1; i < hh; i += 3) g.fillRect(px, py + i, w, 1); };
  if (split) { const Q = PALS[(h * 97 | 0) % PALS.length]; if (h2 < 0.17) { part(x + 1, y + 1, 8, k - 2, P, 1); part(x + 10, y + 1, 7, k - 2, Q, 0); } else { part(x + 1, y + 1, k - 2, 8, P, 0); part(x + 1, y + 10, k - 2, 7, Q, 1); } }
  else if (h2 > 0.88 && !sn) { g.fillStyle = '#7ab04a'; g.fillRect(x + 1, y + 1, k - 2, k - 2); for (let j = 0; j < 16; j++) for (let i = 0; i < 16; i++) { const d = Math.hypot(i - 7.5, j - 7.5); if (d < 7.6) { g.fillStyle = d > 6.4 ? '#1c6a34' : i + j < 12 ? '#3aa04a' : '#2a843e'; g.fillRect(x + 1 + i, y + 1 + j, 1, 1); } } }
  else part(x + 1, y + 1, k - 2, k - 2, P, h2 > 0.6);
}
function wmPaint(cx, cy) {
  const C = WM.CH, cv2 = document.createElement('canvas'); cv2.width = cv2.height = C; const g = cv2.getContext('2d'), ox = cx * C, oy = cy * C, id = g.createImageData(C, C), d = id.data, { rw, rh, bio, mt } = WM, T = WM.spr;
  const mask = new Uint8Array(C * C);
  for (let y = 0, o = 0; y < C; y++) for (let x = 0; x < C; x++, o += 4) {
    const X = ox + x, Y = oy + y, n1 = wn(X, Y), n2 = wn(X * 3 + 91, Y * 3 + 40), L = wmLand2(X, Y) + (n2 - 128) * 0.16, by = BAY[(y & 3) * 4 + (x & 3)]; let c;
    if (L < 127) { // water: foam, shallows, then deeper and deeper
      const i = clamp(Y >> 1, 0, rh - 1) * rw + wmMod(X >> 1, rw), i2 = i + ((X & 1) ? 1 : -1), i3 = clamp((Y >> 1) + ((Y & 1) ? 1 : -1), 0, rh - 1) * rw + wmMod(X >> 1, rw), dv = q => WM.land[q] > 127 ? 0 : mt[q]; const dd = (dv(i) * 2 + dv(i2) + dv(i3)) / 64 + (n1 - 128) / 60;
      if (Y < 520 + (n1 - 128) * 1.4) { const f = n2 + (wn(X >> 1, Y >> 1) - 128) * 0.8 + 90 - Y * 0.3; c = f > 104 ? PACK[f > 180 ? 0 : 1] : f > 88 ? PACK[2] : PACK[3]; } // Arctic pack ice
      else if (L > 96) c = SEA[0]; else { const q = 1 + dd * 0.62 + (by / 16 - 0.5) * 0.8, k = clamp(Math.floor(q), 1, 7); c = SEA[k]; if (k >= 6 && wmHash(X >> 2, Y, 5) < 0.012) c = SEAX[0]; }
    } else {
      mask[y * C + x] = 1; const jx = X + ((n2 - 128) >> 4), jy = Y + ((n1 - 128) >> 4), i = clamp(jy >> 1, 0, rh - 1) * rw + wmMod(jx >> 1, rw), B = BIO[bio[i]] || BIO[bio[clamp(Y >> 1, 0, rh - 1) * rw + wmMod(X >> 1, rw)]] || BIO[7]; let P = B.rgb;
      const v = n1 + (by - 8) * 3; if (B.thaw && wn((X >> 1) + 60, (Y >> 1) + 9) + (n2 - 128) * 0.35 < 118) P = THAW; else if (B.frost && wn((X >> 1) + 20, Y >> 1) > 200) P = BIO[8].rgb;
      c = v < 76 ? P[1] : v > 186 ? P[2] : P[0]; if (v > 222 && n2 > 150) c = P[3];
      if (B.dune && wmMod(Y + (wn(X, Y >> 1) >> 4), 11) === 0 && n2 > 120) c = P[1]; if (B.dune && wn((X >> 1) + 128, (Y >> 1) + 30) > 212) c = P[3];
      if (B.ice && wmMod(X + (n1 >> 2), 53) === 0) c = P[3];
      const r = wmHash(X, Y, 1); if (r < 0.02) c = P[2]; else if (r > 0.98) c = P[1];
      if (L < 146) c = P === BIO[9].rgb || P === BIO[10].rgb ? [150, 176, 208] : [240, 214, 146]; // beach
    }
    d[o] = c[0]; d[o + 1] = c[1]; d[o + 2] = c[2]; d[o + 3] = 255;
  }
  g.putImageData(id, 0, 0);
  const land = (X, Y) => wmLand2(X, Y) > 150, B0 = (X, Y) => BIO[wmAt(bio, X, Y)] || null, M0 = (X, Y) => wmAt(WM.land, X, Y) > 127 ? wmAt(mt, X, Y) : 0;
  const S0 = WM.seg.get(wmMod(cx, WM.W / C) + cy * 1000) || { r: [], b: [], c: [] }, wx = cx * C - wmMod(cx, WM.W / C) * C; // wx: shift for the second time round the globe
  const thaw = (X, Y) => wn((X >> 1) + 60, (Y >> 1) + 9) < 118;
  // farm country
  const isField = (X, Y) => { const b = B0(X + 9, Y + 9); return b && b.farm && wmFarm(X, Y) > 1 - b.farm && M0(X + 9, Y + 9) < 60 && land(X, Y) && land(X + 17, Y) && land(X, Y + 17) && land(X + 17, Y + 17) && wmHash(X, Y, 8) < 0.93; };
  for (let Y = Math.floor(oy / 18) * 18; Y < oy + C; Y += 18) for (let X = Math.floor(ox / 18) * 18; X < ox + C; X += 18) if (isField(X, Y)) { const b = B0(X + 9, Y + 9); wmField(g, X, Y, ox, oy, b.thaw && !thaw(X + 9, Y + 9), wmAt(bio, X + 9, Y + 9)); }
  // rivers, then borders: stepped pixel lines, only on land
  const line = (s, w, col, dy = 0) => { const x0 = s.x0 + wx - ox, y0 = s.y0 - oy, x1 = s.x1 + wx - ox, y1 = s.y1 - oy, n = Math.max(1, Math.ceil(Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0)))); g.fillStyle = col; for (let i = 0; i <= n; i++) { const wob = w > 1 ? (wn((s.x0 + (x1 - x0) * i / n) * 4, (s.y0 + (y1 - y0) * i / n) * 4) - 128) / 60 : 0, x = Math.round(x0 + (x1 - x0) * i / n + wob), y = Math.round(y0 + (y1 - y0) * i / n + wob) + dy; if (x > -w && y > -w && x < C && y < C && mask[clamp(y, 0, C - 1) * C + clamp(x, 0, C - 1)]) g.fillRect(x, y, w, w); } };
  for (const s of S0.r) line(s, s.v ? 4 : 3, '#1f5cb8'); for (const s of S0.r) line(s, s.v ? 3 : 2, '#3f97ea'); for (const s of S0.r) if (s.v) line(s, 1, '#8fd0fa');
  for (const s of S0.b) line(s, 1, 'rgba(48,34,30,.85)', 1); for (const s of S0.b) line(s, 1, s.v ? '#fff6dc' : '#f0dcb0');
  // things that stand up, back to front
  const ob = [], add = (im, X, Y) => { if (im && X + im.width / 2 > ox && X - im.width / 2 < ox + C && Y > oy && Y - im.height < oy + C) ob.push([Y, im, Math.round(X - im.width / 2 - ox), Math.round(Y - im.height - oy)]); };
  const near = []; for (const { c } of S0.c) near.push([c.x + wx, c.y, c]);
  const nearCity = (X, Y, r) => near.some(q => Math.abs(q[0] - X) < r + q[2].s * 5 && Math.abs(q[1] - Y) < r + q[2].s * 4);
  for (let j = Math.floor((oy - 8) / 13); j <= (oy + C + 40) / 13; j++) for (let i = Math.floor((ox - 24) / 13); i <= (ox + C + 24) / 13; i++) { const X = Math.round(i * 13 + wmHash(i, j, 30) * 10), Y = Math.round(j * 13 + wmHash(i, j, 31) * 9), m = M0(X, Y - 4); if (m < 40 || !land(X - 5, Y) || !land(X + 5, Y)) continue; const b = B0(X, Y); if (!b || nearCity(X, Y, 9) || wmHash(i, j, 32) > (0.1 + m / 620) * (0.35 + wn(X + 77, Y + 150) / 150)) continue; const hi = b.m === 'snow' && wmAt(bio, X, Y) >= 10, h3 = wmHash(i, j, 33), big = hi ? clamp((h3 * 8) | 0, 1, 7) : h3 > 0.9 ? 4 + (h3 * 40 & 1) : (h3 * 4.4) | 0, k = b.m === 'grey' && wn(X + 30, Y) > 160 ? 'brown' : b.m === 'snow' && b.thaw && h3 < 0.55 ? 'grey' : b.m; add(T['m_' + k][big], X, Y + 3); }
  const den = (X, Y) => 0.45 + wn(X + 140, Y + 61) / 230;
  for (let j = Math.floor(oy / 6); j <= (oy + C + 14) / 6; j++) for (let i = Math.floor((ox - 8) / 6); i <= (ox + C + 8) / 6; i++) {
    const X = Math.round(i * 6 + wmHash(i, j, 20) * 6), Y = Math.round(j * 6 + wmHash(i, j, 21) * 6), b = B0(X, Y); if (!b || !b.t.length) continue;
    const m = M0(X, Y), fX = Math.floor(X / 18) * 18, fY = Math.floor((Y - 2) / 18) * 18; if (wmHash(i, j, 22) > b.d * den(X, Y) * (m > 90 ? 0.8 : 1) || !land(X - 2, Y) || !land(X + 2, Y) || isField(fX, fY) || nearCity(X, Y, 5)) continue;
    let tot = 0; for (const q of b.t) tot += q[1]; let r = wmHash(i, j, 23) * tot, k = b.t[0][0]; for (const q of b.t) { r -= q[1]; if (r < 0) { k = q[0]; break; } }
    if (b.thaw && thaw(X, Y) && k !== 'bare') k = k === 'oaksnow' ? 'olive' : 'pine'; if (k === 'oak' && wn(X + 10, Y + 200) > 196) k = 'orange';
    const A = T[k]; add(A[wmHash(i, j, 24) * A.length | 0], X, Y + 2);
  }
  for (let j = Math.floor(oy / 54); j <= (oy + C + 10) / 54; j++) for (let i = Math.floor((ox - 8) / 54); i <= (ox + C + 8) / 54; i++) { const X = Math.round(i * 54 + 8 + wmHash(i, j, 50) * 38), Y = Math.round(j * 54 + 8 + wmHash(i, j, 51) * 38), b = B0(X, Y); if (b && b.farm > 0.1 && land(X, Y) && M0(X, Y) < 60 && wmHash(i, j, 52) < 0.5) add(T.farm[b.thaw && !thaw(X, Y) ? 1 : 0], X, Y); }
  for (const [X, Y, c] of near) { const b = B0(X, Y); add(T.city[c.s - 1][b && b.m === 'snow' ? 1 : 0][(X + Y) % 3 | 0], X, Y + 8 + c.s * 3); }
  for (let j = Math.floor(oy / 96); j <= (oy + C + 14) / 96; j++) for (let i = Math.floor((ox - 12) / 96); i <= (ox + C + 12) / 96; i++) { if (wmHash(i, j, 90) > 0.4) continue; const X = Math.round(i * 96 + 10 + wmHash(i, j, 91) * 76), Y = Math.round(j * 96 + 10 + wmHash(i, j, 92) * 76); if (wmAt(WM.land, X, Y) || wmAt(mt, X, Y) < 96) continue; add(T.sea[Y < 900 || Y > 4300 ? 2 : wmHash(i, j, 93) < 0.6 ? 0 : 1], X, Y); }
  { const [px, py] = wmXY(83, 0); add(T.pole[0], px + wx, py + 10); }
  ob.sort((a, b) => a[0] - b[0]); for (const [, im, x, y] of ob) g.drawImage(im, x, y);
  return cv2;
}
const WMB = { n: 0 };
function wmChunk(cx, cy, force) { // painted when first needed; a couple per frame
  const k = cx * 1000 + cy; let e = WM.chunks.get(k); if (e) { e.t = S.t; return e.c; } if (!force && WMB.n <= 0) return null; WMB.n--; e = { c: wmPaint(cx, cy), t: S.t }; WM.chunks.set(k, e);
  if (WM.chunks.size > 90) { let old = null, ok = null; for (const [q, v] of WM.chunks) if (!old || v.t < old.t) { old = v; ok = q; } if (old.t < S.t - 1) { old.c.width = 0; WM.chunks.delete(ok); } } return e.c;
}
function wmDraw(g, camX, camY, vw, vh, budget = 2, all = false) { // the map with (camX, camY) in the middle of vw x vh
  const C = WM.CH, x0 = Math.round(camX - vw / 2), y0 = Math.round(camY - vh / 2); WMB.n = budget; g.fillStyle = '#184da6'; g.fillRect(0, 0, vw, vh);
  const a = Math.floor(x0 / C), b = Math.floor((x0 + vw) / C), c0 = Math.floor(y0 / C), c1 = Math.floor((y0 + vh) / C), L = []; for (let cy = c0; cy <= c1; cy++) for (let cx = a; cx <= b; cx++) L.push([cx, cy]);
  const mx = (a + b) / 2, m2 = (c0 + c1) / 2; L.sort((p, q) => Math.hypot(p[0] - mx, p[1] - m2) - Math.hypot(q[0] - mx, q[1] - m2));
  for (const [cx, cy] of L) { if (cy < 0 || cy * C >= WM.H) { g.fillStyle = cy < 0 ? '#eaf4fd' : '#133f90'; g.fillRect(cx * C - x0, cy * C - y0, C, C); continue; } const c = wmChunk(cx, cy, all); if (c) g.drawImage(c, cx * C - x0, cy * C - y0); }
}
