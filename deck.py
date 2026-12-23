"""Starboard elevation of a two-deck Tonle Sap dinner cruiser. Bow left."""

from PIL import Image, ImageDraw
from math import sin, cos
from people import lovers

ink = "#0c0d20"
brass = "#be8551"
light = "#ffdda0"
cream = "#e6bb87"


def cruiser(t, featured=True):
    im = Image.new("RGBA", (440, 158))
    d = ImageDraw.Draw(im)

    def line(c, *p, w=1):
        d.line(p, c, w)

    def rect(c, *p):
        d.rectangle(p, c)

    def poly(c, *p):
        d.polygon(p, c)

    def rail(a, b, y):
        for x in range(a, b, 14):
            rect(ink, x, y - 18, x + 1, y)
            d.point((x, y - 18), brass)
        for z in [y - 18, y - 11, y - 5]:
            line(ink, (a, z), (b, z), w=2)
        line(brass, (a, y - 19), (b, y - 19))

    # Shallow draft, raised stem and white rubbing strake.
    poly(
        ink,
        (4, 118),
        (432, 118),
        (426, 146),
        (387, 152),
        (83, 152),
        (39, 143),
        (14, 131),
    )
    poly("#302035", (10, 123), (431, 125), (428, 130), (40, 131), (18, 127))
    line(cream, (6, 123), (44, 134), (84, 139), (428, 139), w=2)
    line("#854a36", (50, 143), (89, 149), (417, 149))
    rect("#6c473a", 9, 116, 431, 122)
    rect(light, 9, 121, 431, 122)
    rect("#171423", 109, 68, 426, 115)
    for x in range(115, 413, 32):
        rect("#45232a", x, 77, x + 26, 110)
        rect("#703731", x, 77, x + 26, 86)
        rect("#ae5730", x, 77, x + 26, 79)
        rect("#123335", x, 101, x + 24, 113)
        rect("#20504a", x, 101, x + 24, 103)
        rect("#ffd88b", x + 9, 78, x + 13, 80)
        rect(cream, x - 4, 68, x, 116)
    rect("#e6b990", 315, 72, 427, 116)
    rect("#281522", 318, 78, 424, 101)
    for x in range(324, 419, 12):
        rect("#692d28", x, 81, x + 8, 98)
        rect("#f59c50", x, 82, x + 1, 93)
    # Gangway, upper floor, sill lights
    for j in range(13):
        x = 47 + j * 4
        y = 116 - j * 4
        rect(ink, x, y, x + 13, y + 2)
        line(brass, (x, y), (x + 11, y))
        if j % 3 == 0:
            line(ink, (x, y), (x, y - 17), w=2)
    line(ink, (46, 99), (100, 46), w=2)
    line(brass, (46, 97), (100, 44))
    rect(ink, 89, 62, 433, 72)
    rect(cream, 94, 66, 431, 70)
    rect("#fff3ac", 96, 67, 430, 68)
    # Tables and seated passengers, seen from the water
    for j, x in enumerate([114, 132, 265, 294, 326, 351, 377, 406]):
        y = 46 + (j % 3) * 2
        col = ["#a83d39", "#cb9367", "#694259", "#436364", "#ecd499"][j % 5]
        rect("#532133", x - 7, 51, x + 7, 61)
        rect(col, x - 5, y - 3, x + 5, 57)
        rect("#e29b68", x - 3, y - 11, x + 3, y - 4)
        d.ellipse((x - 4, y - 13, x + 4, y - 7), ink)
        line(
            col, (x + 4, y), (x + 8, y + 3), (x + 10, y + int(2 * sin(t * 2 + j))), w=3
        )
        if j % 2:
            rect("#bc7851", x - 18, 51, x - 5, 52)
            rect("#ffefb5", x - 13, 47, x - 12, 50)

    for x in [252, 287, 338, 390, 421]:
        rect(ink, x, 12, x + 2, 62)
        line(brass, (x, 15), (x, 55))
    for j in range(253, 423):
        y = 16 + round(3 * abs(sin((j - 105) * 0.062)))
        d.point((j, y), ink)
        if j % 9 == 0:
            d.ellipse((j - 2, y, j + 2, y + 4), "#bd6031")
            rect("#ffedab", j - 1, y + 1, j + 1, y + 3)
            d.point((j, y + 2), "white")
    poly("#123333", (247, 12), (263, 5), (401, 5), (430, 12), (430, 15), (247, 15))
    line("#677366", (260, 8), (411, 8))
    rect(ink, 247, 13, 429, 15)
    rect("#af7954", 247, 15, 429, 15)
    for x in range(263, 419, 24):
        line("#394b48", (x, 6), (x - 6, 12))
    rail(9, 46, 116)
    rail(80, 432, 116)
    rail(90, 147, 66)
    rail(247, 432, 66)
    for x in [113, 284, 394]:
        d.ellipse((x - 6, 108, x + 6, 123), ink, "#55414a", 2)
    for x in [121, 370]:
        d.ellipse((x - 6, 50, x + 6, 62), outline="#d44a27", width=3)
        rect(cream, x - 1, 50, x + 1, 52)
        rect(cream, x - 1, 60, x + 1, 62)
    if not featured:
        rail(147, 247, 66)
        return im
    # Composite at triple resolution so that the foreground has its own pixel scale.
    im = im.resize((1320, 474), Image.Resampling.NEAREST)
    d = ImageDraw.Draw(im)
    for x in range(442, 748, 36):
        rect(ink, x, 137, x + 3, 187)
    for y in (136, 153, 172):
        rect(ink, 438, y, 748, y + 3)
        line("#e09b60", (438, y), (748, y))
    # Table for two, with a small shaded lamp and glasses
    rect("#331a25", 482, 152, 543, 158)
    rect("#c77344", 482, 152, 543, 153)
    rect(ink, 509, 158, 515, 186)
    rect("#ed9253", 501, 136, 504, 151)
    poly("#ffdd81", (496, 132), (509, 132), (513, 141), (492, 141))
    rect("#fff8b8", 498, 134, 506, 140)
    for x in [520, 531]:
        line("#ffd39c", (x, 143), (x + 1, 150), (x + 6, 150), (x + 7, 143))
        rect("#a95432", x + 2, 146, x + 5, 149)
    b = lovers(t)
    im.paste(b, (546, 64), b)
    for x in (541, 691):
        rect(ink, x, 157, x + 5, 186)
    for y in [151, 166]:
        rect("#201223", 531, y, 705, y + 10)
        line("#ad6750", (532, y), (704, y))
        line("#55303b", (533, y + 4), (703, y + 4))
    return im
