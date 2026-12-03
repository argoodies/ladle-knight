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
MARK = '--no-mark' not in sys.argv      # the mark: the swing from the app icon (MELO 2026-12-03); --ladle for the old 'E' ladle
LADLE = '--ladle' in sys.argv
ANG = '--angular' in sys.argv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
def build(ZT):
    CX = 600
    # the English, big: the blackletter line
    EN, ES = 'Ladle Knight', 150
    ew = width(FR, EN, ES); en_d, _, eb = run(FR, EN, ES, CX - ew / 2, 330)
    # the emblem line over it: a small ladle mark, then the Chinese name. The mark (MELO 2026-12-03, 'E'): the ladle side on, a half-round
    # bowl, its long handle up to the right ending in a little hook; as plain as the chapter cards' cross and tree
    ZS, GAP, MS = 64, 20, 2.9      # Chinese size, gap after the mark, the mark's scale (a 24-unit box at 1)
    zw = width(ZH, ZT, ZS, 4); mw = (22.5 * MS if LADLE else ZS * 1.2) if MARK else 0
    if not MARK: GAP = 0
    x0 = CX - zw / 2 - GAP - mw; zy = 150      # the Chinese itself centred, the mark just before it (MELO 2026-12-03)
    zh_d, _, zb = run(ZH, ZT, ZS, x0 + mw + GAP, zy + ZS * 0.36, 4)
    if ANG:      # --angular: the Chinese in the old 拉面怪奇物语 lettering instead (tools/title/zh_angular.py)
        import zh_angular
        f = ZS / 262; xa = x0 + mw + GAP; ps = []
        for k, polys in enumerate(zh_angular.glyphs(ZT, 22)):
            ps += [[(xa + (x + 16 + k * 262) * f, zy + (y - 115) * f) for x, y in p] for p in polys]
        zh_d = ' '.join('M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in p) + 'Z' for p in ps)
        zb = [min(x for p in ps for x, _ in p), min(y for p in ps for _, y in p), max(x for p in ps for x, _ in p), max(y for p in ps for _, y in p)]
    mx, my = x0 + mw / 2 - 0.7 * MS, zy - 0.2 * MS
    mark = (f'<g transform="translate({mx:.1f},{my:.1f}) scale({MS})"><path d="M-10,2 A7,7 0 0 0 4,2 Z"/>'
            f'<path d="M1.6,2 L7.6,-10 Q8.6,-12.2 10.8,-11.2 L11.4,-10.9 L10.7,-9.5 L10.1,-9.8 Q9.3,-10.2 8.9,-9.4 L3.8,2 Z"/></g>')
    if not LADLE:      # the icon's cut: the circle through its three points, a crescent thick in the middle, thinning to a point at both ends, sharpest at the tail
        import math
        (ax, ay), (bx, by), (qx, qy) = (0.1, 0.55), (0.5, 0.56), (0.94, 0.84)
        d = 2 * (ax * (by - qy) + bx * (qy - ay) + qx * (ay - by))
        cx = ((ax*ax + ay*ay) * (by - qy) + (bx*bx + by*by) * (qy - ay) + (qx*qx + qy*qy) * (ay - by)) / d
        cy = ((ax*ax + ay*ay) * (qx - bx) + (bx*bx + by*by) * (ax - qx) + (qx*qx + qy*qy) * (bx - ax)) / d
        R0 = math.hypot(ax - cx, ay - cy); aA, aC = math.atan2(ay - cy, ax - cx), math.atan2(qy - cy, qx - cx)
        span = (aC - aA) % (2 * math.pi); n = 60; o_, i_ = [], []
        if span > math.pi: span -= 2 * math.pi
        for k in range(n + 1):
            u = k / n; a = aA + span * u; w = 0.2 * math.sin(math.pi * u ** 1.6) ** 0.8      # thicker than the icon's, to hold up this small
            o_.append((cx + math.cos(a) * (R0 + w / 2), cy + math.sin(a) * (R0 + w / 2))); i_.append((cx + math.cos(a) * (R0 - w / 2), cy + math.sin(a) * (R0 - w / 2)))
        pts = o_ + i_[::-1]; X0, X1 = min(x for x, _ in pts), max(x for x, _ in pts); Y0, Y1 = min(y for _, y in pts), max(y for _, y in pts)
        f = mw / (X1 - X0); oy = zy - (Y1 - Y0) * f / 2 + ZS * 0.02
        mark = '<path d="M' + ' L'.join(f'{x0 + (x - X0) * f:.1f},{oy + (y - Y0) * f:.1f}' for x, y in pts) + 'Z"/>'
    # three drips under the blackletter, as on the cards
    dr = ''
    xs = []; x = CX - ew / 2
    for ch in EN:
        w = width(FR, ch, ES); _, _, b = run(FR, ch, ES, x, 330); xs.append(b); x += w
    for i, l in ((1, 20), (6, 14), (10, 26)):      # under the a, the K and the h, from their feet
        b = xs[i]; x = (b[0] + b[2]) / 2 + (6 if i == 6 else 0); y = 330 - 8
        dr += f'<path d="M{x - 6:.1f},{y:.1f} Q{x - 5:.1f},{y + 8 + l * 0.7:.1f} {x:.1f},{y + 8 + l:.1f} Q{x + 5:.1f},{y + 8 + l * 0.7:.1f} {x + 6:.1f},{y:.1f} Z"/>'
    L, T = min(eb[0], x0) - 12, min(zb[1], zy - 12 * MS) - 10; R, B = max(eb[2], x0 + mw + GAP + zw) + 12, max(eb[3], 330 + 40) + 6
    hw = max(CX - L, R - CX); L, R = CX - hw, CX + hw      # the box even about the centre line, so the game centres the Chinese, not the mark and the Chinese together
    if not MARK: mark = ''      # --no-mark: the Chinese alone, centred
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{R - L:.0f}" height="{B - T:.0f}" viewBox="{L:.0f} {T:.0f} {R - L:.0f} {B - T:.0f}"><g fill="#fff">{mark}<path d="{zh_d}"/><path d="{en_d}"/>{dr}</g></svg>'
    return svg
SV = {'hans': build('汤勺骑士'), 'hant': build('湯勺騎士')}      # Simplified with Simplified Chinese; Traditional with Traditional and English (MELO 2026-12-03)
for k, v in SV.items(): open(os.path.join(ROOT, f'assets/logo/title-frak-{k}' + ('-angular' if ANG else '') + '.svg'), 'w').write(v + '\n')
if '--apply' in sys.argv:
    p = os.path.join(ROOT, 'index.html'); h = open(p, encoding='utf-8').read()
    for l in ('hans', 'hant', 'en'):
        m = re.search(l + r': `(<svg[^`]*)`', h); h = h[:m.start(1)] + SV['hans' if l == 'hans' else 'hant'] + h[m.end(1):]
    open(p, 'w', encoding='utf-8').write(h)
print({k: len(v) for k, v in SV.items()})
