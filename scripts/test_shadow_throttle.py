#!/usr/bin/env python3
"""Shadow-map throttle test (day14, performance).

The 1024² PCFSoft depth pass used to re-render EVERY frame for a scene whose
only moving caster (the teddy idle) is sub-texel. day14 sets
shadowMap.autoUpdate=false and arms needsUpdate only at real invalidations
(boot, the three GLB swap-ins, GPU context restore). This test proves the
throttle is active, shadows still render on demand, the depth pass has real
cost that throttling skips, and the restore path re-arms.

Phase 1: boot -> autoUpdate===false, steady-state needsUpdate===false
         (consumed, no periodic heartbeat), shadowMap enabled, zero errors.
Phase 2: A/B draw calls -> forcing autoUpdate=true raises render.calls well
         above the throttled baseline (the depth pass costs real draws);
         reverting returns to baseline. Proves throttling skips the pass
         without disabling it.
Phase 3: on-demand render -> arming needsUpdate=true is consumed by the next
         frame AND a per-frame peak recorder sees render.calls above baseline
         (the depth pass actually ran). Proves invalidations re-render shadows.
Phase 4: context restore re-arms -> after a forced GPU loss/restore, the peak
         recorder sees render.calls above baseline (shadow re-rendered) and
         the loop resumes with zero errors.
Phase 5: ?lite=1 -> shadowMap.enabled===false, boots clean, zero errors
         (the throttle is a harmless no-op on the lite path).

The peak recorder samples renderer.info.render.calls once per rAF. In normal
operation animate() fires before the recorder (it reads the current frame);
after a context restore the recorder's pending rAF fires first (it reads the
previous frame) — either way the transient shadow frame's call count is
captured before the next animate() resets it.

KNOWN COVERAGE GAP (R2 review, deliberate): no phase fails if markShadowsDirty()
were REMOVED from the two GLB callbacks — boot arming alone satisfies phases
1/3. Low-risk: the arms are verified present by two rounds of exhaustive
castShadow tracing; a LARGE stale shadow (fallback-vs-GLB for snowman/gift)
would be caught by the daily vision gate, and the teddy's stale shadow is
sub-texel (invisible). A statistical cached-vs-fresh A/B (cached map ≡ freshly
re-rendered, ratio 0.87 at the animation noise floor) was run as a one-off
verification but is intentionally NOT a committed hard gate — its
ratio-to-noise-floor method could occasionally false-FAIL and block the push.
"""
import asyncio, sys, json
sys.path.insert(0, '/home/nvidia/.hermes/profiles/snowglobe/skills/headless-visual-verification/scripts')
from cdp_driver import CDP

URL = 'http://localhost:8473/'

RECORDER = """(() => {
  if (window.__peakRec) return 'already';
  window.__peak = { calls: 0, on: false };
  (function rec() {
    requestAnimationFrame(rec);
    if (window.__peak.on && window.__mirror && window.__mirror.renderer) {
      const c = window.__mirror.renderer.info.render.calls;
      if (c > window.__peak.calls) window.__peak.calls = c;
    }
  })();
  window.__peakRec = true;
  return 'ok';
})()"""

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

async def settle_glb(c):
    for _ in range(16):
        gs = await c.eval("JSON.stringify({g: window.__mirror.glbStatus, b: window.__mirror.bearLoaded})")
        g = gs if isinstance(gs, dict) else json.loads(gs)
        if g.get('b') is True and g.get('g') and all(g['g'].values()):
            return True
        await c.drain(0.5)
    return False

async def evalj(c, expr):
    r = await c.eval(expr)
    return r if isinstance(r, dict) else json.loads(r)

async def main():
    c = await CDP.connect(9333)
    tid = await c.attach_page()
    await c.send("Page.bringToFront")
    # day14: ES-module cache trap — force a fresh main.js fetch so the test
    # provably runs the code under test, not a cached module.
    await c.send("Network.enable")
    await c.send("Network.setCacheDisabled", {"cacheDisabled": True})
    await c.nav(URL + '?cam=0,5.0,12.6,0,4.2,0')
    if not await boot(c):
        print("FAIL: no boot"); return 1
    # R1-B (review): the swap-in arming is only exercised if the GLBs actually
    # load — fail loud instead of silently measuring the fallback path.
    if not await settle_glb(c):
        print("FAIL: GLB models did not settle (swap-in arming would go untested)"); return 1
    await c.drain(3.0)          # let the GLB-swap shadow invalidations settle/consume
    await c.eval(RECORDER)

    # ---- Phase 1: throttle configured + steady state ---------------------
    p1 = await evalj(c, """JSON.stringify({
      autoUpdate: window.__mirror.renderer.shadowMap.autoUpdate,
      needsUpdate: window.__mirror.renderer.shadowMap.needsUpdate,
      enabled: window.__mirror.renderer.shadowMap.enabled,
      errs: (window.__errs||[]).length
    })""")
    ok1 = (p1['autoUpdate'] is False and p1['needsUpdate'] is False
           and p1['enabled'] is True and p1['errs'] == 0)
    print("phase1 (throttle config):", p1, "OK:", ok1)

    base = int(await c.eval("window.__mirror.renderer.info.render.calls"))

    # ---- Phase 2: A/B draw calls (force the depth pass every frame) ------
    await c.eval("window.__mirror.renderer.shadowMap.autoUpdate = true; 'ok'")
    await c.drain(2.0)
    forced = int(await c.eval("window.__mirror.renderer.info.render.calls"))
    await c.eval("window.__mirror.renderer.shadowMap.autoUpdate = false; "
                 "window.__mirror.renderer.shadowMap.needsUpdate = true; 'ok'")
    await c.drain(2.0)
    reverted = int(await c.eval("window.__mirror.renderer.info.render.calls"))
    ok2 = (forced > base + 10) and (abs(reverted - base) <= 4)
    print(f"phase2 (A/B calls): base={base} forced={forced} reverted={reverted} "
          f"shadow_cost={forced - base} OK:", ok2)

    # ---- Phase 3: on-demand render (arm -> peak captures the shadow frame)
    await c.eval("window.__peak.calls = 0; window.__peak.on = true; 'ok'")
    await c.eval("window.__mirror.renderer.shadowMap.needsUpdate = true; 'ok'")
    await c.drain(2.0)
    peak3 = int(await c.eval("window.__peak.calls"))
    needs3 = await c.eval("window.__mirror.renderer.shadowMap.needsUpdate")
    await c.eval("window.__peak.on = false; 'ok'")
    ok3 = (peak3 > base + 10) and (needs3 is False)
    print(f"phase3 (on-demand): peak={peak3} needsUpdate_after={needs3} OK:", ok3)

    # ---- Phase 4: context restore re-arms the shadow map -----------------
    f_before = int(await c.eval("window.__mirror.frameCount"))
    await c.eval("window.__peak.calls = 0; window.__peak.on = true; 'ok'")
    lost = await c.eval("""(() => {
      const gl = window.__mirror.renderer.getContext();
      const ext = gl.getExtension('WEBGL_lose_context');
      if (!ext) return 'NO_EXT';
      window.__loseExt = ext;
      ext.loseContext();
      return 'LOST';
    })()""")
    await c.drain(1.5)
    await c.eval("window.__loseExt ? (window.__loseExt.restoreContext(), 'RESTORED') : 'NO_EXT'")
    await c.drain(3.0)
    peak4 = int(await c.eval("window.__peak.calls"))
    f_after = int(await c.eval("window.__mirror.frameCount"))
    errs4 = int(await c.eval("(window.__errs||[]).length"))
    await c.eval("window.__peak.on = false; 'ok'")
    ok4 = (lost == 'LOST' and peak4 > base + 10 and f_after > f_before and errs4 == 0)
    print(f"phase4 (restore re-arm): lost={lost} peak={peak4} "
          f"frames {f_before}->{f_after} errs={errs4} OK:", ok4)

    # ---- Phase 5: lite path (shadowMap disabled, throttle is a no-op) ----
    await c.nav(URL + '?cam=0,5.0,12.6,0,4.2,0&lite=1')
    if not await boot(c):
        print("FAIL: no boot (lite)"); return 1
    await c.drain(3.0)
    p5 = await evalj(c, """JSON.stringify({
      enabled: window.__mirror.renderer.shadowMap.enabled,
      lite: window.__mirror.lite,
      errs: (window.__errs||[]).length
    })""")
    ok5 = (p5['enabled'] is False and p5['lite'] is True and p5['errs'] == 0)
    print("phase5 (lite):", p5, "OK:", ok5)

    verdict = "PASS" if (ok1 and ok2 and ok3 and ok4 and ok5) else "FAIL"
    print("VERDICT:", verdict)
    await c.send("Target.closeTarget", {"targetId": tid}, sess=None)
    await c.close()
    return 0 if verdict == "PASS" else 1

if __name__ == '__main__':
    sys.exit(asyncio.run(main()))