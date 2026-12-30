#!/usr/bin/env python3
"""Robustness-guards test (day25, code robustness).

Two degenerate-state guards, both proven against the live page:

A. Degenerate viewport — innerWidth/innerHeight can transiently read 0 or
   NaN (embedded webviews mid-layout, hidden prerender tabs, orientation
   glitches). Pre-day25, a resize at such a size baked NaN/Infinity into
   camera.aspect (garbage/black render until a later resize happened to
   fix it) and zero-sized GL targets. Now applyResize() keeps the last good
   size and leaves resizePending set (retry each frame); boot clamps to a
   finite 1×1 and arms the retry.

B. Error-storm cap — animate() re-arms requestAnimationFrame on its FIRST
   line, so a throw inside the render loop repeats EVERY FRAME. Pre-day25,
   that meant unbounded __errs growth + a full textContent rebuild per
   error (O(n²) DOM work), freezing the page exactly when it was already
   failing. Now __errs is capped at ERR_CAP=12, the banner repaints at most
   ~400ms during a storm, and a suppressed-count line keeps the true total
   (window.__errCount) visible.

Phases (all state read from the live page via __mirror / window globals):
 1. runtime degenerate viewport: override innerWidth/innerHeight -> 0,
    dispatch resize -> applies FROZEN, pending stays true (retry armed),
    aspect + canvas UNCHANGED (last good state kept), zero errors; restore
    the descriptors -> applies, exact end state (aspect == iw/ih, canvas ==
    iw*pr × ih*pr)
 2. degenerate BOOT: addScriptToEvaluateOnNewDocument zeroes the viewport
    before any page script -> module still signs in, aspect === 1 (finite,
    never NaN), canvas >= 1px, zero errors, resize retry armed; remove the
    script + reload -> normal boot (exact end state, zero errors)
 3. error storm: one error paints immediately (counted, stored, no
    suppressed line); 200 more in one eval -> __errCount exact (201),
    __errs capped at 12, suppressed line correct (189), banner DOM bounded,
    banner shown, render loop still climbing, zero non-synthetic errors

Descriptors are saved and RESTORED with the original descriptor (never
`delete` — deleting the own accessor leaves innerWidth undefined). The tab
close is in a finally: a mid-test exception can never leak a target holding
the viewport override on the shared :9333 Chrome.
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
        "frames: window.__mirror.frameCount,"
        "errs: (window.__errs||[]).length,"
        "errCount: window.__errCount||0 })"))

async def set_hidden(c, hidden):
    # Same pattern as test_resize_coalesce: permanently redefines
    # document.hidden/visibilityState on the test's OWN page (configurable
    # getters). Harmless here — the tab is closed in main()'s finally.
    await c.eval(f"""(() => {{
      Object.defineProperty(document, 'hidden',
        {{get: () => {str(hidden).lower()}, configurable: true}});
      Object.defineProperty(document, 'visibilityState',
        {{get: () => '{'hidden' if hidden else 'visible'}', configurable: true}});
      document.dispatchEvent(new Event('visibilitychange'));
      return true;
    }})()""")

# Save-and-restore descriptor override (NEVER delete — the own accessor is
# gone for good after delete, and innerWidth reads undefined afterwards).
OVERRIDE_ZERO = """(() => {
  window.__dW = Object.getOwnPropertyDescriptor(window, 'innerWidth');
  window.__dH = Object.getOwnPropertyDescriptor(window, 'innerHeight');
  Object.defineProperty(window, 'innerWidth', {get: () => 0, configurable: true});
  Object.defineProperty(window, 'innerHeight', {get: () => 0, configurable: true});
  window.dispatchEvent(new Event('resize'));
  return true;
})()"""

RESTORE = """(() => {
  Object.defineProperty(window, 'innerWidth', window.__dW);
  Object.defineProperty(window, 'innerHeight', window.__dH);
  window.dispatchEvent(new Event('resize'));
  return true;
})()"""

BOOT_ZERO = """(() => {
  Object.defineProperty(window, 'innerWidth', {get: () => 0, configurable: true});
  Object.defineProperty(window, 'innerHeight', {get: () => 0, configurable: true});
})();"""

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

        # ---- Phase 1: runtime degenerate viewport --------------------------
        s1 = await snap(c)
        print("phase1 fresh load:", s1)
        check("fresh load: zero errors", s1['errs'] == 0, str(s1['errs']))
        check("fresh load: aspect finite and > 0",
              s1['aspect'] > 0 and s1['aspect'] < 100, str(s1['aspect']))
        base_applies = s1['applies']

        await c.eval(OVERRIDE_ZERO)
        await c.drain(2.0)
        s2 = await snap(c)
        print("phase1b degenerate (iw=0):", s2)
        check("degenerate resize: applies FROZEN (guard refused the apply)",
              s2['applies'] == base_applies, f"{base_applies} -> {s2['applies']}")
        check("degenerate resize: pending stays true (retry armed)",
              s2['pending'] is True, str(s2['pending']))
        check("degenerate resize: aspect UNCHANGED (no NaN baked in)",
              s2['aspect'] == s1['aspect'], f"{s1['aspect']} -> {s2['aspect']}")
        check("degenerate resize: canvas UNCHANGED (last good size kept)",
              s2['cw'] == s1['cw'] and s2['ch'] == s1['ch'],
              f"{s1['cw']}x{s1['ch']} -> {s2['cw']}x{s2['ch']}")
        check("degenerate resize: zero errors", s2['errs'] == 0, str(s2['errs']))

        await c.eval(RESTORE)
        await c.drain(2.0)
        s3 = await snap(c)
        print("phase1c restored:", s3)
        check("restored resize: applies (>=1, guard releases the retry)",
              s3['applies'] - s2['applies'] >= 1, f"{s2['applies']} -> {s3['applies']}")
        check("restored resize: pending cleared", s3['pending'] is False, str(s3['pending']))
        check("restored resize: aspect == iw/ih",
              abs(s3['aspect'] - s3['iw'] / s3['ih']) < 1e-9, str(s3['aspect']))
        check("restored resize: canvas == iw*pr x ih*pr",
              s3['cw'] == s3['iw'] * s3['pr'] and s3['ch'] == s3['ih'] * s3['pr'],
              f"{s3['cw']}x{s3['ch']} vs {s3['iw']}x{s3['ih']}@{s3['pr']}")

        # ---- Phase 1d: viewport changed DURING a pause, no resize event ----
        # (the bfcache-restore / rotation-while-backgrounded case: the page
        # never hears about the new size, so resumeLoop must re-arm.)
        await set_hidden(c, True)
        await c.drain(1.0)
        paused = await snap(c)
        await c.eval("""(() => {
          window.__dW = Object.getOwnPropertyDescriptor(window, 'innerWidth');
          window.__dH = Object.getOwnPropertyDescriptor(window, 'innerHeight');
          Object.defineProperty(window, 'innerWidth', {get: () => 640, configurable: true});
          Object.defineProperty(window, 'innerHeight', {get: () => 480, configurable: true});
          // NOTE: no resize event dispatched — that is the whole point.
          return true;
        })()""")
        await c.drain(1.5)
        s4a = await snap(c)
        print("phase1d hidden + silent size change:", s4a)
        check("paused: applies frozen during the silent change",
              s4a['applies'] == paused['applies'], f"{paused['applies']} -> {s4a['applies']}")
        await set_hidden(c, False)
        await c.drain(2.0)
        s4b = await snap(c)
        print("phase1e resumed after silent change:", s4b)
        check("resume re-arms: the missed resize applied (>=1 apply)",
              s4b['applies'] - s4a['applies'] >= 1, f"{s4a['applies']} -> {s4b['applies']}")
        check("resume re-arm: canvas == 640x480 * pr",
              s4b['cw'] == 640 * s4b['pr'] and s4b['ch'] == 480 * s4b['pr'],
              f"{s4b['cw']}x{s4b['ch']} pr={s4b['pr']}")
        check("resume re-arm: aspect == 640/480",
              abs(s4b['aspect'] - 640 / 480) < 1e-9, str(s4b['aspect']))
        check("resume re-arm: zero errors", s4b['errs'] == 0, str(s4b['errs']))
        # restore the real viewport descriptors + fire the resize event
        await c.eval(RESTORE)
        await c.drain(2.0)
        s4c = await snap(c)
        check("after restore: canvas back to window size",
              s4c['cw'] == s4c['iw'] * s4c['pr'] and s4c['ch'] == s4c['ih'] * s4c['pr'],
              f"{s4c['cw']}x{s4c['ch']} vs {s4c['iw']}x{s4c['ih']}@{s4c['pr']}")

        # ---- Phase 2: degenerate BOOT viewport ------------------------------
        r = await c.send("Page.addScriptToEvaluateOnNewDocument", {"source": BOOT_ZERO})
        script_id = r.get("identifier")
        await c.nav(URL)
        if not await boot(c):
            check("degenerate boot: module signed in", False)
        await c.drain(2.0)
        s4 = await snap(c)
        print("phase2 degenerate boot:", s4)
        check("degenerate boot: aspect finite (clamped 1x1, never NaN)",
              s4['aspect'] == 1.0 and s4['aspect'] == s4['aspect'], str(s4['aspect']))
        check("degenerate boot: canvas >= 1px (1x1 x pr)",
              s4['cw'] >= 1 and s4['ch'] >= 1, f"{s4['cw']}x{s4['ch']}")
        check("degenerate boot: zero errors", s4['errs'] == 0, str(s4['errs']))
        check("degenerate boot: resize retry armed (pending true)",
              s4['pending'] is True, str(s4['pending']))

        await c.send("Page.removeScriptToEvaluateOnNewDocument", {"identifier": script_id})
        await c.nav(URL)
        if not await boot(c):
            check("post-removal reload: module signed in", False)
        await c.drain(2.0)
        s5 = await snap(c)
        print("phase2b post-removal reload:", s5)
        check("post-removal reload: normal aspect == iw/ih",
              abs(s5['aspect'] - s5['iw'] / s5['ih']) < 1e-9, str(s5['aspect']))
        check("post-removal reload: canvas == iw*pr x ih*pr",
              s5['cw'] == s5['iw'] * s5['pr'] and s5['ch'] == s5['ih'] * s5['pr'],
              f"{s5['cw']}x{s5['ch']} vs {s5['iw']}x{s5['ih']}@{s5['pr']}")
        check("post-removal reload: zero errors", s5['errs'] == 0, str(s5['errs']))

        # ---- Phase 3: error-storm cap ---------------------------------------
        await c.eval("window.dispatchEvent(new ErrorEvent('error', {message: 'single-test'})); 'ok'")
        await c.drain(0.6)
        s6 = await snap(c)
        banner6 = await c.eval("document.getElementById('err').textContent")
        print("phase3 single error:", s6, repr(banner6[:80]))
        check("single error: counted + stored + painted",
              s6['errCount'] == 1 and s6['errs'] == 1 and 'single-test' in banner6,
              f"count={s6['errCount']} errs={s6['errs']}")
        check("single error: no suppressed line", 'suppressed' not in banner6, banner6[:80])
        check("single error: banner shown",
              await c.eval("document.getElementById('err').classList.contains('show')") is True)

        frames_before = s6['frames']
        n = await c.eval("""(() => {
          for (let i = 0; i < 200; i++)
            window.dispatchEvent(new ErrorEvent('error', {message: 'storm-test'}));
          return window.__errCount;
        })()""")
        check("storm eval: __errCount incremented inline", n == 201, str(n))
        await c.drain(1.5)   # > the 450ms trailing-repaint timer
        s7 = await snap(c)
        banner7 = await c.eval("document.getElementById('err').textContent")
        print("phase3b after storm:", s7)
        check("storm: __errCount exact (201)", s7['errCount'] == 201, str(s7['errCount']))
        check("storm: __errs capped at 12", s7['errs'] == 12, str(s7['errs']))
        check("storm: suppressed line correct (189)",
              '189 more error(s) suppressed' in banner7, banner7[-120:])
        check("storm: banner DOM bounded (<2000 chars)", len(banner7) < 2000, str(len(banner7)))
        check("storm: banner shown",
              await c.eval("document.getElementById('err').classList.contains('show')") is True)
        check("storm: render loop still climbing", s7['frames'] > frames_before,
              f"{frames_before} -> {s7['frames']}")
        stray = json.loads(await c.eval(
            "JSON.stringify((window.__errs||[]).filter(m => !/storm-test|single-test/.test(m)))"))
        check("storm: zero non-synthetic errors", stray == [], str(stray))

    finally:
        try:
            await c.send("Target.closeTarget", {"targetId": tid}, sess=None)
        except Exception:
            pass
        await c.close()

    print("RESULT:", "PASS" if not fails else f"FAIL ({len(fails)}): {fails}")
    return 0 if not fails else 1

sys.exit(asyncio.run(main()))