#!/usr/bin/env python3
"""Labeled side-by-side composite: SMOKE ON (left) vs SMOKE OFF (right)."""
import sys
from PIL import Image, ImageDraw

a = Image.open(sys.argv[1]).convert('RGB')
b = Image.open(sys.argv[2]).convert('RGB')
out = sys.argv[3]
W, H = a.size
comp = Image.new('RGB', (W * 2 + 12, H + 28), (20, 20, 24))
comp.paste(a, (0, 28))
comp.paste(b, (W + 12, 28))
d = ImageDraw.Draw(comp)
d.text((W // 2 - 60, 8), 'SMOKE ON', fill=(255, 220, 120))
d.text((W + 12 + W // 2 - 65, 8), 'SMOKE OFF', fill=(160, 160, 170))
comp.save(out)
print('saved', out, comp.size)