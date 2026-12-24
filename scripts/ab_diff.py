#!/usr/bin/env python3
"""A/B pixel diff: how much does the smoke change the frame, and where?"""
import sys
import numpy as np
from PIL import Image

a = np.asarray(Image.open(sys.argv[1]).convert('RGB'), dtype=np.int16)
b = np.asarray(Image.open(sys.argv[2]).convert('RGB'), dtype=np.int16)
d = np.abs(a - b).max(axis=2)
print(f"size {a.shape[1]}x{a.shape[0]}  changed px(>8/255): {(d>8).sum()}  max diff: {d.max()}")
ys, xs = np.where(d > 8)
if len(ys):
    print(f"diff bbox: x {xs.min()}-{xs.max()}  y {ys.min()}-{ys.max()}")
    # row histogram in 10 bands
    H = a.shape[0]
    for i in range(10):
        m = (ys >= i*H/10) & (ys < (i+1)*H/10)
        if m.sum():
            print(f"  band y {int(i*H/10)}-{int((i+1)*H/10)}: {m.sum()} px")
else:
    print("NO DIFFERENCE")