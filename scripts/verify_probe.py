#!/usr/bin/env python3
"""Headless verification probe for snow-globe-mirror (SwiftShader Chrome :9333)."""
import asyncio, sys, os, json
sys.path.insert(0, '/home/nvidia/.hermes/profiles/snowglobe/skills/headless-visual-verification/scripts')
from cdp_driver import CDP, GL_PROBE

URL = 'http://localhost:8473/'
SHOTS = '/home/nvidia/Desktop/snow-globe-mirror/screenshots'
os.makedirs(SHOTS, exist_ok=True)

async def main():
    c = await CDP.connect(9333)
    ver = await c.send("Browser.getVersion", sess=None)
    print(f"chrome: {ver.get('product','?')}")
    tid = await c.attach_page()
    await c.send("Page.bringToFront")
    await c.nav(URL + '?cam=0,5.0,12.6,0,4.2,0&bloom=full')
    # wait for boot flag (module load + first frame), max 20s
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
    # let it render a few seconds
    await c.drain(3.0)
    renderer = await c.eval(GL_PROBE)
    print("GL backend:", renderer)
    state = await c.eval("""JSON.stringify({
      errs: (window.__errs||[]).slice(0,6),
      booted: !!(window.__mirror&&window.__mirror.booted),
      drawCalls: window.__mirror ? window.__mirror.renderer.info.render.calls : -1,
      triangles: window.__mirror ? window.__mirror.renderer.info.render.triangles : -1,
      songs: window.__mirror ? window.__mirror.songs.length : -1,
      songNames: window.__mirror ? window.__mirror.songs.map(s=>s.name) : [],
      glitter: window.__mirror ? window.__mirror.glitter.count : -1,
      switchPos: window.__mirror ? window.__mirror.state.switchPos : null,
      night: window.__mirror ? window.__mirror.state.night : null,
      bootOverlay: document.getElementById('boot').className,
      errBanner: document.getElementById('err').className,
      visibility: document.visibilityState,
    })""")
    print("state:", state)
    # front view screenshot
    await c.screenshot(f'{SHOTS}/verify-front.png')
    # night mode + light on
    await c.eval("window.__mirror.setNight(true); window.__mirror.setSwitch('ON'); 'ok'")
    await c.drain(2.0)
    await c.screenshot(f'{SHOTS}/verify-night-on.png')
    # 3/4 view
    await c.eval("window.__mirror.camera.position.set(7.5, 6.2, 9.5); window.__mirror.controls.target.set(0,4.0,0); window.__mirror.controls.update(); 'ok'")
    await c.drain(1.5)
    await c.screenshot(f'{SHOTS}/verify-34.png')
    # music engine smoke: schedule song 0, check oscillators created
    music = await c.eval("""(() => {
      const m = window.__mirror;
      m.setSwitch('MUSIC');
      const n = m.music.oscillators.length;
      const playing = m.music.playing;
      const idx = m.music.songIndex;
      const total = m.music.totalDur;
      return JSON.stringify({oscillators: n, playing, idx, totalDur: total});
    })()""")
    print("music:", music)
    # shake test
    shake = await c.eval("window.__mirror.shake(); window.__mirror.glitter.shakeEnergy")
    print("shakeEnergy after shake:", shake)
    # errors collected via CDP events
    logs = c.collect()
    exc = [l for l in logs if 'EXCEPTION' in l or 'console.error' in l]
    print("cdp exceptions/errors:", exc[:6] if exc else "none")
    await c.send("Target.closeTarget", {"targetId": tid}, sess=None)
    await c.close()

asyncio.run(main())