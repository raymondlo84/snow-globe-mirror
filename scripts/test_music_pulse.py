#!/usr/bin/env python3
"""Test the music-reactive garland pulse (day5) with REAL trusted clicks.
Phase 1: fresh load -> music OFF, musicPulse === 0
Phase 2: music toggle click -> ctx running, pulse rises and oscillates
         (sampled over ~2.5s: max > 0.05 and min < max — it dances)
Phase 3: music toggle click again -> stopped, pulse decays back to ~0
"""
import asyncio, sys, json
sys.path.insert(0, '/home/nvidia/.hermes/profiles/snowglobe/skills/headless-visual-verification/scripts')
from cdp_driver import CDP

URL = 'http://localhost:8473/'

async def state(c):
    return await c.eval("""JSON.stringify({
      ctx: window.__mirror.music.ctx ? window.__mirror.music.ctx.state : 'none',
      playing: window.__mirror.music.playing,
      onsets: window.__mirror.music.noteOnsets.length,
      pulse: window.__mirror.musicPulse,
      musicOn: window.__mirror.state.musicOn,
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

async def sample_pulse(c, seconds):
    """Sample musicPulse repeatedly; return (min, max, samples)."""
    vals = []
    n = max(1, int(seconds / 0.25))
    for _ in range(n):
        await c.drain(0.25)
        v = await c.eval("window.__mirror.musicPulse")
        vals.append(float(v) if v is not None else 0.0)
    return min(vals), max(vals), vals

async def main():
    c = await CDP.connect(9333)
    tid = await c.attach_page()
    await c.send("Page.bringToFront")
    await c.nav(URL + '?cam=0,5.0,12.6,0,4.2,0')
    print("boot:", await boot(c))
    await c.drain(2.0)
    s1 = await state(c)
    print("phase1 fresh load:  ", s1)

    await clickEl(c, 'music-sw')
    await c.drain(1.0)
    s2 = await state(c)
    print("phase2 music on:    ", s2)
    lo, hi, vals = await sample_pulse(c, 2.5)
    print(f"phase2 pulse samples: min={lo:.4f} max={hi:.4f} "
          f"oscillates={lo < hi} n={len(vals)}")

    await clickEl(c, 'music-sw')
    await c.drain(1.5)
    s3 = await state(c)
    lo3, hi3, _ = await sample_pulse(c, 1.0)
    print("phase3 music off:   ", s3)
    print(f"phase3 pulse decay:  max after stop={hi3:.4f}")

    ok = ('"musicOn":false' in s1 and '"pulse":0' in s1
          and '"playing":true' in s2 and lo < hi and hi > 0.05
          and '"playing":false' in s3 and hi3 < 0.02)
    print("RESULT:", "PASS" if ok else "FAIL")
    await c.send("Target.closeTarget", {"targetId": tid}, sess=None)
    await c.close()

asyncio.run(main())