#!/usr/bin/env python3
"""Frozen A/B smoke isolation: pause the loop, capture with wisps, hide them
via eval, capture again — same sim time, so the pixel diff isolates smoke.
Also prints each wisp's projected screen position (for crop targeting)."""
import asyncio, sys, json
sys.path.insert(0, '/home/nvidia/.hermes/profiles/snowglobe/skills/headless-visual-verification/scripts')
from cdp_driver import CDP

URL = 'http://localhost:8473/'
CAM = '0.18,4.9,6.4,0.18,4.6,1.49'

async def main():
    c = await CDP.connect(9333)
    await c.attach_page()
    await c.send("Page.bringToFront")
    await c.nav(URL + f'?cam={CAM}&bloom=full')
    for _ in range(40):
        await c.drain(0.5)
        try:
            b = await c.eval("!!(window.__mirror && window.__mirror.booted)")
        except Exception:
            b = False
        if b:
            break
    await c.drain(8.0)   # wisps reach mid-life
    # un-clamp + aim
    await c.eval(f"""(() => {{
      const m = window.__mirror;
      m.controls.minDistance = 0; m.controls.enableDamping = false;
      const v = '{CAM}'.split(',').map(Number);
      m.camera.position.set(v[0], v[1], v[2]);
      m.controls.target.set(v[3], v[4], v[5]);
      m.controls.update();
      return 'ok';
    }})()""")
    await c.drain(2.0)
    # freeze
    await c.eval("window.__mirror.pauseLoop(); 'ok'")
    await c.drain(1.0)
    proj = await c.eval("""(() => {
      const m = window.__mirror;
      const res = [];
      const V = m.smokeWisps[0].sprite.position.constructor; // Vector3
      for (const w of m.smokeWisps) {
        const p = w.sprite.getWorldPosition(new V());
        p.project(m.camera);
        res.push({x: Math.round((p.x*0.5+0.5)*innerWidth), y: Math.round((-p.y*0.5+0.5)*innerHeight), z: +p.z.toFixed(3), op: +w.sprite.material.opacity.toFixed(3)});
      }
      return JSON.stringify(res);
    })()""")
    print("wisp screen projections:", proj)
    # render BOTH shots through the composer (same path) at the frozen time
    await c.eval("window.__mirror.composer.render(); 'ok'")
    await c.drain(0.5)
    await c.screenshot('/tmp/frozen-on.png')
    # hide wisps, same frozen time
    await c.eval("window.__mirror.smokeWisps.forEach(w => { w.sprite.visible = false; }); 'ok'")
    await c.drain(0.3)
    await c.eval("window.__mirror.composer.render(); 'ok'")
    await c.drain(0.5)
    await c.screenshot('/tmp/frozen-off.png')
    print("saved /tmp/frozen-on.png /tmp/frozen-off.png")

asyncio.run(main())