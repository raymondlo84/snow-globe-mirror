#!/usr/bin/env python3
"""Pixel-probe the fir band of a home-view capture (day22 regression gate).

Usage: fir_band_probe.py <png>
Prints: size=WxH pale=N greenish=N mean_lum=X.XX

The band is the dome-interior region behind the figures at the pinned
780x493 calibration viewport (DAILY.md launch command); coordinates are
viewport-ratio based. Pale = snow-dusted fir albedo + snowfall reading in
the band; the day22 fidelity fix raised pale from ~5550 (firs invisible,
dark-green albedo under night ambient) to ~6600.

NOTE: run with /usr/bin/python3 -I — the interactive venv's PIL is broken
on this machine (known pitfall; see headless-visual-verification skill).
"""
import sys
from PIL import Image

path = sys.argv[1]
img = Image.open(path).convert('RGB')
W, H = img.size
x0, y0, x1, y1 = int(W*0.34), int(H*0.33), int(W*0.68), int(H*0.60)
band = img.crop((x0, y0, x1, y1))
px = list(band.getdata())
n = len(px)
lum = [0.2126*r + 0.7152*g + 0.0722*b for r, g, b in px]
greenish = sum(1 for r, g, b in px if g > r + 8 and g > b + 8)
pale = sum(1 for r, g, b in px if r > 120 and g > 120 and b > 120)
print(f"size={W}x{H} pale={pale} greenish={greenish} mean_lum={sum(lum)/n:.2f}")
