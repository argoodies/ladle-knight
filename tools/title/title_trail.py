"""The title's swing (MELO 2026-12-03): the app icon's cut, at the icon's own angle, as one long trail across the whole title, in over
the Chinese, through the place of 勺's dot (the dot itself taken out, the trail stands for it), down across the English to its
lower right, faint at its tail and white-hot at its head, with the icon's burst of sparks above its far half. Everything it crosses
is cut back a little round it (a mask), so it passes in front of the letters."""
import math
A, B, C = (0.1, 0.55), (0.5, 0.56), (0.94, 0.84)      # the icon's cut (tools/title/mk_icon.cjs cut2), in icon units (0..1, y down)
def _circle():
    (ax, ay), (bx, by), (qx, qy) = A, B, C
    d = 2 * (ax * (by - qy) + bx * (qy - ay) + qx * (ay - by))
    cx = ((ax*ax + ay*ay) * (by - qy) + (bx*bx + by*by) * (qy - ay) + (qx*qx + qy*qy) * (ay - by)) / d
    cy = ((ax*ax + ay*ay) * (qx - bx) + (bx*bx + by*by) * (ax - qx) + (qx*qx + qy*qy) * (bx - ax)) / d
    R = math.hypot(ax - cx, ay - cy); aA, aC = math.atan2(ay - cy, ax - cx), math.atan2(qy - cy, qx - cx)
    tw = lambda v: v % (2 * math.pi); aB = math.atan2(by - cy, bx - cx)
    span = tw(aC - aA) if tw(aB - aA) < tw(aC - aA) else -tw(aA - aC)
    return cx, cy, R, aA, span
def trail(D, Ey, ud=0.35, th=0.03, spread=0.6):
    """D: where the dot was (it falls ud of the way along the cut), Ey: how low the head comes (SVG units). Returns (polygon points,
    tail, head, sparks [(x, y, r, colour)], ud, scale)"""
    cx, cy, R, aA, span = _circle()
    at = lambda u: (cx + math.cos(aA + span * u) * R, cy + math.sin(aA + span * u) * R)
    p = at(ud); s = (Ey - D[1]) / (C[1] - p[1])
    M = lambda q: (D[0] + s * (q[0] - p[0]), D[1] + s * (q[1] - p[1]))
    o, inn, n = [], [], 140
    for k in range(n + 1):
        u = k / n; a = aA + span * u; w = th * math.sin(math.pi * u ** 1.6) ** 0.8
        o.append(M((cx + math.cos(a) * (R + w / 2), cy + math.sin(a) * (R + w / 2)))); inn.append(M((cx + math.cos(a) * (R - w / 2), cy + math.sin(a) * (R - w / 2))))
    # the burst (mk_icon.cjs burst at N*.67, N*.52, K 340/1024, a moment in: U = .16): twelve embers flying out from above the cut's far half
    U = 0.16; e = 1 - (1 - U) ** 3; K = 340 / 1024; sp = []
    for i in range(12):
        a = i * 2 * math.pi / 12 + (i % 2) * 0.3; d = spread * K * (0.25 + 1.1 * e) * (0.7 + (0.3 * ((i * 7) % 5)) / 4)
        q = M((0.74 + math.cos(a) * d, 0.6 + math.sin(a) * d * 0.7 + K * 0.9 * U * U))      # a little further along than the icon's, clear of the Chinese
        sp.append((q[0], q[1], s * K * 0.075 * 0.6, '#ffbe50' if i % 3 else '#fff0b4'))
    return o + inn[::-1], M(at(0)), M(at(1)), sp, ud, s
