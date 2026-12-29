#!/usr/bin/env node
// A playthrough from a blank save, for looking at the game after each change (MELO 2026-11-18): the real game in a headless
// browser, driven step by step through its core loop (title, town, ramen shop, a customer served, the coin taken, the coffee
// house, selling at the ramen shop's box, the library, the tower, the church fight, chapter two in the thicket), a screenshot after each step, by day and at night.
// Taps go through the canvas like a finger's where the game shows where a thing is; otherwise the game's own entry points.
// Time is stepped by hand (frame()), so every run plays the same.
//
// usage: node tools/playthrough.cjs [outDir=playthrough] [page=index.html]
// writes  <outDir>/NN_step.png, <outDir>/report.json (each step: ok, notes), <outDir>/report.md, <outDir>/errors.txt
// Kept apart from the game (MELO 2026-12-01): it reads and pokes the game's state from outside, in a throwaway headless browser
// (its own localStorage, no Game Center, no network); it never writes to index.html or adds test hooks to it. When a step
// fails because the game changed on purpose, the step is fixed, never the game bent to the test.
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
    try { const r = await fn(note); if (r === false) rec.ok = false; } catch (e) { rec.ok = false; note('threw: ' + e.message + ' @' + ((e.stack || '').split('\n').find(l => /playthrough\.cjs/.test(l)) || '').trim()); }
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
    return r.key === 'ramen_0120' && r.coins === 100 && r.cards.knife === 1 && r.cards.facet === 1 && !r.cards.recall; });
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
    const c0 = await js(() => save.coins); await tap(at[0], at[1]); await tick(1.5); const c1 = await js(() => save.coins); const pay = await js(() => BOWLPAY); note(`coins ${c0} -> ${c1}`); return c1 === c0 + pay || c1 === c0 + 2 * pay; });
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
  await step('acc_recall_town', async note => {
    await openBag(); const c = await cellOf('recall'); await tap(c[0], c[1]); await tick(.3);
    const a = await js(() => recallAim()); await tap(a.fx, a.fy - a.K * 0.8); await tick(.3);
    const r = await js(() => ({ mode, pick: bag.pick && bag.pick.id })); const t = await noteTxt();
    note(`chef tapped in the library: "${t}", still picked ${r.pick}, mode ${r.mode}`); return r.mode === 'lib' && r.pick === 'recall' && t === '在小镇无法使用。'; });
  const freeSpot = () => js(() => { const occ = new Set(bag.hits.map(h => h[3])); const sp = bag.spots.find(s => typeof s[2] === 'number' && !occ.has(s[2])); return sp && [sp[0], sp[1]]; });
  const outOf = (id, pre) => js(([id, pre]) => { const h = bag.hits.find(h => h[2] === id && String(h[3]).startsWith(pre)); return h && [h[0] + (h[4] || bag.cell) / 2, h[1] + (h[4] || bag.cell) / 2]; }, [id, pre]);
  await step('acc_sell_any', async note => {      // the selling box takes anything and is sold whole or not at all (MELO 2026-12-01): nothing said as things go in; the sparkle over her whenever anything is in it, buyable or not; with coins or the recall stone in it, tapped she sells nothing and says what she cannot buy
    const ok = await goIn(() => enterBar(), 'bar'); if (!ok) { note('not in the coffee house'); return false; }
    await js(() => { save.cards.coffee = (save.cards.coffee || 0) + 1; save.coins = 40; SHIP.wait = false; bag.open = true; bag.sell = true; bag.pick = null; bar.keepSayT = 0; }); await tick(.8);
    const sp = () => js(() => sellHas()), box = () => js(() => JSON.stringify(save.sellBox));
    for (const [id, v] of [['recall', 'v0'], ['coin', 'v1'], ['coffee', 'v2']]) { const c = await cellOf(id); await tap(c[0], c[1]); await tick(.3); const q = await spotOf(v); await tap(q[0], q[1]); await tick(.6); }
    const said0 = await js(() => bar.keepSayT > 0 ? bar.keepSay : ''), sp0 = await sp(), in0 = await box();
    await shut(); await tick(1.5); await js(() => { bar.keepSay = ''; bar.keepSayT = 0; }); let k = await js(() => BARHIT.keeper); await tap(k[0], k[1]); await tick(2);      /* her line from before wiped: only what she says to this tap counts (it was missed now and then, and the last step's line read instead) */
    if (!(await js(() => bar.keepSayT > 0))) { k = await js(() => BARHIT.keeper); await tap(k[0], k[1]); await tick(2); }
    const say1 = await js(() => bar.keepSay), c1 = await js(() => save.coins), left1 = await box();
    await js(() => { SHIP.wait = false; bag.open = true; bag.sell = true; bag.pick = null; }); await tick(.8);
    for (const id of ['recall', 'coin']) { const c = await outOf(id, 'v'); if (!c) break; await tap(c[0], c[1]); await tick(.3); const q = await freeSpot(); await tap(q[0], q[1]); await tick(.6); }
    const sp2 = await sp(), in2 = await box(); await shut(); await tick(1.5); const c2 = await js(() => save.coins); await js(() => { bar.keepSay = ''; bar.keepSayT = 0; }); k = await js(() => BARHIT.keeper); await tap(k[0], k[1]); await tick(2.5);
    if (!(await js(() => bar.keepSayT > 0))) { k = await js(() => BARHIT.keeper); await tap(k[0], k[1]); await tick(2.5); }
    const say3 = await js(() => bar.keepSay), c3 = await js(() => save.coins), left3 = await box(), recall = await js(() => cardN('recall'));
    note(`recall, coins, coffee in: said "${said0}", sparkle ${sp0}, box ${in0}; tapped: "${say1}", coins ${c1}, box ${left1}; recall and coins taken out: sparkle ${sp2}, box ${in2}; tapped: "${say3}", coins ${c2} -> ${c3}, box ${left3}`);
    return !said0 && sp0 && /^我不收回城之石、金币/.test(say1) && c1 === 0 && left1 === in0 && sp2 && in2 === '{"coffee":1}' && /一共 1 金币/.test(say3) && c3 === c2 + 1 && left3 === '{}' && recall === 1 && c2 === 40; });
  await step('acc_forge_any', async note => {      // the furnace takes anything (MELO 2026-12-01): nothing said as things go in; the sparkle over her whenever anything is in it (forgeable or not); tapped, she says why it cannot be forged
    const ok = await goIn(() => enterAlch(), 'alch'); if (!ok) { note('not in the alchemist'); return false; }
    const uq = await js(() => {      /* a backpack of just these (with room to take things back out), put back as it was afterwards */
      window.__keep = JSON.stringify({ cards: save.cards, equip: save.equip, bagPos: save.bagPos, coins: save.coins });
      const u = newUq('sword', 1, [['fire', 10]]);
      save.cards = { coffee: 1, flower: 1, ruby: 2, facet: 1, knife: 1, recall: 1, [u]: 1 }; save.equip = {}; save.bagPos = {}; save.coins = 200;
      save.forge = null; save.fslots = []; alc.aSayT = 0; furnaceOpen(); return u; }); await tick(.8);
    const put = async (id, k) => { const c = await js(id => { const h = bag.hits.find(h => h[2] === id && typeof h[3] === 'number'); return h && [h[0] + (h[4] || bag.cell) / 2, h[1] + (h[4] || bag.cell) / 2]; }, id);      /* from the backpack, not the one already in the furnace */ if (!c) { out.push('no ' + id + ' in the backpack'); return false; } await tap(c[0], c[1]); await tick(.3); const R = await js(k => alc.fslotR && alc.fslotR[k], k); if (!R) { out.push(`no furnace place ${k} for ${id} (furnace ${JSON.stringify(await js(() => save.fslots))}, picked ${await js(() => bag.pick && bag.pick.id)})`); return false; } await tap((R[0] + R[2]) / 2, (R[1] + R[3]) / 2); await tick(.5); return true; };
    const sparkle = () => js(() => !save.forge && (save.fslots || []).some(Boolean));
    const take = async ids => { await js(() => furnaceOpen()); await tick(.8); for (const id of ids) { const c = await outOf(id, 'f'); if (!c) return false; await tap(c[0], c[1]); await tick(.3); const q = (await js(id => { const h = bag.hits.find(h => h[2] === id && typeof h[3] === 'number'); return h && [h[0] + (h[4] || bag.cell) / 2, h[1] + (h[4] || bag.cell) / 2]; }, id)) || (await freeSpot()); if (!q) return false;      /* onto its own stack, else an empty place */ await tap(q[0], q[1]); await tick(.6); } return true; };
    const CASES = [      // [what goes in, what she says to it; '' : it can be forged]
      [['coin', 'ruby'], '我不能用金币锻造。'], [['recall', 'ruby'], '我不能用回城之石锻造。'], [['coffee', 'ruby'], '我不能用咖啡锻造。'], [['flower', 'ruby'], '我不能用鲜花锻造。'],
      [['facet', 'knife', 'ruby'], '一次只能锻造一件装备。'], [[uq, 'ruby'], '只能拿基础装备锻造。'], [['ruby'], '至少放两样。'], [['facet'], '还要放矿石才能锻造。'],
      [['facet', 'ruby'], ''], [['ruby', 'ruby'], ''],
    ];
    const out = []; let good = true; const coins0 = await js(() => save.coins);
    for (const [ids, want] of CASES) {
      await js(() => { alc.aSayT = 0; furnaceOpen(); }); await tick(.5);
      for (const [k, id] of ids.entries()) await put(id, k);
      const said = await js(() => alc.aSayT > 0 ? alc.aSay : ''), fs = await js(() => (save.fslots || []).filter(Boolean).length);
      await shut(); await tick(1); const sp = await sparkle(); const why = await js(() => forgeWhy(save.fslots) || '');
      let talk = '', lit = false;
      if (want) { await js(() => { alc.aSayT = 0; alchTalk(); }); await tick(.5); talk = await js(() => alc.aSay); lit = await js(() => !!save.forge); }
      const back = await take(ids); const left = await js(() => (save.fslots || []).filter(Boolean).length);
      const name = ids.map(x => x === uq ? 'forged sword' : x).join('+');
      out.push(`${name}: in ${fs}/${ids.length}${said ? ', said "' + said + '"' : ''}, sparkle ${sp}${want ? `, tapped: "${talk}"${lit ? ' LIT' : ''}` : ''}${back && !left ? '' : ', NOT taken back'}`);
      if (fs !== ids.length || said || !sp || (want && (talk !== want || lit)) || (!want && why) || !back || left) good = false;
    }
    const coins1 = await js(() => save.coins);
    await shut(); await js(() => { const k = JSON.parse(window.__keep); Object.assign(save, k); save.fslots = []; saveNow(); });
    note(out.join('; ') + `; coins ${coins0} -> ${coins1}`); return good && coins1 === coins0; });
  await step('acc_forge', async note => {
    await js(() => { bag.pick = null; bag.desc = null; save.cards.ruby = 1; save.cards.facet = cardN('facet') + 1; /* one more than the one in his hand (a new game starts holding the ladle), so one lies in the backpack */ save.coins = Math.max(save.coins, 200); save.forge = null; save.fslots = []; furnaceOpen(); }); await tick(.8);
    for (const [k, id] of ['facet', 'ruby'].entries()) { const c = await js(id => { const h = bag.hits.find(h => h[2] === id && typeof h[3] === 'number'); return h && [h[0] + (h[4] || bag.cell) / 2, h[1] + (h[4] || bag.cell) / 2]; }, id); await tap(c[0], c[1]); await tick(.3); const R = await js(k => alc.fslotR[k], k); await tap((R[0] + R[2]) / 2, (R[1] + R[3]) / 2); await tick(.3); }
    const fs0 = await js(() => (save.fslots || []).filter(Boolean)); await shut(); await tick(.3);
    const c0 = await js(() => save.coins); await js(() => alchTalk()); await tick(1); const started = await js(() => !!save.forge);
    const before = await js(() => Object.keys(save.cards).filter(k => cardN(k) > 0));
    await js(() => { G.t += FORGE_T + 1; }); await tick(.5); await js(() => alchTalk()); await tick(2);
    const after = await js(() => Object.keys(save.cards).filter(k => cardN(k) > 0)), got = after.filter(k => !before.includes(k));
    note(`furnace ${JSON.stringify(fs0)}; started ${started} (coins ${c0} -> ${await js(() => save.coins)}); after five hours got ${got.join(',') || 'nothing'}`);
    return fs0.length === 2 && started && got.length > 0 && !(await js(() => save.forge)); });
  await step('acc_drinks', async note => {
    await js(() => { save.hp = 5; }); await goIn(() => { enterLib(); }, 'lib'); await js(() => { save.cards.coffee = 2; save.equip.drink = 'coffee'; save.equip.drink2 = 'coffee'; save.hp = 6; }); await tick(.5);
    const w = await js(() => hudDrink.map(h => [h[0], h[1], h[2]])); const d = w.find(h => h[2] === 'drink'); if (!d || w.length < 2) { note('wells ' + JSON.stringify(w)); return false; }
    const n0 = await js(() => cardN('coffee')); await js(() => { lib.say = null; }); await tap(d[0], d[1]); await tick(.4); const full = await js(() => (lib.say && lib.say.text) || lib.say || ''), n1 = await js(() => cardN('coffee'));
    await js(() => { save.hp = 3; }); await tick(.2); await tap(d[0], d[1]); await tick(1.2); const hp = await js(() => save.hp);
    note(`two wells ${w.map(h => h[2]).join(',')}; at full: said "${full}", coffee ${n0} -> ${n1}; at 3 hearts a coffee: hp ${hp}`); return !full && n1 === n0 && hp === 6; });
  await step('acc_tower', async note => {
    await goIn(() => enterTower(), 'tower'); const s0 = await js(() => !tw.circle);
    const q = await js(() => tw.HIT.circle); await tap(q[0], q[1]); await tick(2);
    const lit = await js(() => ({ circle: tw.circle, dark: +tw.dark.toFixed(2) }));
    await js(() => { tw.pend = 'talk'; tw.tx = TMAN[0] + 0.75; tw.ty = TMAN[1] + 0.75; }); await until(() => tw.msay && /准备/.test(tw.msay.text), 12); const said = await js(() => tw.msay && tw.msay.text);
    await goIn(() => enterTower(), 'tower'); const fresh = await js(() => !tw.circle && tw.dark === 0);
    note(`unlit on coming in ${s0}; lit ${lit.circle}, dark ${lit.dark}; the storyteller: "${said}"; next visit unlit ${fresh}`); return s0 && lit.circle && lit.dark > 0.9 && said === '我想你已经做好准备。' && fresh; });
  await step('acc_recall_church', async note => {
    await goIn(() => { enterChurch(); }, 'church');
    await js(() => { const c = church; c.p.x = TORCH[0] + .6; c.p.y = TORCH[1]; c.p.tx = c.p.x; c.p.ty = c.p.y; }); await tick(.3); const tq = await js(() => { const q = chv.P(TORCH[0], TORCH[1]); return [q[0], q[1] - chv.s * .64]; }); await tap(tq[0], tq[1]);
    const fight = await until(() => church.fight, 20); await tick(2);
    await openBag(); const c = await cellOf('recall'); await tap(c[0], c[1]); await tick(.3); const a = await js(() => recallAim());
    if (!a || !a.ok) { note('no blue ring: ' + JSON.stringify(a)); return false; }
    const hp1 = await js(() => church.hp); await tap(a.fx, a.fy - a.K * 0.8); const home = await until(() => mode === 'world' && !recallFx, 6); await tick(1);
    const r = await js(() => ({ mode, x: player.x, y: player.y, hr: HOMERING.slice(), hp: save.hp, bag: bag.open }));
    note(`fight ${fight}; blue ring ${a.ok}; tapped the chef: mode ${r.mode} at (${r.x}, ${r.y}), hearts ${hp1} when tapped -> ${r.hp} in town (no healing)`); return fight && home && r.x === r.hr[0] && r.y === r.hr[1] && r.hp <= hp1 && !r.bag; });
  // more acceptance (MELO 2026-12-01: 5–10 minutes is fine)
  await step('acc_floor_swap', async note => {      // as it happens in play: the backpack full, a round won, the chest's thing falls beside it; a thing lifted from the backpack swaps with it
    await goIn(() => enterChurch(), 'church'); await js(() => churchIgnite()); await tick(1);
    for (let t = 0; t < 120; t += .3) { if (await js(() => { const c = church; if (!c.fight) return 1; c.hp = 3; for (const f of c.foes) if (f.hp > 0) churchDamage(f, 99999); return 0; })) break; await tick(.3); }
    if (!(await until(() => church.chest && church.chest.a >= 1, 12))) { note('no chest'); return false; }
    const r0 = await js(() => {
      save.cards.ruby = Math.max(1, cardN('ruby'));
      window.__fill = []; for (const id of ['topaz', 'sapph1', 'diam', 'stone', 'ruby1', 'topaz1', 'diam1', 'stone1', 'flower']) if (looseN() < BAGN && !have(id)) { save.cards[id] = 1; window.__fill.push(id); }
      const ch = church.chest, was = ch.id; if (ch.id === 'coin' || have(ch.id) || roomFor([ch.id])) ch.id = 'sapph';      /* coins never overflow, and a stack already there takes it: then a sapphire shard, one of the chest's own */
      return { was, id: ch.id, loose: looseN(), room: roomFor([ch.id]) };
    });
    await js(() => { const c = church, p = c.p; p.x = p.tx = c.chest.x + 0.9; p.y = p.ty = c.chest.y; }); await tick(1.5);
    const q = await js(() => [church.chest.at[0], church.chest.at[1] - chv.s * 0.8 * 0.3]); await tap(q[0], q[1]); await tick(2);
    const fell = await js(id => gndL('church').some(g => g.id === id), r0.id), said = await js(() => church.banner);
    await openBag(); const c = await cellOf('ruby'); await tap(c[0], c[1]); await tick(.4);
    const g = await js(id => { const g = gndL('church').find(g => g.id === id); return g && g.at && g.at.slice(0, 2); }, r0.id); if (!g) { note(`chest ${r0.id}: nothing on the floor (${JSON.stringify(r0)})`); return false; }
    await tap(g[0], g[1]); await tick(1.5);
    const r = await js(id => ({ ruby: cardN('ruby'), got: cardN(id), floor: gndL('church').map(g => g.id) }), r0.id);
    await shut(); await js(() => { church.fight = false; for (const id of window.__fill) delete save.cards[id]; });      /* the backpack as it was before it was filled */
    note(`backpack ${r0.loose}/8, chest ${r0.was}${r0.was !== r0.id ? ' -> ' + r0.id : ''}: fell beside it ${fell} ("${said}"); ruby lifted, floor tapped: ruby ${r.ruby}, ${r0.id} ${r.got}, on the floor ${r.floor.join(',')}`);
    return !r0.room && fell && r.ruby === 0 && r.got === 1 && r.floor.includes('ruby') && !r.floor.includes(r0.id); });
  await step('acc_hud_rule', async note => {      // the hearts: in the town and the houses only while any is missing (filled up, they stay until the chef walks, then fade); always in the church and with the backpack open (MELO 2026-12-01)
    const shown = () => js(() => last - hudDrinkT <= 120);
    const out = {};
    for (const [k, f, hp] of [['town_full', 'world', 6], ['town_hurt', 'world', 4], ['stall_full', 'stall', 6], ['bar_hurt', 'bar', 4], ['lib_full', 'lib', 6], ['tower_full', 'tower', 6], ['alch_full', 'alch', 6], ['church_full', 'church', 6]]) {
      await shut(); await js(hp => { save.hp = hp; mode = 'title'; frame(last + 1); }, hp);
      await goIn({ world: () => {}, stall: () => enterStall(), bar: () => enterBar(), lib: () => enterLib(), tower: () => enterTower(), alch: () => enterAlch(), church: () => enterChurch() }[f], f); await js(() => { zoomTarget = 0; }); await tick(.5); out[k] = await shown();
    }
    await shut(); await js(() => { save.hp = 6; mode = 'title'; frame(last + 1); }); await goIn(() => enterStall(), 'stall'); await openBag(); out.stall_full_bag = await shown();
    {      /* in at three hearts, free drinks from the server until full: the hearts stay for the visit (MELO 2026-12-01) */
      await shut(); await js(() => { save.hp = 3; mode = 'title'; frame(last + 1); G.n = 0; nWant = () => 0; }); await goIn(() => enterBar(), 'bar'); const sips = [];
      for (let k = 1; k <= 6 && (await js(() => save.hp)) < 6; k++) {
        const kp = await js(() => BARHIT.keeper && BARHIT.keeper.slice(0, 2)); await tap(kp[0], kp[1]);
        let cup = null; for (let i = 0; i < 40 && !cup; i++) { await tick(.3); cup = await js(() => { const i = bar.cups.findIndex(c => c.full); return i >= 0 && BARHIT['cup' + i] && BARHIT['cup' + i].slice(0, 2); }); }
        if (!cup) break; await tap(cup[0], cup[1]); for (let i = 0; i < 30 && (await js(() => bar.pending)); i++) await tick(.3); await tick(1.5);
        sips.push(`${await js(() => save.hp)}${(await shown()) ? '' : ' (hidden!)'}`);
      }
      out.bar_free_drinks = sips.join('>'); out.bar_full_just_now = (await js(() => save.hp)) === 6 && sips.length === 1 && (await shown());      /* one drink fills them all (MELO, ca57e8a) */
      await tick(1.5); out.bar_full_2s = await shown(); await tick(3); out.bar_full_5s = await shown(); await js(() => { bar.x = 3.5; bar.y = 3.5; bar.path = []; barGo([1, 2], null); }); await tick(2.5); out.bar_full_walked = await shown();
      await js(() => document.getElementById('bag').click()); await tick(1); out.faded_then_bag = await shown(); await js(() => document.getElementById('bag').click()); await tick(1);
      await js(() => { SHIP.wait = false; bag.open = bag.sell = true; }); await tick(1); out.faded_then_sell_box = await shown(); await shut(); await tick(1); out.sell_box_shut = await shown();      /* faded away, the backpack and the selling box still bring them back */      /* full: they stay until the chef walks, then fade (MELO 2026-12-14) */
    }
    note(JSON.stringify(out));
    const want = { town_full: false, town_hurt: true, stall_full: false, bar_hurt: true, lib_full: false, tower_full: false, alch_full: false, church_full: true, stall_full_bag: true, bar_full_just_now: true, bar_full_2s: true, bar_full_5s: true, bar_full_walked: false, faded_then_bag: true, faded_then_sell_box: true, sell_box_shut: false };
    return Object.keys(want).every(k => out[k] === want[k]); });
  await step('acc_sound_button', async note => {      // off: the button stays, walking or not; on again: it stays until the chef walks, then fades and is gone, in a room and in the church (MELO 2026-12-14)
    const out = {}, snd = () => js(() => { const s = getComputedStyle(document.getElementById('snd')); return s.display !== 'none' && +s.opacity > .9; }), flip = () => js(() => document.getElementById('snd').click());
    for (const [k, f, walk] of [['bar', () => enterBar(), () => { bar.x = 3.5; bar.y = 3.5; bar.path = []; barGo([1, 2], null); }], ['church', () => enterChurch(), () => { church.p.x += .4; }]]) {
      await shut(); await js(() => { mode = 'title'; frame(last + 1); }); await goIn(f, k); out[k + '_on'] = await snd();
      await flip(); await tick(.3); await js(walk); await tick(.3); out[k + '_muted_walk'] = await snd(); await tick(3);
      await flip(); await tick(6); out[k + '_on_still'] = await snd(); await js(walk); await tick(2.5); out[k + '_on_walked'] = await snd(); await tick(2); out[k + '_on_after'] = await snd();
    }
    note(JSON.stringify(out));
    return Object.keys(out).every(k => out[k] === /_(muted_walk|on_still)$/.test(k)); });
  await step('acc_bag_stops', async note => {      // the backpack opened while the chef walks, by its button or by a box or the furnace: he stops first (the step he is on finished), nothing done on arriving, in every place (MELO 2026-12-01)
    const P = { world: () => [player.x, player.y], stall: () => [stall.owner.x, stall.owner.y], bar: () => [bar.x, bar.y], lib: () => [lib.x, lib.y], alch: () => [alc.x, alc.y], tower: () => [tw.x, tw.y], church: () => [church.p.x, church.p.y] };
    const IN = { world: () => { zoomTarget = 0; }, stall: () => enterStall(), bar: () => enterBar(), lib: () => enterLib(), alch: () => enterAlch(), tower: () => enterTower(), church: () => enterChurch() };
    const GO = {      // a long walk with something at its end: a door, leaving, the storyteller, the far end of the church
      world: () => { zoomTarget = 0; player.x = -2.5; player.y = 3.5; player.path = []; goDoor('tower'); },
      stall: () => { const s = stall, o = s.owner; o.x = 2.6; o.y = 0.7; /* from the counter: the walk out is shorter since 0.2.17 (no hook at its end), so he must start further off to still be walking when the box opens the backpack */ o.tx = SHOP_DOOR[0]; o.ty = SHOP_DOOR[1]; s.pend = null; s.leaving = true; },
      bar: () => { bar.x = 3.5; bar.y = 3.5; bar.path = []; barGo([0, 1], 'exit'); },
      lib: () => { lib.x = 3.5; lib.y = 1.5; lib.path = []; libGo([1, 3], 'exit'); },
      alch: () => { alc.x = 3.5; alc.y = 1.5; alc.path = []; alcGo([1, 3], 'exit'); },
      tower: () => { tw.x = tw.y = 3.5; tw.pend = 'talk'; tw.tx = TMAN[0] + 0.75; tw.ty = TMAN[1] + 0.75; },
      church: () => { const p = church.p; p.x = CX1 - 1.2; p.tx = CX0 + 1; p.ty = p.y; p.arrived = false; p.target = null; },      /* as a tap on the floor sets it */
    };
    const twice = h => async () => { const q = await js(h); if (!q) return false; await tap(q[0], q[1]); await tick(.2); if (!(await js(() => bag.open))) { await tap(q[0], q[1]); } return true; };      /* empty, a box or the furnace first says what it is; the next tap opens it */
    const OPEN = { button: async () => { await js(() => document.getElementById('bag').click()); return true; }, box: twice(() => SHIPHIT && [SHIPHIT[0], SHIPHIT[1]]), furnace: twice(() => AHIT.furnace && [AHIT.furnace[0], AHIT.furnace[1]]) };
    const CASES = [['world', 'button'], ['stall', 'button'], ['bar', 'button'], ['lib', 'button'], ['alch', 'button'], ['tower', 'button'], ['church', 'button'], ['bar', 'box'], ['stall', 'box'], ['alch', 'furnace']];
    const out = []; let ok = true;
    for (const [m, how] of CASES) {
      const pos = () => js(P[m]);
      if (!(await goIn(IN[m], m))) { out.push(m + ': not in'); ok = false; continue; }
      await js(() => { SHIP.wait = false; SHIP.sayT = 0; alc.fWait = false; alc.fSayT = 0; });
      await js(GO[m]); const a0 = await pos(); await tick(.3); const a = await pos();
      const did = await OPEN[how](); const b0 = await pos(); await tick(1.5); const b1 = await pos(); await tick(1.5); const b2 = await pos();
      const r = await js(m => ({ m: mode === m, open: bag.open, said: m === 'tower' ? !!tw.msay : false }), m);
      const d = (p, q) => +Math.hypot(p[0] - q[0], p[1] - q[1]).toFixed(2), walked = d(a0, a), on = d(b0, b1), rest = d(b1, b2);
      out.push(`${m} (${how}): walked ${walked}, then ${on} more, then ${rest}${r.m ? '' : ' LEFT'}${r.open ? '' : ' NOT OPEN'}${r.said ? ' TALKED' : ''}${did ? '' : ' NO TARGET'}`);
      if (!(did && walked > 0.1 && on <= 1.05 && rest === 0 && r.m && r.open && !r.said)) ok = false;
      await shut();
    }
    note(out.join('; ')); return ok; });
  await step('acc_langs', async note => {      // the three languages hold the same strings, and every thing has a name and a line in each
    const r = await js(() => {
      const out = [], keys = Object.keys(STR.hans);
      for (const l of ['hant', 'en']) {
        const miss = keys.filter(k => !(k in STR[l]) || typeof STR[l][k] !== typeof STR.hans[k] || (Array.isArray(STR.hans[k]) && STR[l][k].length !== STR.hans[k].length));
        const it = Object.keys(ITEMS).filter(id => !(STR[l].items[id] && STR[l].items[id][0] && STR[l].items[id][1]));
        if (miss.length || it.length) out.push(`${l}: missing ${miss.join(',')} items ${it.join(',')}`);
      }
      const it0 = Object.keys(ITEMS).filter(id => !(STR.hans.items[id] && STR.hans.items[id][0]));
      if (it0.length) out.push('hans items ' + it0.join(','));
      return { bad: out, n: keys.length, items: Object.keys(ITEMS).length };
    });
    const names = [];
    for (const l of ['hant', 'en', 'hans']) { await js(l => setLang(l), l); await tick(.3); names.push(await js(() => S().items.recall[0] + '/' + S().recallTown)); }
    note(`${r.n} strings, ${r.items} things; ${r.bad.join('; ') || 'nothing missing'}; ${names.join(' | ')}`); return !r.bad.length; });
  await step('acc_equip', async note => {      // a weapon goes only in the weapon place, a charm only in a charm place
    await goIn(() => enterLib(), 'lib'); await js(() => { save.cards.sword = (save.cards.sword || 0) + 1; save.cards.ring = (save.cards.ring || 0) + 1; }); await openBag();
    let c = await cellOf('sword'); await tap(c[0], c[1]); await tick(.3);
    const lit = await js(() => WEAR.filter(k => pickOk(bag.pick, k)));
    let s = await spotOf('weapon'); await tap(s[0], s[1]); await tick(1);
    const w = await js(() => save.equip.weapon);
    c = await cellOf('ring'); await tap(c[0], c[1]); await tick(.3);
    const lit2 = await js(() => WEAR.filter(k => pickOk(bag.pick, k)));
    s = await spotOf('acc'); await tap(s[0], s[1]); await tick(1);
    const a = await js(() => save.equip.acc);
    note(`sword lights ${lit.join(',')}, worn: ${w}; ring lights ${lit2.join(',')}, worn: ${a}`);
    return lit.join() === 'weapon' && w === 'sword' && lit2.every(k => /^acc/.test(k)) && lit2.length >= 1 && a === 'ring'; });
  await step('acc_stack', async note => {      // plain things stack in one place; forged ones each take their own
    await js(() => { for (const k of Object.keys(save.cards)) if (/^(topaz|sapph|diam|stone|ruby)\d?$/.test(k) || /^u\d+$/.test(k)) delete save.cards[k]; save.cards.topaz = 3; const a = newUq('sword', 1, [['fire', 10]]), b2 = newUq('sword', 1, [['fire', 12]]); save.cards[a] = 1; save.cards[b2] = 1; window.__uq = [a, b2]; });
    await openBag(); await tick(.4);
    const r = await js(() => ({ topaz: bag.hits.filter(h => h[2] === 'topaz').length, uq: window.__uq.map(u => bag.hits.filter(h => h[2] === u).length), n: rest('topaz') }));
    note(`three topaz shards in ${r.topaz} place(s) (count ${r.n}); two forged swords in ${r.uq.join('+')} place(s)`);
    await js(() => { for (const u of window.__uq) delete save.cards[u]; }); return r.topaz === 1 && r.n === 3 && r.uq[0] === 1 && r.uq[1] === 1; });
  await step('acc_storage', async note => {      // the ramen shop's chest: one thing at a time in, the coins as one heap, and back out
    const ok = await goIn(() => enterStall(), 'stall'); if (!ok) { note('not in the ramen shop'); return false; }
    await js(() => { save.coins = 120; bag.open = bag.store = true; bag.sell = false; bag.pick = null; }); await tick(.8);
    const t0 = await js(() => rest('topaz'));
    let c = await cellOf('topaz'); await tap(c[0], c[1]); await tick(.3); let s = await spotOf('s0'); await tap(s[0], s[1]); await tick(1);
    const t1 = await js(() => [rest('topaz'), storeN('topaz')]);
    c = await cellOf('coin'); await tap(c[0], c[1]); await tick(.3); s = await spotOf('s1'); await tap(s[0], s[1]); await tick(1);
    const k1 = await js(() => [save.coins, storeN('coin')]);
    const back = await js(() => { const h = bag.hits.find(h => h[2] === 'coin' && isStore(h[3])); const occ = new Set(bag.hits.map(h => h[3])); const sp = bag.spots.find(s => typeof s[2] === 'number' && !occ.has(s[2])); return h && sp && [h[0] + (h[4] || bag.cell) / 2, h[1] + (h[4] || bag.cell) / 2, sp[0], sp[1]]; });
    if (!back) { note('coins not shown in the chest'); return false; }
    await tap(back[0], back[1]); await tick(.3); await tap(back[2], back[3]); await tick(1);
    const k2 = await js(() => [save.coins, storeN('coin')]);
    note(`topaz ${t0} -> ${t1[0]} in the backpack, ${t1[1]} in the chest; coins in: backpack ${k1[0]}, chest ${k1[1]}; out: backpack ${k2[0]}, chest ${k2[1]}`);
    return t1[0] === t0 - 1 && t1[1] === 1 && k1[0] === 0 && k1[1] === 120 && k2[0] === 120 && k2[1] === 0; });
  await step('acc_coin_cap', async note => {      // the backpack holds 500 coins; the chest keeps what does not fit
    const r = await js(() => {
      save.coins = 495; addCoins(10); const a = save.coins;
      save.coins = 0; save.store = save.store || {}; save.store.coin = 700; save.storePos = save.storePos || {};
      const from = Object.keys(save.storePos).find(k => save.storePos[k] === 'coin'); const pl = from != null ? 's' + from : 's5'; if (from == null) save.storePos[5] = 'coin';
      storeMove({ id: 'coin', from: pl }, 0); return { a, b: save.coins, c: storeN('coin') };
    });
    note(`495 + 10 -> ${r.a}; 700 out of the chest -> backpack ${r.b}, chest ${r.c}`); await js(() => { save.coins = 300; delete save.store.coin; }); return r.a === 500 && r.b === 500 && r.c === 200; });
  await step('acc_prices', async note => {
    const r = await js(() => { const u = q => newUq('sword', q, []); const o = { shard: sellPrice('ruby'), block: sellPrice('ruby1'), large: sellPrice('ruby2'), plain: sellPrice('sword'), blue: sellPrice(u(1)), gold: sellPrice(u(2)), green: sellPrice(u(3)), charm: sellPrice('ring'), flower: sellPrice('flower'), recall: sellable('recall') }; return o; });
    note(JSON.stringify(r)); return r.shard === 5 && r.block === 10 && r.large === 20 && r.plain === 10 && r.blue === 20 && r.gold === 40 && r.green === 80 && r.charm === 10 && r.flower === 10 && r.recall === false; });
  await step('acc_drop_odds', async note => {      // chests and vortices: weapons and charms 30% as one pool, each alike; an ore shard 30%, coins 40% (2026-12-21); coins 8 to 12; all plain
    const r = await js(() => { const k = { weapon: 0, acc: 0, mat: 0, coin: 0, other: 0 }, bad = new Set(); let lo = 99, hi = 0; const N = 4000;
      for (let i = 0; i < N; i++) { const id = chestPick(), t = id === 'coin' ? 'coin' : ITEMS[id]; if (t in k) k[t]++; else { k.other++; bad.add(id); }
        if (id === 'coin') { const n = lootN(id); lo = Math.min(lo, n); hi = Math.max(hi, n); }
        if (/^u\d/.test(id) || (t === 'mat' && matTier(id)[1] !== 0)) bad.add(id); }
      for (const t in k) k[t] = +(k[t] / N).toFixed(3); return { k, lo, hi, bad: [...bad] }; });
    note(`shares ${JSON.stringify(r.k)}; coins ${r.lo}–${r.hi}; odd ${r.bad.join(',') || 'none'}`);
    const G = await js(() => [BASIC.length, CHARMS.length + 1]),      /* the flower is in the gear pool too, as a charm (MELO 2026-12-29) */ W = { weapon: .3 * G[0] / (G[0] + G[1]), acc: .3 * G[1] / (G[0] + G[1]), mat: .3, coin: .4 }; return ['weapon', 'acc', 'mat', 'coin'].every(t => Math.abs(r.k[t] - W[t]) < .04) && r.lo === 8 && r.hi === 12 && !r.bad.length; });
  await step('acc_ore_merge', async note => {      // four ruby shards in the furnace always make a ruby block
    const ok = await goIn(() => enterAlch(), 'alch'); if (!ok) { note('not in the alchemist'); return false; }
    await js(() => { save.cards.ruby = 4; delete save.cards.ruby1; save.coins = Math.max(save.coins, 200); save.forge = null; save.fslots = []; furnaceOpen(); }); await tick(.8);
    for (let k = 0; k < 4; k++) { const c = await js(() => { const h = bag.hits.find(h => h[2] === 'ruby' && typeof h[3] === 'number'); return h && [h[0] + (h[4] || bag.cell) / 2, h[1] + (h[4] || bag.cell) / 2]; });      /* the backpack's rubies, not the one already on the furnace */ if (!c) break; await tap(c[0], c[1]); await tick(.3); const R = await js(k => alc.fslotR[k], k); await tap((R[0] + R[2]) / 2, (R[1] + R[3]) / 2); await tick(.3); }
    const fs0 = await js(() => (save.fslots || []).filter(Boolean)); await shut(); await tick(.3);
    await js(() => alchTalk()); await tick(1); await js(() => { G.t += FORGE_T + 1; }); await tick(.5); await js(() => alchTalk()); await tick(2);
    const r = await js(() => ({ ruby: cardN('ruby'), ruby1: cardN('ruby1'), forge: !!save.forge }));
    note(`furnace ${JSON.stringify(fs0)}; after five hours: ruby shards ${r.ruby}, ruby blocks ${r.ruby1}`); return fs0.length === 4 && r.ruby === 0 && r.ruby1 === 1 && !r.forge; });
  await step('acc_ramen_own_bowl', async note => {      // five customers fed (MELO 2026-12-28; was three), then a bowl for the chef himself, put on the bar and eaten
    const ok = await goIn(() => enterStall(), 'stall'); if (!ok) { note('not in the ramen shop'); return false; }
    await js(() => { Object.assign(stall, { sinceSelf: 0, done: false, myBowl: null, spawn: 0, moved: true, ring: [], ringT: -1 }); }); const log = []; const c0 = await js(() => save.coins);
    for (let k = 1; k <= 5; k++) {
      if (!(await until(() => stall.seats.some(c => c && c.state === 'wait'), 30))) { note(log.join('; ') + `; customer ${k} never came`); return false; }
      await js(() => act('boil')); await until(() => stall.pot === 'done', 30);
      const made = await js(() => { const i = waiting()[0], w = stall.seats[i].want, r = [act('scoop'), act('put'), act('soup')]; for (const k of MORE) for (let j = 0; j < (w[k] === true ? 1 : +w[k] || 0); j++) r.push(act(k)); return r.every(Boolean); });
      await tick(.5); const sv = await js(() => act('serve')); await until(() => stall.coins.some(Boolean), 20); await tick(1);
      const at = await js(() => { const c = stall.coins.find(c => c && c.at); return c && c.at; }); if (at) { await tap(at[0], at[1]); await tick(1.2); }
      await until(() => stall.seats.every(c => !c), 20); log.push(`customer ${k}: made ${made}, served ${sv}`);
    }
    await tick(1); const hungry = await js(() => (stall.ownSayT > 0 && stall.ownSay) || '');      /* the chef says nothing now (MELO 2026-12-28) */
    await js(() => act('boil')); await until(() => stall.pot === 'done', 30);
    await js(() => [act('scoop'), act('put'), act('soup')]); await tick(.5);
    const onBar = await js(() => { if (stall.hold && stall.hold !== 'bowl') setHold(null); if (!stall.hold) grab('bowl'); return barTap() && !!stall.myBowl; });      /* the bowl lifted, as a tap on it does, then onto the bar */ await tick(.5);
    await js(() => barTap()); await until(() => stall.done, 8); await until(() => stall.prize && stall.prize.every(pz => pz.t > 0.5), 6); const prize = await js(() => { const ps = stall.prize; if (!ps || ps.length !== 1) return null; const ns = ps.map(pz => pz.id || pz.n), c = save.coins, f0 = cardN('flower'), room = BAGN - looseN(); [...ps].forEach(pz => stallTap(pz.at[0], pz.at[1])); return { ns, n: ps.reduce((a, pz) => a + (pz.id ? 0 : pz.n), 0), fl: ps.filter(pz => pz.id).length, gotFl: cardN('flower') - f0, room, got: save.coins - c, left: !!stall.prize }; });
    const r = await js(() => ({ done: stall.done, ach: !!SCA.own_ramen, coins: save.coins, next: stall.sinceSelf }));
    note(`${log.join('; ')}; coins ${c0} -> ${r.coins}; the chef: "${hungry}"; own bowl on the bar ${onBar}; eaten ${r.done}; achievement ${r.ach}; round's gift: ${prize ? `${prize.ns.join(' + ')}: coins ${prize.n}, flowers ${prize.gotFl}/${prize.fl}, took ${prize.got}${prize.left ? ', still there' : ''}` : 'none'}`);
    return log.length === 5 && !hungry && onBar && r.done && !!prize && prize.ns.every(n => n === 5 || n === 'flower') && prize.got === prize.n && (prize.gotFl === prize.fl || prize.room <= 0) && r.coins - c0 === 25 + prize.n; });      // five coins a bowl, no tip; five pleased customers leave one gift at a random place over the counter, a coin worth 5 or (a third of the time) a flower, taken with a tap (MELO 2026-12-29)
  await step('acc_church_run', async note => {      // a whole run: five rounds, a chest after each, the hearts filled when a round is won, the story, the flower girl, the circle home by the door
    await goIn(() => enterChurch(), 'church'); await js(() => { save.hp = 6; }); const runs0 = await js(() => save.runs || 0);
    const log = []; let fail = '';
    for (let tier = 1; tier <= 5 && !fail; tier++) {
      await js(() => { if (!church.fight) churchIgnite(); }); await tick(1);
      let t = 0; for (; t < 120; t += .3) { const s = await js(() => { const c = church; if (!c.fight) return 1; c.hp = 3; for (const f of c.foes) if (f.hp > 0) churchDamage(f, 99999); return 0; }); if (s) break; await tick(.3); }
      if (t >= 120) { fail = `round ${tier} never ended`; break; }
      if (tier === 5) {
        if (!(await until(() => !!church.story, 8))) { fail = 'no story after the last round'; break; }
        await js(() => { const st = church.story; st.i = STORY.length - 1; st.t = STORY[st.i].d; }); await tick(.5);
        await js(() => { const cd = church.story && church.story.card; if (cd) { cd.t = 2; cd.out = 0; } }); await until(() => !church.story, 6); await tick(1);
      }
      const hp = await js(() => church.hp);
      if (!(await until(() => church.chest && church.chest.a >= 1 && church.chest.at, 12))) { fail = `no chest after round ${tier}`; break; }
      const before = await js(() => ({ c: save.coins, n: JSON.stringify(save.cards), g: GND.L.length, id: church.chest.id }));
      await js(() => { const c = church, p = c.p; p.x = p.tx = c.chest.x + 0.9; p.y = p.ty = c.chest.y; }); await tick(1.5);      /* walk up to it: the camera follows the chef, and the chest can be off the screen */
      const q = await js(() => [church.chest.at[0], church.chest.at[1] - chv.s * 0.8 * 0.3]); await tap(q[0], q[1]); await tick(1.5); await p.waitForTimeout(400); await tick(.2);   /* its fall is timed on the real clock */
      /* since 2026-12-15 what is in the chest falls beside it and is tapped up from the floor, as a demon's drop is */
      const fell = await js(b => !!GND.L.find(g => g.id === b.id && g.at) && save.coins === b.c && JSON.stringify(save.cards) === b.n, before);
      const at = await js(id => { const g = GND.L.find(g => g.id === id); return g && g.at && [g.at[0], g.at[1]]; }, before.id);
      if (at) { await tap(at[0], at[1]); await tick(2.5); }
      const full = await js(id => id !== 'coin' && !roomFor([id]) && GND.L.some(g => g.id === id), before.id);   /* a full backpack: it stays on the floor and he says so */
      const got = full || await js(b => save.coins !== b.c || JSON.stringify(save.cards) !== b.n, before);
      log.push(`r${tier}: hearts ${hp}, chest ${before.id} ${fell ? 'fell to the floor' : 'NOT on the floor'}, ${full ? 'backpack full, left there' : got ? 'picked up' : 'NOT picked up'}`);
      if (!fell) { fail = `round ${tier}: the chest's ${before.id} did not fall to the floor`; break; }
      if (hp !== 6 || !got) { fail = `round ${tier}`; break; }
      if (tier < 5 && !(await until(() => !church.torchOn && !church.chest, 8) && await js(t => church.tier === t + 1, tier))) { fail = `round ${tier}: no rest after the chest`; break; }
    }
    if (!fail) {
      const near = () => js(() => { const c = church, n = c.npcs[0], p = c.p; if (n) { p.x = p.tx = n.x + 0.9; p.y = p.ty = n.y; } });
      const nq = () => js(() => { const n = church.npcs[0]; return n && n.a > 0.7 && n.at && [n.at[0], n.at[1] - chv.s * 0.8 * 0.6]; });
      if (!(await until(() => church.npcs[0] && church.npcs[0].a > 0.7 && church.npcs[0].at, 8))) fail = 'no flower girl';
      else { await near(); await tick(1.5); let q = await nq(); await tap(q[0], q[1]); const s1 = await js(() => church.say && church.say.text); await until(() => church.ended, 8); await tick(.5);
        { /* her longbow (chapter one): onto the floor beside her, then tapped up (MELO 2026-12-15) */
          await p.waitForTimeout(400); await tick(.2);
          const gid = await js(() => ((save.runs || 0) <= 1 ? 'longbow' : 'flower'));      /* the longbow the first time through chapter one, a flower after (MELO 2026-12-29) */
          const lb = await js(id => { const g = GND.L.find(g => g.id === id); return g && g.at && [g.at[0], g.at[1]]; }, gid), lb0 = await js(id => cardN(id), gid);
          if (!lb) fail = `her ${gid} did not fall to the floor`;
          else { await tap(lb[0], lb[1]); await tick(1.5); const full = await js(id => !roomFor([id]) && GND.L.some(g => g.id === id), gid), up = full || await js(([id, n]) => cardN(id) > n, [gid, lb0]); log.push(`run ${await js(() => save.runs)}: her ${gid} on the floor, ${full ? 'backpack full, left there' : up ? 'picked up' : 'NOT picked up'}`); if (!up) fail = `her ${gid} not picked up`; } }
        q = await nq(); await tap(q[0], q[1]); const s2 = await js(() => church.say && church.say.text); await until(() => church.exitOpen, 6);
        const g = await js(() => church.gate && [church.gate[0], church.gate[1], CX1 - 1.2, CW / 2, Math.min(99, ...church.foes.filter(f => f.corpse).map(f => Math.hypot(f.x - church.gate[0], f.y - church.gate[1])))]); log.push(`she says "${s1}" then "${s2}"; circle home at ${g && g.slice(0, 2).map(v => +v.toFixed(2))}`);
        if (!g || Math.hypot(g[0] - g[2], g[1] - g[3]) > 3 || g[4] < 1.8) fail = 'circle home not by the door, or on the body'; /* by the door, or the nearest spot clear of the fallen whirlwind (MELO 2026-12-05) */
        else { await js(() => { const c = church, p = c.p; p.x = p.tx = c.gate[0] - 1.2; p.y = p.ty = c.gate[1]; }); await tick(1.5); const gq = await js(() => chv.P(church.gate[0], church.gate[1])); await tap(gq[0], gq[1]); if (!(await until(() => mode === 'tower', 20))) fail = 'did not go home through the circle'; else log.push('home through the circle: in the tower'); } }
    }
    const runs1 = await js(() => save.runs || 0); log.push(`runs ${runs0} -> ${runs1}`);
    note(log.join('; ') + (fail ? '; FAILED at ' + fail : '')); return !fail && runs1 === runs0 + 1; });
  // chapter two and the newer chapter rules (MELO 2026-12-05)
  const keepProgress = () => js(() => ({ ch1: save.ch1, ch2: save.ch2, runs: save.runs, runs2: save.runs2 }));
  const putProgress = k => js(k => { Object.assign(save, k); resumeAt = null; }, k);
  await step('acc_thicket_run', async note => {      // chapter one won, the tower's circle opens chapter two: five rounds, the ending with the pillar of fire, the chest, the flower girl, the achievements, home through the circle
    const log = []; let fail = '';
    if (!(await goIn(() => enterTower(), 'tower'))) { note('not in the tower'); return false; }
    const ws = await js(() => { save.hp = 6; return warpState(1); }); log.push('chapter two ' + ws);
    if (ws === 'locked') { note('chapter two still locked with chapter one won'); return false; }
    await js(() => warpPanel()); await tick(.3); await p.locator('#warp canvas').nth(1).click(); await p.waitForTimeout(400);
    if (!(await until(() => mode === 'church' && church.ch2, 12))) { note('the circle did not take him to the thicket'); return false; }
    const inSay = await js(() => [(church.bannerQ && church.bannerQ.txt) || church.banner, S().inSay[1]]); log.push(`he says "${inSay[0]}"`);
    if (inSay[0] !== inSay[1]) fail = 'not his line on coming in';
    await js(() => { fade = 0; }); await tick(1);
    const runs0 = await js(() => save.runs2 || 0), ach0 = await js(() => !!SCA.thicket_story);
    for (let tier = 1; tier <= 5 && !fail; tier++) {
      await js(() => { if (!church.fight) churchIgnite(); }); await tick(1);
      let t = 0; for (; t < 120; t += .3) { const s = await js(() => { const c = church; if (!c.fight) return 1; c.hp = 3; for (const f of c.foes) if (f.hp > 0) churchDamage(f, 99999); return 0; }); if (s) break; await tick(.3); }
      if (t >= 120) { fail = `round ${tier} never ended`; break; }
      if (tier === 5) {
        if (!(await until(() => !!church.cut2, 8))) { fail = 'no ending after the last round'; break; }
        // the thicket's title waits for a tap since 2026-12-06 (41bbe13): once it is fully up, tap anywhere, as a player would
        if (!(await until(() => !church.cut2 || cut2Card(church.cut2) > C2_HOLD + 0.5, 45, .5))) { fail = 'the ending\'s title never came up'; break; }
        if (await js(() => !!church.cut2)) { const vp = p.viewportSize(); await tap(vp.width / 2, vp.height * 0.3); }
        if (!(await until(() => !church.cut2, 6))) { fail = 'the ending never finished after the tap'; break; }
        const f = await js(() => church.fire && [+church.fire.x.toFixed(2), +church.fire.y.toFixed(2)]);
        if (!f) { fail = 'no pillar of fire after the ending'; break; }
        log.push(`pillar at ${f}`); await tick(1);
      }
      const hp = await js(() => church.hp);
      if (!(await until(() => church.chest && church.chest.a >= 1 && church.chest.at, 12))) { fail = `no chest after round ${tier}`; break; }
      const before = await js(() => ({ c: save.coins, n: JSON.stringify(save.cards), g: GND.L.length, id: church.chest.id }));
      await js(() => { const c = church, p = c.p; p.x = p.tx = c.chest.x + 0.9; p.y = p.ty = c.chest.y; }); await tick(1.5);
      const q = await js(() => [church.chest.at[0], church.chest.at[1] - chv.s * 0.8 * 0.3]); await tap(q[0], q[1]); await tick(1.5); await p.waitForTimeout(400); await tick(.2);   /* its fall is timed on the real clock */
      /* since 2026-12-15 what is in the chest falls beside it and is tapped up from the floor, as a demon's drop is */
      const fell = await js(b => !!GND.L.find(g => g.id === b.id && g.at) && save.coins === b.c && JSON.stringify(save.cards) === b.n, before);
      const at = await js(id => { const g = GND.L.find(g => g.id === id); return g && g.at && [g.at[0], g.at[1]]; }, before.id);
      if (at) { await tap(at[0], at[1]); await tick(2.5); }
      const full = await js(id => id !== 'coin' && !roomFor([id]) && GND.L.some(g => g.id === id), before.id);   /* a full backpack: it stays on the floor and he says so */
      const got = full || await js(b => save.coins !== b.c || JSON.stringify(save.cards) !== b.n, before);
      log.push(`r${tier}: hearts ${hp}, chest ${before.id} ${fell ? 'fell to the floor' : 'NOT on the floor'}, ${full ? 'backpack full, left there' : got ? 'picked up' : 'NOT picked up'}`);
      if (!fell) { fail = `round ${tier}: the chest's ${before.id} did not fall to the floor`; break; }
      if (hp !== 6 || !got) { fail = `round ${tier}`; break; }
      if (tier < 5 && !(await until(() => !church.torchOn && !church.chest, 8) && await js(t => church.tier === t + 1, tier))) { fail = `round ${tier}: no rest after the chest`; break; }
    }
    if (!fail) {
      const near = () => js(() => { const c = church, n = c.npcs[0], p = c.p; if (n) { p.x = p.tx = n.x + 0.9; p.y = p.ty = n.y; } });
      const nq = () => js(() => { const n = church.npcs[0]; return n && n.a > 0.7 && n.at && [n.at[0], n.at[1] - chv.s * 0.8 * 0.6]; });
      if (!(await until(() => church.npcs[0] && church.npcs[0].a > 0.7 && church.npcs[0].at, 8))) fail = 'no flower girl';
      else {
        await near(); await tick(1.5); let q = await nq(); await tap(q[0], q[1]); const s1 = await js(() => church.say && church.say.text); await until(() => church.ended, 8); await tick(.5);
        q = await nq(); await tap(q[0], q[1]); const s2 = await js(() => church.say && church.say.text); await until(() => church.exitOpen, 6);
        const want = await js(() => [S().congrats(1), S().ch3Soon]);
        log.push(`she says "${s1}" then "${s2}"`);
        if (s1 !== want[0] || s2 !== want[1]) fail = 'her lines';
        const g = await js(() => { const c = church, f = c.fire, g = c.gate; return g && { at: g.map(v => +v.toFixed(2)), fireD: f ? +Math.hypot(g[0] - f.x, g[1] - f.y).toFixed(2) : 99 }; });
        log.push(`circle home at ${g && g.at}, ${g && g.fireD} from the fire`);
        if (!fail && (!g || g.fireD < 1.8)) fail = 'circle home missing or in the fire';
        if (!fail) {
          await js(() => { const c = church, p = c.p; p.x = p.tx = c.gate[0] - 1.2; p.y = p.ty = c.gate[1]; }); await tick(1.5);
          const gq = await js(() => chv.P(church.gate[0], church.gate[1])); await tap(gq[0], gq[1]);
          if (!(await until(() => mode === 'tower', 20))) fail = 'did not go home through the circle';
        }
      }
    }
    const r = await js(() => ({ runs2: save.runs2 || 0, a1: !!SCA.thicket_story, a2: !!SCA.thicket_story2 }));
    log.push(`runs2 ${runs0} -> ${r.runs2}; achievement first run ${ach0} -> ${r.a1}, second run ${r.a2}`);
    note(log.join('; ') + (fail ? '; FAILED at ' + fail : ''));
    return !fail && r.runs2 === runs0 + 1 && r.a1 && (r.runs2 >= 2 || !r.a2);
  });
  await step('acc_foe_counts', async note => {      // each round's foes, both chapters: round 1 two to show the way, then its demon alone; 2, 3, 4: four, six, seven (one an Advocate) with the demon; 5: two Advocates, the demon and the great one. In the thicket the witches and Advocates stand on the towers
    const k = await keepProgress();
    const r = await js(() => {
      const out = [], desc = () => { const m = {}; for (const f of church.foes.filter(f => f.hp > 0)) { const id = f.tower ? f.kind + '@t' : /^(ass|witch)$/.test(f.kind) ? 'g' : f.kind + (f.suck ? '+' : ''); m[id] = (m[id] || 0) + 1; } return m; };
      for (const ch of [1, 2]) for (let t = 1; t <= 5; t++) {
        save.ch1 = save.ch2 = null; mode = 'world'; enterChurch(ch); const c = church; Object.assign(c, { tier: t, cleared: t - 1, foes: [], banner: '', bannerT: 0 });
        churchSpawn(t, t > 1); const a = desc(); let b = null, ban = null;
        if (t === 1) { c.foes.filter(f => f.hp > 0).forEach(f => churchKill(f)); b = desc(); ban = c.bannerQ ? c.bannerQ.txt : c.banner; }
        out.push({ ch, t, a, b, ban });
      }
      church.foes = []; church.fight = false; gndL('church').length = 0; gndL('thicket').length = 0; mode = 'world';
      return { out, d1: S().demon1 };
    });
    await putProgress(k);
    const W = {
      '1.1': [{ g: 2 }, { whirl: 1 }], '1.2': [{ whirl: 1, g: 4 }], '1.3': [{ whirl: 1, g: 6 }], '1.4': [{ whirl: 1, g: 6, adv: 1 }], '1.5': [{ whirl: 1, 'whirl+': 1, adv: 2 }],
      '2.1': [{ 'witch@t': 2 }, { archer: 1 }], '2.2': [{ 'witch@t': 2, g: 2, archer: 1 }], '2.3': [{ 'witch@t': 2, g: 4, archer: 1 }], '2.4': [{ 'adv@t': 1, 'witch@t': 2, g: 4, archer: 1 }], '2.5': [{ 'adv@t': 2, archer: 1, bigdemon: 1 }],
    };
    const same = (x, y) => JSON.stringify(Object.entries(x).sort()) === JSON.stringify(Object.entries(y).sort());
    let ok = true;
    for (const o of r.out) {
      const w = W[o.ch + '.' + o.t], good = same(o.a, w[0]) && (!w[1] || same(o.b, w[1])) && (o.t !== 1 || o.ban === r.d1);
      if (!good) ok = false;
      note(`ch${o.ch} r${o.t} ${JSON.stringify(o.a)}${o.b ? ' then ' + JSON.stringify(o.b) + ' "' + o.ban + '"' : ''}${good ? '' : ' ✗'}`);
    }
    return ok;
  });
  await step('acc_chapter_loot', async note => {      // both chapters give every weapon (MELO 2026-12-07); the weapons' speeds
    const r = await js(() => {
      const m0 = mode, c2 = church.ch2, seen = { 1: {}, 2: {} };
      mode = 'church';
      for (const ch of [1, 2]) { church.ch2 = ch === 2; for (let i = 0; i < 4000; i++) { const id = lootPick(); if (ITEMS[id] === 'weapon') seen[ch][id] = 1; } }
      mode = m0; church.ch2 = c2;
      return { w1: Object.keys(seen[1]), w2: Object.keys(seen[2]), T: Object.keys(WPN), cd: ['longbow', 'heavybow', 'javelin', 'twinjav'].map(id => [id, WPN[id].cd, !!WPN[id].twin]) };
    });
    const all = w => w.length === r.T.length && r.T.every(id => w.includes(id)), ok1 = all(r.w1), ok2 = all(r.w2);
    const cd = Object.fromEntries(r.cd.map(([id, c, tw]) => [id, [c, tw]])), okS = cd.longbow[0] === 0.6 && cd.heavybow[0] === 0.6 && cd.javelin[0] === 0.7 && cd.twinjav[0] === 1.4 && cd.twinjav[1];
    note(`church weapons ${r.w1.length} of ${r.T.length}; thicket weapons ${r.w2.length} of ${r.T.length}; seconds between attacks ${JSON.stringify(cd)}`);
    return ok1 && ok2 && okS;
  });
  await step('acc_recall_states', async note => {      // the recall stone keeps any state, rounds 1–5, the ending (E), the hall (R), in both chapters: the ring at home takes him back to it, where he stood; the tower's circle lit again lets it go
    const k = await keepProgress();
    const snap = () => js(() => { const c = church; return { st: c.ended ? 'E' : c.practice ? 'R' : 'T' + c.tier, cleared: c.cleared || 0, pos: [+c.p.x.toFixed(2), +c.p.y.toFixed(2)], npcs: c.npcs.length, chest: c.chest && [c.chest.id, !!c.chest.open], exit: !!c.exitOpen, fire: !!c.fire }; });
    const cases = [
      ['ch1 round 3, a fight under way', () => { save.ch1 = null; enterChurch(1); const c = church; c.tier = 3; c.cleared = 2; c.p.x = c.p.tx = TORCH[0] - 0.6; c.p.y = c.p.ty = TORCH[1] + 0.9; churchIgnite(); }],
      ['ch2 round 5', () => { save.ch2 = null; enterChurch(2); const c = church; c.tier = 5; c.cleared = 4; c.p.x = c.p.tx = 5; c.p.y = c.p.ty = 8; }],
      ['ch2 ending', () => { save.ch2 = { x: 6, y: 4 }; save.runs2 = Math.max(1, save.runs2 || 0); enterChurch(2); const c = church; ch2Practice(); Object.assign(c, { practice: false, ended: true, tier: TIERS, cleared: TIERS, chest: { id: 'flower', x: c.npcs[0].x + 0.9, y: c.npcs[0].y + 1.5, a: 1, open: true, at: null } }); churchEnded(); c.exitOpen = true; c.p.x = c.p.tx = 9; c.p.y = c.p.ty = 7; }],
      ['ch1 hall', () => { save.ch1 = save.ch1 || { x: 5.5, y: 4.5 }; save.runs = Math.max(1, save.runs || 0); enterChurch(1); const c = church; c.p.x = c.p.tx = 10; c.p.y = c.p.ty = 3; }],
    ];
    let ok = true;
    for (const [name, setup] of cases) {
      await goIn(setup, 'church'); await tick(.3);
      const a = await snap();
      await js(() => recallGo()); await tick(1);
      const ring = await js(() => resumeAt && resumeRing(wv));
      if (!ring) { ok = false; note(`${name}: no ring at home`); continue; }
      await tap(ring.fx, ring.fy);
      const back = await until(() => mode === 'church' && !recallFx, 10); await js(() => { fade = 0; }); await tick(.5);
      const b2 = await snap();
      const good = back && JSON.stringify(b2) === JSON.stringify(a);
      if (!good) ok = false;
      note(`${name}: ${JSON.stringify(a)} -> ${back ? JSON.stringify(b2) : 'not back'}${good ? '' : ' ✗'}`);
    }
    await js(() => recallGo()); await tick(1);
    await goIn(() => enterTower(), 'tower'); await tick(.5);
    const cancel = await js(() => { tw.view = null; tw.msay = null; tw.circle = false; const h = tw.HIT && tw.HIT.circle; if (!h) return 'no circle'; const had = !!resumeAt; towerTap(h[0], h[1]); return { had, after: !!resumeAt }; });
    note(`the tower's circle lit again: kept ${JSON.stringify(cancel)}`);
    await js(() => { tw.circle = false; }); await putProgress(k);
    return ok && cancel.had && !cancel.after;
  });
  await step('acc_spots_clear', async note => {      // the flower girl, the chest and the circle home: never behind the pillar of fire on the screen, wherever it burns
    const k = await keepProgress();
    const r = await js(() => {
      save.ch2 = { x: 6, y: 5.5 }; mode = 'world'; enterChurch(2);
      const c = church, my = CW / 2, sc = (x, y) => (y - x) * C30;
      const col = (f, x, y, w) => Math.abs(sc(x, y) - sc(f.x, f.y)) < 1.7 + w && x + y < f.x + f.y + 1.2;
      const bad = { girl: 0, hall: 0, chest: 0, gate: 0 }; let n = 0;
      for (let fx = CX0 + 0.5; fx < CX1 - 0.5; fx += 0.5) for (let fy = CY0 + 0.5; fy < CY1 - 0.5; fy += 0.5) {
        n++; c.fire = { x: fx, y: fy, t0: -99 }; c.foes = [];
        const ch = clearOfBody(CHEST_SPOTS(my), 'chest'), g = clearOfBody(GIRL_SPOTS(my), 'girl', ch), pg = clearOfBody(PRACTICE_GIRL(my), 'girl'), gt = ch2Gate();
        if (col(c.fire, ch[0], ch[1], 0.4)) bad.chest++;
        if (col(c.fire, g[0], g[1], 0.35)) bad.girl++;
        if (col(c.fire, pg[0], pg[1], 0.35)) bad.hall++;
        if (col(c.fire, gt[0], gt[1], 0.6)) bad.gate++;
      }
      mode = 'world'; return { n, bad };
    });
    await putProgress(k);
    note(`${r.n} places for the fire; hidden behind it: ${JSON.stringify(r.bad)}`);
    return Object.values(r.bad).every(v => v === 0);
  });
  await step('acc_fire_and_puffs', async note => {      // the pillar sets the pines and towers within 3 cells alight; a thing lying by it is picked up with a tap; every puff is white
    const k = await keepProgress();
    await goIn(() => { save.ch2 = { x: TOWERS[0][0] + 1.6, y: TOWERS[0][1] + 1.3 }; enterChurch(2); }, 'church'); await tick(.5);
    const r = await js(() => {
      const f = church.fire, L = fireNear(f), d = (x, y) => Math.hypot(x - f.x, y - f.y);
      const want = PINES.filter(q => d(q[0], q[1]) <= 3).length + TOWERS.filter(q => d(q[0], q[1]) <= 3).length;
      window.__keepBag = JSON.stringify({ cards: save.cards, equip: save.equip, bagPos: save.bagPos });
      save.cards = { recall: 1 }; save.equip = {}; save.bagPos = {};      /* room in the backpack: the chapter runs before this one fill it, and a full backpack rightly picks nothing up */
      gndL('thicket').length = 0; groundPut('church', 'longbow', f.x + 0.8, f.y + 0.2);
      return { n: L.length / 4 /* four flames on each pine or tower alight */, want, far: L.filter(o => d(o.x, o.y) > 3.8).length, white: JSON.stringify(RECALLC) === '[255,255,255]' };
    });
    await tick(.5);
    const at = await js(() => { const g = GND.L.find(g => g.id === 'longbow'); return g && g.at && [g.at[0], g.at[1]]; });
    const n0 = await js(() => GND.L.length); if (at) await tap(at[0], at[1]); await tick(.5); const n1 = await js(() => GND.L.length);
    await js(() => { Object.assign(save, JSON.parse(window.__keepBag)); saveNow(); }); await putProgress(k);      /* the backpack as it was */
    note(`alight ${r.n} (within 3: ${r.want}, further: ${r.far}); a bow by the fire ${at && n1 < n0 ? 'picked up' : 'NOT picked up'}; puffs white ${r.white}`);
    return r.n === r.want && !r.far && !!at && n1 < n0 && r.white;
  });
  for (const [name, night, setup] of [['thicket_day', 0, () => { save.ch2 = null; enterChurch(2); church.fire = null; }], ['thicket_night', 1, () => { save.ch2 = null; enterChurch(2); church.fire = null; }], ['thicket_pillar', 1, () => { save.ch2 = { x: 6, y: 5.5 }; enterChurch(2); }]])
    await step(name, async () => { const k = await keepProgress(); await goIn(setup, 'church'); await js(nt => { G.n = nt; nWant = () => nt; }, night); await tick(1.5); await putProgress(k); });
  await step('town_night', async () => { await js(() => { church.fight = false; church.foes = []; mode = 'world'; fade = 0; G.n = 1; nWant = () => 1; zoomTarget = 1; }); await tick(3); });
  await step('title_night', async () => { await js(() => { mode = 'title'; titleT0 = 5; }); await tick(2); });
  await step('acc_reload', async note => {      // everything comes back after the app is closed and opened again
    const pick = () => js(() => ({ key: SAVEKEY, coins: save.coins, weapon: save.equip.weapon, acc: save.equip.acc, runs: save.runs || 0, ruby1: cardN('ruby1'), recall: cardN('recall') }));
    await js(() => saveNow()); const a = await pick();
    await p.reload(); await p.waitForTimeout(1500); await js(() => { window.requestAnimationFrame = () => 0; }); await tick(.5);
    const b2 = await pick(); note(`before ${JSON.stringify(a)}; after ${JSON.stringify(b2)}`); return JSON.stringify(a) === JSON.stringify(b2); });

  const failed = steps.filter(s => !s.ok);
  fs.writeFileSync(path.join(OUT, 'report.json'), JSON.stringify({ page: PAGE, when: new Date().toISOString(), steps, errors }, null, 1));
  fs.writeFileSync(path.join(OUT, 'errors.txt'), errors.join('\n') || 'none\n');
  fs.writeFileSync(path.join(OUT, 'report.md'), `# Playthrough\n\n${steps.length - failed.length}/${steps.length} steps ok, ${errors.length} page errors\n\n| # | step | ok | notes |\n|---|---|---|---|\n` + steps.map(s => `| ${s.n} | ${s.name} | ${s.ok ? '✓' : '✗'} | ${s.notes.join('; ').replace(/\|/g, '/')} |`).join('\n') + '\n\n' + (errors.length ? '## Errors\n\n' + errors.map(e => '- ' + e).join('\n') + '\n' : ''));
  console.log(`\n${steps.length - failed.length}/${steps.length} steps ok, ${errors.length} page errors`);
  await b.close(); process.exit(failed.length || errors.length ? 1 : 0);
})();
