#!/usr/bin/env python3
"""Build a labeled contact sheet of the gallery for one-pass vision triage."""
import os
from PIL import Image, ImageDraw

SH = os.path.join(os.path.dirname(__file__), '..', 'screenshots')
SH = os.path.abspath(SH)
SHOTS = [
    ('01-default-night-light.png', '01 default'),
    ('02-music-on.png', '02 music on'),
    ('03-day-mode.png', '03 day'),
    ('04-night-light-off.png', '04 light off'),
    ('05-swirl-burst.png', '05 swirl'),
    ('06-three-quarter.png', '06 3/4'),
    ('07-base-fronds.png', '07 base'),
    ('08-campfire-closeup.png', '08 fire'),
    ('09-toggles-closeup.png', '09 toggles'),
    ('10-teddy-hero.png', '10 teddy'),
    ('11-boy-hero.png', '11 boy'),
    ('12-help-panel.png', '12 help'),
    ('13-glints-closeup.png', '13 glints'),
    ('14-focus-ring.png', '14 focus'),
    ('15-bells-jingle.png', '15 bells'),
    ('16-frost-dome.png', '16 frost'),
]

def main():
    ims = []
    for f, lab in SHOTS:
        im = Image.open(os.path.join(SH, f)).convert('RGB')
        ims.append((im, lab))
    H = 300
    cols = 5
    tw = []
    for im, lab in ims:
        w = int(im.width * H / im.height)
        tw.append((im.resize((w, H)), lab))
    cw = max(im.width for im, _ in tw)
    pad = 8
    rows = (len(tw) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * (cw + pad) + pad, rows * (H + 26 + pad) + pad),
                      (20, 20, 24))
    d = ImageDraw.Draw(sheet)
    for i, (im, lab) in enumerate(tw):
        r, c = divmod(i, cols)
        x = pad + c * (cw + pad)
        y = pad + r * (H + 26 + pad)
        sheet.paste(im, (x, y))
        d.text((x + 2, y + H + 4), lab, fill=(240, 240, 240))
    out = '/tmp/gallery-sheet.png'
    sheet.save(out)
    print(out, sheet.size)

if __name__ == '__main__':
    main()