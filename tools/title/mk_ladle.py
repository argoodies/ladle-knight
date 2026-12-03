#!/usr/bin/env python3
"""The title 汤勺骑士 / 湯勺騎士 / The Ladle Knight (MELO 2026-12-03), in the hand of MELO's lettering (assets/logo/title-*-clean.svg):
even strokes, 45-degree cut corners and ends, small stencil gaps. The English a, e, n, l are MELO's own shapes (from 'Ramen Puzzle'),
d, i, t are the 'Oddities' ones; the rest is drawn here. Writes assets/logo/ladle-<lang>.svg; with --apply, inlines them as LOGO."""
import re, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
src = open(os.path.join(ROOT, 'tools/mktitle.py')).read()
_R = ROOT
exec(src[:src.index("S = 21")])      # stroke(), box(), W, GLYPHS (its 小)
ROOT = _R
def path(polys): return ' '.join('M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in p) + ' Z' for p in polys)
def shift(polys, dx, dy=0): return [[(x + dx, y + dy) for x, y in p] for p in polys]
# ---- Chinese, each in a 230 × 231 box
SHUI = lambda: [stroke([(14, 10), (44, 40)]), stroke([(4, 76), (34, 106)]), stroke([(4, 222), (46, 150)])]      # 氵: two dots and the rising tick
G = {
 '汤': lambda: SHUI() + [stroke([(84, 24), (212, 24), (148, 78)], W, (1, 0)), stroke([(80, 98), (222, 98), (222, 206), (196, 231)], W, (1, 1)),
                        stroke([(150, 120), (92, 210)]), stroke([(196, 120), (130, 226)])],
 '湯': lambda: SHUI() + box(104, 2, 202, 68, 10) + [stroke([(112, 35), (194, 35)], W, (0, 0)), stroke([(74, 88), (230, 88)]),
                        stroke([(98, 126), (222, 126), (222, 208), (196, 231)], W, (1, 1)), stroke([(122, 140), (82, 204)]),
                        stroke([(160, 140), (116, 218)]), stroke([(198, 140), (150, 224)])],
 '勺': lambda: [stroke([(82, 0), (22, 96)]), stroke([(62, 52), (212, 52), (212, 204), (184, 231)], W, (1, 1)), stroke([(92, 104), (138, 150)])],
 '骑': lambda: [stroke([(8, 14), (78, 14), (72, 92)], W, (1, 0)), stroke([(26, 40), (24, 112), (92, 112), (92, 204), (70, 226)], W, (0, 1)),
                stroke([(2, 182), (70, 164)]),
                stroke([(110, 40), (230, 40)]), stroke([(170, 0), (170, 40), (124, 86)], W, (1, 1)), stroke([(180, 56), (226, 92)]),
                stroke([(106, 112), (230, 112)]), stroke([(206, 128), (206, 206), (182, 231)], W, (0, 1))] + box(122, 140, 180, 196, 8),
 '騎': lambda: [stroke([(16, 6), (16, 140)], W, (1, 0)), stroke([(30, 6), (88, 6)], W, (0, 1)), stroke([(30, 46), (80, 46)], W, (0, 0)),
                stroke([(30, 86), (80, 86)], W, (0, 0)), stroke([(16, 126), (94, 126), (94, 206), (72, 228)], W, (0, 1)),
                stroke([(14, 168), (6, 212)]), stroke([(40, 168), (36, 206)]), stroke([(64, 168), (66, 204)]),
                stroke([(110, 40), (230, 40)]), stroke([(170, 0), (170, 40), (124, 86)], W, (1, 1)), stroke([(180, 56), (226, 92)]),
                stroke([(106, 112), (230, 112)]), stroke([(206, 128), (206, 206), (182, 231)], W, (0, 1))] + box(122, 140, 180, 196, 8),
 '小': lambda: GLYPHS['小'](),
 '士': lambda: [stroke([(0, 84), (230, 84)]), stroke([(115, 0), (115, 64)], W, (1, 0)), stroke([(115, 104), (115, 202)], W, (0, 0)), stroke([(30, 222), (200, 222)])],
}
LITTLE = '--little' in sys.argv      # 汤勺小骑士 / The Little Ladle Knight, to compare (MELO 2026-12-03)
def chinese(l):
    mine = []; t = ('汤勺骑士' if l == 'hans' else '湯勺騎士'); t = t[:2] + '小' + t[2:] if LITTLE else t
    for k, ch in enumerate(t): mine += shift(G[ch](), 162 + k * 262, 310)
    return mine, [], (150, 288, 162 + (len(t) - 1) * 262 + 230 + 12 - 150, 266)
# ---- English: picture coordinates from (146, 290); cap height 16..206, x-height 72, descender to 262
OX, OY = 146, 290
P = lambda polys, x0: [[(x + x0 + OX, y + OY) for x, y in p] for p in polys]
s = open(os.path.join(ROOT, 'assets/logo/title-en-puzzle-clean.svg')).read(); d = re.search(r' d="([^"]+)"', s).group(1)
SUBS = [[tuple(map(float, q)) for q in re.findall(r'(-?[\d.]+),(-?[\d.]+)', u)] for u in re.findall(r'M[^MZ]*Z', d)]
def pick(a, b): return [p for p in SUBS if min(q[0] for q in p) >= a and max(q[0] for q in p) <= b]
MEL = {'a': (pick(323, 441), 323), 'n': (pick(787, 891), 787), 'l': (pick(1521, 1543), 1521), 'e': (pick(1570, 1690), 1570)}
L = {
 'T': (150, [[(0, 16), (150, 16), (130, 38), (0, 38)], [(64, 48), (86, 48), (86, 206), (64, 206)]]),
 'h': (117, [[(0, 28), (22, 8), (22, 206), (0, 206)], [(30, 72), (95, 72), (117, 94), (117, 206), (95, 206), (95, 99), (89, 93), (30, 93)]]),
 'L': (124, [[(0, 16), (22, 16), (22, 184), (0, 206)], [(30, 184), (124, 184), (104, 206), (8, 206)]]),
 'd': (117, [[(117, 8), (117, 206), (95, 206), (95, 28)], [(22, 72), (87, 72), (87, 93), (28, 93), (22, 99), (22, 178), (28, 184), (87, 184), (87, 206), (22, 206), (0, 184), (0, 94)]]),
 'K': (132, [[(0, 16), (22, 16), (22, 206), (0, 206)], [(32, 100), (112, 16), (138, 16), (52, 106), (32, 106)], [(32, 120), (52, 120), (134, 206), (108, 206)]]),
 'i': (22, [[(0, 77), (7, 77), (14, 71), (22, 72), (22, 206), (0, 206)], [(8, 32), (22, 32), (14, 52), (0, 52)]]),
 'g': (117, [[(22, 72), (87, 72), (87, 93), (28, 93), (22, 99), (22, 178), (28, 184), (87, 184), (87, 206), (22, 206), (0, 184), (0, 94)],
             [(95, 72), (117, 72), (117, 240), (95, 262), (6, 262), (24, 240), (89, 240), (95, 234)]]),
 't': (84, [[(30, 40), (52, 24), (52, 184), (82, 184), (82, 206), (48, 206), (30, 188)], [(20, 72), (30, 72), (30, 93), (0, 93)], [(52, 72), (84, 72), (66, 93), (52, 93)]]),
}
def english():
    out, x = [], 0
    for ch in ('The Little Ladle Knight' if LITTLE else 'The Ladle Knight'):
        if ch == ' ': x += 56; continue
        if ch in MEL:
            ps, x0 = MEL[ch]; w = max(q[0] for p in ps for q in p) - x0
            out += [[(qx - x0 + x + OX, qy) for qx, qy in p] for p in ps]
        else:
            w, ps = L[ch]; out += P(ps, x)
        x += w + 28
    return out, (OX - 8, OY, x - 28 + 16, 290)
res = {}
for l in ('hans', 'hant', 'en'):
    if l == 'en':
        ps, (vx, vy, vw, vh) = english(); body = f'<path fill="#fff" d="{path(ps)}"/>'
    else:
        ps, _, (vx, vy, vw, vh) = chinese(l); body = f'<path fill="#fff" d="{path(ps)}"/>'
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="{vw:.0f}" height="{vh}" viewBox="{vx} {vy} {vw:.0f} {vh}">{body}</svg>'
    open(os.path.join(ROOT, f'assets/logo/ladle-{l}.svg'), 'w').write(svg + '\n'); res[l] = svg
if '--apply' in sys.argv:
    p = os.path.join(ROOT, 'index.html'); h = open(p, encoding='utf-8').read()
    for l, svg in res.items():
        m = re.search(l + r': `(<svg[^`]*)`', h); h = h[:m.start(1)] + svg + h[m.end(1):]
    open(p, 'w', encoding='utf-8').write(h)
print({l: len(v) for l, v in res.items()})
