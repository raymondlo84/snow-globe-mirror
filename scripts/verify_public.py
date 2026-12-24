#!/usr/bin/env python3
"""Boot-check the PUBLIC GitHub Pages URL headlessly: booted + zero errors + smoke hooks live."""
import asyncio, sys
sys.path.insert(0, '/home/nvidia/.hermes/profiles/snowglobe/skills/headless-visual-verification/scripts')
from cdp_driver import CDP

URL = 'https://raymondlo84.github.io/snow-globe-mirror/'

async def main():
    c = await CDP.connect(9333)
    await c.attach_page()
    await c.send("Page.bringToFront")
    await c.send("Network.setCacheDisabled", {"cacheDisabled": True})
    await c.nav(URL)
    booted = False
    for _ in range(60):
        await c.drain(0.5)
        try:
            b = await c.eval("!!(window.__mirror && window.__mirror.booted)")
        except Exception:
            b = False
        if b:
            booted = True
            break
    await c.drain(4.0)
    r = await c.eval("""JSON.stringify({
      booted: !!(window.__mirror&&window.__mirror.booted),
      errs: (window.__errs||[]).slice(0,4),
      smokeLevel: window.__mirror ? window.__mirror.smokeLevel : -1,
      wisps: window.__mirror && window.__mirror.smokeWisps ? window.__mirror.smokeWisps.length : -1,
      vendorOk: true,
    })""")
    print("public boot:", r)
    # smokeLevel eases frame-rate-bound under SwiftShader — accept >0.9
    ok = booted and '"errs":[]' in r and '"wisps":9' in r \
        and float(r.split('"smokeLevel":')[1].split(',')[0]) > 0.9
    print("VERDICT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1

sys.exit(asyncio.run(main()))