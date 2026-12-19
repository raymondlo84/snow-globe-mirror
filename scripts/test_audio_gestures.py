#!/usr/bin/env python3
"""Test the split-switch audio flow with REAL trusted clicks.
Phase 1: fresh load -> music OFF by default, no AudioContext, light ON
Phase 2: globe click -> swirl only, music stays OFF
Phase 3: music toggle click -> running + playing (gesture creates ctx)
Phase 4: music toggle click again -> toggled OFF
"""
import asyncio, sys, json
sys.path.insert(0, '/home/nvidia/.hermes/profiles/snowglobe/skills/headless-visual-verification/scripts')
from cdp_driver import CDP

URL = 'http://localhost:8473/'

async def state(c):
    return await c.eval("""JSON.stringify({
      ctx: window.__mirror.music.ctx ? window.__mirror.music.ctx.state : 'none',
      playing: window.__mirror.music.playing,
      oscs: window.__mirror.music.oscillators.length,
      lightOn: window.__mirror.state.lightOn,
      musicOn: window.__mirror.state.musicOn,
      hint: (document.getElementById('hint')||{}).textContent,
    })""")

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

async def click(c, x, y):
    await c.send("Input.dispatchMouseEvent", {
        "type": "mousePressed", "x": x, "y": y, "clickCount": 1, "button": "left"})
    await c.send("Input.dispatchMouseEvent", {
        "type": "mouseReleased", "x": x, "y": y, "clickCount": 1, "button": "left"})

async def clickEl(c, sel):
    rect = json.loads(await c.eval(
        f"JSON.stringify(document.getElementById('{sel}').getBoundingClientRect())"))
    await click(c, int(rect['x'] + rect['width'] / 2),
                int(rect['y'] + rect['height'] / 2))

async def main():
    c = await CDP.connect(9333)
    await c.attach_page()
    await c.send("Page.bringToFront")
    await c.nav(URL + '?cam=0,5.0,12.6,0,4.2,0')
    print("boot:", await boot(c))
    await c.drain(2.0)
    print("phase1 fresh load:   ", await state(c))

    vp = json.loads(await c.eval("JSON.stringify({w: innerWidth, h: innerHeight})"))
    await click(c, vp['w'] // 2, vp['h'] // 2)
    shake = await c.eval("window.__mirror.glitter.shakeEnergy")
    await c.drain(1.0)
    print("phase2 globe click:  ", await state(c), "| shakeEnergy:", shake)

    await clickEl(c, 'music-sw')
    await c.drain(1.5)
    print("phase3 music toggle: ", await state(c))

    await clickEl(c, 'music-sw')
    await c.drain(1.0)
    print("phase4 toggle again: ", await state(c))

asyncio.run(main())