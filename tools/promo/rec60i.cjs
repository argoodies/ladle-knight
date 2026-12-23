// 60fps landscape recorder: node rec60.cjs <scene> <from30> <to30> [lang]  — scripted timelines stay keyed to 30fps frame numbers
const { chromium } = require('/tmp/node_modules/playwright'); const fs = require('fs');
const [name, from, to, LG] = [process.argv[2], +process.argv[3], +process.argv[4], process.argv[5] || 'hans'];
const out = `/dev/shm/ladle/w/i_${name}_${LG}`; fs.rmSync(out, { recursive: true, force: true }); fs.mkdirSync(out, { recursive: true });
(async () => { const b = await chromium.launch({ executablePath: '/root/.cache/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell', args: ['--no-sandbox'] });
  const p = await b.newPage({ viewport: { width: 1024, height: 768 }, deviceScaleFactor: 2 }); p.on('pageerror', e => console.log('ERR', e.message)); p.on('console', m => { if (/nohit/.test(m.text())) console.log(m.text()); });
  await p.goto(`file:///dev/shm/ladle/vid/${name}.html?lang=${LG}`); await p.waitForTimeout(1500);
  await p.evaluate(() => { window.requestAnimationFrame = () => 0; window.__vt = performance.now(); performance.now = () => window.__vt; const d0 = Date.now() - window.__vt; Date.now = () => d0 + window.__vt; }); await p.waitForTimeout(100);
  let k = 0;
  for (let i = 0; i < to * 2; i++) {
    await p.evaluate(i => { if (i % 2 === 0) { window.__F = i / 2; } window.__vt += 1000 / 60; if (i % 2 === 0 && window.__auto) __auto(); frame(last + 1000 / 60); }, i);
    if (i >= from * 2) await p.screenshot({ path: `${out}/${String(k++).padStart(4, '0')}.jpg`, type: 'jpeg', quality: 90, clip: { x: 0, y: 96, width: 1024, height: 576 } });
  }
  fs.writeFileSync(`${out}/ev.json`, JSON.stringify(await p.evaluate(() => window.__ev || []))); await b.close(); console.log(name, k); })();
