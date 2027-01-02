def P(x, y): return (ix0 + x * IS / 600, iy0 + y * IS / 600)
ix1, iy1 = ix0 + IS, iy0 + IS
ImageChops_multiply = mul
icon = shape(lambda g: g.rounded_rectangle((s(ix0), s(iy0), s(ix1), s(iy1)), radius=s(IS * 0.2), fill=255))
cut(grow(icon, 14))
add(ImageChops.subtract(grow(icon, LW + 2), icon))
sky = halftone(icon, step=13, r=2.0, ang=0.3)
def E(g, x, y, r, fill=255): g.ellipse((s(P(x - r, 0)[0]), s(P(0, y - r)[1]), s(P(x + r, 0)[0]), s(P(0, y + r)[1])), fill=fill)
def PP(pts): return [(s(P(x, y)[0]), s(P(x, y)[1])) for x, y in pts]
def ichef(g, e=0):   # the icon's chef, measured off the icon (600 px): cloud hat, cylinder, band, head, coat
    g.polygon(PP([(180, 360 - e), (100 - e, 610), (260 + e, 610)]), fill=255)
    E(g, 180, 340, 63 + e)
    g.rectangle((s(P(108 - e, 0)[0]), s(P(0, 288 - e)[1]), s(P(250 + e, 0)[0]), s(P(0, 312 + e)[1])), fill=255)
    g.rectangle((s(P(123 - e, 0)[0]), s(P(0, 232 - e)[1]), s(P(237 + e, 0)[0]), s(P(0, 290)[1])), fill=255)
    for x, y, r in ((130, 228, 33), (230, 228, 33), (180, 200, 46), (150, 212, 36), (212, 212, 36)): E(g, x, y, r + e)
io = ImageChops.multiply(shape(lambda g: ichef(g, 9)), icon); ii = ImageChops.multiply(shape(lambda g: ichef(g)), icon)
cut(grow(io, 3)); add(ImageChops.subtract(io, ii))
add(shape(lambda g: g.rectangle((s(P(108, 0)[0]), s(P(0, 288)[1]), s(P(250, 0)[0]), s(P(0, 312)[1])), fill=255)))
add(ImageChops.multiply(shape(lambda g: g.polygon(PP([(135, 513), (215, 513), (228, 610), (132, 610)]), fill=255)), icon))
coatR = shape(lambda g: g.polygon(PP([(180, 403), (180, 610), (260, 610), (190, 403)]), fill=255))
add(ImageChops.multiply(halftone(ImageChops.subtract(coatR, shape(lambda g: g.polygon(PP([(135, 513), (215, 513), (228, 610), (132, 610)]), fill=255))), step=9, r=2.6), icon))
add(shape(lambda g: g.line(PP([(180, 405), (180, 513)]), fill=255, width=s(3))))
# the swing, its two edges as measured
top = [(250, 248), (330, 254), (420, 284), (500, 340), (563, 444)]
bot = [(250, 262), (330, 300), (420, 346), (500, 392), (563, 446)]
def smooth(pts, n=12):
    out = []
    for a in range(len(pts) - 1):
        p0 = pts[max(a - 1, 0)]; p1 = pts[a]; p2 = pts[a + 1]; p3 = pts[min(a + 2, len(pts) - 1)]
        for t in [k / n for k in range(n)]:
            out.append(tuple(0.5 * ((2 * p1[i]) + (-p0[i] + p2[i]) * t + (2 * p0[i] - 5 * p1[i] + 4 * p2[i] - p3[i]) * t * t + (-p0[i] + 3 * p1[i] - 3 * p2[i] + p3[i]) * t ** 3) for i in (0, 1)))
    return out + [pts[-1]]
cr = ImageChops.multiply(shape(lambda g: g.polygon(PP(smooth(top) + smooth(bot)[::-1]), fill=255)), icon)
sparks = [(307, 186, 15, 1), (348, 192, 15, 1), (440, 171, 15, 1), (450, 198, 15, 1), (402, 253, 27, 0), (517, 239, 15, 1), (500, 258, 15, 1), (284, 257, 15, 0), (307, 272, 15, 1), (337, 335, 14, 1), (370, 330, 15, 0), (483, 318, 14, 1)]
spk = shape(lambda g: [E(g, x, y, r) for x, y, r, f in sparks])
lad = shape(lambda g: (g.line(PP([(288, 427), (380, 468)]), fill=255, width=s(8)), E(g, 407, 474, 36)))
clear = grow(ImageChops.lighter(ImageChops.lighter(ImageChops.lighter(cr, spk), lad), io), 6)
add(ImageChops.subtract(sky, clear))
cut(grow(cr, 6)); add(ImageChops.multiply(ImageChops.subtract(grow(cr, 6), cr), icon))
for x, y, r, f in sparks:
    (cx_, cy_), rr = P(x, y), r * IS / 600
    cut(shape(lambda g: g.ellipse((s(cx_ - rr - 5), s(cy_ - rr - 5), s(cx_ + rr + 5), s(cy_ + rr + 5)), fill=255)))
    if f: d.ellipse((s(cx_ - rr), s(cy_ - rr), s(cx_ + rr), s(cy_ + rr)), fill=255)
    else: d.ellipse((s(cx_ - rr), s(cy_ - rr), s(cx_ + rr), s(cy_ + rr)), outline=255, width=s(5))
h0, h1 = P(288, 427), P(376, 466)
d.line([(s(h0[0]), s(h0[1])), (s(h1[0]), s(h1[1]))], fill=255, width=s(7))
for rr, w in ((36, 6), (27, 4)):
    c = P(407, 474); r_ = rr * IS / 600
    d.ellipse((s(c[0] - r_), s(c[1] - r_), s(c[0] + r_), s(c[1] + r_)), outline=255, width=s(w))
c = P(415, 474); r_ = 18 * IS / 600
add(halftone(shape(lambda g: g.ellipse((s(c[0] - r_), s(c[1] - r_), s(c[0] + r_), s(c[1] + r_)), fill=255)), step=7, r=2.2))

