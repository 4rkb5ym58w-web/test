"""Logo + contact icons cut from the poster (no separate brand files exist)."""
from PIL import Image, ImageDraw

im = Image.open("assets/affiche.jpg")
fx, fy = im.width / 1054, im.height / 1567
box = lambda a, b, c, d: (round(a * fx), round(b * fy), round(c * fx), round(d * fy))

logo = im.crop(box(335, 14, 755, 262))
logo = logo.resize((logo.width * 2, logo.height * 2), Image.LANCZOS)
logo.save("assets/src/logo.png")
# blue-sky chroma key: the logo is white / grey / black / orange on blue
import numpy as np
a = np.asarray(logo).astype(float)
r, g, b = a[..., 0], a[..., 1], a[..., 2]
blueness = (b - np.maximum(r, g)) - 0.25 * (np.maximum(r, g) - np.minimum(r, g)) * 0
alpha = np.clip(1 - (blueness - 18) / 40, 0, 1)
# despill: pull residual blue out of semi-transparent edges
b2 = np.minimum(b, np.maximum(r, g) + 12)
h, w = alpha.shape
alpha[: int(h * 0.38), int(w * 0.88):] = 0   # palm leaf, top-right corner
alpha[: int(h * 0.3), : int(w * 0.04)] = 0   # palm leaf, top-left corner
alpha[int(h * 0.95):, :] = 0                 # banner edge along the bottom
out = np.dstack([r, g, np.where(alpha < 1, b2, b), alpha * 255]).astype(np.uint8)
Image.fromarray(out, "RGBA").save("assets/logo.png")

def icon(b, name, radius):
    ic = im.crop(box(*b)); ic = ic.resize((ic.width * 3, ic.height * 3), Image.LANCZOS)
    m = Image.new("L", ic.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, ic.width - 1, ic.height - 1), radius=int(ic.width * radius), fill=255)
    ic.putalpha(m); ic.save(f"assets/{name}.png")

icon((127, 1461, 201, 1533), "icon-whatsapp", 0.5)
icon((646, 1460, 714, 1528), "icon-snapchat", 0.24)
