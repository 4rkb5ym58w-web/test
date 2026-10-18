"""Extend the poster's top/bottom edges (assets/edge-top.jpg, edge-bottom.jpg) so the
1080x1920 frame is filled without a blurred backdrop. Poster space = 1054x1567."""
from PIL import Image, ImageFilter
import numpy as np

im = Image.open("assets/affiche.jpg").resize((1054, 1567), Image.LANCZOS)
a = np.asarray(im).astype(float)
H = 70
W = 1054

# top: mirror the palms in the corners, continue the flat sky in the middle
mirror = a[1:H + 1][::-1]
sky = np.repeat(a[0:4].mean(0, keepdims=True), H, 0)
sky = np.asarray(Image.fromarray(sky.astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))).astype(float)
x = np.arange(W)
w = np.clip(np.minimum((x - 300) / 60, (800 - x) / 60), 0, 1)[None, :, None]  # 1 = sky
top = mirror * (1 - w) + sky * w
Image.fromarray(top.astype(np.uint8)).save("assets/edge-top.jpg", quality=95)

# bottom: sand texture from a clean patch between the badges, mirrored-tiled
patch = a[1292:1292 + H, 645:765]  # clean sand between the X-ADV and MT-07 badges
# tile with 24px cross-faded seams (no mirroring, so no kaleidoscope pattern)
step, ov = 96, 24
row = np.zeros((H, W + 120, 3)); acc = np.zeros((1, W + 120, 1))
ramp = np.ones(120); ramp[:ov] = np.linspace(0, 1, ov); ramp[-ov:] = np.linspace(1, 0, ov)
for i, x0 in enumerate(range(0, W, step)):
    tile = patch if i % 2 == 0 else patch[::-1]  # vertical flip only, breaks repetition
    row[:, x0:x0 + 120] += tile * ramp[None, :, None]; acc[:, x0:x0 + 120] += ramp[None, :, None]
row = (row / np.maximum(acc, 1e-6))[:, :W]
# match the brightness of the poster's last rows, darken slightly toward the frame edge
row *= (a[1560:1567].mean() / row.mean())
row *= np.linspace(1.0, 0.82, H)[:, None, None]
# feather the seam into the last poster rows
blend = np.linspace(1, 0, 12)[:, None, None]
row[:12] = a[1566:1567] * blend + row[:12] * (1 - blend)
Image.fromarray(np.clip(row, 0, 255).astype(np.uint8)).save("assets/edge-bottom.jpg", quality=95)
