/* SILENT NIGHT '96 - flying the world map
   Between two stops Santa steers across the real Earth (worldmap.js). Push the stick where you want to go. Towns on the way
   are waiting for a present, rockets come up from the ground, and the sun is coming up behind you. */
const FLY = { on: false, x: 0, y: 0, h: 0, gifts: [], fx: [], mis: [], fl: [], seen: new Set() };
const flyShown = () => S.mode === 'fly' || (S.mode === 'pause' && S.pFrom === 'fly');
const resumeGame = () => { S.mode = S.pFrom || 'play'; S.pFrom = null; };
const pauseGame = () => { if (S.mode === 'play' || S.mode === 'fly') { S.pFrom = S.mode; S.mode = 'pause'; } };
const flyXY = r => r.pole ? (([x, y]) => [x, y + 10])(wmXY(83, 0)) : wmXY(r.lat, r.lon);
const flyKm = (a, b) => { const q = Math.PI / 180, s = Math.sin((b.lat - a.lat) * q / 2) ** 2 + Math.cos(a.lat * q) * Math.cos(b.lat * q) * Math.sin((b.lon - a.lon) * q / 2) ** 2; return Math.round(12742 * Math.asin(Math.sqrt(Math.min(1, s)))); };
const flyD = (ax, ay, bx, by) => { let dx = (bx - ax) % WM.W; if (dx > WM.W / 2) dx -= WM.W; if (dx < -WM.W / 2) dx += WM.W; return [dx, by - ay]; }; // the short way round the globe
function flyPick(ax, ay, bx, by, want) { // towns worth a detour, spread along the way
  const [dx, dy] = flyD(ax, ay, bx, by), L = Math.hypot(dx, dy) || 1, ux = dx / L, uy = dy / L, out = [], wide = Math.max(130, Math.min(300, L * 0.22));
  for (let i = 0; i < want; i++) { const t0 = (i + 1) / (want + 1); let best = null, bs = Infinity;
    for (const c of WM.cities) { const [cx, cy] = flyD(ax, ay, c.x, c.y), al = (cx * ux + cy * uy) / L, off = Math.abs(cx * uy - cy * ux); if (al < 0.1 || al > 0.9 || off > wide || Math.abs(al - t0) > 0.55 / (want + 1) || out.some(o => o.c === c || Math.hypot(...flyD(o.c.x, o.c.y, c.x, c.y)) < 90)) continue; const q = Math.abs(al - t0) * L * 0.7 + Math.abs(off - 40) * 0.6 - c.s * 22 - (c.cap ? 60 : 0) + (FLY.seen.has(c.n) ? 160 : 0) + Math.random() * 50; if (q < bs) { bs = q; best = c; } }
    if (best) out.push({ c: best, al: t0, done: false }); }
  return out;
}
function flyStart(from, to, after) {
  const go = () => { FLY.on = false; after(); };
  if (!WM.ready || (from === to && !from.home)) { go(); return; }
  const [ax, ay] = flyXY(from), [bx, by] = flyXY(to), [dx, dy] = flyD(ax, ay, bx, by), L = Math.hypot(dx, dy);
  if (L < 60) { go(); return; }
  const ways = flyPick(ax, ay, bx, by, L > 700 ? 3 : L > 260 ? 2 : 1); for (const w of ways) FLY.seen.add(w.c.n);
  let len = 0, px = ax, py = ay; for (const w of [...ways.map(q => q.c), { x: bx, y: by }]) { const [qx, qy] = flyD(px, py, w.x, w.y); len += Math.hypot(qx, qy); px = w.x; py = w.y; }
  Object.assign(FLY, { on: true, from, to, after: go, x: ax, y: ay, ax, ay, bx: ax + dx, by, L, ux: dx / L, uy: dy / L, h: Math.atan2(dy, dx), sp: 60, ways, got: 0, t: 0, T: Math.max(18, len / 118 + 13), arrive: 0, late: false, km: from.pole || to.pole ? 0 : flyKm(from, to), gifts: [], fx: [], mis: [], fl: [], misT: 3.4, spin: 0, inv: 0, card: { a: 'FLY TO', n: to.city || to.name, s: to.sub, g: 'gold', t: 2.4 }, clouds: Array.from({ length: 9 }, (_, i) => ({ x: Math.random() * 1.6, y: Math.random() * 1.6, i: i % 3, v: rr(4, 10) })), trail: 0, bonus: new Set(), cam: [ax, ay], roll: 0 });
  FLY.left = FLY.T; S.mode = 'fly'; S.iris = 0; S.irisTarget = 1; S.trans = 'star'; S.shake = 0; P.boost = 1; P.flares = Math.max(P.flares, Math.min(2, flareCap())); P.loopT = 0; P.loopCD = 0; P.ghosts = []; joy = null; input.drop = input.flare = input.loop = false;
  layoutButtons(); wakeOn(); sfx('boost', 0.6, 1.2); music('night');
}
function flyNext() { // the next town still waiting ahead of you, or the stop itself
  const [cx, cy] = [FLY.x - FLY.ax, FLY.y - FLY.ay], al = (cx * FLY.ux + cy * FLY.uy) / FLY.L; let b = null;
  for (const w of FLY.ways) if (!w.done) { const [qx, qy] = flyD(FLY.ax, FLY.ay, w.c.x, w.c.y), a = (qx * FLY.ux + qy * FLY.uy) / FLY.L; if (a > al - 90 / FLY.L && (!b || a < b.a)) b = { a, w }; }
  return b ? { n: b.w.c.n, x: b.w.c.x, y: b.w.c.y, w: b.w } : { n: FLY.to.city || FLY.to.name, x: FLY.bx, y: FLY.by, end: true };
}
function flyDeliver(g) {
  let hit = null, bd = 1e9; for (const c of WM.cities) { const [dx, dy] = flyD(g.x, g.y, c.x, c.y), d = Math.hypot(dx, dy); if (d < bd && d < 20 + c.s * 5) { bd = d; hit = c; } }
  const w = hit && FLY.ways.find(q => q.c === hit && !q.done), X = S.eve ? 2 : 1;
  if (w) { w.done = true; FLY.got++; const pts = 250 * X; S.score += pts; S.cookies++; S.stats.gifts++; FLY.left = Math.min(FLY.T, FLY.left + 3); FLY.card = { a: 'DELIVERED TO', n: hit.n, s: hit.co ? 'CAPITAL OF ' + hit.co : '', g: 'green', t: 2.2, p: '+' + pts, spot: [hit.x, hit.y] }; sfx('deliver', 0.9); PROF.gifts++; if (PROF.gifts >= 100) award('gifts100'); profSave(); for (let i = 0; i < 34; i++) { const a = Math.random() * TAU, v = rr(20, 90); FLY.fx.push({ x: hit.x, y: hit.y, vx: Math.cos(a) * v, vy: Math.sin(a) * v - 20, l: rr(0.5, 1.1), g: 60, c: ['#ffdc5c', '#ff5a4c', '#6fe04c', '#ffffff', '#7cc8ff'][i % 5], s: 2 }); } }
  else if (hit && !FLY.bonus.has(hit)) { FLY.bonus.add(hit); const pts = 50 * X; S.score += pts; sfx('deliver', 0.5, 1.3); FLY.fx.push({ txt: hit.n + ' +' + pts, x: hit.x, y: hit.y - 18, vx: 0, vy: -10, l: 1.5, c: '#fff6c0' }); for (let i = 0; i < 12; i++) { const a = Math.random() * TAU; FLY.fx.push({ x: hit.x, y: hit.y, vx: Math.cos(a) * 34, vy: Math.sin(a) * 34, l: 0.6, g: 0, c: '#ffdc5c', s: 1 }); } }
  else { const wet = !wmIsLand(g.x, g.y); sfx('miss', 0.35); for (let i = 0; i < 9; i++) { const a = Math.random() * TAU; FLY.fx.push({ x: g.x, y: g.y, vx: Math.cos(a) * 22, vy: Math.sin(a) * 16, l: 0.5, g: 0, c: wet ? '#d8f4ff' : '#f0e4c8', s: 1 }); } }
}
function flyUpdate(dt) {
  FLY.t += dt; if (FLY.card && (FLY.card.t -= dt) < 0) FLY.card = null;
  for (const f of FLY.fx) { f.l -= dt; f.x += f.vx * dt; f.y += f.vy * dt; if (f.g) f.vy += f.g * dt; } FLY.fx = FLY.fx.filter(f => f.l > 0);
  for (const c of FLY.clouds) { c.x -= c.v * dt / 300; }
  if (FLY.arrive) { FLY.arrive += dt; FLY.sp += (40 - FLY.sp) * Math.min(1, dt * 3); FLY.x += Math.cos(FLY.h) * FLY.sp * dt; FLY.y += Math.sin(FLY.h) * FLY.sp * dt; if (FLY.arrive > 1.3) { S.irisTarget = 0; S.trans = 'iris'; } if (FLY.arrive > 2.1) FLY.after(); return; }
  FLY.left -= dt;
  // steering: the sleigh turns toward where you point
  let ix = (keys.ArrowRight || keys.KeyD ? 1 : 0) - (keys.ArrowLeft || keys.KeyA ? 1 : 0), iy = (keys.ArrowDown || keys.KeyS ? 1 : 0) - (keys.ArrowUp || keys.KeyW ? 1 : 0); if (joy) { ix = (joy.x - joy.x0) / 22; iy = (joy.y - joy.y0) / 22; }
  const q = Math.hypot(ix, iy); let tr = 0; if (q > 0.3) { const d = angDiff(Math.atan2(iy, ix), FLY.h); tr = clamp(d * 4, -1, 1); FLY.h += clamp(d, -3.6 * dt, 3.6 * dt); FLY.steer = 1; } FLY.roll += (tr - FLY.roll) * Math.min(1, dt * 6);
  const wantB = keys.KeyB || keys.KeyX || keys.ShiftLeft || keys.ShiftRight || btns.boost.down; P.boosting = !!wantB && P.boost > 0.05 && !FLY.spin; if (P.boosting) { P.boost = Math.max(0, P.boost - dt * 0.32 * (1 - 0.22 * S.U.boost)); if (!P.wasBoost) sfx('boost', 0.5); } else P.boost = Math.min(1, P.boost + dt * 0.24); P.wasBoost = P.boosting;
  const spT = (P.boosting ? 215 : 122) + 6 * S.U.speed; FLY.sp += (spT - FLY.sp) * Math.min(1, dt * 3); FLY.inv = Math.max(0, FLY.inv - dt);
  if (FLY.spin > 0) { FLY.spin -= dt; if (FLY.spin < 0) FLY.spin = 0; }
  FLY.x += Math.cos(FLY.h) * FLY.sp * dt; FLY.y = clamp(FLY.y + Math.sin(FLY.h) * FLY.sp * dt, 24, WM.H - 60);
  // loop: can't be hit, shakes rockets
  P.loopCD = Math.max(0, P.loopCD - dt); if (input.loop && !P.loopT && !P.loopCD && P.boost >= 0.25) { P.loopT = 0.001; P.boost -= 0.25; sfx('boost', 0.7, 1.35); let n = 0; for (const m of FLY.mis) if (!m.lost) { m.lost = 1; n++; } if (n) { S.score += 100 * n; FLY.fx.push({ txt: 'SHOOK IT! +' + 100 * n, x: FLY.x, y: FLY.y - 40, vx: 0, vy: -12, l: 1.2, c: '#d8b0ff' }); } } input.loop = false; if (P.loopT) { P.loopT += dt / LOOP_T; if (P.loopT >= 1) { P.loopT = 0; P.loopCD = 0.6; progLoop(0); } }
  // flares
  if (input.flare && P.flares > 0) { P.flares--; S.flareShot = S.t; sfx('flare', 0.8); for (let i = 0; i < 5; i++) { const a = FLY.h + Math.PI + (i - 2) * 0.5; FLY.fl.push({ x: FLY.x, y: FLY.y, vx: Math.cos(a) * 46, vy: Math.sin(a) * 46, l: 2.1 }); } for (const m of FLY.mis) m.tgt = FLY.fl[FLY.fl.length - 3]; } input.flare = false; P.flareT = (P.flareT || 0) + dt; if (P.flareT > 9 && P.flares < flareCap()) { P.flares++; P.flareT = 0; }
  for (const f of FLY.fl) { f.l -= dt; f.x += f.vx * dt; f.y += f.vy * dt; f.vx *= 1 - dt; f.vy *= 1 - dt; if (Math.random() < dt * 30) FLY.fx.push({ x: f.x, y: f.y, vx: rr(-6, 6), vy: rr(-6, 6), l: 0.5, c: '#ffd27a', s: 1 }); } FLY.fl = FLY.fl.filter(f => f.l > 0);
  // presents
  P.dropCD = Math.max(0, (P.dropCD || 0) - dt); if (input.drop && !P.dropCD) { P.dropCD = 0.4; sfx('drop', 0.7); FLY.gifts.push({ x: FLY.x + Math.cos(FLY.h) * 6, y: FLY.y + Math.sin(FLY.h) * 6, vx: Math.cos(FLY.h) * FLY.sp * 0.4, vy: Math.sin(FLY.h) * FLY.sp * 0.4, t: 0, k: Math.random() * 3 | 0 }); } input.drop = false;
  for (const g of FLY.gifts) { g.t += dt; g.x += g.vx * dt; g.y += g.vy * dt; g.vx *= 1 - dt * 2; g.vy *= 1 - dt * 2; if (g.t > 0.62) flyDeliver(g); } FLY.gifts = FLY.gifts.filter(g => g.t <= 0.62);
  // rockets: more of them every night, never two on top of each other
  FLY.misT -= dt; if (FLY.misT < 0 && FLY.t > 3 && Math.hypot(...flyD(FLY.x, FLY.y, FLY.bx, FLY.by)) > 160 && !TUT.on) {
    FLY.misT = Math.max(1.9, 5.6 - S.night * 0.4) + Math.random() * 1.6; let s = null; for (let i = 0; i < 24 && !s; i++) { const a = FLY.h + rr(-1.5, 1.5), d = rr(110, 170), X = FLY.x + Math.cos(a) * d, Y = FLY.y + Math.sin(a) * d; if (Y > 0 && Y < WM.H - 40 && (wmIsLand(X, Y) || i > 16)) s = [X, Y]; }
    if (s) { const a = Math.atan2(FLY.y - s[1], FLY.x - s[0]); FLY.mis.push({ x: s[0], y: s[1], h: a, sp: 40, t: 0, lost: 0 }); sfx('launch', 0.6); for (let i = 0; i < 12; i++) FLY.fx.push({ x: s[0], y: s[1], vx: rr(-24, 24), vy: rr(-18, 18), l: rr(0.4, 0.9), c: i & 1 ? '#f4f4f8' : '#b8bccc', s: 2 }); } }
  for (const m of FLY.mis) { m.t += dt; m.sp = Math.min(150 + S.night * 5, m.sp + 130 * dt); const T = m.tgt && m.tgt.l > 0 ? m.tgt : FLY, a = Math.atan2(T.y - m.y, T.x - m.x); if (!m.lost) m.h += clamp(angDiff(a, m.h), -1.75 * dt, 1.75 * dt); m.x += Math.cos(m.h) * m.sp * dt; m.y += Math.sin(m.h) * m.sp * dt; if (Math.random() < dt * 40) FLY.fx.push({ x: m.x - Math.cos(m.h) * 6, y: m.y - Math.sin(m.h) * 6, vx: rr(-4, 4), vy: rr(-4, 4), l: rr(0.3, 0.7), c: Math.random() < 0.4 ? '#ffb04a' : '#d8dce8', s: 2 });
    const dT = Math.hypot(T.x - m.x, T.y - m.y); if (T !== FLY && dT < 9) { m.t = 99; T.l = 0; flyBoom(m.x, m.y); S.score += 50; } else if (T === FLY && dT < 12 && !m.lost) { m.t = 99; flyBoom(m.x, m.y); if (!P.loopT && !FLY.inv) { FLY.inv = 1.6; FLY.spin = 0.7; FLY.left -= 4; S.shake = 5; sfx('hit', 0.9); FLY.fx.push({ txt: 'HIT! -4 SECONDS', x: FLY.x, y: FLY.y - 40, vx: 0, vy: -10, l: 1.4, c: '#ff8a70' }); } }
    if (m.t > 5.5 && m.t < 90) { m.t = 99; flyBoom(m.x, m.y, 0.5); } } FLY.mis = FLY.mis.filter(m => m.t < 50); S.shake = Math.max(0, S.shake - dt * 12);
  // stardust
  FLY.trail += dt * (P.boosting ? 60 : 26); while (FLY.trail > 1) { FLY.trail--; const tr2 = (typeof TRAILS !== 'undefined' && TRAILS.find(t => t.id === PROF.trail)) || {}, C = tr2.cols || ['#ffdc5c', '#fff6c0', '#ffffff']; FLY.fx.push({ x: FLY.x - Math.cos(FLY.h) * 30 + rr(-5, 5), y: FLY.y - Math.sin(FLY.h) * 30 + rr(-5, 5), vx: rr(-5, 5), vy: rr(-5, 5), l: rr(0.3, 0.8), c: C[Math.random() * C.length | 0], s: Math.random() < 0.3 ? 2 : 1 }); }
  const [ex, ey] = flyD(FLY.x, FLY.y, FLY.bx, FLY.by);
  if (Math.hypot(ex, ey) < 30) { FLY.arrive = 0.001; const b = Math.round(FLY.left) * 10 * (S.eve ? 2 : 1), all = FLY.got === FLY.ways.length && FLY.ways.length; S.score += b + (all ? 300 : 0); FLY.card = { a: 'WELCOME TO', n: FLY.to.city || FLY.to.name, s: (all ? 'EVERY TOWN DELIVERED +300   ' : '') + 'TIME +' + b, g: 'gold', t: 3, spot: [FLY.bx, FLY.by] }; FLY.mis = []; sfx('clear', 0.7); }
  else if (FLY.left <= 0) { FLY.arrive = 0.6; FLY.late = true; FLY.left = 0; FLY.mis = []; FLY.card = { a: 'THE SUN IS UP HERE', n: FLY.to.city || FLY.to.name, s: 'RUDOLPH KNOWS A SHORTCUT', g: 'red', t: 3 }; sfx('miss', 0.6); }
}
function flyBoom(x, y, k = 1) { sfx('boom', 0.5 * k); FLY.fx.push({ boom: 1, x, y, vx: 0, vy: 0, l: 0.45, r: 16 * k, L: 0.45 }); for (let i = 0; i < 14 * k; i++) { const a = Math.random() * TAU, v = rr(10, 60); FLY.fx.push({ x, y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, l: rr(0.3, 0.7), c: ['#fff6c0', '#ffb04a', '#e8502c', '#6a6474'][i % 4], s: 2 }); } }

const flySh = document.createElement('canvas');
function flyRender() {
  const vh = VH - PANEL_H - SAFE.b, la = FLY.arrive ? 0 : 1, tx = FLY.x + Math.cos(FLY.h) * 26 * la, ty = FLY.y + Math.sin(FLY.h) * 34 * la, k = Math.min(1, (S.lastDt || 0.016) * 4); FLY.cam[0] += (tx - FLY.cam[0]) * k; FLY.cam[1] += (ty - FLY.cam[1]) * k;
  const cx = Math.round(FLY.cam[0]) + Math.round(shX), cy = Math.round(clamp(FLY.cam[1], vh / 2 - 60, WM.H - vh / 2)) + Math.round(shY), sx = X => { let d = (X - cx) % WM.W; if (d > WM.W / 2) d -= WM.W; if (d < -WM.W / 2) d += WM.W; return d + VW / 2; }, sy = Y => Y - cy + vh / 2;
  ctx.save(); ctx.beginPath(); ctx.rect(0, 0, VW, vh); ctx.clip(); wmDraw(ctx, cx, cy, VW, vh, S.iris < 0.2 ? 12 : 2);
  // the spotlight when a present lands
  const C = FLY.card; if (C && C.spot) { const k2 = Math.min(1, C.t * 2), X = sx(C.spot[0]), Y = sy(C.spot[1]), r = 34 + 8 * Math.sin(S.t * 6); ctx.fillStyle = `rgba(8,10,34,${0.42 * k2})`; ctx.beginPath(); ctx.rect(0, 0, VW, vh); ctx.arc(X, Y, r, 0, TAU, true); ctx.fill('evenodd'); ctx.strokeStyle = '#ffdc5c'; ctx.globalAlpha = k2; ctx.beginPath(); ctx.arc(X, Y, r, 0, TAU); ctx.stroke(); ctx.globalAlpha = 1; }
  // towns that are waiting
  const nx = FLY.arrive ? null : flyNext(), pulse = (X, Y, col, r0) => { const q = (S.t * 0.9) % 1; ctx.strokeStyle = '#0a1030'; ctx.lineWidth = 3; ctx.beginPath(); ctx.ellipse(X, Y, r0, r0 * 0.8, 0, 0, TAU); ctx.stroke(); ctx.strokeStyle = col; ctx.lineWidth = 1; ctx.setLineDash([4, 2]); ctx.lineDashOffset = -S.t * 12; ctx.beginPath(); ctx.ellipse(X, Y, r0, r0 * 0.8, 0, 0, TAU); ctx.stroke(); ctx.setLineDash([]); ctx.globalAlpha = 1 - q; ctx.beginPath(); ctx.ellipse(X, Y, r0 + q * 16, (r0 + q * 16) * 0.8, 0, 0, TAU); ctx.stroke(); ctx.globalAlpha = 1; };
  const tag = (s, X, Y, col) => { const w = textW(s) + 6; ctx.fillStyle = '#070a1c'; ctx.fillRect(Math.round(X - w / 2) - 1, Math.round(Y) - 3, w + 2, 11); ctx.fillStyle = col; ctx.fillRect(Math.round(X - w / 2), Math.round(Y) - 2, w, 9); textC(s, X, Y, '#ffffff', 1, null); };
  for (const w of FLY.ways) if (!w.done) { const X = sx(w.c.x), Y = sy(w.c.y); if (X < -40 || X > VW + 40 || Y < -40 || Y > vh + 40) continue; pulse(X, Y, '#7dff6a', 18 + w.c.s * 3); tag(w.c.n, X, Y - 32 - w.c.s * 4, '#1f7a34'); }
  { const X = sx(FLY.bx), Y = sy(FLY.by); if (X > -60 && X < VW + 60 && Y > -60 && Y < vh + 60 && !FLY.late) { pulse(X, Y, '#ffdc5c', 26); tag(FLY.to.city || FLY.to.name, X, Y - 40, '#a8242e'); } }
  if (!FLY.arrive) for (const c of WM.cities) { const [dx, dy] = flyD(FLY.x, FLY.y, c.x, c.y); if (Math.abs(dx) < 44 && Math.abs(dy) < 44 && !FLY.ways.some(w => w.c === c && !w.done) && Math.hypot(...flyD(c.x, c.y, FLY.bx, FLY.by)) > 30) textC(c.n, sx(c.x), sy(c.y) + 14 + c.s * 2, c.cap ? '#ffe9a0' : '#ffffff'); }
  // clouds: shadow on the land, then the cloud itself
  const CL = WM.spr.cloud, cw = VW + 160, chh = vh + 100, cpos = c => [wmMod(c.x * cw - cx * 1.12, cw) - 80, wmMod(c.y * chh - cy * 1.12, chh) - 50]; ctx.globalAlpha = 0.9; for (const c of FLY.clouds) { const [X, Y] = cpos(c); flyShadow(CL[c.i], Math.round(X) + 16, Math.round(Y) + 26, 0.16); }
  // things in the air
  for (const g of FLY.gifts) { const q = g.t / 0.62, z = 1.5 - q * 0.9, b = bake(['gift_r', 'gift_g', 'gift_b'][g.k], angIdx(S.t * 5)); ctx.globalAlpha = 0.3; ctx.fillStyle = '#0a1030'; ctx.fillRect(Math.round(sx(g.x) + 10 * (1 - q)) - 3, Math.round(sy(g.y) + 16 * (1 - q)) - 1, 6, 3); ctx.globalAlpha = 1; ctx.drawImage(b.c, rp(sx(g.x) - b.ax * z), rp(sy(g.y) - 24 * (1 - q) - b.ay * z), b.w * z, b.h * z); }
  for (const f of FLY.fl) { addGlow('#ffcf5a', sx(f.x), sy(f.y), 7, 0.9); ctx.fillStyle = '#fff6c0'; ctx.fillRect(Math.round(sx(f.x)) - 1, Math.round(sy(f.y)) - 1, 3, 3); }
  for (const m of FLY.mis) { const X = sx(m.x), Y = sy(m.y), b = bake('missile', angIdx(m.h - Math.PI / 2)); ctx.globalAlpha = 0.35; ctx.fillStyle = '#0a1030'; ctx.fillRect(Math.round(X) + 5, Math.round(Y) + 9, 6, 3); ctx.globalAlpha = 1; ctx.drawImage(b.c, rp(X - b.ax * 1.3), rp(Y - b.ay * 1.3), b.w * 1.3, b.h * 1.3); if (Math.hypot(...flyD(m.x, m.y, FLY.x, FLY.y)) < 90 && !m.lost && Math.floor(S.t * 10) % 2) { ctx.strokeStyle = '#ff4a3a'; ctx.strokeRect(Math.round(X) - 8.5, Math.round(Y) - 8.5, 17, 17); } }
  const air = f => { const X = sx(f.x), Y = sy(f.y); if (f.txt) { textC(f.txt, X, Y, f.c); return; } if (f.boom) { const q = 1 - f.l / f.L, r = f.r * (0.4 + q * 0.8); ['#7a2a2a', '#e0402a', '#ff9a2a', '#fff2a8'].forEach((c, i) => { const R2 = r * (1 - i * 0.22) * (1 - q * 0.45); ctx.fillStyle = c; ctx.beginPath(); ctx.arc(X, Y, Math.max(1, R2), 0, TAU); ctx.fill(); }); return; } ctx.fillStyle = f.c; ctx.fillRect(Math.round(X), Math.round(Y), f.s || 1, f.s || 1); };
  for (const f of FLY.fx) if (!f.txt) air(f);
  { // the sleigh and its shadow
    const X = sx(FLY.x), Y = sy(FLY.y), lk = P.loopT || 0, up = lk ? 1 - Math.cos(TAU * lk) : 0, sp2 = FLY.spin ? FLY.spin * 18 : 0, a = FLY.h - Math.PI / 2 + sp2, sc = 0.78 * (1 + up * 0.2) * (FLY.arrive && !FLY.late ? Math.max(0.35, 1 - (FLY.arrive - 0.2) * 0.45) : 1), fr = Math.floor(S.t * (P.boosting ? 16 : 11)), bob = Math.sin(S.t * 3) * 1.5, hgt = 1 + up * 0.8;
    if (flySh.width !== 120 * HD) { flySh.width = flySh.height = 120 * HD; } const g = flySh.getContext('2d'); g.setTransform(1, 0, 0, 1, 0, 0); g.globalCompositeOperation = 'source-over'; g.clearRect(0, 0, flySh.width, flySh.height); g.setTransform(HD, 0, 0, HD, 0, 0); drawTeam(g, a, 60, 60, sc * 0.94, fr, 0); g.globalCompositeOperation = 'source-in'; g.fillStyle = '#0a1030'; g.fillRect(0, 0, 120, 120);
    ctx.globalAlpha = 0.38; ctx.drawImage(flySh, rp(X - 60 + 13 * hgt), rp(Y - 60 + 22 * hgt), 120, 120); ctx.globalAlpha = 1;
    if (!(FLY.inv > 0 && Math.floor(S.t * 14) % 2)) { if (lk && ANIM.im) drawAnim(ctx, 'loop', Math.min(11, Math.floor(lk * 12)), X, Y + bob, sc, false, angDiff(a, Math.PI)); else drawTeam(ctx, a, X, Y + bob, sc, fr, FLY.roll * 0.14); }
  }
  ctx.globalAlpha = 1; for (const c of FLY.clouds) { const [X, Y] = cpos(c), dx = X + 37 - sx(FLY.x), dy = Y + 17 - sy(FLY.y); ctx.globalAlpha = clamp(Math.hypot(dx, dy) / 70 - 0.35, 0.12, 0.8); ctx.drawImage(CL[c.i], Math.round(X), Math.round(Y)); } ctx.globalAlpha = 1;
  const cold = wmAt(WM.bio, Math.round(FLY.x), Math.round(FLY.y)) >= 8 || FLY.y < 700; FLY.snow = clamp((FLY.snow || 0) + (cold ? 0.02 : -0.02), 0, 1); if (FLY.snow > 0) for (let i = 0; i < 46; i++) { const f = snow[i % snow.length], X = wmMod(f.x * VW + Math.sin(S.t + i) * 5 - cx * 1.3, VW), Y = wmMod(f.y * vh + S.t * (18 + i % 5 * 7) - cy * 1.3, vh); ctx.globalAlpha = FLY.snow * 0.9; ctx.fillStyle = '#ffffff'; ctx.fillRect(Math.round(X), Math.round(Y), i % 4 ? 1 : 2, i % 4 ? 1 : 2); } ctx.globalAlpha = 1;
  // dawn creeps in as time runs out
  const dk = clamp(1 - FLY.left / (FLY.T * 0.4), 0, 1); if (dk > 0) { ctx.globalCompositeOperation = 'soft-light'; const gr = ctx.createLinearGradient(VW, 0, 0, vh); gr.addColorStop(0, `rgba(255,150,70,${0.75 * dk})`); gr.addColorStop(1, `rgba(255,90,130,${0.4 * dk})`); ctx.fillStyle = gr; ctx.fillRect(0, 0, VW, vh); ctx.globalCompositeOperation = 'source-over'; }
  for (const f of FLY.fx) if (f.txt) air(f);
  // arrow to the next stop
  if (nx) { const [dx, dy] = flyD(FLY.x, FLY.y, nx.x, nx.y), X = sx(nx.x), Y = sy(nx.y); if (X < 16 || X > VW - 16 || Y < 30 || Y > vh - 16) flyArrow(Math.atan2(Y - sy(FLY.y), X - sx(FLY.x)), vh, nx.end ? '#ffdc5c' : '#7dff6a', nx.n); if (!nx.end && !FLY.card) { const o = Math.hypot(...flyD(FLY.x, FLY.y, nx.x, nx.y)); S.aimBest = o < 34 + nx.w.c.s * 5; if (S.aimBest && Math.floor(S.t * 8) % 2) bigC('DROP!', sx(FLY.x), sy(FLY.y) - 62, { grad: 'green', rows: TALL }); } else S.aimBest = false; }
  for (const m of FLY.mis) if (!m.lost) { const X = sx(m.x), Y = sy(m.y); if (X < 0 || X > VW || Y < 0 || Y > vh) flyArrow(Math.atan2(Y - sy(FLY.y), X - sx(FLY.x)), vh, '#ff4a3a', '', 10); }
  ctx.restore();
  flyHUD(vh);
}
function flyShadow(im, x, y, a) { const k = im.sh || (im.sh = (() => { const c = document.createElement('canvas'); c.width = im.width; c.height = im.height; const g = c.getContext('2d'); g.drawImage(im, 0, 0); g.globalCompositeOperation = 'source-in'; g.fillStyle = '#0a1030'; g.fillRect(0, 0, c.width, c.height); return c; })()); ctx.globalAlpha = a; ctx.drawImage(k, x, y); ctx.globalAlpha = 1; }
function flyArrow(a, vh, col, label, m = 18) {
  const cx = VW / 2, cy = vh / 2, dx = Math.cos(a), dy = Math.sin(a), k = Math.min((VW / 2 - m) / Math.abs(dx || 1e-3), (vh / 2 - m - 8) / Math.abs(dy || 1e-3)), ex = Math.round(cx + dx * k), ey = Math.round(cy + dy * k), z = m < 12 ? 0.8 : 1.3 + Math.sin(S.t * 6) * 0.12;
  ctx.save(); ctx.translate(ex, ey); ctx.rotate(a); ctx.scale(z, z); ctx.fillStyle = '#070a1c'; ctx.beginPath(); ctx.moveTo(9, 0); ctx.lineTo(-6, -8); ctx.lineTo(-3, 0); ctx.lineTo(-6, 8); ctx.fill(); ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(7, 0); ctx.lineTo(-4, -5.5); ctx.lineTo(-1.5, 0); ctx.lineTo(-4, 5.5); ctx.fill(); ctx.restore();
  if (label) { const w = textW(label) / 2 + 4; textC(label, clamp(ex - dx * 14, w, VW - w), clamp(ey - dy * 18 - 2, 8, vh - 12), col); }
}
function flyHUD(vh) {
  const nx = FLY.arrive ? { n: FLY.to.city || FLY.to.name, end: true } : flyNext(), km = nx.end && !FLY.arrive && FLY.km ? '  ' + Math.max(0, Math.round(FLY.km * Math.hypot(...flyD(FLY.x, FLY.y, FLY.bx, FLY.by)) / FLY.L)) + ' KM' : '';
  drawFlightPanel({ time: FLY.left / FLY.T, head: (nx.end ? 'FLY TO' : 'DROP A GIFT ON') + km, name: nx.n, grad: nx.end ? 'gold' : 'green', hp: P.hp, maxhp: P.maxhp, rows: [['SCORE', String(S.score).padStart(6, '0')], ['TOWNS', FLY.got + '/' + FLY.ways.length, '#8dff7a'], ['COOKIES', S.cookies, '#ffdc8a']],
    map: (x, y, w, h) => { ctx.drawImage(wmMiniAt(w, h), x, y); const at = (X, Y) => [clamp(Math.round(x + wmMod(X, WM.W) / WM.W * w), x, x + w - 2), clamp(Math.round(y + (Y - 180) / 4600 * h), y, y + h - 2)], dot = (X, Y, c, r) => { const [a, b] = at(X, Y); ctx.fillStyle = '#070a1c'; ctx.fillRect(a - 1, b - 1, r + 2, r + 2); ctx.fillStyle = c; ctx.fillRect(a, b, r, r); };
      for (const w2 of FLY.ways) if (!w2.done) dot(w2.c.x, w2.c.y, '#5cff7a', 1); dot(FLY.bx, FLY.by, '#ffdc5c', 2); if (Math.floor(S.t * 5) % 3) dot(FLY.x, FLY.y, '#ff4a4a', 2); } });
  // the big name card
  const C = FLY.card; if (C) { const y = SAFE.t + Math.round(vh * 0.09) - Math.round(Math.max(0, 0.2 - (C.t < 0.2 ? C.t : 0.2)) * 200); textC(C.a, VW / 2, y, '#ffffff'); const hh = bigFit(C.n, VW / 2, y + 9, VW - 16, C.g); if (C.s) textC(C.s, VW / 2, y + 13 + hh, C.g === 'green' ? '#d8ffc0' : '#dcecff'); if (C.p) bigC(C.p, VW / 2, y + 23 + hh, { grad: 'gold' }); }
  flyTop();
  if (FLY.mis.some(m => !m.lost) && Math.floor(S.t * 6) % 2) textC('ROCKET! LOOP OR FLARE', VW / 2, vh - 14, '#ff8a70');
  if (!touchUI()) drawKeys(); else { sleekButton('drop', btns.drop, S.aimBest); sleekButton('flare', btns.flare, btns.flare.down); sleekButton('boost', btns.boost, btns.boost.down || P.boosting); sleekButton('loop', btns.loop, btns.loop.down || !!P.loopT); }
  drawJoy(); if (FLY.t < 7 && !FLY.steer) { const s = touchUI() ? 'DRAG WHERE YOU WANT TO FLY' : 'ARROWS POINT THE SLEIGH'; textC(s, VW / 2, Math.round(vh * 0.66), '#ffffff'); }
  if (S.mode === 'pause') drawPause();
}
function flyTop() { // pause, sound, weather: small, out of the way
  text('II', SAFE.l + 6, SAFE.t + 6, '#ffffff', 2); drawMute();
}
