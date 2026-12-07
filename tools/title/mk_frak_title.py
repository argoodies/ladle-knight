#!/usr/bin/env python3
"""The title in the chapter cards' style (MELO 2026-12-03): on top, a small ladle mark and 湯勺騎士 in Chiron Sung HK Black,
below it "Ladle Knight"; 汤勺骑士 for Simplified Chinese, 湯勺騎士 for Traditional and English in UnifrakturMaguntia with three drips under it. One SVG for every language.
usage: mk_frak_title.py [--apply]  (fonts: tools/title/fonts/TieJiLi.ttf and Frak.ttf, the latter cut from FRAK in index.html; --chiron wants /tmp/nf/cjk/ChironSungHK-Black.ttf)"""
import os, re, sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.boundsPen import BoundsPen
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts')
ZH, FR = TTFont(os.path.join(_FD, 'TieJiLi.ttf') if '--chiron' not in sys.argv else '/tmp/nf/cjk/ChironSungHK-Black.ttf'), TTFont(os.path.join(_FD, 'Frak.ttf'))      # the Chinese in 铁蒺藜体 (OFL, MELO 2026-12-07); --chiron: the old Chiron Sung HK
SW = {}
GOLD = '#ffe2a0'  # the chapter cards' moon gold, so the title glows like them (MELO 2026-12-07 'B')


def run(font, text, size, x, base, track=0):
    """text set at size px, its baseline at base, starting at x; returns (svg path d, advance end x, bounds)"""
    gs, cm, hm = font.getGlyphSet(), font.getBestCmap(), font['hmtx']
    k = size / font['head'].unitsPerEm; d = []; bb = [1e9, 1e9, -1e9, -1e9]
    for ch in text:
        gn = cm[ord(ch)]
        if ch in '勺' and font is ZH and TRAIL:
            import swing_shao; X = x; g, (dx, dy) = swing_shao.nodot(font, ch)
            d.append(swing_shao.d_of(g, lambda u, v: (X + u * k, base - v * k))); SW['dot'] = (X + dx * k, base - dy * k)
        elif ch in '勺' and font is ZH and SWING:
            import swing_shao; X = x; f = lambda u, v: (X + u * k, base - v * k)
            g, cr, (t0, h0) = swing_shao.shao(font, ch, split=True); d.append(swing_shao.d_of(g, f))
            SW['d'], SW['a'], SW['b'] = swing_shao.d_of(cr, f), f(*t0), f(*h0)      # the cut drawn on its own, in the icon's colours
        else:
            pen = SVGPathPen(gs); tp = TransformPen(pen, (k, 0, 0, -k, x, base)); gs[gn].draw(tp); d.append(pen.getCommands())
        bp = BoundsPen(gs); gs[gn].draw(bp)
        if bp.bounds:
            a, b, c, e = bp.bounds; bb = [min(bb[0], x + a * k), min(bb[1], base - e * k), max(bb[2], x + c * k), max(bb[3], base - b * k)]
        x += hm[gn][0] * k + track
    return ' '.join(d), x, bb
def width(font, text, size, track=0):
    hm, cm = font['hmtx'], font.getBestCmap(); k = size / font['head'].unitsPerEm
    return sum(hm[cm[ord(c)]][0] * k for c in text) + track * (len(text) - 1)
MARK = '--no-mark' not in sys.argv      # back as the swing, tipped, a small icon left of the Chinese (MELO 2026-12-07)      # the small mark before the Chinese: off now the swing runs through 勺 itself (MELO 2026-12-03); --mark brings it back
SWING = '--swing' in sys.argv      # 勺 with a short swing through it in place of its dot (tools/title/swing_shao.py), superseded by:
TRAIL = '--trail' in sys.argv      # one long swing across the whole title, through the place of 勺's dot (tools/title/title_trail.py), dropped too
MID = '--mid' in sys.argv      # the plain white cut set in a gap one character wide between 汤勺 and 骑士 (MELO 2026-12-03)
LADLE = '--ladle' in sys.argv
ANG = '--angular' in sys.argv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
def build(ZT):
    CX = 600
    # the English, big: the blackletter line
    EN, ES = 'Ladle Knight', (150 if '--chiron' in sys.argv else float(os.environ.get('ES', 150)))      # the chapter cards' ratio (MELO 2026-12-07): the blackletter big, under the Chinese      # 'E' (MELO 2026-12-07): the blackletter smaller, over the Chinese
    ew = width(FR, EN, ES); en_d, _, eb = run(FR, EN, ES, CX - ew / 2, 330)
    # the emblem line over it: a small ladle mark, then the Chinese name (in 铁蒺藜体 from 2026-12-07). The mark (MELO 2026-12-03, 'E'): the ladle side on, a half-round
    # bowl, its long handle up to the right ending in a little hook; as plain as the chapter cards' cross and tree
    ZS, GAP, MS = (64 if '--chiron' in sys.argv else float(os.environ.get('ZS', 78))), 20, 2.9      # Chinese size, gap after the mark, the mark's scale (a 24-unit box at 1)
    # 铁蒺藜体 as on the chapter cards (MELO 2026-12-07, 'S2'): the Chinese a little under half the blackletter's size, a tenth of its size apart
    ZT_ = 4 if '--chiron' in sys.argv else ZS * 0.12
    zw = width(ZH, ZT, ZS, ZT_); mw = (22.5 * MS if LADLE else ZS * float(os.environ.get('MW', 1.0))) if MARK else 0
    if not MARK: GAP = 0
    x0 = CX - (mw + GAP + zw) / 2; zy = 150 if '--chiron' in sys.argv else float(os.environ.get('ZY', 150))      # the mark and the Chinese centred together (MELO 2026-12-03)
    zh_d, _, zb = run(ZH, ZT, ZS, x0 + mw + GAP, zy + ZS * 0.36, ZT_)
    if MID:      # 汤勺, a gap one character wide holding the cut, 骑士: the whole line centred
        zw = width(ZH, ZT, ZS, 4) + ZS + 4; x0 = CX - zw / 2
        d1, xe, b1 = run(ZH, ZT[:2], ZS, x0, zy + ZS * 0.36, 4); d2, _, b2 = run(ZH, ZT[2:], ZS, xe + ZS + 4, zy + ZS * 0.36, 4)
        zh_d, zb = d1 + ' ' + d2, [min(b1[0], b2[0]), min(b1[1], b2[1]), max(b1[2], b2[2]), max(b1[3], b2[3])]
        mw, GAP = ZS * 0.8, 0; x0 = xe + (ZS - mw) / 2      # the mark's box, centred in the gap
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
        pts = o_ + i_[::-1]
        if MARK and not MID:      # a small icon left of the Chinese, like the chapter cards' cross and tree: turned as on the app icon: in from the left, curving down to its tip at the right (MELO 2026-12-07)
            ra = math.radians(float(os.environ.get('MR', 0))); pts = [(x * math.cos(ra) - y * math.sin(ra), x * math.sin(ra) + y * math.cos(ra)) for x, y in pts]
        X0, X1 = min(x for x, _ in pts), max(x for x, _ in pts); Y0, Y1 = min(y for _, y in pts), max(y for _, y in pts)
        f = mw / (X1 - X0); oy = zy - (Y1 - Y0) * f / 2 + ZS * 0.02
        if MID or MARK: oy = (zb[1] + zb[3]) / 2 - (Y1 - Y0) * f / 2      # level with the middle of the characters
        mark = '<path d="M' + ' L'.join(f'{x0 + (x - X0) * f:.1f},{oy + (y - Y0) * f:.1f}' for x, y in pts) + 'Z"/>'
    # three drips under the blackletter, as on the cards
    dr = ''
    xs = []; x = CX - ew / 2
    for ch in EN:
        w = width(FR, ch, ES); _, _, b = run(FR, ch, ES, x, 330); xs.append(b); x += w
    for i, l in ((1, 20), (6, 14), (10, 26)):      # under the a, the K and the h, from their feet
        k = ES / 150; l *= k; b = xs[i]; x = (b[0] + b[2]) / 2 + (6 if i == 6 else 0) * k; y = 330 - 8 * k      # drips scaled with the blackletter
        dr += f'<path d="M{x - 6 * k:.1f},{y:.1f} Q{x - 5 * k:.1f},{y + 8 * k + l * 0.7:.1f} {x:.1f},{y + 8 * k + l:.1f} Q{x + 5 * k:.1f},{y + 8 * k + l * 0.7:.1f} {x + 6 * k:.1f},{y:.1f} Z"/>'
    L, T = min(eb[0], x0, zb[0]) - 12, min(zb[1], zy - 12 * MS) - 10; R, B = max(eb[2], x0 + mw + GAP + zw) + 12, max(eb[3], 330 + 40) + 6
    hw = max(CX - L, R - CX); L, R = CX - hw, CX + hw      # the box even about the centre line, so the game centres the line on the page
    if not MARK and not MID: mark = ''
    if ZUL:      # the short cut, at the icon's curve, swept under the Chinese line and into it (MELO 2026-12-03, the title screen's 'C')
        pts = cut_pts(); X0, X1 = min(x for x, _ in pts), max(x for x, _ in pts); Y0 = min(y for _, y in pts)
        tw = zb[2] - zb[0]; UW, UC = float(os.environ.get('ZU_W', 0.44 if '--chiron' in sys.argv else 0.36)), float(os.environ.get('ZU_C', 0.62 if '--chiron' in sys.argv else 0.7)); fx = tw * UW / (X1 - X0)
        uy = zb[3] - (zb[3] - zb[1]) * float(os.environ.get('ZU_IN', 0.1 if '--chiron' in sys.argv else -0.05))      # 铁蒺藜体: shorter and further right, under 骑士 only, clear of the K (MELO 2026-12-07, 'B')
        ul = [(zb[0] + tw * UC - tw * UW / 2 + (x - X0) * fx, uy + (y - Y0) * fx) for x, y in pts]
        mark = '<path d="M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in ul) + 'Z"/>'
        R = max(R, max(x for x, _ in ul) + 12); hw = max(CX - L, R - CX); L, R = CX - hw, CX + hw
        B = max(B, zb[3] + 8, max(y for _, y in ul) + 8); T = min(T, eb[1] - 10)      # the Chinese may sit under the blackletter ('E')      # --no-mark: the Chinese alone, centred
    cut = ''; mask = ''
    if SW.get('dot'):      # the long trail
        import title_trail
        pts, t0, h0, sp, ud, sc = title_trail.trail(SW['dot'], float(os.environ.get('TR_EY', 340)), ud=float(os.environ.get('TR_UD', 0.35)), th=float(os.environ.get('TR_TH', 0.03)))      # 'A' (MELO 2026-12-03)
        P = 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts) + 'Z'
        grad = lambda gid, stops: (f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{t0[0]:.1f}" y1="{t0[1]:.1f}" x2="{h0[0]:.1f}" y2="{h0[1]:.1f}">' + ''.join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops) + '</linearGradient>')
        defs = (grad('swg', [(0, '#ffb060', 0), (ud * 0.6, '#ffc070', 0.45), (ud, '#ffd49a', 0.95), (0.85, '#ffe8b8', 1), (1, GOLD, 1)])      # bright by the time it reaches the dot
                + grad('swm', [(0, '#fff', 1), (ud * 0.6, '#fff', 1), (ud, '#000', 1), (1, '#000', 1)])
                + f'<mask id="cutm" maskUnits="userSpaceOnUse" x="-2000" y="-2000" width="5000" height="5000"><rect x="-2000" y="-2000" width="5000" height="5000" fill="#fff"/>'
                  f'<path d="{P}" fill="url(#swm)" stroke="url(#swm)" stroke-width="4" stroke-linejoin="round"/></mask>')
        cut = f'<defs>{defs}</defs><path fill="url(#swg)" d="{P}"/>' + ''.join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{c}"/>' for x, y, r, c in sp)
        mask = ' mask="url(#cutm)"'
        SW.clear()
        xs_ = [x for x, _ in pts[len(pts) // 3:]] + [x + r for x, _, r, _ in sp]; ys_ = [y for _, y in pts] + [y - r for _, y, r, _ in sp] + [y + r for _, y, r, _ in sp]
        n_ = len(pts) // 2; vis = pts[int(n_ * ud * 0.6):n_] + pts[n_:len(pts) - int(n_ * ud * 0.6)]      # the part bright enough to see
        R = max(R, max(xs_) + 6); B = max(B, max(ys_) + 6); T = min(T, min(y for _, y in vis) - 4)      # room for the trail's head and its sparks (its faint tail may run off the left)
        hw = max(CX - L, R - CX); L, R = CX - hw, CX + hw
    if SW.get('d'):      # the cut through 勺 in the icon's light (MELO 2026-12-03): warm orange at its tail, white-hot at its head
        (ax, ay), (bx, by) = SW['a'], SW['b']
        cut = (f'<defs><linearGradient id="swg" gradientUnits="userSpaceOnUse" x1="{ax:.1f}" y1="{ay:.1f}" x2="{bx:.1f}" y2="{by:.1f}">'
               '<stop offset="0" stop-color="#ffb060" stop-opacity="0.7"/><stop offset="0.55" stop-color="#ffc882"/><stop offset="0.9" stop-color="#ffe8b8"/>'
               f'<stop offset="1" stop-color="{GOLD}"/></linearGradient></defs><path fill="url(#swg)" d="{SW["d"]}"/>')
        SW.clear()
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{R - L:.0f}" height="{B - T:.0f}" viewBox="{L:.0f} {T:.0f} {R - L:.0f} {B - T:.0f}"><g fill="{GOLD}"{mask}>{mark}<path d="{zh_d}"/><path d="{en_d}"/>{dr}</g>{cut}</svg>'
    return svg
def cut_pts():
    """the icon's cut, as in build(): a crescent along the circle through its three points, in its own unit box"""
    import math
    (ax, ay), (bx, by), (qx, qy) = (0.1, 0.55), (0.5, 0.56), (0.94, 0.84)
    d = 2 * (ax * (by - qy) + bx * (qy - ay) + qx * (ay - by))
    cx = ((ax*ax + ay*ay) * (by - qy) + (bx*bx + by*by) * (qy - ay) + (qx*qx + qy*qy) * (ay - by)) / d
    cy = ((ax*ax + ay*ay) * (qx - bx) + (bx*bx + by*by) * (ax - qx) + (qx*qx + qy*qy) * (bx - ax)) / d
    R0 = math.hypot(ax - cx, ay - cy); aA, aC = math.atan2(ay - cy, ax - cx), math.atan2(qy - cy, qx - cx)
    span = (aC - aA) % (2 * math.pi); n = 80; o_, i_ = [], []
    if span > math.pi: span -= 2 * math.pi
    for k in range(n + 1):
        u = k / n; a = aA + span * u; w = 0.12 * math.sin(math.pi * u ** 1.6) ** 0.8
        o_.append((cx + math.cos(a) * (R0 + w / 2), cy + math.sin(a) * (R0 + w / 2))); i_.append((cx + math.cos(a) * (R0 - w / 2), cy + math.sin(a) * (R0 - w / 2)))
    return o_ + i_[::-1]
def build_ul(lang):
    """one language alone, the cut swept under it like an underline (MELO 2026-12-03)"""
    CX = 600
    if lang == 'en':
        EN, ES = 'Ladle Knight', 150; ew = width(FR, EN, ES); d, _, b = run(FR, EN, ES, CX - ew / 2, 330); dr = ''
        xs = []; x = CX - ew / 2
        for ch in EN:
            w = width(FR, ch, ES); _, _, bb = run(FR, ch, ES, x, 330); xs.append(bb); x += w
        for i, l in ((1, 20), (6, 14), (10, 26)):
            bb = xs[i]; x = (bb[0] + bb[2]) / 2 + (6 if i == 6 else 0); y = 330 - 8
            dr += f'<path d="M{x - 6:.1f},{y:.1f} Q{x - 5:.1f},{y + 8 + l * 0.7:.1f} {x:.1f},{y + 8 + l:.1f} Q{x + 5:.1f},{y + 8 + l * 0.7:.1f} {x + 6:.1f},{y:.1f} Z"/>'
        b = [b[0], b[1], b[2], max(b[3], 330 + 40)]; uy = b[3] + 4
    else:
        ZT, ZS = {'hans': '汤勺骑士', 'hant': '湯勺騎士'}[lang], 150
        zw = width(ZH, ZT, ZS, 8); d, _, b = run(ZH, ZT, ZS, CX - zw / 2, 300, 8); uy = b[3] + 18; dr = ''
    if RAMEN:      # the old 拉面怪奇物语 lettering instead (assets/logo/ladle-<lang>.svg, tools/title/mk_ladle.py; MELO 2026-12-03)
        d = re.search(r' d="([^"]*)"', open(os.path.join(ROOT, f'assets/logo/ladle-{lang}.svg')).read()).group(1); dr = ''
        xy = [tuple(map(float, m)) for m in re.findall(r'(-?[\d.]+),(-?[\d.]+)', d)]
        b = [min(x for x, _ in xy), min(y for _, y in xy), max(x for x, _ in xy), max(y for _, y in xy)]
        CX = (b[0] + b[2]) / 2; uy = b[3] - (b[3] - b[1]) * float(os.environ.get('UL_IN', 0.2))      # tucked up into the letters' feet (MELO 2026-12-03)
    pts = cut_pts(); X0, X1 = min(x for x, _ in pts), max(x for x, _ in pts); Y0 = min(y for _, y in pts)
    tw = b[2] - b[0]; UW, UC = float(os.environ.get('UL_W', 0.5)), float(os.environ.get('UL_C', 0.62))      # 'C' (MELO 2026-12-03)      # its length as a share of the words', and where its middle sits along them
    fx = tw * UW / (X1 - X0); fy = fx * float(os.environ.get('UL_FLAT', 1))
    ul = [(b[0] + tw * UC - tw * UW / 2 + (x - X0) * fx, uy + (y - Y0) * fy) for x, y in pts]
    L, T, R, B = min(b[0], min(x for x, _ in ul)) - 12, b[1] - 12, max(b[2], max(x for x, _ in ul)) + 12, max(y for _, y in ul) + 12
    hw = max(CX - L, R - CX); L, R = CX - hw, CX + hw
    P = 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in ul) + 'Z'
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{R - L:.0f}" height="{B - T:.0f}" viewBox="{L:.0f} {T:.0f} {R - L:.0f} {B - T:.0f}"><g fill="{GOLD}"><path d="{d}"/>{dr}<path d="{P}"/></g></svg>'
UL = '--ul' in sys.argv      # one language each, the cut under it; superseded by ZUL
ZUL = '--zul' in sys.argv      # off since the swing became the icon (MELO 2026-12-07)      # the two-line title with the short cut under the Chinese (MELO 2026-12-03)
RAMEN = '--frak' not in sys.argv      # --frak: the blackletter English and the HK Chinese
SV = {k: build_ul(k) for k in ('hans', 'hant', 'en')} if UL else {'hans': build('汤勺骑士'), 'hant': build('湯勺騎士')}      # was: {'hans': build('汤勺骑士'), 'hant': build('湯勺騎士')}      # Simplified with Simplified Chinese; Traditional with Traditional and English (MELO 2026-12-03)
for k, v in SV.items(): open(os.environ.get('TR_OUT', os.path.join(ROOT, f'assets/logo/title-frak-{k}' + ('-angular' if ANG else '') + '.svg')).replace('{k}', k), 'w').write(v + '\n')
if '--apply' in sys.argv:
    p = os.path.join(ROOT, 'index.html'); h = open(p, encoding='utf-8').read()
    for l in ('hans', 'hant', 'en'):
        m = re.search(l + r': `(<svg[^`]*)`', h); h = h[:m.start(1)] + SV[l if l in SV else 'hant'] + h[m.end(1):]
    open(p, 'w', encoding='utf-8').write(h)
print({k: len(v) for k, v in SV.items()})
