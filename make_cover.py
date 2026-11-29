"""Pre-render the tilted cover screenshot as a sharp PNG (2026-11-29). Chrome rasterises CSS 3D transforms at 72 dpi when it
prints to PDF, which made the workbook covers blurry; the tilt and the drop shadow are now baked into img/cover_tilt.png.
python make_cover.py <full-res screenshot.png> <out.png>"""
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

src = Image.open(sys.argv[1]).convert("RGB")           # 3840 x 2160
w, h = src.size
PAD = 220                                                # room for the shadow
OW = int(w * 0.95)                                       # right edge recedes (rotateY -12deg about the left edge)
top_r, bot_r = int(h * 0.05), int(h * 0.02)              # right edge shorter, slight rotateX
quad = [(0, 0), (OW, top_r), (OW, h - bot_r), (0, h)]    # tl, tr, br, bl in the output

def coeffs(dst, srcpts):
    A, B = [], []
    for (x, y), (u, v) in zip(dst, srcpts):
        A += [[x, y, 1, 0, 0, 0, -u * x, -u * y], [0, 0, 0, x, y, 1, -v * x, -v * y]]; B += [u, v]
    return np.linalg.solve(np.array(A, float), np.array(B, float)).tolist()

# rounded corners on the flat screenshot first, then warp RGBA
mask = Image.new("L", (w, h), 0); ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, h - 1), 28, fill=255)
rgba = src.copy(); rgba.putalpha(mask)
warped = rgba.transform((OW, h), Image.PERSPECTIVE, coeffs(quad, [(0, 0), (w, 0), (w, h), (0, h)]), Image.BICUBIC)

out = Image.new("RGBA", (OW + 2 * PAD, h + 2 * PAD), (0, 0, 0, 0))
sh = Image.new("L", out.size, 0)
ImageDraw.Draw(sh).polygon([(x + PAD, y + PAD + 60) for x, y in quad], fill=150)
out.putalpha(sh.filter(ImageFilter.GaussianBlur(90)))
out = Image.composite(Image.new("RGBA", out.size, (0, 0, 0, 255)), Image.new("RGBA", out.size, (0, 0, 0, 0)), out.getchannel("A"))
out.alpha_composite(warped, (PAD, PAD))
out.save(sys.argv[2], optimize=True)
print(sys.argv[2], out.size)
