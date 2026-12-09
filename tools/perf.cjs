#!/usr/bin/env node
// Frame cost of each scene, for every build (MELO 2026-11-22: the ramen shop dropped frames on the phone while the other
// scenes did not). Headless Chromium at a phone's size (390x844 at 3x) with the CPU slowed 4x; the game's clock is
// stepped by hand and each frame is forced all the way to pixels (a getImageData read) before the next is timed.
// Each scene is timed by day and at night: two frames to settle, then the median of N. The milliseconds depend on the
// machine, so each scene is also given as a multiple of the town's on the same run; with a second page (the previous
// build) both are timed side by side and the change is shown.
// With two pages they are timed in turn, scene by scene, for PERF_R rounds (default 3, the order swapped each round),
// and each keeps its best; a scene is flagged only when both its day and its night are 15% or more slower.
//
// usage: node tools/perf.cjs [outDir=perf] [page=index.html] [previousPage]
// writes <outDir>/perf.json and <outDir>/report.md. Needs `playwright` (PW=<path> to point at another copy).
const path = require('path'), fs = require('fs');
const { chromium } = require(process.env.PW || 'playwright');
const OUT = path.resolve(process.argv[2] || 'perf'), PAGES = [['now', process.argv[3] || 'index.html'], ['prev', process.argv[4]]].filter(x => x[1] && fs.existsSync(x[1]));
const N = +(process.env.PERF_N || 9),
  R = +(process.env.PERF_R || 3); /* rounds: each scene's best median of R */
const SCENES = [['town', null, '小镇'], ['stall', 'enterStall', '拉面馆'], ['stall_customer', 'enterStall', '拉面馆（有客人）'], ['bar', 'enterBar', '饮品店'], ['church', 'enterChurch', '教堂'], ['library', 'enterLib', '图书馆'], ['tower', 'enterTower', '钟楼'], ['thicket', null, '丛林'], ['thicket_fight', null, '丛林（第4关战斗）'], ['pillar', null, '丛林（通天火柱）']]; /* the thicket, its fight and the pillar of fire: the heaviest scenes (MELO 2026-12-05) */

async function open(b, file) {
  const p = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 3 });
  const errors = []; p.on('pageerror', e => errors.push(e.message));
  await p.goto('file://' + path.resolve(file) + '?lang=hans#world'); await p.waitForTimeout(1500);
  const cdp = await p.context().newCDPSession(p); await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 }); /* slowed once loaded: loading slowed could time out */
  await p.evaluate(() => { window.requestAnimationFrame = () => 0; });
  return { p, errors };
}
const timeScene = (p, enter, night, id) =>
  p.evaluate(([enter, night, N, id]) => {
      try {
        const flush = () => { cv.getContext('2d').getImageData(0, 0, 1, 1); };
        mode = 'world'; if (enter) window[enter](); fade = 0; G.n = night;
        if (id === 'stall_customer' && typeof spawnCustomer === 'function') spawnCustomer();
        if (id === 'thicket' || id === 'thicket_fight') { save.ch2 = null; enterChurch(2); church.fire = null; fade = 0; }
        if (id === 'thicket_fight') { const c = church; c.tier = 4; c.p.x = c.p.tx = TORCH[0] + 0.6; c.p.y = c.p.ty = TORCH[1] + 0.9; churchIgnite(); }
        if (id === 'pillar') { save.ch2 = { x: 6, y: 5.5 }; enterChurch(2); fade = 0; }
        let T = last || performance.now(); const F = () => { T += 1000 / 30; frame(T); G.n = night; };
        F(); F(); flush(); const xs = [];
        for (let i = 0; i < N; i++) { const t0 = performance.now(); F(); flush(); xs.push(performance.now() - t0); }
        xs.sort((a, b) => a - b); return +xs[N >> 1].toFixed(1);
      } catch (e) { return 'ERR ' + e.message; }
    }, [enter, night, N, id]);

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const b = await chromium.launch({ args: ['--no-sandbox'] }), pages = {}, out = {};
  for (const [tag, file] of PAGES) { pages[tag] = await open(b, file); out[tag] = { res: {}, errors: pages[tag].errors }; }
  /* against the runner's own noise (MELO 2026-12-06: +36..68% reported where nothing had changed): the two builds are timed in turn, scene by scene, the order swapped each round, and each keeps its best of R rounds */
  for (let r = 0; r < R; r++)
    for (const [id, enter] of SCENES)
      for (const night of [0, 1]) {
        const k = id + (night ? '_night' : '_day'), order = r % 2 ? PAGES.slice().reverse() : PAGES;
        for (const [tag] of order) {
          const v = await timeScene(pages[tag].p, enter, night, id), was = out[tag].res[k];
          out[tag].res[k] = typeof v !== 'number' ? (typeof was === 'number' ? was : v) : typeof was === 'number' ? Math.min(was, v) : v;
        }
      }
  for (const tag in pages) { console.log(tag, JSON.stringify(out[tag].res)); await pages[tag].p.close(); }
  await b.close();
  fs.writeFileSync(path.join(OUT, 'perf.json'), JSON.stringify(out, null, 1));
  const now = out.now.res, prev = out.prev && out.prev.res, x = (r, k) => typeof r[k] === 'number' && typeof r.town_day === 'number' ? (r[k] / r.town_day).toFixed(1) + '×' : '–';
  let md = `## 各场景每帧耗时\n\n手机尺寸 390×844 @3x，CPU 降速 4 倍，每项取 ${N} 帧中位数、新旧两版交替测 ${R} 轮取最好的一轮，越低越好。白天和夜晚都慢了 15% 以上才标 ⚠️。毫秒数随机器变化，“相对小镇”一栏可跨机器比较。\n\n`;
  md += `| 场景 | 白天 ms | 夜晚 ms | 相对小镇 |${prev ? ' 上一版 白天/夜晚 ms | 变化 白天/夜晚 |' : ''}\n|---|---|---|---|${prev ? '---|---|' : ''}\n`;
  for (const [id, , name] of SCENES) {
    const d = now[id + '_day'], n = now[id + '_night'];
    let row = `| ${name} | ${d} | ${n} | ${x(now, id + '_day')} |`;
    if (prev) { const pd = prev[id + '_day'], pn = prev[id + '_night'],
        pc = (a, b) => (typeof a === 'number' && typeof b === 'number' ? Math.round((a / b - 1) * 100) : null),
        cd = pc(d, pd), cn = pc(n, pn), f = c => (c === null ? '–' : (c > 0 ? '+' : '') + c + '%');
      row += ` ${pd} / ${pn} | ${f(cd)} / ${f(cn)}${cd !== null && cn !== null && cd >= 15 && cn >= 15 ? ' ⚠️' : ''} |`; }
    md += row + '\n';
  }
  const errs = Object.entries(out).flatMap(([t, o]) => o.errors.map(e => `${t}: ${e}`));
  if (errs.length) md += `\n页面报错：\n\n${errs.map(e => '- ' + e).join('\n')}\n`;
  fs.writeFileSync(path.join(OUT, 'report.md'), md); console.log(md);
})().catch(e => { console.error(e); process.exit(1); });
