#!/usr/bin/env python3
"""Arrow-key camera-orbit test (day23, UX). Phases:
 1. fresh load -> trusted ArrowLeft x3 (key-repeat style, no keyup between)
    rotates the camera: theta decreases ~3x ARROW_ORBIT (0.06 rad), radius and
    phi unchanged, globe NOT shaken (wobble ~0), zero errors
 2. trusted ArrowRight x3 returns theta to the start pose
 3. trusted ArrowUp raises the camera (phi down); ArrowDown x40 clamps phi at
    controls.maxPolarAngle (1.52) — the camera can never go under the table
 4. an in-flight reset glide is cancelled by an arrow key (user input wins)
 5. panel guard: with the help panel open and focus inside it, arrows scroll
    the panel — the camera pose must NOT move; Escape closes the panel
 6. the help panel documents the new keys (DOM text check)
 7. zero console errors throughout.
Determinism: autoRotate + damping are disabled via eval for the QA rig (same
pattern as test_reset_view.py) — shipped defaults untouched. All key events
are REAL trusted CDP input (debug-hook-masked-wiring rule).
"""
import asyncio, sys, json, math
sys.path.insert(0, '/home/nvidia/.hermes/profiles/snowglobe/skills/headless-visual-verification/scripts')
from cdp_driver import CDP

URL = 'http://localhost:8473/'
ARROW_ORBIT = 0.06          # rad per keydown — keep in sync with main.js
MAX_POLAR = 1.52            # controls.maxPolarAngle
TOL = 0.012                 # theta tolerance after 3 presses (20% of the 0.06 per-press step)

VK = {'ArrowLeft': 37, 'ArrowUp': 38, 'ArrowRight': 39, 'ArrowDown': 40}
# NOTE: keep MAX_POLAR in sync with controls.maxPolarAngle in main.js
# (the clamp phase asserts the camera stops exactly there).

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

async def probe(c):
    return json.loads(await c.eval("""(() => {
      const m = window.__mirror;
      const p = m.camera.position, t = m.controls.target;
      const ox = p.x - t.x, oy = p.y - t.y, oz = p.z - t.z;
      const r = Math.hypot(ox, oy, oz);
      return JSON.stringify({
        pos: [+p.x.toFixed(4), +p.y.toFixed(4), +p.z.toFixed(4)],
        theta: Math.atan2(ox, oz),
        phi: Math.acos(Math.max(-1, Math.min(1, oy / r))),
        r,
        tween: m.resetTweenActive,
        wob: [m.wobble.x, m.wobble.z],
        errs: (window.__errs || []).length,
      });
    })()"""))

def ang_diff(a, b):
    d = (a - b + math.pi) % (2 * math.pi) - math.pi
    return d

async def key(c, k, repeat=1):
    """Trusted key events; repeat>1 sends extra keyDowns with no keyUp
    between them (OS key-repeat pattern)."""
    vk = VK[k]
    for i in range(repeat):
        await c.send("Input.dispatchKeyEvent", {"type": "keyDown", "key": k,
            "code": k, "windowsVirtualKeyCode": vk, "nativeVirtualKeyCode": vk,
            "autoRepeat": i > 0})
    await c.send("Input.dispatchKeyEvent", {"type": "keyUp", "key": k,
        "code": k, "windowsVirtualKeyCode": vk, "nativeVirtualKeyCode": vk})

async def main():
    c = await CDP.connect(9333)
    await c.attach_page()
    await c.send("Page.bringToFront")

    await c.nav(URL)
    if not await boot(c):
        print("FAIL: no boot"); return 1
    await c.drain(2.0)
    # QA-rig determinism (shipped defaults untouched): stop auto-rotate and
    # damping so a single keydown lands an exact, measurable rotation.
    await c.eval("window.__mirror.controls.autoRotate = false;"
                 "window.__mirror.controls.enableDamping = false; 'ok'")
    await c.drain(0.5)

    # ---- Phase 1: ArrowLeft x3 rotates the camera ---------------------------
    p0 = await probe(c)
    await key(c, 'ArrowLeft', repeat=3)
    await c.drain(1.0)
    p1 = await probe(c)
    d_theta = ang_diff(p1['theta'], p0['theta'])
    print("phase0 boot:", p0)
    print("phase1 (ArrowLeft x3):", p1, "d_theta:", round(d_theta, 4))
    ok1 = (abs(d_theta - (-3 * ARROW_ORBIT)) < TOL
           and abs(p1['r'] - p0['r']) < 1e-3
           and abs(p1['phi'] - p0['phi']) < 1e-3
           and abs(p1['wob'][0]) < 1e-6 and abs(p1['wob'][1]) < 1e-6
           and p1['errs'] == 0)

    # ---- Phase 2: ArrowRight x3 returns home --------------------------------
    await key(c, 'ArrowRight', repeat=3)
    await c.drain(1.0)
    p2 = await probe(c)
    d_back = ang_diff(p2['theta'], p0['theta'])
    print("phase2 (ArrowRight x3):", p2, "d_theta vs start:", round(d_back, 4))
    ok2 = abs(d_back) < TOL and abs(p2['phi'] - p0['phi']) < 1e-3 and p2['errs'] == 0

    # ---- Phase 3: vertical tilt + maxPolarAngle clamp -----------------------
    await key(c, 'ArrowUp', repeat=2)
    await c.drain(0.8)
    p3 = await probe(c)
    d_phi_up = p3['phi'] - p2['phi']
    for _ in range(8):
        await key(c, 'ArrowDown', repeat=5)
    await c.drain(1.0)
    p4 = await probe(c)
    print("phase3a (ArrowUp x2):", p3, "d_phi:", round(d_phi_up, 4))
    print("phase3b (ArrowDown x40):", p4)
    ok3 = (abs(d_phi_up - (-2 * ARROW_ORBIT)) < TOL   # camera rose ~2 steps
           and abs(p4['phi'] - MAX_POLAR) < 0.005  # clamped, never below
           and p4['pos'][1] > 0                  # above the table
           and p3['errs'] == 0 and p4['errs'] == 0)

    # ---- Phase 4: arrow cancels an in-flight reset glide --------------------
    await c.eval("window.__mirror.resetView(); 'ok'")
    await c.drain(0.1)
    t_on = await c.eval("!!window.__mirror.resetTweenActive")
    await key(c, 'ArrowLeft')
    await c.drain(0.4)
    t_off = await c.eval("!!window.__mirror.resetTweenActive")
    print("phase4 (tween cancel): before:", t_on, "after:", t_off)
    ok4 = t_on and not t_off

    # ---- Phase 5: panel guard — arrows belong to an open, focused panel -----
    await c.send("Input.dispatchKeyEvent", {"type": "keyDown", "key": "?",
        "code": "Slash", "windowsVirtualKeyCode": 191, "nativeVirtualKeyCode": 191,
        "modifiers": 8})
    await c.send("Input.dispatchKeyEvent", {"type": "keyUp", "key": "?",
        "code": "Slash", "windowsVirtualKeyCode": 191, "nativeVirtualKeyCode": 191,
        "modifiers": 8})
    await c.drain(0.8)
    panel_open = await c.eval("document.getElementById('helppanel').classList.contains('show')")
    p5a = await probe(c)
    # focus inside the panel (the ✕ close button), then arrow -> must NOT move
    await c.eval("document.querySelector('#helppanel .close').focus(); 'ok'")
    await c.drain(0.2)
    await key(c, 'ArrowLeft', repeat=3)
    await c.drain(0.8)
    p5b = await probe(c)
    d_panel = ang_diff(p5b['theta'], p5a['theta'])
    # Escape closes the panel; arrows orbit again afterwards
    await c.send("Input.dispatchKeyEvent", {"type": "keyDown", "key": "Escape",
        "code": "Escape", "windowsVirtualKeyCode": 27, "nativeVirtualKeyCode": 27})
    await c.send("Input.dispatchKeyEvent", {"type": "keyUp", "key": "Escape",
        "code": "Escape", "windowsVirtualKeyCode": 27, "nativeVirtualKeyCode": 27})
    await c.drain(0.5)
    await key(c, 'ArrowLeft', repeat=2)
    await c.drain(0.8)
    p5c = await probe(c)
    d_after = ang_diff(p5c['theta'], p5b['theta'])
    print("phase5 (panel guard): open:", panel_open,
          "d_theta in panel:", round(d_panel, 5),
          "d_theta after close:", round(d_after, 4))
    ok5 = (panel_open and abs(d_panel) < 1e-6
           and abs(d_after - (-2 * ARROW_ORBIT)) < TOL)

    # ---- Phase 6: help panel documents the keys -----------------------------
    help_txt = await c.eval("document.getElementById('helppanel').textContent")
    ok6 = 'orbit the globe (keyboard)' in help_txt
    print("phase6 (help text):", ok6)

    # ---- Phase 7: zero console errors across EVERY probe ---------------------
    ok7 = all(p['errs'] == 0 for p in (p0, p1, p2, p3, p4, p5a, p5b, p5c))
    print("phase7 (zero errors):", ok7)

    verdict = "PASS" if (ok1 and ok2 and ok3 and ok4 and ok5 and ok6 and ok7) else "FAIL"
    print("VERDICT:", verdict)
    return 0 if verdict == "PASS" else 1

if __name__ == '__main__':
    sys.exit(asyncio.run(main()))