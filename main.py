#!/usr/bin/env python3
"""One Image: The Fridge at 3 A.M.

A single deterministic frame drawn with Pillow: the fridge light snaps on
like an interrogation spotlight and freezes a cake slice mid-escape --
backpack on, tiptoeing for the crack of the open door -- while the milk
carton guard points in alarm and the shelf party stops dead behind them.
No words in the picture; a wall clock with its hands at 3:00 tells the time.

Writes /output/entry.png (1024x1024). An optional argv[1] overrides the
output path for local previews.
"""

import math
import os
import sys

from PIL import Image, ImageDraw

S = 2                      # supersample factor, downscaled at the end
W = H = 1024

INK = (24, 32, 56)         # outlines
NIGHT = (13, 20, 42)       # darkness outside the fridge
WALL = (196, 226, 238)     # fridge interior
WALL_D = (164, 205, 224)
SHELF = (232, 246, 250)
DOOR_GLOW = (255, 238, 168)
LIGHT = (255, 224, 110)
PINK = (244, 114, 158)
PINK_D = (219, 76, 128)
SPONGE = (250, 205, 120)
CREAM = (255, 243, 214)
CHERRY = (214, 40, 66)
MILK_BLUE = (58, 124, 196)
GREEN = (84, 160, 72)
GREEN_D = (52, 120, 54)
TEAL = (32, 150, 150)
RED = (226, 62, 62)
WHITE = (255, 255, 255)


def p(x, y):
    return (x * S, y * S)


def box(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


class Pen:
    def __init__(self, draw):
        self.d = draw

    def poly(self, pts, fill, outline=INK, width=6):
        self.d.polygon([p(x, y) for x, y in pts], fill=fill)
        if outline:
            self.d.line([p(x, y) for x, y in pts] + [p(*pts[0])],
                        fill=outline, width=width * S, joint="curve")

    def rect(self, x0, y0, x1, y1, fill, outline=INK, width=6, radius=0):
        if radius:
            self.d.rounded_rectangle(box(x0, y0, x1, y1), radius=radius * S,
                                     fill=fill, outline=outline,
                                     width=width * S if outline else 1)
        else:
            self.d.rectangle(box(x0, y0, x1, y1), fill=fill,
                             outline=outline,
                             width=width * S if outline else 1)

    def ellipse(self, x0, y0, x1, y1, fill, outline=INK, width=6):
        self.d.ellipse(box(x0, y0, x1, y1), fill=fill, outline=outline,
                       width=width * S if outline else 1)

    def circle(self, cx, cy, r, fill, outline=INK, width=6):
        self.ellipse(cx - r, cy - r, cx + r, cy + r, fill, outline, width)

    def line(self, pts, fill=INK, width=8):
        self.d.line([p(x, y) for x, y in pts], fill=fill,
                    width=width * S, joint="curve")
        for x, y in (pts[0], pts[-1]):          # round caps
            r = width / 2
            self.d.ellipse(box(x - r, y - r, x + r, y + r), fill=fill)

    def arc(self, x0, y0, x1, y1, start, end, fill=INK, width=6):
        self.d.arc(box(x0, y0, x1, y1), start, end, fill=fill,
                   width=width * S)

    def eyes(self, cx, cy, gap, r, look=(0, 0), brow=0):
        """Two wide cartoon eyes; `look` shifts the pupils, `brow` slants."""
        for sgn in (-1, 1):
            ex = cx + sgn * gap
            self.ellipse(ex - r, cy - r * 1.18, ex + r, cy + r * 1.18,
                         WHITE, width=5)
            px, py = ex + look[0], cy + look[1]
            self.circle(px, py, r * 0.42, INK, outline=None)
            self.circle(px + r * 0.14, py - r * 0.16, r * 0.13, WHITE,
                        outline=None)
            if brow:
                y_in = cy - r * 1.55 - brow
                y_out = cy - r * 1.55 + brow
                self.line([(ex - sgn * r, y_in), (ex + sgn * r, y_out)],
                          width=6)


def backdrop(pen):
    """Night, fridge shell, open-door crack of warm light, shelves."""
    pen.rect(0, 0, W, H, NIGHT, outline=None)
    # interior
    pen.rect(48, 40, 908, 984, WALL, width=8, radius=36)
    pen.rect(48, 40, 908, 210, WALL_D, outline=None)          # ceiling shade
    pen.rect(48, 880, 908, 984, WALL_D, outline=None)         # floor shade
    # the crack of the open door: warm escape route on the right
    pen.rect(908, 40, 984, 984, DOOR_GLOW, width=8)
    pen.rect(940, 40, 984, 984, (255, 214, 120), outline=None)
    pen.line([(958, 430), (958, 610)], fill=(150, 104, 52), width=14)
    pen.poly([(908, 852), (908, 984), (706, 984)], (252, 236, 180),
             outline=None)          # warm spill: the way out
    # shelves
    for y in (372,):
        pen.rect(72, y, 884, y + 20, SHELF, width=6, radius=8)
    pen.line([(72, 884), (884, 884)], fill=INK, width=6)
    # ceiling vent slits
    for i in range(4):
        pen.line([(716 + i * 34, 78), (716 + i * 34, 112)],
                  fill=WALL, width=9)


def clock(pen, cx=150, cy=150, r=62):
    """Hands at exactly 3:00 -- the only 'text' the joke needs."""
    pen.circle(cx, cy, r, WHITE, width=7)
    for a in range(0, 360, 30):
        rad = math.radians(a)
        pen.line([(cx + (r - 13) * math.sin(rad), cy - (r - 13) * math.cos(rad)),
                  (cx + (r - 5) * math.sin(rad), cy - (r - 5) * math.cos(rad))],
                 width=5)
    pen.line([(cx, cy), (cx + r - 24, cy)], width=9)          # hour -> 3
    pen.line([(cx, cy), (cx, cy - r + 16)], width=7)          # minute -> 12
    pen.circle(cx, cy, 7, RED, width=4)


def shelf_party(pen):
    """The secret night life, frozen mid-party on the top shelf."""
    # ketchup bottle, caught dancing
    pen.rect(258, 268, 318, 372, RED, width=6, radius=16)
    pen.rect(276, 228, 300, 270, WHITE, width=6, radius=6)
    pen.ellipse(272, 306, 304, 344, CREAM, width=4)
    pen.eyes(288, 292, 13, 10, look=(4, 2))
    pen.line([(252, 300), (226, 262)], width=8)               # arm up
    pen.line([(324, 300), (350, 272)], width=8)

    # two pickles at a poker table, cards in hand
    for cx, tilt in ((452, -6), (566, 6)):
        pen.ellipse(cx - 34, 216, cx + 34, 360, GREEN, width=6)
        for dx, dy in ((-14, 262), (12, 300), (-8, 332)):
            pen.circle(cx + dx, dy, 5, GREEN_D, outline=None)
        pen.eyes(cx, 262, 14, 11, look=(0, 4))
        pen.ellipse(cx - 9, 288, cx + 9, 306, INK, outline=None)
    pen.rect(448, 322, 572, 340, (120, 78, 44), width=6, radius=6)
    pen.line([(480, 340), (472, 372)], width=8)
    pen.line([(540, 340), (548, 372)], width=8)
    for x, y in ((468, 300), (492, 292), (522, 292), (546, 300)):
        pen.rect(x, y, x + 24, y + 34, WHITE, width=4, radius=4)
    pen.circle(510, 314, 9, RED, width=3)                      # poker chip

    # broccoli with sunglasses and a drink
    pen.rect(676, 306, 712, 372, (168, 214, 140), width=6, radius=10)
    for cx, cy, r in ((652, 262, 40), (694, 232, 46), (736, 262, 40),
                      (694, 278, 42)):
        pen.circle(cx, cy, r, GREEN_D, width=5)
    pen.rect(648, 252, 686, 280, INK, outline=None, radius=10)
    pen.rect(700, 252, 738, 280, INK, outline=None, radius=10)
    pen.line([(686, 262), (700, 262)], width=7)
    pen.arc(676, 282, 712, 312, 15, 165, width=6)              # smirk
    pen.line([(714, 330), (756, 306)], width=8)
    pen.poly([(748, 262), (782, 262), (776, 306), (754, 306)], (255, 176, 66),
             width=5)
    pen.line([(768, 262), (782, 232)], fill=RED, width=6)

    # egg audience in their carton, jaws dropped
    pen.poly([(806, 336), (892, 336), (880, 372), (818, 372)],
             (196, 158, 110), width=6)
    for cx in (828, 866):
        pen.ellipse(cx - 24, 268, cx + 24, 344, WHITE, width=6)
        pen.eyes(cx, 302, 10, 8, look=(-3, 3))
        pen.ellipse(cx - 6, 320, cx + 6, 334, INK, outline=None)


def spotlight(img):
    """Translucent interrogation cone from the fridge light to the cake."""
    glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    g = ImageDraw.Draw(glow)
    g.polygon([p(478, 118), p(546, 118), p(838, 892), p(330, 892)],
              fill=LIGHT + (96,))
    g.ellipse(box(330, 838, 850, 928), fill=LIGHT + (110,))
    return Image.alpha_composite(img, glow)


def fridge_light(pen):
    pen.rect(452, 66, 572, 104, WHITE, width=6, radius=16)
    pen.circle(512, 118, 30, (255, 246, 190), width=6)
    for a in (-50, -25, 0, 25, 50):
        rad = math.radians(a)
        pen.line([(512 + 44 * math.sin(rad), 118 + 44 * math.cos(rad)),
                  (512 + 62 * math.sin(rad), 118 + 62 * math.cos(rad))],
                 fill=(240, 180, 40), width=7)


def milk_guard(pen):
    """Carton on night duty: badge on, one arm up, one pointing."""
    # legs and shoes
    pen.line([(196, 842), (190, 884)], width=13)
    pen.line([(272, 842), (282, 884)], width=13)
    pen.ellipse(156, 876, 222, 902, INK, outline=None)
    pen.ellipse(252, 876, 318, 902, INK, outline=None)
    # arms behind body: left thrown up, right pointing at the escapee
    pen.line([(158, 660), (104, 566)], width=15)
    pen.circle(100, 556, 17, WHITE, width=5)
    # carton body + gable roof
    pen.rect(146, 566, 322, 856, WHITE, width=7, radius=14)
    pen.poly([(146, 566), (234, 472), (322, 566)], MILK_BLUE, width=7)
    pen.line([(234, 472), (234, 566)], width=6)
    pen.rect(146, 566, 322, 612, MILK_BLUE, outline=None)
    pen.line([(146, 612), (322, 612)], width=6)
    pen.ellipse(168, 776, 224, 820, (196, 222, 246), outline=None)  # spots
    pen.ellipse(248, 806, 300, 846, (196, 222, 246), outline=None)
    pen.poly([(234, 766), (218, 798), (250, 798)], MILK_BLUE, width=4)
    pen.circle(234, 798, 16, MILK_BLUE, width=4)               # milk drop
    # guard badge
    pen.circle(292, 726, 20, (255, 196, 44), width=5)
    pen.circle(292, 726, 8, (255, 232, 150), outline=None)
    # alarmed face, eyes locked on the cake
    pen.eyes(226, 676, 34, 21, look=(8, 0), brow=9)
    pen.ellipse(212, 716, 246, 752, INK, width=5)              # shouting O
    pen.ellipse(222, 734, 236, 748, RED, outline=None)
    # hand-drawn exclamation mark, no font needed
    pen.poly([(96, 452), (124, 452), (117, 512), (103, 512)], RED, width=5)
    pen.circle(110, 536, 11, RED, width=5)


def cake_escapee(pen):
    """The slice itself: backpack, tiptoe legs, guilty look back."""
    # crumb trail back to the plate it escaped from
    for x, y, r in ((392, 878, 7), (428, 890, 6), (466, 880, 7),
                    (502, 892, 5), (786, 888, 6), (834, 876, 7),
                    (874, 890, 6)):
        pen.circle(x, y, r, SPONGE, width=3)
    pen.ellipse(318, 856, 452, 892, WHITE, width=6)            # empty plate
    pen.ellipse(344, 864, 426, 884, (214, 234, 250), outline=None)

    # tiptoe legs: one planted on its toe, one lifted toward the door
    pen.line([(540, 792), (516, 862)], width=13)
    pen.ellipse(486, 856, 548, 882, RED, width=5)
    pen.line([(646, 776), (700, 836)], width=13)
    pen.ellipse(688, 824, 756, 850, RED, width=5)

    # backpack on its back (the tall end)
    pen.rect(398, 596, 478, 742, TEAL, width=7, radius=26)
    pen.rect(418, 640, 462, 706, (24, 118, 124), width=5, radius=14)
    pen.line([(440, 596), (440, 566)], width=9)               # top handle
    pen.circle(440, 676, 10, (255, 196, 44), width=4)          # zipper charm

    # the wedge: tall back on the left, tip pointing at the door crack
    pen.poly([(462, 536), (752, 676), (752, 748), (462, 812)], SPONGE,
             width=7)
    # sponge layers following the wedge
    pen.poly([(462, 636), (752, 716), (752, 748), (462, 700)], PINK,
             outline=None)
    pen.poly([(462, 700), (752, 748), (752, 748), (462, 752)], CREAM,
             outline=None)
    pen.line([(462, 636), (752, 716)], fill=PINK_D, width=5)
    pen.line([(462, 752), (752, 748)], fill=(222, 170, 92), width=5)
    # frosting cap with drips along the slanted top
    pen.poly([(452, 528), (762, 672), (756, 700), (458, 580)], PINK, width=7)
    for t in (0.18, 0.42, 0.66, 0.86):
        x = 462 + (752 - 462) * t
        y = 566 + (692 - 566) * t
        pen.circle(x, y + 12, 17 - 6 * t, PINK, outline=None)
    for t in (0.18, 0.42, 0.66, 0.86):
        x = 462 + (752 - 462) * t
        y = 566 + (692 - 566) * t
        pen.arc(x - 17 + 6 * t, y - 5 + 6 * t, x + 17 - 6 * t,
                y + 29 - 6 * t, 0, 180, fill=PINK_D, width=4)
    # sprinkles
    for x, y, c in ((540, 566, TEAL), (606, 592, RED), (664, 620, WHITE),
                    (574, 606, (255, 196, 44)), (700, 648, TEAL)):
        pen.line([(x - 10, y + 5), (x + 10, y - 5)], fill=c, width=7)
    # cherry on top
    pen.line([(512, 512), (534, 474)], fill=GREEN_D, width=7)
    pen.ellipse(528, 462, 566, 486, GREEN, width=5)
    pen.circle(506, 532, 30, CHERRY, width=6)
    pen.circle(494, 520, 9, WHITE, outline=None)

    # arms: one windmilling for balance, one clutching the strap
    pen.line([(560, 724), (500, 782)], width=12)
    pen.circle(494, 788, 14, CREAM, width=5)
    pen.line([(648, 706), (716, 656)], width=12)
    pen.circle(722, 650, 14, CREAM, width=5)

    # guilty face looking back at the guard
    pen.eyes(596, 648, 30, 19, look=(-8, -2), brow=8)
    pts = [(566 + i * 12, 706 + (7 if i % 2 else -7)) for i in range(6)]
    pen.line(pts, width=6)                                     # grimace
    pen.ellipse(532, 676, 560, 696, (250, 170, 170), outline=None)
    pen.ellipse(648, 676, 676, 696, (250, 170, 170), outline=None)
    # sweat drops flying
    for x, y in ((486, 600), (712, 586)):
        pen.poly([(x, y - 22), (x - 13, y + 8), (x + 13, y + 8)],
                 (120, 200, 245), width=4)
        pen.circle(x, y + 8, 13, (120, 200, 245), width=4)


def milk_pointing_arm(pen):
    """Drawn last so the guard's pointing hand clears the backpack."""
    pen.line([(310, 664), (372, 566)], width=15)
    pen.circle(378, 560, 16, WHITE, width=5)
    pen.line([(378, 560), (420, 543)], width=10)              # pointing finger


def cold_mist(img):
    mist = Image.new("RGBA", img.size, (0, 0, 0, 0))
    m = ImageDraw.Draw(mist)
    for x0, y0, x1, y1 in ((90, 896, 420, 952), (560, 912, 900, 964),
                           (120, 420, 380, 458)):
        m.ellipse(box(x0, y0, x1, y1), fill=(255, 255, 255, 52))
    return Image.alpha_composite(img, mist)


def render():
    img = Image.new("RGBA", (W * S, H * S), NIGHT + (255,))
    pen = Pen(ImageDraw.Draw(img))
    backdrop(pen)
    clock(pen)
    shelf_party(pen)
    img = spotlight(img)
    pen = Pen(ImageDraw.Draw(img))
    fridge_light(pen)
    milk_guard(pen)
    cake_escapee(pen)
    milk_pointing_arm(pen)
    img = cold_mist(img)
    return img.convert("RGB").resize((W, H), Image.LANCZOS)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "/output/entry.png"
    parent = os.path.dirname(os.path.abspath(out))
    os.makedirs(parent, exist_ok=True)
    render().save(out, "PNG", optimize=True)
    os.chmod(out, 0o644)          # the file only -- never the directory


if __name__ == "__main__":
    main()
