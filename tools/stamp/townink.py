# the title town as one ink: returns an L mask (255 = ink) of size (w, h) for the town scaled to height hpx
import numpy as np, math, os
from PIL import Image, ImageFilter
CROP = (70, 1270, 1490, 2800)
PUFFS = ((405, 1925, 19.6), (392, 1964, 11.1), (396, 1996, 8.9))
def town_ink(hpx, K, ang=0.6, NC=12, T1=78, T2=100, T3=118):
    src = Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else D, 'town_raw.png')).convert('RGB').crop(CROP)
    w = int(src.width * hpx / src.height)
    im = src.resize((w, hpx), Image.LANCZOS).filter(ImageFilter.MedianFilter(5))
    a = np.asarray(im).astype(np.float32); r, g, b = a[..., 0], a[..., 1], a[..., 2]
    bg = (r > 170) & (b > 170) & (g < 110)
    bgm = Image.fromarray((bg * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(9))
    bg = np.asarray(bgm) > 127
    YY0, XX0 = np.mgrid[0:hpx, 0:w].astype(np.float32)
    # the chimney's steam: faint puffs over the sky in the capture, drawn here as white rounds as separate rounds (they are measured in town_raw.png)
    sc = hpx / (CROP[3] - CROP[1]); PD = np.zeros((hpx, w), bool)
    for (px, py, pr) in PUFFS:
        cx, cy, rr = (px - CROP[0]) * sc, (py - CROP[1]) * sc, pr * sc * 1.15
        D = (XX0 - cx) ** 2 + (YY0 - cy) ** 2 < rr * rr
        PD |= D
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    L = 0.3 * r + 0.59 * g + 0.11 * b
    warm = (r > 190) & (g > 150) & (b < 190)
    YY, XX = np.mgrid[0:hpx, 0:w].astype(np.float32)
    def dots(step, rad):
        st = step * K; ca, sa = math.cos(ang), math.sin(ang)
        u = (XX * ca + YY * sa) / st; v = (-XX * sa + YY * ca) / st
        du = u - np.round(u); dv = v - np.round(v)
        return (du * du + dv * dv) < (rad / step) ** 2
    # colours clustered into flat regions; lines where a region ends, a tone per region
    fgp = a[~bg]  # the puffs are not in bg yet, so the colours are clustered exactly as without them
    rng = np.random.default_rng(1); C = fgp[rng.choice(len(fgp), 4000)]
    X = fgp[rng.choice(len(fgp), 20000)]; C = X[rng.choice(len(X), NC, replace=False)]
    for _ in range(30):
        l = np.argmin(((X[:, None] - C[None]) ** 2).sum(2), 1)
        C = np.array([X[l == i].mean(0) if (l == i).any() else X[rng.integers(len(X))] for i in range(NC)])
    flat = a.reshape(-1, 3)
    lab = np.argmin(((flat[:, None] - C[None]) ** 2).sum(2), 1).reshape(hpx, w).astype(np.uint8)
    lab[bg] = 255
    lab = np.array(Image.fromarray(lab).filter(ImageFilter.ModeFilter(2 * K + 3)))
    lab[PD] = 254; bg &= ~PD  # the puffs: white, outlined like everything else
    CL = 0.3 * C[:, 0] + 0.59 * C[:, 1] + 0.11 * C[:, 2]
    tone = np.zeros((hpx, w), np.float32) + 255
    for i in range(NC): tone[lab == i] = CL[i]
    warmC = (C[:, 0] > 180) & (C[:, 1] > 140)
    ink = np.zeros((hpx, w), bool)
    ink |= tone < T1
    ink |= (tone >= T1) & (tone < T2) & dots(8, 2.9)
    ink |= (tone >= T2) & (tone < T3) & dots(8, 1.6)
    for i in np.where(warmC)[0]: ink[lab == i] = False
    edge = np.zeros((hpx, w), bool)
    edge[:, 1:] |= lab[:, 1:] != lab[:, :-1]; edge[1:] |= lab[1:] != lab[:-1]
    em = Image.fromarray((edge * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(2 * K + 1))
    ink |= np.asarray(em) > 127
    print([(int(CL[i]), int((lab == i).sum())) for i in np.argsort(CL)])
    ink &= ~bg
    # the outline round the whole town, and a white margin outside it
    fgm = Image.fromarray((~bg * 255).astype(np.uint8))
    rim = np.asarray(fgm.filter(ImageFilter.MaxFilter(4 * K + 1))) > 127
    ink |= rim & bg
    halo = np.asarray(fgm.filter(ImageFilter.MaxFilter(12 * K + 1))) > 127
    return Image.fromarray((ink * 255).astype(np.uint8)), Image.fromarray((halo * 255).astype(np.uint8))
if __name__ == '__main__':
    m, h = town_ink(760, 1)
    out = Image.new('RGB', m.size, 'white'); out.paste((0, 0, 0), (0, 0), m); out.save('town_ink_prev.png')
