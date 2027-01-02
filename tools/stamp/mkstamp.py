# Ladle Knight booth stamp, third take: fewer textures, bolder shapes. 60 x 40 mm, 600 dpi, one ink.
import sys, math, os
D = os.path.dirname(os.path.abspath(__file__))
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageFilter
K = 3; W, H = 1417 * K, 945 * K
INK = tuple(int(v) for v in (sys.argv[2] if len(sys.argv) > 2 else '0,0,0').split(','))
def s(v): return int(round(v * K))
ink = Image.new('L', (W, H), 0); d = ImageDraw.Draw(ink)
LW = 10
def shape(fn):
    m = Image.new('L', (W, H), 0); fn(ImageDraw.Draw(m)); return m
def add(m): ink.paste(ImageChops.lighter(ink, m))
def cut(m): ink.paste(ImageChops.subtract(ink, m))
def grow(m, px): return m.filter(ImageFilter.MaxFilter(s(px) * 2 + 1)) if px > 0 else m
def mul(a, b): return ImageChops.multiply(a, b)
def sub(a, b): return ImageChops.subtract(a, b)
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
def halftone(mask, step=12, r=3.4, ang=0.6, rfn=None):
    st = step * K; ca, sa = math.cos(ang), math.sin(ang)
    u = (XX * ca + YY * sa) / st; v = (-XX * sa + YY * ca) / st
    du = u - np.round(u); dv = v - np.round(v)
    rr = (r * K / st) if rfn is None else rfn(XX / K, YY / K) * K / st
    dots = ((du * du + dv * dv) < rr * rr).astype(np.uint8) * 255
    return mul(Image.fromarray(dots, 'L'), mask)
def star4(g, cx, cy, r, w=0.2):
    g.polygon([(s(cx + (r if i % 2 == 0 else r * w) * math.cos(i * math.pi / 4 - math.pi / 2)), s(cy + (r if i % 2 == 0 else r * w) * math.sin(i * math.pi / 4 - math.pi / 2))) for i in range(8)], fill=255)

X0, Y0, X1, Y1 = 36, 46, 1381, 909
inside = shape(lambda g: g.rounded_rectangle((s(X0 + 24), s(Y0 + 24), s(X1 - 24), s(Y1 - 24)), radius=s(16), fill=255))
GROUND = 800


exec(open(os.path.join(D, 'townink.py')).read().split("if __name__")[0])
TX0, TY0, TH = 66, 92, 770
tm, th = town_ink(s(TH), K)
def place(m):
    o = Image.new('L', (W, H), 0); o.paste(m, (s(TX0), s(TY0))); return mul(o, inside)
tm, th = place(tm), place(th)
LEFT = shape(lambda g: g.rectangle((0, 0, s(820), H), fill=255))
# --- the night behind the town: dots thick at the top, thinning down and toward the right
def skyR(x, y):
    fade = np.clip((840 - x) / 240, 0, 1)
    return np.clip(2.9 * (1 - y / 820) + 0.3, 0, 3.0) * fade
add(sub(halftone(mul(inside, LEFT), step=11, rfn=skyR, ang=0.78), th))
# the moon, upper left, white with a ring and a clear margin
MX, MY, MR = 160, 190, 58
cut(shape(lambda g: g.ellipse((s(MX - MR - 14), s(MY - MR - 14), s(MX + MR + 14), s(MY + MR + 14)), fill=255)))
d.ellipse((s(MX - MR), s(MY - MR), s(MX + MR), s(MY + MR)), outline=255, width=s(7))
cut(th); add(tm)

# --- the right column: the game's title letters, the icon, all on one centre line
RC = 1060
def logo(path, cx, cy, w):
    a = Image.open(path).convert('RGBA').split()[3]; a = a.crop(a.getbbox())
    h = int(a.height * s(w) / a.width); a = a.resize((s(w), h), Image.LANCZOS)
    m = Image.new('L', (W, H), 0); m.paste(a, (s(cx) - a.width // 2, s(cy) - h // 2)); add(m.point(lambda v: 255 if v > 200 else 0))
ix0, iy0, IS = RC - 190, 130, 380
exec(open(os.path.join(D, 'icon_part.py')).read())
logo(os.path.join(D, 'titleart-hans.png'), RC, 660, 500)
for (px, py, r) in ((800, 150, 26), (1320, 170, 22), (1330, 470, 16), (790, 450, 14)):
    star4(d, px, py, r)

# --- the frame, over everything
cut(sub(Image.new('L', (W, H), 255), inside))
d.rounded_rectangle((s(X0), s(Y0), s(X1), s(Y1)), radius=s(28), outline=255, width=s(LW + 4))
d.rounded_rectangle((s(X0 + 22), s(Y0 + 22), s(X1 - 22), s(Y1 - 22)), radius=s(16), outline=255, width=s(4))
out = ink.resize((W // K, H // K), Image.LANCZOS).point(lambda v: 255 if v > 127 else 0)
img = Image.new('RGB', out.size, (255, 255, 255)); img.paste(Image.new('RGB', out.size, INK), (0, 0), out)
img.save(sys.argv[1], dpi=(600, 600))
