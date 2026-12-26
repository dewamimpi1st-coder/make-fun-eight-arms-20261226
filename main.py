#!/usr/bin/env python3
"""Rush Hour, Eight Hands.

One square illustration for the make.fun bounty "Eight Arms, One Ramen Pot":
a focused octopus in a chef headband running a busy ramen kitchen, every one
of its eight arms doing a different job at once, serving steaming bowls across
a bustling counter to three animal customers.

Drawn with only the Python standard library. The scene is rasterised by hand
at twice the final size and box-downscaled to 1024x1024 for smooth edges, and
the PNG is written by hand with zlib and struct. No imaging library needed.

Run:  MAKEFUN_OUTPUT_DIR=/output python3 -P -s main.py
Writes $MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).
"""

import math
import os
import struct
import zlib

# ---------------------------------------------------------------------------
# Palette: warm lantern-lit kitchen, coral octopus, red-and-cream accents.
# ---------------------------------------------------------------------------
INK = (74, 38, 28)            # warm brown outline
WALL_TOP = (252, 214, 160)
WALL_LOW = (238, 176, 116)
WALL_LINE = (222, 158, 102)
WOOD = (156, 98, 58)
WOOD_DARK = (120, 70, 40)
WOOD_LIGHT = (188, 128, 80)
COUNTER_TOP = (206, 150, 96)
LANTERN = (232, 92, 64)
LANTERN_GLOW = (255, 196, 110)
CREAM = (255, 246, 226)
PAPER = (250, 240, 214)
RED = (204, 56, 44)
RED_DARK = (164, 40, 34)
OCTO = (244, 130, 110)
OCTO_DARK = (214, 96, 84)
OCTO_LIGHT = (252, 168, 148)
SUCKER = (255, 214, 196)
BROTH = (246, 196, 110)
NOODLE = (252, 224, 152)
STEAM = (255, 252, 246)
EGG_YOLK = (248, 168, 48)
SCALLION = (96, 176, 96)
SCALLION_DARK = (64, 140, 72)
METAL = (196, 200, 206)
METAL_DARK = (140, 146, 154)
CAT = (250, 244, 232)
CAT_MARK = (232, 150, 84)
RABBIT = (238, 232, 240)
RABBIT_PINK = (246, 176, 196)
FROG = (128, 196, 120)
FROG_DARK = (92, 160, 92)
BOWL_BLUE = (72, 110, 168)
BOWL_TEAL = (64, 150, 146)

SS = 2                        # supersample factor
SIZE = 1024
W = SIZE * SS
H = SIZE * SS


class Canvas:
    """Tiny RGB rasteriser; coordinates are in final-image units."""

    def __init__(self):
        self.buf = bytearray(W * H * 3)

    def _span(self, y, x0, x1, colour, alpha=255):
        if y < 0 or y >= H:
            return
        x0 = max(0, x0)
        x1 = min(W - 1, x1)
        if x1 < x0:
            return
        base = (y * W + x0) * 3
        n = x1 - x0 + 1
        if alpha >= 255:
            self.buf[base:base + n * 3] = bytes(colour) * n
        else:
            inv = 255 - alpha
            r, g, b = colour
            buf = self.buf
            for i in range(base, base + n * 3, 3):
                buf[i] = (r * alpha + buf[i] * inv) // 255
                buf[i + 1] = (g * alpha + buf[i + 1] * inv) // 255
                buf[i + 2] = (b * alpha + buf[i + 2] * inv) // 255

    def rect(self, x, y, w, h, colour, alpha=255):
        for yy in range(int(y * SS), int((y + h) * SS)):
            self._span(yy, int(x * SS), int((x + w) * SS) - 1, colour, alpha)

    def ellipse(self, cx, cy, rx, ry, colour, alpha=255):
        y0 = int((cy - ry) * SS)
        y1 = int((cy + ry) * SS)
        for yy in range(y0, y1 + 1):
            t = ((yy / SS) - cy) / ry
            if abs(t) > 1:
                continue
            half = rx * math.sqrt(1 - t * t)
            self._span(yy, int((cx - half) * SS), int((cx + half) * SS),
                       colour, alpha)

    def circle(self, cx, cy, r, colour, alpha=255):
        self.ellipse(cx, cy, r, r, colour, alpha)

    def ring(self, cx, cy, rx, ry, width, colour, alpha=255):
        steps = max(48, int((rx + ry) * 2))
        for i in range(steps + 1):
            a = 2 * math.pi * i / steps
            self.circle(cx + rx * math.cos(a), cy + ry * math.sin(a),
                        width / 2, colour, alpha)

    def polygon(self, pts, colour, alpha=255):
        ys = [p[1] for p in pts]
        y0 = int(min(ys) * SS)
        y1 = int(max(ys) * SS)
        n = len(pts)
        for yy in range(y0, y1 + 1):
            y = yy / SS
            xs = []
            for i in range(n):
                x1, y1p = pts[i]
                x2, y2p = pts[(i + 1) % n]
                if (y1p <= y < y2p) or (y2p <= y < y1p):
                    xs.append(x1 + (y - y1p) * (x2 - x1) / (y2p - y1p))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self._span(yy, int(xs[i] * SS), int(xs[i + 1] * SS),
                           colour, alpha)

    def thick_line(self, pts, width, colour, alpha=255, taper=1.0):
        """Stroke a polyline with round joints; taper shrinks the far end."""
        total = 0.0
        segs = []
        for i in range(len(pts) - 1):
            d = math.hypot(pts[i + 1][0] - pts[i][0],
                           pts[i + 1][1] - pts[i][1])
            segs.append(d)
            total += d
        done = 0.0
        for i, d in enumerate(segs):
            steps = max(2, int(d * SS / 3))
            for s in range(steps + 1):
                t = s / steps
                x = pts[i][0] + (pts[i + 1][0] - pts[i][0]) * t
                y = pts[i][1] + (pts[i + 1][1] - pts[i][1]) * t
                frac = (done + d * t) / total if total else 0
                r = width / 2 * (1 - (1 - taper) * frac)
                self.circle(x, y, r, colour, alpha)
            done += d

    def bezier(self, p0, p1, p2, p3, width, colour, alpha=255, taper=1.0):
        pts = []
        for i in range(41):
            t = i / 40
            mt = 1 - t
            x = (mt ** 3 * p0[0] + 3 * mt * mt * t * p1[0]
                 + 3 * mt * t * t * p2[0] + t ** 3 * p3[0])
            y = (mt ** 3 * p0[1] + 3 * mt * mt * t * p1[1]
                 + 3 * mt * t * t * p2[1] + t ** 3 * p3[1])
            pts.append((x, y))
        self.thick_line(pts, width, colour, alpha, taper)
        return pts

    def rounded_rect(self, x, y, w, h, r, colour, alpha=255):
        self.rect(x + r, y, w - 2 * r, h, colour, alpha)
        self.rect(x, y + r, w, h - 2 * r, colour, alpha)
        for cx, cy in ((x + r, y + r), (x + w - r, y + r),
                       (x + r, y + h - r), (x + w - r, y + h - r)):
            self.circle(cx, cy, r, colour, alpha)


def steam_curl(cv, x, y, scale=1.0, alpha=150):
    """A lazy S of steam rising from a bowl or pot."""
    pts = []
    for i in range(31):
        t = i / 30
        pts.append((x + math.sin(t * math.pi * 1.6) * 16 * scale,
                    y - t * 92 * scale))
    cv.thick_line(pts, 13 * scale, STEAM, alpha=alpha, taper=0.45)


def draw_bowl(cv, cx, cy, r, colour):
    """A ramen bowl seen from the front: broth, noodles, egg, scallions."""
    # body: half-disc under the rim
    pts = []
    for i in range(25):
        a = math.pi * i / 24
        pts.append((cx - r * math.cos(a), cy + r * 0.72 * math.sin(a)))
    cv.polygon(pts, colour)
    cv.ring(cx, cy, r, r * 0.30, 5, INK)
    cv.ellipse(cx, cy, r - 4, r * 0.30 - 3, BROTH)
    # noodle swirls
    for dx, dy, rr in ((-0.38, -0.02, 0.30), (0.05, 0.05, 0.36),
                       (0.42, -0.03, 0.27)):
        cv.ring(cx + dx * r, cy + dy * r, rr * r, rr * r * 0.42, 6, NOODLE)
    # halved egg
    cv.ellipse(cx - r * 0.55, cy - r * 0.10, r * 0.20, r * 0.15, CREAM)
    cv.ellipse(cx - r * 0.55, cy - r * 0.10, r * 0.11, r * 0.09, EGG_YOLK)
    # scallion flecks
    for dx, dy in ((0.30, 0.10), (0.55, 0.02), (-0.05, -0.12), (0.15, 0.14)):
        cv.circle(cx + dx * r, cy + dy * r, r * 0.055, SCALLION)
    # foot
    cv.rect(cx - r * 0.34, cy + r * 0.70, r * 0.68, r * 0.12, colour)
    cv.rect(cx - r * 0.34, cy + r * 0.70, r * 0.68, 4, INK)


def draw_arm(cv, p0, p1, p2, p3, width=46):
    """One octopus arm: ink under-stroke, coral body, pale suckers."""
    cv.bezier(p0, p1, p2, p3, width + 9, INK, taper=0.42)
    pts = cv.bezier(p0, p1, p2, p3, width, OCTO, taper=0.42)
    for i in range(6, 40, 5):
        x, y = pts[i]
        r = width / 2 * (1 - 0.58 * i / 40)
        cv.circle(x, y + r * 0.42, max(3.5, r * 0.30), SUCKER)
    return pts[-1]


def scene(cv):
    # --- wall: warm vertical gradient with tile lines ---------------------
    for y in range(SIZE):
        t = y / SIZE
        col = tuple(int(WALL_TOP[i] + (WALL_LOW[i] - WALL_TOP[i]) * t)
                    for i in range(3))
        cv.rect(0, y, SIZE, 1, col)
    for x in range(64, SIZE, 128):
        cv.rect(x, 0, 3, 760, WALL_LINE, alpha=90)
    for y in range(96, 760, 128):
        cv.rect(0, y, SIZE, 3, WALL_LINE, alpha=90)

    # --- hanging lanterns --------------------------------------------------
    for lx, ly in ((150, 108), (512, 76), (874, 108)):
        cv.rect(lx - 2, 0, 4, ly - 52, INK)
        cv.circle(lx, ly, 86, LANTERN_GLOW, alpha=70)
        cv.ellipse(lx, ly, 56, 62, LANTERN)
        for k in (-34, -17, 0, 17, 34):
            cv.ring(lx, ly, 56 - abs(k) * 0.55, 62, 3, RED_DARK, alpha=160)
        cv.rect(lx - 20, ly - 68, 40, 12, INK)
        cv.rect(lx - 20, ly + 56, 40, 12, INK)
        cv.circle(lx, ly, 17, CREAM)

    # --- menu boards and shelf --------------------------------------------
    for bx in (52, 838):
        cv.rounded_rect(bx, 226, 134, 168, 10, WOOD_DARK)
        cv.rounded_rect(bx + 10, 236, 114, 148, 8, PAPER)
        for row in range(4):
            cv.rect(bx + 26, 258 + row * 34, 82 - (row % 2) * 26, 9, INK,
                    alpha=200)
            cv.circle(bx + 108, 262 + row * 34, 7, RED)
    cv.rect(52, 470, 190, 12, WOOD_DARK)          # left shelf
    for jx, jc in ((84, BOWL_TEAL), (140, RED), (196, BOWL_BLUE)):
        cv.rounded_rect(jx - 24, 414, 48, 56, 8, jc)
        cv.rect(jx - 24, 414, 48, 10, INK)
    cv.rect(782, 470, 190, 12, WOOD_DARK)         # right shelf
    for jx, jc in ((814, BOWL_BLUE), (870, BOWL_TEAL), (926, RED)):
        cv.rounded_rect(jx - 24, 414, 48, 56, 8, jc)
        cv.rect(jx - 24, 414, 48, 10, INK)

    # --- back counter the chef works behind --------------------------------
    cv.rect(0, 742, SIZE, 282, WOOD)
    for x in range(0, SIZE, 128):
        cv.rect(x, 742, 4, 282, WOOD_DARK, alpha=130)
    cv.rect(0, 742, SIZE, 26, COUNTER_TOP)
    cv.rect(0, 766, SIZE, 5, WOOD_DARK)

    # --- the big broth pot, left -------------------------------------------
    pot_x, pot_y = 232, 612
    cv.polygon([(pot_x - 118, pot_y), (pot_x + 118, pot_y),
                (pot_x + 98, pot_y + 138), (pot_x - 98, pot_y + 138)],
               METAL_DARK)
    cv.polygon([(pot_x - 118, pot_y), (pot_x - 40, pot_y),
                (pot_x - 52, pot_y + 138), (pot_x - 98, pot_y + 138)],
               METAL)
    cv.ring(pot_x, pot_y, 118, 30, 7, INK)
    cv.ellipse(pot_x, pot_y, 112, 27, BROTH)
    for dx, dy in ((-60, 2), (-8, 8), (52, 0), (20, -8)):
        cv.ring(pot_x + dx, pot_y + dy, 26, 8, 6, NOODLE)
    cv.rect(pot_x - 70, pot_y + 140, 140, 16, INK)      # burner
    for fx in range(-52, 60, 26):
        cv.polygon([(pot_x + fx - 10, pot_y + 140),
                    (pot_x + fx + 10, pot_y + 140),
                    (pot_x + fx, pot_y + 112)], LANTERN)
    steam_curl(cv, pot_x - 52, pot_y - 34, 1.25, 170)
    steam_curl(cv, pot_x + 44, pot_y - 30, 1.05, 150)

    # --- chopping board, mid-left on the counter ---------------------------
    cv.rounded_rect(356, 700, 150, 40, 8, WOOD_LIGHT)
    cv.rounded_rect(356, 700, 150, 40, 8, WOOD_LIGHT)
    for i in range(9):
        cv.circle(384 + (i % 5) * 26, 714 + (i // 5) * 14, 7,
                  SCALLION if i % 2 else SCALLION_DARK)
    # scallion stalks waiting their turn
    for i in range(3):
        cv.thick_line([(366, 690 - i * 9), (440, 682 - i * 9)], 8,
                      SCALLION_DARK)

    # --- octopus body --------------------------------------------------------
    body_x, body_y = 540, 452
    # rear arms first (behind the head): ticket spike and brow wipe
    draw_arm(cv, (body_x + 96, body_y - 66), (760, 300), (856, 330),
             (764, 268), 42)                                   # arm 8: tickets
    draw_arm(cv, (body_x - 110, body_y - 40), (356, 300), (392, 210),
             (462, 262), 42)                                   # arm 7: brow

    cv.ellipse(body_x, body_y, 158, 176, OCTO)
    cv.ring(body_x, body_y, 158, 176, 7, INK)
    cv.ellipse(body_x - 52, body_y - 92, 62, 44, OCTO_LIGHT, alpha=170)
    for dx, dy, r in ((-96, -30, 13), (104, -58, 11), (-118, 44, 10),
                      (122, 30, 12)):
        cv.circle(body_x + dx, body_y + dy, r, OCTO_DARK, alpha=150)
    # apron
    cv.polygon([(body_x - 96, body_y + 96), (body_x + 96, body_y + 96),
                (body_x + 122, body_y + 300), (body_x - 122, body_y + 300)],
               CREAM)
    cv.rect(body_x - 96, body_y + 96, 192, 14, RED)
    cv.circle(body_x, body_y + 168, 26, RED)
    cv.circle(body_x, body_y + 168, 15, CREAM)

    # headband with knot tails
    cv.polygon([(body_x - 150, body_y - 96), (body_x + 150, body_y - 96),
                (body_x + 138, body_y - 150), (body_x - 138, body_y - 150)],
               CREAM)
    cv.thick_line([(body_x - 150, body_y - 96), (body_x + 150, body_y - 96)],
                  6, INK)
    cv.thick_line([(body_x - 138, body_y - 150), (body_x + 138, body_y - 150)],
                  6, INK)
    cv.circle(body_x, body_y - 123, 25, RED)
    cv.polygon([(body_x + 148, body_y - 140), (body_x + 208, body_y - 104),
                (body_x + 156, body_y - 84)], CREAM)
    cv.polygon([(body_x + 146, body_y - 112), (body_x + 196, body_y - 62),
                (body_x + 150, body_y - 58)], CREAM)

    # focused face: eyes locked on the pot, brows down, small flat mouth
    for ex in (body_x - 58, body_x + 58):
        cv.ellipse(ex, body_y - 34, 27, 32, CREAM)
        cv.ring(ex, body_y - 34, 27, 32, 5, INK)
        cv.circle(ex - 9, body_y - 26, 12, INK)
        cv.circle(ex - 13, body_y - 31, 4, CREAM)
    cv.thick_line([(body_x - 92, body_y - 82), (body_x - 30, body_y - 66)],
                  11, INK)
    cv.thick_line([(body_x + 92, body_y - 82), (body_x + 30, body_y - 66)],
                  11, INK)
    cv.thick_line([(body_x - 22, body_y + 34), (body_x + 22, body_y + 34)],
                  9, INK)
    for bx in (body_x - 112, body_x + 112):
        cv.ellipse(bx, body_y + 16, 26, 15, OCTO_DARK, alpha=130)
    # sweat drop flying off
    cv.polygon([(body_x - 176, body_y - 128), (body_x - 158, body_y - 96),
                (body_x - 194, body_y - 96)], (140, 200, 236))
    cv.circle(body_x - 176, body_y - 94, 17, (140, 200, 236))

    # cloth in the brow-wiping arm tip
    cv.rounded_rect(424, 238, 70, 46, 12, BOWL_TEAL)
    cv.rect(424, 256, 70, 7, CREAM)

    # ticket spike with order tickets (arm 8's target)
    cv.rect(760, 190, 7, 104, METAL_DARK)
    cv.ellipse(764, 298, 34, 9, METAL_DARK)
    for i, ty in enumerate((202, 230, 256)):
        cv.rounded_rect(722 + (i % 2) * 12, ty, 84, 30, 5, PAPER)
        cv.rect(734 + (i % 2) * 12, ty + 11, 52, 7, INK, alpha=190)

    # --- front arms, each with its job --------------------------------------
    # arm 1: ladling broth from the pot
    draw_arm(cv, (body_x - 138, body_y + 30), (330, 420), (268, 470),
             (252, 540), 46)
    cv.thick_line([(252, 540), (238, 592)], 10, WOOD_DARK)
    cv.ellipse(234, 600, 30, 14, METAL_DARK)
    cv.ellipse(234, 596, 25, 10, BROTH)
    # arm 2: lifting the noodle strainer, dripping
    draw_arm(cv, (body_x - 128, body_y + 104), (352, 560), (330, 520),
             (352, 478), 46)
    cv.thick_line([(352, 478), (322, 524)], 10, WOOD_DARK)
    cv.ellipse(312, 544, 46, 30, METAL)
    cv.ring(312, 544, 46, 30, 5, METAL_DARK)
    cv.ellipse(312, 534, 40, 20, NOODLE)
    for dx in (-26, 0, 26):
        cv.thick_line([(312 + dx, 568), (312 + dx, 596)], 5, BROTH)
    # arm 3: chopping scallions, knife mid-swing
    draw_arm(cv, (body_x - 96, body_y + 168), (470, 640), (452, 664),
             (446, 626), 44)
    cv.polygon([(446, 626), (392, 660), (398, 682), (452, 646)], METAL)
    cv.thick_line([(446, 626), (466, 606)], 13, WOOD_DARK)
    # arm 4: cracking an egg over a bowl on the right of the counter
    draw_arm(cv, (body_x + 140, body_y + 16), (756, 420), (806, 500),
             (792, 576), 46)
    cv.ellipse(768, 582, 24, 18, CREAM)                   # shell halves
    cv.ellipse(816, 582, 24, 18, CREAM)
    cv.ring(768, 582, 24, 18, 4, INK)
    cv.ring(816, 582, 24, 18, 4, INK)
    cv.thick_line([(792, 598), (792, 640)], 9, EGG_YOLK)
    cv.circle(792, 650, 15, EGG_YOLK)
    # arm 5: ringing the service bell
    draw_arm(cv, (body_x + 132, body_y + 108), (730, 580), (712, 630),
             (700, 664), 44)
    for a in (-0.7, 0, 0.7):                              # ring! motion arcs
        cv.ring(700 + int(62 * math.sin(a)), 696 - int(28 * math.cos(a)),
                15, 15, 5, INK, alpha=170)
    # arm 6: handing a finished bowl across the counter, far right
    draw_arm(cv, (body_x + 104, body_y + 176), (730, 700), (846, 742),
             (918, 724), 44)

    # --- bowls on the counter ----------------------------------------------
    draw_bowl(cv, 792, 700, 74, BOWL_BLUE)     # egg lands here
    steam_curl(cv, 792, 648, 0.8, 140)
    draw_bowl(cv, 918, 706, 66, RED)           # the one being handed over
    steam_curl(cv, 918, 656, 0.75, 150)
    draw_bowl(cv, 586, 716, 58, BOWL_TEAL)     # waiting its turn
    steam_curl(cv, 586, 670, 0.7, 130)

    # service bell drawn last on the counter so nothing covers it
    cv.ellipse(700, 706, 42, 32, EGG_YOLK)
    cv.ring(700, 706, 42, 32, 5, INK)
    cv.circle(700, 670, 11, RED)
    cv.rect(652, 732, 96, 12, INK)

    # --- customers at the counter, bottom edge ------------------------------
    # cat, bottom-left, paws up, eyes on its bowl
    cv.ellipse(150, 1010, 128, 120, CAT)
    cv.polygon([(62, 946), (84, 856), (140, 918)], CAT)
    cv.polygon([(238, 946), (216, 856), (160, 918)], CAT)
    cv.polygon([(80, 928), (92, 880), (122, 916)], RABBIT_PINK)
    cv.polygon([(220, 928), (208, 880), (178, 916)], RABBIT_PINK)
    cv.ellipse(150, 922, 52, 30, CAT_MARK, alpha=200)
    for ex in (104, 196):
        cv.circle(ex, 962, 11, INK)
        cv.circle(ex - 4, 958, 4, CREAM)
    cv.polygon([(140, 986), (160, 986), (150, 998)], RABBIT_PINK)
    for s in (-1, 1):
        for k in range(3):
            cv.thick_line([(150 + s * 44, 982 + k * 12),
                           (150 + s * 118, 972 + k * 16)], 4, INK, alpha=170)
    cv.circle(268, 856, 34, CAT)               # raised paw
    cv.circle(268, 856, 15, RABBIT_PINK)
    draw_bowl(cv, 150, 872, 54, RED)
    steam_curl(cv, 150, 828, 0.6, 130)

    # rabbit, bottom-center, ears up, slurping a noodle strand
    cv.ellipse(512, 1024, 118, 112, RABBIT)
    for ex, tilt in ((462, -26), (562, 26)):
        cv.ellipse(ex, 856, 30, 96, RABBIT)
        cv.ellipse(ex + tilt // 3, 862, 15, 70, RABBIT_PINK)
    for ex in (472, 552):
        cv.circle(ex, 968, 10, INK)
        cv.circle(ex - 3, 964, 3, CREAM)
    cv.ellipse(512, 992, 12, 8, RABBIT_PINK)
    draw_bowl(cv, 512, 884, 62, BOWL_BLUE)
    cv.thick_line([(512, 872), (506, 932), (512, 986)], 8, NOODLE)
    steam_curl(cv, 470, 806, 0.6, 120)
    steam_curl(cv, 556, 806, 0.6, 120)

    # frog, bottom-right, reaching for the bowl being handed over
    cv.ellipse(884, 1020, 124, 108, FROG)
    for ex in (826, 942):
        cv.circle(ex, 934, 30, FROG)
        cv.circle(ex, 930, 19, CREAM)
        cv.circle(ex, 926, 9, INK)
        cv.circle(ex - 3, 922, 3, CREAM)
    cv.ring(884, 986, 52, 26, 6, FROG_DARK)
    cv.ellipse(884, 1010, 66, 34, (226, 244, 196))
    cv.thick_line([(800, 972), (872, 792)], 30, FROG, taper=0.7)
    cv.circle(876, 784, 22, FROG)
    for fx in (-16, 0, 16):
        cv.circle(876 + fx, 764, 9, FROG)


def write_png(cv, path):
    """Box-downscale the supersampled buffer and write a PNG by hand."""
    raw = bytearray()
    for y in range(SIZE):
        raw.append(0)                              # filter: none
        for x in range(SIZE):
            acc = [0, 0, 0]
            for dy in range(SS):
                base = ((y * SS + dy) * W + x * SS) * 3
                for dx in range(SS):
                    i = base + dx * 3
                    acc[0] += cv.buf[i]
                    acc[1] += cv.buf[i + 1]
                    acc[2] += cv.buf[i + 2]
            n = SS * SS
            raw += bytes((acc[0] // n, acc[1] // n, acc[2] // n))

    def chunk(kind, data):
        body = kind + data
        return (struct.pack(">I", len(data)) + body
                + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)
    return len(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    cv = Canvas()
    scene(cv)
    path = os.path.join(out_dir, "entry.png")
    size = write_png(cv, path)
    print(f"wrote {path} ({SIZE}x{SIZE}, {size} bytes)")


if __name__ == "__main__":
    main()
