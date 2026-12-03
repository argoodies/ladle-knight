"""勺 with the swing through it (MELO 2026-12-03): the character's dot taken out, and in its place the app icon's cut, a crescent
from beyond its left side, through where the dot was, out past its right foot, thick near its head and sharp at both ends; a thin
gap cut round it where it crosses the strokes, so it reads as passing in front of them.
needs shapely (pip install --target /tmp/pyl shapely)"""
import sys, math
sys.path.insert(0, '/tmp/pyl')
from shapely.geometry import Polygon, LinearRing
from shapely.ops import unary_union
from fontTools.pens.basePen import BasePen
def _poly(gs, gn):
    class P(BasePen):
        def __init__(s): super().__init__(gs); s.c = []
        def _moveTo(s, p): s.c.append([p])
        def _lineTo(s, p): s.c[-1].append(p)
        def _qCurveToOne(s, a, b):
            p0 = s.c[-1][-1]
            for t in [j / 8 for j in range(1, 9)]: s.c[-1].append(tuple((1-t)**2*p0[q]+2*(1-t)*t*a[q]+t*t*b[q] for q in (0, 1)))
        def _curveToOne(s, a, b, c):
            p0 = s.c[-1][-1]
            for t in [j / 10 for j in range(1, 11)]: s.c[-1].append(tuple((1-t)**3*p0[q]+3*(1-t)**2*t*a[q]+3*(1-t)*t*t*b[q]+t**3*c[q] for q in (0, 1)))
        def _closePath(s): pass
    p = P(); gs[gn].draw(p); pos, neg = [], []
    for c in p.c:
        if len(c) < 3: continue
        (neg if LinearRing(c).is_ccw else pos).append(Polygon(c).buffer(0))      # TrueType: outer contours clockwise
    return unary_union(pos).difference(unary_union(neg)) if neg else unary_union(pos)
def crescent(A, B, C, th, n=90):
    (ax, ay), (bx, by), (qx, qy) = A, B, C
    d = 2 * (ax * (by - qy) + bx * (qy - ay) + qx * (ay - by))
    cx = ((ax*ax + ay*ay) * (by - qy) + (bx*bx + by*by) * (qy - ay) + (qx*qx + qy*qy) * (ay - by)) / d
    cy = ((ax*ax + ay*ay) * (qx - bx) + (bx*bx + by*by) * (ax - qx) + (qx*qx + qy*qy) * (bx - ax)) / d
    R = math.hypot(ax - cx, ay - cy); aA, aB, aC = (math.atan2(y - cy, x - cx) for x, y in (A, B, C))
    tw = lambda v: v % (2 * math.pi)
    span = tw(aC - aA) if tw(aB - aA) < tw(aC - aA) else -tw(aA - aC)
    o, i = [], []
    for k in range(n + 1):
        u = k / n; a = aA + span * u; w = th * math.sin(math.pi * u ** 1.6) ** 0.8
        o.append((cx + math.cos(a) * (R + w / 2), cy + math.sin(a) * (R + w / 2))); i.append((cx + math.cos(a) * (R - w / 2), cy + math.sin(a) * (R - w / 2)))
    return Polygon(o + i[::-1]).buffer(0)
def shao(font, ch='勺', gap=16, th=120, split=False):
    """the glyph (font units, y up) with the swing through it: a round arc in through its left stroke, through where the dot was,
    ending inside before the right stroke"""
    gs, cm = font.getGlyphSet(), font.getBestCmap(); g = _poly(gs, cm[ord(ch)])
    parts = sorted(getattr(g, 'geoms', [g]), key=lambda p: p.area)
    dot, rest = parts[0], unary_union(parts[1:])
    (x0, y0, x1, y1) = dot.bounds; mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    cr = crescent((-40, my + 90), (mx, my + 10), (700, my - 170), th)      # 'f', cut short (MELO 2026-12-03): in through the left stroke, ending inside, clear of the right stroke
    if split: return (rest.difference(cr.buffer(gap, join_style=2)) if gap else rest), cr, ((-40, my + 90), (700, my - 170))      # the letter, the cut, and the cut's tail and head
    return rest.difference(cr.buffer(gap, join_style=2)).union(cr) if gap else rest.union(cr)
def d_of(g, f):
    out = []
    for pg in getattr(g, 'geoms', [g]):
        for ring in [pg.exterior, *pg.interiors]:
            out.append('M' + ' L'.join('%.1f,%.1f' % f(u, v) for u, v in list(ring.coords)[:-1]) + 'Z')
    return ' '.join(out)
def nodot(font, ch='勺'):
    """the glyph without its dot, and the dot's centre (font units, y up)"""
    gs, cm = font.getGlyphSet(), font.getBestCmap(); g = _poly(gs, cm[ord(ch)])
    parts = sorted(getattr(g, 'geoms', [g]), key=lambda p: p.area)
    x0, y0, x1, y1 = parts[0].bounds
    return unary_union(parts[1:]), ((x0 + x1) / 2, (y0 + y1) / 2)
