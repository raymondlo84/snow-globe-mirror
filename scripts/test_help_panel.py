#!/usr/bin/env python3
"""Help-panel test (day13). Phases:
 1. fresh load -> no panel shown; trusted '?' keydown opens #helppanel
 2. trusted Escape closes it
 3. trusted click on the ❓ Help button opens it; ✕ close button closes it
 4. exclusivity: open tracklist, then '?' -> help shows, tracklist hides
 5. hint pill mentions '? for help' (desktop discoverability)
 6. zero console errors throughout.
All panel interactions use REAL trusted input (clicks / key events) so the
event wiring is proven, not just the functions (debug-hook-masked-wiring rule).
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

async def panels(c):
    return json.loads(await c.eval("""JSON.stringify({
      help: document.getElementById('helppanel').classList.contains('show'),
      track: document.getElementById('tracklist').classList.contains('show'),
      info: document.getElementById('infopanel').classList.contains('show'),
      hint: (document.getElementById('hint')||{}).textContent || '',
      errs: (window.__errs || []).length,
    })"""))

async def click(c, x, y):
    await c.send("Input.dispatchMouseEvent", {"type": "mousePressed", "x": x, "y": y,
                                              "clickCount": 1, "button": "left"})
    await c.send("Input.dispatchMouseEvent", {"type": "mouseReleased", "x": x, "y": y,
                                              "clickCount": 1, "button": "left"})

async def click_el(c, sel):
    rect = json.loads(await c.eval(
        f"JSON.stringify(document.querySelector('{sel}').getBoundingClientRect())"))
    await click(c, int(rect['x'] + rect['width'] / 2), int(rect['y'] + rect['height'] / 2))

async def key(c, k, code, vk, shift=False):
    mods = 8 if shift else 0
    for t in ("keyDown", "keyUp"):
        await c.send("Input.dispatchKeyEvent", {"type": t, "key": k, "code": code,
            "windowsVirtualKeyCode": vk, "nativeVirtualKeyCode": vk, "modifiers": mods})

async def main():
    c = await CDP.connect(9333)
    await c.attach_page()
    await c.send("Page.bringToFront")

    # ---- Phase 1: '?' key opens the help panel ------------------------------
    await c.nav(URL)
    if not await boot(c):
        print("FAIL: no boot"); return 1
    await c.drain(1.5)
    p0 = await panels(c)
    await key(c, '?', 'Slash', 191, shift=True)   # ? = Shift+/ on US layouts
    await c.drain(0.8)
    p1 = await panels(c)
    print("phase1 boot:", p0)
    print("phase1 (? opens):", p1)
    ok1 = (not p0['help'] and not p0['track'] and not p0['info']
           and p1['help'] and p1['errs'] == 0)

    # ---- Phase 2: Escape closes it ------------------------------------------
    await key(c, 'Escape', 'Escape', 27)
    await c.drain(0.8)
    p2 = await panels(c)
    print("phase2 (Esc closes):", p2)
    ok2 = (not p2['help'] and p2['errs'] == 0)

    # ---- Phase 3: button opens, ✕ closes ------------------------------------
    await click_el(c, '#btn-help')
    await c.drain(0.8)
    p3a = await panels(c)
    await click_el(c, '#helppanel .close')
    await c.drain(0.8)
    p3b = await panels(c)
    print("phase3a (button opens):", p3a)
    print("phase3b (x closes):", p3b)
    ok3 = p3a['help'] and not p3b['help'] and p3a['errs'] == 0 and p3b['errs'] == 0

    # ---- Phase 4: exclusivity with the tracklist ----------------------------
    await click_el(c, '#btn-list')
    await c.drain(0.8)
    p4a = await panels(c)
    await key(c, '?', 'Slash', 191, shift=True)
    await c.drain(0.8)
    p4b = await panels(c)
    print("phase4a (tracklist opens):", p4a)
    print("phase4b (? swaps to help):", p4b)
    ok4 = (p4a['track'] and not p4a['help']
           and p4b['help'] and not p4b['track'] and p4b['errs'] == 0)

    # ---- Phase 5: hint mentions the shortcut --------------------------------
    ok5 = '? for help' in p0['hint']

    verdict = "PASS" if (ok1 and ok2 and ok3 and ok4 and ok5) else "FAIL"
    print("VERDICT:", verdict)
    return 0 if verdict == "PASS" else 1

if __name__ == '__main__':
    sys.exit(asyncio.run(main()))