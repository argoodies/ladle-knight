#!/usr/bin/env python3
"""Build the staged scene pages for the promo video from the current game.

Each page = index.html + small patches + scenes/<name>.js appended before </body>.
Usage: python3 tools/promo/build_scenes.py [outdir]   (default /dev/shm/ladle/vid)
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
GAME = open(os.path.join(HERE, '..', '..', 'index.html')).read()
OUT = sys.argv[1] if len(sys.argv) > 1 else '/dev/shm/ladle/vid'
SCENES = ['town', 'stall2', 'bar2', 'lib2', 'alch2', 'towerin',
          'fight1', 'fight1b', 'fight1s', 'fight2', 'fight2b', 'jungle']
NO_GEESE_PATCH = {'fight1', 'fight1b', 'fight1s', 'fight2', 'fight2b'}
NO_COOKT_PATCH = {'stall2'}
# fight2b: archers aim slightly to the side so the chef visibly dodges
AIM_OLD = 'e.ax = dx / d;\n'
AIM_NEW = ('{ const vn = (p.vx || 0) * (-dy / d) + (p.vy || 0) * (dx / d), '
           's = Math.random() < .85 ? (vn > 0 ? -1 : 1) : 0, '
           'a = Math.atan2(dy, dx) + s * Math.atan2(0.85, d); '
           'e.ax = Math.cos(a); e.ay = Math.sin(a); }\n')

def rep(s, a, b):
    assert s.count(a) >= 1, f'patch anchor not found: {a!r}'
    return s.replace(a, b, 1)

def build(name):
    s = GAME
    if name not in NO_GEESE_PATCH:   # lets a scene switch off the story geese
        s = rep(s, 'if (!storyRain)\n', 'if (!storyRain && !window.__noGeese)\n')
    if name not in NO_COOKT_PATCH:   # lets a scene shorten cooking time
        s = rep(s, 'const cookT', 'let cookT')
    if name == 'fight2b':
        i = s.index(AIM_OLD)
        j = s.index('e.ay = dy / d;', i)
        s = s[:i] + AIM_NEW + ' ' * (j - s.rfind('\n', 0, j) - 1) + 'if (0) ' + s[j:]
    js = open(os.path.join(HERE, 'scenes', name + '.js')).read()
    k = s.rindex('</body>')
    return s[:k] + '<script>' + js + '</script>' + s[k:]

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for n in SCENES:
        open(os.path.join(OUT, n + '.html'), 'w').write(build(n))
        print('built', n)
