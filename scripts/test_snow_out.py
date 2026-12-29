#!/usr/bin/env python3
"""Outdoor-snowfall behavior test (day12). Phases:
 1. night (default): snowNight eases to ~1, points visible, uTime advances
 2. draw-call proof: removing the Points object drops render.calls by 1
 3. day mode: snowNight eases to ~0, points hidden (pass skipped)
 4. night again: snowNight recovers, points visible
 5. ?nosnowout=1 reload: points hidden from the start, zero errors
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

async def probe(c):
    r = await c.eval("""(() => {
      const m = window.__mirror;
      const s = m.outdoorSnow;
      return JSON.stringify({
        snowNight: +m.snowNight.toFixed(3),
        visible: s.points.visible,
        off: s.off,
        count: s.count,
        uTime: +s.mat.uniforms.uTime.value.toFixed(2),
        uNight: +s.mat.uniforms.uNight.value.toFixed(3),
        calls: m.renderer.info.render.calls,
        errs: (window.__errs || []).length,
      });
    })()""")
    return r if isinstance(r, dict) else json.loads(r)

async def main():
    c = await CDP.connect(9333)
    tid = await c.attach_page()
    await c.send("Page.bringToFront")
    await c.nav(URL + '?cam=0,5.0,12.6,0,4.2,0')
    if not await boot(c):
        print("FAIL: no boot"); return 1
    await c.drain(8.0)

    # Phase 1: night default — snow alive, uniforms advancing
    r1 = await probe(c)
    print("phase1 (night):", r1)
    ok1 = (r1['snowNight'] > 0.9 and r1['visible'] and not r1['off']
           and r1['count'] > 100 and r1['uTime'] > 0 and r1['errs'] == 0)

    # Phase 2: draw-call proof — the Points object reaches the GPU.
    # renderer.info.autoReset=false + manual reset in animate(): read calls
    # with the object present, remove it, wait a frame, read again.
    # (No promise-returning eval — the bridge does not resolve them; the
    # counter-variable + drain pattern is the proven one.)
    # R1-B: gate on the async GLB swaps settling first — a swap landing inside
    # the measurement window would shift the call count. gift/snowman track via
    # glbStatus; the teddy loads through a raw GLTFLoader tracked ONLY as
    # __mirror.bearLoaded (R2-MAJOR: it swaps ~20 hand-built bear meshes for the
    # GLB model — a much bigger call-count shift than the other two).
    for _ in range(16):
        gs = await c.eval("JSON.stringify({g: window.__mirror.glbStatus, b: window.__mirror.bearLoaded})")
        g = gs if isinstance(gs, dict) else json.loads(gs)
        if g.get('b') is True and g.get('g') and all(g['g'].values()):
            break
        await c.drain(0.5)
    t0 = r1['uTime']
    await c.drain(2.0)
    r1b = await probe(c)
    ok_time = r1b['uTime'] > t0          # uTime advances => snow animates
    # R21 (day21 harness fix): the A/B measurement is FROZEN. Live-frame
    # measurement drifts ±1-3 calls because falling snowflake sprites and
    # rising dust motes cross frustum boundaries mid-window (observed:
    # calls 352->351, tris -2 = one sprite culled, with IDENTICAL visible
    # object counts — pure culling, not a state change; this is what made
    # the delta-1 assertion flake under load). Freeze the loop (the proven
    # frozen_ab_smoke.py pattern), then manual reset+render gives the exact
    # per-frame count with the sim pinned: no sprite can move between the
    # two reads, so the delta is exactly the Points object's 1 call.
    await c.eval("window.__mirror.pauseLoop(); 'ok'")
    await c.drain(0.5)
    # R1-N2: the frozen render needs the composer (full-quality path); fail
    # loud with a clear message instead of a mid-test TypeError if a future
    # URL/param change ever lands this test on the no-composer path.
    has_comp = await c.eval("!!window.__mirror.composer")
    if not has_comp:
        print("FAIL: no composer — frozen phase-2 measurement needs the full path (no ?lite)")
        await c.eval("window.__mirror.resumeLoop(); 'ok'")
        await c.send("Target.closeTarget", {"targetId": tid}, sess=None)
        await c.close()
        return 1
    await c.eval("window.__mirror.renderer.info.reset();"
                 "window.__mirror.composer.render(); 'ok'")
    await c.drain(0.3)
    before = (await probe(c))['calls']
    await c.eval("window.__mirror.scene.remove(window.__mirror.outdoorSnow.points); 'ok'")
    await c.eval("window.__mirror.renderer.info.reset();"
                 "window.__mirror.composer.render(); 'ok'")
    await c.drain(0.3)
    after = (await probe(c))['calls']
    await c.eval("window.__mirror.scene.add(window.__mirror.outdoorSnow.points); 'ok'")
    await c.eval("window.__mirror.resumeLoop(); 'ok'")
    print("phase2 (draw-call delta, frozen):", {"before": before, "after": after},
          "uTime advancing:", ok_time)
    ok2 = before - after == 1 and ok_time

    # Phase 3: day mode — snow fades out and the pass is skipped.
    # Bounded poll instead of a fixed drain: under SwiftShader the sim clock
    # crawls (~0.05s sim per frame), so a fixed 12s drain can land just ABOVE
    # the 0.003 visibility threshold — day15 AND day16 both stalled at 0.005
    # under load (a harness calibration issue, proven identical on day15's
    # code, not a scene regression). Poll until the easing converges past the
    # threshold; the assertion is unchanged, so a genuine "never hides in day
    # mode" bug still fails here.
    await c.eval("window.__mirror.setNight(false); 'ok'")
    r3 = None
    for _ in range(50):
        await c.drain(1.0)
        r3 = await probe(c)
        if r3['snowNight'] < 0.003:
            break
    print("phase3 (day):", r3)
    ok3 = r3['snowNight'] < 0.05 and not r3['visible']

    # Phase 4: night again — recovers (bounded poll, same reason as phase 3)
    await c.eval("window.__mirror.setNight(true); 'ok'")
    r4 = None
    for _ in range(50):
        await c.drain(1.0)
        r4 = await probe(c)
        if r4['snowNight'] > 0.9:
            break
    print("phase4 (night again):", r4)
    ok4 = r4['snowNight'] > 0.9 and r4['visible'] and r4['errs'] == 0

    # Phase 5: ?nosnowout=1 — off from the start
    await c.nav(URL + '?cam=0,5.0,12.6,0,4.2,0&nosnowout=1')
    if not await boot(c):
        print("FAIL: no boot (phase5)"); return 1
    await c.drain(4.0)
    r5 = await probe(c)
    print("phase5 (?nosnowout=1):", r5)
    # R1-B: uTime frozen at 0 proves the animate() update block never runs
    ok5 = (r5['off'] and not r5['visible'] and r5['uTime'] == 0
           and r5['errs'] == 0)

    verdict = "PASS" if (ok1 and ok2 and ok3 and ok4 and ok5) else "FAIL"
    print("VERDICT:", verdict)
    await c.send("Target.closeTarget", {"targetId": tid}, sess=None)
    await c.close()
    return 0 if verdict == "PASS" else 1

if __name__ == '__main__':
    sys.exit(asyncio.run(main()))