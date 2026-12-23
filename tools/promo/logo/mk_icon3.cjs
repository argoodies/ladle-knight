// icon ideas 1 and 3 (MELO 2026-12-03): 1, the ladle as a knight's sword, alone and big, a burst of sparks off its round back;
// 3, the whirlwind's rings pressing in from the right, the chef's hat and raised ladle in the lower left meeting them in sparks
const { chromium } = require('/tmp/node_modules/playwright');
(async () => { const b = await chromium.launch({ executablePath: '/root/.cache/ms-playwright/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell', args: ['--no-sandbox'] }); const p = await b.newPage({ viewport: { width: 400, height: 700 } }); const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto('file:///root/clocktower-ramen/index.html?lang=hans'); await p.waitForTimeout(1500);
  await p.evaluate(d => { window.__DY = d; }, [+(process.env.ICON_DY ?? 0), +(process.env.ICON_DY2 ?? 100), +(process.env.ICON_DYL ?? 100)]);
  const out = await p.evaluate(() => {
    G.n = 1; G.t = HALF + 20;
    const N = 1024, res = {}, keep = ctx, DY = window.__DY[0], DY2 = window.__DY[1], DYL = window.__DY[2];      // how far the chef, the swing and sparks, and the ladle are lifted (px of 1024)
    const sky = () => { const g = ctx.createRadialGradient(N * 0.5, N * 0.45, 0, N * 0.5, N * 0.45, N * 0.8); g.addColorStop(0, '#3b2b70'); g.addColorStop(1, '#120f30'); ctx.fillStyle = g; ctx.fillRect(0, 0, N, N);
      let sd = 13; const rnd = () => (sd = (sd * 16807) % 2147483647) / 2147483647; for (let i = 0; i < 55; i++) { const sx = rnd() * N, sy = rnd() * N, sr = 1 + rnd() * 2.2, sa = 0.2 + rnd() * 0.45; if (![[482, 816 - DYL], [422, 632 - DY], [378, 739 - DY], [217, 792 - DY], [230, 853 - DY], [187, 583 - DY], [238, 667 - DY]].some(([qx, qy]) => Math.hypot(sx - qx, sy - qy) < 40)) circ(sx, sy, sr, [255, 255, 255], sa); } return rnd; }; // no star at the ladle's handle end, by his right cheek, by his neck beside his left arm by his left eye or by his mouth, where they read as part of him (MELO 2026-12-03)
    const star = (x, y, Rr, w, col) => { ctx.beginPath(); for (let i = 0; i < 8; i++) { const a = i * Math.PI / 4 - Math.PI / 2, rr = i % 2 ? Rr * w : Rr; ctx.lineTo(x + Math.cos(a) * rr, y + Math.sin(a) * rr); } ctx.closePath(); ctx.fillStyle = css(col); ctx.fill(); };
    // the Ring of Sparks' own burst, as the game draws it (f.k === 'spark'), caught a moment in: a glow, a ring of embers flying out and starting to fall, the flash at its heart
    const U = 0.16, halo = (sx, sy, S) => glow(sx, sy, S * (1 + 1.2 * eout(U)) * 1.2, [255, 150, 60], 0.95); // its glow, behind the ladle, a little stronger for the icon
    const burst = (sx, sy, S, rnd, u = U) => {
      const K = S, cy = sy, e = eout(u), q0 = sx;
      for (let i = 0; i < 12; i++) {
        const a = (i * TAU) / 12 + (i % 2) * 0.3, d = K * (0.25 + 1.1 * e) * (0.7 + (0.3 * ((i * 7) % 5)) / 4),
          x = q0 + Math.cos(a) * d, y = cy + Math.sin(a) * d * 0.7 + K * 0.9 * u * u;
        circ(x, y, K * 0.075, i % 3 ? [255, 190, 80] : [255, 240, 180], 1); // its embers, full and bright at this size
      }
      glow(q0, cy, K * 0.6, [255, 236, 180], 0.9); circ(q0, cy, K * 0.3 * (1 - u / 0.3), [255, 240, 190], 0.95);
    };
    const mk = (name, f) => { const c = document.createElement('canvas'); c.width = c.height = N * 3; ctx = c.getContext('2d'); ctx.scale(3, 3); f(); res[name] = c.toDataURL('image/png'); };
    // the ruby's burn as the game draws it on a foe (e.burnN): a warm glow and diamond flames licking up, caught at one moment, big
    const fire = (fx, fy, k, t, n = 6, spr = 0.3, L = 2, sz = 1) => { glow(fx, fy - k * 0.6, k * 1.25, [255, 120, 50], 0.85);
      for (let j = 0; j < L; j++) for (let i = 0; i < n; i++) { const ph = (t * 2.2 + i / n + j * 0.5 / n) % 1, fx2 = fx + Math.sin(i * 2.1 + j * 1.3 + t * 3) * k * spr, fy2 = fy - k * (0.2 + ph * 1.2), r2 = k * 0.2 * sz * (1 - ph * 0.7) * (j ? 0.8 : 1);
        poly([[fx2, fy2 - r2 * 2.2], [fx2 + r2, fy2], [fx2, fy2 + r2 * 0.8], [fx2 - r2, fy2]], mix([255, 220, 120], [240, 90, 40], ph), 0.95 * (1 - ph * 0.45)); } };
    const chef = () => { const K = 640, cx = N * 0.3, cy = N * 1.2, hx = cx + K * 0.3, hy = cy - K * 0.62, lr = K * 0.3, rot = 0.5;
      glow(cx, cy - K * 0.9, K * 0.8, [255, 240, 200], 0.2); fig(cx, cy, K, { kind: 'chef', apron: [220, 80, 80] }); };
    // a swing with nothing in the hand (MELO 2026-12-03): a crescent of light sweeping past the chef, thick in the middle, thin at both ends
    const swoosh = (cx, cy, R, a0, a1, th, col, al) => { const n = 40, out = [], inn = [];
      for (let i = 0; i <= n; i++) { const u = i / n, a = a0 + (a1 - a0) * u, w = th * Math.sin(Math.PI * Math.pow(u, 0.8)); out.push([cx + Math.cos(a) * R, cy + Math.sin(a) * R]); inn.push([cx + Math.cos(a) * (R - w), cy + Math.sin(a) * (R - w)]); }
      poly(out.concat(inn.reverse()), col, al); };
    // the game's own cut (church, p.sw > 0): a white arc round his middle, radius K*1.05, a radian long, K*0.16 thick with round ends; here aimed up and to his front right, across the fire (MELO 2026-12-03)
    const cut = (u) => { const K = 640, cx = N * 0.3, cy = N * 1.2, sa = -0.78, a0 = sa - 1.1 + u * 1.2;
      ctx.beginPath(); ctx.arc(cx, cy - K * 0.5, K * 1.05, a0, a0 + 1.0); ctx.strokeStyle = css([255, 255, 255], 0.9); ctx.lineWidth = K * 0.16; ctx.lineCap = 'round'; ctx.stroke(); };
    // the cut aimed at the fire in the middle of the icon: the same white arc round his middle, its radius reaching the icon's centre, its middle across it (MELO 2026-12-03)
    // a lit cut of its own (MELO 2026-12-03): a crescent, thick in the middle and sharp at both ends, faint at the tail and white-hot at the head, a warm glow round it, a bright edge along its outside and a glint at its tip
    // the cut from his left side, in front of him, through the icon's very centre, round to behind him on the right (MELO 2026-12-03): the circle through three points, the head at the right-hand end
    const cut2 = (A, B, C) => { const [ax, ay] = A, [bx, by] = B, [qx, qy] = C, d = 2 * (ax * (by - qy) + bx * (qy - ay) + qx * (ay - by)),
        cx = ((ax * ax + ay * ay) * (by - qy) + (bx * bx + by * by) * (qy - ay) + (qx * qx + qy * qy) * (ay - by)) / d,
        cy = ((ax * ax + ay * ay) * (qx - bx) + (bx * bx + by * by) * (ax - qx) + (qx * qx + qy * qy) * (bx - ax)) / d, R0 = Math.hypot(ax - cx, ay - cy);
      const an = (x, y) => Math.atan2(y - cy, x - cx), aA = an(ax, ay), aB = an(bx, by), aC = an(qx, qy), norm = v => ((v % TAU) + TAU) % TAU,
        cw = norm(aB - aA) < norm(aC - aA), span = cw ? norm(aC - aA) : -norm(aA - aC), th = N * 0.12, n = 120, out = [], inn = [], side = 1;
      for (let i = 0; i <= n; i++) { const u = i / n, a = aA + span * u, w = th * Math.pow(Math.sin(Math.PI * Math.pow(u, 1.6)), 0.8); out.push([cx + Math.cos(a) * (R0 + w / 2), cy + Math.sin(a) * (R0 + w / 2)]); inn.push([cx + Math.cos(a) * (R0 - w / 2), cy + Math.sin(a) * (R0 - w / 2)]); }
      const s0 = cw ? aA : aC, sp = Math.abs(span) / TAU, grad = (c, al) => { const g = ctx.createConicGradient(s0, cx, cy), st = (f, v) => g.addColorStop(cw ? f * sp : (1 - f) * sp, `rgba(${c},${v})`);
          st(0, 0); st(0.5, al * 0.35); st(0.9, al); st(1, al); g.addColorStop(Math.min(1, sp + 0.002), `rgba(${c},0)`); return g; };
      const path = () => { ctx.beginPath(); out.concat(inn.slice().reverse()).forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y))); ctx.closePath(); };
      ctx.save(); ctx.shadowColor = 'rgba(255,190,110,0.9)'; ctx.shadowBlur = N * 0.06; path(); ctx.fillStyle = grad('255,200,130', 0.75); ctx.fill(); ctx.restore();
      ctx.save(); path(); ctx.fillStyle = grad('255,246,225', 0.95); ctx.globalCompositeOperation = 'lighter'; ctx.fill(); ctx.restore();
      const edge = cy < by ? out : inn; /* the bright edge along the outside of the curve */
      ctx.save(); ctx.beginPath(); edge.forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y))); ctx.strokeStyle = grad('255,255,255', 1); ctx.lineWidth = N * 0.012; ctx.lineCap = 'round'; ctx.stroke(); ctx.restore(); };
    mk('cut', () => { sky(); ctx.save(); ctx.translate(0, -DY2); /* the picture sat low (MELO 2026-12-04): the swing and its sparks lifted DY2 px ('C'); the ladle with them (its grip a little above his hand), the chef where he was ('A') */ halo(N * 0.67, N * 0.52, 340); burst(N * 0.67, N * 0.52, 340, () => 0); cut2([N * 0.1, N * 0.55], [N * 0.5, N * 0.56], [N * 0.94, N * 0.84]); ctx.restore(); ctx.save(); ctx.translate(0, -DY); chef(); ctx.restore(); ctx.save(); ctx.translate(0, -DYL); { const r = 182, rot = 1.95, hx = N * 0.3 + 640 * 0.3, hy = N * 1.2 - 640 * 0.62; drawFacet(hx + Math.sin(rot) * 0.46 * r, hy - Math.cos(rot) * 0.46 * r, r, 1, rot, 0.42); } ctx.restore(); /* the ladle in his hand at the end of the swing, its grip's end where the game holds every weapon (his hand: x + .3K, y - .62K), its bowl to the lower right, a little flatter than the cut (MELO 2026-12-03, 'C') */ });
    if (0) mk('swA', () => { sky(); fire(N * 0.6, N * 0.78, 520, 0.37, 7); chef(); swoosh(N * 0.36, N * 0.6, N * 0.4, -1.25, 0.55, N * 0.11, [255, 248, 225], 0.95); });
    // B: the same crescent fading in from its tail, the leading end brightest, as a motion blur would
    const fade = (cx, cy, R, a0, a1, th) => { const n = 60, out = [], inn = [];
      for (let i = 0; i <= n; i++) { const u = i / n, a = a0 + (a1 - a0) * u, w = th * Math.sin(Math.PI * Math.pow(u, 0.8)); out.push([cx + Math.cos(a) * R, cy + Math.sin(a) * R]); inn.push([cx + Math.cos(a) * (R - w), cy + Math.sin(a) * (R - w)]); }
      const g = ctx.createConicGradient(a0, cx, cy), span = (a1 - a0) / TAU; g.addColorStop(0, 'rgba(255,248,225,0)'); g.addColorStop(span * 0.55, 'rgba(255,248,225,0.45)'); g.addColorStop(span, 'rgba(255,250,232,1)'); g.addColorStop(Math.min(1, span + 0.001), 'rgba(255,250,232,0)');
      ctx.beginPath(); out.concat(inn.reverse()).forEach(([x, y], i) => (i ? ctx.lineTo(x, y) : ctx.moveTo(x, y))); ctx.closePath(); ctx.fillStyle = g; ctx.fill(); };
    if (0) mk('swB', () => { sky(); fire(N * 0.6, N * 0.78, 520, 0.37, 7); chef(); fade(N * 0.36, N * 0.6, N * 0.4, -1.25, 0.55, N * 0.11); });
    if (0) mk('fireB', () => { sky(); fire(N * 0.6, N * 0.78, 520, 0.37, 7); { const x = N * 0.62, y = N * 0.62, s = 70; glow(x, y, s * 2.6, [255, 60, 70], 0.8); drawItem('ruby1', x, y, s * 1.4); } chef(); });
    ctx = keep; return res;
    // 1: the ladle, the sword
    mk('one', () => { const rnd = sky(); const r = 470, rot = 0.42, hx = N * 0.4, hy = N * 0.62;
      const R = (lx, ly) => [hx + lx * Math.cos(rot) - ly * Math.sin(rot), hy + lx * Math.sin(rot) + ly * Math.cos(rot)];
      const [sx, sy] = R(r * 0.36, -r * 0.86);
      halo(sx, sy, 230);
      drawFacet(hx, hy, r, 1, rot, 0.95);
      burst(sx, sy, 300, rnd); });
    // 3: hat and ladle against the whirlwind
    mk('three', () => { const rnd = sky(); // no foe in it (MELO 2026-12-03); the burst behind him, everything of his in front of it
      const K = 640, cx = N * 0.3, cy = N * 1.2, hx = cx + K * 0.3, hy = cy - K * 0.62, lr = K * 0.3, rot = 0.5,
        R = (lx, ly) => [hx + lx * Math.cos(rot) - ly * Math.sin(rot), hy + lx * Math.sin(rot) + ly * Math.cos(rot)],
        [bx, by] = [N * 0.62, N * 0.4];
      halo(bx, by, 380);
      burst(bx, by, 380, rnd);
      glow(cx, cy - K * 0.9, K * 0.8, [255, 240, 200], 0.2);
      fig(cx, cy, K, { kind: 'chef', apron: [220, 80, 80] });
      drawFacet(hx, hy, lr, 1, rot, 0.42); });
    ctx = keep; return res;
  });
  for (const [k, u] of Object.entries(out)) require('fs').writeFileSync(`${process.env.ICON_OUT || '/tmp/nf/icon'}/f_${k}.png`, Buffer.from(u.split(',')[1], 'base64'));
  console.log(errs); await b.close(); })();
