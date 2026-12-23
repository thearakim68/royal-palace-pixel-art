"""Small articulated figures and foreground sprite art."""

from PIL import Image, ImageDraw
from math import sin, cos, pi


def walk(d, x, y, h, t, v, col, phase):
    # The support foot stays planted during the first half of each step.
    stride = h * 0.31
    cycle = t * abs(v) / (stride * 2) + phase
    sway = 0.021 * h * cos(cycle * 4 * pi)
    pelvis = y - 0.44 * h + sway
    width = max(1, round(0.094 * h))
    sign = 1 if v > 0 else -1
    for lag in (0, 0.5):
        u = (cycle + lag) % 1
        p = max(0, 2 * u - 1)
        dx = stride * sign * (0.5 - 2 * u + 2 * p * p * (3 - 2 * p))
        dy = y - 0.092 * h * sin(p * pi)
        L = max(0.01, (dx * dx + (dy - pelvis) ** 2) ** 0.5)
        m = max(0, (h * 0.245) ** 2 - 0.25 * L * L) ** 0.5
        joint = (
            x + dx * 0.5 + sign * m * (dy - pelvis) / L,
            (pelvis + dy) * 0.5 - sign * m * dx / L,
        )
        d.line([(x, pelvis), joint, (x + dx, dy)], "#0b0b20", width)
        d.line(
            [
                (x, pelvis - h * 0.27),
                (x - dx * 0.54, pelvis - h * 0.13),
                (x - dx * 0.81, pelvis),
            ],
            "#8f504a",
            width,
        )
    d.line((x, pelvis, x, pelvis - h * 0.31), col, max(1, round(h * 0.19)))
    d.ellipse(
        (x - 0.083 * h, pelvis - 0.51 * h, x + 0.083 * h, pelvis - 0.34 * h), "#180e22"
    )


def lovers(t):
    # Back view. The second head leans in while the sky darkens.
    im = Image.new("RGBA", (145, 121))
    d = ImageDraw.Draw(im)

    def shape(c, *p):
        d.polygon(p, c)

    def line(c, w, *p):
        d.line(p, c, w, joint="curve")

    q = min(1, max(0, (t - 1.6) / 3.6))
    lean = round(q * q * (3 - 2 * q) * 8)
    # Denim jacket, collar, ear, rim light and tufts.
    shape(
        "#0a0b1e",
        (7, 121),
        (13, 63),
        (18, 53),
        (42, 44),
        (44, 32),
        (65, 34),
        (66, 43),
        (89, 53),
        (97, 121),
    )
    shape(
        "#252442",
        (13, 115),
        (17, 65),
        (21, 55),
        (43, 46),
        (64, 46),
        (82, 54),
        (76, 119),
    )
    shape("#17162f", (34, 119), (33, 67), (47, 58), (66, 56), (76, 73), (88, 121))
    line("#544461", 2, (19, 58), (29, 62), (33, 78), (32, 111))
    line("#413651", 2, (33, 66), (56, 63), (72, 65))
    line("#efa569", 2, (15, 65), (18, 55), (38, 47))
    shape("#a04d41", (41, 36), (45, 47), (55, 51), (63, 45), (64, 33))
    shape("#141328", (36, 48), (40, 42), (52, 49), (67, 43), (71, 49), (55, 58))
    line("#736078", 2, (38, 45), (51, 52), (67, 46))
    hair = "#0b0a1a"
    shape(
        hair,
        (37, 35),
        (35, 24),
        (31, 22),
        (34, 18),
        (31, 15),
        (37, 15),
        (36, 10),
        (43, 11),
        (46, 6),
        (52, 8),
        (61, 6),
        (65, 10),
        (71, 11),
        (70, 16),
        (74, 18),
        (70, 24),
        (69, 34),
        (65, 33),
        (60, 42),
        (45, 41),
    )
    line("#eb9c65", 2, (34, 18), (39, 12), (43, 13), (46, 8), (51, 9), (61, 7))
    line("#503451", 2, (38, 21), (44, 16), (48, 17))
    line("#b16148", 2, (37, 29), (38, 35), (41, 36))
    line("#e7a971", 2, (69, 28), (68, 34))
    # Broken highlights and shadow clusters on the shoulder seam
    for j in range(6):
        x = 23 + 5 * j
        line("#414361", 2, (x, 57 - j), (x + 4, 56 - j))
        line("#252441", 2, (x + 10, 70 + j), (x + 14, 70 + j))
    for x, y in [(41, 17), (49, 13), (57, 15), (40, 25), (62, 19)]:
        line("#342038", 2, (x, y), (x + 3, y - 2), (x + 5, y - 2))
    # Coral blouse and folded sleeves
    shape("#250f29", (63, 118), (65, 70), (71, 65), (101, 59), (119, 68), (127, 121))
    shape("#9c3043", (68, 120), (67, 73), (74, 65), (102, 62), (117, 69), (124, 121))
    shape("#d55246", (105, 65), (117, 69), (123, 114), (116, 107), (110, 83))
    line("#ffac6a", 2, (110, 65), (117, 68), (121, 79))
    for j in (0, 5, 12):
        line("#75253d", 1, (104 + j, 105), (108 + j, 119))
    # Hair is drawn as locks, with motion increasing toward the ends.
    head = 91 - lean
    d.ellipse((head - 17, 26, head + 16, 63), hair)
    for j in range(-16, 17):
        zz = 87 + round(7 * cos(j * 0.28) + 3 * sin(j * 4))
        pts = []
        for y in range(43, zz, 2):
            u = (y - 43) / 50
            x = (
                head
                + j
                + round(
                    u * lean
                    + u * u * (6 + 4 * sin(t * 2.3 + j * 0.05 + u * 5))
                    + 2 * sin(u * 6) * u
                )
            )
            pts.append((x, y))
        line("#22152c" if j in (-10, 8, 12, 13) else hair, 3, *pts)
    line("#eb9359", 2, (head - 14, 34), (head - 7, 28), (head + 3, 26), (head + 10, 30))
    line("#713a41", 2, (head + 12, 32), (head + 16, 40), (head + 16, 52))
    # Jasmine hair pin
    for a, b in [(0, 2), (2, 0), (-2, 0), (0, -2)]:
        d.rectangle((head + 13 + a, 46 + b, head + 14 + a, 47 + b), "#ffe1aa")
    d.point((head + 13, 46), "#ff9944")
    return im.crop((0, 0, 145, 120))
