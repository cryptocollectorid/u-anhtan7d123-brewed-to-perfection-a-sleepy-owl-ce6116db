#!/usr/bin/env python3
"""Brewed to Perfection: a sleepy owl barista's first latte art.

Pure-stdlib raster illustration. Drawn on a 2x supersampled canvas with
scanline-filled shapes, box-downsampled to 1024x1024, PNG-encoded with zlib.
"""
import math
import os
import struct
import zlib
from pathlib import Path

SS = 2
W = H = 1024
CW = CH = W * SS

# palette (RGB)
INK = (74, 44, 26)
WALL_TOP = (250, 231, 199)
WALL_BOT = (238, 205, 164)
WOOD = (146, 94, 58)
WOOD_D = (112, 68, 40)
WOOD_L = (178, 124, 78)
CREAM = (255, 244, 222)
PAPER = (255, 250, 238)
BROWN = (146, 96, 60)
BROWN_D = (110, 68, 40)
BROWN_L = (182, 132, 86)
BELLY = (247, 226, 190)
APRON = (58, 128, 116)
APRON_D = (40, 98, 88)
APRON_L = (92, 162, 146)
TERRA = (196, 82, 58)
TERRA_D = (156, 58, 40)
TERRA_L = (224, 122, 90)
COFFEE = (92, 52, 30)
COFFEE_L = (128, 78, 44)
FOAM = (255, 240, 210)
STEEL = (196, 204, 210)
STEEL_D = (140, 152, 160)
STEEL_L = (232, 238, 242)
AMBER = (240, 166, 52)
PINK = (244, 160, 150)
SKY = (178, 220, 232)
SUN = (252, 204, 92)
LEAF = (96, 156, 96)
BLUE_Z = (110, 150, 196)


class Canvas:
    def __init__(self):
        self.buf = bytearray(CW * CH * 3)

    def _span(self, y, x0, x1, color):
        if y < 0 or y >= CH:
            return
        x0 = max(0, x0)
        x1 = min(CW - 1, x1)
        if x1 < x0:
            return
        i = (y * CW + x0) * 3
        n = x1 - x0 + 1
        self.buf[i:i + n * 3] = bytes(color) * n

    def poly(self, pts, color):
        """Scanline polygon fill. Points in 1024-space."""
        p = [(x * SS, y * SS) for x, y in pts]
        ys = [q[1] for q in p]
        y0 = max(0, int(math.floor(min(ys))))
        y1 = min(CH - 1, int(math.ceil(max(ys))))
        n = len(p)
        for y in range(y0, y1 + 1):
            yc = y + 0.5
            xs = []
            for i in range(n):
                ax, ay = p[i]
                bx, by = p[(i + 1) % n]
                if (ay <= yc < by) or (by <= yc < ay):
                    xs.append(ax + (yc - ay) * (bx - ax) / (by - ay))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self._span(y, int(math.ceil(xs[i])), int(math.floor(xs[i + 1])), color)

    def ellipse(self, cx, cy, rx, ry, color, rot=0.0):
        pts = []
        cr, sr = math.cos(rot), math.sin(rot)
        for i in range(72):
            t = 2 * math.pi * i / 72
            ex, ey = rx * math.cos(t), ry * math.sin(t)
            pts.append((cx + ex * cr - ey * sr, cy + ex * sr + ey * cr))
        self.poly(pts, color)

    def circle(self, cx, cy, r, color):
        self.ellipse(cx, cy, r, r, color)

    def rect(self, x, y, w, h, color):
        self.poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], color)

    def rrect(self, x, y, w, h, r, color):
        pts = []
        for cx, cy, a0 in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0),
                           (x + r, y + h - r, 90), (x + r, y + r, 180)):
            for i in range(9):
                a = math.radians(a0 + 90 * i / 8)
                pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
        self.poly(pts, color)

    def line(self, a, b, width, color):
        dx, dy = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln * width / 2, dx / ln * width / 2
        self.poly([(a[0] + nx, a[1] + ny), (b[0] + nx, b[1] + ny),
                   (b[0] - nx, b[1] - ny), (a[0] - nx, a[1] - ny)], color)
        self.circle(a[0], a[1], width / 2, color)
        self.circle(b[0], b[1], width / 2, color)

    def polyline(self, pts, width, color):
        for i in range(len(pts) - 1):
            self.line(pts[i], pts[i + 1], width, color)

    def arc(self, cx, cy, rx, ry, a0, a1, width, color, rot=0.0):
        pts = []
        cr, sr = math.cos(rot), math.sin(rot)
        steps = max(8, int(abs(a1 - a0) / 6))
        for i in range(steps + 1):
            t = math.radians(a0 + (a1 - a0) * i / steps)
            ex, ey = rx * math.cos(t), ry * math.sin(t)
            pts.append((cx + ex * cr - ey * sr, cy + ex * sr + ey * cr))
        self.polyline(pts, width, color)

    def vgrad(self, top, bot):
        for y in range(CH):
            f = y / (CH - 1)
            c = tuple(int(top[i] + (bot[i] - top[i]) * f) for i in range(3))
            self._span(y, 0, CW - 1, c)


def heart_pts(cx, cy, w, h, tilt_deg, crooked=True):
    """Parametric heart; crooked version: giant left lobe, droopy right
    lobe, tip bent sideways like it gave up halfway."""
    pts = []
    tilt = math.radians(tilt_deg)
    for i in range(90):
        t = 2 * math.pi * i / 90
        x = 16 * math.sin(t) ** 3
        y = (13 * math.cos(t) - 5 * math.cos(2 * t)
             - 2 * math.cos(3 * t) - math.cos(4 * t))
        x /= 17.0
        y /= 17.0
        if crooked:
            if x > 0:            # right lobe shrinks and sags
                x *= 0.44
                y = y * 0.76 - 0.16
            else:                # left lobe over-inflates
                x *= 1.22
                y *= 1.10
            if y < -0.25:        # tip bends hard to the left
                x -= 0.46 * (-y - 0.25)
        px, py = x * w / 2, -y * h / 2
        pts.append((cx + px * math.cos(tilt) - py * math.sin(tilt),
                    cy + px * math.sin(tilt) + py * math.cos(tilt)))
    return pts


def draw(c):
    c.vgrad(WALL_TOP, WALL_BOT)

    # ---- cafe background (kept quiet) ----
    # arched morning window, left
    c.rrect(56, 64, 252, 392, 120, WOOD_D)
    c.rrect(72, 80, 220, 360, 106, SKY)
    c.circle(150, 190, 52, SUN)
    c.circle(150, 190, 66, (252, 220, 140))
    c.circle(150, 190, 52, SUN)
    hill = [(76, 440), (76, 396)] + [
        (76 + 216 * i / 20, 396 - 44 * math.sin(math.pi * i / 20))
        for i in range(21)] + [(292, 440)]
    c.poly(hill, (150, 196, 140))
    hill2 = [(76, 440), (76, 424)] + [
        (76 + 216 * i / 20, 424 - 30 * math.sin(math.pi * (0.25 + 0.75 * i / 20)))
        for i in range(21)] + [(292, 440)]
    c.poly(hill2, (120, 176, 118))
    c.line((182, 84), (182, 436), 10, WOOD_D)
    c.line((76, 262), (288, 262), 10, WOOD_D)
    # shelf with jars, right
    c.rrect(716, 238, 256, 18, 8, WOOD)
    c.rrect(716, 252, 256, 8, 4, WOOD_D)
    for jx, jc, jh in ((736, TERRA, 64), (800, APRON, 84), (872, AMBER, 56)):
        c.rrect(jx, 238 - jh, 48, jh, 10, jc)
        c.rrect(jx + 4, 238 - jh - 12, 40, 16, 6, WOOD_D)
        c.rrect(jx + 8, 238 - jh + 12, 12, jh - 28, 6, (255, 255, 255))
    # hanging lamps
    for lx in (880,):
        c.line((lx, 0), (lx, 74), 6, INK)
        c.poly([(lx - 52, 128), (lx + 52, 128), (lx + 26, 72), (lx - 26, 72)], TERRA_D)
        c.ellipse(lx, 132, 30, 12, SUN)
    # bunting
    bunt = [TERRA, AMBER, APRON, PINK, SKY]
    for i in range(9):
        bx = 330 + i * 74
        by = 44 + 26 * math.sin(i / 8 * math.pi)
        c.poly([(bx, by), (bx + 44, by + 4), (bx + 22, by + 46)], bunt[i % 5])

    # ---- counter ----
    c.rect(0, 812, 1024, 212, WOOD)
    c.rect(0, 812, 1024, 26, WOOD_L)
    c.rect(0, 838, 1024, 8, WOOD_D)
    for px in range(70, 1024, 150):
        c.rrect(px, 884, 104, 104, 12, WOOD_D)
        c.rrect(px + 8, 892, 88, 88, 10, WOOD)

    # ================= OWL =================
    OX, OY = 398, 500          # body centre
    # ear tufts, ruffled zigzags
    c.poly([(252, 300), (196, 168), (268, 222), (282, 150), (322, 240),
            (330, 286)], BROWN_D)
    c.poly([(548, 296), (616, 176), (540, 226), (520, 148), (478, 242),
            (472, 288)], BROWN_D)
    # ruffled crown feathers sticking up at odd angles
    c.poly([(356, 236), (344, 166), (390, 204), (410, 142), (434, 208),
            (472, 168), (458, 242), (406, 218)], BROWN_D)
    # body
    c.ellipse(OX, OY, 232, 302, INK)
    c.ellipse(OX, OY, 222, 292, BROWN)
    # side ruffle feathers
    for sx, sgn in ((196, -1), (600, 1)):
        for k in range(3):
            fy = 470 + k * 78
            c.poly([(sx, fy), (sx + sgn * 52, fy + 34), (sx + sgn * 6, fy + 62)],
                   BROWN_D)
    # belly
    c.ellipse(OX, 636, 156, 176, BELLY)
    # face disc (two overlapping lobes)
    c.ellipse(330, 398, 118, 128, CREAM)
    c.ellipse(470, 398, 118, 128, CREAM)
    c.ellipse(OX, 452, 108, 96, CREAM)

    # ---- eyes: left half-shut, right wide and earnest ----
    # right (viewer) eye, open, staring down at the mug
    c.ellipse(478, 404, 62, 70, INK)
    c.ellipse(478, 404, 54, 62, PAPER)
    c.circle(494, 426, 37, AMBER)
    c.circle(494, 426, 37, AMBER)
    c.arc(494, 426, 37, 37, 0, 360, 5, INK)
    c.circle(498, 430, 19, INK)
    c.circle(488, 416, 8, PAPER)
    c.circle(508, 442, 4, PAPER)
    # left eye, half-shut: lid dragged down over most of it
    c.ellipse(318, 404, 62, 70, INK)
    c.ellipse(318, 404, 54, 62, PAPER)
    c.circle(334, 434, 34, AMBER)
    c.circle(338, 438, 17, INK)
    c.circle(330, 428, 6, PAPER)
    # heavy eyelid following the eye's curve, sagging lower on the outside
    lid = []
    for i in range(21):                      # top edge = eye outline arc
        t = math.pi + math.pi * i / 20
        lid.append((318 + 56 * math.cos(t), 404 + 64 * math.sin(t)))
    for i in range(20, -1, -1):              # bottom edge = droopy curve
        f = i / 20
        lid.append((318 - 56 + 112 * f,
                    412 + 24 * math.sin(math.pi * f) - 12 * f))
    c.poly(lid, BROWN_L)
    c.polyline([(264, 414), (300, 436), (344, 434), (372, 402)], 11, INK)
    # droopy lashes on the shut eye
    for lx, ly in ((288, 432), (322, 438), (352, 428)):
        c.line((lx, ly), (lx - 5, ly + 19), 7, INK)
    # brows: one drooping, one raised in concentration
    c.polyline([(262, 322), (318, 306), (372, 324)], 13, BROWN_D)
    c.polyline([(428, 300), (486, 282), (540, 302)], 13, BROWN_D)
    # under-eye sleepy crease
    c.arc(478, 452, 44, 30, 25, 155, 6, BROWN_L)
    # beak, small and slightly open, tongue tip of concentration
    c.poly([(372, 462), (428, 462), (400, 504)], (232, 138, 44))
    c.poly([(372, 462), (428, 462), (400, 504)], (232, 138, 44))
    c.polyline([(374, 464), (400, 502), (426, 464)], 6, INK)
    c.ellipse(424, 492, 17, 11, PINK, rot=0.5)
    # blush
    c.ellipse(272, 486, 34, 20, PINK)
    c.ellipse(530, 486, 34, 20, PINK)

    # ---- apron ----
    c.line((344, 552), (336, 612), 18, APRON_D)   # neck straps
    c.line((458, 552), (466, 612), 18, APRON_D)
    # bib with a curved neckline flaring into a skirt
    apron = [(330, 606), (366, 628), (402, 634), (438, 628), (472, 606),
             (492, 700), (524, 812), (280, 812), (312, 700)]
    c.poly([(x + (8 if x > OX else -8), y + 6) for x, y in apron], INK)
    c.poly(apron, APRON)
    c.poly([(330, 606), (366, 628), (402, 634), (438, 628), (472, 606),
            (480, 664), (324, 664)], APRON_L)
    c.line((292, 700), (512, 700), 10, APRON_D)   # waistband
    # bow at the side
    c.ellipse(268, 700, 34, 20, APRON_D, rot=-0.5)
    c.ellipse(268, 736, 32, 19, APRON_D, rot=0.6)
    c.circle(282, 716, 13, APRON)
    # pocket with a stitched (straight!) little heart for irony
    c.rrect(356, 724, 92, 74, 12, APRON_D)
    c.rrect(364, 732, 76, 58, 9, APRON)
    c.poly(heart_pts(402, 760, 44, 42, 0, crooked=False), CREAM)

    # left wing, hanging sleepily
    c.ellipse(206, 640, 58, 138, INK, rot=0.28)
    c.ellipse(206, 640, 49, 129, BROWN_D, rot=0.28)
    for k in range(3):
        c.polyline([(182 + k * 10, 572 + k * 56), (208 + k * 10, 606 + k * 56),
                    (194 + k * 10, 640 + k * 56)], 6, BROWN_L)
    # feet peeking under the counter edge... (on a stool, mostly hidden)
    c.ellipse(330, 820, 34, 14, (232, 138, 44))
    c.ellipse(470, 820, 34, 14, (232, 138, 44))

    # sleepy Zzz drifting up
    def zed(cx, cy, s, col):
        c.polyline([(cx - s, cy - s), (cx + s, cy - s), (cx - s, cy + s),
                    (cx + s, cy + s)], max(7, s * 0.34), col)
    zed(618, 332, 14, BLUE_Z)
    zed(658, 274, 20, BLUE_Z)
    zed(690, 200, 25, BLUE_Z)
    # effort sweat bead
    c.poly([(586, 372), (606, 414), (586, 432), (566, 414)], SKY)
    c.circle(586, 416, 17, SKY)
    c.circle(579, 408, 6, PAPER)

    # ================= MUG (oversized, foreground) =================
    MX, MY = 748, 806           # coffee surface centre
    # saucer
    c.ellipse(MX, 972, 216, 34, INK)
    c.ellipse(MX, 966, 208, 32, CREAM)
    c.ellipse(MX, 964, 150, 22, (232, 214, 182))
    # handle
    c.arc(918, 878, 62, 66, -78, 82, 34, INK)
    c.arc(918, 878, 62, 66, -78, 82, 22, TERRA)
    # body
    body = [(MX - 188, MY), (MX + 188, MY), (MX + 164, 950), (MX - 164, 950)]
    c.poly([(x + (7 if x > MX else -7), y + 7) for x, y in body], INK)
    c.poly(body, TERRA)
    c.poly([(MX - 188, MY), (MX - 96, MY), (MX - 110, 950), (MX - 164, 950)],
           TERRA_L)
    c.ellipse(MX, 950, 164, 26, TERRA_D)
    # little cream owl-face motif printed on the mug
    c.circle(MX - 34, 892, 15, CREAM)
    c.circle(MX + 34, 892, 15, CREAM)
    c.circle(MX - 34, 892, 7, INK)
    c.circle(MX + 34, 892, 7, INK)
    c.poly([(MX - 13, 908), (MX + 13, 908), (MX, 926)], CREAM)
    # rim + coffee
    c.ellipse(MX, MY, 196, 68, INK)
    c.ellipse(MX, MY, 188, 62, CREAM)
    c.ellipse(MX, MY, 172, 54, COFFEE)
    c.ellipse(MX - 40, MY - 8, 110, 34, COFFEE_L)
    c.ellipse(MX, MY, 172, 54, COFFEE)
    # THE crooked heart: huge lopsided foam heart, squashed by perspective
    c.poly(heart_pts(MX - 6, MY + 4, 252, 104, -13), (214, 178, 138))
    c.poly(heart_pts(MX - 6, MY, 240, 98, -13), FOAM)
    # foam splodge trail + one drip escaping over the rim
    c.circle(MX + 118, MY - 26, 13, FOAM)
    c.circle(MX + 146, MY - 12, 9, FOAM)
    c.circle(MX - 138, MY + 20, 10, FOAM)
    c.polyline([(MX - 168, MY + 34), (MX - 176, MY + 78)], 15, FOAM)
    c.circle(MX - 176, MY + 86, 11, FOAM)

    # ================= PITCHER + POUR =================
    # right wing reaching out to the pitcher handle
    c.ellipse(590, 606, 96, 46, INK, rot=-0.42)
    c.ellipse(590, 606, 88, 38, BROWN_D, rot=-0.42)
    for k in range(3):
        c.arc(556 + k * 34, 622 - k * 14, 26, 20, 200, 340, 6, BROWN_L)
    # milk stream first (pitcher spout drawn over its top)
    stream = [(716, 612), (738, 618), (742, 700), (738, 782), (722, 782),
              (720, 696)]
    c.poly(stream, (232, 226, 210))
    c.poly([(724, 616), (734, 620), (736, 780), (726, 780)], PAPER)
    for dx, dy, dr in ((706, 742, 7), (756, 720, 6), (762, 764, 8),
                       (700, 778, 6)):
        c.circle(dx, dy, dr, PAPER)
    # tilted steel pitcher
    jug = [(596, 512), (700, 548), (736, 606), (700, 622), (668, 692),
           (584, 664), (566, 566)]
    c.poly([(x + 6, y + 6) for x, y in jug], INK)
    c.poly(jug, STEEL)
    c.poly([(596, 512), (640, 526), (622, 676), (584, 664), (566, 566)],
           STEEL_L)
    c.poly([(668, 692), (700, 622), (736, 606), (700, 700)], STEEL_D)
    # milk surface inside the spout lip
    c.ellipse(660, 538, 52, 17, PAPER, rot=0.32)
    c.ellipse(660, 538, 40, 12, FOAM, rot=0.32)
    # handle gripped by wing tips
    c.arc(578, 584, 44, 52, 96, 268, 26, INK)
    c.arc(578, 584, 44, 52, 96, 268, 15, STEEL_D)
    c.ellipse(556, 612, 34, 44, BROWN_D, rot=0.35)   # wing tip gripping handle
    for k in range(3):
        c.line((540 + k * 16, 586), (534 + k * 16, 630), 6, BROWN_L)

    # steam curls rising past the mug
    for sx, ph in ((856, 0.0), (908, 1.6)):
        pts = [(sx + 22 * math.sin(ph + i * 0.55), 756 - i * 26)
               for i in range(7)]
        c.polyline(pts, 11, (255, 250, 240))

    # scattered coffee beans + croissant plate, bottom-left foreground
    c.ellipse(150, 946, 118, 26, CREAM)
    c.ellipse(150, 940, 104, 22, (232, 214, 182))
    for k, (bx, by, br) in enumerate(((96, 918, 34), (140, 904, 42),
                                      (188, 918, 34))):
        c.ellipse(bx, by, br, br * 0.72, (216, 150, 84), rot=(k - 1) * 0.5)
        c.arc(bx, by, br * 0.62, br * 0.44, 200, 340, 6, (176, 112, 56),
              rot=(k - 1) * 0.5)
    for bx, by in ((492, 958), (536, 976), (452, 982), (920, 992)):
        c.ellipse(bx, by, 17, 12, COFFEE, rot=0.6)
        c.arc(bx, by, 12, 7, 190, 350, 4, COFFEE_L, rot=0.6)


def encode_png(c):
    src = c.buf
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        row0 = (2 * y) * CW * 3
        row1 = (2 * y + 1) * CW * 3
        for x in range(W):
            i0 = row0 + 6 * x
            i1 = row1 + 6 * x
            raw.append((src[i0] + src[i0 + 3] + src[i1] + src[i1 + 3]) >> 2)
            raw.append((src[i0 + 1] + src[i0 + 4] + src[i1 + 1] + src[i1 + 4]) >> 2)
            raw.append((src[i0 + 2] + src[i0 + 5] + src[i1 + 2] + src[i1 + 5]) >> 2)

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    canvas = Canvas()
    draw(canvas)
    out = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output") / "entry.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(encode_png(canvas))


if __name__ == "__main__":
    main()
