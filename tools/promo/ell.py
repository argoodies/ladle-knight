import numpy as np
from PIL import Image
W, H = 1920, 1080; BG = np.array((7, 6, 11), np.float32)
FY = {'town': .45, 'stall2': .45, 'bar2': .45, 'lib2': .45, 'alch2': .46, 'towerin': .5, 'fight1': .55, 'fight1b': .55, 'fight1s': .55, 'fight2': .55, 'fight2b': .55, 'jungle': .55}
def make(BW, BH, solid=.62):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((xx - W / 2) / (BW / 2)) ** 2 + ((yy - H / 2) / (BH / 2)) ** 2)
    a = np.clip((1 - r) / (1 - solid), 0, 1); return a * a * (3 - 2 * a)
def scene(im, name, BW=1180, BH=1200, mask=None):
    s = BW / im.width; big = im.resize((BW, round(im.height * s)), Image.LANCZOS)
    cy = FY[name] * big.height; y0 = int(np.clip(cy - H / 2, 0, big.height - H))
    crop = np.asarray(big.crop((0, y0, BW, y0 + H)), np.float32)
    out = np.empty((H, W, 3), np.float32); out[:] = BG; x0 = (W - BW) // 2; out[:, x0:x0 + BW] = crop
    m = mask if mask is not None else make(BW, BH)
    out = out * m[..., None] + BG * (1 - m[..., None]); return Image.fromarray(out.astype(np.uint8))
