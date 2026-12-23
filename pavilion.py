"""Moonlight Pavilion. Coordinates sketched by hand against the river view and reconstructed frontally.
The local coordinate system is 960 by 660. No photographic input at runtime.
"""

from PIL import Image, ImageDraw
import random


def pavilion():
    rnd = random.Random(45)
    im = Image.new("RGBA", (960, 660))
    d = ImageDraw.Draw(im)

    def poly(c, *pts):
        d.polygon(pts, fill=c)

    def ln(c, w, *pts):
        d.line(pts, c, w, joint="curve")

    def rect(c, x, y, u, v):
        d.rectangle((x, y, u, v), c)

    gold = "#ffbc48"
    sun = "#ffe892"
    amber = "#d48126"
    dark = "#492034"
    umber = "#702d1e"
    ivory = "#fff2a7"

    def horn(x, y, h=28):
        ln(
            amber,
            5,
            (x - 3, y),
            (x + 3, y - h * 0.38),
            (x, y - h * 0.72),
            (x + 1, y - h),
        )
        ln(sun, 2, (x - 6, y), (x, y - h * 0.38), (x - 2, y - h * 0.72), (x + 1, y - h))

    def rail(x, y, u, v):
        ln(amber, 15, (x, y), (u, v))
        for i in range(x, u, 4):
            j = y + (i - x) / (u - x) * (v - y)
            ln(dark, 2, (i, j - 6), (i, j + 6))
        for dy in [-7, 7]:
            ln(sun, 2, (x, y + dy), (u, v + dy))

    # Enclosure and gatehouses
    poly("#d48137", (0, 561), (960, 561), (960, 660), (0, 660))
    for x in range(0, 960, 13):
        y = 566
        poly(
            gold,
            (x, y),
            (x + 2, y - 10),
            (x + 6, y - 16),
            (x + 10, y - 10),
            (x + 11, y),
        )
    ln(sun, 5, (0, 568), (959, 568))
    ln(amber, 3, (0, 577), (959, 577))
    for x, y in [(42, 534), (918, 534)]:
        rect(gold, x - 30, y, x + 30, y + 85)
        rect("#552f31", x - 20, y + 10, x + 20, y + 78)
        for a in range(x - 18, x + 20, 7):
            ln("#976040", 2, (a, y + 12), (a, y + 70))
        for k in range(6):
            w = 33 - 5 * k
            v = y - k * 6
            ln(amber, 6, (x - w, v), (x + w, v))
            ln(sun, 3, (x - w, v - 3), (x + w, v - 3))
        for dx in [-26, -12, 0, 12, 26]:
            ln(gold, 3, (x + dx, y), (x + dx, y - 43 + abs(dx)))

    def pillar(x, y, b, width=11, shade=False):
        w = width
        rect("#ad6022" if shade else "#ee9a2c", x, y, x + w, b)
        ln("#edaa47" if shade else sun, 3, (x + 2, y), (x + 2, b))
        ln("#67311f", 2, (x + w, y), (x + w, b))
        for v in [y + 5, b - 4]:
            rect(amber, x - 3, v - 4, x + w + 3, v + 4)
            ln(gold if shade else ivory, 2, (x - 3, v - 4), (x + w + 3, v - 4))

    # Hip roofs. Tile courses converge on the shorter ridge.
    def roof(x1, x2, y1, y2, u1, u2, v1, v2, side=False):
        def pt(f, g):
            a = x1 + (x2 - x1) * f
            b = y1 + (y2 - y1) * f
            return (a + (u1 + (u2 - u1) * f - a) * g, b + (v1 + (v2 - v1) * f - b) * g)

        poly("#3b202e" if side else "#492024", pt(0, 0), pt(1, 0), pt(1, 1), pt(0, 1))
        poly(
            "#572d36" if side else "#be7022",
            pt(0.09, 0.15),
            pt(0.91, 0.15),
            pt(0.91, 0.78),
            pt(0.09, 0.78),
        )
        for j in range(10, 91, 4):
            ln(
                "#804133" if side else "#e39226",
                1,
                pt(j / 100, 0.17),
                pt(j / 100, 0.75),
            )
        for j in range(3, 10):
            for k in range(12 + j % 2 * 4, 88, 9):
                f = k / 100
                g = j / 13
                ln(
                    rnd.choice(["#ffbb42", "#e49728", "#a6561d"]),
                    2,
                    pt(f, g),
                    pt(f + 0.046, g),
                )
        ln(amber, 6, pt(0, 0), pt(0, 1), pt(1, 1), pt(1, 0))
        ln(gold if side else sun, 3, pt(0, 0), pt(0, 1), pt(1, 1), pt(1, 0))
        ln(gold, 3, pt(0, 0), pt(1, 0))

    rect("#e29a38", 155, 520, 805, 639)
    rect("#ffc75b", 155, 550, 805, 605)
    rect("#28162a", 155, 423, 805, 530)
    for x in range(175, 800, 39):
        rect("#733821", x - 7, 570, x + 7, 594)
        poly(amber, (x - 10, 569), (x, 560), (x + 10, 569))
        ln(gold, 2, (x, 571), (x, 593))
    for x in [158, 172, 199, 238, 258, 271, 309, 348, 364, 388, 405, 425]:
        for j in (x, 960 - x):
            pillar(j - 5, 434, 536)
            ln("#854020", 3, (j + 8, 453), (j + 8, 526))
    for y in [532, 613]:
        rail(151, y, 809, y)
    for y in [543, 550, 604, 628, 635]:
        ln(sun, 4, (152, y), (808, y))
    # Hip returns and receding upper roof planes
    for a, b, c, e, y, z in [
        (238, 460, 177, 445, 384, 414),
        (177, 445, 100, 428, 414, 454),
        (298, 420, 275, 407, 383, 416),
        (275, 407, 244, 392, 416, 448),
        (377, 480, 349, 480, 377, 436),
        (246, 310, 226, 294, 323, 388),
        (304, 397, 281, 385, 311, 386),
        (392, 480, 374, 480, 302, 380),
    ]:
        roof(a, b, y, y, c, e, z, z)
        horn(a, y, 25)
        horn(c, z, 17)
    im.paste(
        im.crop((0, 0, 480, 660)).transpose(Image.Transpose.FLIP_LEFT_RIGHT), (480, 0)
    )
    rect("#e18b28", 383, 537, 577, 633)
    rect("#41202a", 448, 572, 512, 633)
    for y in [574, 589, 603, 617, 630]:
        ln("#81452a", 2, (450, y), (510, y))
    for x in [393, 420, 540, 567]:
        pillar(x - 6, 570, 633, 12)
    rail(383, 552, 577, 552)
    for y in [540, 565, 571]:
        ln(sun, 4, (383, y), (577, y))
    rect("#582529", 417, 380, 543, 535)
    rect("#241724", 447, 435, 513, 525)
    for x in [442, 457, 497, 512]:
        pillar(x - 3, 436, 520, 6, True)
    rail(431, 523, 529, 523)
    for y in [445, 450]:
        ln(amber, 2, (440, y), (520, y))
    for x in [409, 425, 535, 551]:
        pillar(x - 6, 426, 537, 12)
    for y in [410, 418, 427, 435]:
        ln(gold, 5, (411, y), (549, y))
    for x in range(432, 530, 7):
        ln(sun, 3, (x, 383), (x, 404))
    for x in [387, 573]:
        horn(x, 539, 19)
    # Tapering finial and flared rings. Keep the spire behind the gable.
    poly("#9b5220", (442, 294), (480, 110), (527, 294), (504, 365))
    poly("#fdb335", (452, 295), (483, 114), (490, 341))
    ln(gold, 2, (480, 51), (480, 121))
    poly(gold, (480, 68), (480, 130), (488, 130))
    for y, w in [
        (105, 4),
        (119, 5),
        (130, 8),
        (164, 13),
        (194, 18),
        (220, 24),
        (242, 30),
        (260, 35),
        (277, 42),
        (293, 51),
    ]:
        h = {
            105: 6,
            119: 8,
            130: 5,
            164: 26,
            194: 23,
            220: 19,
            242: 15,
            260: 11,
            277: 10,
            293: 9,
        }[y]
        poly(
            "#bb691b",
            (480 - w * 0.6, y - h),
            (480 + w * 0.6, y - h),
            (480 + w * 0.78, y),
            (480 - w * 0.78, y),
        )
        ln("#6d311d", 4, (480 - w * 0.74, y - h + 1), (480 + w * 0.74, y - h + 1))
        for j in range(-int(w * 0.72) + 1, int(w * 0.72), 5):
            ln(gold, 3, (480 + j * 0.64, y - h), (480 + j, y))
        ln("#9d4622", 4, (480 - w, y + 1), (480 + w, y + 1))
        ln(sun, 3, (480 - w, y - 7), (482 - w, y), (478 + w, y), (480 + w, y - 5))
        for k in range(-int(w) + 3, int(w), 7):
            ln(sun, 2, (480 + k, y), (480 + k, y - 7))
    for w, c in [(52, amber), (48, ivory), (43, "#a55225"), (37, gold)]:
        poly(c, (480 - w, 377), (480, 377 - w * 1.56), (480 + w, 377))
    for j in range(560):
        x, y = rnd.randrange(-35, 36), rnd.randrange(319, 377)
        if abs(x) < (y - 317) * 0.61:
            d.point((480 + x, y), rnd.choice([amber, ivory, umber]))

    for x in [426, 534]:
        horn(x, 378, 22)
    ln(ivory, 4, (426, 378), (534, 378))
    for x in (411, 428, 532, 549):
        rect(gold, x - 4, 440, x + 3, 450)
        ln(sun, 3, (x, 452), (x, 511))
    for j in range(5):
        w = 32 - 6 * j
        ln(
            sun,
            3,
            (480 - w, 367 - 10 * j),
            (480, 356 - 10 * j),
            (480 + w, 367 - 10 * j),
        )
    for x in range(385, 577, 9):
        ln("#8e4527", 2, (x, 549), (x, 557))
    return im.crop((0, 40, 960, 640))
