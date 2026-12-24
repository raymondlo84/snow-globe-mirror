#!/usr/bin/env python3
"""Crop the region above the campfire from a capture and upscale 3x."""
import sys
from PIL import Image

src, dst = sys.argv[1], sys.argv[2]
# box in fractions of the image (x0,y0,x1,y1) — fire column region
x0, y0, x1, y1 = [float(v) for v in sys.argv[3:7]]
im = Image.open(src).convert('RGB')
W, H = im.size
box = (int(x0*W), int(y0*H), int(x1*W), int(y1*H))
crop = im.crop(box)
crop = crop.resize((crop.width*3, crop.height*3), Image.LANCZOS)
crop.save(dst)
print(f"{src} {W}x{H} -> crop {box} -> {dst} {crop.width}x{crop.height}")