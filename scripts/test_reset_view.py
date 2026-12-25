#!/usr/bin/env python3
"""Reset-view behavior test (day11). Phases:
 1. homeView hook == boot pose; move camera away; resetView() converges to home
 2. wheel input cancels an in-flight tween (camera stays away from home)
 3. trusted click on the 🎯 Reset button converges to home (real wiring)
 4. trusted 'r' keydown converges to home (real wiring)
 5. ?cam launch: homeView == the ?cam pose (capture happens AFTER ?cam parsing)
 6. zero console errors throughout.
"""
import asyncio, sys, json
sys.path.insert(0, '/home/nvidia/.hermes/profiles/snowglobe/skills/headless-visual-verification/scripts')
from cdp_driver import CDP

URL = 'http://localhost:8473/'
HOME_POS = (0, 5.0, 12.6)
HOME_TGT = (0, 3.9, 0)
TOL = 0.05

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

async def set_pose(c, px, py, pz, tx, ty, tz):
    await c.eval(f"window.__mirror.camera.position.set({px},{py},{pz});"
                 f"window.__mirror.controls.target.set({tx},{ty},{tz});"
                 f"window.__mirror.controls.update(); 'ok'")

async def probe(c):
    return json.loads(await c.eval("""(() => {
      const m = window.__mirror;
      const p = m.camera.position, t = m.controls.target;
      return JSON.stringify({
        pos: [+p.x.toFixed(3), +p.y.toFixed(3), +p.z.toFixed(3)],
        tgt: [+t.x.toFixed(3), +t.y.toFixed(3), +t.z.toFixed(3)],
        tween: m.resetTweenActive,
        home: { pos: m.homeView.pos.toArray().map(v=>+v.toFixed(3)),
                tgt: m.homeView.target.toArray().map(v=>+v.toFixed(3)) },
        errs: (window.__errs || []).length,
      });
    })()"""))

def dist(a, b):
    return ((a[0]-b[0])**2 + (a[1]-b[1])**2 + (a[2]-b[2])**2) ** 0.5

def converged(r, pos, tgt):
    return dist(r['pos'], pos) < TOL and dist(r['tgt'], tgt) < TOL

async def main():
    c = await CDP.connect(9333)
    await c.attach_page()
    await c.send("Page.bringToFront")

    # ---- Phase 1: home capture + convergence -------------------------------
    await c.nav(URL)
    if not await boot(c):
        print("FAIL: no boot"); return 1
    await c.drain(2.0)
    r = await probe(c)
    print("phase0 boot:", r)
    ok_home = (dist(r['home']['pos'], HOME_POS) < 0.001 and
               dist(r['home']['tgt'], HOME_TGT) < 0.001)
    # deterministic assertions: stop auto-rotate (same as the Spin button) and
    # disable damping (QA-rig tweak, as capture_boy.py un-clamps minDistance —
    # shipped defaults untouched). Damping residual from auto-rotate would
    # otherwise leave a ~0.07-unit settle offset after the tween.
    await c.eval("window.__mirror.controls.autoRotate = false;"
                 "window.__mirror.controls.enableDamping = false; 'ok'")
    await set_pose(c, 8, 9, -14, 2, 2, -2)
    await c.eval("window.__mirror.resetView(); 'ok'")
    await c.drain(3.0)
    r1 = await probe(c)
    print("phase1 (resetView converges):", r1)
    ok1 = ok_home and converged(r1, HOME_POS, HOME_TGT) and not r1['tween'] and r1['errs'] == 0

    # ---- Phase 2: wheel cancels an in-flight tween --------------------------
    await set_pose(c, -6, 6, -9, -1, 2.5, -1)
    await c.eval("window.__mirror.resetView(); 'ok'")
    await c.send("Input.dispatchMouseEvent", {"type": "mouseWheel", "x": 390, "y": 250,
                                              "deltaX": 0, "deltaY": -120})
    await c.drain(2.0)
    r2 = await probe(c)
    print("phase2 (wheel cancels):", r2)
    ok2 = (not r2['tween']) and dist(r2['pos'], HOME_POS) > 1.5 and r2['errs'] == 0

    # ---- Phase 3: trusted click on the Reset button -------------------------
    await set_pose(c, 10, 7, 6, 1, 3, 0.5)
    rect = json.loads(await c.eval(
        "JSON.stringify(document.getElementById('btn-reset').getBoundingClientRect())"))
    await c.send("Input.dispatchMouseEvent", {"type": "mousePressed",
        "x": int(rect['x'] + rect['width']/2), "y": int(rect['y'] + rect['height']/2),
        "clickCount": 1, "button": "left"})
    await c.send("Input.dispatchMouseEvent", {"type": "mouseReleased",
        "x": int(rect['x'] + rect['width']/2), "y": int(rect['y'] + rect['height']/2),
        "clickCount": 1, "button": "left"})
    await c.drain(3.0)
    r3 = await probe(c)
    print("phase3 (button click):", r3)
    ok3 = converged(r3, HOME_POS, HOME_TGT) and not r3['tween'] and r3['errs'] == 0

    # ---- Phase 4: trusted 'r' keydown ---------------------------------------
    await set_pose(c, -9, 8, 5, -1, 2, 1)
    for t in ("keyDown", "keyUp"):
        await c.send("Input.dispatchKeyEvent", {"type": t, "key": "r", "code": "KeyR",
            "windowsVirtualKeyCode": 82, "nativeVirtualKeyCode": 82})
    await c.drain(3.0)
    r4 = await probe(c)
    print("phase4 (r key):", r4)
    ok4 = converged(r4, HOME_POS, HOME_TGT) and not r4['tween'] and r4['errs'] == 0

    # ---- Phase 5: ?cam launch homes to the ?cam pose ------------------------
    await c.nav(URL + '?cam=4,7,8,0,3.9,0')
    if not await boot(c):
        print("FAIL: no boot (?cam)"); return 1
    await c.drain(2.0)
    r5a = await probe(c)
    cam_pose, cam_tgt = (4, 7, 8), (0, 3.9, 0)
    ok_home5 = (dist(r5a['home']['pos'], cam_pose) < 0.001 and
                dist(r5a['home']['tgt'], cam_tgt) < 0.001)
    await c.eval("window.__mirror.controls.autoRotate = false; 'ok'")
    await set_pose(c, 9, 5, -8, 1, 2, -1)
    await c.eval("window.__mirror.resetView(); 'ok'")
    await c.drain(3.0)
    r5 = await probe(c)
    print("phase5 (?cam home):", r5)
    ok5 = ok_home5 and converged(r5, cam_pose, cam_tgt) and r5['errs'] == 0

    verdict = "PASS" if (ok1 and ok2 and ok3 and ok4 and ok5) else "FAIL"
    print("VERDICT:", verdict)
    return 0 if verdict == "PASS" else 1

if __name__ == '__main__':
    sys.exit(asyncio.run(main()))