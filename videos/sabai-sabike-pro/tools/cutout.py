"""Cut the three bikes out of the poster crops (assets/src/*.png -> assets/*.png) with rembg."""
import sys
from PIL import Image
from rembg import new_session, remove

model = sys.argv[1] if len(sys.argv) > 1 else "isnet-general-use"
session = new_session(model)
for k in ("adv160", "xadv750", "mt07"):
    im = Image.open(f"/tmp/sabai-src/{k}.png").convert("RGB")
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
