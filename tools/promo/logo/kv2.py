from PIL import Image, ImageDraw, ImageFont, ImageFilter
FONT = '/root/clocktower-ramen/tools/title/fonts/TieJiLi.ttf'
def text_img(txt, size, track, col=(255, 255, 255, 255), glow=True):
    f = ImageFont.truetype(FONT, size); ws = [f.getbbox(c) for c in txt]
    W = sum(b[2] - b[0] for b in ws) + track * (len(txt) - 1) + size; H = size * 2
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = size // 2
    for c, b in zip(txt, ws): d.text((x - b[0], size // 2), c, font=f, fill=col); x += b[2] - b[0] + track
    im = im.crop(im.getbbox())
    if glow:
        pad = size // 3; g = Image.new('RGBA', (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0)); g.paste(im, (pad, pad), im)
        halo = g.split()[3].filter(ImageFilter.GaussianBlur(size / 9)).point(lambda v: v * .55)
        out = Image.new('RGBA', g.size, (255, 236, 200, 0)); out.putalpha(halo); out.alpha_composite(g); return out
    return im
if __name__ == '__main__':
    art = Image.open('/tmp/kvwork/ic/f_cut.png').convert('RGBA').resize((3000, 3000), Image.LANCZOS)
    t = text_img('汤勺骑士', 205, 36)
    art.alpha_composite(t, (3000 - t.width - 110, 3000 - t.height - 105))
    art.convert('RGB').save('/tmp/poster3/kv_3000x3000_v2.png'); art.convert('RGB').resize((800, 800)).save('/tmp/kv2.jpg'); print(t.size)
