#!/usr/bin/env python3
"""Firelight-glint behavior test (day15). Phases:
 1. light ON (default) + glintPeak pinned: glintLevel eases to 1, every glint
    visible with opacity > 0 (peak hook removes twinkle-phase dependence)
 2. LIGHT off: glintLevel eases to 0, glints invisible, opacity 0
 3. LIGHT back on: glintLevel recovers, glints visible again
 4. natural twinkle sanity (peak OFF): over a few samples at least one glint
    flashes (opacity > 0.05) — proves the sin^10 cycle actually fires
 5. ?noglint=1 reload: glintLevel stays 0, glints hidden from the start
 6. zero console errors throughout.
NOTE: the level ease is frame-rate bound (dt clamped 0.05) — SwiftShader needs
long drains (~20-25 s), don't tighten (same lesson as test_smoke.py).
"""
import asyncio, sys, json
sys.path.insert(0, '/home/nvidia/.hermes/profiles/snowglobe/skills/headless-visual-verification/scripts')
from cdp_driver import CDP

URL = 'http://localhost:8473/'

async def probe(c):
    return await c.eval("""(() => {
      const m = window.__mirror;
      let visible = 0, opaque = 0, maxOp = 0;
      for (const g of m.glints) {
        if (g.sprite.visible) visible++;
        const op = g.sprite.material.opacity;
        if (op > 0.001) { opaque++; if (op > maxOp) maxOp = op; }
      }
      return JSON.stringify({
        glintLevel: +m.glintLevel.toFixed(3),
        lightOn: m.state.lightOn,
        n: m.glints.length,
        visible, opaque, maxOp: +maxOp.toFixed(3),
        errs: (window.__errs || []).length,
      });
    })()""")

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
    c = await CDP.connect(9333)
    tid = await c.attach_page()
    await c.send("Page.bringToFront")
    # ES-module cache trap: force a fresh main.js fetch so the test provably
    # runs the day15 code (same pattern as test_shadow_throttle.py).
    await c.send("Network.enable")
    await c.send("Network.setCacheDisabled", {"cacheDisabled": True})
    await c.nav(URL + '?cam=0,5.0,12.6,0,4.2,0')
    if not await boot(c):
        print("FAIL: no boot"); return 1
    # settle GLB swaps so the draw-call/state baseline is stable
    for _ in range(16):
        gs = await c.eval("JSON.stringify({g: window.__mirror.glbStatus, b: window.__mirror.bearLoaded})")
        g = gs if isinstance(gs, dict) else json.loads(gs)
        if g.get('b') is True and g.get('g') and all(g['g'].values()):
            break
        await c.drain(0.5)
    await c.drain(20.0)

    # Phase 1: light ON (default) + peak pinned — every glint lit
    await c.eval("window.__mirror.setGlintPeak(true); 'ok'")
    await c.drain(2.0)
    r1 = json.loads(await probe(c))
    print("phase1 (light on, peak):", r1)
    ok1 = (r1['glintLevel'] > 0.9 and r1['visible'] == r1['n']
           and r1['opaque'] == r1['n'] and r1['maxOp'] > 0.4
           and r1['errs'] == 0)

    # Phase 2: LIGHT off — glints fade out completely
    await c.eval("window.__mirror.setLightToggle(false); 'ok'")
    await c.drain(25.0)
    r2 = json.loads(await probe(c))
    print("phase2 (light off):", r2)
    ok2 = (r2['glintLevel'] < 0.05 and r2['visible'] == 0 and r2['opaque'] == 0)

    # Phase 3: LIGHT back on — glints recover
    await c.eval("window.__mirror.setLightToggle(true); 'ok'")
    await c.drain(15.0)
    r3 = json.loads(await probe(c))
    print("phase3 (light on again):", r3)
    ok3 = (r3['glintLevel'] > 0.9 and r3['visible'] == r3['n'] and r3['errs'] == 0)

    # Phase 4: natural twinkle — peak OFF, sample several times; the sin^10
    # cycle must fire somewhere (desynced phases make a miss very unlikely)
    await c.eval("window.__mirror.setGlintPeak(false); 'ok'")
    hits = 0
    for _ in range(8):
        await c.drain(1.5)
        r4 = json.loads(await probe(c))
        if r4['maxOp'] > 0.05:
            hits += 1
    print(f"phase4 (natural twinkle): {hits}/8 samples with a flash")
    ok4 = hits >= 2

    # Phase 5: ?noglint=1 — off from the start
    await c.nav(URL + '?cam=0,5.0,12.6,0,4.2,0&noglint=1')
    if not await boot(c):
        print("FAIL: no boot (phase5)"); return 1
    await c.drain(6.0)
    r5 = json.loads(await probe(c))
    print("phase5 (?noglint=1):", r5)
    ok5 = (r5['glintLevel'] == 0 and r5['visible'] == 0
           and r5['opaque'] == 0 and r5['errs'] == 0)

    verdict = "PASS" if (ok1 and ok2 and ok3 and ok4 and ok5) else "FAIL"
    print("VERDICT:", verdict)
    await c.send("Target.closeTarget", {"targetId": tid}, sess=None)
    await c.close()
    return 0 if verdict == "PASS" else 1

if __name__ == '__main__':
    sys.exit(asyncio.run(main()))