#!/usr/bin/env python3
"""The Cat Is Innocent: a prim orange tabby, a pink paw, and a cake crime.

Pure-stdlib deterministic renderer. Bold flat shapes are rasterised at 2x
and box-downsampled to 1024x1024, then written as a PNG with zlib+struct.
"""
import math
import os
import struct
import zlib

S = 2                 # supersample factor
W = 1024
SW = W * S

# palette
CREAM = (255, 243, 214)
WALL_DOT = (250, 226, 178)
FLOOR = (216, 142, 74)
FLOOR_LINE = (188, 112, 52)
RUG = (38, 150, 148)
RUG_EDGE = (24, 116, 118)
ORANGE = (245, 154, 35)
ORANGE_D = (214, 110, 18)
CREAM_FUR = (255, 232, 190)
INK = (74, 42, 20)
PINK = (255, 79, 163)
PINK_D = (232, 45, 130)
PINK_L = (255, 158, 203)
CHOC = (106, 58, 34)
VANILLA = (255, 214, 140)
GREY = (176, 190, 198)
GREY_D = (128, 146, 156)
RED = (224, 42, 58)
YELLOW = (255, 201, 40)
WHITE = (255, 255, 255)
TEAL_C = (45, 190, 200)
PURPLE = (150, 90, 220)


class Canvas:
    def __init__(self):
        self.px = bytearray(SW * SW * 3)

    def _set(self, x, y, c):
        i = (y * SW + x) * 3
        self.px[i:i + 3] = bytes(c)

    def rect(self, x0, y0, x1, y1, c):
        x0, y0, x1, y1 = int(x0 * S), int(y0 * S), int(x1 * S), int(y1 * S)
        row = bytes(c) * (x1 - x0)
        for y in range(max(0, y0), min(SW, y1)):
            i = (y * SW + max(0, x0)) * 3
            self.px[i:i + len(row)] = row

    def ellipse(self, cx, cy, rx, ry, c, rot=0.0):
        cx, cy, rx, ry = cx * S, cy * S, rx * S, ry * S
        r = max(rx, ry)
        ca, sa = math.cos(rot), math.sin(rot)
        for y in range(int(cy - r), int(cy + r) + 1):
            if y < 0 or y >= SW:
                continue
            dy = y - cy
            for x in range(int(cx - r), int(cx + r) + 1):
                if x < 0 or x >= SW:
                    continue
                dx = x - cx
                u = dx * ca + dy * sa
                v = -dx * sa + dy * ca
                if (u / rx) ** 2 + (v / ry) ** 2 <= 1.0:
                    self._set(x, y, c)

    def polygon(self, pts, c):
        pts = [(x * S, y * S) for x, y in pts]
        ys = [p[1] for p in pts]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            if y < 0 or y >= SW:
                continue
            nodes = []
            for i in range(len(pts)):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % len(pts)]
                if (y1 <= y < y2) or (y2 <= y < y1):
                    nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
            nodes.sort()
            for i in range(0, len(nodes) - 1, 2):
                x0 = max(0, int(nodes[i]))
                x1 = min(SW - 1, int(nodes[i + 1]))
                if x1 >= x0:
                    j = (y * SW + x0) * 3
                    self.px[j:j + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)

    def capsule(self, x1, y1, x2, y2, r, c):
        x1, y1, x2, y2, r = x1 * S, y1 * S, x2 * S, y2 * S, r * S
        dx, dy = x2 - x1, y2 - y1
        ll = dx * dx + dy * dy or 1.0
        for y in range(int(min(y1, y2) - r), int(max(y1, y2) + r) + 1):
            if y < 0 or y >= SW:
                continue
            for x in range(int(min(x1, x2) - r), int(max(x1, x2) + r) + 1):
                if x < 0 or x >= SW:
                    continue
                t = max(0.0, min(1.0, ((x - x1) * dx + (y - y1) * dy) / ll))
                px, py = x1 + t * dx, y1 + t * dy
                if (x - px) ** 2 + (y - py) ** 2 <= r * r:
                    self._set(x, y, c)

    def arc(self, cx, cy, rx, ry, a0, a1, r, c, steps=40):
        prev = None
        for i in range(steps + 1):
            a = a0 + (a1 - a0) * i / steps
            p = (cx + rx * math.cos(a), cy + ry * math.sin(a))
            if prev:
                self.capsule(prev[0], prev[1], p[0], p[1], r, c)
            prev = p


def pawprint(cv, cx, cy, scale, rot):
    """One bold pink pawprint: pad plus three toes, rotated as a group."""
    ca, sa = math.cos(rot), math.sin(rot)

    def place(dx, dy):
        return (cx + (dx * ca - dy * sa) * scale,
                cy + (dx * sa + dy * ca) * scale)

    x, y = place(0, 10)
    cv.ellipse(x, y, 25 * scale, 19 * scale, PINK, rot)
    for dx, dy in ((-27, -14), (0, -24), (27, -14)):
        x, y = place(dx, dy)
        cv.ellipse(x, y, 11 * scale, 14 * scale, PINK, rot)


def candle(cv, x, y, tilt, body):
    """A striped birthday candle with a flame; (x, y) is its base."""
    dx, dy = math.sin(tilt), -math.cos(tilt)
    top = (x + dx * 92, y + dy * 92)
    cv.capsule(x, y, top[0], top[1], 13, body)
    for t in (0.25, 0.55, 0.85):
        px, py = x + dx * 92 * t, y + dy * 92 * t
        cv.capsule(px - 11, py + 4, px + 11, py - 4, 5, WHITE)
    fx, fy = top[0] + dx * 26, top[1] + dy * 26
    cv.ellipse(fx, fy, 15, 26, YELLOW, tilt)
    cv.ellipse(fx, fy + 8, 7, 13, (255, 140, 30), tilt)


def draw():
    cv = Canvas()
    # room
    cv.rect(0, 0, 1024, 712, CREAM)
    for gx in range(70, 1024, 150):
        for gy in range(70, 700, 150):
            cv.ellipse(gx + (40 if (gy // 150) % 2 else 0), gy, 9, 9, WALL_DOT)
    cv.rect(0, 700, 1024, 1024, FLOOR)
    cv.rect(0, 688, 1024, 716, WHITE)
    for fy in (790, 880, 970):
        cv.rect(0, fy, 1024, fy + 7, FLOOR_LINE)
    for fx, fy in ((180, 716), (560, 716), (880, 716), (360, 797),
                   (760, 797), (120, 887), (640, 887), (940, 887)):
        cv.rect(fx, fy, fx + 7, fy + 74, FLOOR_LINE)
    # rug under the suspect
    cv.ellipse(400, 892, 370, 112, RUG_EDGE)
    cv.ellipse(400, 886, 352, 102, RUG)

    # ---- the smashed cake, right ----
    cv.ellipse(812, 906, 215, 62, (176, 96, 44))          # shadow
    # tipped cake stand, fallen to the left of the cake
    cv.capsule(648, 852, 716, 790, 13, GREY_D)
    cv.ellipse(640, 860, 62, 20, GREY, -0.7)
    cv.ellipse(728, 782, 96, 26, GREY, -0.45)
    cv.ellipse(728, 778, 96, 22, (205, 218, 226), -0.45)
    # frosting splat
    for cx, cy, rx, ry in ((812, 862, 205, 66), (668, 884, 74, 34),
                            (948, 842, 66, 36), (760, 916, 96, 34),
                            (892, 914, 82, 30)):
        cv.ellipse(cx, cy, rx, ry, PINK)
    for cx, cy, rx, ry in ((812, 850, 150, 44), (700, 872, 46, 22)):
        cv.ellipse(cx, cy, rx, ry, PINK_L)
    # leaning cake body: layers sliding off each other
    cv.polygon([(700, 852), (928, 812), (940, 742), (712, 786)], CHOC)
    cv.polygon([(712, 786), (940, 742), (946, 700), (718, 746)], VANILLA)
    cv.polygon([(718, 746), (946, 700), (930, 648), (736, 692)], PINK)
    cv.ellipse(832, 668, 104, 34, PINK_L, -0.24)
    for cx, cy in ((762, 700), (826, 682), (892, 664)):   # drips
        cv.ellipse(cx, cy + 26, 17, 34, PINK)
    for cx, cy in ((748, 676), (838, 652), (908, 640), (700, 856),
                   (962, 868), (806, 902)):                # cherries
        cv.ellipse(cx, cy, 19, 19, RED)
        cv.ellipse(cx - 6, cy - 7, 6, 6, (255, 150, 150))
    sprinkles = ((730, 730, TEAL_C), (800, 712, YELLOW), (880, 694, PURPLE),
                 (760, 884, WHITE), (880, 886, TEAL_C), (700, 838, YELLOW),
                 (936, 820, WHITE), (828, 928, PURPLE))
    for cx, cy, c in sprinkles:
        cv.capsule(cx - 13, cy + 6, cx + 13, cy - 6, 6, c)
    candle(cv, 786, 668, -0.5, TEAL_C)                    # candle 1, leaning
    candle(cv, 902, 640, 0.65, PURPLE)                    # candle 2, toppling

    # ---- the innocent cat ----
    cv.ellipse(368, 916, 252, 56, (20, 104, 106))         # rug shadow
    # tail curled primly around the base
    cv.arc(368, 742, 238, 196, 0.35, 2.75, 34, INK)
    cv.arc(368, 742, 238, 196, 0.35, 2.75, 27, ORANGE)
    for a in (0.8, 1.25, 1.7, 2.15):
        x = 368 + 238 * math.cos(a)
        y = 742 + 196 * math.sin(a)
        cv.capsule(x, y - 24, x, y + 24, 10, ORANGE_D)
    tx = 368 + 238 * math.cos(2.75)
    ty = 742 + 196 * math.sin(2.75)
    cv.ellipse(tx, ty, 34, 30, CREAM_FUR)
    # body
    cv.ellipse(368, 668, 198, 252, INK)
    cv.ellipse(368, 668, 190, 244, ORANGE)
    cv.ellipse(368, 724, 112, 168, CREAM_FUR)             # belly
    for sx, sy in ((212, 620), (524, 620), (222, 716), (514, 716)):
        cv.capsule(sx - 26, sy, sx + 26, sy + 12, 11, ORANGE_D)
    # front legs, paws neatly together
    cv.capsule(310, 700, 310, 884, 40, ORANGE)
    cv.capsule(426, 700, 426, 884, 40, ORANGE)
    cv.ellipse(310, 902, 52, 34, INK)
    cv.ellipse(310, 900, 47, 30, CREAM_FUR)               # clean paw
    for tx2 in (292, 310, 328):
        cv.capsule(tx2, 884, tx2, 908, 4, INK)
    cv.ellipse(426, 902, 54, 36, INK)
    cv.ellipse(426, 900, 49, 32, PINK)                    # THE pink paw
    for dx, dy in ((-30, 18), (0, 28), (32, 16)):
        cv.ellipse(426 + dx, 900 + dy, 13, 18, PINK)
    cv.ellipse(410, 888, 16, 10, PINK_L)
    # ears
    cv.polygon([(222, 300), (248, 118), (352, 228)], INK)
    cv.polygon([(514, 300), (488, 118), (384, 228)], INK)
    cv.polygon([(236, 288), (258, 142), (340, 230)], ORANGE)
    cv.polygon([(500, 288), (478, 142), (396, 230)], ORANGE)
    cv.polygon([(258, 262), (270, 176), (322, 228)], PINK_L)
    cv.polygon([(478, 262), (466, 176), (414, 228)], PINK_L)
    # head
    cv.ellipse(368, 372, 188, 180, INK)
    cv.ellipse(368, 372, 180, 172, ORANGE)
    for sx in (316, 368, 420):                            # forehead stripes
        cv.capsule(sx, 216, sx, 268, 11, ORANGE_D)
    cv.ellipse(368, 452, 104, 72, CREAM_FUR)              # muzzle
    # huge innocent eyes, glancing up and away from the cake
    for ex in (296, 440):
        cv.ellipse(ex, 368, 54, 68, WHITE)
        cv.ellipse(ex - 20, 338, 27, 34, INK)
        cv.ellipse(ex - 29, 324, 10, 13, WHITE)
        cv.ellipse(ex - 12, 352, 5, 6, WHITE)
    cv.arc(296, 300, 52, 30, 3.5, 5.9, 7, INK)            # raised brows
    cv.arc(440, 300, 52, 30, 3.5, 5.9, 7, INK)
    cv.polygon([(352, 428), (384, 428), (368, 450)], PINK_D)   # nose
    cv.arc(350, 452, 18, 14, 0.2, 2.6, 5, INK)            # tiny mouth
    cv.arc(386, 452, 18, 14, 0.5, 2.9, 5, INK)
    for wy, tilt in ((438, -14), (462, 2), (486, 18)):   # whiskers
        cv.capsule(272, wy, 168, wy + tilt, 4, INK)
        cv.capsule(464, wy, 568, wy + tilt, 4, INK)
    cv.ellipse(238, 452, 30, 18, (255, 178, 140))         # blush
    # frosting smear on the cheek facing the cake
    for cx, cy, rx, ry in ((506, 440, 34, 24), (528, 462, 22, 30),
                           (488, 466, 18, 14)):
        cv.ellipse(cx, cy, rx, ry, PINK)
    cv.ellipse(500, 432, 13, 8, PINK_L)
    # candle 3: stuck, still lit, on top of her head
    cv.ellipse(368, 206, 58, 24, PINK)
    cv.ellipse(340, 222, 15, 26, PINK)
    cv.ellipse(398, 220, 13, 22, PINK)
    candle(cv, 368, 208, 0.06, PINK_D)
    # ---- pawprint trail in the foreground: smashed cake -> pink paw ----
    # drawn last so nothing covers the clue; toes point back at the cake
    trail = ((664, 934, 1.3, -0.35), (580, 954, 1.25, 0.15),
             (498, 934, 1.2, -0.2))
    for cx, cy, sc, rot in trail:
        pawprint(cv, cx, cy, sc, rot)
    return cv


def to_png(cv):
    # box-downsample 2x2
    raw = bytearray()
    px = cv.px
    for y in range(W):
        raw.append(0)
        r0 = (2 * y) * SW * 3
        r1 = (2 * y + 1) * SW * 3
        for x in range(W):
            i0 = r0 + 6 * x
            i1 = r1 + 6 * x
            for ch in range(3):
                raw.append((px[i0 + ch] + px[i0 + 3 + ch] +
                            px[i1 + ch] + px[i1 + 3 + ch] + 2) // 4)

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data +
                struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, W, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) +
            chunk(b"IEND", b""))


def main():
    data = to_png(draw())
    try:
        os.makedirs("/output", exist_ok=True)
        with open("/output/entry.png", "wb") as f:
            f.write(data)
    except OSError:
        with open("entry.png", "wb") as f:
            f.write(data)


if __name__ == "__main__":
    main()
