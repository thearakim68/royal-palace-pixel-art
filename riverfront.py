"""Western view from the river. Landmark coordinates in the supplied 1024-wide aerial study.
The photographer's central pavilion spire is near x=587. No photo textures."""

from PIL import Image, ImageDraw
from random import Random
from math import sin


def skyline():
    im = Image.new("RGBA", (1174, 460))
    d = ImageDraw.Draw(im)
    r = Random(228)

    def block(x, y, w, b, color, edge, lit=False):
        d.rectangle((x, y, x + w, b), color)
        d.rectangle((x + w * 0.7, y, x + w, b), edge)
        d.rectangle((x + 3, y - 4, x + w - 4, y), edge)
        for j in range(y + 5, b, 6):
            for i in range(x + 3, x + w - 2, 5):
                if r.random() < 0.39:
                    d.line(
                        (i, j, i + 2, j),
                        r.choice(
                            ["#5a729d", "#425882", "#e4b580", "#94b6d8", "#546797"]
                        ),
                    )
            if lit and (j - y) % 18 == 5:
                d.line((x, j, x + w, j), "#677390")
        if w > 31:
            d.line((x + 5, y - 2, x + w - 5, y - 2), "#fdcc8b" if lit else "#6d789c", 2)

    for x in range(0, 1174, 17):
        block(x, r.randrange(129, 182), r.randrange(17, 35), 311, "#424971", "#333858")
    for x, y, w in [
        (24, 76, 27),
        (81, 82, 54),
        (190, 20, 41),
        (250, 97, 31),
        (318, 61, 36),
        (384, 67, 31),
        (415, 86, 30),
        (447, 71, 29),
        (519, 101, 56),
        (587, 117, 33),
        (704, 36, 61),
        (763, 92, 18),
        (845, 114, 32),
        (945, 130, 41),
        (996, 111, 22),
    ]:
        block(x, y, w, 279, "#1c294d", "#121c3b", x in (81, 318, 519))
        if x in (190, 318, 250):
            d.line((x + 10, y, x + 10, y - 15), "#18213c", 2)
            d.line((x + 4, y - 13, x + 27, y - 16), "#18213c", 2)
        if x == 704:
            d.rectangle((722, 30, 749, 155), "#151f39")
            d.line((745, 36, 745, 151), "#64689a")
    for x in range(0, 1174, 25):
        block(x, r.randrange(162, 230), r.randrange(27, 53), 321, "#172041", "#101730")
    d.polygon([(711, 185), (722, 155), (722, 184)], "#36abda")
    d.polygon([(716, 173), (722, 155), (722, 173)], "#e74492")
    d.line([(748, 214), (748, 172), (790, 159), (790, 229)], "#9aa1d2", 2)
    d.line((749, 240, 804, 240), "#f44466", 3)
    for x in range(0, 1174, 11):
        block(x, r.randrange(235, 282), r.randrange(17, 36), 325, "#101831", "#101428")
    for j in range(2400):
        x = r.randrange(1174)
        y = r.randrange(272, 390)
        d.ellipse(
            (x - 12, y - 8, x + 12, y + 10), r.choice(["#12182b", "#0d1929", "#101526"])
        )
        if j % 6 == 0:
            d.point((x, y), "#ffc67a")
    # In the reference only a few dim ridges emerge above the tree canopy.
    # A long low return at right, two overlapping hips on the south side.
    for pts in [
        [(169, 329), (197, 290), (217, 315), (251, 326)],
        [(257, 324), (283, 299), (401, 297), (419, 325)],
        [(658, 326), (676, 307), (749, 306), (773, 331)],
        [(452, 333), (477, 293), (538, 290), (574, 324)],
    ]:
        d.polygon(pts, "#302029")
        d.line(pts[:3], "#543a36", 2)
    d.polygon([(453, 333), (477, 291), (500, 331)], "#492a2d", "#89523a")
    d.line([(492, 308), (513, 276), (535, 304)], "#634035", 2)
    d.line((512, 278, 512, 248), "#543836", 2)
    for x in range(457, 539, 6):
        d.line((x, 334, x, 352), "#835031", 2)
    for x in (224, 239, 252, 684, 691, 715, 742, 753):
        d.line((x, 328, x, 334), "#d78745", 2)
    for j in range(950):
        x = r.randrange(1174)
        y = int(336 + 11 * sin(x * 0.043) + r.randrange(-5, 26))
        d.ellipse(
            (x - 8, y - 8, x + 8, y + 9), r.choice(["#101e27", "#14252a", "#0e1926"])
        )
        if j % 6 == 0:
            d.point((x, y), "#eeb05b")
    return im.crop((0, 0, 1174, 404))


def edge(c, t):
    d = c.d
    f = c.f
    # Project near shoreline landmarks more broadly than the skyline.
    unit = 2.04 * c.k

    def X(x):
        return round(c.cx + (x - 587) * unit)

    y = c.bank - 10
    x = X(220)
    if x > -100:
        h = round(unit * 88)
        d.line((x, y - h, x, y), "#d48a40")
        for u in range(0, h, 4):
            d.point((x, y - u), "#ffef98")
        for v, w in [(197, 11), (236, 24), (310, 11)]:
            a = X(v)
            w = round(w * unit)
            d.rectangle((a - w, y - 8, a + w, y + 1), "#27172a")
            for j in range(a - w, a + w, 4):
                d.line((j, y - 7, j, y), "#dd8d43")
            for j in (0, 1):
                b = y - 7 - j * 4
                m = w + 3 - j * 3
                d.polygon(
                    [(a - m, b), (a - m + 5, b - 6), (a + m - 5, b - 6), (a + m, b)],
                    "#402331",
                    "#ffa755" if v != 236 else "#633835",
                )
            d.line((a, b - 4, a, b - 10), "#efb657")
    for center, w, h, col in [
        (923, 31, 93, "#483339"),
        (850, 41, 56, "#393243"),
        (784, 29, 73, "#152845"),
    ]:
        x = X(center)
        w = round(w * unit)
        v = y - round(h * unit) - 5
        if x - w >= 360:
            continue
        d.rectangle((x - w, v, x + w, y - 4), col)
        for j in range(v + 4, y - 6, 5):
            for a in range(x - w + 2, x + w - 1, 4):
                d.line((a, j, a + 1, j), "#ffc07a" if (a + j) % 9 < 3 else "#12152e")
        if center == 784:
            d.rectangle((x - w + 2, v + 3, x + w - 2, v + 5), "#46b9f6")
            d.rectangle((x - w + 3, v + 12, x + w - 3, v + 23), "#7ebee2")
            d.line((x - w + 4, v + 20, x + w - 5, v + 18), "#f1d0a3", 3)
            c.spark(x, v + 16, (26, 92, 168), 6)
