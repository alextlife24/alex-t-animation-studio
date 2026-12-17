"""Contact sheet of build/<ep>/stills (dev helper): python tools/sheet.py <ep> <out.png> [cols]"""
import sys, glob, os
from PIL import Image, ImageDraw
ep, out = sys.argv[1], sys.argv[2]
cols = int(sys.argv[3]) if len(sys.argv) > 3 else 7
fs = sorted(glob.glob(f"build/{ep}/stills/t*.png"))
w = 300
ims = []
for f in fs:
    im = Image.open(f).convert("RGB")
    im = im.resize((w, int(w * im.height / im.width)))
    ImageDraw.Draw(im).text((5, 5), os.path.basename(f)[1:-4], fill=(255, 255, 0))
    ims.append(im)
h = ims[0].height
S = Image.new("RGB", (cols * w, ((len(ims) + cols - 1) // cols) * h))
for i, im in enumerate(ims):
    S.paste(im, ((i % cols) * w, (i // cols) * h))
S.save(out)
