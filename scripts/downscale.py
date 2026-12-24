#!/usr/bin/env python3
"""Downscale an image by a factor (default 2) for vision-token limits."""
import sys
from PIL import Image

src, dst = sys.argv[1], sys.argv[2]
f = int(sys.argv[3]) if len(sys.argv) > 3 else 2
im = Image.open(src)
im = im.resize((im.width // f, im.height // f), Image.LANCZOS)
im.save(dst)
print(dst, im.size)