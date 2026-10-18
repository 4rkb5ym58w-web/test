"""Cut the three bikes out of the poster (assets/affiche.jpg -> assets/*.png) with rembg."""
import sys
from PIL import Image
from rembg import new_session, remove

model = sys.argv[1] if len(sys.argv) > 1 else "isnet-general-use"
session = new_session(model)
poster = Image.open("assets/affiche.jpg").convert("RGB")
fx, fy = poster.width / 1054, poster.height / 1567
# bike boxes in 1054x1567 poster space, above the badges
BOXES = {"adv160": (0, 850, 300, 1335), "xadv750": (275, 740, 680, 1340), "mt07": (640, 815, 1054, 1350)}
for k, (a, b, c, d) in BOXES.items():
    im = poster.crop((round(a * fx), round(b * fy), round(c * fx), round(d * fy)))
    im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
    out = remove(im, session=session, alpha_matting=True, alpha_matting_foreground_threshold=235,
                 alpha_matting_background_threshold=20, alpha_matting_erode_size=6)
    out.save(f"assets/{k}.png")
    print(k, out.size)

# keep only the largest connected shape (drops bits of the badges under the wheels)
import numpy as np
from scipy import ndimage
for k in ("adv160", "xadv750", "mt07"):
    im = Image.open(f"assets/{k}.png").convert("RGBA")
    a = np.asarray(im).copy()
    lab, n = ndimage.label(a[..., 3] > 40)
    if n > 1:
        sizes = ndimage.sum(np.ones_like(lab), lab, range(1, n + 1))
        keep = ndimage.binary_dilation(lab == (np.argmax(sizes) + 1), iterations=4)
        a[..., 3] = np.where(keep, a[..., 3], 0)
    bbox = Image.fromarray(a).getbbox()
    Image.fromarray(a).crop(bbox).save(f"assets/{k}.png")
    print(k, "cleaned", bbox)

# soft fade over the bottom 12% hides the badge emblems stuck under the tyres
for k in ("adv160", "xadv750", "mt07"):
    a = np.asarray(Image.open(f"assets/{k}.png").convert("RGBA")).copy()
    h = a.shape[0]; n = int(h * 0.12)
    ramp = np.ones(h); ramp[h - n:] = np.linspace(1, 0, n) ** 1.5
    a[..., 3] = (a[..., 3] * ramp[:, None]).astype(np.uint8)
    Image.fromarray(a).save(f"assets/{k}.png")
