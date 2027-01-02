#!/usr/bin/env python3
"""Capture the feature-highlight gallery (one headless session)."""
import asyncio, sys, json
sys.path.insert(0, '/home/nvidia/.hermes/profiles/snowglobe/skills/headless-visual-verification/scripts')
from cdp_driver import CDP

URL = 'http://localhost:8473/'
SHOTS = '/home/nvidia/Desktop/snow-globe-mirror/screenshots'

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

async def click(c, x, y):
    await c.send("Input.dispatchMouseEvent", {"type": "mousePressed", "x": x, "y": y,
                                              "clickCount": 1, "button": "left"})
    await c.send("Input.dispatchMouseEvent", {"type": "mouseReleased", "x": x, "y": y,
                                              "clickCount": 1, "button": "left"})

async def cam(c, px, py, pz, tx, ty, tz):
    await c.eval(f"window.__mirror.camera.position.set({px},{py},{pz});"
                 f"window.__mirror.controls.target.set({tx},{ty},{tz});"
                 f"window.__mirror.controls.update(); 'ok'")

async def main():
    c = await CDP.connect(9333)
    await c.attach_page()
    await c.send("Page.bringToFront")

    # 01 default: night + light on + music off
    await c.nav(URL + '?cam=0,5.0,12.6,0,4.2,0&bloom=full')
    assert await boot(c)
    await c.drain(2.5)
    await c.screenshot(f'{SHOTS}/01-default-night-light.png')
    print('01 default')

    # 02 music on (real click on the toggle)
    rect = json.loads(await c.eval(
        "JSON.stringify(document.getElementById('music-sw').getBoundingClientRect())"))
    await click(c, int(rect['x'] + rect['width'] / 2), int(rect['y'] + rect['height'] / 2))
    await c.drain(1.5)
    await c.screenshot(f'{SHOTS}/02-music-on.png')
    print('02 music on')

    # 03 day mode
    await c.eval("window.__mirror.setNight(false); 'ok'")
    await c.drain(1.2)
    await c.screenshot(f'{SHOTS}/03-day-mode.png')
    print('03 day')

    # 04 night + light OFF (music still on — the independence story)
    await c.eval("window.__mirror.setNight(true); window.__mirror.setLightToggle(false); 'ok'")
    await c.drain(1.2)
    await c.screenshot(f'{SHOTS}/04-night-light-off.png')
    print('04 light off')

    # 05 swirl + sparkle burst (captured mid-burst)
    await c.eval("window.__mirror.setLightToggle(true); window.__mirror.shake(); 'ok'")
    await c.drain(0.35)
    await c.screenshot(f'{SHOTS}/05-swirl-burst.png')
    print('05 swirl')

    # 06 three-quarter
    await cam(c, 7.5, 6.2, 9.5, 0, 4.0, 0)
    await c.drain(1.2)
    await c.screenshot(f'{SHOTS}/06-three-quarter.png')
    print('06 3/4')

    # 07 base fronds + decorations close-up
    # Reframed (Jan 1 2027 gallery QA): the old rig (1.6,2.8,6.4 -> 0.1,1.7,1.6)
    # put the campfire's bloomed core — clipped BY DESIGN at close range — across
    # the TOP border as a featureless warm band: with the scene's 38° vertical
    # fov its top-edge ray lands at y~3.40 at the fire's depth, INSIDE the glow
    # sprite's bottom (3.315) — measured 704-805 warm-white px in the top-40
    # rows across old-rig captures (committed frame 704, 224 touching the
    # border row), flagged in two independent reads of the OLD frame. This rig's
    # top edge lands at y~2.7 at the fire's depth, so the core sits fully ABOVE
    # the frame and only bloom/diffusion spill (soft,
    # non-clipped) kisses the edge, while the tiers/bear/ornaments sit fully
    # framed above the UI bar. Gate: scripts/gallery_topband.py warm-white count
    # in the top-40 rows, mean of 6 captures <= 300 (measured 154 +/- 60, max
    # 210; committed defect frame 704) + full-res vision composition pass. Do not chase the
    # flipped full-frame vision verdict on this shot — see the DAILY.md
    # gallery QA note (the halo tail is geometrically irremovable at any pitch
    # that keeps the base above the UI bar; numbers arbitrate).
    await cam(c, 1.35, 2.55, 5.1, 0.1, 1.5, 1.8)
    await c.drain(1.2)
    await c.screenshot(f'{SHOTS}/07-base-fronds.png')
    print('07 base')

    # 08 campfire close-up (light on)
    await cam(c, 1.4, 4.2, 4.4, 0.1, 3.7, 0.8)
    await c.drain(2.5)
    await c.screenshot(f'{SHOTS}/08-campfire-closeup.png')
    print('08 fire')
    # 09: controls feature panel — wide view + DOM clip of the scene bottom
    # and the split LIGHT/MUSIC control bar (scene visible => not a black frame)
    import base64
    await cam(c, 0, 5.2, 12.8, 0, 4.2, 0)
    await c.drain(2.5)
    r09 = await c.send("Page.captureScreenshot", {
        "format": "png",
        "clip": {"x": 0, "y": 230, "width": 780, "height": 263, "scale": 2},
    })
    with open(f'{SHOTS}/09-toggles-closeup.png', 'wb') as f:
        f.write(base64.b64decode(r09["data"]))
    print('09 toggles')

    # 10 teddy hero close-up (GLB model with the product's red bow tie)
    await cam(c, 1.6, 2.6, 5.6, 0.33, 1.9, 3.02)
    await c.drain(1.2)
    await c.screenshot(f'{SHOTS}/10-teddy-hero.png')
    print('10 teddy')

    # 11 boy hero — product-photo hold pose: both arms bent, hands meeting
    # in front of the chest cradling a small dark sack (day8 fidelity fix).
    # Camera 7.3 units out so OrbitControls' minDistance=6.5 never clamps it.
    await cam(c, -3.9, 5.2, 5.6, 1.32, 4.2, 0.64)
    await c.drain(1.2)
    await c.screenshot(f'{SHOTS}/11-boy-hero.png')
    print('11 boy')

    # 12 help panel (day13 UX) — trusted click on the ❓ Help button, then a
    # full frame with the controls & shortcuts panel open (top right).
    # Taller viewport for this shot only: the panel needs ~450px of height to
    # show all rows without its scrollbar (real devices are all >= 650px;
    # the default 493px QA window would crop the last rows). try/finally so a
    # mid-block failure can never leave the override stuck on the shared
    # :9333 target (overrides survive Page.navigate and would resize every
    # shot of all subsequent runs).
    await c.send("Emulation.setDeviceMetricsOverride",
                 {"width": 780, "height": 760, "deviceScaleFactor": 1, "mobile": False})
    try:
        await c.drain(0.8)
        # day21 (R1-N5): resizes are coalesced into the render loop now —
        # assert the canvas actually reached the overridden size before the
        # shot, so a slow SwiftShader frame can never capture a stale-size
        # canvas (the DOM rect above is layout-sync and was never at risk).
        for _ in range(10):
            cw = await c.eval("window.__mirror.renderer.domElement.width")
            if cw == 780:
                break
            await c.drain(0.5)
        assert cw == 780, f"canvas width {cw} != 780 after metrics override"
        rect = json.loads(await c.eval(
            "JSON.stringify(document.getElementById('btn-help').getBoundingClientRect())"))
        await click(c, int(rect['x'] + rect['width'] / 2), int(rect['y'] + rect['height'] / 2))
        await c.drain(1.2)
        await c.screenshot(f'{SHOTS}/12-help-panel.png')
    finally:
        await c.send("Emulation.clearDeviceMetricsOverride")
    print('12 help')

    # 13 firelight glints (day15 charm) — base-decor close-up with every
    # flash pinned on via setGlintPeak (the sin^10 twinkle is time-driven, so
    # an unpinned capture would be a lottery). Close the help panel shot 12
    # left open first (trusted Escape — the panel must not cover the frame),
    # and restore the natural twinkle after the shot so the hook never leaks
    # into later runs.
    await c.send("Input.dispatchKeyEvent", {"type": "rawKeyDown", "key": "Escape",
                                            "code": "Escape", "windowsVirtualKeyCode": 27})
    await c.send("Input.dispatchKeyEvent", {"type": "keyUp", "key": "Escape",
                                            "code": "Escape", "windowsVirtualKeyCode": 27})
    await c.drain(0.5)
    await cam(c, 0.3, 4.3, 9.0, -0.5, 2.5, 2.3)
    await c.drain(1.2)
    await c.eval("window.__mirror.setGlintPeak(true); 'ok'")
    await c.drain(0.8)
    # day30: the glints also listen to the music box. Music has been ON since
    # shot 02, so the note-kicked shimmer floor is live here; poll briefly for
    # a strong kick so the capture SHOWS it rather than catching a between-
    # notes lull. Bounded + best-effort: if the kick never rises (music off /
    # blocked) we still capture — the shot stays a valid glint close-up.
    kick_hi = 0.0
    for _ in range(12):
        await c.drain(0.25)
        try:
            k = float(await c.eval("window.__mirror.glintKick") or 0)
        except Exception:
            k = 0.0
        if k > kick_hi:
            kick_hi = k
        if kick_hi > 0.35:
            break
    await c.screenshot(f'{SHOTS}/13-glints-closeup.png')
    await c.eval("window.__mirror.setGlintPeak(false); 'ok'")
    print(f'13 glints (kick peak during capture: {kick_hi:.2f})')

    # 14 keyboard focus ring (day16 a11y) — fresh nav (default boot state),
    # trusted Tab moves focus to the first control and the styled
    # :focus-visible gold ring paints. DOM-clip of the control bar (coords
    # computed from the live rect, so the shot is viewport-size robust) at
    # 2x so the 2px ring is legible. Pointer users never see this ring —
    # :focus-visible is keyboard/AT focus only.
    await c.nav(URL + '?cam=0,5.0,12.6,0,4.2,0&bloom=full')
    assert await boot(c)
    await c.drain(2.0)
    await c.send("Input.dispatchKeyEvent", {"type": "keyDown", "key": "Tab",
                                            "code": "Tab", "windowsVirtualKeyCode": 9})
    await c.send("Input.dispatchKeyEvent", {"type": "keyUp", "key": "Tab",
                                            "code": "Tab", "windowsVirtualKeyCode": 9})
    await c.drain(0.6)
    focused = await c.eval("(document.activeElement && document.activeElement.id) || '?'")
    # one eval → plain numbers (DOMRect accessors don't always survive
    # JSON.stringify; window.innerWidth is a bare int that json.loads rejects)
    geo = json.loads(await c.eval(
        "JSON.stringify((() => { const r = document.getElementById('controls')"
        ".getBoundingClientRect();"
        "return { x: r.x, y: r.y, w: r.width, h: r.height, vw: window.innerWidth }; })())"))
    x0 = max(0, int(geo['x']) - 12)
    y0 = max(0, int(geo['y']) - 12)
    cw = min(int(geo['w']) + 24, geo['vw'] - x0)
    ch = int(geo['h']) + 24
    r14 = await c.send("Page.captureScreenshot", {
        "format": "png",
        "clip": {"x": x0, "y": y0, "width": cw, "height": ch, "scale": 2},
    })
    with open(f'{SHOTS}/14-focus-ring.png', 'wb') as f:
        f.write(base64.b64decode(r14["data"]))
    print(f'14 focus ring (focused: {focused})')

    # 15 jingle-bell sway (day19 charm) — music ON (trusted click on the
    # toggle; the sway only exists while the music box actually sounds), then
    # a close-up of the bell pair. The sway phase is PINNED via setBellPhase
    # (1.122 s puts the slow sine near its peak — a visible ~3-5° tilt) so the
    # capture is deterministic instead of a phase lottery; the hook is reset
    # after the shot. The motion itself is proven numerically by
    # scripts/test_bell_sway.py. minDistance lift + damping off so the
    # close-up isn't clamped (same pattern as capture_boy.py).
    rect = json.loads(await c.eval(
        "JSON.stringify(document.getElementById('music-sw').getBoundingClientRect())"))
    await click(c, int(rect['x'] + rect['width'] / 2), int(rect['y'] + rect['height'] / 2))
    await c.drain(1.5)
    await c.eval("window.__mirror.controls.minDistance = 0;"
                 "window.__mirror.controls.enableDamping = false; 'ok'")
    await cam(c, 0.77, 3.05, 4.35, 0.77, 2.95, 2.37)
    await c.drain(1.0)
    await c.eval("window.__mirror.setBellPhase(1.122); 'ok'")
    await c.drain(0.6)
    sway = await c.eval("window.__mirror.bellSway")
    rz = await c.eval("window.__mirror.bells.rotation.z")
    # a failed music click would silently capture resting bells — gate on it
    assert sway and sway > 0.5, f"bell sway not active at capture (bellSway={sway})"
    await c.screenshot(f'{SHOTS}/15-bells-jingle.png')
    await c.eval("window.__mirror.setBellPhase(null); 'ok'")
    print(f'15 bells jingle (bellSway={sway}, rz={rz})')

    # 16 dome frost (day24 charm) — NATURAL mid-distance framing of the dome
    # glass (the user's view; the shimmer is always on because of the 0.30
    # floor — no peak pin, which would be the artificial all-26-at-max worst
    # case the visual gate documented as a residual). Camera ~8.3 u from the
    # target (outside the 6.5 minDistance clamp, and shot 15 already lifted it
    # to 0), looking across the upper glass where the frost band lives. The
    # behavior itself is proven numerically by scripts/test_frost.py.
    await cam(c, 2.4, 6.6, 8.2, 0, 5.2, 0.4)
    await c.drain(2.0)
    # Bounded poll instead of a single read: frostLevel eases at dt*2.2 with
    # dt clamped 0.05 (~20 frames to converge), and extreme SwiftShader load
    # could leave a single read below 0.9 (the test_snow_out day15/16 lesson).
    frostOp = 0.0
    for _ in range(12):
        frostOp = await c.eval("window.__mirror.frostLevel") or 0.0
        if frostOp > 0.9:
            break
        await c.drain(0.5)
    assert frostOp > 0.9, f"frost not lit at capture (frostLevel={frostOp})"
    await c.screenshot(f'{SHOTS}/16-frost-dome.png')
    print(f'16 frost dome (frostLevel={frostOp})')

asyncio.run(main())