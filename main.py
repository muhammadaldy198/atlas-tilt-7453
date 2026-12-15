"""Atlas Tilt: a tiny flour-dusted robot hoists a drooping sourdough.

Pure-stdlib SDF painter. Writes a deterministic 1024x1024 PNG to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).
"""
import math
import os
import struct
import zlib

W = H = 1024
px = bytearray(W * H * 3)


def clamp(v, a=0.0, b=1.0):
    return a if v < a else b if v > b else v


def mix(c1, c2, t):
    return tuple(c1[i] + (c2[i] - c1[i]) * t for i in range(3))


def blend(x, y, col, a):
    if a <= 0.0 or x < 0 or y < 0 or x >= W or y >= H:
        return
    i = (y * W + x) * 3
    a = clamp(a)
    px[i] = int(px[i] * (1 - a) + col[0] * a)
    px[i + 1] = int(px[i + 1] * (1 - a) + col[1] * a)
    px[i + 2] = int(px[i + 2] * (1 - a) + col[2] * a)


def shape(bbox, sdf, color, soft=2.5, alpha=1.0):
    """Paint where sdf(x,y)<0; color(x,y,d)->rgb, AA over `soft` px."""
    x0, y0, x1, y1 = (max(0, int(bbox[0])), max(0, int(bbox[1])),
                      min(W, int(bbox[2]) + 1), min(H, int(bbox[3]) + 1))
    for y in range(y0, y1):
        for x in range(x0, x1):
            d = sdf(x, y)
            if d < soft:
                blend(x, y, color(x, y, d), alpha * clamp(0.5 - d / (2 * soft)))


def ellipse(cx, cy, rx, ry, rot=0.0):
    c, s = math.cos(rot), math.sin(rot)

    def sdf(x, y):
        dx, dy = x - cx, y - cy
        u = (dx * c + dy * s) / rx
        v = (-dx * s + dy * c) / ry
        return (math.hypot(u, v) - 1.0) * min(rx, ry)
    return sdf


def capsule(ax, ay, bx, by, r):
    vx, vy = bx - ax, by - ay
    L2 = vx * vx + vy * vy

    def sdf(x, y):
        t = clamp(((x - ax) * vx + (y - ay) * vy) / L2)
        return math.hypot(x - ax - vx * t, y - ay - vy * t) - r
    return sdf


def rrect(cx, cy, hw, hh, r, rot=0.0):
    c, s = math.cos(rot), math.sin(rot)

    def sdf(x, y):
        dx, dy = x - cx, y - cy
        u = abs(dx * c + dy * s) - (hw - r)
        v = abs(-dx * s + dy * c) - (hh - r)
        return math.hypot(max(u, 0), max(v, 0)) + min(max(u, v), 0) - r
    return sdf


def solid(col):
    return lambda x, y, d: col


def vgrad(top, bot, y0, y1):
    return lambda x, y, d: mix(top, bot, clamp((y - y0) / (y1 - y0)))


def hash2(x, y):
    n = (x * 374761393 + y * 668265263) & 0xFFFFFFFF
    n = (n ^ (n >> 13)) * 1274126177 & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF) / 65535.0


def noise(x, y, scale):
    xi, yi = int(x / scale), int(y / scale)
    xf, yf = x / scale - xi, y / scale - yi
    u, v = xf * xf * (3 - 2 * xf), yf * yf * (3 - 2 * yf)
    a, b = hash2(xi, yi), hash2(xi + 1, yi)
    c, d = hash2(xi, yi + 1), hash2(xi + 1, yi + 1)
    return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v


# ---- background: deep teal kitchen, warm window left ----
for y in range(H):
    col = mix((38, 92, 96), (18, 52, 58), y / H)
    row = bytes(int(v) for v in col) * W
    px[y * W * 3:(y + 1) * W * 3] = row
# window arch glow
shape((55, 70, 320, 640), rrect(187, 355, 128, 282, 120),
      vgrad((255, 224, 160), (240, 178, 110), 60, 640), soft=6)
shape((75, 90, 300, 625), rrect(187, 355, 106, 260, 98),
      vgrad((255, 240, 200), (252, 205, 140), 60, 640), soft=4)
shape((176, 80, 194, 630), rrect(185, 350, 7, 270, 6), solid((120, 84, 60)))
shape((60, 340, 315, 358), rrect(185, 349, 125, 7, 6), solid((120, 84, 60)))
# shelf + jars right, quiet dark silhouettes
shape((740, 250, 990, 272), rrect(865, 261, 125, 10, 5), solid((24, 44, 48)))
for jx, jh, jc in [(790, 70, (52, 86, 88)), (860, 95, (66, 100, 98)),
                   (935, 62, (48, 80, 84))]:
    shape((jx - 30, 250 - jh, jx + 30, 252),
          rrect(jx, 250 - jh / 2, 27, jh / 2, 10), solid(jc))
# hanging pan
shape((880, 330, 985, 500), capsule(932, 335, 932, 395, 7), solid((20, 38, 42)))
shape((880, 390, 985, 500), ellipse(932, 448, 50, 50),
      vgrad((70, 96, 100), (34, 56, 60), 398, 498))
# counter
shape((0, 880, W, H), rrect(512, 960, 540, 90, 8),
      vgrad((150, 96, 58), (96, 56, 34), 880, 1024), soft=3)
shape((0, 872, W, 892), rrect(512, 882, 540, 9, 6), solid((196, 138, 88)))
# warm light pool on counter under robot
shape((150, 850, 890, 1024), ellipse(520, 945, 300, 58),
      lambda x, y, d: (226, 170, 110), soft=70, alpha=0.45)

# ---- tipped flour sack, spilling left ----
shape((95, 760, 360, 950), rrect(225, 858, 118, 72, 26, rot=-0.16),
      vgrad((238, 224, 196), (206, 186, 152), 790, 930))
shape((95, 800, 360, 880), rrect(225, 838, 118, 20, 9, rot=-0.16),
      solid((206, 74, 58)))
shape((165, 795, 265, 895), ellipse(215, 845, 46, 46),
      solid((250, 240, 216)))
shape((185, 815, 245, 875), ellipse(215, 845, 27, 27),
      solid((206, 74, 58)))
shape((300, 790, 420, 900), ellipse(362, 845, 46, 34, rot=0.5),
      solid((250, 244, 230)))
for fx, fy, fr in [(410, 905, 60), (330, 925, 74), (470, 930, 52),
                   (255, 940, 66)]:
    shape((fx - fr - 30, fy - fr // 2 - 30, fx + fr + 30, fy + fr // 2 + 30),
          ellipse(fx, fy, fr, fr * 0.42), solid((252, 246, 234)), soft=22)

# ---- arms first (behind loaf, in front of bg) ----
arm = vgrad((246, 244, 238), (198, 202, 210), 380, 760)
shape((250, 380, 470, 780), capsule(452, 748, 318, 452, 34), arm)
shape((560, 380, 790, 780), capsule(580, 748, 716, 468, 34), arm)

# ---- the loaf: huge, tilted, right flank drooping ----
def crust(x, y, d):
    t = clamp((y - 110) / 420)
    base = mix((232, 164, 84), (156, 92, 42), t)
    n = noise(x, y, 46) * 0.55 + noise(x, y, 13) * 0.45
    base = mix(base, (120, 66, 30), clamp((n - 0.55) * 1.1))
    base = mix(base, (248, 198, 120), clamp((0.42 - n) * 1.2))
    # flour dusting on top
    f = clamp((300 - y) / 190) * clamp(noise(x + 900, y, 60) * 1.7 - 0.55)
    return mix(base, (250, 240, 220), f * 0.85)


shape((120, 90, 940, 560), ellipse(520, 315, 385, 205, rot=-0.13), crust, soft=3)
# drooping right lobe, sagging past the hands
shape((660, 300, 970, 610), ellipse(815, 452, 150, 128, rot=0.42), crust, soft=3)
# left shoulder
shape((110, 180, 420, 480), ellipse(265, 330, 150, 128, rot=-0.3), crust, soft=3)
# rim light top-left
shape((140, 95, 700, 300), capsule(230, 235, 560, 128, 13),
      lambda x, y, d: (255, 220, 150), soft=16)
# opened score slash, cream interior
shape((300, 170, 760, 340), capsule(345, 288, 700, 205, 21),
      vgrad((252, 232, 190), (238, 204, 146), 190, 300), soft=4)
shape((300, 170, 760, 340), capsule(345, 278, 700, 195, 7),
      solid((146, 86, 40)), soft=3)
# stretch cracks on droop
for ax, ay, bx, by in [(760, 400, 845, 470), (720, 460, 800, 525),
                       (820, 370, 885, 430)]:
    shape((min(ax, bx) - 12, min(ay, by) - 12, max(ax, bx) + 12,
           max(ay, by) + 12), capsule(ax, ay, bx, by, 5),
          solid((128, 72, 34)), soft=4)
# steam curls
for sx, ph in [(380, 0.0), (540, 2.1), (690, 4.2)]:
    for k in range(46):
        t = k / 45
        x = sx + math.sin(t * 5.2 + ph) * 26 * (0.4 + t)
        y = 150 - t * 118
        r = 7 + t * 17
        shape((x - r, y - r, x + r, y + r), ellipse(x, y, r, r * 0.8),
              lambda X, Y, d: (245, 248, 246), soft=r * 0.9, alpha=0.10)

# hands gripping underside
for hx, hy in [(312, 448), (722, 472)]:
    shape((hx - 46, hy - 46, hx + 46, hy + 46), ellipse(hx, hy, 42, 42),
          vgrad((250, 248, 242), (205, 208, 216), hy - 42, hy + 42))
    for f in (-18, 0, 18):
        shape((hx + f - 6, hy - 34, hx + f + 6, hy + 6),
              capsule(hx + f, hy - 30, hx + f, hy - 2, 4),
              solid((150, 156, 168)), soft=3)

# ---- robot body ----
shape((370, 700, 670, 960), ellipse(520, 838, 148, 128),
      vgrad((250, 248, 244), (204, 208, 218), 715, 960))
# apron
shape((425, 760, 620, 960), rrect(522, 862, 88, 92, 34),
      vgrad((252, 250, 244), (226, 222, 210), 770, 950))
shape((425, 760, 620, 800), rrect(522, 782, 88, 13, 8), solid((206, 74, 58)))
# flour smears on apron
for fx, fy, fr in [(480, 850, 30), (565, 895, 24), (520, 925, 34)]:
    shape((fx - fr, fy - fr, fx + fr, fy + fr), ellipse(fx, fy, fr, fr * 0.6),
          solid((255, 252, 246)), soft=12)
# neckerchief
shape((445, 700, 600, 775), ellipse(522, 728, 72, 34), solid((214, 66, 52)))
shape((495, 725, 555, 800), ellipse(525, 762, 26, 34), solid((196, 54, 44)))
# legs + red shoes, one kicked out
shape((400, 920, 520, 1010), capsule(472, 945, 448, 982, 20), solid((52, 66, 92)))
shape((560, 920, 720, 1000), capsule(578, 942, 652, 962, 20), solid((52, 66, 92)))
shape((385, 955, 500, 1015), ellipse(442, 986, 52, 24, rot=-0.08),
      vgrad((226, 84, 64), (178, 52, 42), 962, 1010))
shape((620, 930, 745, 1000), ellipse(684, 966, 54, 24, rot=0.18),
      vgrad((226, 84, 64), (178, 52, 42), 942, 990))

# ---- head: big, hopeful, flour-dusted ----
shape((355, 470, 690, 790), ellipse(522, 632, 162, 148),
      vgrad((252, 250, 246), (208, 212, 222), 490, 775))
# ear caps
for ex in (368, 676):
    shape((ex - 30, 600, ex + 30, 680), ellipse(ex, 640, 26, 38),
          vgrad((226, 96, 76), (190, 64, 52), 604, 676))
# antenna, bent, flour ball
shape((545, 440, 660, 540), capsule(560, 505, 628, 452, 8), solid((70, 84, 104)))
shape((600, 415, 680, 490), ellipse(640, 452, 34, 30), solid((252, 248, 238)))
# flour cap on head
shape((400, 478, 650, 580), ellipse(515, 522, 118, 44, rot=-0.1),
      solid((255, 252, 246)), soft=10)
shape((455, 470, 575, 545), ellipse(515, 505, 58, 30), solid((255, 253, 248)),
      soft=12)
# visor face
shape((408, 548, 640, 730), rrect(524, 640, 104, 82, 58),
      vgrad((36, 48, 74), (18, 26, 46), 560, 720))
# left eye: proud squint arc; right eye: big glowing, looking up
shape((438, 600, 515, 655), capsule(452, 632, 478, 612, 9), solid((126, 232, 244)))
shape((438, 600, 515, 655), capsule(478, 612, 504, 632, 9), solid((126, 232, 244)))
shape((545, 585, 615, 670), ellipse(580, 628, 27, 34), solid((140, 238, 250)))
shape((558, 592, 600, 640), ellipse(580, 616, 15, 20), solid((240, 255, 255)))
shape((568, 600, 592, 624), ellipse(580, 612, 8, 11), solid((24, 40, 60)))
# open smile
shape((478, 660, 575, 725), ellipse(526, 684, 40, 27), solid((126, 232, 244)))
shape((478, 655, 575, 700), ellipse(526, 672, 42, 24),
      vgrad((36, 48, 74), (24, 34, 56), 650, 695))
# blush
for bx in (448, 606):
    shape((bx - 55, 640, bx + 55, 730), ellipse(bx, 684, 27, 17),
          lambda x, y, d: (246, 138, 128), soft=20, alpha=0.55)
# flour handprint on right cheek (outside visor)
shape((618, 668, 682, 740), ellipse(650, 706, 24, 27), solid((255, 252, 246)),
      soft=7)
for fx, fy in [(632, 672), (650, 664), (668, 672)]:
    shape((fx - 10, fy - 16, fx + 10, fy + 16), ellipse(fx, fy, 8, 14),
          solid((255, 252, 246)), soft=6)
# flour dust falling around robot
for k in range(90):
    x = 180 + hash2(k, 7) * 680
    y = 430 + hash2(k, 13) * 470
    if 410 < x < 640 and 545 < y < 735:
        x -= 260
    r = 2.0 + hash2(k, 21) * 4.5
    shape((x - r - 3, y - r - 3, x + r + 3, y + r + 3), ellipse(x, y, r, r),
          lambda X, Y, d: (252, 248, 238), soft=3.5)
# vignette
for y in range(H):
    for x in range(0, W, 4):
        d = math.hypot(x - 512, y - 500) / 760
        if d > 0.72:
            a = clamp((d - 0.72) * 0.55)
            for xx in range(x, min(W, x + 4)):
                blend(xx, y, (10, 26, 30), a)


def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += px[y * W * 3:(y + 1) * W * 3]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as f:
        f.write(png)
    os.chmod(path, 0o644)


if __name__ == "__main__":
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    write_png(os.path.join(out, "entry.png"))
