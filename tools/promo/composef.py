"""The 16:9 promo as of 2026-12-23 (MELO): composei.py's way, with the day's changes made in the recordings themselves rather than patched
into a finished video, so every cross-fade is between two clean clips and the sound is made fresh from each clip's own events.
  - the quiet scenes go down to black and up again between them (and into the first fight); the fights cross-fade into one another
  - town: from the clock tower's door along the path, cross-fading into the ramen shop as he nears its door (9..89)
  - library: straight to the shelf, a second standing (8..68)
  - fight1 / fight1b / fight1s: the plain ladle (the sparks and static are the charms'); fight1b: the corners while the great whirlwind is up
  - fight2b: a few shots back at the two archers, then he walks off and the picture fades to black as he goes (62..252, LEAVE at 217);
    the jungle clip after it is gone (the pillar of fire is the cold open, intro.py)
usage (cwd /dev/shm/ladle/w, frames from rec60i.cjs, the poster from panimw.py):
  python3 composef.py hans        -> pf_hans.mp4 (picture), marks.json, clips.json
  then  PYTHONPATH=<this dir> python3 <this dir>/mkfx.py ; python3 <this dir>/music.py   -> music.wav
  then  ffmpeg -i pf_hans.mp4 -i music.wav ... promo.mp4 ; python3 intro.py promo.mp4 out.mp4"""
import subprocess, glob, json, sys
import numpy as np
from PIL import Image
sys.path.insert(0, '/dev/shm/ladle/w'); from ell import make, W, H
LG = sys.argv[1] if len(sys.argv) > 1 else 'hans'
FPS, X = 60, 20
CL = [('town', 'town', 9, 9, 89), ('stall', 'stall2', 15, 15, 235), ('bar', 'bar2', 8, 8, 125), ('lib', 'lib2', 8, 8, 68), ('alch', 'alch2', 20, 20, 290),
      ('towerin', 'towerin', 20, 20, 145), ('fight1', 'fight1', 15, 15, 120), ('fight1b', 'fight1b', 20, 20, 175), ('fight1s', 'fight1s', 90, 90, 150),
      ('fight2', 'fight2', 30, 30, 100), ('fight2b', 'fight2b', 62, 62, 252)]
LEAVE30 = 217                      # fight2b's scene logs 'LEAVE <frame>': music.py's 'jungle' (the beat stops, the big hit) goes there
OUT_F, HOLD, IN_F, NPOSTER = 60, 15, 54, 597
MASK = make(1500, 1300, .55)[..., None]; BGC = np.array((7, 6, 11), np.float32); BLACK = Image.new('RGB', (W, H), (7, 6, 11))
def frames(d, fr, a, b):
    f = sorted(glob.glob(f'i_{d}_{LG}/*.jpg'))[(a - fr) * 2:(b - fr) * 2]; assert len(f) == (b - a) * 2, (d, len(f)); return f
seq = [(k, frames(d, fr, a, b)) for k, d, fr, a, b in CL]
poster = sorted(glob.glob(f'f_poster_{LG}/*.jpg'))[:NPOSTER]; assert len(poster) == NPOSTER, len(poster)
json.dump([[k, f'{d}_{LG}', a, b] for k, d, fr, a, b in CL], open('clips.json', 'w'))
ff = subprocess.Popen(['ffmpeg', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p', f'pf_{LG}.mp4'],
                      stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
def R(f):
    im = np.asarray(Image.open(f).convert('RGB').resize((W, H), Image.LANCZOS), np.float32)
    return Image.fromarray((im * MASK + BGC * (1 - MASK)).astype(np.uint8))
def RP(c, i):
    im = Image.open(c[i]).convert('RGB'); z = 1 + 0.035 * i / max(1, len(c) - 1); w, h = W / z, H / z      # the poster: a slow push in
    return im.resize((W, H), Image.LANCZOS, box=((W - w) / 2, (H - h) / 2, (W + w) / 2, (H + h) / 2))
ss = lambda a: a * a * (3 - 2 * a)
DIP_OUT, DIP_HOLD, DIP_IN = 24, 15, 24       # MELO 2026-12-23: between the quiet scenes, down to black and up again, no cross-fade; the fights still cross-fade
dip = [k > 0 and not (seq[k][0].startswith('fight') and seq[k - 1][0].startswith('fight')) for k in range(len(seq))]
marks = {}; t = 0; tail = []
for k, (name, c) in enumerate(seq):
    last = k == len(seq) - 1; xf = 0 if (k == 0 or dip[k]) else X
    if dip[k]:
        for i in range(DIP_HOLD): ff.stdin.write(BLACK.tobytes()); t += 1
    marks[name] = t / FPS      # its first frame (a cross-fade's first, or the first out of the dark); composei.py took len(tail) off again, putting every mark X frames early
    for i in range(xf): ff.stdin.write(Image.blend(tail[i], R(c[i]), (i + 1) / (xf + 1)).tobytes()); t += 1
    nx = 0 if (last or dip[k + 1]) else X
    for i in range(xf, len(c) - nx):
        im = R(c[i])
        if k == 0 and i < 30: im = Image.blend(BLACK, im, i / 30)
        if dip[k] and i < DIP_IN: im = Image.blend(BLACK, im, ss((i + 1) / DIP_IN))
        if not last and dip[k + 1] and i >= len(c) - DIP_OUT: im = Image.blend(BLACK, im, ss((len(c) - i) / DIP_OUT))
        if last and i >= len(c) - OUT_F: im = Image.blend(BLACK, im, ss((len(c) - i) / OUT_F))      # into the dark as he walks off
        ff.stdin.write(im.tobytes()); t += 1
    tail = [R(c[i]) for i in range(len(c) - nx, len(c))]
marks['jungle'] = marks['fight2b'] + (LEAVE30 - 62) / 30
marks['poster'] = t / FPS
for i in range(HOLD): ff.stdin.write(BLACK.tobytes()); t += 1
for i in range(NPOSTER):
    im = RP(poster, i)
    if i < IN_F: im = Image.blend(BLACK, im, ss((i + 1) / IN_F))
    ff.stdin.write(im.tobytes()); t += 1
ff.stdin.close(); ff.wait(); marks['end'] = t / FPS
json.dump(marks, open('marks.json', 'w')); print({k: round(v, 2) for k, v in marks.items()})
