"""Royal Palace • Phnom Penh. Python 3, numpy, pillow, pygments, ffmpeg and DejaVu Sans Mono."""

from export import encode, font_path
from pixels import pixel_grid
from deck import cruiser
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageChops, ImageFilter
from pygments import lex
from pygments.lexers import PythonLexer
from pygments.token import Token

from multiprocessing import Pool

FPS, LENGTH = 30, 44

W, H = 900, 1600
rng = np.random.default_rng(19)
R = rng.uniform


def font(n):
    return ImageFont.truetype(font_path("DejaVuSansMono.ttf"), n)


from math import sin, cos


def ease(x):
    x = max(0, min(1, x))
    return x * x * (3 - 2 * x)


from pavilion import pavilion
from people import walk

night = pavilion()
from pathlib import Path

MOON = [
    ".............................",
    ".............................",
    "........................00...",
    "........................02...",
    "........................021..",
    ".......................0013..",
    "......................011140.",
    "......................012242.",
    ".....................0122243.",
    "....................00133344.",
    "....................01223344.",
    "...................012333444.",
    "....................12344444.",
    "..................0002344444.",
    ".................01112333443.",
    "................001212343342.",
    "...............0011122444440.",
    "..............0011122344444..",
    ".............00112343344441..",
    ".............0011124444444...",
    "..........00.0112233444441...",
    ".........0000012343444443....",
    ".......00000111244444444.....",
    "....0000000011222344444......",
    "..00000010111342123443.......",
    ".01111112322344433442........",
    "..02222234344444443..........",
    "....0234444444431............",
    ".......0111110...............",
]
palette = [
    (99, 109, 150),
    (149, 151, 178),
    (193, 191, 198),
    (232, 219, 190),
    (255, 242, 205),
]
mask = Image.new("L", (29, 29))
portrait = Image.new("RGB", mask.size)
for y, row in enumerate(MOON):
    for x, c in enumerate(row):
        if c != ".":
            mask.putpixel((x, y), 255)
            portrait.putpixel((x, y), palette[int(c)])
shade = Image.new("RGBA", night.size, "#48213e")
shade.putalpha(night.getchannel("A"))
day = Image.blend(night, shade, 0.49)
panel = Image.new("RGB", (900, 694), "black")
d = ImageDraw.Draw(panel)
d.rounded_rectangle((38, 21, 862, 628), 26, "#18191f", outline="#35363e", width=2)
d.rounded_rectangle((39, 22, 861, 85), 25, "#25262e")
d.rectangle((39, 53, 861, 85), "#25262e")
for i, c in enumerate(["#ff605c", "#ffbe44", "#00ca4e"]):
    d.ellipse((68 + i * 32, 45, 86 + i * 32, 63), c)
d.text(
    (450, 53),
    "ព្រះបរមរាជវាំង        ភ្នំពេញ",
    font=ImageFont.truetype(font_path("NotoSansKhmer-Regular.ttf"), 27),
    anchor="mm",
    fill="#eeeeff",
)
d.text((776, 38), "...", font=font(24), fill="#aaaabb")
from pathlib import Path

code = Path(__file__).with_name("main.py").read_text(encoding="utf8")
compile(code, "main.py", "exec")
sheet = Image.new("RGB", (814, 1600), "#18191f")
d = ImageDraw.Draw(sheet)
row = col = 0
for typ, part in lex(code, PythonLexer()):
    color = next(
        (
            c
            for k, c in [
                (Token.Keyword, "#ff90be"),
                (Token.String, "#ade2a1"),
                (Token.Number, "#edbb79"),
                (Token.Name.Function, "#9bc6ff"),
                (Token.Operator, "#adb3cf"),
            ]
            if typ in k
        ),
        "#e0e3ec",
    )
    for ch in part:
        if col == 0:
            d.text(
                (26, row * 35 + 5), str(row + 1).rjust(2), font=font(18), fill="#898a94"
            )
        if ch == "\n":
            row += 1
            col = 0
            continue
        d.text((82 + col * 14, row * 35), ch, font=font(23), fill=color)
        col += 1
# One event per keystroke. Indentation is inserted automatically.
lines = code.splitlines()
nonblank = [i for i, v in enumerate(lines, 1) if v.strip()]
durations = np.array([len(lines[i - 1].lstrip()) + 9 for i in nonblank])
ends = dict(
    zip(nonblank, np.rint(durations.cumsum() * 714 / durations.sum()).astype(int))
)
assert set(ends) == {i for i, s in enumerate(lines, 1) if s.strip()}
assert max(map(len, lines)) < 51
events = []
prev = -2
for line, end in ends.items():
    value = lines[line - 1]
    indent = len(value) - len(value.lstrip())
    body = value[indent:]
    start = prev + 2
    spare = end - start - len(body) + 1
    assert spare >= 0
    weights = np.array([2.5 if c in " (:=," else 1 for c in body])
    pauses = np.rint(spare * weights.cumsum() / weights.sum()).astype(int)
    for j, pause in enumerate(pauses):
        events.append((start + j + int(pause), line, indent + j + 1))
    prev = end
assert all(a[0] < b[0] for a, b in zip(events, events[1:]))
from bisect import bisect_right

keys = [e[0] for e in events]


def position(i):
    p = max(0, bisect_right(keys, i) - 1)
    _, line, col = events[p]
    shift = 0
    for key, row, k in events[: p + 1]:
        if row > 11 and k == len(lines[row - 1]) - len(lines[row - 1].lstrip()) + 1:
            u = min(1, (i - key) / 8)
            shift += (
                35
                * (row - events[bisect_right(keys, key) - 2][1])
                * u
                * u
                * (3 - 2 * u)
            )
    return line, col, round(shift)


def editor(t):
    i = round(t * FPS)
    line, col, shift = position(i)
    x = 82 + 14 * col
    y = (line - 1) * 35 - shift
    assert 0 <= y <= 480 and x + 3 < 814
    view = sheet.crop((0, shift, 814, 516 + shift))
    pen = ImageDraw.Draw(view)
    pen.rectangle((x, y, 813, 515), "#18191f")
    pen.rectangle((0, y + 35, 813, 515), "#18191f")
    if i < 714 or (i - 714) % 30 < 16:
        pen.rectangle((x + 1, y + 3, x + 3, y + 28), "#ffd598")
    return view


from PIL import ImageEnhance

from functools import lru_cache
from math import pi


def ramp(a, b, t):
    return ease((t - a) / (b - a))


def mix(a, b, k):
    return a + (b - a) * k


N = Image.Resampling.NEAREST


def gradient(stops):
    rows = np.array(
        [
            [
                np.interp(i, [s[0] for s in stops], [s[1][c] for s in stops])
                for c in range(3)
            ]
            for i in range(500)
        ]
    )
    return np.repeat(rows[:, None, :], 360, axis=1)


sunset = gradient(
    [
        (0, [41, 41, 98]),
        (65, [124, 81, 147]),
        (127, [247, 126, 128]),
        (171, [255, 185, 108]),
        (260, [255, 135, 94]),
    ]
)
midnight = gradient(
    [
        (0, [5, 8, 25]),
        (80, [11, 21, 55]),
        (175, [26, 52, 96]),
        (238, [72, 76, 126]),
        (340, [81, 56, 91]),
    ]
)
Y, X = np.indices((640, 360), dtype="f")
noise = R(-1, 1, (640, 90)).repeat(4, axis=1).astype("f")
stars = R(0, 1, (330, 4))
lights = R(0, 1, (72, 5))
folk = sorted(R(0, 1, (960, 5)).tolist())
ink = "#090d20"


def build_clouds():
    im = Image.new("L", (700, 310))
    d = ImageDraw.Draw(im)
    for j in range(38):
        x, y = R(0, 695), R(27, 238)
        for k in range(13):
            a = x + R(-65, 65)
            h = R(1, 8)
            w = R(10, 62)
            d.ellipse((a - w, y - h, a + w, y + h * 0.4), int(55 + h * 5))
    return im


cloud = build_clouds()
from riverfront import skyline, edge

western = skyline()
grove = western.crop((0, 257, 1174, 404))
canopy = Image.new("L", grove.size)
brush = ImageDraw.Draw(canopy)
for x in range(1174):
    top = round(
        23
        + 6 * sin(x * 0.042)
        + 5 * sin(0.081 * x)
        + 3 * sin(0.219 * x)
        + 2 * sin(0.83 * x)
    )
    brush.line((x, top, x, 147), 255)
grove.putalpha(canopy)


@lru_cache(None)
def palm(h):
    im = Image.new("RGBA", (h * 2, h * 2))
    d = ImageDraw.Draw(im)
    d.line([(h, 2 * h), (h - 3, h * 1.42), (h, h)], "#100f21", max(1, h // 16))
    for i in range(12):
        a = i * 0.524
        for j in range(int(h * (0.62 + 0.13 * sin(5 * i)))):
            x = h + j * cos(a)
            y = h + 0.58 * j * sin(a) + 0.87 * j * j / h
            d.line(
                (
                    x,
                    y,
                    x + cos(a) * 2,
                    y + h * 0.11 * (1 - j / h) * (0.78 + 0.36 * sin(8 * j)),
                ),
                ["#0c1c23", "#10162a", "#1b2b2e"][i % 3],
            )
    return im


def layer(im, src, cx, bottom, scale):
    w, h = src.size
    x0 = cx - w * scale / 2
    y0 = bottom - h * scale
    box = (
        max(0, int(x0)),
        max(0, int(y0)),
        min(im.width, int(x0 + w * scale) + 1),
        min(im.height, int(bottom) + 1),
    )
    if box[2] <= box[0] or box[3] <= box[1]:
        return
    # Crop the source in floating point coordinates before pixel sampling.
    a, b, c, d = box
    bounds = (
        max(0, (a - x0) / scale),
        max(0, (b - y0) / scale),
        min(w, (c - x0) / scale),
        min(h, (d - y0) / scale),
    )
    if bounds[2] - bounds[0] < 0.05 or bounds[3] - bounds[1] < 0.05:
        return
    obj = src.resize((c - a, d - b), Image.Resampling.LANCZOS, box=bounds)
    im.paste(obj, (a, b), obj)


def lantern(d, x, y, r):
    if r:
        d.rectangle((x - r, y - r, x + r, y + r), "#d55b28")
        d.rectangle((x - r + 1, y - r, x + r - 1, y + r), "#ffb945")
        d.line((x - r, y + r, x + r, y + r), "#79302b")
    d.line((x, y, x, y + r), "#fffabc")


class City:
    def __init__(self, t):
        self.t = t
        self.r = ramp(5, 19, t)
        self.f = ramp(16, 42, t)
        self.open = ramp(25.0, 35.7, t)
        self.H = 363 + round(277 * self.open)
        self.k = 0.85 - 0.145 * self.r - 0.392 * self.f
        self.cx = 180 + 28 * self.f
        self.y = round(209 - 14 * self.r + 149 * self.open)
        self.bank = self.y + round(34 + 23 * self.r + 16 * self.f)
        self.im = Image.new("RGB", (360, self.H))
        self.d = ImageDraw.Draw(self.im)
        self.gl = Image.new("RGB", self.im.size)
        self.g = ImageDraw.Draw(self.gl)
        self.n = ramp(0.4, 6.4, t)

    def spark(self, x, y, c, r):
        self.g.ellipse((x - r, y - r, x + r, y + r), c)

    def sky(self, t):
        h = self.y
        mixsky = sunset[:h] * (1 - self.n) + midnight[:h] * self.n
        xx = 284 + 2 * t
        yy = 74 + t * 14
        dist = (X[:h] - xx) ** 2 + (Y[:h] - yy) ** 2
        mixsky += np.exp(-dist / 2600)[:, :, None] * [63, 43, 11] * (1 - self.n)
        mixsky[dist < 17**2] = mixsky[dist < 17**2] * self.n + np.array(
            [255, 241, 176]
        ) * (1 - self.n)
        mixsky += ((X[:h] % 2 + 2 * (Y[:h] % 2)) - 1.5)[:, :, None]
        self.im.paste(Image.fromarray((mixsky.clip(0, 255) // 4 * 4).astype("uint8")))
        self.im.paste(
            "#34214c",
            (0, 0, 360, 310),
            cloud.crop((int(t * 3), 0, int(t * 3) + 360, 310)).point(
                lambda x: x * (1 - 0.87 * self.n)
            ),
        )
        for a, b, c, v in stars:
            x = int(a * 360)
            y = int(b * 270)
            q = int(self.n * c * (154 + 70 * sin(t * 2 + v * 42)))
            if q > 49:
                self.d.point((x, y), (q, q, q + 22))
            if q > 205:
                self.spark(x, y, "#74adff", 1)
        x = 45
        y = round(54 - 0.45 * t - 26 * self.r + 49 * self.open)
        k = ramp(2.6, 6.6, t)
        self.im.paste(portrait, (x, y), mask.point(lambda a: a * k))
        for j in range(10):
            x = round(64 * t - j * 12)
            y = round(105 - 9 * t + sin(j * 2) * 9 + j)
            f = round(2 * sin(t * 9 + j))
            self.d.line([(x - 3, y + f), (x, y), (x + 3, y + f)], "#26152f")

    def stars(self, t, first, second):
        for start, xx in [(first, 329), (second, 252)]:
            p = (t - start) / 1.14
            if 0 < p < 1:
                for i in range(35):
                    x = xx - 114 * p + i
                    y = 10 + 72 * p - i * 0.63
                    b = int(245 * (1 - i / 35) * sin(p * pi) ** 0.5)
                    if b > 42:
                        self.d.point(
                            (x, y),
                            (min(255, b + 10), min(255, b + 16), min(255, b + 39)),
                        )
                    if i == 0 and b > 125:
                        self.d.line((x - 1, y, x + 1, y), "#ffefce")
                        self.d.line((x, y - 1, x, y + 1), "#ffefce")

    def palace(self, t):
        y = self.y
        cx = self.cx
        k = self.k
        # Elevated views reveal the roofs and skyline behind the pavilion.
        scale = 0.65 - 0.134 * self.f
        h = scale * (133 + 64 * self.r + 207 * self.f - 61 * self.f * (1 - self.open))
        horizon = round(y - h)
        visible = round(h / scale)
        backdrop = western.crop((0, 0, 1174, visible))
        if self.n < 1:
            backdrop = ImageEnhance.Brightness(backdrop).enhance(0.48 + 0.52 * self.n)
        layer(self.im, backdrop, cx, y, scale)
        # Independent nearer trees and palace roofs screen the bases of the towers.
        treeband = grove
        layer(self.im, treeband, cx, y, scale)
        # Dark treetops separate the rear roofs and the wall.
        d = self.d
        d.rectangle((0, y - 10 - 4 * self.f, 359, y), "#101a29")
        for j in range(54):
            x = (j * 43.8 + cx * 0.57) % 400 - 20
            v = y - 9 - 5 * self.f - 5 * sin(j * 9)
            d.ellipse((x - 10, v - 9, x + 10, v + 9), "#101b28")
        d.rectangle((0, y - 7, 359, y), "#9d4e2b")
        d.line((0, y - 7, 359, y - 7), "#f4b456")
        for x in range(0, 360, 4):
            d.point((x, y - 8), "#f4b456")
        # Pre-filter fine tile and column strokes while pulling away.
        light = ramp(1.7, 5.45, t)
        base = Image.blend(day, night, light) if light < 1 else night
        width = round(359 * k)
        h = round(width * 0.625)
        obj = base.resize((width, h), Image.Resampling.LANCZOS)
        loc = (round(cx - width / 2), y - h)
        layer(self.im, base, cx, y, 359 * k / 960)
        self.gl.paste(obj.convert("RGB").point(lambda v: v * 0.11), loc)
        self.spark(
            cx,
            y - h + 4,
            (round(194 * light), round(120 * light), round(45 * light)),
            2,
        )
        self.cover = obj.getchannel("A")
        self.loc = loc

    def people(self, t):
        y = self.y
        bank = self.bank
        d = self.d
        d.rectangle((0, y, 359, bank), "#45323a")
        depth = bank - y - 17
        # Two broad lawns and pale central approach.
        for side in (-1, 1):

            def p(u, v):
                return (self.cx + side * u * (1 + 0.21 * v), y + 5 + (depth - 7) * v)

            for a, b in [(0, 0.46), (0.53, 1)]:
                d.polygon(
                    [p(11, a), p(154, a), p(154, b), p(11, b)], "#294332", "#726443"
                )
                for j in range(5):
                    z = a + 0.06 + j * 0.084
                    d.line([p(13, z), p(152, z)], "#344b32")
            d.line([p(6, 0), p(6, 1)], "#ae7950")
            for u in [12, 149]:
                for v in (0.08, 0.44, 0.56, 0.94):
                    xx, zz = p(u, v)
                    d.line((xx, zz - 11, xx, zz), ink)
                    d.point((xx, zz - 11), "#fff4ba")
                    self.spark(xx, zz - 11, (132, 84, 39), 2)
        d.rectangle((0, bank - 17, 359, bank - 10), "#856249")
        d.line((0, bank - 17, 359, bank - 17), "#d89a65")
        for i, (a, b, c, v, u) in enumerate(folk):
            if i % 3 and i % 7 != 1 and i % 5:
                continue
            # Small stationary groups on the grass and lanes of walkers.
            moving = i % 4 == 0
            speed = (3 + v * 4) * (-1 if i % 3 else 1)
            if moving:
                x = round((b * 432 + speed * t + self.cx * 0.42) % 432 - 36)
                z = bank - 11 - round(5 * c) if i % 8 else y + 4
            else:
                x = round((b * 402 + self.cx * 0.45) % 402 - 21)
                group = folk[(i // 7) * 7]
                z = y + round(2 + depth * (0.1 + 0.72 * group[0] + 0.13 * (a - 0.5)))
                x = round((group[1] * 416 + v * 18 + self.cx * 0.44) % 412 - 28)
            h = (4.5 + c * 5 + a * 2) * (0.48 + 0.52 * self.k)
            col = [
                "#b45f56",
                "#dfb67d",
                "#773b4c",
                "#435d8a",
                "#241c30",
                "#c9b490",
                "#37526e",
                "#372334",
            ][int(u * 8)]
            if (i % 7 == 0 or i % 11 == 0) and not moving:
                continue
            if moving:
                walk(d, x, z, h, t, speed, col, u)
            else:
                if i % 5 == 1:
                    h *= 0.55
                d.line((x, z, x + 1, z - 2), ink)
                d.line((x, z - 2, x, z - h * 0.76), col, 1 if h < 5 else 2)
                d.point((x, z - h), ink)
            if i % 11 == 0 and sin(v * 50 + t * 3) > 0.74:
                d.point((x + 1, z - h + 1), "#a0dfff")
        for j in range(12):
            x = round(self.cx + (j - 5.5) * 24 * self.k)
            z = y + 6 + round((depth - 11) * (0.54 if j % 2 else 0.18))
            if abs(x - self.cx) > 20:
                d.ellipse((x - 4, z - 4, x + 4, z + 1), "#152723")
                d.line((x - 3, z - 3, x + 1, z - 4), "#657033")
        for rel, h0 in [
            (-392, 61),
            (-285, 55),
            (-201, 56),
            (-154, 48),
            (141, 49),
            (175, 58),
            (276, 50),
            (372, 59),
        ]:
            x = self.cx + rel * (0.13 + 1.04 * self.k)
            height = h0 * (0.59 + 0.41 * self.k)
            layer(self.im, palm(80), x, bank - 13, height / 80)
        for j in range(-9, 10):
            x = round(self.cx + j * (22 + 13 * self.k))
            z = bank - 11
            h = round(17 * self.k) + 4
            d.line((x, z - h, x, z), ink)
            bright = ramp(1.8 + abs(j) * 0.28, 2.5 + abs(j) * 0.28, t)
            if bright:
                d.line((x - 1, z - h, x + 1, z - h), "#fff1b8")
                self.spark(
                    x, z - h, tuple(round(bright * c) for c in (255, 178, 74)), 5
                )
        d.rectangle((0, bank - 10, 359, bank), "#101325")
        for j in range(0, 360, 12):
            d.line((j, bank - 9, j, bank - 4), "#312333")
            d.point((j, bank - 7), "#a96843")
        d.line((0, bank - 10, 359, bank - 10), "#da9055")
        d.line((0, bank - 2, 359, bank - 2), "#dda052")
        edge(self, t)

    def lanterns(self, t):
        # Light the far bank first. Use the roof alpha as a silhouette.
        a = Image.new("RGBA", self.im.size)
        brush = ImageDraw.Draw(a)
        for i, (q, b, c, u, v) in enumerate(lights):
            age = t - 12.5 - 26 * q
            if age < 0:
                continue
            speed = 8 + v * 12
            # Altitude is independent of the change to full-screen framing.
            y = self.y - 6 - speed * (age - 0.94 * (1 - np.exp(-age / 0.94)))
            x = (
                (b * 240 + 101 if b < 0.26 else b * 340 + 10)
                + 2.6 * age
                + 8 * sin(age * 0.45 + v * 8)
            )
            if y < -9 or y > self.y or x > 366:
                continue
            # Draw all lanterns in the same native coordinate system.
            r = int(c**3 * 2.97)
            x = round(x)
            y = round(y)
            lantern(brush, x, y, r)
            if (
                0 <= x - self.loc[0] < self.cover.width
                and 0 <= y - self.loc[1] < self.cover.height
            ):
                if self.cover.getpixel((x - self.loc[0], y - self.loc[1])) > 80:
                    continue
            self.spark(x, y, (int(199 + 31 * sin(t * 5 + i)), 74, 16), r + 1.6)
        a.paste(
            (0, 0, 0, 0),
            (
                *self.loc,
                self.loc[0] + self.cover.width,
                self.loc[1] + self.cover.height,
            ),
            self.cover,
        )
        self.im.paste(a, (0, 0), a)
        # First wish. It passes in front of the wall, drifting into the smaller lights.
        if t > 10.12:
            age = t - 10.12
            x = round(260 + 10 * sin(age * 0.49) + age * 1.75)
            y = round(232 - 17 * (age - 0.76 * (1 - np.exp(-age / 0.76))))
            if y > -12:
                radius = round((4 - 2 * ramp(1, 9, age)) * ramp(0, 0.6, age))
                lantern(self.d, x, y, radius)
                self.spark(x, y, "#ff7129", radius + 3)

    def river(self, t):
        self.im = ImageChops.add(self.im, self.gl.filter(ImageFilter.GaussianBlur(3)))
        self.im = ImageChops.add(
            self.im,
            self.gl.filter(ImageFilter.GaussianBlur(9)).point(lambda v: v * 0.55),
        )
        b = self.bank
        n = self.H - b
        px = X[:n]
        py = Y[:n]
        phase = px * 0.068 + py * 1.76 + t * 2
        w = (
            np.sin(phase)
            + np.cos(px * 0.031 + py * 0.74 - t * 1.12)
            + noise[:n] * np.sin(phase * 0.61)
        )
        u = np.clip(px + w * (1.3 + py * 0.054), 0, 358.99)
        source = np.asarray(self.im)
        row = np.clip(b - 3 - py * 1.48 + w * 3, 0, b - 1.01)
        shine = source[b - 15 : b - 3].max(axis=0)
        # Sample moving reflections continuously to avoid one-pixel flashes.
        x0 = u.astype(int)
        y0 = row.astype(int)
        dx = (u - x0)[:, :, None]
        dy = (row - y0)[:, :, None]
        a = source[y0, x0] * (1 - dx) + source[y0, x0 + 1] * dx
        b0 = source[y0 + 1, x0] * (1 - dx) + source[y0 + 1, x0 + 1] * dx
        reflection = ((1 - dy) * a + dy * b0) * 0.55
        reflection += (shine[x0] * (1 - dx) + shine[x0 + 1] * dx) * (
            0.015 + 0.57 * (0.5 + 0.5 * np.cos(phase + w)) ** 5
        )[:, :, None]
        reflection *= np.exp(-py[:, :, None] / 121)
        # Small moving wave slopes stretch bright lamps along the viewing direction.
        along = px + 4 * np.sin(py * 0.8 + t * 1.33) + w * (1.1 + 0.028 * py)
        spacing = 22 + 13 * self.k
        dst = (along - self.cx + spacing * 0.5) % spacing - spacing * 0.5
        glints = (0.5 + 0.5 * np.cos(phase + 1.7 * w + 0.04 * px)) ** 4
        highlights = np.exp(-(dst**2) / (9 + 0.31 * py)) * np.exp(-py / 90) * glints
        reflection = reflection * 0.68 + highlights[:, :, None] * [252, 178, 65]
        self.im.paste(
            Image.fromarray((reflection + [5, 11, 30]).clip(0, 255).astype("uint8")),
            (0, b),
        )

    def boats(self, t):
        d = ImageDraw.Draw(self.im)
        for i, (pos, speed, z) in enumerate(
            [(498, -8, 22), (-636, 21, 82), (558, -10, 132)]
        ):
            x = round(pos + t * speed)
            y = self.bank + z + round(0.85 * sin(t * 2 + i))
            c = ["#ffb667", "#66deff", "#eb759b"][i]
            for j in range(2, 48, 2):
                u = x + int(5 * sin(t * 3 + j * 4))
                d.line(
                    (u - 6, y + j, u + 4, y + j),
                    tuple(
                        int(
                            int(c[z : z + 2], 16)
                            * (0.36 + 0.28 * sin(t * 2 + j))
                            * (1 - j / 55)
                        )
                        for z in [1, 3, 5]
                    ),
                )
            for j in range(28):
                u = x - int(np.sign(speed)) * (22 + j)
                d.point((u, y + 3 + j * 0.2 + sin(t * 4 + j)), "#7199b3")
            if x < -70 or x > 430:
                continue
            boat = cruiser(t + i, False)
            if speed > 0:
                boat = boat.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            bd = ImageDraw.Draw(boat)
            for j in [65, 122, 140]:
                bd.line((94 if j == 65 else 38, j, 425, j), c, 10)
            layer(self.im, boat, x, y + 3, 0.116 if i != 2 else 0.151)

    def cruise(self, t, scale):
        # Camera retreats as the vessel sails left with a trailing wake.
        if t > 34:
            return
        cx = (
            180
            + 12 * scale
            - 2 * t
            - 17 * (max(0, t - 15) - 2 * (1 - np.exp(-max(0, t - 15) / 2)))
        )
        bottom = (
            self.bank
            + 153 * scale
            + 14
            - 67 * ramp(0.32, 3.6, scale)
            + sin(1.23 * t) * 1.1
        )
        if cx + 220 * scale < -76:
            return
        d = ImageDraw.Draw(self.im)
        for j in range(1, 62):
            v = bottom - 6 * scale + j
            for u in (0.23, 0.29, 0.36, 0.43, 0.58, 0.72, 0.87):
                x = cx + 440 * scale * (u - 0.5) + sin(j * 1.9 + t * 2 + u) * j * 0.22
                a = (1 - j / 62) * (0.55 + 0.38 * sin(j * 11 + u * 7 + t * 2))
                if a > 0.18:
                    d.line(
                        (x - 4 * scale, v, x + 9 * scale, v),
                        tuple(round(q * a) for q in (242, 162, 86)),
                    )
        for j in range(48):
            x = cx + 193 * scale + j * 1.4
            v = bottom - 9 * scale + j * 0.17 + sin(j + t * 5)
            d.point((x, v), "#7e7783")
        sprite = cruiser(t)
        # The hull reflection follows the same scale, position and bob as the boat.
        if bottom - 9 * scale < self.H:
            span = round(scale * 440)
            height = max(1, round(scale * 158))
            obj = sprite.resize((span, height), Image.Resampling.LANCZOS).transpose(
                Image.Transpose.FLIP_TOP_BOTTOM
            )
            for j in range(height * 2):
                row = int(4 + j * 0.53 + 2 * sin(t * 2 + j * 0.65))
                if row >= height:
                    continue
                strip = obj.crop((0, row, span, row + 1))
                alpha = strip.getchannel("A").point(
                    lambda a: a
                    * (0.19 + 0.52 * (0.5 + 0.5 * sin(j * 2.9 + t * 3.2)))
                    * (1 - j / (2 * height))
                )
                dx = round(cx - span * 0.5 + (2 + j * 0.1) * sin(j * 1.48 + t * 2))
                self.im.paste(strip, (dx, round(bottom - 7 * scale) + j), alpha)
        layer(self.im, sprite, cx, bottom, scale / 3)


def setup(fn):
    global callback
    callback = fn


def frame(i):
    t = i / 30
    city = City(t)
    callback(city, t)
    return city.im


def composite(i, prev, cur, nxt):
    t = i / 30
    # Short, centred shutter at native resolution. Keep the editor pin-sharp.
    H = cur.height
    w = 0.15 + 0.07 * max(sin(pi * ramp(5, 19, t)), sin(pi * ramp(25, 31.7, t)))
    high = min(prev.height, cur.height, nxt.height)
    box = (0, 0, 360, high)
    nearby = Image.blend(prev.crop(box), nxt.crop(box), 0.5)
    cur.paste(Image.blend(cur.crop(box), nearby, 2 * w))
    out = Image.new("RGB", (1080, 1920))
    if H < 640:
        p = panel.copy()
        p.paste(editor(t), (43, 94))
        out.paste(p.resize((1080, 833), Image.Resampling.LANCZOS), (0, H * 3))
    art = pixel_grid(cur)
    out.paste(art.resize((1080, art.height * 4), N).crop((0, 0, 1080, H * 3)))

    return out.tobytes()


def render(fn):
    def frames(total, workers):
        # One frame of lookahead keeps previews consistent with the full film.
        with Pool(workers, initializer=setup, initargs=(fn,)) as pool:
            it = pool.imap(frame, range(min(total + 1, FPS * LENGTH)))
            prev = cur = next(it)
            for i in range(total):
                nxt = next(it, cur)
                yield composite(i, prev, cur, nxt)
                prev, cur = cur, nxt

    encode(frames, "Jasmine.mp4", FPS, LENGTH)
