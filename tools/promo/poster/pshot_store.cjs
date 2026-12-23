// node pshot_store.cjs <outDir> [langs] — renders poster_store.html to <outDir>/<locale>/poster_{iphone,ipad}.png (1320x2868 / 2048x2732)
const { chromium } = require('/tmp/node_modules/playwright'), fs = require('fs'), path = require('path');
const out = process.argv[2], langs = (process.argv[3] || 'hans,hant,en').split(','), LOC = { hans: 'zh-Hans', hant: 'zh-Hant', en: 'en-US' };
const DEV = { iphone: [2346, 1320 / 1080], ipad: [1440, 2048 / 1080] };
(async () => { const b = await chromium.launch({ executablePath: '/root/.cache/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell', args: ['--no-sandbox'] });
  for (const lg of langs) for (const [dev, [h, dpr]] of Object.entries(DEV)) {
    const p = await b.newPage({ viewport: { width: 1080, height: h }, deviceScaleFactor: dpr });
    await p.goto(`file://${__dirname}/poster_store.html?lang=${lg}&dev=${dev}`); await p.waitForTimeout(2000);
    const d = path.join(out, LOC[lg]); fs.mkdirSync(d, { recursive: true }); await p.screenshot({ path: `${d}/poster_${dev}.png` }); await p.close(); }
  await b.close(); })();
