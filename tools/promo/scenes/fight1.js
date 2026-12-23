if (innerWidth < 500) document.documentElement.style.setProperty('--sat', '62px'); window.requestAnimationFrame = (f) => setTimeout(() => f(performance.now()), 16); window.__noGeese = true; setTimeout(() => { save.cards.coffee = Math.max(1, cardN('coffee')); save.equip.drink = 'coffee'; save.cards.recall = 1; }, 250);window.__ev = []; window.__F = 0; for (const nm of ['sfx', 'noise', 'chime', 'bell', 'ignite', 'knock']) { const o = window[nm]; if (typeof o === 'function') window[nm] = (...a) => { window.__ev.push([window.__F, nm, ...a.filter(x => typeof x !== 'object')]); return o(...a); }; } setTimeout(() => {
  save.uq = save.uq || {}; save.uq.u901 = { b: 'facet', q: 3, a: [['thunder', 60, 2], ['flame', 25, 2], ['parry', 30]] }; save.uq.u902 = { b: 'ring', q: 2, a: [['spark', 15]] };
  for (const id of ['u901', 'u902', 'doom']) { save.cards[id] = 1; save[id] = true; }
  save.cards.facet = 1; save.equip.weapon = 'facet' /* the plain ladle: the sparks and static come from the charms (MELO 2026-12-23) */; save.equip.acc = 'u902'; save.equip.acc2 = 'doom'; save.hp = 7;
  enterChurch(1); fade = 0; const c = church, p = c.p; c.tier = 3; p.x = p.tx = TORCH[0] + 1.0; p.y = p.ty = TORCH[1] + .35; c.cam = null; churchIgnite(); c.foes = []; churchSpawn(3, true);
  churchBanner = () => {}; Object.defineProperty(church, 'say', { get: () => null, set() {}, configurable: true }); window.__auto = () => { for (const f of c.foes) if (!f.__ns) { f.__ns = 1; Object.defineProperty(f, 'sayT', { get: () => 0, set() {} }); Object.defineProperty(f, 'say', { get: () => null, set() {} }); } c.say = null; c.bannerT = 0; save.hp = 7; c.down = 0; if (c.hp < 4) c.hp = 4;
    if (!c.foes.some(f => f.hp > 0)) { c.done = false; churchSpawn(3, true); }
    let best = null, bd = 99; for (const e of c.foes) if (e.hp > 0 && !(e.app > 0) && !e.tower) { const d = Math.hypot(e.x - p.x, e.y - p.y) - (parryable(e) ? 3 : 0); if (d < bd) { bd = d; best = e; } }
    if (best && p.target !== best) { p.target = best; if (parryable(best)) p.cd = 0; } };
}, 300);sayBubble = () => {}; setTimeout(() => { sayBubble = () => {}; }, 350);setTimeout(() => { /* MELO 2026-12-23: every fight clip ends with the chef stepping aside, a couple of steps; BURST: shots in a row before he moves (the jungle's bow fired without a break) */
  const c = church, p = c.p, A = window.__auto, END = 100, BURST = 0, st = { sh: 0, rest: 0, side: null, rs: null };
  if (BURST) { const o = churchHit; churchHit = (...a) => { st.sh++; return o(...a); }; }
  const side = (r) => { const L = c.foes.filter(e => e.hp > 0 && !e.tower).sort((a, b) => Math.hypot(a.x - p.x, a.y - p.y) - Math.hypot(b.x - p.x, b.y - p.y)), e = L[0];
    let vx = e ? p.x - e.x : 1, vy = e ? p.y - e.y : 0; const d = Math.hypot(vx, vy) || 1; vx /= d; vy /= d; const T = c.ch2 ? TOWERS : [];
    const ok = q => q.x > CX0 + .5 && q.x < CX1 - .5 && q.y > CY0 + .5 && q.y < CY1 - .5 && !T.some(t => Math.hypot(t[0] - q.x, t[1] - q.y) < 1.5) && Math.hypot(q.x - TORCH[0], q.y - TORCH[1]) > .8;
    const far = q => Math.min(9, ...L.map(f => Math.hypot(f.x - q.x, f.y - q.y)));
    const C = [1, -1].map(s => ({ x: p.x + (-vy * s * .85 + vx * .25) * r, y: p.y + (vx * s * .85 + vy * .25) * r })).filter(ok).sort((a, b) => far(b) - far(a));
    return C[0] || churchFit({ x: p.x + vx * r * .6, y: p.y + vy * r * .6 }); };
  window.__auto = () => { const F = window.__F;
    for (const e of c.foes) if (e.kind === 'whirl') { e.cd = Math.max(e.cd || 0, 5); e.wind = 0; e.spin = 0; }      /* MELO 2026-12-23: no whirlwind winds up or spins in the first fight */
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