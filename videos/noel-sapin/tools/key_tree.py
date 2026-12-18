"""Cut the wooden tree out of the kitchen footage and stabilise it.

1. Colour key (HSV): keep the beige/amber wood (hue 27-52) and lit LEDs; the
   grey kitchen has no saturation and the sweet potatoes are redder (hue 18-25).
2. Silhouette: close the lattice, keep the largest blob (the tree), so stray
   warm pixels elsewhere in the kitchen are dropped. Lattice holes stay
   transparent because the final alpha is key AND silhouette.
3. Stabilise: the phone moves, so each frame is scaled to a constant tree
   height and placed with its base centred on a fixed point.

Usage: python3 tools/key_tree.py <src_frames_dir> <out_dir> [preview.png]
"""
import sys, os, glob
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

src, out = sys.argv[1:3]
os.makedirs(out, exist_ok=True)
files = sorted(glob.glob(os.path.join(src, "*.png")))

OUT_W, OUT_H = 720, 1000          # output canvas
TARGET_H = 900                    # tree height (star tip to base) in the output
BASE_Y = 960                      # where the base sits in the output


def key(rgb):
    x = rgb.astype(np.float32) / 255
    r, g, b = x[..., 0], x[..., 1], x[..., 2]
    v = x.max(-1)
    c = v - x.min(-1)
    s = np.where(v > 0, c / np.maximum(v, 1e-6), 0)
    hue = np.zeros_like(v)
    m = (c > 1e-6) & (v == r)
    hue[m] = (60 * ((g - b)[m] / c[m])) % 360
    m2 = (c > 1e-6) & (v == g) & ~m
    hue[m2] = 60 * ((b - r)[m2] / c[m2]) + 120
    wood = (hue >= 26.5) & (hue <= 52) & (s >= 0.3) & (v >= 0.28)   # potatoes sit at hue 18-25
    led = (v > 0.92) & (s < 0.45) & (r >= g)
    k = wood | led
    return ndimage.binary_opening(k, structure=np.ones((2, 2)))


def silhouette(k):
    closed = ndimage.binary_closing(k, structure=np.ones((15, 15)), iterations=1)
    closed = ndimage.binary_fill_holes(closed)
    lab, n = ndimage.label(closed)
    if n == 0:
        return closed
    sizes = ndimage.sum(closed, lab, range(1, n + 1))
    return lab == (1 + int(np.argmax(sizes)))


# pass 1: masks and the tree's bounding box per frame
frames, boxes = [], []
for f in files:
    rgb = np.array(Image.open(f).convert("RGB"))
    k = key(rgb)
    sil = silhouette(k)
    # triangular envelope around the tree's axis: drops kitchen bits that the
    # closing glued to the tree (the kettle on the left, potatoes on the right)
    ys, xs = np.nonzero(sil)
    t0, t1 = ys.min(), ys.max()
    hgt = max(t1 - t0, 1)
    axis = np.median(xs[ys < t0 + 0.6 * hgt])
    yy, xx = np.mgrid[0:k.shape[0], 0:k.shape[1]]
    frac = np.clip((yy - t0) / hgt, 0, 1)
    # the LED string follows the tree's outline, so its spread says how wide the
    # tree is at this angle (narrow when it is seen edge-on)
    rgbf = rgb.astype(np.int16)
    led = (rgbf.min(-1) > 200) & sil
    ly, lx = np.nonzero(led)
    spread = np.percentile(np.abs(lx - axis), 97) if len(lx) > 20 else hgt
    env = np.abs(xx - axis) <= np.minimum(hgt * (0.07 + 0.3 * frac), spread + 35 + 30 * (frac > 0.9))
    k = k & env
    sil = silhouette(k)
    alpha = (k & ndimage.binary_dilation(sil, iterations=2)).astype(np.uint8) * 255
    ys, xs = np.nonzero(sil)
    boxes.append((ys.min(), ys.max(), np.median(xs)))
    frames.append((rgb, alpha))

# smooth the camera motion (moving average) so the tree does not jitter
top = ndimage.uniform_filter1d(np.array([b[0] for b in boxes], float), 9, mode="nearest")
bot = ndimage.uniform_filter1d(np.array([b[1] for b in boxes], float), 9, mode="nearest")
cx = ndimage.uniform_filter1d(np.array([b[2] for b in boxes], float), 15, mode="nearest")

previews = []
for i, (f, (rgb, alpha)) in enumerate(zip(files, frames)):
    a = Image.fromarray(alpha).filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.GaussianBlur(1.0))
    im = Image.fromarray(rgb).convert("RGBA")
    im.putalpha(a)
    s = TARGET_H / (bot[i] - top[i])
    im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    canvas = Image.new("RGBA", (OUT_W, OUT_H), (0, 0, 0, 0))
    canvas.alpha_composite(im, (round(OUT_W / 2 - cx[i] * s), round(BASE_Y - bot[i] * s)))
    canvas.save(os.path.join(out, os.path.basename(f)))
    if len(sys.argv) > 3 and i in (6, 36, 72, 109, 140):
        bg = Image.new("RGBA", canvas.size, (20, 40, 80, 255))
        bg.alpha_composite(canvas)
        previews.append(bg.convert("RGB").resize((288, 400)))
if previews:
    sheet = Image.new("RGB", (288 * len(previews), 400))
    for k, p in enumerate(previews):
        sheet.paste(p, (288 * k, 0))
    sheet.save(sys.argv[3])
print("frames:", len(files))
