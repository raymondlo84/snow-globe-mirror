#!/usr/bin/env python3
"""Resize-coalescing test (day21, performance).

The old resize handler reallocated the drawing buffer + composer MSAA targets
+ bloom mip chain SYNCHRONOUSLY on every resize event — a window drag or a
mobile URL-bar burst fired dozens per second. Now an event only raises a flag
and the animate loop applies at most ONE resize per rendered frame.

Phases (all state read from the live page via __mirror hooks):
 1. fresh load -> booted, zero errors, baseline resizeApplies recorded
 2. synthetic burst: 50 resize events in one eval -> drain -> at most a
    handful of applies (coalesced; the old code would have done 50) and
    resizePending cleared
 3. REAL viewport change (Emulation.setDeviceMetricsOverride 640x520) ->
    drain -> canvas backing store == 640x520 * pixelRatio and camera.aspect
    == 640/520 (the coalesced apply reaches the exact end state)
 4. loop paused (simulated hidden) + resize -> drain -> pending STAYS true,
    applies frozen; unhide -> drain -> pending false, applies +1..2 (the
    pending resize applies on resume, no work lost), canvas still correct
 5. clear the override -> drain -> canvas back to the window size; zero
    errors throughout

R1-N3: the tab close is in a finally — a mid-test exception can never leak a
tab holding the hidden-state override onto the shared :9333 target.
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
    return json.loads(await c.eval(
        "JSON.stringify({"
        "applies: window.__mirror.resizeApplies,"
        "pending: window.__mirror.resizePending,"
        "cw: window.__mirror.renderer.domElement.width,"
        "ch: window.__mirror.renderer.domElement.height,"
        "pr: window.__mirror.renderer.getPixelRatio(),"
        "iw: window.innerWidth, ih: window.innerHeight,"
        "aspect: window.__mirror.camera.aspect,"
        "frames: window.__mirror.frameCount })"))

async def set_hidden(c, hidden):
    # R2-N2: this permanently redefines document.hidden/visibilityState on
    # the test's OWN page (configurable getters). Harmless here — the tab is
    # closed in main()'s finally — but if this helper is ever reused in a
    # script that keeps the tab, restore the native descriptors afterwards.
    await c.eval(f"""(() => {{
      Object.defineProperty(document, 'hidden',
        {{get: () => {str(hidden).lower()}, configurable: true}});
      Object.defineProperty(document, 'visibilityState',
        {{get: () => '{'hidden' if hidden else 'visible'}', configurable: true}});
      document.dispatchEvent(new Event('visibilitychange'));
      return true;
    }})()""")

async def main():
    c = await CDP.connect(9333)
    tid = await c.attach_page()
    await c.send("Page.bringToFront")
    fails = []
    def check(name, cond, got=''):
        print(("PASS " if cond else "FAIL ") + name + (f"  got={got}" if not cond else ""))
        if not cond:
            fails.append(name)

    try:
        await c.nav(URL)
        if not await boot(c):
            print("FAIL: no boot"); return 1
        await c.drain(1.5)

        # ---- Phase 1: fresh load --------------------------------------------
        s1 = await snap(c)
        print("phase1 fresh load:", s1)
        check("zero errors on load",
              json.loads(await c.eval("JSON.stringify(window.__errs || [])")) == [])
        base = s1['applies']

        # ---- Phase 2: 50-event synthetic burst -> coalesced ------------------
        await c.eval("(() => { for (let i = 0; i < 50; i++) "
                     "window.dispatchEvent(new Event('resize')); return 50; })()")
        await c.drain(2.0)
        s2 = await snap(c)
        print("phase2 burst:", s2)
        delta = s2['applies'] - base
        check("50 resize events coalesced (applies delta <= 3, was 50 pre-fix)",
              1 <= delta <= 3, f"delta={delta}")
        check("pending cleared after drain", s2['pending'] is False, str(s2['pending']))
        check("canvas still matches window (no-size-change burst)",
              s2['cw'] == s2['iw'] * s2['pr'] and s2['ch'] == s2['ih'] * s2['pr'],
              f"{s2['cw']}x{s2['ch']} vs {s2['iw']}x{s2['ih']}@{s2['pr']}")

        # ---- Phase 3: REAL viewport change reaches the exact end state -------
        await c.send("Emulation.setDeviceMetricsOverride",
                     {"width": 640, "height": 520, "deviceScaleFactor": 1, "mobile": False})
        await c.drain(2.5)
        s3 = await snap(c)
        print("phase3 metrics 640x520:", s3)
        check("canvas backing store == new viewport * pr",
              s3['cw'] == 640 * s3['pr'] and s3['ch'] == 520 * s3['pr'],
              f"{s3['cw']}x{s3['ch']} pr={s3['pr']}")
        check("camera.aspect == 640/520", abs(s3['aspect'] - 640 / 520) < 1e-6,
              str(s3['aspect']))
        check("innerWidth/innerHeight followed the override",
              s3['iw'] == 640 and s3['ih'] == 520, f"{s3['iw']}x{s3['ih']}")

        # ---- Phase 4: resize during a loop pause applies on resume -----------
        await set_hidden(c, True)
        await c.drain(1.0)
        paused = await snap(c)
        await c.eval("window.dispatchEvent(new Event('resize')); 'ok'")
        await c.drain(1.5)
        s4a = await snap(c)
        print("phase4a hidden+resize:", s4a)
        check("loop paused: applies frozen while hidden",
              s4a['applies'] == paused['applies'], f"{paused['applies']} -> {s4a['applies']}")
        check("resize pending survives the pause", s4a['pending'] is True,
              str(s4a['pending']))
        await set_hidden(c, False)
        await c.drain(2.0)
        s4b = await snap(c)
        print("phase4b resumed:", s4b)
        # R1-N3: >= +1 is the guarantee (the pending resize MUST apply on
        # resume); allow +2 in case a stray resize lands during the 2s drain
        # window — a strict ==+1 would flake on that, and the pause-survival
        # proof (4a) is the load-bearing assertion, not the exact count here.
        check("resume applies the pending resize (>=1 apply, no loss)",
              1 <= s4b['applies'] - s4a['applies'] <= 2,
              f"{s4a['applies']} -> {s4b['applies']}")
        check("pending cleared on resume", s4b['pending'] is False, str(s4b['pending']))
        check("canvas correct after resume-apply",
              s4b['cw'] == 640 * s4b['pr'] and s4b['ch'] == 520 * s4b['pr'],
              f"{s4b['cw']}x{s4b['ch']}")
        check("loop resumed (frames climb)", s4b['frames'] > s4a['frames'],
              f"{s4a['frames']} -> {s4b['frames']}")

        # ---- Phase 5: clear the override -> back to window size --------------
        await c.send("Emulation.clearDeviceMetricsOverride")
        await c.drain(2.5)
        s5 = await snap(c)
        print("phase5 cleared:", s5)
        check("canvas back to window size after clear",
              s5['cw'] == s5['iw'] * s5['pr'] and s5['ch'] == s5['ih'] * s5['pr'],
              f"{s5['cw']}x{s5['ch']} vs {s5['iw']}x{s5['ih']}@{s5['pr']}")
        check("zero errors at end",
              json.loads(await c.eval("JSON.stringify(window.__errs || [])")) == [])
    finally:
        # R1-N3: always close the tab — a mid-test exception must not leak a
        # target holding the hidden-state override on the shared :9333 Chrome.
        try:
            await c.send("Target.closeTarget", {"targetId": tid}, sess=None)
        except Exception:
            pass
        await c.close()

    print("RESULT:", "PASS" if not fails else f"FAIL ({len(fails)}): {fails}")
    return 0 if not fails else 1

sys.exit(asyncio.run(main()))