#!/usr/bin/env node
// Frame cost of each scene, for every build (MELO 2026-11-22: the ramen shop dropped frames on the phone while the other
// scenes did not). Headless Chromium at a phone's size (390x844 at 3x) with the CPU slowed 4x; the game's clock is
// stepped by hand and each frame is forced all the way to pixels (a getImageData read) before the next is timed.
// Each scene is timed by day and at night: two frames to settle, then the median of N. The milliseconds depend on the
// machine, so each scene is also given as a multiple of the town's on the same run; with a second page (the previous
// build) both are timed side by side and the change is shown.
//
// usage: node tools/perf.cjs [outDir=perf] [page=index.html] [previousPage]
// writes <outDir>/perf.json and <outDir>/report.md. Needs `playwright` (PW=<path> to point at another copy).
const path = require('path'), fs = require('fs');
const { chromium } = require(process.env.PW || 'playwright');
const OUT = path.resolve(process.argv[2] || 'perf'), PAGES = [['now', process.argv[3] || 'index.html'], ['prev', process.argv[4]]].filter(x => x[1] && fs.existsSync(x[1]));
const N = +(process.env.PERF_N || 9);
const SCENES = [['town', null, '小镇'], ['stall', 'enterStall', '拉面馆'], ['stall_customer', 'enterStall', '拉面馆（有客人）'], ['bar', 'enterBar', '饮品店'], ['church', 'enterChurch', '教堂'], ['library', 'enterLib', '图书馆'], ['tower', 'enterTower', '钟楼'], ['thicket', null, '密林'], ['thicket_fight', null, '密林（第4关战斗）'], ['pillar', null, '密林（通天火柱）']]; /* the thicket, its fight and the pillar of fire: the heaviest scenes (MELO 2026-12-05) */

async function measure(b, file) {
  const p = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 3 });
  const errors = []; p.on('pageerror', e => errors.push(e.message));
  await p.goto('file://' + path.resolve(file) + '?lang=hans#world'); await p.waitForTimeout(1500);
  const cdp = await p.context().newCDPSession(p); await cdp.send('Emulation.setCPUThrottlingRate', { rate: 4 }); /* slowed once loaded: loading slowed could time out */
  await p.evaluate(() => { window.requestAnimationFrame = () => 0; });
  const res = {};
  for (const [id, enter] of SCENES) for (const night of [0, 1]) {
    res[id + (night ? '_night' : '_day')] = await p.evaluate(([enter, night, N, id]) => {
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
  }
  await p.close(); return { res, errors };
}

(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const b = await chromium.launch({ args: ['--no-sandbox'] }); const out = {};
  for (const [tag, file] of PAGES) { out[tag] = await measure(b, file); console.log(tag, JSON.stringify(out[tag].res)); }
  await b.close();
  fs.writeFileSync(path.join(OUT, 'perf.json'), JSON.stringify(out, null, 1));
  const now = out.now.res, prev = out.prev && out.prev.res, x = (r, k) => typeof r[k] === 'number' && typeof r.town_day === 'number' ? (r[k] / r.town_day).toFixed(1) + '×' : '–';
  let md = `## 各场景每帧耗时\n\n手机尺寸 390×844 @3x，CPU 降速 4 倍，每项取 ${N} 帧中位数，越低越好。毫秒数随机器变化，“相对小镇”一栏可跨机器比较。\n\n`;
  md += `| 场景 | 白天 ms | 夜晚 ms | 相对小镇 |${prev ? ' 上一版 白天/夜晚 ms | 变化 |' : ''}\n|---|---|---|---|${prev ? '---|---|' : ''}\n`;
  for (const [id, , name] of SCENES) {
    const d = now[id + '_day'], n = now[id + '_night'];
    let row = `| ${name} | ${d} | ${n} | ${x(now, id + '_day')} |`;
    if (prev) { const pd = prev[id + '_day'], pn = prev[id + '_night'], ch = typeof pd === 'number' && typeof d === 'number' ? Math.round((d / pd - 1) * 100) : null;
      row += ` ${pd} / ${pn} | ${ch === null ? '–' : (ch > 0 ? '+' : '') + ch + '%' + (ch >= 25 ? ' ⚠️' : '')} |`; }
    md += row + '\n';
  }
  const errs = Object.entries(out).flatMap(([t, o]) => o.errors.map(e => `${t}: ${e}`));
  if (errs.length) md += `\n页面报错：\n\n${errs.map(e => '- ' + e).join('\n')}\n`;
  fs.writeFileSync(path.join(OUT, 'report.md'), md); console.log(md);
})().catch(e => { console.error(e); process.exit(1); });
