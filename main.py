#!/usr/bin/env python3
"""Sleepy Owl Latte — pure-stdlib procedural illustration, 1024x1024 PNG.

A tiny sleepy owl barista in a sage cafe apron (one eye wide, one half-shut,
feathers ruffled) pours steamed milk from a steel pitcher into a big ceramic
mug, revealing a hilariously crooked latte-art heart: one huge lobe, one
tiny lobe, and a tip bent sideways like a checkmark.
"""
import math, os, random, struct, zlib

W = H = 1024
buf = bytearray(W * H * 3)
rng = random.Random(20261217)


def px(x, y, c, a=1.0):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        if a >= 1.0:
            buf[i], buf[i + 1], buf[i + 2] = c
        else:
            buf[i] = int(buf[i] * (1 - a) + c[0] * a)
            buf[i + 1] = int(buf[i + 1] * (1 - a) + c[1] * a)
            buf[i + 2] = int(buf[i + 2] * (1 - a) + c[2] * a)


def ellipse(cx, cy, rx, ry, c, a=1.0, rot=0.0):
    ca, sa = math.cos(rot), math.sin(rot)
    R = max(rx, ry) + 2
    for y in range(max(0, int(cy - R)), min(H, int(cy + R) + 1)):
        for x in range(max(0, int(cx - R)), min(W, int(cx + R) + 1)):
            dx, dy = x - cx, y - cy
            u = (dx * ca + dy * sa) / rx
            v = (-dx * sa + dy * ca) / ry
            d = u * u + v * v
            if d < 1.0:
                edge = min(1.0, (1.0 - math.sqrt(d)) * min(rx, ry) * 0.9)
                px(x, y, c, a * edge)


def circle(cx, cy, r, c, a=1.0):
    ellipse(cx, cy, r, r, c, a)


def poly(points, c, a=1.0):
    ys = [p[1] for p in points]
    for y in range(max(0, int(min(ys))), min(H, int(max(ys)) + 1)):
        nodes = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            for x in range(max(0, int(nodes[i])), min(W, int(nodes[i + 1]) + 1)):
                px(x, y, c, a)


def rrect(x0, y0, x1, y1, r, c, a=1.0):
    for y in range(max(0, int(y0)), min(H, int(y1) + 1)):
        for x in range(max(0, int(x0)), min(W, int(x1) + 1)):
            dx = max(x0 + r - x, 0, x - (x1 - r))
            dy = max(y0 + r - y, 0, y - (y1 - r))
            if dx * dx + dy * dy <= r * r:
                px(x, y, c, a)


def capsule(x1, y1, x2, y2, w, c, a=1.0):
    steps = max(2, int(math.hypot(x2 - x1, y2 - y1) / 3))
    for i in range(steps + 1):
        t = i / steps
        circle(x1 + (x2 - x1) * t, y1 + (y2 - y1) * t, w, c, a)


def arc(cx, cy, rx, ry, a0, a1, w, c, alpha=1.0):
    steps = 90
    prev = None
    for i in range(steps + 1):
        t = a0 + (a1 - a0) * i / steps
        p = (cx + rx * math.cos(t), cy + ry * math.sin(t))
        if prev:
            capsule(prev[0], prev[1], p[0], p[1], w, c, alpha)
        prev = p


def gradient(top, bottom):
    for y in range(H):
        t = y / H
        c = tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3))
        row = bytes(c) * W
        buf[y * W * 3:(y + 1) * W * 3] = row


# ---------- palette ----------
CREAM = (250, 231, 196); WALL = (246, 214, 170); WALL_D = (232, 190, 138)
BROWN = (146, 96, 58); BROWN_D = (110, 68, 40); BROWN_L = (178, 128, 84)
BELLY = (252, 238, 210); SAGE = (122, 158, 120); SAGE_D = (92, 128, 94)
TERRA = (206, 110, 72); AMBER = (240, 166, 52); INK = (52, 36, 28)
WHITE = (255, 252, 244); STEEL = (196, 204, 210); STEEL_D = (140, 152, 162)
LATTE = (150, 94, 52); LATTE_D = (118, 70, 38); FOAM = (255, 246, 226)
PINK = (244, 160, 140); WOOD = (168, 116, 72); WOOD_D = (138, 90, 52)

# ---------- cafe background ----------
gradient((252, 233, 198), (238, 196, 142))
# arched sunrise window, upper right behind the action
for i in range(46, 0, -1):  # soft glow halo
    ellipse(790, 250, 150 + i * 3, 190 + i * 3, (255, 214, 150), 0.05)
rrect(668, 92, 912, 470, 122, (255, 226, 168))
rrect(688, 112, 892, 450, 104, (255, 205, 130))
circle(790, 330, 74, (255, 176, 92))          # rising sun
circle(790, 330, 56, (255, 196, 116))
for wy in (210, 300, 390):                     # window mullions
    capsule(692, wy, 888, wy, 7, WALL_D)
capsule(790, 116, 790, 446, 7, WALL_D)
arc(790, 214, 102, 102, math.pi, 2 * math.pi, 9, WALL_D)
# shelf with cups, upper left
rrect(52, 252, 330, 272, 8, WOOD_D)
for i, cx in enumerate((96, 160, 224, 288)):
    col = [TERRA, SAGE, (226, 176, 96), (150, 170, 196)][i]
    rrect(cx - 24, 206, cx + 24, 252, 8, col)
    arc(cx + 30, 228, 13, 15, -1.2, 1.2, 5, col)
    ellipse(cx, 208, 24, 6, WHITE, 0.85)
# pendant lamps
for lx in (170, 520, 880):
    capsule(lx, 0, lx, 84, 4, BROWN_D)
    poly([(lx - 46, 132), (lx + 46, 132), (lx + 18, 82), (lx - 18, 82)], TERRA)
    circle(lx, 140, 17, (255, 224, 150))
    ellipse(lx, 150, 90, 46, (255, 220, 150), 0.16)
# bokeh dust in the morning light
for _ in range(90):
    circle(rng.uniform(0, W), rng.uniform(0, 760), rng.uniform(3, 13),
           (255, 238, 200), rng.uniform(0.05, 0.16))
# wooden counter
rrect(-10, 852, 1034, 1034, 6, WOOD)
capsule(0, 852, 1024, 852, 7, WOOD_D)
for i in range(26):  # wood grain
    gy = rng.uniform(872, 1010)
    capsule(rng.uniform(0, 500), gy, rng.uniform(520, 1024), gy + rng.uniform(-6, 6),
            rng.uniform(1.5, 3.5), WOOD_D, 0.35)
ellipse(400, 884, 250, 26, (90, 56, 30), 0.30)   # owl shadow
ellipse(752, 902, 205, 24, (90, 56, 30), 0.30)   # mug shadow

# ---------- the sleepy owl (center-left, big) ----------
OX, OY = 392, 500
# ruffled ear tufts, sticking out at sleepy angles
poly([(OX - 196, OY - 196), (OX - 262, OY - 308), (OX - 128, OY - 248)], BROWN_D)
poly([(OX - 150, OY - 238), (OX - 196, OY - 336), (OX - 84, OY - 262)], BROWN)
poly([(OX + 150, OY - 238), (OX + 216, OY - 322), (OX + 84, OY - 262)], BROWN)
poly([(OX + 196, OY - 196), (OX + 272, OY - 282), (OX + 128, OY - 248)], BROWN_D)
# tail feathers peeking at the side
for k in range(3):
    ellipse(OX - 238, OY + 250 + k * 26, 66, 20, BROWN_D, 1.0, rot=0.5)
# body
ellipse(OX, OY, 238, 282, BROWN)
ellipse(OX, OY - 26, 224, 264, (158, 106, 64))
# feather scallops on the body sides
for row in range(7):
    for col in range(6):
        sx = OX - 196 + col * 78 + (38 if row % 2 else 0)
        sy = OY - 190 + row * 72
        if ((sx - OX) / 215) ** 2 + ((sy - OY) / 258) ** 2 < 0.92:
            arc(sx, sy, 34, 24, 0.15 * math.pi, 0.85 * math.pi, 4, BROWN_D, 0.45)
# cream face heart + belly
ellipse(OX - 92, OY - 128, 104, 116, BELLY)
ellipse(OX + 92, OY - 128, 104, 116, BELLY)
ellipse(OX, OY - 52, 96, 92, BELLY)
ellipse(OX, OY + 150, 158, 168, BELLY)
for row in range(4):  # belly scallops
    for col in range(4):
        sx = OX - 108 + col * 72 + (36 if row % 2 else 0)
        sy = OY + 60 + row * 66
        if ((sx - OX) / 145) ** 2 + ((sy - OY - 150) / 155) ** 2 < 0.9:
            arc(sx, sy, 30, 20, 0.15 * math.pi, 0.85 * math.pi, 4, (226, 196, 150), 0.8)
# stray ruffled head feathers
for (fx, fy, ang) in [(-40, -268, -0.5), (6, -282, 0.1), (52, -266, 0.6), (-96, -240, -0.9)]:
    capsule(OX + fx, OY + fy + 26, OX + fx + 26 * math.sin(ang), OY + fy - 14, 11, BROWN_D)
    circle(OX + fx + 26 * math.sin(ang), OY + fy - 16, 13, BROWN)

# apron: sage bib + skirt, neck strap, pocket with a tiny spoon
capsule(OX - 74, OY - 34, OX - 128, OY + 66, 13, SAGE_D)
capsule(OX + 74, OY - 34, OX + 128, OY + 66, 13, SAGE_D)
poly([(OX - 132, OY + 58), (OX + 132, OY + 58), (OX + 168, OY + 330),
      (OX - 168, OY + 330)], SAGE)
ellipse(OX, OY + 330, 168, 30, SAGE)
poly([(OX - 132, OY + 58), (OX + 132, OY + 58), (OX + 140, OY + 118),
      (OX - 140, OY + 118)], SAGE_D)                      # bib band
capsule(OX - 168, OY + 196, OX + 168, OY + 196, 10, TERRA)  # waist tie
circle(OX + 176, OY + 196, 17, TERRA)                     # bow knot
poly([(OX + 186, OY + 182), (OX + 232, OY + 158), (OX + 224, OY + 206)], TERRA)
poly([(OX + 186, OY + 210), (OX + 230, OY + 240), (OX + 214, OY + 196)], TERRA)
rrect(OX - 66, OY + 232, OX + 66, OY + 322, 16, SAGE_D)   # pocket
capsule(OX - 66, OY + 246, OX + 66, OY + 246, 5, (240, 226, 190))
capsule(OX + 34, OY + 238, OX + 52, OY + 196, 6, STEEL_D)  # spoon handle
ellipse(OX + 56, OY + 186, 13, 18, STEEL, 1.0, rot=0.4)
for i in range(70):  # apron fabric speckle
    circle(rng.uniform(OX - 150, OX + 150), rng.uniform(OY + 70, OY + 330),
           rng.uniform(1.5, 3.5), SAGE_D, 0.35)

# feet in tiny cafe slippers
for fx in (OX - 96, OX + 96):
    ellipse(fx, OY + 368, 62, 24, TERRA)
    ellipse(fx, OY + 358, 54, 18, (222, 132, 92))
    for t in (-30, 0, 30):
        capsule(fx + t, OY + 352, fx + t, OY + 372, 4, (190, 92, 58))

# ---------- face: one eye wide, one half-shut ----------
# wide amber eye (viewer left), staring at the pour
ellipse(OX - 94, OY - 132, 56, 62, WHITE)
circle(OX - 82, OY - 126, 38, AMBER)
circle(OX - 78, OY - 122, 21, INK)
circle(OX - 88, OY - 140, 9, WHITE)
circle(OX - 66, OY - 108, 4.5, WHITE)
arc(OX - 94, OY - 132, 58, 64, math.pi * 1.05, math.pi * 1.95, 7, BROWN_D)
# half-shut eye (viewer right): droopy lid, lashes, sleepy crescent
ellipse(OX + 94, OY - 132, 56, 62, WHITE)
circle(OX + 102, OY - 112, 34, AMBER)
circle(OX + 104, OY - 108, 18, INK)
lid = [(OX + 94 + 58 * math.cos(math.pi + i / 40 * math.pi),
        OY - 132 + 64 * math.sin(math.pi + i / 40 * math.pi)) for i in range(41)]
lid += [(OX + 94 + 58 * math.cos(i / 40 * math.pi),
         OY - 118 + 16 * math.sin(i / 40 * math.pi)) for i in range(41)]
poly(lid, BROWN_L)
for row in range(2):
    for col in range(3):
        arc(OX + 62 + col * 32, OY - 168 + row * 30, 15, 10,
            0.15 * math.pi, 0.85 * math.pi, 3.5, BROWN_D, 0.55)
arc(OX + 94, OY - 118, 58, 34, 0.08 * math.pi, 0.92 * math.pi, 8, BROWN_D)
for lx in (-38, 0, 38):  # droopy lashes
    capsule(OX + 94 + lx, OY - 92, OX + 94 + lx * 1.15, OY - 74, 5, BROWN_D)
# raised brow over wide eye, flat sleepy brow over shut eye
arc(OX - 94, OY - 196, 52, 26, math.pi * 1.15, math.pi * 1.85, 9, BROWN_D)
capsule(OX + 48, OY - 204, OX + 140, OY - 196, 9, BROWN_D)
# rosy cheeks + small beak, slightly open in concentration
ellipse(OX - 158, OY - 56, 40, 24, PINK, 0.75)
ellipse(OX + 158, OY - 56, 40, 24, PINK, 0.75)
poly([(OX - 30, OY - 84), (OX + 30, OY - 84), (OX, OY - 38)], (244, 150, 52))
poly([(OX - 22, OY - 52), (OX + 22, OY - 52), (OX, OY - 26)], (222, 116, 40))
ellipse(OX, OY - 44, 13, 8, (150, 66, 34))  # open mouth gap
# sleepy "z" puffs drifting from the droopy side
for (zx, zy, s, al) in [(OX + 238, OY - 262, 26, 0.95), (OX + 292, OY - 330, 36, 0.8),
                        (OX + 356, OY - 414, 48, 0.6)]:
    capsule(zx - s * 0.6, zy - s * 0.6, zx + s * 0.6, zy - s * 0.6, s * 0.22, (120, 140, 190), al)
    capsule(zx + s * 0.6, zy - s * 0.6, zx - s * 0.6, zy + s * 0.6, s * 0.22, (120, 140, 190), al)
    capsule(zx - s * 0.6, zy + s * 0.6, zx + s * 0.6, zy + s * 0.6, s * 0.22, (120, 140, 190), al)

# ---------- wings + pitcher + milk stream ----------
# left wing resting on the counter, droopy
ellipse(OX - 226, OY + 150, 58, 150, BROWN_D, 1.0, rot=0.35)
ellipse(OX - 218, OY + 140, 44, 132, BROWN, 1.0, rot=0.35)
for k in range(4):
    arc(OX - 232 + k * 6, OY + 60 + k * 58, 30, 20, 0.2 * math.pi, 0.9 * math.pi, 4, BROWN_D, 0.6)
# right wing stretched out holding the pitcher
ellipse(OX + 248, OY + 66, 128, 52, BROWN_D, 1.0, rot=-0.42)
ellipse(OX + 240, OY + 58, 114, 42, BROWN, 1.0, rot=-0.42)
for k in range(4):
    arc(OX + 176 + k * 44, OY + 84 - k * 20, 26, 17, 0.1 * math.pi, 0.9 * math.pi, 4, BROWN_D, 0.6)
# steel milk pitcher, tilted, spout toward the mug
PX, PY = 692, 512
poly([(PX - 62, PY - 66), (PX + 58, PY - 96), (PX + 84, PY + 62),
      (PX + 40, PY + 104), (PX - 44, PY + 96), (PX - 74, PY + 30)], STEEL)
poly([(PX + 58, PY - 96), (PX + 104, PY - 78), (PX + 72, PY - 40)], STEEL_D)  # spout
ellipse(PX - 2, PY - 80, 62, 17, STEEL_D, 1.0, rot=-0.22)
ellipse(PX - 2, PY - 82, 52, 12, FOAM, 1.0, rot=-0.22)   # milk surface
capsule(PX - 52, PY - 40, PX - 36, PY + 78, 15, WHITE, 0.55)  # shine
arc(PX - 84, PY + 6, 34, 52, math.pi * 0.55, math.pi * 1.5, 13, STEEL_D)  # handle
for fx in (0, 26, 52):  # wing-tip "fingers" gripping the handle
    ellipse(PX - 96 + fx * 0.4, PY - 26 + fx, 17, 26, BROWN_D, 1.0, rot=0.5)
# the milk stream: a clean white arc from spout to mug
for i in range(61):
    t = i / 60
    sx = (1 - t) ** 2 * 792 + 2 * (1 - t) * t * 806 + t * t * 730
    sy = (1 - t) ** 2 * 448 + 2 * (1 - t) * t * 560 + t * t * 716
    circle(sx, sy, 12 - 4.5 * t, FOAM)
    circle(sx - 3, sy, 4.5, WHITE)
for (dx, dy, dr) in [(806, 540, 7), (822, 610, 6), (800, 664, 5)]:  # stray droplets
    circle(dx, dy, dr, FOAM)

# ---------- the big ceramic mug + crooked heart ----------
MX, MY = 748, 792
arc(MX + 196, MY + 6, 58, 72, -1.25, 1.25, 30, TERRA)        # handle
arc(MX + 196, MY + 6, 58, 72, -1.25, 1.25, 16, (222, 132, 92))
rrect(MX - 196, MY - 78, MX + 196, MY + 108, 44, TERRA)       # mug body
rrect(MX - 196, MY + 40, MX + 196, MY + 108, 44, (196, 98, 62))
capsule(MX - 152, MY - 36, MX - 152, MY + 66, 13, WHITE, 0.28)  # glaze shine
for i in range(9):  # polka dots on the mug
    circle(MX - 150 + (i % 5) * 74, MY + 58 + (i // 5) * 40, 10, CREAM, 0.8)
ellipse(MX, MY - 78, 196, 58, (240, 200, 170))                # rim
ellipse(MX, MY - 80, 182, 50, LATTE)                          # latte surface
ellipse(MX, MY - 82, 164, 42, LATTE_D)
ellipse(MX - 60, MY - 92, 84, 22, LATTE, 0.8)
# THE crooked heart: huge left lobe, tiny right lobe, tip bent like a check
heart = []
for i in range(121):
    t = i / 120 * 2 * math.pi
    hx = 16 * math.sin(t) ** 3
    hy = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
    # warp: stretch the left side, squash the right, bend the tip sideways
    scale_x = 6.9 if hx < 0 else 2.4
    bend = 62 * max(0.0, (-hy - 4) / 13) ** 1.6
    heart.append((MX - 18 + hx * scale_x + bend, MY - 80 - hy * 3.15))
poly(heart, FOAM)
# foam dribble escaping over the rim + a splat on the counter
capsule(MX + 128, MY - 66, MX + 150, MY - 6, 13, FOAM)
circle(MX + 152, MY + 4, 15, FOAM)
ellipse(MX + 196, MY + 122, 42, 11, FOAM, 0.9)
circle(MX + 246, MY + 118, 9, FOAM, 0.9)
# steam curls
for sx, ph in [(MX - 96, 0.0), (MX - 6, 2.1), (MX + 88, 4.2)]:
    prev = None
    for i in range(41):
        t = i / 40
        p = (sx + 26 * math.sin(ph + t * 5.2), MY - 150 - t * 168)
        if prev:
            capsule(prev[0], prev[1], p[0], p[1], 5 - 2 * t, WHITE, 0.34)
        prev = p

# ---------- finish: grain + vignette ----------
for _ in range(5200):
    x, y = rng.randrange(W), rng.randrange(H)
    px(x, y, (255, 244, 220) if rng.random() < 0.5 else (120, 80, 50), 0.07)
for y in range(H):
    for x in range(W):
        d = math.hypot(x - 512, y - 500) / 760
        if d > 0.72:
            px(x, y, (96, 58, 34), min(0.34, (d - 0.72) * 0.85))

raw = b"".join(b"\x00" + bytes(buf[y * W * 3:(y + 1) * W * 3]) for y in range(H))


def chunk(tag, data):
    c = struct.pack(">I", len(data)) + tag + data
    return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)


png = (b"\x89PNG\r\n\x1a\n"
       + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
       + chunk(b"IDAT", zlib.compress(raw, 9))
       + chunk(b"IEND", b""))
try:
    os.makedirs("/output", exist_ok=True)
    out = "/output/entry.png"
    with open(out, "wb") as f:
        f.write(png)
except OSError:
    out = "entry.png"
    with open(out, "wb") as f:
        f.write(png)
print("wrote", out, len(png), "bytes")
