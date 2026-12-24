#!/usr/bin/env python3
"""Capture a close-up of the boy figure (right child) for pose-fidelity checks.
Usage: python3 capture_boy.py <outfile> [camx,camy,camz,tx,ty,tz]
Lowers controls.minDistance so OrbitControls doesn't clamp the close-up.
"""
import asyncio, sys
sys.path.insert(0, '/home/nvidia/.hermes/profiles/snowglobe/skills/headless-visual-verification/scripts')
from cdp_driver import CDP

URL = 'http://localhost:8473/'

async def boot(c):
    for _ in range(40):
        await c.drain(0.5)
        try:
            b = await c.eval("!!(window.__mirror && window.__mirror.booted)")
        except Exception:
            b = False
        if b:
            return True
    return False

async def main():
    out = sys.argv[1]
    # default: front-of-boy close-up (boy faces the snowman/center)
    cam = sys.argv[2] if len(sys.argv) > 2 else '-0.6,4.7,2.7,1.32,4.1,0.64'
    px, py, pz, tx, ty, tz = [float(v) for v in cam.split(',')]
    c = await CDP.connect(9333)
    await c.attach_page()
    await c.send("Page.bringToFront")
    await c.nav(URL + '?bloom=full')
    assert await boot(c), 'boot failed'
    # un-clamp the orbit distance, then place the camera
    await c.eval("window.__mirror.controls.minDistance = 0.1;"
                 "window.__mirror.controls.enableDamping = false; 'ok'")
    await c.eval(f"window.__mirror.camera.position.set({px},{py},{pz});"
                 f"window.__mirror.controls.target.set({tx},{ty},{tz});"
                 f"window.__mirror.controls.autoRotate = false;"
                 f"window.__mirror.controls.update(); 'ok'")
    await c.drain(2.5)
    await c.screenshot(out)
    print('saved', out)

asyncio.run(main())