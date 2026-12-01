#!/usr/bin/env node
// A playthrough from a blank save, for looking at the game after each change (MELO 2026-11-18): the real game in a headless
// browser, driven step by step through its core loop (title, town, ramen shop, a customer served, the coin taken, the coffee
// house, selling at the ramen shop's box, the library, the tower, the church fight), a screenshot after each step, by day and at night.
// Taps go through the canvas like a finger's where the game shows where a thing is; otherwise the game's own entry points.
// Time is stepped by hand (frame()), so every run plays the same.
//
// usage: node tools/playthrough.cjs [outDir=playthrough] [page=index.html]
// writes  <outDir>/NN_step.png, <outDir>/report.json (each step: ok, notes), <outDir>/report.md, <outDir>/errors.txt
// exits 1 if the page threw an error or a step failed. Needs the `playwright` package (PW=<path> to point at another copy).
const path = require('path'), fs = require('fs');
const { chromium } = require(process.env.PW || 'playwright');
const OUT = path.resolve(process.argv[2] || 'playthrough'), PAGE = path.resolve(process.argv[3] || 'index.html');

(async () => {
  fs.rmSync(OUT, { recursive: true, force: true }); fs.mkdirSync(OUT, { recursive: true });
  const b = await chromium.launch({ args: ['--no-sandbox', '--autoplay-policy=no-user-gesture-required'] });
  const p = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, hasTouch: false });
  const errors = [], steps = []; let n = 0;
  p.on('pageerror', e => errors.push('pageerror: ' + e.message + ' ' + (e.stack || '').split('\n')[1]));
  p.on('console', m => { if (m.type() === 'error') errors.push('console: ' + m.text()); });
  await p.goto('file://' + PAGE); await p.evaluate(() => { localStorage.clear(); }); await p.reload(); await p.waitForTimeout(1500);
  await p.evaluate(() => { window.requestAnimationFrame = () => 0; });      // the clock is ours from here on

  const js = (f, a) => p.evaluate(f, a);
  const tick = (sec = .5) => js(s => { for (let i = 0; i < Math.round(s * 30); i++) frame(last + 1000 / 30); }, sec);
  const tap = async (x, y) => { await p.mouse.move(x, y); await p.mouse.down(); await p.mouse.up(); await tick(.1); };
  const state = () => js(() => ({ mode, n: +G.n.toFixed(2), coins: save.coins, cards: Object.assign({}, save.cards), say: (stall.ownSayT > 0 && stall.ownSay) || (bar.mySayT > 0 && bar.mySay) || (bar.keepSayT > 0 && bar.keepSay) || (bar.boxSayT > 0 && bar.boxSay) || '' }));
  const step = async (name, fn) => {
    const rec = { n: ++n, name, ok: true, notes: [] }, note = s => rec.notes.push(s);
    try { const r = await fn(note); if (r === false) rec.ok = false; } catch (e) { rec.ok = false; note('threw: ' + e.message); }
    rec.state = await state().catch(() => null);
    const file = `${String(n).padStart(2, '0')}_${name}.png`; await p.screenshot({ path: path.join(OUT, file) }); rec.shot = file;
    steps.push(rec); console.log(`${rec.ok ? 'ok  ' : 'FAIL'} ${file} ${rec.notes.join('; ')}`);
    return rec.ok;
  };
  const until = async (cond, sec, dt = .2) => { for (let t = 0; t < sec; t += dt) { if (await js(cond)) return true; await tick(dt); } return js(cond); };

  await step('title_lang_fade', async note => {      // the language button waits for the title (MELO 2026-12-01)
    const a = await js(() => { titleT0 = 0.4; frame(last + 1); return document.getElementById('lang').style.opacity; });
    const b2 = await js(() => { titleT0 = 5; frame(last + 1); return document.getElementById('lang').style.opacity; });
    note(`opacity before the title "${a}", after "${b2 || '1'}"`); return a === '0' && b2 === ''; });
  await step('new_game', async note => {
    const r = await js(() => ({ key: SAVEKEY, coins: save.coins, cards: Object.assign({}, save.cards) }));
    note(`key ${r.key}; coins ${r.coins}; cards ${JSON.stringify(r.cards)}`);
    return r.key === 'ramen_0118' && r.coins === 100 && r.cards.knife === 1 && r.cards.facet === 1 && !r.cards.recall; });
  await step('title_day', async note => { await js(() => { setLang('hans'); G.n = 0; nWant = () => 0; titleT0 = 5; }); await tick(2); const m = await js(() => mode); note('mode ' + m); return m === 'title'; });
  await step('town', async note => { await tap(195, 600); await tick(2); const m = await js(() => mode); note('after a tap: ' + m); if (m === 'title') { await js(() => { mode = 'world'; $('title').style.display = 'none'; }); note('a tap did not leave the title, forced'); return false; } return true; });

  // the ramen shop: walk to its door, a customer comes, cook and serve their order
  await step('ramen_shop', async note => { await js(() => goDoor('stall')); const ok = await until(() => mode === 'stall', 30); await tick(2); note(ok ? 'walked in' : 'never got in'); return ok; });
  await step('customer_waits', async note => { await js(() => { stall.spawn = 0; stall.moved = true; }); const ok = await until(() => stall.seats.some(c => c && c.state === 'wait'), 25); note(ok ? 'order: ' + JSON.stringify(await js(() => stall.seats.find(c => c && c.state === 'wait').want)) : 'no customer came'); return ok; });
  await step('cooking', async note => { const ok = await js(() => act('boil')); await until(() => stall.pot === 'done', 30); note('pot ' + await js(() => stall.pot)); return ok; });
  await step('bowl_made', async note => {
    const ok = await js(() => { const i = waiting()[0], w = stall.seats[i].want, r = [act('scoop'), act('put'), act('soup')]; for (const k of MORE) for (let j = 0; j < (w[k] === true ? 1 : +w[k] || 0); j++) r.push(act(k)); return r.every(Boolean); });
    await tick(1); note('bowl ' + JSON.stringify(await js(() => stall.bowl))); return ok; });
  await step('served', async note => { const ok = await js(() => act('serve')); await tick(1.5); note(ok ? 'served' : 'serve refused'); return ok; });
  await step('coin_left', async note => { const ok = await until(() => stall.coins.some(Boolean), 20); await tick(1); note(ok ? 'a coin on the counter' : 'no coin (customer unhappy?)'); return ok; });
  await step('coin_taken', async note => {
    const at = await js(() => { const c = stall.coins.find(c => c && c.at); return c && c.at; }); if (!at) { note('no coin to tap'); return false; }
    const c0 = await js(() => save.coins); await tap(at[0], at[1]); await tick(1.5); const c1 = await js(() => save.coins); note(`coins ${c0} -> ${c1}`); return c1 === c0 + 1; });
  await step('backpack_in_shop', async note => { await tick(.3); const v = await js(() => getComputedStyle(document.getElementById('bag')).display); note('bag button ' + v); return v !== 'none'; });      // the backpack is in the ramen shop: things are sold there (MELO 2026-11-28)
  await step('ramen_shop_night', async () => { await js(() => { G.n = 1; nWant = () => 1; }); await tick(1.5); });

  // the coffee house: take the iced coffee, a turn of the gift machine, then the shipping box
  await step('coffee_house', async note => { await js(() => { G.n = 0; nWant = () => 0; G.t = 1; bar.taken = null; save.coffeeTaken = null; leaveStall(); }); await tick(1); await js(() => goDoor('bar')); const ok = await until(() => mode === 'bar', 30); await tick(2); note(ok ? 'walked in' : 'never got in'); return ok; });
  await step('iced_coffee', async note => {
    const h = await js(() => BARHIT.take); if (!h) { note('no coffee out (already taken this half-day?)'); return true; }
    const d0 = await js(() => cardN('coffee')), c0 = await js(() => save.coins); await tap(h[0], h[1]); await tick(2); const d1 = await js(() => cardN('coffee')), c1 = await js(() => save.coins); note(`coffee ${d0} -> ${d1}, coins ${c0} -> ${c1}`); return d1 === d0 + 1 && c1 === c0 - 1; });      // a coin for it (MELO 2026-11-28)
  await step('sell_mode', async note => { const h = await js(() => SHIPHIT && [SHIPHIT[0], SHIPHIT[1]]); if (!h) { note('no selling box'); return false; } await tap(h[0], h[1]); await tick(1); const r0 = await js(() => [SHIP.wait, SHIP.sayT > 0 ? SHIP.say : '', bag.open]); await tap(h[0], h[1]); await tick(1); const r = await js(() => bag.open && bag.sell); note(`first tap: the box says: ${r0[1] || '(nothing)'} (open ${r0[2]}); second tap: selling ${r}`); return r0[0] && !!r0[1] && !r0[2] && r; });      // empty, the box first says what it is for; the next tap opens it (MELO 2026-11-29)
  await step('sell_tap', async note => {
    const has = await js(() => { save.cards.guard = (save.cards.guard || 0) + 1; return true; }); await tick(.3);
    const hit = await js(() => { const c = bag.cell, h = bag.hits.find(h => h[2] === 'guard'); return h && [h[0] + c / 2, h[1] + c / 2]; }); if (!hit) { note('ring not in the backpack'); return false; }
    await tap(hit[0], hit[1]); await tick(.5); const r = await js(() => [bag.sel, (bag.desc && bag.pick && bag.desc.pick === bag.pick && bag.desc.txt) || '']); note(`picked ${r[0]}, over it: ${r[1] || '(nothing)'}`); return has && r[0] === 'guard' && /[：:]/.test(r[1]); });      // with the box open too, a tap says what the thing is, over the thing itself (MELO 2026-11-22; 2026-12-01)
  await step('sold', async note => {      // into the box's place, the backpack shut, then the server pays (MELO 2026-11-29)
    const pr = await js(() => sellPrice('guard')), hit = await js(() => { const c = bag.cell, h = bag.hits.find(h => h[2] === 'guard'); return h && [h[0] + c / 2, h[1] + c / 2]; }), to = await js(() => (bag.spots.find(s => s[2] === 'v0') || []).slice(0, 2)), c0 = await js(() => save.coins);
    await tap(to[0], to[1]); await tick(.5); const inBox = await js(() => sellHas()); await js(() => { bag.open = bag.sell = false; }); await tick(.8);      /* the ring was picked by the tap before: a tap on the box's place puts it in (MELO 2026-11-29: no dragging) */
    const k = await js(() => BARHIT.keeper); await tap(k[0], k[1]); await tick(2.5); const c1 = await js(() => save.coins); note(`in the box ${inBox}; coins ${c0} -> ${c1} (price ${pr})`); return inBox && c1 === c0 + pr; });
  await step('shop_again', async note => { await js(() => { leaveBar(); fade = 0; player.path = []; player.enter = false; }); await tick(1); await js(() => goDoor('stall')); const ok = await until(() => mode === 'stall', 30); await tick(2); note(ok ? 'back in the ramen shop' : 'never got in'); return ok; });
  await step('backpack', async note => { await js(() => { bag.open = bag.sell = bag.store = false; leaveStall(); fade = 0; }); await tick(1); await js(() => document.getElementById('bag').click()); await tick(.8); return js(() => bag.open); });

  // the other places
  for (const [name, door, inMode] of [['library', 'lib', 'lib'], ['tower', 'tower', 'tower']])
    await step(name, async note => { await js(() => { bag.open = bag.sell = false; mode = 'world'; fade = 0; player.path = []; player.enter = false; }); await tick(.5); await js(d => goDoor(d), door); const ok = await until(m => mode === m, 40, .25).catch(() => false) || await js(m => mode === m, inMode); await tick(2); note(ok ? 'in' : 'never got in, mode ' + await js(() => mode)); return ok; });
  await step('church', async note => { await js(() => { bag.open = bag.sell = false; mode = 'world'; fade = 0; enterChurch(); fade = 0; }); await tick(2); const ok = await js(() => mode === 'church'); note(ok ? 'in (over the bridge)' : 'not in'); return ok; });
  await step('church_fight', async note => {
    await js(() => { const c = church; c.p.x = TORCH[0] + .6; c.p.y = TORCH[1]; c.p.tx = c.p.x; c.p.ty = c.p.y; }); await tick(.3); const q = await js(() => { const q = chv.P(TORCH[0], TORCH[1]); return [q[0], q[1] - chv.s * .64]; }); await tap(q[0], q[1]);
    const ok = await until(() => church.fight, 20); await tick(4); note(ok ? 'fight on, foes ' + await js(() => church.foes.length) : 'the torch did not start a fight'); return ok; });

  // acceptance: the newer things, each checked by what it does (MELO 2026-12-01)
  const cellOf = id => js(id => { const c = bag.cell, h = bag.hits.find(h => h[2] === id); return h && [h[0] + (h[4] || c) / 2, h[1] + (h[4] || c) / 2]; }, id);
  const spotOf = pl => js(pl => { const s = bag.spots.find(s => s[2] === pl); return s && [s[0], s[1]]; }, pl);
  const openBag = async () => { await js(() => { bag.open = false; bag.pick = null; bag.desc = null; document.getElementById('bag').click(); }); await tick(.8); };
  const shut = () => js(() => { bag.open = bag.sell = bag.store = bag.forge = false; bag.pick = null; bag.desc = null; });
  const goIn = async (f, m) => { await shut(); await js(() => { mode = 'world'; fade = 0; player.path = []; player.enter = false; }); await tick(.3); await js(f); await tick(.3); await js(() => { fade = 0; }); await tick(1.5); return js(m => mode === m, m); };
  const noteTxt = () => js(() => (bag.desc && bag.desc.note && bag.desc.note.txt) || '');
  await step('acc_library_stone', async note => {
    await goIn(() => enterLib(), 'lib'); const st = await js(() => lib.stone && LHIT.stone && LHIT.stone.slice(0, 2));
    if (!st) { note('no stone under the window'); return false; }
    await tap(st[0], st[1]); await tick(1.5); const got = await js(() => cardN('recall'));
    await goIn(() => enterLib(), 'lib'); const again = await js(() => lib.stone);
    note(`stone under the window; tapped: recall ${got}; next visit stone ${again}`); return got === 1 && !again; });
  await step('acc_pick_bubble', async note => {
    await openBag(); const c = await cellOf('recall'); await tap(c[0], c[1]); await tick(.4);
    const r = await js(() => ({ pick: bag.pick && bag.pick.id, desc: bag.desc && bag.desc.txt, lit: bag.spots.filter(s => pickOk(bag.pick, s[2])).length }));
    note(`picked ${r.pick}; over it: ${r.desc}; lit places ${r.lit}`); return r.pick === 'recall' && /回城之石/.test(r.desc || '') && r.lit > 0; });
  await step('acc_floor_swap', async note => {
    await js(() => { save.cards.ruby = 1; groundPut('lib', 'sapph', 1.5, 2.5, 0, 1); }); await openBag(); await tick(.6);
    const c = await cellOf('ruby'); await tap(c[0], c[1]); await tick(.4);
    const g = await js(() => { const g = GND.L.find(g => g.id === 'sapph'); return g && g.at && g.at.slice(0, 2); }); if (!g) { note('no sapphire on the floor'); return false; }
    await tap(g[0], g[1]); await tick(1.5);
    const r = await js(() => ({ ruby: cardN('ruby'), sapph: cardN('sapph'), floor: GND.L.map(g => g.id) }));
    note(`after the swap: ruby ${r.ruby}, sapphire ${r.sapph}, on the floor ${r.floor.join(',')}`); return r.ruby === 0 && r.sapph === 1 && r.floor.includes('ruby') && !r.floor.includes('sapph'); });
  await step('acc_recall_town', async note => {
    await openBag(); const c = await cellOf('recall'); await tap(c[0], c[1]); await tick(.3);
    const a = await js(() => recallAim()); await tap(a.fx, a.fy - a.K * 0.8); await tick(.3);
    const r = await js(() => ({ mode, pick: bag.pick && bag.pick.id })); const t = await noteTxt();
    note(`chef tapped in the library: "${t}", still picked ${r.pick}, mode ${r.mode}`); return r.mode === 'lib' && r.pick === 'recall' && t === '在小镇无法使用。'; });
  await step('acc_refuse_sell', async note => {
    const ok = await goIn(() => enterBar(), 'bar'); if (!ok) { note('not in the coffee house'); return false; }
    await js(() => { SHIP.wait = false; bag.open = true; bag.sell = true; bag.pick = null; }); await tick(.8);
    const out = [];
    for (const id of ['recall', 'coin']) {
      const c = await cellOf(id); await tap(c[0], c[1]); await tick(.3); const v = await spotOf('v0'); await tap(v[0], v[1]); await tick(.3);
      const t = await noteTxt(), pk = await js(() => bag.pick && bag.pick.id); out.push(`${id}: "${t}" still picked ${pk}`);
      if (!(t.startsWith('无法售卖') && pk === id)) { note(out.join('; ')); return false; }
      await tap(c[0], c[1]); await tick(.3);
    }
    note(out.join('; ') + `; box empty ${!(await js(() => sellHas()))}`); return !(await js(() => sellHas())); });
  await step('acc_refuse_forge', async note => {
    const ok = await goIn(() => enterAlch(), 'alch'); if (!ok) { note('not in the alchemist'); return false; }
    await js(() => furnaceOpen()); await tick(.8);
    const c = await cellOf('recall'); await tap(c[0], c[1]); await tick(.3);
    const R = await js(() => alc.fslotR && alc.fslotR[0]); await tap((R[0] + R[2]) / 2, (R[1] + R[3]) / 2); await tick(.3);
    const t = await noteTxt(), r = await js(() => ({ pick: bag.pick && bag.pick.id, fs: (save.fslots || []).filter(Boolean) }));
    note(`recall on the furnace: "${t}", still picked ${r.pick}, furnace ${JSON.stringify(r.fs)}`); return t === '无法锻造回城之石。' && r.pick === 'recall' && !r.fs.length; });
  await step('acc_forge', async note => {
    await js(() => { bag.pick = null; bag.desc = null; save.cards.ruby = 1; save.coins = Math.max(save.coins, 200); }); await tick(.5);
    for (const [k, id] of ['facet', 'ruby'].entries()) { const c = await cellOf(id); await tap(c[0], c[1]); await tick(.3); const R = await js(k => alc.fslotR[k], k); await tap((R[0] + R[2]) / 2, (R[1] + R[3]) / 2); await tick(.3); }
    const fs0 = await js(() => (save.fslots || []).filter(Boolean)); await shut(); await tick(.3);
    const c0 = await js(() => save.coins); await js(() => alchTalk()); await tick(1); const started = await js(() => !!save.forge);
    const before = await js(() => Object.keys(save.cards).filter(k => cardN(k) > 0));
    await js(() => { G.t += FORGE_T + 1; }); await tick(.5); await js(() => alchTalk()); await tick(2);
    const after = await js(() => Object.keys(save.cards).filter(k => cardN(k) > 0)), got = after.filter(k => !before.includes(k));
    note(`furnace ${JSON.stringify(fs0)}; started ${started} (coins ${c0} -> ${await js(() => save.coins)}); after five hours got ${got.join(',') || 'nothing'}`);
    return fs0.length === 2 && started && got.length > 0 && !(await js(() => save.forge)); });
  await step('acc_drinks', async note => {
    await goIn(() => { enterLib(); }, 'lib'); await js(() => { save.cards.coffee = 2; save.equip.drink = 'coffee'; save.equip.drink2 = 'coffee'; save.hp = 6; }); await tick(.5);
    const w = await js(() => hudDrink.map(h => [h[0], h[1], h[2]])); const d = w.find(h => h[2] === 'drink'); if (!d || w.length < 2) { note('wells ' + JSON.stringify(w)); return false; }
    await tap(d[0], d[1]); await tick(.4); const full = await js(() => lib.say);
    await js(() => { save.hp = 3; }); await tick(.2); await tap(d[0], d[1]); await tick(1.2); const hp = await js(() => save.hp);
    note(`two wells ${w.map(h => h[2]).join(',')}; at full: "${full}"; at 3 hearts a coffee: hp ${hp}`); return full === '满血无法使用。' && hp === 6; });
  await step('acc_tower', async note => {
    await goIn(() => enterTower(), 'tower'); const s0 = await js(() => !tw.circle);
    const q = await js(() => tw.HIT.circle); await tap(q[0], q[1]); await tick(2);
    const lit = await js(() => ({ circle: tw.circle, dark: +tw.dark.toFixed(2) }));
    await js(() => { tw.pend = 'talk'; tw.tx = TMAN[0] + 0.75; tw.ty = TMAN[1] + 0.75; }); await until(() => tw.msay && /准备/.test(tw.msay.text), 12); const said = await js(() => tw.msay && tw.msay.text);
    await goIn(() => enterTower(), 'tower'); const fresh = await js(() => !tw.circle && tw.dark === 0);
    note(`sparkle (unlit) ${s0}; lit ${lit.circle}, dark ${lit.dark}; the storyteller: "${said}"; next visit unlit ${fresh}`); return s0 && lit.circle && lit.dark > 0.9 && said === '我想你已经做好准备。' && fresh; });
  await step('acc_recall_church', async note => {
    await goIn(() => { enterChurch(); }, 'church');
    await js(() => { const c = church; c.p.x = TORCH[0] + .6; c.p.y = TORCH[1]; c.p.tx = c.p.x; c.p.ty = c.p.y; }); await tick(.3); const tq = await js(() => { const q = chv.P(TORCH[0], TORCH[1]); return [q[0], q[1] - chv.s * .64]; }); await tap(tq[0], tq[1]);
    const fight = await until(() => church.fight, 20); await tick(2);
    await openBag(); const c = await cellOf('recall'); await tap(c[0], c[1]); await tick(.3); const a = await js(() => recallAim());
    if (!a || !a.ok) { note('no blue ring: ' + JSON.stringify(a)); return false; }
    const hp1 = await js(() => church.hp); await tap(a.fx, a.fy - a.K * 0.8); const home = await until(() => mode === 'world' && !recallFx, 6); await tick(1);
    const r = await js(() => ({ mode, x: player.x, y: player.y, hp: save.hp, bag: bag.open }));
    note(`fight ${fight}; blue ring ${a.ok}; tapped the chef: mode ${r.mode} at (${r.x}, ${r.y}), hearts ${hp1} when tapped -> ${r.hp} in town (no healing)`); return fight && home && r.x === -2.5 && r.y === 3.5 && r.hp <= hp1 && !r.bag; });
  await step('town_night', async () => { await js(() => { church.fight = false; church.foes = []; mode = 'world'; fade = 0; G.n = 1; nWant = () => 1; zoomTarget = 1; }); await tick(3); });
  await step('title_night', async () => { await js(() => { mode = 'title'; titleT0 = 5; }); await tick(2); });

  const failed = steps.filter(s => !s.ok);
  fs.writeFileSync(path.join(OUT, 'report.json'), JSON.stringify({ page: PAGE, when: new Date().toISOString(), steps, errors }, null, 1));
  fs.writeFileSync(path.join(OUT, 'errors.txt'), errors.join('\n') || 'none\n');
  fs.writeFileSync(path.join(OUT, 'report.md'), `# Playthrough\n\n${steps.length - failed.length}/${steps.length} steps ok, ${errors.length} page errors\n\n| # | step | ok | notes |\n|---|---|---|---|\n` + steps.map(s => `| ${s.n} | ${s.name} | ${s.ok ? '✓' : '✗'} | ${s.notes.join('; ').replace(/\|/g, '/')} |`).join('\n') + '\n\n' + (errors.length ? '## Errors\n\n' + errors.map(e => '- ' + e).join('\n') + '\n' : ''));
  console.log(`\n${steps.length - failed.length}/${steps.length} steps ok, ${errors.length} page errors`);
  await b.close(); process.exit(failed.length || errors.length ? 1 : 0);
})();
