"""Original Gothic (textura-like) Chinese: mk_ladle's stroke skeletons written with a broad nib held at a fixed angle
(thick verticals, hairline-ish horizontals, slanted cut ends), plus textura feet and lozenge heads.
(MELO 2026-12-07) glyphs(text) -> list of polygon lists, one per character (230 x 231 box)."""
import os, sys, math
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_src = open(os.path.join(ROOT, 'tools/title/mk_ladle.py')).read()
_ns = {'__file__': os.path.join(ROOT, 'tools/title/mk_ladle.py'), 'sys': sys}
exec(_src[:_src.index("LITTLE =")], _ns)
REC = []
def _stroke(pts, w=None, cut=(1, 1)): REC.append(('s', list(pts))); return None
def _box(x0, y0, x1, y1, c=14, w=None):
    REC.append(('b', [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)])); return [None]
_ns['stroke'] = _stroke; _ns['box'] = _box
G0 = _ns['G']
NIB = float(os.environ.get('NIB', 42)); ANG = math.radians(float(os.environ.get('NANG', 22)))
FOOT = float(os.environ.get('FOOT', 1)); THK = float(os.environ.get('THK', 0.12)); HSPUR = float(os.environ.get('HSPUR', 0)); HEAD = float(os.environ.get('HEAD', 0.7)); FX = float(os.environ.get('FX', 0.8)); FY = float(os.environ.get('FY', 0.8))
def hull(ps):
    ps = sorted(set((round(x, 2), round(y, 2)) for x, y in ps))
    if len(ps) < 3: return ps
    def cr(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo = []; up = []
    for p in ps:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(ps):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]      # all the same winding, so a nonzero fill unions them
def nibseg(p, q, k=1.0):
    nx, ny = math.cos(ANG) * NIB * k / 2, -math.sin(ANG) * NIB * k / 2
    tx, ty = -ny * THK, nx * THK      # the nib's own thickness, so strokes along it stay a visible hairline
    pen = [(nx + tx, ny + ty), (nx - tx, ny - ty), (-nx + tx, -ny + ty), (-nx - tx, -ny - ty)]
    return hull([(c[0] + a, c[1] + b) for c in (p, q) for a, b in pen])
def write(kind, pts):
    out = []
    for a, b in zip(pts, pts[1:]): out.append(nibseg(a, b))
    if kind == 'b' or not FOOT: return out
    a, b = pts[-2], pts[-1]; dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1
    f = NIB * 0.42
    if abs(dy) > 2.5 * abs(dx) and dy > 0:      # a vertical ending downward: the textura foot, a flick out to the right
        out.append(nibseg(b, (b[0] + f * FX, b[1] + f * FY)))
    a, b = pts[0], pts[1]; dx, dy = b[0] - a[0], b[1] - a[1]
    if abs(dy) > 2.5 * abs(dx) and dy > 0 and HEAD:      # its head: the pen comes in on the diagonal, a lozenge
        out.append(nibseg((a[0] - f * HEAD, a[1] - f * HEAD), a))
    if abs(dx) > 2.5 * abs(dy) and HSPUR:      # a horizontal: a lozenge spur at the start, a drop at the end
        out.append(nibseg((a[0], a[1] - f * 0.4), (a[0], a[1] + f * 0.4)))
        e = pts[-1]; out.append(nibseg(e, (e[0], e[1] + f * 0.6)))
    return out
def glyphs(text, w=None):
    res = []
    for ch in text:
        REC.clear(); G0[ch]()
        ps = []
        for kind, pts in REC: ps += write(kind, pts)
        res.append(ps)
    return res
# ---- the chapter names: zh_angular's skeletons (迷乱亂的漩涡渦密林), plus 火 萤 螢 drawn here, all recorded the same way
import zh_angular as _za
_za.stroke = _stroke; _za.box = _box
def _s(pts, cut=None): _stroke(pts)
def _b(x0, y0, x1, y1): _box(x0, y0, x1, y1)
def _huo(ox, oy, k):      # 火 in a box k wide from (ox, oy)
    P = lambda x, y: (ox + x * k / 230, oy + y * k / 230)
    _s([P(46, 70), P(20, 124)]); _s([P(190, 62), P(164, 112)]); _s([P(118, 0), P(118, 112), P(14, 228)]); _s([P(124, 130), P(228, 228)])
def _chong():      # 冖 over 虫, the lower part of 萤/螢
    _s([(10, 112), (10, 88), (220, 88), (220, 112)]); _b(54, 118, 176, 178); _s([(115, 104), (115, 214)])
    _s([(18, 226), (212, 214)]); _s([(166, 192), (196, 222)])
EXTRA = {
 '火': lambda: _huo(0, 0, 230),
 '萤': lambda: (_s([(0, 36), (230, 36)]), _s([(66, 0), (66, 66)]), _s([(164, 0), (164, 66)]), _chong()),
 '螢': lambda: (_huo(0, -4, 100), _huo(130, -4, 100), _chong()),
}
G0.update({k: v for k, v in _za.mk(17).items() if k not in G0}); G0.update(EXTRA)
ADV = float(os.environ.get('ADV', 1.06))
def em_paths(text, adv=262):
    return [[ADV, ' '.join('M' + ' L'.join(f'{(x + 16) / adv:.3f} {(y - 215) / adv:.3f}' for x, y in p) + 'Z' for p in polys)] for polys in glyphs(text)]

if __name__ == '__main__':      # usage: zh_gothic.py --apply   writes the chapter names (WARPZH) into index.html
    import json
    W = {'hant': [em_paths('迷亂的漩渦'), em_paths('密林的螢火')], 'hans': [em_paths('迷乱的漩涡'), em_paths('密林的萤火')]}
    if '--apply' in sys.argv:
        p = os.path.join(ROOT, 'index.html'); L = open(p, encoding='utf-8').read().split('\n')
        i = next(k for k, l in enumerate(L) if l.startswith('const WARPZH = '))
        L[i] = 'const WARPZH = ' + json.dumps(W, ensure_ascii=False, separators=(',', ':')) + ';'
        open(p, 'w', encoding='utf-8').write('\n'.join(L))
