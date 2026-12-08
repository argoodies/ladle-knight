"""The chapter names (WARPZH in index.html) from a font, 铁蒺藜体 by default (MELO 2026-12-07): each character as [advance, svg path]
in em units, y up negative, baseline at 0. usage: zh_font.py [font]"""
import json, sys, os
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
F = TTFont(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts', 'TieJiLi.ttf')); gs, cm, hm = F.getGlyphSet(), F.getBestCmap(), F['hmtx']; u = F['head'].unitsPerEm
def em(t):
    out = []
    for ch in t:
        g = cm[ord(ch)]; pen = SVGPathPen(gs, ntos=lambda v: f'{v:.3f}'.rstrip('0').rstrip('.'))
        gs[g].draw(TransformPen(pen, (1 / u, 0, 0, -1 / u, 0, 0))); out.append([round(hm[g][0] / u, 3), pen.getCommands()])
    return out
W = {'hant': [em('迷亂的漩渦'), em('森林螢火')] + [em('章節' + n) for n in '三四五六'], 'hans': [em('迷乱的漩涡'), em('森林萤火')] + [em('章节' + n) for n in '三四五六']}      # chapters three to six: places kept, named only by number (MELO 2026-12-08)
p = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'index.html'); L = open(p, encoding='utf-8').read().split('\n')
i = next(k for k, l in enumerate(L) if l.startswith('const WARPZH = '))
L[i] = 'const WARPZH = ' + json.dumps(W, ensure_ascii=False, separators=(',', ':')) + ';'
open(p, 'w', encoding='utf-8').write('\n'.join(L))
