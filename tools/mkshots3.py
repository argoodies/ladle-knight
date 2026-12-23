#!/usr/bin/env python3
"""App Store screenshots (0.1.16: + the alchemist's house, scene 8, before the church) (2026-10-24 set), five scenes staged on a copy of the game; index.html itself is not touched.
  1 the ramen shop: the chef lifts a finished bowl of beef noodles while the next noodles turn in the pot; the drunk at the counter orders in a few words
  2 the bar at night: a drink just set down by the chef, not yet drunk; the cat on the left says meow
  3 the library at night: the chef stands in the moonlight from the window, by the shelves, saying nothing
  4 the island at night, zoomed out, the chef before the clock tower; no "tap" hint
  5 the church, round two: the torch just lit, the chef a step in front of it, both whirlwinds there with their health bars
  6 the view from the top of the clock tower at night, the moment the shooting star crosses the sky
  7 ordinary play: the chef on the path in the town at night, close up, as in the game
usage: tools/mkshots2.py [langs] [iphone|ipad|both]     e.g. tools/mkshots2.py hans iphone
out: /dev/shm/ladle/shots4/<locale>/iphone_N.png (1320x2868) and ipad_N.png (2048x2732)"""
import os, sys, subprocess
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HS = '/root/.cache/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell'
OUT = os.environ.get('OUT', '/dev/shm/ladle/shots7')
LOC = {'hans': 'zh-Hans', 'hant': 'zh-Hant', 'en': 'en-US'}
COMMON = "if (innerWidth < 500) document.documentElement.style.setProperty('--sat', '62px'); window.requestAnimationFrame = (f) => setTimeout(() => f(performance.now()), 16); window.__noGeese = true; setTimeout(() => { save.cards.coffee = Math.max(1, cardN('coffee')); save.equip.drink = 'coffee'; save.cards.recall = 1; }, 250);"  # 0.2.3: the iPhone's top safe area as on a 6.7" Dynamic Island phone (59pt, the status bar hidden but the island still there), so the backpack and hearts sit where they do on the device (MELO 2026-12-11; the iPad has none with the status bar hidden); 0.1.17: an iced coffee in the drink well in every shot (MELO 2026-11-30); 0.1.18: the recall stone is a backpack item, no equip slot; the hearts bar shows only where the game shows it (hidden at full health in town and shops)
SCENES_ALL = {
 1: """setTimeout(() => { enterStall(); fade = 0; const want = { chili: 2, cilantro: 2, beef: true };      /* 0.1.17 (MELO 2026-11-30): chili twice, cilantro and beef, all in the bowl, the pot left empty */      // the drunk orders a plain beef noodle, the shortest way he can say it
      let text = orderText(want); for (let k = 0; k < 80; k++) { const t2 = orderText(want); if (/regular/.test(text) || (!/regular/.test(t2) && t2.length < text.length)) text = t2; }
      stall.seats = [null, { look: { kind: 'drunk', body: [226, 212, 186], hat: [44, 40, 56], name: '酒鬼' }, want, text, state: 'wait', t: 9, wait: 0, say: '', dish: null }, null]; stall.spawn = 999;
      stall.bowl = Object.assign(emptyBowl(), { noodle: true, soup: true, beef: true, chili: true, chiliN: 2, cilantro: true, cilantroN: 2, seed: 548331319 }); stall.bowlAnim = {};
      Object.assign(stall.owner, { x: SEATX[1], y: LANE_Y0, tx: SEATX[1], ty: LANE_Y0, ptx: null, path: null }); /* 0.2.0: at the serving counter, before the drunk, the bowl in his hands (MELO 2026-12-09; was by the bowl's place) */ setHold('bowl'); stall.pot = 'empty'; const T0 = (Math.ceil(T * 1.35 + 3) / 3 + 0.04) / 0.45; setInterval(() => { T = T0; }, 4); /* 0.2.0: the clock held where one puff of steam is just leaving the noodles in his hands (MELO 2026-12-09) */ }, 300);""",
 2: """setTimeout(() => { G.n = 1; G.t = HALF + 20; enterBar(); fade = 0; Object.assign(bar, { who: 'sailor', x: 2.5, y: 3.5, path: [] }); Object.assign(bar.cat, { x: .55, y: 2.3, tx: .55, ty: 2.3, sit: 999, face: 1 });
      setTimeout(() => { const k = BARHIT.keeper; if (k) cafeTap(k[0], k[1]); }, 300);
      setInterval(() => { bar.cat.meowT = 1.2; bar.cat.sit = 999; bar.keepSayT = bar.mySayT = bar.whoSayT = 0; }, 50); }, 300);""",
 3: """setTimeout(() => { G.n = 1; G.t = HALF + 20; enterLib(); fade = 0; Object.assign(lib, { x: 1.35, y: 1.75, path: [], say: '', sayT: 0 }); setInterval(() => { lib.sayT = 0; }, 50); }, 300);""",
 4: """setTimeout(() => { G.n = 1; G.t = HALF + 20; mode = 'world'; $('title').style.display = 'none'; zoomOut = zoomTarget = 1; fade = 0; tapHint = () => {}; { const st = document.createElement('style'); st.textContent = '#zoom,#lang,#snd,#enter{display:none!important}'; document.head.appendChild(st); } player.x = TDOOR[0] + .5; player.y = TDOOR[1] + 1.5; player.path = []; }, 300);""",
 5: """setTimeout(() => { save.equip.weapon = 'facet'; /* 0.1.20: the ladle in his hand (MELO 2026-12-03) */ save.cards.coffee = Math.max(2, cardN('coffee')); save.equip.drink = save.equip.drink2 = 'coffee'; /* 0.1.18: an iced coffee on each side of the hearts (MELO 2026-12-01) */ enterChurch(); fade = 0; const c = church, p = c.p; c.tier = 1; p.x = p.tx = TORCH[0] + 1.0; p.y = p.ty = TORCH[1] + .35; c.cam = null; churchIgnite(); c.foes = []; churchSpawn(1, true); /* 0.1.22 (MELO 2026-12-05): the chef alone before the whirlwind, nobody else; no bubble */
      setInterval(() => { c.bannerT = 0; c.say = null; c.foes.forEach(f => { f.app = 0; f.cd = 99; f.wt = 99; f.wind = 0; });
        /* 0.1.19 (MELO 2026-12-02): nothing stands in front of the whirlwind or right behind the torch; any other foe whose figure would overlap one on screen moves along its row to the nearest clear spot, once */
        if (!c.__clear && c.foes.length) { c.__clear = 1; const ob = [...c.foes.filter(f => f.kind === 'whirl').map(f => [f.x, f.y]), [TORCH[0], TORCH[1]]], hit = (x, y, o) => Math.abs((x - y) - (o[0] - o[1])) < 1.6 && Math.abs((x + y) - (o[0] + o[1])) < 3.2, done = [];
          for (const f of c.foes) if (f.kind !== 'whirl') { let best = null; for (let k = 0; k <= 40 && !best; k++) for (const sg of [1, -1]) { const x = f.x + sg * k * 0.1, y = f.y - sg * k * 0.1; if (!ob.some(o => hit(x, y, o)) && !done.some(o => Math.hypot(o[0] - x, o[1] - y) < 0.7)) { best = [x, y]; break; } }
            if (best) { f.x = f.hx = f.wx = best[0]; f.y = f.hy = f.wy = best[1]; } done.push([f.x, f.y]); } }
      }, 30); }, 300);""",
 7: """setTimeout(() => { G.n = 1; G.t = HALF + 20; mode = 'world'; $('title').style.display = 'none'; zoomOut = zoomTarget = 0; titleK = 0; fade = 0; tapHint = () => {}; worldHint = 0; player.x = -.5; player.y = 3.5; player.path = []; camX = player.x; camY = player.y; }, 300);""",
 6: """setTimeout(() => { G.n = 1; G.t = HALF + 20; $('title').style.display = 'none'; enterTower(); towerShow(); fade = 0; tapHint = () => {};
      Object.assign(tw.view, { kind: 'meteor', night: true, t: TSTAR + .47 }); updateTower = () => {};
      { const st = document.createElement('style'); st.textContent = '#zoom,#lang,#snd,#enter,#leave{display:none!important}'; document.head.appendChild(st); } }, 300);""",
}
# 2026-11-08 set, in store order: the quiet town as the game opens (its title over the island at night) first, the tower-top shooting star dropped
SCENES_ALL[0] = """setTimeout(() => { G.n = 1; G.t = HALF + 20; tapHint = () => {}; /* 0.2.0: the new wordmark; no language button, no "tap anywhere" (MELO 2026-12-09) */ { const st = document.createElement('style'); st.textContent = '#lang,#snd{display:none!important}'; document.head.appendChild(st); } }, 300);"""
SCENES_ALL[8] = """setTimeout(() => { G.n = 1; G.t = HALF + 20; /* at night too (MELO 2026-12-05) */ enterAlch(); fade = 0; save.fslots = ['sword', 'ruby1', 'sapph1', 'diam1']; Object.assign(alc, { x: 2.75, y: 3.05, path: [] }); setInterval(() => { alc.sayT = alc.aSayT = 0; }, 50); }, 300);"""      # 2026-11-28: the alchemist's house at night, a sword and three gems in the furnace's bubble
SCENES_ALL[9] = """setTimeout(() => { save.equip.weapon = 'facet'; save.cards.coffee = Math.max(2, cardN('coffee')); save.equip.drink = save.equip.drink2 = 'coffee'; save.ch2 = null; enterChurch(2); fade = 0; const c = church, p = c.p; c.fire = null; c.tier = 1; p.x = p.tx = TORCH[0] + 1.0; p.y = p.ty = TORCH[1] + .35; c.cam = null; churchIgnite(); c.foes = []; ch2Spawn(true);
      const e = c.foes.find(f => f.kind === 'archer'); setInterval(() => { c.bannerT = 0; c.say = null; c.foes.forEach(f => { f.app = 0; f.cd = 99; f.wind = 0; f.mv = 0; }); if (e) { e.x = e.wx = TORCH[0] - 2.4; e.y = e.wy = TORCH[1] + 1.2; } }, 30); }, 300);"""      # 2026-12-05: the thicket, the chef alone before its demon, clear of the torch, no bubble
SCENES_ALL[10] = """setTimeout(() => { save.cards.longbow = 1; save.equip.weapon = 'longbow'; save.cards.coffee = Math.max(2, cardN('coffee')); save.equip.drink = save.equip.drink2 = 'coffee'; save.ch2 = null; enterChurch(2); fade = 0; const c = church, p = c.p;
      Object.assign(c, { foes: [], npcs: [], chest: null, fight: false, done: true, torchOn: true, torchF: 1, lit: 1, cut2: null, cut2Done: true, practice: false, tier: TIERS, cam: null, zk: 1 }); c.fire = { x: TORCH[0] - 2.4, y: TORCH[1] + 1.0, t0: -99 };
      p.x = p.tx = TORCH[0] + 1.0; p.y = p.ty = TORCH[1] + .35; p.target = null; /* where he stood in the old thicket shot (MELO 2026-12-08) */
      setInterval(() => { c.bannerT = 0; c.say = null; c.npcs = []; c.chest = null; c.gate = null; c.exitOpen = false; }, 30); }, 300);"""      # 2026-12-08 (0.1.25): the thicket won, the pillar of fire where the great demon fell, the camera not yet drawn back, no title; the chef with a longbow before the torch
SCENES_ALL[11] = """setTimeout(() => { G.n = 1; G.t = HALF + 20; $('title').style.display = 'none'; enterTower(); fade = 0; tapHint = () => {};
      { const st = document.createElement('style'); st.textContent = '#zoom,#lang,#snd,#enter,#leave{display:none!important}'; document.head.appendChild(st); } }, 300);"""      # 0.2.0: inside the clock tower, just come in, before the two chapters (MELO 2026-12-09)
SCENES_ALL[12] = """setTimeout(() => { G.n = 1; G.t = HALF + 20; $('title').style.display = 'none'; enterTower(); towerShow(); fade = 0; tapHint = () => {};
      Object.assign(tw.view, { kind: 'meteor', night: true, t: TSTAR + 0.47 }); updateTower = () => {};
      { const st = document.createElement('style'); st.textContent = '#zoom,#lang,#snd,#enter,#leave{display:none!important}'; document.head.appendChild(st); } }, 300);"""      # 0.2.14: the night view from the top of the tower as the shooting star crosses, no "tap anywhere to go on" (MELO 2026-12-21), in place of the title
ORDER = [10, 1, 5, 2, 8, 11, 3, 12]      # scene numbers in the order they appear in the store (0.2.0: the tower room before the chapters; the zoomed-out island and the close-up town dropped too; the title without its steam); the files are numbered 1.. in this order
SCENES_ALL = {i + 1: SCENES_ALL[k] for i, k in enumerate(ORDER)}
ONLY = [int(x) for x in os.environ.get("ONLY", "").split(",") if x]
SCENES = {k: v for k, v in SCENES_ALL.items() if not ONLY or k in ONLY}
def page(n, lang):
    src = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    src = src.replace("  if (!storyRain)\n    for (let i = 0; i < 3; i++) {", "  if (!storyRain && !window.__noGeese)\n    for (let i = 0; i < 3; i++) {", 1)      # no birds across the title
    src = src.replace("const cookT = () =>", "let cookT = () =>", 1)
    i = src.rfind('</body>'); p = f'/dev/shm/ladle/shot{n}.html'
    open(p, 'w', encoding='utf-8').write(src[:i] + '<script>' + COMMON + SCENES_ALL[n] + '</script>' + src[i:]); return p
langs = (sys.argv[1] if len(sys.argv) > 1 else 'hans,hant,en').split(','); dev = sys.argv[2] if len(sys.argv) > 2 else 'both'
for lg in langs:
    d = f'{OUT}/{LOC[lg]}'; os.makedirs(d, exist_ok=True)
    for n in SCENES:
        p = page(n, lg)
        if dev in ('iphone', 'both'):
            subprocess.run([HS, '--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu', '--hide-scrollbars', '--window-size=440,956', '--force-device-scale-factor=3', '--virtual-time-budget=7000', f'--screenshot={d}/iphone_{n}.png', f'file://{p}?lang={lg}'], capture_output=True, timeout=200)
            im = Image.open(f'{d}/iphone_{n}.png').convert('RGB'); assert im.size == (1320, 2868), im.size; im.save(f'{d}/iphone_{n}.png')
        if dev in ('ipad', 'both'):
            # 0.2.6: the app shows the page as it is, like the web (MELO 2026-12-13)
            subprocess.run([HS, '--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu', '--hide-scrollbars', '--window-size=1024,1366', '--force-device-scale-factor=2', '--virtual-time-budget=7000', f'--screenshot={d}/ipad_s{n}.png', f'file://{p}?lang={lg}'], capture_output=True, timeout=200)
            im = Image.open(f'{d}/ipad_s{n}.png').convert('RGB'); assert abs(im.size[0] - 2048) < 8 and abs(im.size[1] - 2732) < 8, im.size; im.resize((2048, 2732), Image.LANCZOS).save(f'{d}/ipad_{n}.png'); os.remove(f'{d}/ipad_s{n}.png')
        print(lg, n, 'ok')
# 0.2.16 (MELO 2026-12-23): no preview video; the App Store poster (tools/promo/poster/poster_store.html) is the last shot
if not ONLY or len(ORDER) + 1 in ONLY:
    N = len(ORDER) + 1
    subprocess.run(['node', os.path.join(ROOT, 'tools/promo/poster/pshot_store.cjs'), OUT, ','.join(langs)], check=True, timeout=300)
    for lg in langs:
        d = f'{OUT}/{LOC[lg]}'
        for dv, size in (('iphone', (1320, 2868)), ('ipad', (2048, 2732))):
            if dev not in (dv, 'both'): os.remove(f'{d}/poster_{dv}.png'); continue
            im = Image.open(f'{d}/poster_{dv}.png').convert('RGB'); assert abs(im.size[0] - size[0]) < 4 and abs(im.size[1] - size[1]) < 4, im.size
            im.resize(size, Image.LANCZOS).save(f'{d}/{dv}_{N}.png'); os.remove(f'{d}/poster_{dv}.png')
        print(lg, N, 'poster ok')
