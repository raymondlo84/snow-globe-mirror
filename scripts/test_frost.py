#!/usr/bin/env python3
"""Dome-frost sparkle behavior test (day24). Phases:
 1. light ON (default) + frostPeak pinned: frostLevel eases to 1, every frost
    sprite visible with opacity > 0 (peak hook removes twinkle-phase
    dependence); structural checks: every sprite is a child of the dome group
    (rides the shake wobble with the glass) and sits ON the glass sphere
    (world distance from the dome center within tolerance, y inside the
    4.10-7.40 visible band)
 2. LIGHT off: frostLevel eases to 0, frost invisible, opacity 0
 3. LIGHT back on: frostLevel recovers, frost visible again
 4. natural shimmer sanity (peak OFF): the sin^6 swell over a 0.30 floor —
    at least 2/8 samples show a swell (maxOp > 0.25), the floor keeps every
    sprite breathing (global min > 0.08, never a blink-off), and the swell
    actually varies (max - min > 0.10)
 5. ?nofrost=1 reload: frostLevel stays 0, frost hidden from the start
 6. zero console errors throughout.
NOTE: the level ease is frame-rate bound (dt clamped 0.05) — SwiftShader needs
long drains (~20-25 s), don't tighten (same lesson as test_smoke.py).
"""
import asyncio, sys, json
sys.path.insert(0, '/home/nvidia/.hermes/profiles/snowglobe/skills/headless-visual-verification/scripts')
from cdp_driver import CDP

URL = 'http://localhost:8473/'

PROBE = """(() => {
  const m = window.__mirror;
  let visible = 0, opaque = 0, maxOp = 0, minOp = 1e9;
  let onGlass = 0, inBand = 0, domeKids = 0;
  const domeParent = m.dome.parent;
  const dc = m.dome.position;           // dome center (0, domeCY, 0) in group space
  for (const f of m.frost) {
    const s = f.sprite;
    if (s.visible) visible++;
    const op = s.material.opacity;
    if (op > 0.001) { opaque++; if (op > maxOp) maxOp = op; if (op < minOp) minOp = op; }
    // world position via matrixWorld (THREE is not a global in ESM).
    // NOTE: dc is the dome's LOCAL position — world==local here because the
    // test never shakes the globe (domeGroup rotation stays 0 at rest). If a
    // future phase shakes before probing, switch to dome.getWorldPosition().
    const e = s.matrixWorld.elements;
    const dx = e[12] - 0, dy2 = e[13] - dc.y, dz = e[14] - 0;
    const dist = Math.sqrt(dx * dx + dy2 * dy2 + dz * dz);
    if (dist > 2.85 && dist < 3.10) onGlass++;
    if (e[13] > 4.05 && e[13] < 7.45) inBand++;
    if (s.parent === domeParent) domeKids++;
  }
  return JSON.stringify({
    frostLevel: +m.frostLevel.toFixed(3),
    lightOn: m.state.lightOn,
    n: m.frost.length,
    visible, opaque,
    maxOp: +maxOp.toFixed(3),
    minOp: minOp > 1e8 ? 0 : +minOp.toFixed(3),
    onGlass, inBand, domeKids,
    errs: (window.__errs || []).length,
  });
})()"""

async def probe(c):
    return json.loads(await c.eval(PROBE))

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
    try:
        return await run_phases(c, tid)
    finally:
        # Always close the tab + connection, even on a boot failure or a
        # mid-test exception (test_fir_snow day22 R1-N pattern: otherwise
        # every failed run leaks a tab on the shared :9333 target).
        try:
            await c.send("Target.closeTarget", {"targetId": tid}, sess=None)
        except Exception:
            pass
        try:
            await c.close()
        except Exception:
            pass

async def run_phases(c, tid):
    await c.send("Page.bringToFront")
    # ES-module cache trap: force a fresh main.js fetch so the test provably
    # runs the day24 code (same pattern as test_shadow_throttle.py).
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

    # Phase 1: light ON (default) + peak pinned — every frost lit, on the glass.
    # n == 26 is the DESKTOP count (FROST_N = IS_MOBILE ? 12 : 26); this test
    # never passes ?lite, so the desktop expectation is deterministic.
    await c.eval("window.__mirror.setFrostPeak(true); 'ok'")
    await c.drain(2.0)
    r1 = await probe(c)
    print("phase1 (light on, peak):", r1)
    ok1 = (r1['frostLevel'] > 0.9 and r1['n'] == 26
           and r1['visible'] == r1['n'] and r1['opaque'] == r1['n']
           and r1['maxOp'] > 0.3 and r1['errs'] == 0
           and r1['onGlass'] == r1['n'] and r1['inBand'] == r1['n']
           and r1['domeKids'] == r1['n'])

    # Phase 2: LIGHT off — frost fades out completely
    await c.eval("window.__mirror.setLightToggle(false); 'ok'")
    await c.drain(25.0)
    r2 = await probe(c)
    print("phase2 (light off):", r2)
    ok2 = (r2['frostLevel'] < 0.05 and r2['visible'] == 0 and r2['opaque'] == 0
           and r2['errs'] == 0)

    # Phase 3: LIGHT back on — frost recovers
    await c.eval("window.__mirror.setLightToggle(true); 'ok'")
    await c.drain(15.0)
    r3 = await probe(c)
    print("phase3 (light on again):", r3)
    ok3 = (r3['frostLevel'] > 0.9 and r3['visible'] == r3['n'] and r3['errs'] == 0)

    # Phase 4: natural shimmer — peak OFF, sample several times. The 0.30
    # floor means every sprite is ALWAYS lit while the light is on (frost
    # breathes, never blinks off): min stays > 0.08, and the sin^6 swell must
    # lift some sprite past 0.25 in at least 2/8 samples.
    await c.eval("window.__mirror.setFrostPeak(false); 'ok'")
    hits = 0
    gmin, gmax = 1e9, 0.0
    errs4 = 0
    for _ in range(8):
        await c.drain(1.5)
        r4 = await probe(c)
        if r4['maxOp'] > 0.25:
            hits += 1
        gmin = min(gmin, r4['minOp'])
        gmax = max(gmax, r4['maxOp'])
        errs4 = max(errs4, r4['errs'])
    print(f"phase4 (natural shimmer): {hits}/8 samples with a swell, "
          f"global min={gmin:.3f} max={gmax:.3f} errs={errs4}")
    ok4 = hits >= 2 and gmin > 0.08 and (gmax - gmin) > 0.10 and errs4 == 0

    # Phase 5: ?nofrost=1 — off from the start
    await c.nav(URL + '?cam=0,5.0,12.6,0,4.2,0&nofrost=1')
    if not await boot(c):
        print("FAIL: no boot (phase5)"); return 1
    await c.drain(6.0)
    r5 = await probe(c)
    print("phase5 (?nofrost=1):", r5)
    ok5 = (r5['frostLevel'] == 0 and r5['visible'] == 0
           and r5['opaque'] == 0 and r5['errs'] == 0)

    verdict = "PASS" if (ok1 and ok2 and ok3 and ok4 and ok5) else "FAIL"
    print("VERDICT:", verdict)
    return 0 if verdict == "PASS" else 1

if __name__ == '__main__':
    sys.exit(asyncio.run(main()))