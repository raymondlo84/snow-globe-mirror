#!/usr/bin/env python3
"""Test the music-reactive glint kick (day30) with REAL trusted clicks.

The day15 firelight glints on the base decor were the one decoration family
that ignored the music box; day30 adds a note-kicked opacity floor-lift (0.20)
+ scale swell (x1.22), both riding musicPulse — the same audio clock as the
garland pulse (day5), bell sway (day19) and swirl (day26).

Gates (glintPeak pinned so flash===1 and the kick formula is exact):
  Phase 1: fresh load -> music OFF, glintKick === 0 EXACT, every glint's
           opacity/scale match the KICK-FREE formula bit-for-bit
           (rest state is day29-identical), zero errors.
  Phase 2: trusted music-toggle click -> ctx running; poll glintKick > 0.05
           (the box must actually sound); then in ONE eval (frame-consistent:
           the kick is latched by updateGlints next to the material writes)
           every glint's opacity/scale match the KICK formula
           min(1, base*level + 0.20*kick*level) / size*comp*1.22*(1+0.22*kick)
           to <1e-9, maxOp <= 0.9001 (sub-bloom budget: 0.70 base + 0.20
           floor < 1.15 HDR / 1.25 SDR thresholds), scale ratio <= 1.2201.
  Phase 3: ctx.suspend() (controlled simulation, same class as
           test_music_clock) -> glintKick decays to 0 EXACT + kick-free
           formula holds; ctx.resume() -> kick rises again + kick formula
           holds. Proves the no-sound-no-dance audio-clock gate on the NEW
           code path (and inherits the day28 interrupted-state fix, which
           test_music_interrupt covers).
  Phase 3b: LIGHT off while the kick is live -> every glint opacity === 0
           (the kick term multiplies by glintLevel — it can never leak
           through the LIGHT gate); LIGHT back on -> recovers.
  Phase 4: trusted music-toggle click again -> glintKick decays to 0 EXACT,
           kick-free formula holds bit-for-bit, zero errors.
  Phase 5: ?lite=1 boots clean (8 glints, kick 0, zero errors).
"""
import asyncio, sys, json
sys.path.insert(0, '/home/nvidia/.hermes/profiles/snowglobe/skills/headless-visual-verification/scripts')
from cdp_driver import CDP

URL = 'http://localhost:8473/'

# One eval: reads glintKick + glintLevel + every glint's material state and
# recomputes the expected opacity/scale from the SAME latched kick (the page
# latches glintKickUsed inside updateGlints next to the material writes, so
# the read is frame-consistent — no rAF frame can land mid-eval). Mirrors the
# code's vis branch exactly: when glintLevel <= 0.01 the page force-sets
# opacity=0 and leaves scale FROZEN (pre-existing day15 early-return), so the
# probe only asserts opacity===0 there and skips the scale formula — checking
# a frozen scale against a live kick would report a misleading deviation.
FORMULA_PROBE = """(() => {
  const m = window.__mirror;
  const kick = m.glintKick, level = m.glintLevel;
  const vis = level > 0.01;
  let maxDevOp = 0, maxDevSc = 0, maxOp = 0, maxRatio = 0;
  for (const g of m.glints) {
    const op = g.sprite.material.opacity;
    if (op > maxOp) maxOp = op;
    if (!vis) { maxDevOp = Math.max(maxDevOp, Math.abs(op - 0)); continue; }
    const flash = 1;  // glintPeak pinned for the whole test
    const expOp = Math.min(1, g.base * flash * level + 0.20 * kick * level);
    const expSc = g.size * g.comp * (0.72 + 0.5 * flash) * (1 + 0.22 * kick);
    const sc = g.sprite.scale.x;
    maxDevOp = Math.max(maxDevOp, Math.abs(op - expOp));
    maxDevSc = Math.max(maxDevSc, Math.abs(sc - expSc));
    const ratio = sc / (g.size * g.comp * 1.22);
    if (ratio > maxRatio) maxRatio = ratio;
  }
  return JSON.stringify({
    kick, level, n: m.glints.length, vis,
    maxDevOp, maxDevSc, maxOp, maxRatio,
    lightOn: m.state.lightOn, musicOn: m.state.musicOn,
    ctx: m.music.ctx ? m.music.ctx.state : 'none',
    errs: (window.__errs || []).length,
  });
})()"""

async def probe(c):
    return json.loads(await c.eval(FORMULA_PROBE))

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

async def assert_day(c):
    """R1-N2: explicit provenance — the test must provably run the day30 code
    (on an older day `glintKick` is undefined → NaN → phases fail opaquely).
    The expected version is derived from the `latest` symlink per the DAILY.md
    convention, so a future day bump can't false-fail this test. A missing
    symlink fails loudly (basename ≠ served version) — the safe direction."""
    import os
    real = os.path.realpath('/home/nvidia/Desktop/snow-globe-mirror/latest')
    expect = os.path.basename(real)
    v = await c.eval("window.__mirror.version")
    print(f"version gate: served {v!r}, latest -> {expect}")
    return v == expect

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

async def poll(c, expr, limit=40, step=0.5):
    """Poll a JS expression until truthy (day16 pattern — SwiftShader's slow
    clock makes fixed drains unreliable for eased/snapped states)."""
    for _ in range(limit):
        await c.drain(step)
        try:
            if await c.eval(expr):
                return True
        except Exception:
            pass
    return False

async def main():
    c = await CDP.connect(9333)
    tid = await c.attach_page()
    try:
        await c.send("Page.bringToFront")
        # ES-module cache trap: force a fresh main.js fetch so the test
        # provably runs the day30 code (same pattern as test_glints.py).
        await c.send("Network.enable")
        await c.send("Network.setCacheDisabled", {"cacheDisabled": True})
        await c.nav(URL + '?cam=0,5.0,12.6,0,4.2,0')
        if not await boot(c):
            print("FAIL: no boot"); return 1
        if not await assert_day(c):
            print("FAIL: version gate — served code is not the latest day"); return 1
        # settle GLB swaps + the glintLevel ease (long drain — the ease is
        # frame-rate bound; same lesson as test_glints.py/test_smoke.py)
        for _ in range(16):
            gs = await c.eval("JSON.stringify({g: window.__mirror.glbStatus})")
            g = json.loads(gs)
            if g.get('g') and all(g['g'].values()):
                break
            await c.drain(0.5)
        await c.drain(20.0)
        await c.eval("window.__mirror.setGlintPeak(true); 'ok'")
        await c.drain(1.0)

        # Phase 1: fresh load, music off — kick EXACTLY 0, kick-free formula,
        # and maxOp capped at the rest ceiling 0.70 (no floor leak at rest)
        r1 = await probe(c)
        print("phase1 fresh load: ", r1)
        ok1 = (r1['musicOn'] is False and r1['kick'] == 0
               and r1['maxDevOp'] < 1e-9 and r1['maxDevSc'] < 1e-9
               and r1['maxOp'] <= 0.7001
               and r1['errs'] == 0)

        # Phase 2: trusted music click — the box sounds, the kick formula holds.
        # WIRING PROOF is the per-glint formula match, not an absolute floor:
        # the poll drives kick > 0.05, and at probe moment maxDevOp < 1e-9 can
        # only hold if the 0.20*kick*level term is really in the opacity write
        # (an unwired kick would deviate by ~0.20*kick ≈ 0.1 ≫ 1e-9), so the
        # check is non-vacuous at kick > 0.01. The absolute band gates are
        # UPPER bounds only (sub-bloom budget) — a lower floor would be flaky
        # because the kick sits mid-decay at the unpredictable probe moment.
        await clickEl(c, 'music-sw')
        kicked = await poll(c, "window.__mirror.glintKick > 0.05", limit=40)
        r2 = await probe(c)
        print(f"phase2 music on (kicked={kicked}):", r2)
        ok2 = (kicked and r2['ctx'] == 'running' and r2['kick'] > 0.01
               and r2['maxDevOp'] < 1e-9 and r2['maxDevSc'] < 1e-9
               and r2['maxOp'] <= 0.9001 and r2['maxRatio'] <= 1.2201
               and r2['errs'] == 0)

        # Phase 3: suspend -> kick decays to EXACT 0 + kick-free formula;
        # resume -> kick rises again + kick formula holds
        await c.eval("window.__mirror.music.ctx.suspend(); 'ok'")
        susp = await poll(c, "window.__mirror.glintKick === 0", limit=40)
        r3a = await probe(c)
        print(f"phase3a suspended (settled={susp}):", r3a)
        ok3a = (susp and r3a['kick'] == 0
                and r3a['maxDevOp'] < 1e-9 and r3a['maxDevSc'] < 1e-9)
        await c.eval("window.__mirror.music.ctx.resume(); 'ok'")
        resumed = await poll(c, "window.__mirror.glintKick > 0.05", limit=40)
        r3b = await probe(c)
        print(f"phase3b resumed (kicked={resumed}):", r3b)
        ok3b = (resumed and r3b['ctx'] == 'running' and r3b['kick'] > 0.05
                and r3b['maxDevOp'] < 1e-9 and r3b['maxDevSc'] < 1e-9
                and r3b['errs'] == 0)

        # Phase 3b: LIGHT off while the kick is live — the kick multiplies by
        # glintLevel, so it can never leak through the LIGHT gate
        await c.eval("window.__mirror.setLightToggle(false); 'ok'")
        dark = await poll(c, "window.__mirror.glintLevel === 0", limit=60)
        r3c = await probe(c)
        print(f"phase3c light off (settled={dark}):", r3c)
        ok3c = (dark and r3c['maxOp'] == 0 and r3c['errs'] == 0)
        await c.eval("window.__mirror.setLightToggle(true); 'ok'")
        lit = await poll(c, "window.__mirror.glintLevel === 1", limit=60)
        r3d = await probe(c)
        print(f"phase3d light on (settled={lit}):", r3d)
        ok3d = (lit and r3d['maxDevOp'] < 1e-9 and r3d['maxDevSc'] < 1e-9
                and r3d['errs'] == 0)

        # Phase 4: trusted music click again — everything returns to the
        # kick-free rest formula bit-for-bit
        await clickEl(c, 'music-sw')
        settled = await poll(c, "window.__mirror.glintKick === 0", limit=40)
        r4 = await probe(c)
        print(f"phase4 music off (settled={settled}):", r4)
        ok4 = (settled and r4['musicOn'] is False and r4['kick'] == 0
               and r4['maxDevOp'] < 1e-9 and r4['maxDevSc'] < 1e-9
               and r4['errs'] == 0)

        # Phase 5: ?lite=1 boots clean
        await c.nav(URL + '?cam=0,5.0,12.6,0,4.2,0&lite=1')
        if not await boot(c):
            print("FAIL: no boot (phase5)"); return 1
        await c.drain(8.0)
        r5 = json.loads(await c.eval(
            "JSON.stringify({lite: window.__mirror.lite, n: window.__mirror.glints.length,"
            " kick: window.__mirror.glintKick, errs: (window.__errs || []).length})"))
        print("phase5 ?lite=1:    ", r5)
        ok5 = (r5['lite'] is True and r5['n'] == 8
               and r5['kick'] == 0 and r5['errs'] == 0)

        verdict = "PASS" if (ok1 and ok2 and ok3a and ok3b and ok3c and ok3d
                             and ok4 and ok5) else "FAIL"
        print("VERDICT:", verdict)
        return 0 if verdict == "PASS" else 1
    finally:
        await c.send("Target.closeTarget", {"targetId": tid}, sess=None)
        await c.close()

if __name__ == '__main__':
    sys.exit(asyncio.run(main()))