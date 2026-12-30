# python inkfilm.py STILL.jpg OUT.png [X Y SIZE] : inks a film still for the film panel, white dots and lines on clear.
# X and Y are the middle of the square to cut out and SIZE its side, all 0 to 1 (SIZE of the height). Needs Pillow and numpy.
import sys
import numpy as np
from PIL import Image, ImageFilter, ImageOps

N, PITCH = 680, 13.6
src, out = sys.argv[1:3]
x, y, size = [float(v) for v in sys.argv[3:6]] if len(sys.argv) > 5 else (0.5, 0.5, 1.0)
im = ImageOps.exif_transpose(Image.open(src)).convert("L")
s = min(size * im.height, im.width)
left = min(max(x * im.width - s / 2, 0), im.width - s)
top = min(max(y * im.height - s / 2, 0), im.height - s)
im = im.resize((N, N), Image.LANCZOS, box=(left, top, left + s, top + s))


def blur(r):
    return np.asarray(im.filter(ImageFilter.GaussianBlur(r)), float)


def ramp(a, b, v):
    v = np.clip((v - a) / (b - a), 0, 1)
    return v * v * (3 - 2 * v)


fine, soft, tone, wide = blur(1.5), blur(5), blur(2.6), blur(60)
lo, hi = np.percentile(fine, [3, 98.5])
norm = lambda v: (v - lo) / max(hi - lo, 1)
v = np.clip(norm(tone) + 0.45 * (norm(tone) - norm(wide)), 0, 1)
v = v ** (np.log(0.42) / np.log(np.clip(np.median(v), 0.05, 0.95)))  # the middle tone always ends up at the same gray
v = (v - 0.5) * 1.15 + 0.5
j, i = np.mgrid[0:N, 0:N]
k = 2 * np.pi * 0.7071 / PITCH
t = 0.5 + 0.25 * (np.cos((i + j) * k) + np.cos((i - j) * k))
ink = ramp(-0.05, 0.05, v - (1 - t) * 0.74 - 0.1)
ink = np.where(v > 0.84, 1, np.where(v < 0.15, 0, ink))
edge = norm(fine) - norm(soft)
ink = ink * (1 - ramp(0.04, 0.06, -edge))
ink = np.where((edge > 0.06) & (v > 0.25), np.maximum(ink, ramp(0.06, 0.09, edge)), ink)
a = Image.fromarray((ink * 255).astype("uint8"))
white = Image.new("L", (N, N), 255)
Image.merge("LA", (white, a)).save(out, optimize=True)
