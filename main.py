#!/usr/bin/env python3
"""The Yawn Pour - a sleepy owl barista, drawn with pure stdlib.

One 1024x1024 PNG: a tiny owl mid-yawn in a cafe apron, head tipping,
pouring a wobbling stream of steamed milk into a big ceramic mug where
a hilariously crooked heart appears - one fat lobe, one droopy lobe
like a sleepy eyelid. No text, one big clear scene, thumbnail-readable.
"""
import math
import os
import struct
import zlib

W = H = 1024
buf = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = c


def blend(x, y, c, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = int(buf[i] * (1 - a) + c[0] * a)
        buf[i + 1] = int(buf[i + 1] * (1 - a) + c[1] * a)
        buf[i + 2] = int(buf[i + 2] * (1 - a) + c[2] * a)


def ellipse(cx, cy, rx, ry, c, rot=0.0):
    cr, sr = math.cos(rot), math.sin(rot)
    R = int(max(rx, ry)) + 2
    for y in range(int(cy - R), int(cy + R) + 1):
        for x in range(int(cx - R), int(cx + R) + 1):
            dx, dy = x - cx, y - cy
            u = dx * cr + dy * sr
            v = -dx * sr + dy * cr
            if (u / rx) ** 2 + (v / ry) ** 2 <= 1.0:
                put(x, y, c)


def ellipse_soft(cx, cy, rx, ry, c, a):
    R = int(max(rx, ry)) + 2
    for y in range(int(cy - R), int(cy + R) + 1):
        for x in range(int(cx - R), int(cx + R) + 1):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 1.0:
                blend(x, y, c, a * (1.0 - d * 0.6))


def polygon(pts, c):
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                xs.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            for x in range(int(xs[i]), int(xs[i + 1]) + 1):
                put(x, y, c)


def line(x1, y1, x2, y2, w, c):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) * 2))
    for s in range(steps + 1):
        t = s / steps
        ellipse(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w / 2, w / 2, c)


def curve(pts, w, c):
    for i in range(len(pts) - 1):
        line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], w, c)


def rrect(x0, y0, x1, y1, r, c):
    polygon([(x0 + r, y0), (x1 - r, y0), (x1, y0 + r), (x1, y1 - r),
             (x1 - r, y1), (x0 + r, y1), (x0, y1 - r), (x0, y0 + r)], c)
    for cx, cy in [(x0 + r, y0 + r), (x1 - r, y0 + r),
                   (x0 + r, y1 - r), (x1 - r, y1 - r)]:
        ellipse(cx, cy, r, r, c)


def arc(cx, cy, rx, ry, a0, a1, w, c):
    steps = 90
    prev = None
    for s in range(steps + 1):
        a = a0 + (a1 - a0) * s / steps
        p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
        if prev:
            line(prev[0], prev[1], p[0], p[1], w, c)
        prev = p


# palette
CREAM = (255, 243, 220)
WALL_TOP = (250, 214, 165)
WALL_BOT = (238, 176, 118)
WOOD = (146, 90, 52)
WOOD_D = (110, 64, 36)
OWL = (150, 104, 70)
OWL_D = (112, 74, 46)
OWL_L = (214, 178, 132)
BELLY = (247, 228, 196)
APRON = (64, 118, 112)
APRON_D = (44, 90, 86)
INK = (52, 36, 28)
ORANGE = (240, 140, 52)
PINK = (244, 160, 150)
COFFEE = (96, 54, 32)
MILK = (255, 250, 238)
MUG = (196, 64, 56)
MUG_D = (152, 44, 40)
STEEL = (198, 206, 214)
STEEL_D = (140, 152, 164)


def background():
    for y in range(H):
        t = y / H
        c = tuple(int(WALL_TOP[i] * (1 - t) + WALL_BOT[i] * t) for i in range(3))
        for x in range(W):
            put(x, y, c)
    # big arched morning window, left
    ellipse(205, 300, 150, 190, (255, 236, 190))
    rrect(55, 300, 355, 640, 8, (255, 236, 190))
    ellipse(205, 300, 132, 172, (255, 246, 214))
    rrect(73, 300, 337, 622, 8, (255, 246, 214))
    ellipse_soft(150, 250, 90, 90, (255, 214, 120), 0.55)  # sun glow
    ellipse(150, 250, 46, 46, (255, 205, 92))
    line(205, 128, 205, 640, 14, WOOD)
    line(55, 430, 355, 430, 14, WOOD)
    arc(205, 300, 150, 190, math.pi, 2 * math.pi, 16, WOOD)
    line(55, 300, 55, 640, 16, WOOD)
    line(355, 300, 355, 640, 16, WOOD)
    # hanging lamps, right
    for cx, cy in [(700, 150), (880, 110)]:
        line(cx, 0, cx, cy - 40, 7, INK)
        polygon([(cx - 62, cy + 28), (cx + 62, cy + 28),
                 (cx + 26, cy - 42), (cx - 26, cy - 42)], APRON)
        ellipse_soft(cx, cy + 60, 85, 60, (255, 220, 140), 0.35)
        ellipse(cx, cy + 30, 30, 16, (255, 226, 150))
    # shelf with jars, upper right
    rrect(600, 330, 985, 352, 6, WOOD_D)
    for cx, hgt, col in [(650, 78, (176, 96, 64)), (730, 96, (120, 84, 52)),
                         (815, 70, (196, 130, 80)), (905, 88, (140, 100, 60))]:
        rrect(cx - 32, 330 - hgt, cx + 32, 330, 10, col)
        rrect(cx - 36, 330 - hgt - 14, cx + 36, 330 - hgt + 4, 6, WOOD_D)
        ellipse_soft(cx - 12, 330 - hgt // 2, 10, hgt // 3, (255, 255, 255), 0.25)
    # counter
    polygon([(0, 800), (1024, 800), (1024, 1024), (0, 1024)], WOOD)
    polygon([(0, 800), (1024, 800), (1024, 838), (0, 838)], (176, 116, 70))
    for x in range(40, 1024, 150):
        line(x, 860, x - 18, 1024, 6, WOOD_D)
    ellipse_soft(512, 830, 430, 26, (255, 230, 180), 0.18)


def owl():
    # shadow on counter
    ellipse_soft(400, 812, 230, 30, (70, 40, 20), 0.35)
    # feet peeking over counter edge
    for cx in (330, 470):
        ellipse(cx, 806, 42, 20, ORANGE)
        for dx in (-24, 0, 24):
            line(cx + dx, 800, cx + dx, 822, 9, (214, 112, 36))
    # body, tipping slightly right (sleepy lean)
    ellipse(400, 580, 215, 245, OWL, rot=0.10)
    ellipse(400, 640, 165, 185, BELLY, rot=0.10)
    # ruffled feather scallops on belly sides
    for i in range(6):
        yy = 500 + i * 52
        arc(268, yy, 34, 26, 0.3, 2.6, 9, OWL_D)
        arc(532, yy - 14, 34, 26, 0.5, 2.9, 9, OWL_D)
    # apron: bib + skirt + pocket + straps
    polygon([(318, 520), (486, 505), (540, 800), (268, 800)], APRON)
    polygon([(318, 520), (486, 505), (500, 590), (306, 600)], APRON_D)
    line(340, 522, 372, 440, 20, APRON_D)
    line(468, 508, 448, 432, 20, APRON_D)
    rrect(352, 668, 452, 752, 14, APRON_D)
    rrect(352, 668, 452, 692, 10, (36, 74, 70))
    # tiny coffee bean on pocket (no text anywhere)
    ellipse(402, 722, 17, 23, (120, 72, 40), rot=0.4)
    curve([(396, 704), (410, 722), (398, 740)], 5, (80, 46, 26))
    # waist ties bow at side
    ellipse(262, 618, 34, 20, APRON_D, rot=0.6)
    ellipse(262, 662, 30, 18, APRON_D, rot=-0.6)
    ellipse(276, 640, 15, 15, APRON)
    # left wing drooping, barely awake
    ellipse(208, 620, 62, 150, OWL_D, rot=0.35)
    ellipse(222, 630, 40, 118, OWL, rot=0.35)
    for i in range(3):
        arc(205, 680 + i * 34, 30, 22, 0.4, 2.7, 8, OWL_D)
    # head, tipped toward the mug
    ellipse(418, 360, 196, 172, OWL, rot=0.14)
    # ear tufts, one flopped over
    polygon([(268, 268), (300, 148), (356, 238)], OWL_D)
    polygon([(500, 222), (596, 168), (560, 282)], OWL_D)
    polygon([(288, 252), (306, 182), (338, 238)], OWL)
    # messy head feathers sticking up
    for x1, y1, x2, y2 in [(380, 205, 362, 140), (420, 198, 428, 128),
                           (458, 208, 492, 152), (344, 222, 306, 168)]:
        curve([(x1, y1), ((x1 + x2) // 2 + 12, (y1 + y2) // 2), (x2, y2)], 13, OWL_D)
    # face discs
    ellipse(356, 356, 86, 92, BELLY, rot=0.10)
    ellipse(492, 340, 86, 92, BELLY, rot=0.10)
    ellipse(424, 430, 78, 58, BELLY)
    # cheeks
    ellipse_soft(292, 440, 42, 28, PINK, 0.65)
    ellipse_soft(552, 420, 42, 28, PINK, 0.65)


def face():
    # left eye: half-shut, heavy lid sliding down
    ellipse(356, 362, 40, 44, (255, 255, 255))
    ellipse(364, 378, 21, 24, INK)
    ellipse(371, 368, 7, 8, (255, 255, 255))
    lid = [(312 + i * 6, 368 - 52 * math.sin(math.pi * i / 15)) for i in range(16)]
    polygon(lid + [(402, 360), (356, 380), (312, 370)], OWL_L)  # curved lid
    curve([(312, 368), (356, 382), (402, 358)], 11, OWL_D)           # lid edge
    for dx in (-30, -6, 20):  # lashes drooping
        line(356 + dx, 376 - abs(dx) // 4, 350 + dx, 394 - abs(dx) // 4, 7, INK)
    # right eye: fully shut, happy sleepy curve
    curve([(452, 352), (492, 374), (534, 346)], 13, INK)
    for dx in (-26, 0, 26):
        line(492 + dx, 366 - abs(dx) // 3, 488 + dx, 384 - abs(dx) // 3, 7, INK)
    # brows, one raised in effort, one sagging
    curve([(314, 300), (356, 286), (400, 298)], 12, OWL_D)
    curve([(452, 308), (494, 322), (536, 310)], 12, OWL_D)
    # open yawning beak: dark mouth, tongue, upper/lower beak
    ellipse(428, 462, 44, 52, (110, 44, 40))
    ellipse(428, 492, 30, 22, (232, 120, 120))
    polygon([(388, 428), (470, 424), (430, 462)], ORANGE)
    polygon([(398, 508), (460, 506), (430, 478)], (224, 122, 42))
    # yawn puff drifting from the open beak
    ellipse_soft(520, 486, 34, 24, (255, 255, 255), 0.55)
    ellipse_soft(562, 512, 24, 17, (255, 255, 255), 0.45)
    ellipse_soft(596, 534, 16, 12, (255, 255, 255), 0.35)


def pour_and_mug():
    # right wing reaching out, holding pitcher high
    ellipse(592, 562, 122, 44, OWL_D, rot=-0.45)
    ellipse(598, 558, 96, 30, OWL, rot=-0.45)
    for i in range(3):
        arc(640 + i * 8, 520 + i * 26, 34, 20, 3.4, 5.8, 8, OWL_D)
    # steel milk pitcher, tilted hard
    polygon([(668, 452), (790, 400), (824, 512), (724, 566)], STEEL)
    polygon([(668, 452), (790, 400), (806, 452), (700, 500)], STEEL_D)
    ellipse(730, 428, 66, 26, (232, 238, 244), rot=-0.42)
    ellipse(730, 428, 50, 17, MILK, rot=-0.42)
    polygon([(788, 398), (842, 428), (796, 452)], STEEL)  # spout
    arc(676, 500, 44, 52, 1.7, 4.6, 17, STEEL_D)          # handle
    curve([(706, 470), (742, 520), (730, 552)], 10, (255, 255, 255))
    # wing fingers gripping handle
    for dx, dy in [(0, 0), (16, 26), (10, 52)]:
        ellipse(648 + dx, 486 + dy, 26, 17, OWL_D, rot=0.5)
    # wobbling milk stream: S-curve, thinning, with stray droplets
    pts = [(838, 436), (828, 492), (852, 548), (830, 606), (848, 656)]
    curve(pts, 15, MILK)
    curve(pts, 7, (255, 255, 255))
    for cx, cy, r in [(806, 540, 9), (878, 586, 8), (812, 640, 7), (884, 668, 10)]:
        ellipse(cx, cy, r, r + 4, MILK)
    # big ceramic mug on counter, lower right, fills frame corner
    ellipse_soft(812, 818, 180, 26, (70, 40, 20), 0.35)
    polygon([(648, 672), (958, 672), (928, 826), (682, 826)], MUG)
    ellipse(803, 826, 124, 22, MUG_D)
    arc(962, 748, 62, 66, -1.25, 1.25, 30, MUG)       # handle
    arc(962, 748, 62, 66, -1.25, 1.25, 12, MUG_D)
    curve([(686, 700), (694, 770), (700, 812)], 14, (232, 120, 108))
    # coffee surface
    ellipse(803, 672, 156, 44, MUG_D)
    ellipse(803, 668, 142, 38, COFFEE)
    ellipse_soft(748, 656, 60, 16, (160, 104, 64), 0.7)
    # THE crooked heart: one fat round lobe, one droopy lobe like a
    # sleepy eyelid, tip dragged sideways. Drawn as filled shape.
    heart = []
    for s in range(121):
        t = 2 * math.pi * s / 120
        # classic heart curve, then warp: left side fattened and
        # lifted, right side squashed down, whole tip pulled right
        hx = 16 * math.sin(t) ** 3
        hy = (13 * math.cos(t) - 5 * math.cos(2 * t)
              - 2 * math.cos(3 * t) - math.cos(4 * t))
        fat = 1.35 if hx < 0 else 0.72
        droop = 14 if hx > 0 else -8
        px = 798 + hx * 5.6 * fat + (16 if hy < -6 else 0)
        py = 664 - hy * 3.1 + droop * (abs(hx) / 16)
        heart.append((px, py))
    polygon(heart, MILK)
    # droopy eyelid line across the small lobe + a sleepy dot eye in foam
    curve([(806, 650), (842, 660), (866, 652)], 7, COFFEE)
    ellipse(836, 668, 6, 4, COFFEE)
    ellipse(742, 650, 16, 8, (255, 255, 255))  # foam shine on fat lobe
    # splash where stream lands
    ellipse(848, 664, 26, 9, MILK)
    for cx, cy in [(822, 646), (872, 642), (850, 634)]:
        ellipse(cx, cy, 6, 8, MILK)
    # steam curls: soft translucent puffs, clearly not milk streams
    for x0, lean in [(716, -22), (884, -12)]:
        for i in range(26):
            t = i / 25
            ellipse_soft(x0 + lean * math.sin(t * math.pi * 1.6),
                         618 - t * 118, 13 + t * 10, 16 + t * 12,
                         (255, 255, 255), 0.16)
    # saucer + spoon + scattered beans on counter
    ellipse(803, 842, 168, 24, (250, 240, 222))
    ellipse(803, 838, 120, 16, (232, 216, 192))
    for cx, cy, r in [(596, 856, 0.5), (640, 880, -0.4), (952, 884, 0.9)]:
        ellipse(cx, cy, 17, 23, (110, 66, 38), rot=r)
        curve([(cx - 6, cy - 16), (cx + 7, cy), (cx - 5, cy + 16)], 5, (74, 42, 24))


def save_png(path):
    raw = b"".join(b"\x00" + bytes(buf[y * W * 3:(y + 1) * W * 3])
                   for y in range(H))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)


def main():
    background()
    owl()
    face()
    pour_and_mug()
    out = "/output/entry.png" if os.path.isdir("/output") else "output/entry.png"
    save_png(out)
    print(out)


if __name__ == "__main__":
    main()
