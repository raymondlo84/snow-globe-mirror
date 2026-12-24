#!/usr/bin/env python3
"""Test the day9 WebGL context-loss/restore handling (robustness).

Phase 1: fresh load -> loop live, contextLost false, no banner
Phase 2: force context loss (renderer.forceContextLoss via WEBGL_lose_context)
         -> contextLost true, frameCount FROZEN, honest banner shown
Phase 3: restore the context (ext.restoreContext)
         -> contextLost false, loop resumes, frameCount climbs, banner cleared,
            scene actually draws again (renderer.info.render.calls > 0)

Also asserts: no page errors (window.__errs).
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

async def frames(c):
    v = await c.eval("window.__mirror.frameCount")
    return int(v) if v is not None else -1

async def ctx_lost(c):
    v = await c.eval("window.__mirror.contextLost")
    return bool(v)

async def banner(c):
    return await c.eval("(document.getElementById('err').classList.contains('show')) + '|' + document.getElementById('err').textContent.slice(0, 40)")

async def main():
    c = await CDP.connect(9333)
    tid = await c.attach_page()
    await c.send("Page.bringToFront")
    await c.nav(URL + '?cam=0,5.0,12.6,0,4.2,0')
    print("boot:", await boot(c))
    await c.drain(1.5)

    # --- phase 1: live loop, clean state -----------------------------------
    f1 = await frames(c)
    await c.drain(1.0)
    f2 = await frames(c)
    lost1 = await ctx_lost(c)
    b1 = await banner(c)
    print(f"phase1 live:         f1={f1} f2={f2} climbing={f2 > f1} lost={lost1} banner={b1}")

    # --- phase 2: force context loss ---------------------------------------
    await c.eval("""(() => {
      const gl = window.__mirror.renderer.getContext();
      const ext = gl.getExtension('WEBGL_lose_context');
      if (!ext) return 'NO_EXT';
      window.__loseExt = ext;
      ext.loseContext();
      return 'LOST';
    })()""")
    await c.drain(1.5)
    f3 = await frames(c)
    await c.drain(1.5)
    f4 = await frames(c)
    lost2 = await ctx_lost(c)
    b2 = await banner(c)
    print(f"phase2 lost:         f3={f3} f4={f4} frozen={f4 == f3} lost={lost2} banner={b2}")

    # --- phase 3: restore ---------------------------------------------------
    r = await c.eval("window.__loseExt ? (window.__loseExt.restoreContext(), 'RESTORED') : 'NO_EXT'")
    print("restore request:", r)
    await c.drain(2.0)
    f5 = await frames(c)
    await c.drain(1.5)
    f6 = await frames(c)
    lost3 = await ctx_lost(c)
    b3 = await banner(c)
    calls = await c.eval("window.__mirror.renderer.info.render.calls")
    print(f"phase3 restored:     f5={f5} f6={f6} climbing={f6 > f5} lost={lost3} banner={b3} drawCalls={calls}")

    errs = await c.eval("JSON.stringify(window.__errs || [])")
    ok = (f2 > f1 and not lost1 and 'false|' in b1
          and f4 == f3 and lost2 and b2.startswith('true|GPU context lost')
          and f6 > f5 and not lost3 and 'false|' in b3
          and (calls or 0) > 0
          and json.loads(errs) == [])
    print("errors:", errs)
    print("RESULT:", "PASS" if ok else "FAIL")
    await c.send("Target.closeTarget", {"targetId": tid}, sess=None)
    await c.close()

asyncio.run(main())