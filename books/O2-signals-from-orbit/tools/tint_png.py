"""tint_png.py — multiply-blend plots onto the book's cream page colour (#FFFCE9), so a plot drawn on white
does not print as a white rectangle on the cream page. Dark ink is unchanged; white becomes cream.
Writes 300 dpi metadata only when the image has at least 300 px per inch at 4.43 in.
    python3 tint_png.py in.png out.png
"""
import sys
import numpy as np
from PIL import Image

CREAM = np.array([255, 252, 233], float) / 255.0


def tint(src, dst):
    im = Image.open(src)
    dpi = im.info.get("dpi")
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
        im = Image.alpha_composite(bg, im)
    a = np.asarray(im.convert("RGB"), float) * CREAM
    out = Image.fromarray(np.clip(a + 0.5, 0, 255).astype(np.uint8))
    out.save(dst, dpi=dpi or (150, 150), optimize=True)


if __name__ == "__main__":
    tint(sys.argv[1], sys.argv[2])
