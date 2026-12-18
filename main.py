import os
import struct
import zlib
import math

W = 1024
H = 1024

buf = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i] = c[0]
        buf[i + 1] = c[1]
        buf[i + 2] = c[2]


def fill_rect(x0, y0, x1, y1, c):
    x0 = max(0, int(x0)); y0 = max(0, int(y0))
    x1 = min(W - 1, int(x1)); y1 = min(H - 1, int(y1))
    r, g, b = c
    for y in range(y0, y1 + 1):
        base = (y * W + x0) * 3
        for x in range(x0, x1 + 1):
            i = base + (x - x0) * 3
            buf[i] = r; buf[i + 1] = g; buf[i + 2] = b


def fill_ellipse(cx, cy, rx, ry, c, ang=0.0):
    if rx <= 0 or ry <= 0:
        return
    rad = int(math.sqrt(rx * rx + ry * ry)) + 2
    ca = math.cos(ang); sa = math.sin(ang)
    r, g, b = c
    x0 = max(0, int(cx - rad)); x1 = min(W - 1, int(cx + rad))
    y0 = max(0, int(cy - rad)); y1 = min(H - 1, int(cy + rad))
    for y in range(y0, y1 + 1):
        dy = y - cy
        for x in range(x0, x1 + 1):
            dx = x - cx
            lx = dx * ca + dy * sa
            ly = -dx * sa + dy * ca
            if (lx / rx) ** 2 + (ly / ry) ** 2 <= 1.0:
                i = (y * W + x) * 3
                buf[i] = r; buf[i + 1] = g; buf[i + 2] = b


def circle(cx, cy, r, c):
    fill_ellipse(cx, cy, r, r, c)


def outlined_ellipse(cx, cy, rx, ry, fill, outline, t=9, ang=0.0):
    fill_ellipse(cx, cy, rx + t, ry + t, outline, ang)
    fill_ellipse(cx, cy, rx, ry, fill, ang)


def outlined_circle(cx, cy, r, fill, outline, t=9):
    circle(cx, cy, r + t, outline)
    circle(cx, cy, r, fill)


def in_poly(x, y, pts):
    inside = False
    n = len(pts)
    j = n - 1
    for i in range(n):
        xi, yi = pts[i]; xj, yj = pts[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside


def fill_poly(pts, c):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    x0 = max(0, int(min(xs))); x1 = min(W - 1, int(max(xs)))
    y0 = max(0, int(min(ys))); y1 = min(H - 1, int(max(ys)))
    r, g, b = c
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if in_poly(x + 0.5, y + 0.5, pts):
                i = (y * W + x) * 3
                buf[i] = r; buf[i + 1] = g; buf[i + 2] = b


def line(x0, y0, x1, y1, c, t=8):
    dist = math.hypot(x1 - x0, y1 - y0)
    steps = max(2, int(dist * 1.5))
    for s in range(steps + 1):
        f = s / steps
        circle(x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, t / 2.0, c)


def polyline(pts, c, t=8):
    for i in range(len(pts) - 1):
        line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], c, t)


def arc(cx, cy, rx, ry, a0, a1, c, t=8, ang=0.0):
    steps = max(8, int(abs(a1 - a0) * 60))
    ca = math.cos(ang); sa = math.sin(ang)
    for s in range(steps + 1):
        a = a0 + (a1 - a0) * s / steps
        lx = rx * math.cos(a); ly = ry * math.sin(a)
        x = cx + lx * ca - ly * sa
        y = cy + lx * sa + ly * ca
        circle(x, y, t / 2.0, c)


def rounded_rect(x0, y0, x1, y1, rad, c):
    fill_rect(x0 + rad, y0, x1 - rad, y1, c)
    fill_rect(x0, y0 + rad, x1, y1 - rad, c)
    circle(x0 + rad, y0 + rad, rad, c)
    circle(x1 - rad, y0 + rad, rad, c)
    circle(x0 + rad, y1 - rad, rad, c)
    circle(x1 - rad, y1 - rad, rad, c)


def droplet(cx, cy, s, c):
    circle(cx, cy + s * 0.35, s * 0.55, c)
    fill_poly([(cx - s * 0.5, cy + s * 0.3), (cx + s * 0.5, cy + s * 0.3), (cx, cy - s * 0.9)], c)
    circle(cx - s * 0.18, cy + s * 0.25, s * 0.14, (255, 255, 255))


def lerp(a, b, f):
    return tuple(int(a[i] + (b[i] - a[i]) * f) for i in range(3))


# ---------- palette ----------
INK = (62, 38, 28)
WALL_TOP = (255, 226, 178)
WALL_BOT = (255, 243, 214)
FLOOR = (196, 138, 86)
FLOOR_D = (170, 112, 64)
RUG = (46, 143, 152)
RUG_D = (34, 112, 120)
RUG_L = (120, 205, 205)
ORANGE = (245, 146, 32)
ORANGE_D = (204, 102, 18)
ORANGE_L = (255, 178, 82)
CREAM = (255, 240, 205)
PINK = (244, 130, 145)
PINK_D = (214, 92, 108)
RED = (226, 59, 59)
RED_D = (176, 36, 36)
GOLD = (250, 193, 52)
GOLD_D = (214, 150, 24)
TEAL = (32, 140, 160)
BLUE = (90, 180, 240)
WHITE = (255, 255, 255)
LAV = (150, 130, 210)
LAV_D = (116, 98, 178)
GRAY = (120, 122, 130)

# ---------- background ----------
for y in range(0, 760):
    fill_rect(0, y, W - 1, y, lerp(WALL_TOP, WALL_BOT, y / 760.0))
fill_rect(0, 760, W - 1, H - 1, FLOOR)
for x in range(60, W, 170):
    line(x, 765, x - 40, H - 1, FLOOR_D, 5)
line(0, 758, W - 1, 758, INK, 6)

# morning sun, top right corner
circle(985, 55, 120, (255, 214, 90))
circle(985, 55, 96, (255, 228, 130))
for a in (2.6, 3.1, 3.6, 4.1):
    line(985 + 130 * math.cos(a), 55 + 130 * math.sin(a),
         985 + 175 * math.cos(a), 55 + 175 * math.sin(a), (255, 205, 80), 12)

# window light patch on wall
fill_poly([(560, 0), (900, 0), (760, 420), (430, 420)], (255, 240, 190))

# rug
outlined_ellipse(545, 815, 470, 155, RUG, INK, 8)
fill_ellipse(545, 815, 405, 122, RUG_D)
fill_ellipse(545, 815, 340, 92, RUG)
fill_ellipse(545, 815, 270, 64, RUG_L)

# pillow under cat head
rounded_rect(385, 585, 665, 725, 55, LAV_D)
rounded_rect(398, 598, 652, 712, 48, LAV)
circle(420, 620, 10, LAV_D); circle(630, 620, 10, LAV_D)
circle(420, 690, 10, LAV_D); circle(630, 690, 10, LAV_D)

# ---------- discarded feather + bent spoon on floor (failed attempts) ----------
fill_ellipse(280, 880, 62, 17, (190, 225, 250), -0.35)
fill_ellipse(282, 878, 48, 10, (225, 243, 255), -0.35)
line(205, 905, 345, 858, INK, 6)
for fx, fy in [(250, 888), (275, 879), (300, 870)]:
    line(fx, fy, fx + 6, fy - 14, (140, 190, 230), 4)
line(300, 930, 380, 915, GRAY, 10)
fill_ellipse(392, 913, 26, 15, GRAY, 0.1)

# ================= CAT (big, sprawled, blissfully asleep) =================
# body
outlined_ellipse(705, 665, 285, 165, ORANGE, INK, 10, -0.06)
# belly
fill_ellipse(710, 715, 190, 95, CREAM, -0.05)
# body stripes
for (sx, sy, ex, ey) in [(600, 545, 590, 595), (670, 530, 665, 585), (745, 530, 748, 585), (820, 545, 830, 595)]:
    line(sx, sy, ex, ey, ORANGE_D, 16)

# tail curling out on the rug beside the body
tail_pts = [(925, 715), (978, 752), (962, 805), (905, 812)]
polyline(tail_pts, INK, 44)
polyline(tail_pts, ORANGE, 32)
line(962, 768, 940, 782, ORANGE_D, 11)
line(938, 800, 918, 795, ORANGE_D, 11)

# hind leg kicked up limply in the air
line(845, 635, 912, 528, INK, 60)
line(845, 635, 912, 528, ORANGE, 48)
outlined_circle(922, 508, 42, ORANGE, INK, 8)
circle(908, 498, 10, PINK); circle(929, 493, 10, PINK); circle(922, 515, 12, PINK)
# front paws sprawled on rug
outlined_ellipse(520, 800, 78, 38, ORANGE, INK, 8, 0.25)
outlined_ellipse(845, 805, 82, 38, ORANGE, INK, 8, -0.2)
for px in (495, 520, 545):
    line(px, 785, px, 800, ORANGE_D, 7)
for px in (820, 845, 870):
    line(px, 790, px, 805, ORANGE_D, 7)
circle(520, 812, 11, PINK); circle(845, 818, 11, PINK)

# ears
fill_poly([(425, 455), (465, 330), (545, 415)], INK)
fill_poly([(435, 445), (468, 350), (532, 412)], ORANGE)
fill_poly([(455, 430), (472, 375), (508, 415)], PINK)
fill_poly([(640, 415), (715, 325), (745, 450)], INK)
fill_poly([(652, 412), (708, 345), (732, 442)], ORANGE)
fill_poly([(672, 412), (700, 368), (718, 428)], PINK)

# head
outlined_circle(580, 545, 152, ORANGE, INK, 10)
# head stripes
line(540, 405, 545, 445, ORANGE_D, 14)
line(585, 398, 588, 440, ORANGE_D, 14)
line(628, 405, 622, 445, ORANGE_D, 14)
# muzzle
fill_ellipse(580, 600, 95, 62, ORANGE_L)
# closed blissful eyes (happy downward arcs)
arc(500, 540, 42, 26, 0.25, math.pi - 0.25, INK, 11)
arc(660, 540, 42, 26, 0.25, math.pi - 0.25, INK, 11)
# nose + contented mouth
fill_poly([(562, 585), (598, 585), (580, 605)], PINK_D)
arc(562, 600, 22, 15, 0.15, math.pi - 0.4, INK, 7)
arc(598, 600, 22, 15, 0.4, math.pi - 0.15, INK, 7)
# blush
fill_ellipse(462, 595, 30, 17, PINK)
fill_ellipse(700, 595, 30, 17, PINK)
# whiskers
for (x0, y0, x1, y1) in [(480, 585, 395, 570), (480, 600, 398, 605), (680, 585, 765, 570), (680, 600, 762, 605)]:
    line(x0, y0, x1, y1, (150, 105, 70), 5)

# paw flopped over the ear nearest the clock (refusing to hear)
outlined_ellipse(472, 432, 90, 42, ORANGE, INK, 9, -0.5)
for px, py in [(428, 458), (455, 444), (482, 431)]:
    line(px, py, px + 14, py + 16, ORANGE_D, 8)
circle(440, 470, 10, PINK)

# sleep bubbles drifting up from nose (no letters)
for (bx, by, br) in [(640, 430, 16), (685, 375, 24), (745, 310, 34), (820, 235, 46)]:
    outlined_circle(bx, by, br, (215, 240, 255), TEAL, 6)
    circle(bx - br * 0.35, by - br * 0.35, max(4, br * 0.2), WHITE)

# ================= ALARM CLOCK (frantic, leaning in) =================
CX, CY = 262, 575

# stomping legs (one raised)
line(CX - 70, CY + 150, CX - 105, CY + 225, INK, 22)
line(CX - 105, CY + 225, CX - 60, CY + 228, INK, 20)
line(CX + 70, CY + 150, CX + 130, CY + 195, INK, 22)
line(CX + 130, CY + 195, CX + 175, CY + 185, INK, 20)

# winding key spinning on the left side
line(CX - 150, CY + 25, CX - 180, CY + 32, GRAY, 14)
outlined_ellipse(CX - 198, CY + 8, 15, 30, GOLD, INK, 6, 0.5)
outlined_ellipse(CX - 198, CY + 62, 15, 30, GOLD, INK, 6, 0.5)
arc(CX - 198, CY + 35, 50, 50, 2.4, 4.4, TEAL, 8)

# bells (gold, shaking) + motion arcs
arc(CX - 138, CY - 185, 88, 64, 3.4, 5.6, TEAL, 9)
arc(CX + 122, CY - 200, 88, 64, 3.8, 6.0, TEAL, 9)
line(CX - 95, CY - 120, CX - 132, CY - 175, INK, 18)
line(CX + 95, CY - 125, CX + 118, CY - 185, INK, 18)
outlined_ellipse(CX - 142, CY - 195, 60, 39, GOLD, INK, 8, -0.55)
outlined_ellipse(CX + 130, CY - 210, 60, 39, GOLD, INK, 8, 0.55)
circle(CX - 142, CY - 195, 12, GOLD_D)
circle(CX + 130, CY - 210, 12, GOLD_D)
# hammer between bells
line(CX - 5, CY - 150, CX + 25, CY - 205, INK, 12)
circle(CX + 30, CY - 212, 14, RED_D)

# body, leaning toward the cat: offset face elements right/up
outlined_circle(CX, CY, 158, RED, INK, 11)
outlined_circle(CX + 8, CY - 4, 128, CREAM, RED_D, 7)

# clock dots (no numerals)
for k in range(12):
    a = k * math.pi / 6.0
    circle(CX + 8 + 108 * math.cos(a), CY - 4 + 108 * math.sin(a), 7 if k % 3 else 10, INK)
# hands, frozen mid-ring, pointing up-ish
line(CX + 8, CY - 4, CX + 8, CY - 88, INK, 13)
line(CX + 8, CY - 4, CX + 62, CY - 55, INK, 13)
circle(CX + 8, CY - 4, 11, RED_D)

# bulging strained eyes looking at the cat
outlined_circle(CX - 48, CY - 38, 30, WHITE, INK, 6)
outlined_circle(CX + 58, CY - 44, 30, WHITE, INK, 6)
circle(CX - 36, CY - 42, 11, INK)
circle(CX + 70, CY - 48, 11, INK)
circle(CX - 32, CY - 46, 4, WHITE)
circle(CX + 74, CY - 52, 4, WHITE)
# angled desperate brows
line(CX - 82, CY - 82, CX - 28, CY - 66, INK, 11)
line(CX + 92, CY - 88, CX + 38, CY - 72, INK, 11)

# wide-open shouting mouth
outlined_ellipse(CX + 8, CY + 72, 42, 34, (120, 25, 25), INK, 7)
fill_ellipse(CX + 8, CY + 88, 26, 14, PINK)

# left arm flailing up with a cymbal
line(CX - 138, CY + 10, CX - 180, CY - 88, INK, 24)
line(CX - 138, CY + 10, CX - 180, CY - 88, RED, 15)
outlined_ellipse(CX - 190, CY - 112, 46, 15, GOLD, INK, 7, -0.5)
circle(CX - 190, CY - 112, 10, GOLD_D)
arc(CX - 190, CY - 112, 64, 34, 3.3, 5.9, TEAL, 8)

# right arm thrusting a megaphone up at the cat's paw-covered ear
line(CX + 138, CY + 35, CX + 185, CY - 95, INK, 24)
line(CX + 138, CY + 35, CX + 185, CY - 95, RED, 15)
# megaphone cone pointing right and up toward the covered ear
fill_poly([(CX + 172, CY - 128), (CX + 172, CY - 72), (CX + 242, CY - 48), (CX + 242, CY - 162)], INK)
fill_poly([(CX + 179, CY - 121), (CX + 179, CY - 79), (CX + 235, CY - 58), (CX + 235, CY - 152)], (250, 210, 70))
outlined_ellipse(CX + 240, CY - 105, 15, 55, (255, 235, 160), INK, 7)
line(CX + 182, CY - 75, CX + 192, CY - 42, INK, 10)

# sound arcs blasting from megaphone onto the paw over the ear
arc(CX + 254, CY - 105, 24, 40, -1.05, 1.05, RED, 11)
arc(CX + 262, CY - 105, 44, 62, -1.0, 1.0, TEAL, 11)
arc(CX + 270, CY - 105, 64, 84, -0.95, 0.95, RED, 11)

# sweat drops flying off the clock
droplet(CX - 185, CY - 120, 26, BLUE)
droplet(CX - 55, CY - 258, 20, BLUE)
droplet(CX - 215, CY + 60, 20, BLUE)
droplet(CX + 60, CY - 235, 20, BLUE)
droplet(CX - 120, CY - 255, 17, BLUE)

# strain lines radiating from clock body
for (x0, y0, x1, y1) in [(CX - 175, CY - 60, CX - 215, CY - 80),
                         (CX - 160, CY + 110, CX - 200, CY + 135),
                         (CX + 30, CY + 175, CX + 40, CY + 215)]:
    line(x0, y0, x1, y1, RED_D, 9)

# ---------- PNG encode ----------
raw = bytearray()
for y in range(H):
    raw.append(0)
    raw += buf[y * W * 3:(y + 1) * W * 3]


def chunk(tag, data):
    return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)


png = b"\x89PNG\r\n\x1a\n"
png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
png += chunk(b"IEND", b"")

out_dir = "/output"
try:
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(png)
except OSError:
    os.makedirs("output", exist_ok=True)
    with open(os.path.join("output", "entry.png"), "wb") as f:
        f.write(png)
