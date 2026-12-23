const { chromium } = require('/tmp/node_modules/playwright');
(async () => { const b = await chromium.launch({ executablePath: '/root/.cache/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell', args: ['--no-sandbox'] });
  const p = await b.newPage({ viewport: { width: 1800, height: 1080 }, deviceScaleFactor: 2 });
  await p.goto('file:///tmp/kvwork/card2t.html'); await p.waitForTimeout(1200); await p.screenshot({ path: '/tmp/kvwork/card2t_full.png', omitBackground: true }); await b.close(); })();
