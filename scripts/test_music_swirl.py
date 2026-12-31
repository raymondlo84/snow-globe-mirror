#!/usr/bin/env python3
"""Test the music-reactive swirl (day26) with REAL trusted clicks.

Phase 1: fresh load -> music OFF, musicSwirl === 0, glitterKick === 0,
         glitterBright === 0.85 EXACT (rest state is the tuned base)
Phase 2: trusted music-toggle click -> ctx running; musicSwirl eases to ~1;
         ORBIT PROOF: per-frame glitter angle delta measured in an OFF window
         BEFORE the ON window and an OFF window AFTER it; the ON window sits
         between them. The particle population drifts faster over time
         (differential rotation: respawns enter at the dome top, small radius
         -> fast omega), so the ratio uses the GEOMETRIC MEAN of the two OFF
         medians as the population-age-matched baseline (drift is monotonic
         in time; the endpoints' midpoint estimates the ON window's age).
         Expected lift: swirlBoost 1 -> 1+0.35*musicSwirl ~ 1.34.
         Also: glitterKick oscillates with the notes and glitterBright stays
         in [0.85, 1.071] (sub-bloom cap: 0.85 + 1*0.22 < 1.25 threshold)
Phase 3: trusted toggle click again -> musicSwirl decays to EXACT 0,
         glitterKick === 0, glitterBright === 0.85 EXACT
Phase 4: zero errors throughout
"""
import asyncio, sys, json
sys.path.insert(0, '/home/nvidia/.hermes/profiles/snowglobe/skills/headless-visual-verification/scripts')
from cdp_driver import CDP

URL = 'http://localhost:8473/'

STATE_JS = """JSON.stringify({
  ctx: window.__mirror.music.ctx ? window.__mirror.music.ctx.state : 'none',
  playing: window.__mirror.music.playing,
  musicOn: window.__mirror.state.musicOn,
  swirl: window.__mirror.musicSwirl,
  kick: window.__mirror.glitterKick,
  bright: window.__mirror.glitterBright,
  frames: window.__mirror.frameCount,
  errs: (window.__errs || []).length,
})"""

# Snapshot the glitter angle array + frame count into page globals.
SNAP_JS = """(() => {
  const g = window.__mirror.glitter;
  window.__swirlPrev = Float32Array.from(g.angle);
  window.__swirlFrames = window.__mirror.frameCount;
  return 'ok';
})()"""

# Median per-frame angle delta over the window since the snapshot.
# Per-frame normalization matters: the angle accumulates ~0.02 rad/frame, so
# the WINDOW delta is ~0.4 rad — filtering the raw window delta would discard
# nearly everything (measured: 20/3800 survived a 0.2 window filter).
# Per-frame, legit omega*dt <= 0.97*0.05 ~ 0.05 rad; respawned particles get
# a fresh random angle (jump up to 2pi, ~3% of the population) — the
# |x| < 0.15 filter drops most of them and the MEDIAN is immune to the rest.
RATE_JS = """(() => {
  const g = window.__mirror.glitter;
  const a = g.angle, prev = window.__swirlPrev;
  const df = window.__mirror.frameCount - window.__swirlFrames;
  if (!prev || df <= 0) return JSON.stringify({ err: 'no window', df: df });
  const d = [];
  for (let i = 0; i < a.length; i++) {
    const x = (a[i] - prev[i]) / df;
    if (Math.abs(x) < 0.15) d.push(x);
  }
  d.sort((p, q) => p - q);
  const med = d.length ? d[Math.floor(d.length / 2)] : 0;
  return JSON.stringify({ df: df, cnt: d.length, med: med });
})()"""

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
    await c.send("Input.dispatchMouseEvent", {
        "type": "mousePressed", "x": x, "y": y, "clickCount": 1, "button": "left"})
    await c.send("Input.dispatchMouseEvent", {
        "type": "mouseReleased", "x": x, "y": y, "clickCount": 1, "button": "left"})

async def clickEl(c, sel):
    rect = json.loads(await c.eval(
        f"JSON.stringify(document.getElementById('{sel}').getBoundingClientRect())"))
    await click(c, int(rect['x'] + rect['width'] / 2),
                int(rect['y'] + rect['height'] / 2))

async def wait_swirl(c, want, timeout_s=60.0):
    """Poll musicSwirl until it converges to `want` ('up' -> >=0.98, 'zero' -> ==0).
    The sim clock runs slow under SwiftShader (dt clamped), so poll instead of
    fixed drains (day16/day19 pattern)."""
    v = -1.0
    for _ in range(int(timeout_s / 0.5)):
        await c.drain(0.5)
        v = await c.eval("window.__mirror.musicSwirl")
        v = float(v) if v is not None else -1.0
        if want == 'up' and v >= 0.98:
            return v
        if want == 'zero' and v == 0.0:
            return v
    return v

async def measure_rate(c, seconds=3.0):
    await c.eval(SNAP_JS)
    await c.drain(seconds)
    return json.loads(await c.eval(RATE_JS))

async def main():
    tid = None
    c = None
    try:
        c = await CDP.connect(9333)
        tid = await c.attach_page()
        await c.send("Page.bringToFront")
        await c.nav(URL + '?cam=0,5.0,12.6,0,4.2,0')
        print("boot:", await boot(c))
        await c.drain(2.0)
        s1 = await c.eval(STATE_JS)
        print("phase1 fresh load: ", s1)

        # --- OFF window 1 (early population) ---
        r_off1 = await measure_rate(c, 3.0)
        print(f"phase2 rate OFF1:  {r_off1}")

        # --- music ON: swirl eases up, then measure the lift ---
        await clickEl(c, 'music-sw')
        await c.drain(1.5)
        s2 = await c.eval(STATE_JS)
        print("phase2 music on:   ", s2)
        v_up = await wait_swirl(c, 'up')
        print(f"phase2 swirl converged up: {v_up}")
        r_on = await measure_rate(c, 3.0)
        print(f"phase2 rate ON:    {r_on}")

        # kick oscillation + brightness window (notes are firing)
        k_lo, k_hi, b_lo, b_hi = 9, -9, 9, -9
        for _ in range(10):
            await c.drain(0.25)
            d = json.loads(await c.eval(
                "JSON.stringify({k: window.__mirror.glitterKick, "
                "b: window.__mirror.glitterBright})"))
            k_lo, k_hi = min(k_lo, d['k']), max(k_hi, d['k'])
            b_lo, b_hi = min(b_lo, d['b']), max(b_hi, d['b'])
        print(f"phase2 kick samples: min={k_lo:.4f} max={k_hi:.4f} | "
              f"bright min={b_lo:.4f} max={b_hi:.4f}")

        # --- music OFF: exact rest, then OFF window 2 (late population) ---
        await clickEl(c, 'music-sw')
        await c.drain(1.0)
        s3 = await c.eval(STATE_JS)
        print("phase3 music off:  ", s3)
        v_zero = await wait_swirl(c, 'zero')
        s4 = await c.eval(STATE_JS)
        print(f"phase3 settled:    {s4} (converged={v_zero == 0.0})")
        r_off2 = await measure_rate(c, 3.0)
        print(f"phase3 rate OFF2:  {r_off2}")

        d1, d2, d3, d4 = (json.loads(s1), json.loads(s2), json.loads(s3), json.loads(s4))
        # population-age-matched baseline: geometric mean of the two OFF
        # medians (drift is monotonic in time; ON sits between them)
        base = (r_off1.get('med', 0) * r_off2.get('med', 0)) ** 0.5
        ratio = r_on.get('med', 0) / base if base else 0
        ok = (d1.get('musicOn') is False and d1.get('swirl') == 0
              and d1.get('kick') == 0 and d1.get('bright') == 0.85
              and r_off1.get('cnt', 0) > 1000 and r_off2.get('cnt', 0) > 1000
              and d2.get('playing') is True
              and v_up >= 0.98 and r_on.get('cnt', 0) > 1000
              and 1.20 <= ratio <= 1.50
              and k_hi > 0.03 and (k_hi - k_lo) > 0.005
              and b_lo >= 0.85 - 1e-6 and b_hi <= 1.071 + 1e-6
              and d3.get('playing') is False
              and v_zero == 0.0 and d4.get('swirl') == 0
              and d4.get('kick') == 0 and d4.get('bright') == 0.85
              and d1.get('errs') == 0 and d4.get('errs') == 0)
        print(f"orbit lift ratio: {ratio:.3f} (expect ~1.34; "
              f"OFF1={r_off1.get('med', 0):.5f} ON={r_on.get('med', 0):.5f} "
              f"OFF2={r_off2.get('med', 0):.5f})")
        print("RESULT:", "PASS" if ok else "FAIL")
    finally:
        # R1 fixes: connect/attach now sit INSIDE the try (a failure there
        # can no longer leak the target/ws), and closeTarget throwing must not
        # skip c.close() (each cleanup step guarded independently).
        if c is not None:
            if tid is not None:
                try:
                    await c.send("Target.closeTarget", {"targetId": tid}, sess=None)
                except Exception:
                    pass
            try:
                await c.close()
            except Exception:
                pass

asyncio.run(main())