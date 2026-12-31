#!/usr/bin/env python3
"""Music-box audio-clock honesty test (day27). Phases:
 1. fresh load -> music OFF, ctx none, bar hidden, zero errors
 2. trusted music-toggle click -> ctx running, song 1 playing; the now-playing
    bar ADVANCES while the context runs (sampled twice, ~2 s apart)
 3. ctx.suspend() -> the bar FREEZES (width identical across a 3 s wall-clock
    wait) and ctx.currentTime is truly frozen (proves a real suspension, not a
    stalled bar); musicPulse decays to ~0 (the existing no-sound-no-dance gate)
 4. ctx.resume() -> state running, the bar ADVANCES AGAIN from the frozen
    point (no jump, no reset), songIndex unchanged
 5. cycle-gate proof: trusted '8' key -> song 8 (shortest, ~16.9 s); suspend
    + rewind audioStart so the AUDIO position is past the song's end; wait for
    the cycle timer's natural fire (~17.8 s) -> songIndex must NOT advance (the
    old wall-clock timer would have skipped the song); re-arm loop stays tracked
    (timers.length small, no leak); resume -> the gate sees running + pos past
    end and advances within ~1.5 s (songIndex wraps 7 -> 0)
 6. trusted music-toggle click (off) -> playing false, bar hidden, and every
    cycle timer is cleared (timers.length === 0 — the re-arm loop is killable)
 7. zero console errors throughout.
All interactions use REAL trusted input (clicks / key events). The audioStart
rewind in phase 5 is a controlled fast-forward of the AUDIO position only (the
note schedule is untouched); it stands in for "the song has truly reached its
end" so the gate's pos branch is exercised without an 18 s natural wait per
assertion.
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

async def snap(c):
    return json.loads(await c.eval("""JSON.stringify({
      ctx: window.__mirror.music.ctx ? window.__mirror.music.ctx.state : 'none',
      playing: window.__mirror.music.playing,
      musicOn: window.__mirror.state.musicOn,
      songIndex: window.__mirror.music.songIndex,
      bar: (() => { const w = document.getElementById('np-bar').style.width;
                    return w ? parseFloat(w) : -1; })(),
      pillShown: document.getElementById('nowplaying').classList.contains('show'),
      pulse: window.__mirror.musicPulse,
      timers: window.__mirror.music.timers.length,
      audioPos: window.__mirror.music.ctx
                ? +(window.__mirror.music.ctx.currentTime
                    - window.__mirror.music.audioStart).toFixed(3) : -1,
      totalDur: +window.__mirror.music.totalDur.toFixed(2),
      errs: (window.__errs || []).length,
    })"""))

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

async def key(c, k, code, vk):
    for t in ("keyDown", "keyUp"):
        await c.send("Input.dispatchKeyEvent", {"type": t, "key": k, "code": code,
                                                "windowsVirtualKeyCode": vk})

async def main():
    c = await CDP.connect(9333)
    tid = await c.attach_page()
    await c.send("Page.bringToFront")
    await c.nav(URL)
    ok_boot = await boot(c)
    await c.drain(1.5)

    # --- phase 1: fresh load ---
    s1 = await snap(c)
    print("phase1 fresh load: ", s1)
    ok1 = (s1['musicOn'] is False and s1['ctx'] == 'none'
           and s1['pillShown'] is False and s1['errs'] == 0)

    # --- phase 2: music on, bar advances while running ---
    await clickEl(c, 'music-sw')
    await c.drain(2.0)
    s2a = await snap(c)
    await c.drain(2.0)
    s2b = await snap(c)
    print("phase2 music on:   ", s2a, "->", s2b)
    ok2 = (s2a['ctx'] == 'running' and s2a['playing'] is True
           and s2a['songIndex'] == 0 and s2b['bar'] > s2a['bar'] + 2.0
           and s2b['errs'] == 0)

    # --- phase 3: suspend -> bar freezes, audio clock truly frozen ---
    await c.eval("window.__mirror.music.ctx.suspend(); 'ok'")
    await c.drain(0.6)
    s3a = await snap(c)
    # R1 fix: pulse decay is frame-rate bound (clamped dt -> ~0.5x per FRAME);
    # at ~1 fps a 3.6 s wait leaves only 3-4 frames and a lag-eased pulse
    # (~0.4-0.6 of its pre-suspend value) can still sit above a 0.05 gate.
    # 6 s wait + 0.08 threshold is safe down to ~1 fps (0.5^6 ~ 0.016) while
    # still proving the decay (pre-suspend pulse is ~0.9).
    await c.drain(6.0)
    s3b = await snap(c)
    print("phase3 suspended:  ", s3a, "->", s3b)
    ok3 = (s3a['ctx'] == 'suspended' and s3b['ctx'] == 'suspended'
           and abs(s3b['bar'] - s3a['bar']) < 0.05          # bar frozen
           and abs(s3b['audioPos'] - s3a['audioPos']) < 0.02  # clock frozen
           and s3b['pulse'] < 0.08                            # no sound, no dance
           and s3b['errs'] == 0)

    # --- phase 4: resume -> bar advances again from the frozen point ---
    await c.eval("window.__mirror.music.ctx.resume(); 'ok'")
    await c.drain(0.6)
    s4a = await snap(c)
    await c.drain(2.0)
    s4b = await snap(c)
    print("phase4 resumed:    ", s4a, "->", s4b)
    ok4 = (s4a['ctx'] == 'running' and s4b['bar'] > s4a['bar'] + 2.0
           and s4b['songIndex'] == s4a['songIndex']          # same song, no skip
           and s4b['errs'] == 0)

    # --- phase 5: cycle gate — no advance while suspended, advance on resume ---
    # jump to song 8 (shortest, ~16.9 s) via the trusted digit key
    await key(c, '8', 'Digit8', 56)
    await c.drain(0.8)
    s5a = await snap(c)
    # suspend + rewind the audio anchor so pos is PAST the song's end while
    # blocked — the gate's state branch must hold even though pos says "done"
    await c.eval("""(() => {
      const m = window.__mirror.music;
      m.ctx.suspend();
      m.audioStart = m.ctx.currentTime - (m.totalDur + 1.0);
      return 'ok';
    })()""")
    await c.drain(0.5)
    s5b = await snap(c)
    print("phase5 song8 suspended+rewound:", s5b)
    # wait for the cycle timer's natural fire (song 8: ~16.9 + 0.9 s from its
    # start; we are ~1.3 s in, so ~17 s more). Poll so we catch the fire window.
    await c.drain(17.5)
    s5c = await snap(c)
    print("phase5 after fire window:      ", s5c)
    ok5_wait = (s5c['songIndex'] == 7                 # did NOT advance while suspended
                and s5c['playing'] is True
                and s5c['timers'] <= 3                # re-arm loop tracked, no leak
                and s5c['errs'] == 0)
    # resume -> gate sees running + pos past end -> advances within ~1.5 s
    # (R1 fix: widened 2.0 -> 3.0 s; the 500 ms re-arm + one janky frame at
    # ~1 fps can eat ~1 s of the old window)
    await c.eval("window.__mirror.music.ctx.resume(); 'ok'")
    await c.drain(3.0)
    s5d = await snap(c)
    print("phase5 after resume:           ", s5d)
    ok5_resume = (s5d['songIndex'] == 0               # wrapped 7 -> 0
                  and s5d['playing'] is True
                  and s5d['errs'] == 0)

    # --- phase 5b: the pos<t WAIT branch with the ctx RUNNING (R1 fix) ---
    # Phase 5 proved the STATE branch (suspended -> no advance even though pos
    # says "done"). This proves the OTHER half of the gate: ctx RUNNING but the
    # audio position still MID-SONG when the timer fires -> re-arm, don't
    # advance. The cycle timer fires at totalDur+0.9s after the song starts, so
    # with a normal anchor pos is always ~at the end by then. To land a fire
    # mid-song we shift audioStart INTO THE FUTURE by 10 s (pos goes ~ -10 at
    # set, climbing to ~ +7.6 by the ~18.6 s fire — clearly < totalDur 17.7 with
    # margin on both sides). A cycleStep missing the `pos < t` check would
    # advance. The transient negative pos is harmless: an invalid (negative)
    # CSS width is discarded by the browser so the bar simply holds its last
    # valid value, and musicPulse stays 0 (no onset <= a negative pos).
    await key(c, '3', 'Digit3', 51)          # song 3: Silent Night, ~17.7 s
    await c.drain(0.8)
    await c.eval("""(() => {
      const m = window.__mirror.music;
      m.audioStart = m.ctx.currentTime + 10.0;  // pos ~ -10, ctx RUNNING
      return 'ok';
    })()""")
    await c.drain(19.0)                       # fire ~18.6s + one 500ms re-arm,
                                              # still far before the ~28.5s advance
    s5e = await snap(c)
    print("phase5b mid-song fire:         ", s5e)
    ok5b = (s5e['songIndex'] == 2               # still song 3 — the pos<t gate held
            and s5e['playing'] is True
            and s5e['ctx'] == 'running'
            and 0.0 < s5e['audioPos'] < s5e['totalDur']  # genuinely mid-song at fire
            and s5e['errs'] == 0)
    ok5 = ok5_wait and ok5_resume and ok5b

    # --- phase 6: music off -> everything cleared ---
    await clickEl(c, 'music-sw')
    await c.drain(1.0)
    s6 = await snap(c)
    print("phase6 music off:  ", s6)
    ok6 = (s6['playing'] is False and s6['musicOn'] is False
           and s6['pillShown'] is False and s6['timers'] == 0
           and s6['errs'] == 0)

    ok = ok_boot and ok1 and ok2 and ok3 and ok4 and ok5 and ok6
    print("RESULT:", "PASS" if ok else "FAIL",
          f"(boot={ok_boot} p1={ok1} p2={ok2} p3={ok3} p4={ok4} "
          f"p5={ok5}[wait={ok5_wait} resume={ok5_resume}] p6={ok6})")
    await c.send("Target.closeTarget", {"targetId": tid}, sess=None)
    await c.close()
    sys.exit(0 if ok else 1)

asyncio.run(main())