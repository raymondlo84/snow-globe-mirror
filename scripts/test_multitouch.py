#!/usr/bin/env python3
"""day29 multi-touch tap robustness test — REAL CDP touch input only.

Synthetic PointerEvents cannot prove pointer-capture behavior (they are not
active pointers), so every gesture below goes through Input.dispatchTouchEvent /
dispatchMouseEvent (trusted, real pointer bookkeeping).

Why this exists (both reproduced on the day28 build with real touch input):
  A. JANK-EATEN TAP — the 450 ms tap window was measured with
     performance.now() at HANDLER-run time. Under frame jank (software GL,
     low-end phones) a delayed pointerup blows the window and legitimate taps
     vanish. Repro: touchStart(ts=T) + 1.5 s real gap + touchEnd(ts=T) ->
     input-time delta 0 ms, handler-time delta ~1500 ms -> day28 ate the tap
     (shakeEnergy 0). day29 measures e.timeStamp (input time).
     RED/GREEN PROVEN: day28 EATEN -> day29 REGISTERED (phase 3 is the
     discriminating gate; re-verified via scratch/redgreen.py).
  B. ORBITCONTROLS r169 CAPTURE ASYMMETRY — onPointerDown captures ONLY the
     first pointer (_pointers.length===0), but onPointerUp releases
     event.pointerId when the count hits 0: a two-finger pinch releases a
     pointer that was never explicitly captured. MEASURED HONESTY: Chrome 159
     masks this with implicit touch-pointer capture (day28 pinch: both
     pointers captured, zero errors, clean state) — so phase 4a is an
     INVARIANT/regression guard (every pointer that went down must be
     captured), not a day28 discriminator. The fix removes the dependence on
     implicit-capture behavior entirely (any engine), matching the proven
     lantern-snow-globe pattern.
  C. PINCH MUST NEVER SHAKE — each finger lift of a two-finger gesture would
     otherwise read as a tap; day29's single-pointer guard makes that
     structurally impossible (phase 4b).

Phases:
 1. fresh load            -> booted, shakeCount 0, zero errors
 2. fast tap (input delta 80 ms)
                         -> shakeCount +1 (window happy path; explicit
                             stamps because CDP default-ts dispatch adds
                             ~400 ms latency under SwiftShader — measured)
 3. JANK tap (ts=T, 1.5 s real gap, ts=T; input delta 0 ms)
                         -> shakeCount +1   [day28 build: EATEN — the
                             regression gate for the eaten tap, red/green
                             proven]
 4. two-finger pinch      -> mid-gesture hasPointerCapture TRUE for BOTH
                             pointer ids (invariant: every pointer that went
                             down is captured — Chrome masks the r169
                             asymmetry via implicit capture, so this is a
                             guard, not a day28 discriminator); after:
                             shakeCount unchanged (a pinch NEVER shakes),
                             zero errors, controls.state NONE, _pointers
                             empty (cleanup ran)
 5. tap after pinch       -> shakeCount +1 (pointer bookkeeping recovered)
 6. single-finger drag    -> shakeCount unchanged (>7 px drag never shakes)
 6b. pointercancel recovery -> a cancelled touch leaves no latched
                             bookkeeping; the next tap still registers
 7. mouse drag (autoRotate + damping off) -> theta moved (orbit alive after
                             the pinch; no stale listeners/state)
 7b. zero errors on the gesture page (phases 2-7 — read BEFORE phase 8
                             navigates away, or errors here slip past)
 8. ?lite=1 reload        -> boots clean, zero errors (both paths intact)
 9. zero errors on the final reload + banner hidden
Exit 0 only if every phase passes.

CDP timestamp note: Input.dispatchTouchEvent's timestamp param is in SECONDS
(measured: e.timeStamp = param*1000 ms), so tap phases use time.time() +/-
fractional seconds for deterministic input-time deltas.
"""
import asyncio, sys, time
sys.path.insert(0, '/home/nvidia/.hermes/profiles/snowglobe/skills/headless-visual-verification/scripts')
from cdp_driver import CDP

PORT = 9333
URL = 'http://localhost:8473/'
RESULTS = []

def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok), detail))
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"   [{detail}]" if detail else ""))

async def boot(c, timeout_s=20):
    for _ in range(int(timeout_s / 0.5)):
        await c.drain(0.5)
        try:
            if await c.eval("!!(window.__mirror && window.__mirror.booted)"):
                return True
        except Exception:
            pass
    return False

# Records the REAL Chrome-assigned pointerIds (the touchPoints "id" field is
# source tracking, not the pointerId) so the capture assertion checks the
# actual pointers.
RECORDER = """(() => {
  window.__mt = { downs: [], ups: [] };
  const cv = document.getElementById('scene');
  cv.addEventListener('pointerdown', (e) => { window.__mt.downs.push(e.pointerId); }, true);
  cv.addEventListener('pointerup',   (e) => { window.__mt.ups.push(e.pointerId); }, true);
  return 'ok';
})()"""

async def shake_count(c):
    return await c.eval("window.__mirror.shakeCount")

async def wait_shake(c, n0, timeout_s=3.0, interval=0.15):
    """Poll shakeCount until it moves past n0 (or the deadline). A FIXED drain
    before reading can false-fail on a loaded rig where the pointerup handler
    lands late (R2-M3); polling with a deadline is rig-independent."""
    deadline = time.time() + timeout_s
    while time.time() < deadline:
        if await shake_count(c) > n0:
            return True
        await c.drain(interval)
    return False

async def errs(c):
    return await c.eval("JSON.stringify({errs:(window.__errs||[]).slice(0,6),"
                        "count:window.__errCount||0,banner:document.getElementById('err').className})")

async def main():
    c = await CDP.connect(PORT)
    await c.attach_page()
    await c.send("Page.bringToFront")
    await c.send("Network.setCacheDisabled", {"cacheDisabled": True})
    await c.nav(URL + '?cb=' + str(int(time.time())))
    ok = await boot(c)
    check("1 fresh load boots", ok, "booted=" + str(ok))
    if not ok:
        print("BOOT FAILED — aborting"); await c.close(); sys.exit(1)
    await c.eval(RECORDER)
    await c.drain(0.5)
    check("1b boot state clean", (await shake_count(c)) == 0 and
          (await c.eval("(window.__errs||[]).length")) == 0,
          f"shakeCount={await shake_count(c)}")

    # --- 2. fast tap registers (input-time delta 80 ms, well under 450 ms) ---
    # Explicit input-time stamps on purpose: under SwiftShader, CDP input
    # dispatch adds ~400 ms of latency, so a DEFAULT-ts "fast" tap lands
    # ~480 ms apart in input time and is correctly rejected by the window
    # (measured: down ts=3080.7 / up ts=3559.8 -> 479 ms). That is a harness
    # artifact, not a code bug — on a real device a fast tap's input-time
    # delta is ~50-150 ms. The default-ts REAL dispatch path is covered by
    # phases 4/6/7 (pinch/drag/mouse). Here we gate the window's happy path
    # deterministically, exactly like a real fast tap's input timestamps.
    n0 = await shake_count(c)
    # CDP dispatchTouchEvent timestamp is in SECONDS (measured: e.timeStamp =
    # param*1000 ms), so +0.08 -> an 80 ms input-time delta like a real tap.
    t_fast = time.time()
    await c.send("Input.dispatchTouchEvent", {"type": "touchStart",
        "touchPoints": [{"x": 390, "y": 300}], "timestamp": t_fast})
    await asyncio.sleep(0.08)
    await c.send("Input.dispatchTouchEvent", {"type": "touchEnd",
        "touchPoints": [], "timestamp": t_fast + 0.08})
    got = await wait_shake(c, n0)
    n1 = await shake_count(c)
    check("2 fast tap registers (input-time window)", got and n1 == n0 + 1,
          f"shakeCount {n0}->{n1} (input delta 80ms < 450ms)")

    # --- 3. JANK tap: identical input timestamps, 1.5 s REAL gap ---
    # day28 build: handler-time window (~1500 ms) > 450 ms -> tap EATEN.
    # day29: input-time delta 0 ms -> registers.
    n0 = await shake_count(c)
    t0 = time.time()  # seconds; identical stamps -> 0 ms input-time delta (jank case)
    await c.send("Input.dispatchTouchEvent", {"type": "touchStart",
        "touchPoints": [{"x": 390, "y": 300}], "timestamp": t0})
    await asyncio.sleep(1.5)
    await c.send("Input.dispatchTouchEvent", {"type": "touchEnd",
        "touchPoints": [], "timestamp": t0})
    got = await wait_shake(c, n0)
    n1 = await shake_count(c)
    check("3 jank tap registers (input-time window)", got and n1 == n0 + 1,
          f"shakeCount {n0}->{n1} (day28 build stays at {n0})")

    # --- 4. two-finger pinch: capture symmetry + never shakes + clean state ---
    n0 = await shake_count(c)
    await c.eval("window.__mt = {downs:[],ups:[]}; 'ok'")
    await c.send("Input.dispatchTouchEvent", {"type": "touchStart",
        "touchPoints": [{"x": 340, "y": 280, "id": 1}]})
    await c.drain(0.15)
    await c.send("Input.dispatchTouchEvent", {"type": "touchStart",
        "touchPoints": [{"x": 340, "y": 280, "id": 1}, {"x": 440, "y": 280, "id": 2}]})
    await c.drain(0.15)
    # R2-M4: bounded poll for BOTH pointerdowns instead of a fixed drain —
    # on a loaded rig the second dispatch can land after a fixed wait.
    for _ in range(20):
        if await c.eval("window.__mt.downs.length") >= 2:
            break
        await c.drain(0.1)
    # MID-GESTURE: every pointer that went down must be captured (the r169
    # asymmetry leaves the 2nd uncaptured -> strict engines throw on release).
    cap = await c.eval("""(() => {
      const cv = document.getElementById('scene');
      const ids = window.__mt.downs;
      return JSON.stringify({n: ids.length, caps: ids.map(id => cv.hasPointerCapture(id))});
    })()""")
    import json as _json
    capd = _json.loads(cap)
    both_captured = capd["n"] == 2 and all(capd["caps"])
    check("4a pinch: BOTH pointers captured mid-gesture", both_captured,
          f"downs={capd['n']} captured={capd['caps']} (invariant guard; "
          f"Chrome masks the r169 asymmetry via implicit capture)")
    for i in range(3):
        await c.send("Input.dispatchTouchEvent", {"type": "touchMove",
            "touchPoints": [{"x": 340 - 12 * (i + 1), "y": 280, "id": 1},
                            {"x": 440 + 12 * (i + 1), "y": 280, "id": 2}]})
        await c.drain(0.08)
    await c.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
    await c.drain(0.6)
    n1 = await shake_count(c)
    st = await c.eval("JSON.stringify({state:window.__mirror.controls.state,"
                      "ptrs:(window.__mirror.controls._pointers||[]).length,"
                      "ups:window.__mt.ups.length})")
    import json as _j
    std = _j.loads(st)
    e = _j.loads(await errs(c))
    check("4b pinch never shakes", n1 == n0, f"shakeCount {n0}->{n1}")
    check("4c pinch: zero errors + OrbitControls cleanup ran",
          e["count"] == 0 and std["state"] == -1 and std["ptrs"] == 0 and std["ups"] == 2,
          f"errs={e['count']} state={std['state']} ptrs={std['ptrs']} ups={std['ups']}")

    # --- 5. tap after pinch: bookkeeping fully recovered ---
    await asyncio.sleep(0.4)   # let the 350 ms shake cooldown expire
    n0 = await shake_count(c)
    # explicit input-time stamps (seconds): robust against CDP dispatch
    # latency, which under SwiftShader would push a default-ts tap past the
    # 450 ms window for the wrong reason (this phase tests bookkeeping).
    t5 = time.time()
    await c.send("Input.dispatchTouchEvent", {"type": "touchStart",
        "touchPoints": [{"x": 390, "y": 300}], "timestamp": t5})
    await asyncio.sleep(0.08)
    await c.send("Input.dispatchTouchEvent", {"type": "touchEnd",
        "touchPoints": [], "timestamp": t5 + 0.08})
    got = await wait_shake(c, n0)
    n1 = await shake_count(c)
    check("5 tap after pinch registers", got and n1 == n0 + 1, f"shakeCount {n0}->{n1}")

    # --- 6. single-finger drag never shakes ---
    n0 = await shake_count(c)
    await c.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": 390, "y": 300}]})
    await c.drain(0.1)
    await c.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": 480, "y": 330}]})
    await c.drain(0.1)
    await c.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
    await c.drain(0.4)
    n1 = await shake_count(c)
    check("6 single-finger drag does not shake", n1 == n0, f"shakeCount {n0}->{n1}")

    # --- 6b. pointercancel recovery (day29 listener): a cancelled touch must
    # not leave the bookkeeping latched — the next tap still registers. ---
    await c.send("Input.dispatchTouchEvent", {"type": "touchStart",
        "touchPoints": [{"x": 390, "y": 300}]})
    await c.drain(0.1)
    await c.send("Input.dispatchTouchEvent", {"type": "touchCancel", "touchPoints": []})
    await c.drain(0.2)
    await asyncio.sleep(0.4)   # shake cooldown
    n0 = await shake_count(c)
    t6b = time.time()
    await c.send("Input.dispatchTouchEvent", {"type": "touchStart",
        "touchPoints": [{"x": 390, "y": 300}], "timestamp": t6b})
    await asyncio.sleep(0.08)
    await c.send("Input.dispatchTouchEvent", {"type": "touchEnd",
        "touchPoints": [], "timestamp": t6b + 0.08})
    got = await wait_shake(c, n0)
    n1 = await shake_count(c)
    check("6b tap after pointercancel registers", got and n1 == n0 + 1,
          f"shakeCount {n0}->{n1}")

    # --- 7. mouse drag orbits after the pinch (no stale state) ---
    await c.eval("window.__mirror.controls.autoRotate=false;"
                 "window.__mirror.controls.enableDamping=false; 'ok'")
    th0 = await c.eval("window.__mirror.controls.getAzimuthalAngle()")
    await c.send("Input.dispatchMouseEvent", {"type": "mousePressed",
        "x": 390, "y": 280, "button": "left", "clickCount": 1})
    await c.send("Input.dispatchMouseEvent", {"type": "mouseMoved",
        "x": 500, "y": 280, "button": "left"})
    await c.send("Input.dispatchMouseEvent", {"type": "mouseReleased",
        "x": 500, "y": 280, "button": "left", "clickCount": 1})
    await c.drain(0.5)
    th1 = await c.eval("window.__mirror.controls.getAzimuthalAngle()")
    check("7 mouse drag orbits after pinch", abs(th1 - th0) > 1e-3,
          f"theta delta {th1 - th0:+.4f} rad")

    # --- 7b. zero errors on the gesture page (phases 2-7 ran here; MUST be
    # read BEFORE phase 8 navigates away — errors here would otherwise slip
    # past the reload gates) ---
    e_first = _j.loads(await errs(c))
    check("7b zero errors on the gesture page (phases 2-7)",
          e_first["count"] == 0 and "show" not in e_first["banner"],
          f"errs={e_first['count']} banner='{e_first['banner']}'")

    # --- 8. ?lite=1 path still boots clean ---
    await c.nav(URL + '?lite=1&cb=' + str(int(time.time())))
    ok8 = await boot(c)
    e8 = _j.loads(await errs(c)) if ok8 else {"count": -1, "errs": ["not booted"]}
    check("8 ?lite=1 boots clean", ok8 and e8["count"] == 0, f"booted={ok8} errs={e8['count']}")

    # --- 9. final reload error gate ---
    await c.nav(URL + '?cb=' + str(int(time.time() + 1)))
    ok9 = await boot(c)
    e9 = _j.loads(await errs(c))
    check("9 zero errors on the final reload", ok9 and e9["count"] == 0 and "show" not in e9["banner"],
          f"booted={ok9} errs={e9['count']} banner='{e9['banner']}'")

    fails = [r for r in RESULTS if not r[1]]
    print(f"\n{len(RESULTS) - len(fails)}/{len(RESULTS)} checks passed")
    await c.close()
    sys.exit(1 if fails else 0)

asyncio.run(main())
