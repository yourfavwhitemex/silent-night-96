/* SILENT NIGHT '96 - lettering and the flight panel
   Chunky gradient letters, bevelled navy boxes, the segmented time bar and the little map, shared by every screen. */
const F57 = {
  A: '0E1111111F1111', B: '1E11111E11111E', C: '0E11101010110E', D: '1E11111111111E', E: '1F10101E10101F', F: '1F10101E101010', G: '0E11101711110F', H: '1111111F111111', I: '07020202020207', J: '01010101110E00', K: '11121418141211', L: '1010101010101F', M: '111B1515111111',
  N: '11191513111111', O: '0E11111111110E', P: '1E11111E101010', Q: '0E11111115120D', R: '1E11111E141211', S: '0F10100E01011E', T: '1F040404040404', U: '1111111111110E', V: '11111111110A04', W: '111111151 51B11'.replace(' ', ''), X: '11110A040A1111', Y: '11110A04040404', Z: '1F01020408101F',
  0: '0E11131519110E', 1: '02060202020207', 2: '0E11010204081F', 3: '1E01010E01011E', 4: '02060A121F0202', 5: '1F101E0101110E', 6: '0E10101E11110E', 7: '1F010204080808', 8: '0E11110E11110E', 9: '0E11110F01010E', "'": '03030100000000', '.': '00000000000303', '-': '0000000F000000', '!': '02020202020002', '/': '01010204081010', ',': '00000000030301', '&': '08140815120D00', ':': '00030300030300', '+': '0004041F040400', '(': '01020202020201', ')': '02010101010102',
};
F57.J = '0101010101110E';
const F57W = ch => ch === ' ' ? 3 : 'I1!'.includes(ch) ? 3 : "'.,:".includes(ch) ? 2 : '()'.includes(ch) ? 2 : ch === '-' ? 4 : 5;
const GRAD = { gold: ['#fffbe0', '#fff0a4', '#ffdc5c', '#ffc040', '#ff9c30', '#e87024', '#b84a20', '#8a3018'], ice: ['#ffffff', '#f0f8ff', '#d2ebff', '#a8d8ff', '#7cbcf4', '#5698dc', '#3c74ba', '#2a5490'], green: ['#f4ffd8', '#d4ff9a', '#a4f466', '#6fe04c', '#46c044', '#2a9a3e', '#1c7638', '#125430'], red: ['#ffe8dc', '#ffb8a0', '#ff8470', '#fa5050', '#e2323c', '#b81f34', '#8a142c', '#5c0c24'], snow: ['#ffffff', '#ffffff', '#f2f8ff', '#dcecfc', '#bcd6f4', '#90b4e2', '#6688c4', '#445c9c'] };
const BIGC = new Map();
// bold 5x7 letters; rows: which font row each output row shows (tall = 11 rows); up: smooth doubling (Scale2x), once or twice
function bigText(s, { grad = 'gold', rows = null, up = 0, out = '#120c1c', drop = 1, track = 1 } = {}) {
  s = String(s).toUpperCase(); const key = [s, grad, rows ? rows.length : 7, up, out, drop, track].join('|'); let c = BIGC.get(key); if (c) return c;
  const R7 = rows || [0, 1, 2, 3, 4, 5, 6], bold = rows || up ? 1 : 0; let w = 0; for (const ch of s) w += F57W(ch) + bold + track; w -= track; let h = R7.length, W2 = Math.max(1, w), m = new Uint8Array(W2 * h), x0 = 0;
  for (const ch of s) { const cw = F57W(ch), g = F57[ch]; if (g) for (let y = 0; y < h; y++) { const r = parseInt(g.slice(R7[y] * 2, R7[y] * 2 + 2), 16); for (let x = 0; x < cw; x++) if (r >> (cw - 1 - x) & 1) { m[y * W2 + x0 + x] = 1; if (bold) m[y * W2 + x0 + x + 1] = 1; } } x0 += cw + bold + track; }
  for (let u = 0; u < up; u++) { const n = new Uint8Array(W2 * h * 4), at = (x, y) => x < 0 || y < 0 || x >= W2 || y >= h ? 0 : m[y * W2 + x]; for (let y = 0; y < h; y++) for (let x = 0; x < W2; x++) { const p = at(x, y), a = at(x, y - 1), b = at(x + 1, y), cc = at(x - 1, y), d = at(x, y + 1); let e0 = p, e1 = p, e2 = p, e3 = p; if (cc === a && cc !== d && a !== b) e0 = a; if (a === b && a !== cc && b !== d) e1 = b; if (d === cc && d !== b && cc !== a) e2 = cc; if (b === d && b !== a && d !== cc) e3 = d; const o = y * 2 * W2 * 2 + x * 2; n[o] = e0; n[o + 1] = e1; n[o + W2 * 2] = e2; n[o + W2 * 2 + 1] = e3; } m = n; W2 *= 2; h *= 2; }
  const pad = up ? 1 + up : 1, dr = drop * (up || 1); c = document.createElement('canvas'); c.width = W2 + pad * 2; c.height = h + pad * 2 + dr; const g = c.getContext('2d'), G = GRAD[grad] || [grad, grad, grad, grad, grad, grad, grad, grad];
  g.fillStyle = out; for (let y = 0; y < h; y++) for (let x = 0; x < W2; x++) if (m[y * W2 + x]) g.fillRect(x, y, pad * 2 + 1, pad * 2 + 1 + dr);
  for (let y = 0; y < h; y++) for (let x = 0; x < W2; x++) if (m[y * W2 + x]) { const top = !y || !m[(y - 1) * W2 + x]; g.fillStyle = up && top ? '#ffffff' : G[clamp(Math.floor((y + ((x & 1) && (y & 1) ? 0.4 : 0)) / h * 8), 0, 7)]; g.fillRect(x + pad, y + pad, 1, 1); }
  if (BIGC.size > 160) BIGC.clear(); BIGC.set(key, c); return c;
}
const TALL = [0, 0, 1, 2, 2, 3, 3, 4, 5, 6, 6];
const big = (s, x, y, o) => { const c = bigText(s, o); ctx.drawImage(c, Math.round(x), Math.round(y)); return c.width; };
const bigC = (s, cx, y, o) => { const c = bigText(s, o); ctx.drawImage(c, Math.round(cx - c.width / 2), Math.round(y)); return c.width; };
function bigFit(s, cx, y, maxW, grad) { // the tallest lettering that fits
  for (const o of [{ grad, rows: TALL, up: 1 }, { grad, rows: TALL }, { grad }]) { const c = bigText(s, o); if (c.width <= maxW || !o.rows) { ctx.drawImage(c, Math.round(cx - c.width / 2), Math.round(y)); return c.height; } }
}
// a bevelled navy box
function box(x, y, w, h, { face = '#10163c', hi = '#6f80c8', mid = '#3f4c92', lo = '#1c2456' } = {}) {
  x = Math.round(x); y = Math.round(y); w = Math.round(w); h = Math.round(h); const f = (c, a, b, d, e) => { ctx.fillStyle = c; ctx.fillRect(a, b, d, e); };
  f('#070a1c', x, y, w, h); f(mid, x + 1, y + 1, w - 2, h - 2); f(hi, x + 1, y + 1, w - 2, 1); f(hi, x + 1, y + 1, 1, h - 2); f(lo, x + 1, y + h - 2, w - 2, 1); f(lo, x + w - 2, y + 1, 1, h - 2); f('#0a0e2a', x + 3, y + 3, w - 6, h - 6); f(face, x + 4, y + 4, w - 7, h - 7);
}
function inset(x, y, w, h, face = '#0a0e2a') { ctx.fillStyle = '#5a6ab4'; ctx.fillRect(x, y, w, h); ctx.fillStyle = '#1a2252'; ctx.fillRect(x, y, w - 1, h - 1); ctx.fillStyle = face; ctx.fillRect(x + 1, y + 1, w - 2, h - 2); }
const PANEL_H = 48;
const panelOn = () => (S.mode === 'play' || S.mode === 'pause' || S.mode === 'fly' || S.mode === 'clear');
function timeBar(x, y, w, k, col) { // green blocks that run out
  inset(x, y, w, 7, '#060818'); const n = Math.floor((w - 3) / 4), on = Math.ceil(clamp(k, 0, 1) * n), low = k < 0.25 && Math.floor(S.t * 4) % 2, C = k < 0.25 ? ['#ff8a70', '#e0342c', '#8c1c20'] : k < 0.5 ? ['#ffe88a', '#f0b02c', '#a0661c'] : ['#b8ff8c', '#48d03c', '#1f8a30'];
  for (let i = 0; i < on; i++) { const X = x + 2 + i * 4; ctx.fillStyle = low ? '#ffffff' : C[1]; ctx.fillRect(X, y + 2, 3, 3); ctx.fillStyle = C[0]; ctx.fillRect(X, y + 2, 3, 1); ctx.fillStyle = C[2]; ctx.fillRect(X, y + 4, 3, 1); }
}
// q: { time 0-1, head, name, grad, rows: [[label, value, color]], hp, map(x, y, w, h) }
function drawFlightPanel(q, slide = 0) {
  const h = PANEL_H, y = Math.round(VH - SAFE.b - h + slide * (h + SAFE.b)), x0 = SAFE.l, w = VW - SAFE.l - SAFE.r;
  ctx.fillStyle = '#2a3470'; ctx.fillRect(0, y, VW, h + SAFE.b); ctx.fillStyle = '#070a1c'; ctx.fillRect(0, y, VW, 1); ctx.fillStyle = '#7f90d8'; ctx.fillRect(0, y + 1, VW, 1); ctx.fillStyle = '#4a589e'; ctx.fillRect(0, y + 2, VW, 1); ctx.fillStyle = '#1a2252'; ctx.fillRect(0, y + h - 1, VW, 1);
  for (const [a, b] of [[x0 + 2, y + 5], [x0 + w - 4, y + 5]]) { ctx.fillStyle = '#9aa8e8'; ctx.fillRect(a, b, 2, 2); ctx.fillStyle = '#141a44'; ctx.fillRect(a + 1, b + 1, 1, 1); }
  text('TIME', x0 + 7, y + 6, '#8ad4ff'); timeBar(x0 + 25, y + 5, w - 32, q.time);
  const mw = q.map ? 52 : 0, sw = w < 270 ? 66 : 74, yy = y + 14, hh = h - 16, lw = w - mw - sw - 8, nx = x0 + 3;
  inset(nx, yy, lw, hh); text(q.head, nx + 4, yy + 4, q.headCol || '#8ad4ff');
  { const o = { grad: q.grad || 'gold', rows: TALL }; let nm = q.name, c = bigText(nm, o); if (c.width > lw - 6) c = bigText(nm, { grad: o.grad }); while (c.width > lw - 6 && nm.length > 3) { nm = nm.slice(0, -1).trim(); c = bigText(nm + '.', { grad: o.grad }); } ctx.drawImage(c, nx + 3, yy + 11 + (c.height < 13 ? 3 : 0)); }
  const sx = nx + lw + 1; inset(sx, yy, sw, hh); q.rows.forEach(([a, b, c], i) => { text(a, sx + 3, yy + 3 + i * 7, '#8ad4ff', 1, null); text(b, sx + sw - 3 - textW(String(b)), yy + 3 + i * 7, c || '#ffffff', 1, null); });
  if (q.hp !== undefined) for (let i = 0; i < q.maxhp; i++) heart(sx + 3 + i * Math.min(8, (sw - 6) / q.maxhp), yy + 3 + q.rows.length * 7, i < q.hp ? '#ff3a4a' : '#3a2a4a');
  if (q.map) { const mx = sx + sw + 1; inset(mx, yy, w - (mx - x0) - 3, hh, '#0a1440'); q.map(mx + 1, yy + 1, w - (mx - x0) - 5, hh - 2); }
}
// the panel while flying over a town
let MINIG = null, MINIK = '';
function townPanel(slide) {
  const tg = houses.filter(h => h.target && !h.done).sort((a, b) => dist(a, P) - dist(b, P))[0], st = tg && tg.st ? tg.st : '';
  const B = S.boss, head = B ? 'BOSS' : tg ? (tg === MINE ? 'DELIVER HOME' : 'DELIVER TO') + '  ' + Math.round(dist(tg, P) / 10) + 'M' : 'ALL DELIVERED', name = B ? (B.final ? 'KRAMPUS' : 'IRON BLIMP') : tg ? (tg === MINE ? 'YOUR HOUSE' : st || 'GREEN HOUSE') : R.city || R.name;
  drawFlightPanel({ time: S.time / Math.max(1, (S.nightStart || {}).time0 || 60), head, name, grad: B ? 'red' : tg ? 'gold' : 'green', hp: P.hp, maxhp: P.maxhp, rows: [['SCORE', String(S.score).padStart(6, '0')], ['GIFTS', (S.targets - S.left) + '/' + S.targets, '#8dff7a'], ['COOKIES', S.cookies, '#ffdc8a']],
    map: (x, y, w, h) => { const k = R.name + OSM.on + w + h; if (k !== MINIK || !MINIG) { MINIK = k; MINIG = document.createElement('canvas'); MINIG.width = w; MINIG.height = h; const g = MINIG.getContext('2d'); g.imageSmoothingEnabled = true; g.drawImage(ground, 0, WS * (1 - h / w) / 2, WS, WS * h / w, 0, 0, w, h); }
      ctx.drawImage(MINIG, x, y); const s = w / WS, off = (WS - h / s) / 2, dot = (X, Y, c, r = 1) => { const a = clamp(Math.round(x + X * s), x, x + w - 2), b = clamp(Math.round(y + (Y - off) * s), y, y + h - 2); ctx.fillStyle = '#070a1c'; ctx.fillRect(a - 1, b - 1, r + 2, r + 2); ctx.fillStyle = c; ctx.fillRect(a, b, r, r); };
      for (const q of houses) if (q.target && !q.done) dot(q.x, q.y, q === MINE ? '#ffdc5c' : '#5cff7a', 2); if (B) dot(B.x, B.y, '#ff4a4a', 2); if (Math.floor(S.t * 5) % 3) dot(P.x, P.y, '#ffffff', 2); } }, slide);
}
// a chunky push button
function btnBox(b, label, bg, col = '#ffffff', big1 = false) {
  const x = Math.round(b.x), y = Math.round(b.y), w = Math.round(b.w), h = Math.round(b.h), q = hx(bg.length === 7 ? bg : '#2a3a8a'), sh = (k, a = 0) => `rgb(${clamp(q[0] * k + a, 0, 255) | 0},${clamp(q[1] * k + a, 0, 255) | 0},${clamp(q[2] * k + a, 0, 255) | 0})`;
  ctx.fillStyle = '#070a1c'; ctx.fillRect(x - 1, y - 1, w + 2, h + 3); ctx.fillStyle = sh(0.55); ctx.fillRect(x, y, w, h + 1); ctx.fillStyle = sh(1); ctx.fillRect(x, y, w, h - 1); ctx.fillStyle = sh(1.2, 60); ctx.fillRect(x, y, w, 1); ctx.fillStyle = sh(1.1, 24); ctx.fillRect(x, y + 1, w, 1);
  if (big1) bigC(label, x + w / 2, y + Math.round((h - 11) / 2), { grad: 'snow' }); else textC(label, x + w / 2, y + Math.round((h - 6) / 2), col, 1, 'rgba(8,10,34,.75)');
}
/* ---- the title: the logo over the real map around your town ---- */
let LOGO = null, TM = { t: 0 };
function snowLogo(s, grad, up) { // letters with snow lying on top
  const src = bigText(s, { grad, up, drop: 2, out: '#0c1030' }), c = document.createElement('canvas'); c.width = src.width; c.height = src.height + 3; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(src, 0, 3); const id = g.getImageData(0, 0, c.width, c.height), d = id.data, W2 = c.width, F = (x, y) => { const o = (y * W2 + x) * 4; return d[o + 3] > 0 && !(d[o] === 12 && d[o + 1] === 16 && d[o + 2] === 48); }, set = [];
  const lim = c.height * 0.62; for (let y = 3; y < lim; y++) for (let x = 0; x < W2; x++) if (F(x, y) && !F(x, y - 1)) { const n = 2 + Math.round(wmHash(x >> 1, y >> 2, 4) * up * 1.6); for (let k = -2; k < n; k++) set.push([x, y + k, k < n - 1 ? 0 : 1]); }
  for (const [x, y, e] of set) { g.fillStyle = e ? '#a9c6ee' : '#ffffff'; g.fillRect(x, y, 1, 1); } return c;
}
function titleMap() {
  const dt = S.lastDt || 0.016, [hx0, hy0] = flyXY(HOME), k = TM.t = TM.t + dt * 0.09, R1 = 190, x = hx0 + Math.sin(k) * R1, y = clamp(hy0 + (1 - Math.cos(k)) * R1 * 0.55 - R1 * 0.3, 200, WM.H - 340), h = Math.atan2(Math.sin(k) * 0.55, Math.cos(k)), low = VH < 330;
  wmDraw(ctx, x, y, VW, VH, 2); const X = VW / 2 + (low ? VW * 0.3 : 0), Y = low ? VH * 0.42 : Math.round((SAFE.t + 96 + VH - SAFE.b - 176) / 2) + 6, a = h - Math.PI / 2;
  if (flySh.width !== 120 * HD) flySh.width = flySh.height = 120 * HD; const g = flySh.getContext('2d'); g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-over'; g.clearRect(0, 0, flySh.width, flySh.height); g.setTransform(HD, 0, 0, HD, 0, 0); if (TEAM.im) drawTeam(g, a, 60, 60, 0.9, Math.floor(S.t * 9)); g.globalCompositeOperation = 'source-in'; g.fillStyle = '#0a1030'; g.fillRect(0, 0, 120, 120);
  ctx.globalAlpha = 0.38; ctx.drawImage(flySh, rp(X - 46), rp(Y - 34), 120, 120); ctx.globalAlpha = 1; if (TEAM.im) drawTeam(ctx, a, X, Y + Math.sin(S.t * 3) * 2, 0.95, Math.floor(S.t * 9));
  for (let i = 0; i < 40; i++) { const f = snow[i % snow.length]; ctx.globalAlpha = 0.9; ctx.fillStyle = '#fff'; const q = i % 4 ? 1 : 2; ctx.fillRect(Math.round(wmMod(f.x * VW + Math.sin(S.t + i) * 5, VW)), Math.round(wmMod(f.y * VH + S.t * (14 + i % 5 * 6), VH)), q, q); } ctx.globalAlpha = 1;
}
function drawTitle() {
  const low = VH < 330, up = low && VW < 400 ? 1 : 2, bot = VH - SAFE.b, key = up + '|' + low; if (!LOGO || LOGO.key !== key) LOGO = { key, a: snowLogo('SILENT', 'ice', up), b: snowLogo("NIGHT '96", 'red', up) };
  const T0 = SAFE.t + (low ? 14 : Math.round(VH * 0.045) + 8), dots = '...'.slice(0, 1 + Math.floor(S.t * 3) % 3); let y = T0; textC('A MEXGAMING GAME', VW / 2, y - 8, '#ffe9a0');
  if (low) { const w = LOGO.a.width + 8 + LOGO.b.width, x = Math.round(VW / 2 - w / 2); ctx.drawImage(LOGO.a, x, y); ctx.drawImage(LOGO.b, x + LOGO.a.width + 8, y); y += LOGO.a.height + 2; } else { ctx.drawImage(LOGO.a, Math.round(VW / 2 - LOGO.a.width / 2), y); y += LOGO.a.height - 3; ctx.drawImage(LOGO.b, Math.round(VW / 2 - LOGO.b.width / 2), y); y += LOGO.b.height + 3; }
  const ev = eveInfo(); btns.eve = null; if (ev.isEve) { btns.eve = { x: Math.round(VW / 2 - 80), y, w: 160, h: 16 }; btnBox(btns.eve, "PLAY SANTA'S REAL NIGHT: X2 POINTS", Math.floor(S.t * 3) % 2 ? '#c8862a' : '#a86a1c'); } else textC(ev.isXmas ? 'MERRY CHRISTMAS!' : 'CHRISTMAS EVE IN ' + ev.days + (ev.days === 1 ? ' DAY' : ' DAYS'), VW / 2, y, '#ffffff');
  // where the run starts: found by itself, nothing to choose
  const pw = Math.min(VW - 12, 270), px = Math.round(VW / 2 - pw / 2), ph = 50, py = bot - 92 - ph - (low ? -4 : 8), mw = 56, tx = px + mw + 10, tw = pw - mw - 16; box(px, py, pw, ph); inset(px + 6, py + 7, mw - 2, 36, '#0a1440');
  if (WM.ready) { ctx.drawImage(wmMiniAt(mw - 4, 34), px + 7, py + 8); const [mx, my] = flyXY(HOME), dx = clamp(Math.round(px + 7 + wmMod(mx, WM.W) / WM.W * (mw - 4)), px + 8, px + mw - 1), dy = clamp(Math.round(py + 8 + (my - 180) / 4600 * 34), py + 9, py + 38), q = (S.t * 0.8) % 1; ctx.strokeStyle = '#ffffff'; ctx.lineWidth = 1; ctx.globalAlpha = 1 - q; ctx.beginPath(); ctx.arc(dx + 1, dy + 1, 2 + q * 8, 0, TAU); ctx.stroke(); ctx.globalAlpha = 1; ctx.fillStyle = '#070a1c'; ctx.fillRect(dx - 1, dy - 1, 4, 4); ctx.fillStyle = '#ff4a4a'; ctx.fillRect(dx, dy, 2, 2); }
  btns.loc = null; btns.mapRetry = null; const finding = LOC.state === 'asking' || LOC.state === 'idle', name = finding ? 'FINDING YOU' + dots : HOME.pole ? 'NORTH POLE' : HOME.name;
  text(finding ? 'ONE MOMENT' : 'TONIGHT STARTS IN' + (!HOME.pole && W.live && R === HOME ? '  ' + W.temp + 'F' : ''), tx, py + 8, '#8ad4ff'); { let c = bigText(name, { grad: 'gold', rows: TALL }); if (c.width > tw) c = bigText(name, { grad: 'gold' }); ctx.save(); ctx.beginPath(); ctx.rect(tx - 2, py, tw + 2, ph); ctx.clip(); ctx.drawImage(c, tx - 1, py + 16 + (c.height < 13 ? 2 : 0)); ctx.restore(); }
  const line = (l, i, col, tap) => { while (textW(l) > tw && l.includes(' ')) l = l.slice(0, l.lastIndexOf(' ')); text(l, tx, py + 32 + i * 8, col); return tap ? { x: tx - 3, y: py + 29 + i * 8, w: textW(l) + 6, h: 11 } : null; }; let framed = false; try { framed = window.self !== window.top; } catch (e) { framed = true; }
  if (!finding) { if (HOME.pole) btns.loc = line(LOC.why || 'TAP HERE TO START AT HOME', 0, '#ffffff', 1), line('THEN AROUND THE WORLD', 1, '#8a9ce0');
    else if (OSM.on && R === HOME) { line(MINE ? 'YOUR REAL STREETS + YOUR HOUSE' : 'YOUR REAL STREETS', 0, '#8dff7a'); line('(C) OPENSTREETMAP CONTRIBUTORS', 1, '#8a9ce0'); }
    else { if (framed) line('REAL STREETS LOAD ON THE SITE', 0, '#ffc060'); else if (OSM.state === 'loading') line('LOADING YOUR REAL STREETS' + dots, 0, '#ffdc5c'); else if (OSM.state === 'failed') btns.mapRetry = line(OSM.err === 'data' ? 'MAP DATA ERROR - TAP TO RETRY' : 'MAP SERVERS BUSY - TAP TO RETRY', 0, '#ffc060', 1); else if (OSM.state === 'ready') btns.mapRetry = line('NO STREETS MAPPED - TAP TO RETRY', 0, '#ffc060', 1); line('THEN AROUND THE WORLD', 1, '#8a9ce0'); } }
  // start
  const pl = S.wait ? 'FINDING YOU' + dots : touchUI() ? 'TAP TO FLY' : document.hasFocus() ? 'PRESS SPACE TO FLY' : 'CLICK TO FLY', o = { grad: S.wait ? 'green' : 'ice', rows: TALL }, c = bigText(pl, o), sy = bot - 86; btns.play = { x: Math.round(VW / 2 - c.width / 2) - 4, y: sy - 2, w: c.width + 8, h: 17 };
  if (S.wait || !touchUI() || Math.floor(S.t * 2) % 4) ctx.drawImage(c, Math.round(VW / 2 - c.width / 2), sy); if (S.wait) textC(touchUI() ? 'TAP AGAIN TO START NOW' : 'SPACE AGAIN TO START NOW', VW / 2, sy + 15, '#ffffff'); else if (!touchUI() && !low) textC('ARROWS FLY  SPACE DROP  SHIFT BOOST  Q LOOP  F FLARE', VW / 2, py - 10, '#ffffff');
  ctx.fillStyle = 'rgba(7,10,28,.72)'; ctx.fillRect(0, bot - 41, VW, 41 + SAFE.b); textC('BEST ' + S.best + (S.bestEve ? '   REAL NIGHT BEST ' + S.bestEve : ''), VW / 2, bot - 37, '#ffdc5c');
  textC('WORLD MAP: NATURAL EARTH    WEATHER: OPEN-METEO.COM', VW / 2, bot - 28, '#8a9ce0'); textC('SOUND: HAP 8-BIT PACK, WEATHER ELEMENTS (CC BY 4.0)', VW / 2, bot - 20, '#8a9ce0'); textC('STACKS: SPRITE-STACKING (D. WHITE, MIT)', VW / 2, bot - 12, '#8a9ce0');
  progMenu();
}
