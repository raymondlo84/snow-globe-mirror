#!/usr/bin/env python3
"""Smoke-wisp behavior test (day10). Phases:
 1. light ON (default): smokeLevel eases to ~1, several wisps visible w/ opacity>0
 2. LIGHT off: smokeLevel eases to ~0, wisps invisible, opacity 0
 3. LIGHT back on: smokeLevel recovers, wisps visible again
 4. zero console errors throughout.
"""
import asyncio, sys, json
sys.path.insert(0, '/home/nvidia/.hermes/profiles/snowglobe/skills/headless-visual-verification/scripts')
from cdp_driver import CDP

URL = 'http://localhost:8473/'

async def probe(c):
    return await c.eval("""(() => {
      const m = window.__mirror;
      let visible = 0, opaque = 0, maxOp = 0;
      for (const w of m.smokeWisps) {
        if (w.sprite.visible) visible++;
        const op = w.sprite.material.opacity;
        if (op > 0.001) { opaque++; if (op > maxOp) maxOp = op; }
      }
      return JSON.stringify({
        smokeLevel: +m.smokeLevel.toFixed(3),
        lightOn: m.state.lightOn,
        visible, opaque, maxOp: +maxOp.toFixed(3),
        errs: (window.__errs || []).length,
      });
    })()""")

async def main():
    c = await CDP.connect(9333)
    tid = await c.attach_page()
    await c.send("Page.bringToFront")
    await c.nav(URL + '?cam=0,5.0,12.6,0,4.2,0')
    booted = False
    for _ in range(40):
        await c.drain(0.5)
        try:
            b = await c.eval("!!(window.__mirror && window.__mirror.booted)")
        except Exception:
            b = False
        if b:
            booted = True
            break
    print("booted:", booted)
    if not booted:
        print("FAIL: no boot"); return 1
    await c.drain(10.0)

    # Phase 1: light ON (default) — smoke alive
    r1 = json.loads(await probe(c))
    print("phase1 (light on):", r1)
    ok1 = r1['smokeLevel'] > 0.9 and r1['visible'] >= 5 and r1['opaque'] >= 3 and r1['errs'] == 0

    # Phase 2: LIGHT off — smoke fades out completely. NOTE: the ease is
    # frame-rate bound (dt clamped 0.05 → ~40 frames to <0.01); SwiftShader
    # runs 1-7 fps, so allow a long drain instead of asserting a tight window.
    await c.eval("window.__mirror.setLightToggle(false); 'ok'")
    await c.drain(25.0)
    r2 = json.loads(await probe(c))
    print("phase2 (light off):", r2)
    ok2 = r2['smokeLevel'] < 0.05 and r2['visible'] == 0 and r2['opaque'] == 0

    # Phase 3: LIGHT back on — smoke recovers
    await c.eval("window.__mirror.setLightToggle(true); 'ok'")
    await c.drain(15.0)
    r3 = json.loads(await probe(c))
    print("phase3 (light on again):", r3)
    ok3 = r3['smokeLevel'] > 0.9 and r3['visible'] >= 5 and r3['errs'] == 0

    verdict = "PASS" if (ok1 and ok2 and ok3) else "FAIL"
    print("VERDICT:", verdict)
    return 0 if verdict == "PASS" else 1

if __name__ == '__main__':
    sys.exit(asyncio.run(main()))