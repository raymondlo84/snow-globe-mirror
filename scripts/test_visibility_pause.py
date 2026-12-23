#!/usr/bin/env python3
"""Test the day6 visibility pause (performance).

Phase 1: fresh load -> loop live, frameCount climbs
Phase 2: simulate tab hidden (override document.hidden + dispatch
         visibilitychange) -> frameCount FROZEN (zero GPU frames)
Phase 3: simulate visible again -> loop resumes, frameCount climbs

Also asserts: no page errors, and the scene still renders after resume.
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

async def set_hidden(c, hidden):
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
    await c.nav(URL + '?cam=0,5.0,12.6,0,4.2,0')
    print("boot:", await boot(c))
    await c.drain(1.5)

    f1 = await frames(c)
    await c.drain(1.0)
    f2 = await frames(c)
    print(f"phase1 live loop:    f1={f1} f2={f2} climbing={f2 > f1}")

    await set_hidden(c, True)
    await c.drain(1.5)
    f3 = await frames(c)
    await c.drain(1.5)
    f4 = await frames(c)
    print(f"phase2 hidden pause: f3={f3} f4={f4} frozen={f4 == f3}")

    await set_hidden(c, False)
    await c.drain(1.0)
    f5 = await frames(c)
    await c.drain(1.0)
    f6 = await frames(c)
    print(f"phase3 resume:       f5={f5} f6={f6} climbing={f6 > f5}")

    errs = await c.eval("JSON.stringify(window.__errs || [])")
    ok = (f2 > f1 and f4 == f3 and f6 > f5
          and json.loads(errs) == [])
    print("errors:", errs)
    print("RESULT:", "PASS" if ok else "FAIL")
    await c.send("Target.closeTarget", {"targetId": tid}, sess=None)
    await c.close()

asyncio.run(main())