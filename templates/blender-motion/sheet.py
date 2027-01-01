"""Лист кадров: python sheet.py out/burst [каждый_N]"""
import glob, sys
from PIL import Image
f = sorted(glob.glob(sys.argv[1] + "/*.jpg"))[::int(sys.argv[2]) if len(sys.argv) > 2 else 1]
c = min(8, len(f)); o = Image.new("RGB", (250 * c, 444 * -(-len(f) // c)))
for i, p in enumerate(f): o.paste(Image.open(p).resize((250, 444)), (i % c * 250, i // c * 444))
o.save(sys.argv[1] + ".png")
