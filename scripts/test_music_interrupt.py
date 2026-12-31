#!/usr/bin/env python3
"""iOS-interruption honesty test (day28). Phases:
 1. fresh load -> music OFF, ctx none, zero errors
 2. trusted music-toggle click -> ctx running, song 1 playing, switch ON and
    NOT pending, label "🎵 MUSIC"
 3. STATECHANGE LISTENER (suspend): eval ctx.suspend() — NO click — within a
    bounded poll the switch gains the 'pending' class, the label flips to
    "🎵 tap for music", the hint becomes "tap anywhere to start the music",
    and aria-checked stays true (music is still on, honestly blocked).
    Pre-day28 nothing listened for statechange, so the chrome stayed stale
    (on, no pending) until the next interaction.
 4. STATECHANGE LISTENER (resume): eval ctx.resume() — NO click — pending
    class cleared, label back to "🎵 MUSIC", hint back to default, ctx
    running again.
 5. 'interrupted' BRANCH (the core fix): Chrome has no real 'interrupted'
    state (WebKit/iOS only), so the test shadows the instance's `state`
    getter with a configurable own property returning 'interrupted' while
    the real context keeps running (a documented simulation, same class as
    test_music_clock's audioStart rewind). A TRUSTED click on the music
    switch must then take the RESUME branch: musicOn stays true, playing
    stays true, songIndex unchanged, oscillators still scheduled — the
    pre-day28 exact-match check fell through to setMusicToggle(false) and
    KILLED the music box mid-interruption. The shadow is then deleted and
    the readback asserts ctx.state sees the real 'running' state again.
 6. trusted music-toggle click (off) -> playing false, musicOn false, pill
    hidden, timers 0, NO stale pending class, label "🎵 MUSIC", zero errors.
All user-facing interactions use REAL trusted input (CDP mouse events);
eval is used only for the suspension/resume simulation and the state
shadow. The tab is closed in a finally so a mid-test failure can never
leak a target on the shared :9333 Chrome.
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
      oscillators: window.__mirror.music.oscillators.length,
      timers: window.__mirror.music.timers.length,
      pending: document.getElementById('music-sw').classList.contains('pending'),
      on: document.getElementById('music-sw').classList.contains('on'),
      aria: document.getElementById('music-sw').getAttribute('aria-checked'),
      lbl: document.getElementById('music-lbl').textContent,
      hint: document.getElementById('hint').textContent,
      pillShown: document.getElementById('nowplaying').classList.contains('show'),
      sr: document.getElementById('sr-live').textContent,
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

async def poll(c, expr, timeout=8.0, step=0.4):
    """Drain until the JS expr is truthy (or timeout); returns last snapshot."""
    waited = 0.0
    while waited < timeout:
        try:
            if json.loads(await c.eval(f"JSON.stringify(!!({expr}))")):
                return await snap(c), True
        except Exception:
            pass
        await c.drain(step)
        waited += step
    return await snap(c), False

async def main():
    c = None
    tid = None
    try:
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
               and s1['pillShown'] is False and s1['pending'] is False
               and s1['errs'] == 0)

        # --- phase 2: music on ---
        await clickEl(c, 'music-sw')
        await c.drain(2.0)
        s2 = await snap(c)
        print("phase2 music on:   ", s2)
        ok2 = (s2['ctx'] == 'running' and s2['playing'] is True
               and s2['songIndex'] == 0 and s2['on'] is True
               and s2['pending'] is False and s2['lbl'] == '🎵 MUSIC'
               and s2['aria'] == 'true' and s2['errs'] == 0)

        # --- phase 3: suspend -> statechange listener syncs chrome, no click ---
        await c.eval("window.__mirror.music.ctx.suspend(); 'ok'")
        s3, got3 = await poll(c,
            "document.getElementById('music-sw').classList.contains('pending')")
        print("phase3 suspended:  ", s3, "(poll hit:", got3, ")")
        ok3 = (got3 and s3['ctx'] == 'suspended'
               and s3['musicOn'] is True and s3['playing'] is True
               and s3['pending'] is True and s3['on'] is True
               and s3['aria'] == 'true'
               and s3['lbl'] == '🎵 tap for music'
               and 'tap anywhere' in s3['hint']
               and s3['errs'] == 0)

        # --- phase 4: resume -> listener clears pending, no click ---
        await c.eval("window.__mirror.music.ctx.resume(); 'ok'")
        s4, got4 = await poll(c,
            "!document.getElementById('music-sw').classList.contains('pending')",
            timeout=6.0)
        print("phase4 resumed:    ", s4, "(poll hit:", got4, ")")
        ok4 = (got4 and s4['ctx'] == 'running'
               and s4['musicOn'] is True and s4['playing'] is True
               and s4['pending'] is False and s4['on'] is True
               and s4['lbl'] == '🎵 MUSIC'
               and 'tap anywhere' not in s4['hint']
               and s4['errs'] == 0)

        # --- phase 5: shadowed 'interrupted' state -> click takes RESUME branch ---
        # R1 fix: first jump to song 3 via a TRUSTED keypress so the
        # songIndex-unchanged assertion below is meaningful (a fallthrough or
        # silent skip would move it off 2).
        await key(c, '3', 'Digit3', 51)
        await c.drain(0.8)
        s5pre = await snap(c)
        print("phase5 pre (song3):", s5pre)
        ok_pre = (s5pre['songIndex'] == 2 and s5pre['playing'] is True
                  and s5pre['ctx'] == 'running' and s5pre['errs'] == 0)
        # The shadow is a configurable OWN getter on the instance; per WebIDL
        # `state` lives on BaseAudioContext.prototype, so `delete ctx.state`
        # restores the prototype getter through the chain (readback asserts
        # it). The resume spy (R1 positive signal) counts real resume() calls:
        # a no-op or mis-aimed click cannot pass, and the sr-live text only
        # becomes the blocked announcement via the resume branch's
        # musicAnnounce() — the pre-day28 fallthrough announced 'Music off'.
        shadowed = json.loads(await c.eval("""JSON.stringify((() => {
          const ctx = window.__mirror.music.ctx;
          if (Object.getOwnPropertyDescriptor(ctx, 'state')) return 'own-exists';
          Object.defineProperty(ctx, 'state', {
            configurable: true, get: () => 'interrupted' });
          const orig = ctx.resume.bind(ctx);
          window.__resumeCalls = 0;
          ctx.resume = () => { window.__resumeCalls++; return orig(); };
          return ctx.state;
        })())"""))
        print("phase5 shadow set: ", shadowed)
        ok_shadow = (shadowed == 'interrupted')
        await clickEl(c, 'music-sw')
        s5, got5 = await poll(c,
            "window.__resumeCalls >= 1 && "
            "document.getElementById('sr-live').textContent.indexOf('tap anywhere') >= 0",
            timeout=6.0)
        print("phase5 after click:", s5, "(poll hit:", got5, ")")
        ok5 = (ok_shadow and ok_pre and got5
               and s5['musicOn'] is True          # NOT toggled off (the fix)
               and s5['playing'] is True
               and s5['songIndex'] == 2           # song not skipped
               and s5['oscillators'] > 0          # notes still scheduled
               and s5['sr'].startswith('Music on')
               and 'tap anywhere' in s5['sr']
               and s5['errs'] == 0)
        # restore the real state getter + resume method and prove the readback
        restored = json.loads(await c.eval("""JSON.stringify((() => {
          const ctx = window.__mirror.music.ctx;
          delete ctx.state;
          delete ctx.resume;
          return { stateOwn: !!Object.getOwnPropertyDescriptor(ctx, 'state'),
                   resumeOwn: !!Object.getOwnPropertyDescriptor(ctx, 'resume'),
                   state: ctx.state, resumeCalls: window.__resumeCalls };
        })())"""))
        print("phase5 restored:   ", restored)
        ok5 = (ok5 and restored['stateOwn'] is False
               and restored['resumeOwn'] is False
               and restored['state'] == 'running'
               and restored['resumeCalls'] >= 1)

        # --- phase 6: music off -> everything cleared, no stale pending ---
        await clickEl(c, 'music-sw')
        await c.drain(1.0)
        s6 = await snap(c)
        print("phase6 music off:  ", s6)
        ok6 = (s6['playing'] is False and s6['musicOn'] is False
               and s6['pillShown'] is False and s6['timers'] == 0
               and s6['pending'] is False and s6['lbl'] == '🎵 MUSIC'
               and s6['errs'] == 0)

        ok = ok_boot and ok1 and ok2 and ok3 and ok4 and ok5 and ok6
        print("RESULT:", "PASS" if ok else "FAIL",
              f"(boot={ok_boot} p1={ok1} p2={ok2} p3={ok3} p4={ok4} "
              f"p5={ok5} p6={ok6})")
        sys.exit(0 if ok else 1)
    finally:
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