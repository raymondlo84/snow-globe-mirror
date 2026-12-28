#!/usr/bin/env python3
"""Test the music-reactive jingle-bell sway (day19) with REAL trusted clicks.
Phase 1: fresh load -> music OFF, bellSway === 0, bells at rest rotation
Phase 2: music toggle click -> ctx running, bellSway rises; bells.rotation.z
         sampled over ~3s shows motion (max-min > 0.004 rad — it sways)
Phase 3: music toggle click again -> stopped, bellSway decays to 0 and the
         bells return to EXACT rest (rotation.z === 0, rotation.x === 0)
Phase 4: zero errors throughout
"""
import asyncio, sys, json
sys.path.insert(0, '/home/nvidia/.hermes/profiles/snowglobe/skills/headless-visual-verification/scripts')
from cdp_driver import CDP

URL = 'http://localhost:8473/'

async def state(c):
    return await c.eval("""JSON.stringify({
      ctx: window.__mirror.music.ctx ? window.__mirror.music.ctx.state : 'none',
      playing: window.__mirror.music.playing,
      musicOn: window.__mirror.state.musicOn,
      sway: window.__mirror.bellSway,
      rz: window.__mirror.bells.rotation.z,
      rx: window.__mirror.bells.rotation.x,
      errs: (window.__errs || []).length,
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

async def sample_sway(c, seconds):
    """Sample bellSway + rotation.z; return (sway_min, sway_max, rz_min, rz_max)."""
    s_lo, s_hi, r_lo, r_hi = 9, -9, 9, -9
    n = max(1, int(seconds / 0.25))
    for _ in range(n):
        await c.drain(0.25)
        v = await c.eval("JSON.stringify({s: window.__mirror.bellSway, r: window.__mirror.bells.rotation.z})")
        d = json.loads(v)
        s = float(d['s']) if d['s'] is not None else 0.0
        r = float(d['r']) if d['r'] is not None else 0.0
        s_lo, s_hi = min(s_lo, s), max(s_hi, s)
        r_lo, r_hi = min(r_lo, r), max(r_hi, r)
    return s_lo, s_hi, r_lo, r_hi

async def main():
    c = await CDP.connect(9333)
    tid = await c.attach_page()
    await c.send("Page.bringToFront")
    await c.nav(URL + '?cam=0,5.0,12.6,0,4.2,0')
    print("boot:", await boot(c))
    await c.drain(2.0)
    s1 = await state(c)
    print("phase1 fresh load: ", s1)

    await clickEl(c, 'music-sw')
    await c.drain(1.5)
    s2 = await state(c)
    print("phase2 music on:   ", s2)
    s_lo, s_hi, r_lo, r_hi = await sample_sway(c, 3.0)
    print(f"phase2 sway samples: sway min={s_lo:.4f} max={s_hi:.4f} | "
          f"rz min={r_lo:.5f} max={r_hi:.5f} swing={r_hi - r_lo:.5f}")

    await clickEl(c, 'music-sw')
    await c.drain(2.0)
    s3 = await state(c)
    print("phase3 music off:  ", s3)
    # settle is frame-rate bound (SwiftShader's slow clock): poll until the
    # sway has snapped to exact 0 instead of a fixed drain (day16 pattern —
    # a fixed drain sometimes lands mid-ease and reads as a false failure)
    settled = False
    for _ in range(40):
        await c.drain(0.5)
        v = await c.eval("window.__mirror.bellSway")
        if v is not None and float(v) == 0.0:
            settled = True
            break
    s4 = await state(c)
    print("phase3 settled:    ", s4, f"(converged={settled})")

    ok = (json.loads(s1).get('musicOn') is False
          and json.loads(s1).get('sway') == 0
          and json.loads(s1).get('rz') == 0 and json.loads(s1).get('rx') == 0
          and json.loads(s2).get('playing') is True
          and s_lo > 0.3 and s_hi > 0.5
          and (r_hi - r_lo) > 0.004
          and json.loads(s3).get('playing') is False
          and json.loads(s4).get('sway') == 0
          and json.loads(s4).get('rz') == 0 and json.loads(s4).get('rx') == 0
          and json.loads(s1).get('errs') == 0 and json.loads(s4).get('errs') == 0)
    print("RESULT:", "PASS" if ok else "FAIL")
    await c.send("Target.closeTarget", {"targetId": tid}, sess=None)
    await c.close()

asyncio.run(main())