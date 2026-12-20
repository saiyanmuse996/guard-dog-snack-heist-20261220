"""The world's worst guard dog, caught helping the snack thief.

One wordless kitchen scene, painted with flat shapes only:
a proud golden dog boosts a raccoon onto the counter, gives a
thumbs-up, and watches the cookie jar get raided under moonlight.
Standard library only; writes a 1024x1024 PNG, no lettering.
"""

import math, os, struct, zlib

SIZE = 1024
INK = (64, 42, 34)
WALL = (247, 229, 190)
WALL_SHADE = (238, 211, 164)
FLOOR = (190, 132, 84)
FLOOR_LINE = (164, 108, 66)
TEAL = (58, 138, 134)
TEAL_DEEP = (38, 102, 102)
COUNTER = (250, 241, 218)
GOLD = (233, 166, 78)
GOLD_DEEP = (199, 124, 50)
CREAM = (255, 241, 208)
NOSE = (74, 48, 42)
COLLAR = (205, 58, 58)
TONGUE = (242, 126, 142)
RACCOON = (132, 136, 146)
RACCOON_DEEP = (84, 88, 100)
MASK = (58, 58, 70)
GLASS = (196, 228, 232)
COOKIE = (206, 150, 84)
CHIP = (102, 62, 36)
NIGHT = (48, 64, 112)
MOON = (252, 232, 160)
HEART = (226, 84, 96)
WHITE = (255, 253, 246)
RUG = (176, 84, 84)


class Sketch:
    """Tiny RGB raster with the handful of shapes this scene needs."""

    def __init__(self):
        self.pixels = bytearray(SIZE * SIZE * 3)

    def put(self, x, y, colour):
        if 0 <= x < SIZE and 0 <= y < SIZE:
            spot = (y * SIZE + x) * 3
            self.pixels[spot:spot + 3] = bytes(colour)

    def box(self, left, top, right, bottom, colour):
        for yy in range(max(0, top), min(SIZE, bottom)):
            start = (yy * SIZE + max(0, left)) * 3
            row = bytes(colour) * (min(SIZE, right) - max(0, left))
            self.pixels[start:start + len(row)] = row

    def oval(self, cx, cy, rx, ry, colour, rim=0):
        if rim:
            self.oval(cx, cy, rx + rim, ry + rim, INK)
        for yy in range(int(cy - ry), int(cy + ry) + 1):
            for xx in range(int(cx - rx), int(cx + rx) + 1):
                if ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1:
                    self.put(xx, yy, colour)

    def disc(self, cx, cy, radius, colour, rim=0):
        self.oval(cx, cy, radius, radius, colour, rim)

    def poly(self, corners, colour, rim=0):
        xs = [c[0] for c in corners]
        ys = [c[1] for c in corners]
        for yy in range(int(min(ys)), int(max(ys)) + 1):
            for xx in range(int(min(xs)), int(max(xs)) + 1):
                inside = False
                prev = corners[-1]
                for corner in corners:
                    xi, yi = corner
                    xj, yj = prev
                    if (yi > yy) != (yj > yy):
                        cross = (xj - xi) * (yy - yi) / (yj - yi) + xi
                        if xx < cross:
                            inside = not inside
                    prev = corner
                if inside:
                    self.put(xx, yy, colour)
        if rim:
            ring = corners + corners[:1]
            for a, b in zip(ring, ring[1:]):
                self.stroke(a, b, rim, INK)

    def stroke(self, a, b, width, colour):
        span_x, span_y = b[0] - a[0], b[1] - a[1]
        length_sq = span_x * span_x + span_y * span_y or 1
        pad = width
        for yy in range(int(min(a[1], b[1]) - pad), int(max(a[1], b[1]) + pad) + 1):
            for xx in range(int(min(a[0], b[0]) - pad), int(max(a[0], b[0]) + pad) + 1):
                t = ((xx - a[0]) * span_x + (yy - a[1]) * span_y) / length_sq
                t = max(0.0, min(1.0, t))
                near_x, near_y = a[0] + t * span_x, a[1] + t * span_y
                if math.hypot(xx - near_x, yy - near_y) <= width / 2:
                    self.put(xx, yy, colour)

    def curve(self, cx, cy, rx, ry, begin, finish, width, colour):
        last = None
        for step in range(49):
            angle = math.radians(begin + (finish - begin) * step / 48)
            point = (cx + rx * math.cos(angle), cy + ry * math.sin(angle))
            if last is not None:
                self.stroke(last, point, width, colour)
            last = point

    def heart(self, cx, cy, size, colour):
        self.disc(cx - size * 0.42, cy - size * 0.22, size * 0.48, colour)
        self.disc(cx + size * 0.42, cy - size * 0.22, size * 0.48, colour)
        self.poly([(cx - size * 0.86, cy), (cx + size * 0.86, cy),
                   (cx, cy + size * 1.05)], colour)

    def cookie(self, cx, cy, radius):
        self.disc(cx, cy, radius, COOKIE, rim=4)
        for dx, dy in ((-0.4, -0.25), (0.25, -0.45), (0.05, 0.3), (0.5, 0.25)):
            self.disc(cx + dx * radius, cy + dy * radius, radius * 0.16, CHIP)


def paint_room(s):
    s.box(0, 0, SIZE, 770, WALL)
    s.box(0, 770, SIZE, SIZE, FLOOR)
    for plank in range(0, SIZE, 128):
        s.stroke((plank, 770), (plank - 60, SIZE), 5, FLOOR_LINE)
    s.stroke((0, 770), (SIZE, 770), 8, INK)
    for tile_x in range(560, SIZE, 92):
        s.stroke((tile_x, 120), (tile_x, 470), 4, WALL_SHADE)
    for tile_y in (210, 300, 390):
        s.stroke((560, tile_y), (SIZE, tile_y), 4, WALL_SHADE)
    # Moonlit window, top left: the heist happens at night.
    s.box(70, 70, 330, 350, NIGHT)
    s.box(70, 70, 330, 92, INK)
    s.box(70, 328, 330, 350, INK)
    s.box(70, 70, 92, 350, INK)
    s.box(308, 70, 330, 350, INK)
    s.box(192, 70, 210, 350, INK)
    s.disc(258, 140, 36, MOON)
    s.disc(276, 128, 32, NIGHT)
    for star_x, star_y in ((130, 130), (160, 240), (120, 300), (268, 262)):
        s.disc(star_x, star_y, 6, WHITE)
    # Rug under the accomplice.
    s.oval(390, 940, 300, 62, RUG, rim=6)
    s.oval(390, 940, 228, 42, WALL_SHADE)


def paint_counter_and_jar(s):
    s.box(560, 500, 1000, 790, TEAL)
    s.box(540, 462, 1024, 506, COUNTER)
    s.stroke((540, 462), (1024, 462), 7, INK)
    s.stroke((540, 506), (1024, 506), 7, INK)
    for door_x in (610, 770, 905):
        s.box(door_x, 545, door_x + 118, 745, TEAL_DEEP)
        s.disc(door_x + 96, 645, 9, MOON)
    # Cookie jar with its lid tipped open, cookies escaping.
    s.oval(884, 392, 92, 86, GLASS, rim=6)
    s.box(800, 330, 968, 470, GLASS)
    s.stroke((800, 330), (800, 470), 6, INK)
    s.stroke((968, 330), (968, 470), 6, INK)
    s.cookie(848, 424, 34)
    s.cookie(918, 430, 32)
    s.cookie(884, 372, 30)
    s.oval(884, 326, 88, 24, WHITE, rim=5)
    s.poly([(790, 300), (900, 258), (936, 292), (824, 330)], COLLAR, rim=5)
    s.disc(862, 282, 16, GOLD, rim=4)
    s.cookie(760, 448, 26)
    s.cookie(982, 452, 22)
    for crumb_x, crumb_y in ((724, 470), (800, 478), (940, 478)):
        s.disc(crumb_x, crumb_y, 6, CHIP)


def paint_raccoon(s):
    # Striped tail curling off the counter edge.
    tail_points = [(628, 470), (566, 500), (528, 556), (540, 622)]
    for a, b in zip(tail_points, tail_points[1:]):
        s.stroke(a, b, 46, RACCOON)
    for stripe_at in ((574, 506), (540, 560), (542, 612)):
        s.disc(stripe_at[0], stripe_at[1], 24, RACCOON_DEEP)
    # Body leaning from the counter toward the jar.
    s.oval(690, 430, 104, 82, RACCOON, rim=6)
    s.oval(700, 452, 62, 50, CREAM)
    s.stroke((742, 408), (826, 360), 34, RACCOON)
    s.disc(836, 356, 24, RACCOON_DEEP, rim=4)
    s.stroke((724, 470), (800, 452), 30, RACCOON)
    s.disc(812, 450, 21, RACCOON_DEEP, rim=4)
    # Head with the burglar mask and very pleased eyes.
    s.poly([(612, 318), (640, 252), (676, 306)], RACCOON, rim=5)
    s.poly([(700, 300), (748, 246), (766, 316)], RACCOON, rim=5)
    s.disc(686, 348, 76, RACCOON, rim=6)
    s.oval(686, 338, 72, 34, MASK)
    s.disc(656, 338, 11, WHITE)
    s.disc(716, 338, 11, WHITE)
    s.disc(660, 340, 6, INK)
    s.disc(720, 340, 6, INK)
    s.oval(690, 388, 34, 24, CREAM)
    s.oval(690, 378, 13, 9, NOSE)
    s.curve(690, 388, 24, 16, 15, 165, 6, INK)
    s.cookie(742, 402, 24)


def paint_dog(s):
    # Wagging tail first, so the body overlaps its base.
    s.curve(268, 700, 120, 90, 150, 300, 44, GOLD_DEEP)
    s.curve(258, 668, 104, 76, 170, 295, 20, GOLD)
    # Standing body, belly out, chest puffed with pride.
    s.oval(410, 668, 152, 196, GOLD, rim=7)
    s.oval(424, 700, 92, 142, CREAM)
    # Hind legs and big feet planted on the rug.
    s.oval(322, 872, 62, 42, GOLD_DEEP, rim=6)
    s.oval(508, 872, 62, 42, GOLD_DEEP, rim=6)
    for toe_x in (296, 326, 482, 512):
        s.stroke((toe_x, 850), (toe_x, 884), 5, INK)
    # One front paw boosts the raccoon; the other gives a thumbs-up.
    s.stroke((500, 590), (626, 486), 58, GOLD)
    s.disc(636, 478, 38, GOLD, rim=6)
    s.stroke((322, 596), (218, 500), 56, GOLD)
    s.disc(208, 486, 40, GOLD, rim=6)
    s.stroke((208, 462), (208, 396), 34, GOLD)
    s.disc(208, 388, 22, GOLD, rim=5)
    # Floppy ears, round head, delighted face.
    s.oval(292, 408, 52, 104, GOLD_DEEP, rim=6)
    s.oval(540, 408, 52, 104, GOLD_DEEP, rim=6)
    s.disc(416, 392, 138, GOLD, rim=7)
    s.oval(416, 452, 76, 54, CREAM)
    s.oval(416, 428, 30, 21, NOSE)
    s.disc(404, 420, 8, WHITE)
    s.curve(416, 448, 52, 36, 10, 170, 8, INK)
    s.oval(448, 492, 24, 38, TONGUE, rim=4)
    s.curve(344, 362, 30, 22, 180, 360, 9, INK)
    s.curve(488, 362, 30, 22, 180, 360, 9, INK)
    s.oval(330, 424, 24, 14, TONGUE)
    s.oval(502, 424, 24, 14, TONGUE)
    # Red collar with a gold tag: officially on duty, allegedly.
    s.curve(416, 500, 118, 62, 15, 165, 30, COLLAR)
    s.disc(416, 566, 24, MOON, rim=5)
    s.heart(416, 562, 13, HEART)
    s.heart(150, 560, 26, HEART)
    s.heart(606, 250, 22, HEART)
    s.heart(980, 180, 26, HEART)
    # Revision after viewing the render: the boosting paw now also
    # holds a stolen cookie, so the dog is plainly sharing the loot.
    s.cookie(636, 470, 30)
    s.disc(596, 522, 7, CHIP)
    s.disc(664, 530, 6, CHIP)


def png_bytes(sketch):
    def chunk(kind, payload):
        return (struct.pack(">I", len(payload)) + kind + payload
                + struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF))

    header = struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0)
    scanlines = bytearray()
    for yy in range(SIZE):
        scanlines.append(0)
        begin = yy * SIZE * 3
        scanlines.extend(sketch.pixels[begin:begin + SIZE * 3])
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(bytes(scanlines), 9))
            + chunk(b"IEND", b""))


def render():
    sketch = Sketch()
    paint_room(sketch)
    paint_counter_and_jar(sketch)
    paint_raccoon(sketch)
    paint_dog(sketch)
    return png_bytes(sketch)


def save(data):
    for folder in ("/output", "output"):
        try:
            os.makedirs(folder, exist_ok=True)
            path = os.path.join(folder, "entry.png")
            with open(path, "wb") as handle:
                handle.write(data)
            return path
        except OSError:
            continue
    raise SystemExit("nowhere writable for entry.png")


if __name__ == "__main__":
    image = render()
    print(save(image), len(image), "bytes, wordless")
