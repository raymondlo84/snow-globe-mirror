#!/usr/bin/env python3
"""Top-band warm-white metric for gallery shot 07 (and any edge-clipped-light
framing check). Counts warm near-white pixels (r>235, g>170, b<175 — the
bloomed fire-core signature; white UI text is excluded by b<175) in the top-40
rows and the top-4 border rows of each image given on the command line.

Gate (DAILY.md gallery QA note): for the reframed shot-07 rig the MEAN over >=6
captures of the top-40 count must stay <= 300 (measured 154 +/- 60, max 210);
the defect the reframe fixed measured 704-805 in the top-40 rows (committed
frame 704, border row 224). Single captures carry
flicker-phase variance (fire flicker + bloom), so always gate on the mean of a
series, never one frame — same class as the day24 fir-band lesson.

Usage: python3 scripts/gallery_topband.py img1.png [img2.png ...]
"""
import sys
from PIL import Image

THRESH = 300  # mean-of-series gate for the reframed shot-07 rig


def counts(path):
    im = Image.open(path).convert('RGB')

    def warm_rows(height):
        buf = im.crop((0, 0, im.width, height)).tobytes()   # RGB triples
        n = 0
        for i in range(0, len(buf), 3):
            r, g, b = buf[i], buf[i + 1], buf[i + 2]
            if r > 235 and g > 170 and b < 175:
                n += 1
        return n

    return warm_rows(40), warm_rows(4)


def main():
    if len(sys.argv) < 2:
        print(__doc__.strip().splitlines()[-1])
        return 2
    rows = [counts(p) for p in sys.argv[1:]]
    for p, (t40, t4) in zip(sys.argv[1:], rows):
        print(f'{p}: top40={t40} top4={t4}')
    if len(rows) > 1:
        vals = [t40 for t40, _ in rows]
        mean = sum(vals) / len(vals)
        print(f'mean-of-{len(vals)} top40 = {mean:.0f} (max {max(vals)}) '
              f'-> gate <= {THRESH}: {"PASS" if mean <= THRESH else "FAIL"}')


if __name__ == '__main__':
    sys.exit(main())