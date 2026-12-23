import subprocess, glob, json, sys
import numpy as np
from PIL import Image
sys.path.insert(0, '/dev/shm/ladle/w'); from ell import scene, make, W, H
LG = sys.argv[1] if len(sys.argv) > 1 else 'hans'
FPS, X = 60, 20
CL = [('town','town',9,9,120),('stall','stall2',15,15,235),('bar','bar2',8,8,125),('lib','lib2',8,8,125),('alch','alch2',20,20,290),
      ('towerin','towerin',20,20,145),('fight1','fight1',15,15,120),('fight1b','fight1b',20,20,175),('fight1s','fight1s',90,90,150),
      ('fight2','fight2',30,30,100),('fight2b','fight2b',62,62,290),('jungle','jungle',12,12,128),('poster','poster',0,0,300)]
MASK = make(1500, 1300, .55)[..., None]
BGC = np.array((7, 6, 11), np.float32)
DIR = {k: d for k, d, *_ in CL}
def frames(k, d, fr, a, b):
    dd = f'i_{d}_{LG}' if d != 'poster' else f'f_poster_{LG}'
    return sorted(glob.glob(dd + '/*.jpg'))[(a - fr) * 2:(b - fr) * 2]
seq = [(k, frames(k, d, fr, a, b)) for k, d, fr, a, b in CL]
json.dump([[k, f'{d}_{LG}', a, b] for k, d, fr, a, b in CL], open('clips.json', 'w'))
ff = subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p',f'pi_{LG}.mp4'], stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
BLACK = Image.new('RGB', (W, H), (7, 6, 11))
def R(name, c, i):
    im = Image.open(c[i]).convert('RGB')
    if name == 'poster':
        z = 1 + 0.035 * i / max(1, len(c) - 1); w, h = W / z, H / z
        return im.resize((W, H), Image.LANCZOS, box=((W - w) / 2, (H - h) / 2, (W + w) / 2, (H + h) / 2))
    im = np.asarray(im.resize((W, H), Image.LANCZOS), np.float32)
    return Image.fromarray((im * MASK + BGC * (1 - MASK)).astype(np.uint8))
OUT_F, HOLD, IN_F = 30, 15, 54
TARGET = 63 * FPS   # fade to dark, stay dark, poster comes up
marks = {}; t = 0; tail = []
for k, (name, c) in enumerate(seq):
    if name == 'poster':
        marks[name] = t / FPS
        for i in range(HOLD): ff.stdin.write(BLACK.tobytes()); t += 1
        NP = TARGET - t; assert 0 < NP <= len(c), (NP, len(c)); c = c[:NP]
        for i in range(len(c)):
            im = R(name, c, i)
            if i < IN_F: a = (i + 1) / IN_F; im = Image.blend(BLACK, im, a * a * (3 - 2 * a))
            ff.stdin.write(im.tobytes()); t += 1
        continue
    xf = 0 if k == 0 else X
    marks[name] = (t - len(tail)) / FPS
    for i in range(xf): ff.stdin.write(Image.blend(tail[i], R(name, c, i), (i + 1) / (xf + 1)).tobytes()); t += 1
    nxt = seq[k + 1][0] if k + 1 < len(seq) else None
    nx = X if nxt and nxt != 'poster' else 0
    for i in range(xf, len(c) - nx):
        im = R(name, c, i)
        if k == 0 and i < 30: im = Image.blend(BLACK, im, i / 30)
        if nxt == 'poster' and i >= len(c) - OUT_F: a = (len(c) - i) / OUT_F; im = Image.blend(BLACK, im, a * a * (3 - 2 * a))
        ff.stdin.write(im.tobytes()); t += 1
    tail = [R(name, c, i) for i in range(len(c) - nx, len(c))]
ff.stdin.close(); ff.wait(); marks['end'] = t / FPS
json.dump(marks, open('marks.json', 'w')); print(marks)
