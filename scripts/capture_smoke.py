#!/usr/bin/env python3
"""Dedicated smoke close-up: camera aimed at the column above the campfire."""
import asyncio, sys
sys.path.insert(0, '/home/nvidia/.hermes/profiles/snowglobe/skills/headless-visual-verification/scripts')
from cdp_driver import CDP

URL = 'http://localhost:8473/'
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/smoke-closeup.png'
CAM = sys.argv[2] if len(sys.argv) > 2 else '0.18,4.9,6.4,0.18,4.6,1.49'
EXTRA = sys.argv[3] if len(sys.argv) > 3 else ''   # e.g. '&nosmoke=1'

async def main():
    c = await CDP.connect(9333)
    await c.attach_page()
    await c.send("Page.bringToFront")
    await c.nav(URL + f'?cam={CAM}&bloom=full{EXTRA}')
    for _ in range(40):
        await c.drain(0.5)
        try:
            b = await c.eval("!!(window.__mirror && window.__mirror.booted)")
        except Exception:
            b = False
        if b:
            break
    await c.drain(6.0)   # let wisps reach mid-life so the column is populated
    # un-clamp OrbitControls minDistance (skill trap: the clamp silently
    # repositions a close QA camera on the next controls.update())
    await c.eval(f"""(() => {{
      const m = window.__mirror;
      m.controls.minDistance = 0; m.controls.enableDamping = false;
      const v = '{CAM}'.split(',').map(s => s.split('&')[0]).map(Number)
        .filter(Number.isFinite);
      if (v.length >= 3) m.camera.position.set(v[0], v[1], v[2]);
      if (v.length >= 6) m.controls.target.set(v[3], v[4], v[5]);
      m.controls.update();
      return 'ok';
    }})()""")
    await c.drain(1.5)
    await c.screenshot(OUT)
    print("saved", OUT)

asyncio.run(main())