const { chromium } = require('/tmp/node_modules/playwright');
(async () => { const b = await chromium.launch({ executablePath: '/root/.cache/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell', args: ['--no-sandbox'] });
  for (const lg of process.argv.slice(2)) { const p = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 2 });
    await p.goto(`file:///tmp/poster3/poster_w_${lg}.html`); await p.waitForTimeout(1500); await p.screenshot({ path: `/tmp/poster3/poster_w_${lg}.png` }); }
  await b.close(); })();
