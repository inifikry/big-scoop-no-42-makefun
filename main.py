#!/usr/bin/env python3
"""The Big Scoop - an ice-cream shop shaped like a giant ice cream.

Stdlib-only raster renderer (math/os/struct/zlib, no Pillow, so it
runs in the grader): draws a 600x800 portrait shopfront (a pink scoop
for a roof, a waffle cone for walls, a cherry on top) and writes it
as a PNG to /output/entry.png. Deterministic: two runs are identical.
"""
import math
import os
import struct
import zlib

W, H = 600, 800
buf = bytearray(W * H * 3)

# palette
INK = (74, 44, 42)          # warm dark brown outline
CREAM = (255, 246, 224)
PINK = (255, 138, 171)
PINK_D = (240, 99, 140)
PINK_L = (255, 183, 205)
CHERRY = (214, 40, 57)
CHERRY_L = (255, 120, 130)
WAFFLE = (232, 176, 106)
WAFFLE_D = (196, 132, 66)
WAFFLE_L = (246, 205, 146)
TEAL = (23, 140, 140)
TEAL_D = (14, 102, 108)
GOLD = (255, 197, 66)
WOOD = (122, 72, 44)
WOOD_D = (94, 52, 32)
GLASS = (255, 226, 150)
GLASS_D = (250, 196, 96)
GREEN = (86, 178, 110)
GREEN_D = (52, 140, 84)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = c


def blend(x, y, c, a):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = int(buf[i] * (1 - a) + c[0] * a)
        buf[i + 1] = int(buf[i + 1] * (1 - a) + c[1] * a)
        buf[i + 2] = int(buf[i + 2] * (1 - a) + c[2] * a)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        base = y * W * 3
        for x in range(max(0, x0), min(W, x1)):
            i = base + x * 3
            buf[i], buf[i + 1], buf[i + 2] = c


def rrect(x0, y0, x1, y1, r, c):
    for y in range(y0, y1):
        for x in range(x0, x1):
            dx = max(x0 + r - x, x - (x1 - 1 - r), 0)
            dy = max(y0 + r - y, y - (y1 - 1 - r), 0)
            if dx * dx + dy * dy <= r * r:
                px(x, y, c)


def circle(cx, cy, r, c):
    for y in range(cy - r, cy + r + 1):
        dy = y - cy
        dx = int(math.sqrt(max(0, r * r - dy * dy)))
        rect(cx - dx, y, cx + dx + 1, y + 1, c)


def ring(cx, cy, r, thick, c):
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            d = math.hypot(x - cx, y - cy)
            if r - thick < d <= r:
                px(x, y, c)


def ellipse(cx, cy, rx, ry, c, alpha=1.0):
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                if alpha >= 1.0:
                    px(x, y, c)
                else:
                    blend(x, y, c, alpha)


def line(x0, y0, x1, y1, thick, c):
    steps = max(1, int(math.hypot(x1 - x0, y1 - y0) * 2))
    r = max(1, thick // 2)
    for s in range(steps + 1):
        x = round(x0 + (x1 - x0) * s / steps)
        y = round(y0 + (y1 - y0) * s / steps)
        circle(x, y, r, c)


def polygon(points, c, pattern=None):
    ys = [p[1] for p in points]
    for y in range(min(ys), max(ys) + 1):
        nodes = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(round(nodes[i]), round(nodes[i + 1]) + 1):
                px(x, y, pattern(x, y) if pattern else c)


def outline_polygon(points, thick, c):
    n = len(points)
    for i in range(n):
        x0, y0 = points[i]
        x1, y1 = points[(i + 1) % n]
        line(x0, y0, x1, y1, thick, c)


# ---- 5x7 bitmap font (rows top to bottom, '#' = ink) ----
FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "I": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    " ": ["....."] * 7,
}


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(s, cx, y, scale, c, shadow=None):
    x = cx - text_width(s, scale) // 2
    for ch in s:
        glyph = FONT[ch]
        for row in range(7):
            for col in range(5):
                if glyph[row][col] == "#":
                    if shadow:
                        rect(x + col * scale + scale // 2,
                             y + row * scale + scale // 2,
                             x + (col + 1) * scale + scale // 2,
                             y + (row + 1) * scale + scale // 2, shadow)
                    rect(x + col * scale, y + row * scale,
                         x + (col + 1) * scale, y + (row + 1) * scale, c)
        x += 6 * scale


def sky():
    top = (116, 196, 240)
    mid = (178, 228, 250)
    low = (255, 240, 205)
    for y in range(0, 730):
        if y < 380:
            t = y / 380
            c = tuple(int(top[i] + (mid[i] - top[i]) * t) for i in range(3))
        else:
            t = (y - 380) / 350
            c = tuple(int(mid[i] + (low[i] - mid[i]) * t) for i in range(3))
        rect(0, y, W, y + 1, c)
    # sun, top right
    circle(512, 92, 46, (255, 214, 90))
    circle(512, 92, 38, (255, 228, 130))
    # clouds
    for cx, cy, s in [(96, 96, 1.0), (470, 190, 0.8), (84, 262, 0.7), (520, 330, 0.65)]:
        ellipse(cx, cy, int(58 * s), int(22 * s), (255, 255, 255), 0.92)
        ellipse(cx - int(34 * s), cy + int(8 * s), int(38 * s), int(17 * s), (255, 255, 255), 0.92)
        ellipse(cx + int(36 * s), cy + int(8 * s), int(40 * s), int(18 * s), (255, 255, 255), 0.92)
        ellipse(cx, cy - int(14 * s), int(36 * s), int(20 * s), (255, 255, 255), 0.92)
    # little birds
    for bx, by in [(150, 160), (196, 138), (428, 128)]:
        line(bx - 12, by, bx, by - 7, 4, (70, 110, 150))
        line(bx, by - 7, bx + 12, by, 4, (70, 110, 150))


def pavement():
    rect(0, 718, W, 800, (216, 199, 186))
    rect(0, 718, W, 730, (196, 176, 162))
    # slab joints, slight perspective fan
    for i in range(-2, 9):
        line(300 + i * 52, 730, 300 + i * 96, 800, 3, (188, 168, 154))
    line(0, 762, W, 762, 3, (188, 168, 154))
    # kerb and the street itself along the bottom edge
    rect(0, 774, W, 782, (170, 150, 136))
    rect(0, 782, W, 800, (104, 102, 116))
    for x in range(24, W, 96):
        rect(x, 789, x + 44, 794, (240, 220, 150))
    # soft shadow under the shop
    ellipse(300, 732, 215, 26, (150, 128, 116), 0.45)


def cone_pattern(x, y):
    if (x + y) % 40 < 6 or (x - y) % 40 < 6:
        return WAFFLE_D
    if (x + y) % 40 < 10 or (x - y) % 40 < 10:
        return WAFFLE_L
    return WAFFLE


def building():
    # ---- waffle cone walls ----
    cone = [(132, 392), (468, 392), (300, 726)]
    polygon(cone, WAFFLE, cone_pattern)
    # gentle side shading
    polygon([(132, 392), (212, 392), (300, 726)], WAFFLE, cone_pattern)
    for y in range(392, 727):
        half = 168 * (726 - y) / 334
        for x in range(int(300 + half * 0.55), int(300 + half)):
            blend(x, y, (160, 95, 45), 0.18)
    outline_polygon(cone, 7, INK)

    # ---- pink scoop roof ----
    circle(300, 252, 190, INK)
    circle(300, 252, 182, PINK)
    # dripping lower edge of the scoop (kept inside the sign's span)
    for i, dx in enumerate(range(-100, 101, 50)):
        r = 30 if i % 2 == 0 else 22
        cy = 252 + int(math.sqrt(182 * 182 - dx * dx)) - 10
        circle(300 + dx, cy, r + 4, INK)
        circle(300 + dx, cy, r, PINK)
    # re-fill scoop body so drip outlines only show at the rim
    circle(300, 252, 182, PINK)
    # shading + highlight
    for y in range(70, 435):
        for x in range(110, 491):
            d = math.hypot(x - 300, y - 252)
            if d <= 182 and x > 380:
                blend(x, y, PINK_D, 0.16)
    ellipse(218, 190, 74, 44, PINK_L, 0.75)
    ellipse(196, 172, 34, 20, (255, 220, 232), 0.85)
    # chocolate sauce poured over the top, dripping down in waves
    choc = (110, 62, 40)
    choc_l = (140, 86, 54)
    for y in range(70, 240):
        for x in range(110, 491):
            if math.hypot(x - 300, y - 252) <= 182:
                edge = 150 + 26 * math.sin((x - 118) / 58.0) \
                    + 14 * math.sin((x - 118) / 23.0)
                if y < edge:
                    px(x, y, choc_l if y < edge - 46 and x < 300 else choc)
    ring(300, 252, 188, 7, INK)

    # sprinkles (kept clear of windows and the sign)
    sprinkles = [
        (300, 108, 20, GOLD), (356, 128, -35, TEAL), (248, 116, 55, (120, 90, 230)),
        (408, 196, 15, GOLD), (186, 206, -50, (255, 255, 255)), (300, 168, 70, CHERRY),
        (452, 268, 40, TEAL), (148, 286, 25, GOLD), (262, 356, -20, (120, 90, 230)),
        (346, 352, 45, (255, 255, 255)), (300, 310, -60, GOLD), (404, 330, 10, CHERRY),
        (196, 338, 60, TEAL), (368, 84, 30, (255, 255, 255)), (228, 76, -15, GOLD),
    ]
    for x, y, ang, c in sprinkles:
        rad = math.radians(ang)
        line(x - int(13 * math.cos(rad)), y - int(13 * math.sin(rad)),
             x + int(13 * math.cos(rad)), y + int(13 * math.sin(rad)), 9, c)

    # ---- cherry on top ----
    line(300, 74, 330, 30, 7, (90, 60, 40))
    ellipse(344, 34, 22, 11, GREEN)
    ellipse(344, 34, 22, 11, GREEN)
    circle(300, 86, 40, INK)
    circle(300, 86, 34, CHERRY)
    ellipse(286, 72, 13, 9, CHERRY_L, 0.9)
    circle(282, 68, 5, (255, 255, 255))

    # ---- round windows in the scoop ----
    for cx in (196, 404):
        circle(cx, 268, 47, INK)
        circle(cx, 268, 41, CREAM)
        circle(cx, 268, 34, GLASS)
        # warm glow + a little sundae silhouette inside
        circle(cx, 268, 34, GLASS)
        ellipse(cx, 296, 22, 8, GLASS_D)
        polygon([(cx - 19, 284), (cx + 19, 284), (cx, 310)], WAFFLE_D)
        circle(cx, 270, 19, PINK_D)
        circle(cx - 12, 280, 11, PINK_D)
        circle(cx + 12, 280, 11, PINK_D)
        circle(cx, 252, 8, CHERRY)
        line(cx - 34, 268, cx + 34, 268, 5, CREAM)
        line(cx, 234, cx, 302, 5, CREAM)
        ring(cx, 268, 44, 6, INK)
        ellipse(cx - 14, 248, 12, 7, (255, 255, 255), 0.65)

    # ---- sign board across the cone top ----
    rrect(104, 408, 496, 512, 22, INK)
    rrect(112, 416, 488, 504, 18, WOOD)
    rrect(112, 416, 488, 448, 18, (140, 86, 54))
    for x in (132, 468):
        circle(x, 436, 6, GOLD)
        circle(x, 484, 6, GOLD)
    draw_text("BIG SCOOP", 300, 428, 6, CREAM, shadow=WOOD_D)
    draw_text("ICE CREAM", 300, 478, 2, GOLD)

    # ---- bunting strung under the sign ----
    flag_cols = [CHERRY, GOLD, TEAL, (120, 90, 230), PINK_D]
    prev = None
    for i in range(41):
        t = i / 40
        x = 128 + t * 344
        y = 514 + 20 * math.sin(math.pi * t)
        if prev:
            line(round(prev[0]), round(prev[1]), round(x), round(y), 3, INK)
        prev = (x, y)
    for i in range(9):
        t = (i + 0.5) / 9
        x = 128 + t * 344
        y = 514 + 20 * math.sin(math.pi * t)
        polygon([(round(x - 15), round(y)), (round(x + 15), round(y)),
                 (round(x), round(y + 26))], flag_cols[i % len(flag_cols)])

    # ---- striped awning over the door ----
    for i in range(7):
        x0 = 222 + i * 23
        c = TEAL if i % 2 == 0 else CREAM
        polygon([(x0, 548), (x0 + 23, 548), (x0 + 27, 582), (x0 - 4, 582)], c)
        circle(x0 + 11, 582, 12, c)
    line(218, 548, 382, 548, 6, INK)
    for i in range(7):
        ring(233 + i * 23, 582, 12, 4, INK)

    # ---- door, with the number on it ----
    rrect(252, 586, 348, 728, 40, INK)
    rrect(259, 593, 341, 728, 34, TEAL)
    rrect(259, 593, 292, 728, 34, TEAL_D)
    # arched window in the door
    circle(300, 632, 27, CREAM)
    circle(300, 632, 21, GLASS)
    line(279, 632, 321, 632, 4, CREAM)
    line(300, 611, 300, 653, 4, CREAM)
    # number plaque
    rrect(266, 664, 334, 712, 12, GOLD)
    rrect(270, 668, 330, 708, 10, CREAM)
    draw_text("42", 300, 672, 4, INK)
    circle(330, 646, 6, GOLD)  # knob
    # stone step at the door
    rrect(238, 722, 362, 740, 8, (176, 158, 144))
    rrect(238, 722, 362, 730, 8, (198, 180, 166))

    # ---- hanging OPEN sign on a bracket beside the door ----
    line(246, 596, 168, 596, 6, INK)
    line(246, 596, 196, 624, 5, INK)
    line(182, 596, 182, 612, 4, INK)
    line(226, 596, 226, 612, 4, INK)
    rrect(158, 612, 250, 656, 10, INK)
    rrect(164, 618, 244, 650, 8, CREAM)
    draw_text("OPEN", 204, 626, 3, CHERRY)


def planters():
    for cx in (92, 508):
        # mini cone planter with a green scoop bush
        cone = [(cx - 34, 664), (cx + 34, 664), (cx, 736)]
        polygon(cone, WAFFLE, cone_pattern)
        outline_polygon(cone, 5, INK)
        circle(cx, 646, 40, INK)
        circle(cx, 646, 35, GREEN)
        circle(cx - 18, 626, 20, GREEN)
        circle(cx + 18, 626, 20, GREEN)
        circle(cx, 646, 35, GREEN)
        ellipse(cx - 12, 630, 14, 9, (150, 220, 160), 0.8)
        for fx, fy, fc in [(cx - 16, 640, PINK), (cx + 14, 652, GOLD), (cx + 2, 622, CHERRY)]:
            circle(fx, fy, 7, fc)
            circle(fx, fy, 3, CREAM)


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += buf[y * W * 3:(y + 1) * W * 3]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)


def main():
    sky()
    pavement()
    building()
    planters()
    write_png("/output/entry.png")


if __name__ == "__main__":
    main()
