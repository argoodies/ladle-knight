const { chromium } = require(process.env.PLAYWRIGHT || 'playwright'), path = require('path');
(async () => { const b = await chromium.launch({ args: ['--no-sandbox'] });
  for (const L of ['hans','en']) {
  const p = await b.newPage({ viewport: { width: 400, height: 800 }, deviceScaleFactor: 1 });
  await p.addInitScript(l => { try { localStorage.setItem('ctramen_lang', l); } catch (e) {} }, L);
  await p.goto('file://' + path.resolve(__dirname, '../../index.html')); await p.waitForTimeout(1500);
  const r = await p.evaluate(async () => { await titleFontReady(); await document.fonts.ready; window.DPR_SAVE = DPR;
    const o = makeTitleArt(300); const c = o.all; return { lang: LANG, keys: Object.keys(o), url: (c.toDataURL ? c.toDataURL() : null) }; });
  console.log(L, r.lang, r.keys);
  if (r.url) require('fs').writeFileSync(path.join(__dirname, 'titleart-' + L + '.png'), Buffer.from(r.url.split(',')[1], 'base64'));
  await p.close(); }
  await b.close(); })();
