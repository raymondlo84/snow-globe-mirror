#!/usr/bin/env python3
"""Snow-dusted fir fidelity test (day22). Phases:
 1. fresh load (cache-busted): the 4 interior firs exist as vertex-colored
    cones, all visible, and the day22 snow gradient is live — the tip
    vertex color of a fir cone reads pale (linear r > 0.6; the pre-day22
    tip-only dusting gave ~0.48). Proves the code under test is running.
 2. default home view capture: the fir band behind the figures shows the
    snow-dusted firs reading — pale-pixel count in the band >= 6000
    (pre-fix baseline ~5550 with the firs invisible; day22 ~6600), and the
    band is NOT blown out (mean luminance <= 140 — the fix is albedo-only,
    it must not brighten the scene beyond the snow dusting).
 3. LIGHT off: firs stay in the scene (they are scene geometry, not part
    of the LED system) and the band darkens with the rest of the scene
    (pale count drops) — no light-system regression.
 4. zero console errors throughout.
Run: python3 scripts/test_fir_snow.py   (Chrome debug port 9333, server :8473)
"""
import asyncio, sys, json, subprocess, os
sys.path.insert(0, '/home/nvidia/.hermes/profiles/snowglobe/skills/headless-visual-verification/scripts')
from cdp_driver import CDP

URL = 'http://localhost:8473/'
SHOT = '/tmp/test_fir_snow_shot.png'
PROBE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fir_band_probe.py')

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

async def fir_probe(c):
    return json.loads(await c.eval("""(() => {
      const m = window.__mirror;
      let cones = 0, visible = 0, maxTipR = 0;
      m.scene.traverse(o => {
        if (o.isMesh && o.geometry && o.geometry.type === 'ConeGeometry' &&
            o.material && o.material.vertexColors) {
          cones++;
          if (o.visible) visible++;
          const col = o.geometry.attributes.color, pos = o.geometry.attributes.position;
          if (!col || !pos) return;
          let mi = 0, my = -1e9;
          for (let i = 0; i < pos.count; i++) {
            const y = pos.getY(i);
            if (y > my) { my = y; mi = i; }
          }
          const r = col.getX(mi);
          if (r > maxTipR) maxTipR = r;
        }
      });
      return JSON.stringify({
        cones, visible, maxTipR: +maxTipR.toFixed(3),
        errs: (window.__errs || []).length,
      });
    })()"""))

def band_stats(path):
    out = subprocess.run(['/usr/bin/python3', '-I', PROBE, path],
                         capture_output=True, text=True, timeout=60)
    assert out.returncode == 0, f'probe failed: {out.stderr}'
    # Legible guard: a stray token without '=' (probe format drift) should
    # fail with a readable message, not a bare ValueError traceback (R1-N).
    kv = {}
    for tok in out.stdout.strip().split():
        parts = tok.split('=')
        assert len(parts) == 2, f'unexpected probe token {tok!r} in {out.stdout!r}'
        kv[parts[0]] = parts[1]
    return {'size': kv['size'], 'pale': int(kv['pale']),
            'greenish': int(kv['greenish']), 'mean_lum': float(kv['mean_lum'])}

async def main():
    c = await CDP.connect(9333)
    tid = await c.attach_page()
    try:
        return await run_phases(c, tid)
    finally:
        # Always close the tab + connection, even on a boot failure or a
        # mid-test exception (R1-N: otherwise every failed run leaks a tab).
        try:
            await c.send("Target.closeTarget", {"targetId": tid}, sess=None)
        except Exception:
            pass
        try:
            await c.close()
        except Exception:
            pass

async def run_phases(c, tid):
    await c.send("Page.bringToFront")
    # ES-module cache trap: force a fresh main.js fetch so the test provably
    # runs the day22 code (same pattern as test_shadow_throttle.py).
    await c.send("Network.enable")
    await c.send("Network.setCacheDisabled", {"cacheDisabled": True})
    await c.nav(URL)
    if not await boot(c):
        print("FAIL: no boot"); return 1
    await c.drain(4.0)

    # Phase 1: firs exist + day22 snow gradient live in-page
    r1 = await fir_probe(c)
    print("phase1 (firs + gradient live):", r1)
    ok1 = (r1['cones'] >= 12 and r1['visible'] == r1['cones']
           and r1['maxTipR'] > 0.6 and r1['errs'] == 0)

    # Phase 2: default home view — firs read in the fir band, not blown out.
    # ROBUST MEASUREMENT (day24 harness fix, two rounds): the band's pale count
    # carries ±500-640 sd of fire-flicker/snowfall-phase variance even with
    # IDENTICAL code — measured across 12 captures on day24 (6 frost / 6
    # nofrost, same load, 1.5 s drains): frost arm mean 6656 sd 635, nofrost
    # arm mean 6581 sd 420; the nofrost arm alone dipped to 5959 < 6000, and a
    # mean-of-3 still false-failed once (5888, a globally dark load at
    # mean_lum 96.8 vs the usual 100+). So: MEAN of 6 captures at 2.0 s drains
    # (sd shrinks ~√6 → ~1% false-fail; wider spacing decorrelates any
    # slow-drifting component). The 6000 threshold is UNCHANGED (day22
    # calibration, pre-fix baseline ~5550 still fails by a wide margin), and
    # phase 1's structural tip-color check (the actual day22 fix) catches a
    # gradient revert 100% of the time regardless — this band is the secondary
    # "reads at a glance" confirmation. mean_lum <= 140 (blowout guard, 38+
    # units of margin) is checked on EVERY capture. Same hardening class as
    # day21's frozen test_snow_out measurement.
    await c.eval("window.__mirror.controls.autoRotate = false; 'ok'")
    await c.drain(2.5)
    caps = []
    for i in range(6):
        await c.screenshot(f'{SHOT}.{i}')
        caps.append(band_stats(f'{SHOT}.{i}'))
        await c.drain(2.0)
    s2 = {'size': caps[0]['size'],
          'pale': round(sum(c['pale'] for c in caps) / len(caps)),
          'greenish': min(c['greenish'] for c in caps),
          'mean_lum': max(c['mean_lum'] for c in caps),
          'caps': caps}
    print("phase2 (home view band, mean of 6):",
          {k: s2[k] for k in ('size', 'pale', 'greenish', 'mean_lum')},
          "captures:", [c['pale'] for c in caps])
    # The 780x493 pin comes from the DAILY.md launch command
    # (--window-size=780,580); a mismatch means the viewport drifted, so
    # say so explicitly instead of failing on an opaque count (R1-N).
    if any(c['size'] != '780x493' for c in caps):
        print(f"  viewport is {s2['size']}, expected 780x493 — check the "
              f"Chrome --window-size pin (DAILY.md step 4c)")
    ok2 = (s2['size'] == '780x493' and s2['pale'] >= 6000
           and all(c['size'] == '780x493' and c['mean_lum'] <= 140
                   for c in caps))

    # Phase 3: LIGHT off — firs remain geometry, band darkens with the scene.
    # The strict `<` is safe with margin: measured 6632 -> 1470 and
    # 6419 -> 1714 across two runs (the whole interior darkens with the LED
    # system; the fir-driven drop is the bulk of it), so frame-to-frame
    # snowfall jitter in the band cannot flip it (R1-compat NIT: documented
    # rather than loosened).
    await c.eval("window.__mirror.setLightToggle(false); 'ok'")
    await c.drain(6.0)
    r3 = await fir_probe(c)
    await c.drain(1.0)
    await c.screenshot(SHOT + '.off')
    s3 = band_stats(SHOT + '.off')
    print("phase3 (light off):", {'firs': r3, 'band': s3})
    ok3 = (r3['visible'] == r3['cones'] and s3['pale'] < s2['pale']
           and r3['errs'] == 0)

    # Phase 4: zero errors total
    ok4 = r1['errs'] == 0 and r3['errs'] == 0

    verdict = "PASS" if (ok1 and ok2 and ok3 and ok4) else "FAIL"
    print("VERDICT:", verdict)
    return 0 if verdict == "PASS" else 1

if __name__ == '__main__':
    sys.exit(asyncio.run(main()))
