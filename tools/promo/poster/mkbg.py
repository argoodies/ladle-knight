#!/usr/bin/env python3
"""Re-render the poster / key-visual background (crop_tall3_hd.png, 4700x5150) from the current game:
the jungle fire-pillar shot staged exactly as tools/mkshots3.py's first store screenshot, rendered big
without the HUD, then cropped to the same framing as before.
usage: python3 tools/promo/poster/mkbg.py [out.png]   (default: tools/promo/poster/crop_tall3_hd.png)"""
import os, sys, subprocess
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'crop_tall3_hd.png')
src = open(os.path.join(ROOT, 'tools', 'mkshots3.py'), encoding='utf-8').read()
ns = {'__file__': os.path.join(ROOT, 'tools', 'mkshots3.py')}
exec(src[:src.index('\nlangs = ')], ns)      # COMMON, SCENES_ALL (store order: 1 = the jungle pillar of fire), page()
p = ns['page'](1, 'hans')
s = open(p, encoding='utf-8').read(); i = s.rfind('</body>')
s = s[:i] + "<script>{ const st = document.createElement('style'); st.textContent = '#zoom,#lang,#snd,#enter,#leave,#bagcol,#bag{display:none!important}'; document.head.appendChild(st); drawHud = () => {}; setInterval(() => { save.equip.weapon = 'facet'; }, 20); }</script>" + s[i:]
open(p, 'w', encoding='utf-8').write(s)
W, H, D = int(os.environ.get('BGW', 1100)), int(os.environ.get('BGH', 1500)), int(os.environ.get('BGD', 5))
raw = '/tmp/bg_raw.png'
subprocess.run([ns['HS'], '--no-sandbox', '--disable-dev-shm-usage', '--disable-gpu', '--hide-scrollbars', f'--window-size={W},{H}', f'--force-device-scale-factor={D}', '--virtual-time-budget=7000', f'--screenshot={raw}', f'file://{p}?lang=hans'], capture_output=True, timeout=600)
im = Image.open(raw).convert('RGB'); print('raw', im.size)
CX, CY, S = [float(x) for x in os.environ.get('BGCROP', '0.13091,0.02667,0.990').split(',')]      # crop: left, top (fractions of the raw image) and scale, found once by matching the old image
cw, ch = 4700 / S, 5150 / S
box = (int(CX * im.size[0]), int(CY * im.size[1]), int(CX * im.size[0] + cw), int(CY * im.size[1] + ch))
im.crop(box).resize((4700, 5150), Image.LANCZOS).save(OUT); print('wrote', OUT, box)
