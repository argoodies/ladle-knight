if (innerWidth < 500) document.documentElement.style.setProperty('--sat', '62px'); window.requestAnimationFrame = (f) => setTimeout(() => f(performance.now()), 16); window.__noGeese = true; setTimeout(() => { save.cards.coffee = Math.max(1, cardN('coffee')); save.equip.drink = 'coffee'; save.cards.recall = 1; }, 250);window.__ev = []; window.__F = 0; for (const nm of ['sfx', 'noise', 'chime', 'bell', 'ignite', 'knock']) { const o = window[nm]; if (typeof o === 'function') window[nm] = (...a) => { window.__ev.push([window.__F, nm, ...a.filter(x => typeof x !== 'object')]); return o(...a); }; } setTimeout(() => {
  save.uq = save.uq || {}; save.uq.u901 = { b: 'facet', q: 3, a: [['thunder', 60, 2], ['flame', 25, 2], ['parry', 30]] }; save.uq.u902 = { b: 'ring', q: 2, a: [['spark', 15]] };
  for (const id of ['u901', 'u902', 'doom']) { save.cards[id] = 1; save[id] = true; }
  save.cards.facet = 1; save.equip.weapon = 'facet' /* the plain ladle: the sparks and static come from the charms (MELO 2026-12-23) */; save.equip.acc = 'u902'; save.equip.acc2 = 'doom'; save.hp = 7;
  enterChurch(1); fade = 0; const c = church, p = c.p; c.tier = TIERS; p.x = p.tx = TORCH[0] + 1.0; p.y = p.ty = TORCH[1] + .35; c.cam = null; churchIgnite(); c.foes = []; churchSpawn(TIERS, true);
  churchBanner = () => {}; Object.defineProperty(church, 'say', { get: () => null, set() {}, configurable: true }); window.__auto = () => { for (const f of c.foes) if (!f.__ns) { f.__ns = 1; Object.defineProperty(f, 'sayT', { get: () => 0, set() {} }); Object.defineProperty(f, 'say', { get: () => null, set() {} }); if (f.kind === 'whirl') f.cd = 0.6; } c.say = null; c.bannerT = 0; save.hp = 7; c.down = 0; if (c.hp < 4) c.hp = 4;
    if (!c.foes.some(f => f.hp > 0)) { c.done = false; churchSpawn(TIERS, true); }
    const H = c.ch2 ? [TORCH[0] + .6, TORCH[1] + .2] : [TORCH[0] + 1.0, TORCH[1] + .35]; if (c.ch2) { c.foes = c.foes.filter(f => f.kind === 'archer' || f.kind === 'bigdemon'); for (const f of c.foes) if (!f.__pl) { f.__pl = 1; const o = f.kind === 'archer' ? [-3.0, -1.0] : [-3.3, .6]; f.x = f.wx = f.hx = H[0] + o[0]; f.y = f.wy = f.hy = H[1] + o[1]; f.cd = f.kind === 'archer' ? .3 : .9; } } p.target = null; window.__dg = (window.__dg || 0) - 1 / 30;
    for (const e of c.foes) e.hp = Math.max(e.hp, 1);
    if (c.ch2) { for (const e of c.foes) e.mv = 0;
      const L = c.foes.filter(e => e.hp > 0), C = [L.reduce((s, e) => s + e.x, 0) / (L.length || 1), L.reduce((s, e) => s + e.y, 0) / (L.length || 1)], S = window.__S = window.__S || { m: 'shoot', t: 6, n: 0, sh: 0, pc: 0, busy: 0, seen: 0, calm: 0 };
      if (!window.__hw) { window.__hw = 1; const o = churchHit; churchHit = (...a) => { S.sh++; return o(...a); }; } if (!window.__w1 && L.some(e => e.wind > 0)) { window.__w1 = 1; console.log('nohit WIND', window.__F); } S.t -= 1 / 30; const busy = L.some(e => e.n > 0);
      if (S.m === 'shoot') { const e = L.filter(e => e.kind === 'archer').sort((a, b) => Math.hypot(a.x - p.x, a.y - p.y) - Math.hypot(b.x - p.x, b.y - p.y))[0] || L[0]; if (S.sh >= 2 && !S.end && L.some(e => e.wind > 0 || e.n > 0)) S.end = .15; if (S.end) S.end -= 1 / 30; if ((S.end != null && S.end <= 0) || S.t <= 0) { S.end = null; { p.target = null; S.m = 'run'; console.log('nohit MODE run', window.__F, S.sh); S.wv = new Map(); S.calm = 0; S.wait = 0; p.tx = p.x; p.ty = p.y; } } else if (e && p.target !== e) p.target = e; return; }
      p.target = null; S.wv = S.wv || new Map(); for (const e of L) { const v = S.wv.get(e) || 0; if (e.n > 0 && !v) S.wv.set(e, 1); else if (v === 1 && !(e.n > 0)) S.wv.set(e, 2); } if (L.every(e => S.wv.get(e) === 2)) S.calm += 1 / 30;
      if (S.calm > .25) { S.wv = new Map(); S.m = 'shoot'; console.log('nohit MODE shoot', window.__F); S.sh = 0; S.t = 6; for (const e of L) { e.cd = Math.max(e.cd || 0, 1.5); e.wind = 0; } S.seen = 0; S.wait = null; return; }
      const there = Math.hypot(p.x - p.tx, p.y - p.ty) < .08;
      if (there && S.wait == null) S.wait = .12 + Math.random() * .35;
      if (S.wait != null) { S.wait -= 1 / 30; if (S.wait > 0) return; S.wait = null;
        const bad = (x, y) => x < 3.8 || x > 12.2 || y < 3.0 || y > 8.8 || TOWERS.some(t => Math.hypot(t[0] - x, t[1] - y) < 1.7 || (x + y < t[0] + t[1] && x + y > t[0] + t[1] - 3 && Math.abs((x - y) - (t[0] - t[1])) < 1.4)); let q = null; for (let k = 0; k < 24 && !q; k++) { const a = Math.atan2(p.y - C[1], p.x - C[0]) + (k < 12 ? 1 : -1) * (.8 + Math.random() * .6), r = 2.6 + Math.random() * .6, x = C[0] + Math.cos(a) * r, y = C[1] + Math.sin(a) * r; if (!bad(x, y)) q = { x, y }; } if (!q) q = { x: TORCH[0] + .6, y: TORCH[1] + .2 }; p.tx = q.x; p.ty = q.y; p.arrived = false; }
      return; }
    { const G = c.foes.find(e => e.suck && e.hp > 0 && e.spin > 0);      /* MELO 2026-12-23: the great whirlwind up and tearing about, the chef keeps to the corners, away from the whirlwinds */
      if (!window.__th) { window.__th = 1; const o = churchThrow; churchThrow = (...a) => { console.log('nohit THROW', window.__F); return o(...a); }; }
      if (G) { const W = c.foes.filter(e => e.kind === 'whirl' && e.hp > 0 && e.spin > 0), dW = (x, y) => Math.min(...W.map(e => Math.hypot(x - e.x, y - e.y)));
        const seg = q => Math.min(...W.map(e => { const ux = q[0] - p.x, uy = q[1] - p.y, L2 = ux * ux + uy * uy || 1, t = Math.max(0, Math.min(1, ((e.x - p.x) * ux + (e.y - p.y) * uy) / L2)); return Math.hypot(p.x + ux * t - e.x, p.y + uy * t - e.y); }));
        const near = W.find(e => Math.hypot(p.x - e.x, p.y - e.y) < 1.3);
        if (near && window.__dg <= 0) { const vx = p.x - near.x, vy = p.y - near.y; let nx = -near.ay, ny = near.ax; const sg = Math.sign(vx * nx + vy * ny) || 1; const q = churchFit({ x: p.x + nx * sg * .9 + vx * .3, y: p.y + ny * sg * .9 + vy * .3 }); p.tx = q.x; p.ty = q.y; p.arrived = false; window.__dg = .4; window.__cor = window.__tap = null; return; }      /* one right on him: a step out of its path first */
        if (window.__dg > 0 && window.__cor == null) return;
        const x0 = CX0 + .6, x1 = CX1 - .6, y0 = CY0 + .6, y1 = CY1 - .6, mx = (x0 + x1) / 2, my = (y0 + y1) / 2;
        const P8 = window.__P8 = window.__P8 || [[x0, y0], [mx, y0], [x1, y0], [x1, my], [x1, y1], [mx, y1], [x0, y1], [x0, my]];      /* round the walls: the corners and the middle of each wall between them */
        const sc = q => dW(q[0], q[1]) - .25 * Math.hypot(q[0] - p.x, q[1] - p.y) - (seg(q) < 1.1 ? 4 : 0);
        const cur = window.__cor, ok = cur && dW(cur[0], cur[1]) > 2.4, best = L => L.reduce((m, q) => sc(q) > sc(m) ? q : m);
        if (!cur) window.__cor = best([P8[0], P8[2], P8[4], P8[6]]);      /* first to the corner farthest from it */
        else if (!ok) { const i = P8.indexOf(cur); window.__cor = best([P8[(i + 1) % 8], P8[(i + 7) % 8]]); }      /* MELO 2026-12-23: it comes for his corner: along to the middle of the nearer wall beside it, not across the floor; and so on round */
        if (window.__cor !== window.__tap || (p.arrived && Math.hypot(p.x - window.__cor[0], p.y - window.__cor[1]) > 1.2)) { window.__tap = window.__cor; p.tx = window.__cor[0]; p.ty = window.__cor[1]; p.arrived = false; }      /* MELO 2026-12-23: a tap or two on the corner, as a player would, not a new order every frame (that made him shiver there) */
        return; }
      window.__cor = window.__tap = window.__P8 = null; }
    if (window.__dg <= 0) { let mv = null;
      for (const e of c.foes) { if (e.hp <= 0) continue; const vx = p.x - e.x, vy = p.y - e.y, d = Math.hypot(vx, vy) || 1;
        if (e.kind === 'whirl' && e.spin > 0 && d < 1.9) { let nx = -e.ay, ny = e.ax; const s = Math.sign(vx * nx + vy * ny) || 1; mv = [nx * s * .8, ny * s * .8]; break; }
        if ((e.kind === 'archer' || e.kind === 'bigdemon') && e.wind > 0 && !e.n && d < 6.5) { const ok = s => { const x = p.x - vy / d * s * .7, y = p.y + vx / d * s * .7; return !TOWERS.some(q => Math.hypot(q[0] - x, q[1] - y) < 1.4) && Math.hypot(x - H[0], y - H[1]) < 1.6; }; const s = ok(1) ? (ok(-1) && Math.random() < .5 ? -1 : 1) : -1; mv = [-vy / d * s * .7, vx / d * s * .7]; break; } }
      if (mv) { const q = churchFit({ x: p.x + mv[0], y: p.y + mv[1] }); p.tx = q.x; p.ty = q.y; p.arrived = false; window.__dg = .7; }
      else if (Math.hypot(p.x - H[0], p.y - H[1]) > 1.0) { const q = churchFit({ x: p.x + (H[0] - p.x) * .5, y: p.y + (H[1] - p.y) * .5 }); p.tx = q.x; p.ty = q.y; p.arrived = false; window.__dg = .5; } } };
}, 300);sayBubble = () => {}; setTimeout(() => { sayBubble = () => {}; }, 350);setTimeout(() => { /* MELO 2026-12-23: every fight clip ends with the chef stepping aside, a couple of steps; BURST: shots in a row before he moves (the jungle's bow fired without a break) */
  const c = church, p = c.p, A = window.__auto, END = 155, BURST = 0, st = { sh: 0, rest: 0, side: null, rs: null };
  if (BURST) { const o = churchHit; churchHit = (...a) => { st.sh++; return o(...a); }; }
  const side = (r) => { const L = c.foes.filter(e => e.hp > 0 && !e.tower).sort((a, b) => Math.hypot(a.x - p.x, a.y - p.y) - Math.hypot(b.x - p.x, b.y - p.y)), e = L[0];
    let vx = e ? p.x - e.x : 1, vy = e ? p.y - e.y : 0; const d = Math.hypot(vx, vy) || 1; vx /= d; vy /= d; const T = c.ch2 ? TOWERS : [];
    const ok = q => q.x > CX0 + .5 && q.x < CX1 - .5 && q.y > CY0 + .5 && q.y < CY1 - .5 && !T.some(t => Math.hypot(t[0] - q.x, t[1] - q.y) < 1.5) && Math.hypot(q.x - TORCH[0], q.y - TORCH[1]) > .8;
    const far = q => Math.min(9, ...L.map(f => Math.hypot(f.x - q.x, f.y - q.y)));
    const C = [1, -1].map(s => ({ x: p.x + (-vy * s * .85 + vx * .25) * r, y: p.y + (vx * s * .85 + vy * .25) * r })).filter(ok).sort((a, b) => far(b) - far(a));
    return C[0] || churchFit({ x: p.x + vx * r * .6, y: p.y + vy * r * .6 }); };
  window.__auto = () => { const F = window.__F;
    if (F >= END) { const sv = [p.tx, p.ty, p.arrived]; A(); p.tx = sv[0]; p.ty = sv[1]; p.arrived = sv[2]; p.target = null;      /* the scene's own moves are off now: only its upkeep runs */
      if (!st.side) { st.side = side(1.6); p.tx = st.side.x; p.ty = st.side.y; p.arrived = false; }      /* one tap aside, then he stands where he is (a new order every frame made him shiver) */
      if (p.kb) st.thrown = 1; else if (st.thrown) { st.thrown = 0; p.tx = p.x; p.ty = p.y; p.arrived = true; }      /* thrown: he stays where he lands, not back into the wind (that was the shaking) */
      const nw = c.foes.find(e => e.kind === 'whirl' && e.hp > 0 && e.spin > 0 && Math.hypot(e.x - p.x, e.y - p.y) < 1.6);
      if (nw && !p.kb && (st.lt == null || F - st.lt > 12)) { const vx = p.x - nw.x, vy = p.y - nw.y, d = Math.hypot(vx, vy) || 1, q = churchFit({ x: p.x + vx / d * 1.6, y: p.y + vy / d * 1.6 }); p.tx = q.x; p.ty = q.y; p.arrived = false; st.lt = F; }      /* a whirlwind coming: one more tap away from it */
      return; }
    A();
    if (BURST) { if (st.rest > 0) { st.rest -= 1 / 30; p.target = null; if (!st.rs) { st.rs = side(1.0); p.arrived = false; } p.tx = st.rs.x; p.ty = st.rs.y; if (st.rest <= 0) { st.sh = 0; st.rs = null; } return; }
      if (st.sh >= BURST) st.rest = .55; } };
}, 400);