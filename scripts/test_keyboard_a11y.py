#!/usr/bin/env python3
"""Keyboard-accessibility test (day16). Phases:
 1. fresh load -> zero errors; version day16; switches are role=switch +
    tabindex=0 + aria-checked; panel ✕ buttons are role=button + tabindex=0 +
    aria-label; the 8 song rows are role=button (keyboard-reachable)
 2. trusted Tab -> the focused control carries the STYLED :focus-visible ring
    (computed outline solid 2px gold — not the UA default 'auto' ring)
 3. trusted Space on the focused LIGHT switch -> light toggles and the globe
    does NOT shake (the day16 double-trigger fix: wobble/zoomPulse/shakeEnergy
    all stay ~0; shakeEnergy decays with tau ~0.9s, so a fired shake would
    still read ~0.8 here)
 4. trusted Space on a native <button> (Spin) -> the button ACTIVATES
    (autoRotate flips) and the globe does not shake — before day16 the global
    handler's blanket preventDefault swallowed the native activation entirely
 5. trusted Space with nothing focused -> the globe DOES shake (the documented
    "Space = swirl the snow" shortcut survives the fix)
 6. panel ✕ keyboard path: trusted click opens the song list; trusted Enter on
    its focused ✕ closes it; trusted Space on the ✕ closes it again
 7. zero console errors throughout.
All activations use REAL trusted input (CDP key events) — the debug hook never
masks the wiring.
"""
import asyncio, sys, json
sys.path.insert(0, '/home/nvidia/.hermes/profiles/snowglobe/skills/headless-visual-verification/scripts')
from cdp_driver import CDP

URL = 'http://localhost:8473/'
CONTROLS = {'light-sw', 'music-sw', 'hdr-sw', 'btn-next', 'btn-day', 'btn-spin',
            'btn-reset', 'btn-list', 'btn-info', 'btn-help'}
GOLD = 'rgb(217, 166, 46)'   # --gold #d9a62e
fails = []

def check(name, ok, detail=''):
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}" + (f" — {detail}" if detail else ''))
    if not ok:
        fails.append(name)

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

async def key(c, k, code, vk):
    for t in ("keyDown", "keyUp"):
        await c.send("Input.dispatchKeyEvent", {"type": t, "key": k, "code": code,
            "windowsVirtualKeyCode": vk, "nativeVirtualKeyCode": vk})

async def key_repeat(c, k, code, vk):
    # autoRepeat keyDown (held-key repeat) + keyUp — proves the e.repeat guard
    # ignores held-key repeats (native-button parity: one activation per press).
    await c.send("Input.dispatchKeyEvent", {"type": "keyDown", "key": k, "code": code,
        "windowsVirtualKeyCode": vk, "nativeVirtualKeyCode": vk, "autoRepeat": True})
    await c.send("Input.dispatchKeyEvent", {"type": "keyUp", "key": k, "code": code,
        "windowsVirtualKeyCode": vk, "nativeVirtualKeyCode": vk})

async def click(c, x, y):
    await c.send("Input.dispatchMouseEvent", {"type": "mousePressed", "x": x, "y": y,
                                              "clickCount": 1, "button": "left"})
    await c.send("Input.dispatchMouseEvent", {"type": "mouseReleased", "x": x, "y": y,
                                              "clickCount": 1, "button": "left"})

async def click_el(c, sel):
    rect = json.loads(await c.eval(
        f"JSON.stringify(document.querySelector('{sel}').getBoundingClientRect())"))
    await click(c, int(rect['x'] + rect['width'] / 2), int(rect['y'] + rect['height'] / 2))

async def snap(c):
    return json.loads(await c.eval("""JSON.stringify({
      active: (document.activeElement && document.activeElement.id) || '',
      lightOn: window.__mirror.state.lightOn,
      spinOn: window.__mirror.controls.autoRotate,
      wob: Math.abs(window.__mirror.wobble.velX) + Math.abs(window.__mirror.wobble.velZ),
      zoom: +window.__mirror.zoomPulse.toFixed(3),
      energy: +(window.__mirror.glitter.shakeEnergy || 0).toFixed(3),
      trackShown: document.getElementById('tracklist').classList.contains('show'),
      errs: (window.__errs || []).length,
    })"""))

def shook(s):
    return s['wob'] > 0.01 or s['zoom'] > 0.05 or s['energy'] > 0.05

def calm(s):
    return not shook(s)

async def main():
    c = await CDP.connect(9333)
    await c.attach_page()
    await c.send("Page.bringToFront")

    # ---- Phase 1: fresh load + keyboard-reachability DOM -------------------
    await c.nav(URL)
    if not await boot(c):
        print("BOOT FAILED"); await c.close(); sys.exit(1)
    await c.drain(1.0)
    dom = json.loads(await c.eval("""JSON.stringify({
      ver: window.__mirror.version,
      light: { role: document.getElementById('light-sw').getAttribute('role'),
               tabindex: document.getElementById('light-sw').getAttribute('tabindex'),
               checked: document.getElementById('light-sw').getAttribute('aria-checked') },
      closeRole: document.querySelector('#tracklist .close').getAttribute('role'),
      closeTab: document.querySelector('#tracklist .close').getAttribute('tabindex'),
      closeLabel: document.querySelector('#tracklist .close').getAttribute('aria-label'),
      songRows: document.querySelectorAll('#tracklist-ol li[role="button"]').length,
      errs: (window.__errs || []).length,
    })"""))
    print("Phase 1: fresh load + ARIA DOM")
    # Expected version = the day folder `latest` points at (repo source of
    # truth). Hardcoding it here made this test fail on EVERY version bump —
    # derive it instead (realpath + basename, R1-N4: survives relative AND
    # absolute symlinks; a real-dir `latest` fails loud with a clear got=).
    import os
    expected_ver = os.path.basename(os.path.realpath(
        os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'latest')))
    check(f"version is {expected_ver}", dom['ver'] == expected_ver, dom['ver'])
    check("LIGHT switch role=switch tabindex=0 aria-checked",
          dom['light']['role'] == 'switch' and dom['light']['tabindex'] == '0'
          and dom['light']['checked'] in ('true', 'false'), json.dumps(dom['light']))
    check("panel ✕ is role=button tabindex=0 aria-label",
          dom['closeRole'] == 'button' and dom['closeTab'] == '0'
          and bool(dom['closeLabel']), json.dumps(dom['closeLabel']))
    check("8 song rows are role=button", dom['songRows'] == 8, str(dom['songRows']))
    check("zero errors on load", dom['errs'] == 0, str(dom['errs']))

    # ---- Phase 2: trusted Tab -> styled focus ring -------------------------
    await c.eval("document.activeElement.blur(); 'ok'")
    await c.drain(0.3)
    await key(c, 'Tab', 'Tab', 9)
    await c.drain(0.4)
    ring = json.loads(await c.eval("""JSON.stringify((() => {
      const el = document.activeElement;
      const cs = getComputedStyle(el);
      return { id: el.id || el.tagName, outlineStyle: cs.outlineStyle,
               outlineWidth: cs.outlineWidth, outlineColor: cs.outlineColor };
    })())"""))
    print("Phase 2: trusted Tab focus ring")
    check("Tab focuses a known control", ring['id'] in CONTROLS, ring['id'])
    check("styled gold ring (solid 2px #d9a62e)",
          ring['outlineStyle'] == 'solid' and ring['outlineWidth'] == '2px'
          and ring['outlineColor'] == GOLD, json.dumps(ring))

    # ---- Phase 3: Space on the focused LIGHT switch = toggle, no shake ----
    await c.eval("document.getElementById('light-sw').focus(); 'ok'")
    await c.drain(0.3)
    before = await snap(c)
    await key(c, ' ', 'Space', 32)
    await c.drain(0.35)
    after = await snap(c)
    print("Phase 3: Space on focused LIGHT switch")
    check("light toggled", before['lightOn'] != after['lightOn'],
          f"{before['lightOn']} -> {after['lightOn']}")
    check("globe did NOT shake", calm(after),
          f"wob={after['wob']} zoom={after['zoom']} energy={after['energy']}")

    # ---- Phase 3b: auto-repeat Space must NOT re-toggle (e.repeat guard) --
    # Phase 3 left the light OFF with focus still on light-sw; a held-Space
    # auto-repeat keydown must be ignored (native-button parity), so the light
    # stays OFF. Without the guard it would re-toggle to ON.
    b3 = await snap(c)
    await key_repeat(c, ' ', 'Space', 32)
    await c.drain(0.3)
    a3r = await snap(c)
    print("Phase 3b: auto-repeat Space on focused switch")
    check("auto-repeat did NOT re-toggle (e.repeat guard)",
          b3['lightOn'] == a3r['lightOn'],
          f"{b3['lightOn']} -> {a3r['lightOn']}")

    # ---- Phase 4: Space on a native <button> activates it, no shake -------
    await c.eval("window.__mirror.wobble.x=0;window.__mirror.wobble.z=0;"
                 "window.__mirror.wobble.velX=0;window.__mirror.wobble.velZ=0;"
                 "window.__mirror.setZoomPulse(0);"
                 "window.__mirror.glitter.shakeEnergy=0;"
                 "document.getElementById('btn-spin').focus(); 'ok'")
    await c.drain(0.3)
    b2 = await snap(c)
    await key(c, ' ', 'Space', 32)
    await c.drain(0.35)
    a2 = await snap(c)
    print("Phase 4: Space on native <button> (Spin)")
    check("button activated (autoRotate flipped)", b2['spinOn'] != a2['spinOn'],
          f"{b2['spinOn']} -> {a2['spinOn']}")
    check("globe did NOT shake", calm(a2),
          f"wob={a2['wob']} zoom={a2['zoom']} energy={a2['energy']}")

    # ---- Phase 5: Space with nothing focused still shakes -----------------
    await c.eval("document.activeElement.blur(); 'ok'")
    await c.drain(0.5)
    await key(c, ' ', 'Space', 32)
    await c.drain(0.3)
    a3 = await snap(c)
    print("Phase 5: Space on body (shortcut preserved)")
    check("globe shook", shook(a3),
          f"wob={a3['wob']} zoom={a3['zoom']} energy={a3['energy']}")

    # ---- Phase 6: panel ✕ keyboard path (Enter, then Space) ---------------
    print("Phase 6: panel ✕ keyboard path")
    # Reset the shake state first: phase 5's shake decays on the SIM clock
    # (tau ~0.9s), which crawls under SwiftShader (~0.05s sim per frame) —
    # its tail would still read nonzero here and masquerade as a leak. A real
    # leak is unambiguous: any nonzero value after this reset (a fired shake
    # would also pin zoomPulse to 1.0).
    await c.eval("document.activeElement.blur();"
                 "window.__mirror.wobble.x=0;window.__mirror.wobble.z=0;"
                 "window.__mirror.wobble.velX=0;window.__mirror.wobble.velZ=0;"
                 "window.__mirror.setZoomPulse(0);"
                 "window.__mirror.glitter.shakeEnergy=0; 'ok'")
    await c.drain(0.4)
    await click_el(c, '#btn-list')
    await c.drain(0.5)
    s = await snap(c)
    check("trusted click opens the song list", s['trackShown'])
    await c.eval("document.querySelector('#tracklist .close').focus(); 'ok'")
    await c.drain(0.3)
    await key(c, 'Enter', 'Enter', 13)
    await c.drain(0.4)
    s = await snap(c)
    check("trusted Enter on ✕ closes it", not s['trackShown'])
    await click_el(c, '#btn-list')
    await c.drain(0.5)
    await c.eval("document.querySelector('#tracklist .close').focus(); 'ok'")
    await c.drain(0.3)
    await key(c, ' ', 'Space', 32)
    await c.drain(0.4)
    s = await snap(c)
    check("trusted Space on ✕ closes it", not s['trackShown'])
    check("no shake leaked from ✕ Space", calm(s),
          f"wob={s['wob']} zoom={s['zoom']} energy={s['energy']}")

    # ---- Phase 7: zero errors ---------------------------------------------
    errs = json.loads(await c.eval("JSON.stringify(window.__errs||[])"))
    print("Phase 7: error gate")
    check("zero console errors throughout", len(errs) == 0, json.dumps(errs))

    await c.close()
    if fails:
        print(f"\n{len(fails)} FAILURES: {fails}")
        sys.exit(1)
    print("\nALL PHASES PASS")

asyncio.run(main())