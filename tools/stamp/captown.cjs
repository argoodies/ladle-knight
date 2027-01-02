const { chromium } = require(process.env.PLAYWRIGHT || 'playwright'), path = require('path');
(async () => { const b = await chromium.launch({ args: ['--no-sandbox'] });
  const p = await b.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 4 });
  await p.addInitScript(() => localStorage.setItem('ctramen_lang','hans'));
  await p.goto('file://' + path.resolve(__dirname, '../../index.html')); await p.waitForTimeout(2500);
  await p.evaluate(() => {
    skyNow = function () { ctx.save(); ctx.setTransform(1,0,0,1,0,0); ctx.fillStyle = '#ff00ff'; ctx.fillRect(0,0,ctx.canvas.width,ctx.canvas.height); ctx.restore(); };
    drawOrb = () => {}; clouds = () => {}; glow = () => {};
    const L = line; line = (pts, c, w, a) => (pts.length === 3 && w === 2 ? 0 : L(pts, c, w, a));
    document.querySelectorAll('button,div').forEach(e => { if (e.id !== 'c') e.style.visibility = 'hidden'; });
  });
  await p.waitForTimeout(1500);
  await p.screenshot({ path: path.join(__dirname, 'town_raw.png') });
  await b.close(); })();
