"""Wordless snack heist: a proud guard dog boosts a raccoon to the counter.

Pure standard library. A tiny raster canvas draws flat cartoon shapes and
writes a 1024x1024 PNG to /output/entry.png. No lettering anywhere.
Revision: kept the single readable frame and verified the local PNG output.
"""

import math
import os
import struct
import zlib

W = H = 1024
INK = (58, 40, 32)
CREAM = (250, 238, 205)
WALL = (246, 226, 178)
FLOOR = (196, 138, 88)
TEAL = (64, 145, 140)
TEAL_DARK = (42, 105, 104)
GOLD = (232, 164, 76)
GOLD_DARK = (198, 124, 52)
BELLY = (255, 240, 205)
BROWN = (128, 78, 44)
RED = (214, 64, 64)
PINK = (244, 130, 145)
GREY = (128, 132, 140)
GREY_DARK = (82, 86, 96)
WHITE = (255, 252, 244)
COOKIE = (196, 132, 70)
CHOC = (96, 58, 34)
NIGHT = (52, 68, 110)
YELLOW = (250, 205, 80)
GREEN = (110, 184, 96)
PURPLE = (150, 104, 190)


class Canvas:
    def __init__(self):
        self.px = bytearray(W * H * 3)

    def set(self, x, y, color):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x0, y0, x1, y1, color):
        for y in range(max(0, y0), min(H, y1)):
            row = y * W * 3
            for x in range(max(0, x0), min(W, x1)):
                i = row + x * 3
                self.px[i:i + 3] = bytes(color)

    def ellipse(self, cx, cy, rx, ry, color, outline=0):
        if outline:
            self.ellipse(cx, cy, rx + outline, ry + outline, INK)
        for y in range(int(cy - ry), int(cy + ry) + 1):
            for x in range(int(cx - rx), int(cx + rx) + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                    self.set(x, y, color)

    def circle(self, cx, cy, r, color, outline=0):
        self.ellipse(cx, cy, r, r, color, outline)

    def polygon(self, points, color, outline=0):
        xs = [p[0] for p in points]
        ys = [p[1] for p in points]
        for y in range(int(min(ys)), int(max(ys)) + 1):
            for x in range(int(min(xs)), int(max(xs)) + 1):
                inside = False
                j = len(points) - 1
                for i in range(len(points)):
                    xi, yi = points[i]
                    xj, yj = points[j]
                    if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
                        inside = not inside
                    j = i
                if inside:
                    self.set(x, y, color)
        if outline:
            for i in range(len(points)):
                self.line(points[i], points[(i + 1) % len(points)], outline, INK)

    def line(self, a, b, width, color):
        x0, y0 = a
        x1, y1 = b
        pad = width
        dx, dy = x1 - x0, y1 - y0
        length2 = dx * dx + dy * dy or 1
        for y in range(int(min(y0, y1) - pad), int(max(y0, y1) + pad) + 1):
            for x in range(int(min(x0, x1) - pad), int(max(x0, x1) + pad) + 1):
                t = max(0.0, min(1.0, ((x - x0) * dx + (y - y0) * dy) / length2))
                if math.hypot(x - (x0 + t * dx), y - (y0 + t * dy)) <= width / 2:
                    self.set(x, y, color)

    def arc(self, cx, cy, rx, ry, start, end, width, color):
        steps = 60
        prev = None
        for i in range(steps + 1):
            a = math.radians(start + (end - start) * i / steps)
            point = (cx + rx * math.cos(a), cy + ry * math.sin(a))
            if prev:
                self.line(prev, point, width, color)
            prev = point

    def heart(self, cx, cy, size, color):
        self.circle(cx - size * 0.45, cy - size * 0.25, size * 0.5, color)
        self.circle(cx + size * 0.45, cy - size * 0.25, size * 0.5, color)
        self.polygon([(cx - size * 0.9, cy), (cx + size * 0.9, cy),
                      (cx, cy + size * 1.1)], color)

    def star(self, cx, cy, r, color):
        points = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5
            rad = r if i % 2 == 0 else r * 0.45
            points.append((cx + rad * math.cos(a), cy + rad * math.sin(a)))
        self.polygon(points, color, outline=5)

    def cookie(self, cx, cy, r):
        self.circle(cx, cy, r, COOKIE, outline=5)
        for dx, dy in [(-0.4, -0.3), (0.25, -0.45), (0.45, 0.25),
                       (-0.2, 0.4), (0.05, 0.0)]:
            self.circle(cx + dx * r, cy + dy * r, max(4, r * 0.16), CHOC)

    def save_png(self, path):
        raw = bytearray()
        for y in range(H):
            raw.append(0)
            raw += self.px[y * W * 3:(y + 1) * W * 3]

        def chunk(kind, data):
            body = kind + data
            return (struct.pack(">I", len(data)) + body
                    + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF))

        png = b"\x89PNG\r\n\x1a\n"
        png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
        png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
        png += chunk(b"IEND", b"")
        with open(path, "wb") as handle:
            handle.write(png)
        return len(png)


def draw():
    c = Canvas()
    # Kitchen: wall, night window, floor.
    c.rect(0, 0, W, H, WALL)
    for x in range(0, W, 128):
        c.line((x, 0), (x, 820), 3, (236, 208, 155))
    for y in range(0, 820, 128):
        c.line((0, y), (W, y), 3, (236, 208, 155))
    c.rect(0, 820, W, H, FLOOR)
    for x in range(-200, W, 180):
        c.line((x, 1024), (x + 120, 820), 5, (170, 112, 66))
    c.rect(48, 52, 268, 300, NIGHT)
    c.rect(48, 52, 268, 300, NIGHT)
    for x0, y0, x1, y1 in [(48, 52, 268, 68), (48, 284, 268, 300),
                           (48, 52, 64, 300), (252, 52, 268, 300),
                           (150, 52, 166, 300)]:
        c.rect(x0, y0, x1, y1, BROWN)
    c.circle(214, 112, 34, YELLOW)
    c.circle(196, 100, 30, NIGHT)
    for sx, sy in [(92, 96), (118, 190), (84, 246), (220, 226)]:
        c.star(sx, sy, 11, WHITE)

    # Counter on the right, piled with snacks.
    c.rect(548, 452, 1006, 492, BROWN)
    c.rect(566, 492, 988, 848, TEAL)
    for x in (700, 844):
        c.line((x, 492), (x, 848), 7, TEAL_DARK)
    c.line((566, 668), (988, 668), 7, TEAL_DARK)
    for hx, hy in [(640, 560), (780, 560), (920, 560), (640, 740), (920, 740)]:
        c.line((hx - 34, hy), (hx + 34, hy), 11, YELLOW)
    # Cookie jar, lid tipped off beside it.
    c.ellipse(872, 386, 82, 72, (205, 232, 238), outline=7)
    c.cookie(838, 398, 34)
    c.cookie(898, 372, 38)
    c.cookie(876, 424, 30)
    c.ellipse(872, 318, 88, 24, (225, 243, 247), outline=6)
    c.ellipse(986, 448, 42, 16, RED, outline=5)
    # Cupcakes, cheese and a snack sack on the counter.
    for cx, frosting in [(612, PINK), (668, PURPLE)]:
        c.polygon([(cx - 34, 452), (cx + 34, 452), (cx + 24, 402),
                   (cx - 24, 402)], (240, 190, 110), outline=5)
        c.ellipse(cx, 398, 40, 26, frosting, outline=5)
        c.circle(cx, 372, 11, RED, outline=4)
    c.polygon([(724, 452), (806, 452), (806, 404)], YELLOW, outline=6)
    for hx, hy, hr in [(770, 434, 12), (788, 420, 8), (748, 444, 7)]:
        c.circle(hx, hy, hr, (232, 178, 62))
    c.polygon([(930, 452), (1000, 452), (988, 356), (944, 356)],
              (168, 118, 76), outline=6)
    c.cookie(952, 350, 26)
    c.cookie(990, 338, 22)

    # The guard dog: hind legs, huge grin, one paw boosting the thief.
    c.arc(150, 660, 105, 150, 120, 235, 16, GOLD_DARK)  # wagging tail
    c.arc(118, 640, 118, 168, 125, 225, 8, INK)
    c.ellipse(348, 618, 168, 238, GOLD, outline=8)      # body
    c.ellipse(348, 668, 104, 168, BELLY)
    c.ellipse(252, 872, 92, 42, GOLD, outline=7)        # hind feet
    c.ellipse(452, 872, 92, 42, GOLD, outline=7)
    for tx in (208, 252, 296, 408, 452, 496):
        c.line((tx, 848), (tx, 884), 6, INK)
    c.line((452, 560), (606, 470), 62, GOLD)            # boosting arm
    c.line((452, 560), (606, 470), 70, INK)
    c.line((452, 560), (606, 470), 56, GOLD)
    c.ellipse(618, 462, 48, 34, GOLD, outline=7)        # boosting paw
    c.line((218, 566), (128, 486), 58, GOLD)            # thumbs-up arm
    c.line((218, 566), (128, 486), 66, INK)
    c.line((218, 566), (128, 486), 52, GOLD)
    c.circle(118, 472, 42, GOLD, outline=7)
    c.line((118, 448), (118, 392), 34, GOLD)            # thumb
    c.line((118, 448), (118, 392), 40, INK)
    c.line((118, 448), (118, 392), 30, GOLD)
    c.circle(118, 388, 21, GOLD, outline=6)
    # Head: floppy ears, beaming face, guard collar with a star tag.
    c.ellipse(218, 330, 58, 132, BROWN, outline=7)
    c.ellipse(482, 330, 58, 132, BROWN, outline=7)
    c.circle(350, 316, 152, GOLD, outline=8)
    c.ellipse(350, 392, 96, 68, BELLY, outline=6)
    c.ellipse(350, 356, 38, 27, INK)
    c.ellipse(338, 346, 12, 8, WHITE)
    c.arc(350, 392, 74, 52, 18, 162, 11, INK)           # huge grin
    c.ellipse(350, 452, 34, 44, PINK, outline=6)        # tongue
    c.line((350, 424), (350, 478), 6, (205, 96, 112))
    for ex in (286, 414):                               # shiny proud eyes
        c.circle(ex, 292, 25, WHITE, outline=6)
        c.circle(ex + 6, 296, 13, INK)
        c.circle(ex + 10, 290, 5, WHITE)
        c.arc(ex, 252, 34, 20, 200, 340, 9, INK)        # raised brows
    c.circle(252, 368, 24, (244, 170, 130))             # cheeks
    c.circle(448, 368, 24, (244, 170, 130))
    c.polygon([(248, 452), (452, 452), (438, 506), (262, 506)], RED, outline=7)
    c.star(350, 528, 34, YELLOW)

    # The raccoon thief, standing on the dog's paw at the counter edge.
    c.arc(742, 392, 92, 62, -35, 130, 34, GREY_DARK)    # striped tail
    for a in (0, 42, 84):
        rad = math.radians(a)
        c.line((742 + 62 * math.cos(rad), 392 + 40 * math.sin(rad)),
               (742 + 112 * math.cos(rad), 392 + 76 * math.sin(rad)), 13, INK)
    c.ellipse(688, 368, 66, 82, GREY, outline=7)        # body
    c.ellipse(688, 398, 40, 52, WHITE)
    c.line((668, 438), (632, 468), 30, GREY_DARK)       # foot on dog paw
    c.line((712, 440), (736, 452), 30, GREY_DARK)
    c.line((736, 340), (812, 330), 30, GREY)            # reaching arm
    c.line((736, 340), (812, 330), 36, INK)
    c.line((736, 340), (812, 330), 26, GREY)
    c.cookie(824, 326, 27)                              # cookie in paw
    c.polygon([(640, 238), (618, 178), (672, 206)], GREY, outline=6)
    c.polygon([(736, 238), (758, 178), (704, 206)], GREY, outline=6)
    c.circle(688, 268, 72, GREY, outline=7)             # head
    c.ellipse(688, 262, 70, 34, INK)                    # mask
    for ex in (662, 714):
        c.circle(ex, 260, 15, WHITE)
        c.circle(ex + 4, 262, 8, INK)
        c.circle(ex + 7, 258, 3, WHITE)
    c.ellipse(688, 306, 40, 30, WHITE, outline=5)
    c.ellipse(688, 294, 15, 11, INK)
    c.circle(642, 312, 24, GREY, outline=5)             # stuffed cheeks
    c.circle(734, 312, 24, GREY, outline=5)
    c.cookie(688, 330, 24)                              # cookie in mouth

    # Crumbs, hearts and sparkles sell the friendship, still wordless.
    for hx, hy, hs in [(540, 210, 30), (610, 140, 22), (492, 128, 18)]:
        c.heart(hx, hy, hs, PINK)
    for sx, sy in [(560, 330), (790, 180), (940, 250), (150, 760)]:
        c.star(sx, sy, 18, YELLOW)
    for cx, cy in [(586, 520), (640, 548), (706, 516), (520, 880), (770, 890)]:
        c.circle(cx, cy, 8, COOKIE)
    return c


def main():
    canvas = draw()
    for folder in ("/output", "output"):
        try:
            os.makedirs(folder, exist_ok=True)
            path = os.path.join(folder, "entry.png")
            size = canvas.save_png(path)
            break
        except OSError:
            continue
    print(path, size, "bytes", W, "x", H)


if __name__ == "__main__":
    main()
