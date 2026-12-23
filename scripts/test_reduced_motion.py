#!/usr/bin/env python3
"""Test the day7 prefers-reduced-motion accessibility support.

Phase 1: default load (no emulation)      -> reducedMotion false, autoRotate ON, Spin lit
Phase 2a: LIVE OS flip (no reload)        -> matchMedia change listener: autoRotate OFF, Spin unlit
Phase 2b: emulate + reload                -> boot-time read: same result
Phase 3: shake() under RM (loop paused)   -> shakeEnergy exactly 0.45, zoomPulse 0, wobble 0
Phase 4: clear emulation + reload, shake  -> normal: zoomPulse 1.0, wobble kicked, autoRotate ON

Shake phases pause the render loop first, so the state values are sampled
before any frame can decay them (deterministic at any fps — R1 review fix).
try/finally guarantees the tab is closed even on failure (no leaked tab in
the shared :9333 browser — R1 review fix).

Also asserts: no page errors in any phase.
"""
import asyncio, sys, json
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

async def snap(c):
    return json.loads(await c.eval("""JSON.stringify({
      rm: window.__mirror.reducedMotion,
      autoRot: window.__mirror.controls.autoRotate,
      spinOn: document.getElementById('btn-spin').classList.contains('on'),
      zoom: window.__mirror.zoomPulse,
      wobX: window.__mirror.wobble.velX,
      shakeE: window.__mirror.glitter.shakeEnergy,
    })"""))

async def set_rm(c, on):
    feats = [{"name": "prefers-reduced-motion", "value": "reduce" if on else "no-preference"}]
    await c.send("Emulation.setEmulatedMedia", {"features": feats, "media": ""})

async def click(c, x, y):
    await c.send("Input.dispatchMouseEvent", {
        "type": "mousePressed", "x": x, "y": y, "clickCount": 1, "button": "left"})
    await c.send("Input.dispatchMouseEvent", {
        "type": "mouseReleased", "x": x, "y": y, "clickCount": 1, "button": "left"})

async def click_el(c, sel):
    rect = json.loads(await c.eval(
        f"JSON.stringify(document.getElementById('{sel}').getBoundingClientRect())"))
    await click(c, int(rect['x'] + rect['width'] / 2),
                int(rect['y'] + rect['height'] / 2))

async def main():
    c = await CDP.connect(9333)
    tid = None
    try:
        tid = await c.attach_page()
        await c.send("Page.bringToFront")

        # Phase 1: default (no reduce-motion)
        await set_rm(c, False)
        await c.nav(URL)
        print("boot:", await boot(c))
        await c.drain(1.5)
        s1 = await snap(c)
        print("phase1 default:       ", s1)

        # Phase 2a: LIVE flip (no reload) — exercises the matchMedia change listener
        await set_rm(c, True)
        await c.drain(1.0)
        s2a = await snap(c)
        print("phase2a live flip:    ", s2a)

        # Phase 2b: emulate reduce-motion, reload — exercises the boot-time read
        await c.nav(URL)
        print("boot:", await boot(c))
        await c.drain(1.5)
        s2 = await snap(c)
        print("phase2b rm reload:    ", s2)

        # Phase 2c: spinUserOverride absorption (R1 fix #3). Under RM: spin
        # click opts IN, second click nets back OFF with the override flag
        # set; the NEXT OS flip must be ABSORBED (stay OFF — an unabsorbed
        # flip would turn it ON). The flag is then consumed, so the flip
        # after that applies normally.
        await click_el(c, 'btn-spin')            # opt IN under RM
        await c.drain(0.3)
        s2c1 = await snap(c)
        await click_el(c, 'btn-spin')            # net OFF again, override=true
        await c.drain(0.3)
        await set_rm(c, False)                   # OS flip -> must be absorbed
        await c.drain(0.8)
        s2c2 = await snap(c)
        print("phase2c opt-in:       ", s2c1)
        print("phase2c absorbed flip:", s2c2)
        await set_rm(c, True)                    # restore RM on for phase 3
        await c.drain(0.5)

        # Phase 3: shake under reduce-motion — pause the loop so no frame
        # decays the state before we sample it
        await c.eval("window.__mirror.pauseLoop()")
        await c.eval("window.__mirror.shake()")
        s3 = await snap(c)
        print("phase3 rm shake:      ", s3)

        # Phase 4: clear emulation, reload, shake -> normal behavior
        await set_rm(c, False)
        await c.nav(URL)
        print("boot:", await boot(c))
        await c.drain(1.5)
        await c.eval("window.__mirror.pauseLoop()")
        await c.eval("window.__mirror.shake()")
        s4 = await snap(c)
        print("phase4 normal shake:  ", s4)

        errs = await c.eval("JSON.stringify(window.__errs || [])")
        ok = (not s1['rm'] and s1['autoRot'] and s1['spinOn']
              and s2a['rm'] and not s2a['autoRot'] and not s2a['spinOn']
              and s2['rm'] and not s2['autoRot'] and not s2['spinOn']
              and s2c1['rm'] and s2c1['autoRot'] and s2c1['spinOn']
              and not s2c2['autoRot'] and not s2c2['spinOn']
              and s3['shakeE'] == 0.45 and s3['zoom'] == 0 and s3['wobX'] == 0
              and s4['autoRot'] and s4['spinOn']
              and s4['zoom'] == 1.0 and s4['wobX'] != 0
              and json.loads(errs) == [])
        print("errors:", errs)
        print("RESULT:", "PASS" if ok else "FAIL")
    finally:
        if tid:
            try:
                await c.send("Target.closeTarget", {"targetId": tid}, sess=None)
            except Exception:
                pass
        await c.close()

asyncio.run(main())