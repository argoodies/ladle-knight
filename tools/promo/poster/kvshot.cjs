const { chromium } = require('/tmp/node_modules/playwright');
(async () => { const b = await chromium.launch({ executablePath: '/root/.cache/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell', args: ['--no-sandbox'] });
  const [f, w, h, out] = process.argv.slice(2); const p = await b.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: +(process.env.DPR||1) });
  await p.goto(`file:///tmp/poster3/${f}`); await p.waitForTimeout(1500); await p.screenshot({ path: out }); await b.close(); })();
