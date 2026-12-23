"""Fixed dusk palette. Quantize on a 270 by 480 grid before 4x integer presentation."""

import numpy as np
from PIL import Image

colors = """080b1b 101127 141b32 1c2540 263455 324771 465a83 6a79a0 939cc1 c0cade
101b26 16272c 213634 304633 52603e 838051
191334 261a3c 302348 422a50 59375f 705074 906181 b2718b d78994 f8a78d
241526 361d2d 562632 732f36 99353a bc4435 e46140 ff8050
251b24 3f2626 5f332c 7b4733 9a5931 ba7031 da8b30 f2a637 ffc54e ffdb77 ffe8a2 fff6d5
291f35 3b2a3c 50394c 714c55 915d5f b98069 d9a078 f4c19a
162343 173459 205072 377ba0 59b7bb 9ededa
47263f 6d324e a64662 e3757b""".split()
rgb = np.array([list(bytes.fromhex(c)) for c in colors], np.int32)


def lookup():
    pts = np.indices((64, 64, 64), dtype=np.int32).reshape(3, -1).T * 4 + 2
    dist = np.full(len(pts), 10**7)
    table = np.zeros(len(pts), np.uint8)
    for i, col in enumerate(rgb):
        a, b, c = (pts - col).T
        diff = 3 * a * a + 4 * b * b + 2 * c * c
        take = diff < dist
        table[take] = i
        dist[take] = diff[take]
    return table.reshape(64, 64, 64)


lut = lookup()
tone = np.tile(
    np.array(
        [[-5, 2, -4, 3], [4, -2, 5, -1], [-3, 3, -5, 2], [5, -1, 4, -2]], np.int16
    ),
    (120, 68),
)[:, :270]


def pixel_grid(im):
    h = (im.height * 3 + 3) // 4
    if im.height % 4:
        padded = Image.new("RGB", (360, im.height + 2))
        padded.paste(im)
        padded.paste(
            im.crop((0, im.height - 1, 360, im.height)).resize((360, 2)), (0, im.height)
        )
        im = padded
    a = im.resize((270, h), Image.Resampling.LANCZOS, box=(0, 0, 360, 4 * h / 3))
    vals = np.asarray(a).astype(np.int16)
    v = (vals + tone[:h, :, None]).clip(0, 255) >> 2
    indices = lut[v[:, :, 0], v[:, :, 1], v[:, :, 2]]
    return Image.fromarray(rgb[indices].astype("uint8"))
