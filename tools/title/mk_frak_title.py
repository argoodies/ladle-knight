#!/usr/bin/env python3
"""The title in the chapter cards' style (MELO 2026-12-03): on top, a small ladle mark and 湯勺騎士 in Chiron Sung HK Black,
below it "Ladle Knight"; 汤勺骑士 for Simplified Chinese, 湯勺騎士 for Traditional and English in UnifrakturMaguntia with three drips under it. One SVG for every language.
usage: mk_frak_title.py [--apply]  (fonts: /tmp/nf/cjk/ChironSungHK-Black.ttf, /tmp/nf/cjk/Frak.ttf, the latter cut from FRAK in index.html)"""
import os, re, sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ZH, FR = TTFont('/tmp/nf/cjk/ChironSungHK-Black.ttf'), TTFont('/tmp/nf/cjk/Frak.ttf')
def run(font, text, size, x, base, track=0):
    """text set at size px, its baseline at base, starting at x; returns (svg path d, advance end x, bounds)"""
    gs, cm, hm = font.getGlyphSet(), font.getBestCmap(), font['hmtx']
    k = size / font['head'].unitsPerEm; d = []; bb = [1e9, 1e9, -1e9, -1e9]
    for ch in text:
        gn = cm[ord(ch)]; pen = SVGPathPen(gs); tp = TransformPen(pen, (k, 0, 0, -k, x, base)); gs[gn].draw(tp); d.append(pen.getCommands())
        bp = BoundsPen(gs); gs[gn].draw(bp)
        if bp.bounds:
            a, b, c, e = bp.bounds; bb = [min(bb[0], x + a * k), min(bb[1], base - e * k), max(bb[2], x + c * k), max(bb[3], base - b * k)]
        x += hm[gn][0] * k + track
    return ' '.join(d), x, bb
def width(font, text, size, track=0):
    hm, cm = font['hmtx'], font.getBestCmap(); k = size / font['head'].unitsPerEm
    return sum(hm[cm[ord(c)]][0] * k for c in text) + track * (len(text) - 1)
MARK = '--no-mark' not in sys.argv
def build(ZT):
    CX = 600
    # the English, big: the blackletter line
    EN, ES = 'Ladle Knight', 150
    ew = width(FR, EN, ES); en_d, _, eb = run(FR, EN, ES, CX - ew / 2, 330)
    # the emblem line over it: a small ladle mark, then the Chinese name. The mark (MELO 2026-12-03, 'B'): seen face on, a round bowl with a
    # thin crescent cut in it for its hollow, a straight handle down to the right; as plain as the chapter cards' cross and tree
    ZS, GAP, MS = 64, 20, 2.9      # Chinese size, gap after the mark, the mark's scale (a 24-unit box at 1)
    zw = width(ZH, ZT, ZS, 4); mw = 22.5 * MS if MARK else 0
    if not MARK: GAP = 0
    x0 = CX - (mw + GAP + zw) / 2; zy = 150
    zh_d, _, zb = run(ZH, ZT, ZS, x0 + mw + GAP, zy + ZS * 0.36, 4)
    mx, my = x0 + mw / 2 - 0.7 * MS, zy - 0.2 * MS
    mark = (f'<g transform="translate({mx:.1f},{my:.1f}) scale({MS})"><path fill-rule="evenodd" d="M-3,-11 a7.5,7.5 0 1 0 0.01,0 Z '
            f'M-6.2,-7.6 a5,5 0 0 1 6.4,-1.2 a6.2,6.2 0 0 0 -6.4,1.2 Z"/><path d="M2.2,-0.8 L10.4,9.6 a1.5,1.5 0 0 1 -2.3,1.8 L-0.2,1.2 Z"/></g>')
    # three drips under the blackletter, as on the cards
    dr = ''
    xs = []; x = CX - ew / 2
    for ch in EN:
        w = width(FR, ch, ES); _, _, b = run(FR, ch, ES, x, 330); xs.append(b); x += w
    for i, l in ((1, 20), (6, 14), (10, 26)):      # under the a, the K and the h, from their feet
        b = xs[i]; x = (b[0] + b[2]) / 2 + (6 if i == 6 else 0); y = 330 - 8
        dr += f'<path d="M{x - 6:.1f},{y:.1f} Q{x - 5:.1f},{y + 8 + l * 0.7:.1f} {x:.1f},{y + 8 + l:.1f} Q{x + 5:.1f},{y + 8 + l * 0.7:.1f} {x + 6:.1f},{y:.1f} Z"/>'
    L, T = min(eb[0], x0) - 12, min(zb[1], zy - 12 * MS) - 10; R, B = max(eb[2], x0 + mw + GAP + zw) + 12, max(eb[3], 330 + 40) + 6
    if not MARK: mark = ''      # --no-mark: the Chinese alone, centred
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{R - L:.0f}" height="{B - T:.0f}" viewBox="{L:.0f} {T:.0f} {R - L:.0f} {B - T:.0f}"><g fill="#fff">{mark}<path d="{zh_d}"/><path d="{en_d}"/>{dr}</g></svg>'
    return svg
SV = {'hans': build('汤勺骑士'), 'hant': build('湯勺騎士')}      # Simplified with Simplified Chinese; Traditional with Traditional and English (MELO 2026-12-03)
for k, v in SV.items(): open(os.path.join(ROOT, f'assets/logo/title-frak-{k}.svg'), 'w').write(v + '\n')
if '--apply' in sys.argv:
    p = os.path.join(ROOT, 'index.html'); h = open(p, encoding='utf-8').read()
    for l in ('hans', 'hant', 'en'):
        m = re.search(l + r': `(<svg[^`]*)`', h); h = h[:m.start(1)] + SV['hans' if l == 'hans' else 'hant'] + h[m.end(1):]
    open(p, 'w', encoding='utf-8').write(h)
print({k: len(v) for k, v in SV.items()})
