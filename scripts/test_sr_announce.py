#!/usr/bin/env python3
"""Screen-reader announcement test (day20). Phases:
 1. fresh load -> zero errors; #sr-live exists with role=status +
    aria-live=polite; empty at boot (music off by default -> nothing to announce)
 2. trusted music-toggle click -> ctx running; #sr-live announces
    "Now playing: Jingle Bells, song 1 of 8"; tracklist row 0 gets .playing
 3. trusted '2' keydown -> song 2; #sr-live announces "We Wish You A Merry
    Christmas" + "song 2 of 8"; .playing moves to row 1
 4. trusted music-toggle click (off) -> #sr-live says "Music off"; NO tracklist
    row keeps .playing (the stale-highlight fix); now-playing pill hidden
 5. zero console errors throughout.
All interactions use REAL trusted input (clicks / key events) so the event
wiring is proven, not just the functions (debug-hook-masked-wiring rule).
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
      sr: (document.getElementById('sr-live')||{}).textContent ?? null,
      srRole: (document.getElementById('sr-live')||{}).getAttribute
              ? document.getElementById('sr-live').getAttribute('role') : null,
      srLive: (document.getElementById('sr-live')||{}).getAttribute
              ? document.getElementById('sr-live').getAttribute('aria-live') : null,
      ver: window.__mirror ? window.__mirror.version : null,
      ctx: window.__mirror.music.ctx ? window.__mirror.music.ctx.state : 'none',
      playing: window.__mirror.music.playing,
      musicOn: window.__mirror.state.musicOn,
      pillShown: document.getElementById('nowplaying').classList.contains('show'),
      playingRows: [...document.querySelectorAll('#tracklist-ol li')]
                     .map((li,i)=>li.classList.contains('playing')?i:-1).filter(i=>i>=0),
      errs: (window.__errs || []).length,
    })"""))

async def click(c, x, y):
    await c.send("Input.dispatchMouseEvent", {"type": "mousePressed", "x": x, "y": y,
                                              "clickCount": 1, "button": "left"})
    await c.send("Input.dispatchMouseEvent", {"type": "mouseReleased", "x": x, "y": y,
                                              "clickCount": 1, "button": "left"})

async def click_el(c, sel):
    rect = json.loads(await c.eval(
        f"JSON.stringify(document.getElementById('{sel}').getBoundingClientRect())"))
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
    fails = []
    def check(name, cond, got=''):
        print(("PASS " if cond else "FAIL ") + name + (f"  got={got}" if not cond else ""))
        if not cond:
            fails.append(name)

    await c.nav(URL)
    if not await boot(c):
        print("FAIL: no boot"); return 1
    await c.drain(1.5)

    # ---- Phase 1: fresh load ------------------------------------------------
    s1 = await snap(c)
    print("phase1 fresh load:", s1)
    # Expected version = the day folder `latest` points at (repo source of
    # truth). Hardcoding it made this test fail on EVERY version bump
    # (same lesson as test_keyboard_a11y). Derive it instead — realpath +
    # basename (R1-N4) survives a relative symlink, an absolute symlink, or
    # `latest` being a real directory (fail-loud with a clear got= then).
    import os
    expected_ver = os.path.basename(os.path.realpath(
        os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'latest')))
    check(f"version is {expected_ver}", s1['ver'] == expected_ver, s1['ver'])
    check("sr-live exists role=status aria-live=polite",
          s1['sr'] is not None and s1['srRole'] == 'status' and s1['srLive'] == 'polite',
          f"role={s1['srRole']} live={s1['srLive']}")
    check("sr-live empty at boot (music off)", s1['sr'] == '', repr(s1['sr']))
    check("music off + ctx none at boot", not s1['musicOn'] and s1['ctx'] == 'none')
    check("zero errors on load", s1['errs'] == 0, str(s1['errs']))

    # ---- Phase 2: trusted music-toggle click -> announcement ----------------
    await click_el(c, 'music-sw')
    await c.drain(2.0)
    s2 = await snap(c)
    print("phase2 music on:", s2)
    check("ctx running", s2['ctx'] == 'running', s2['ctx'])
    check("announces song 1", s2['sr'] and 'Now playing: Jingle Bells' in s2['sr']
          and 'song 1 of 8' in s2['sr'], repr(s2['sr']))
    check("tracklist row 0 highlighted", s2['playingRows'] == [0], str(s2['playingRows']))
    check("pill shown", s2['pillShown'])
    check("zero errors", s2['errs'] == 0, str(s2['errs']))

    # ---- Phase 3: trusted '2' key -> song change announced ------------------
    await key(c, '2', 'Digit2', 50)
    await c.drain(1.5)
    s3 = await snap(c)
    print("phase3 song 2:", s3)
    check("announces song 2", s3['sr'] and 'We Wish You A Merry Christmas' in s3['sr']
          and 'song 2 of 8' in s3['sr'], repr(s3['sr']))
    check("highlight moved to row 1", s3['playingRows'] == [1], str(s3['playingRows']))
    check("zero errors", s3['errs'] == 0, str(s3['errs']))

    # ---- Phase 4: trusted music-toggle click (off) --------------------------
    await click_el(c, 'music-sw')
    await c.drain(1.5)
    s4 = await snap(c)
    print("phase4 music off:", s4)
    check("announces Music off", s4['sr'] == 'Music off', repr(s4['sr']))
    check("NO stale .playing rows", s4['playingRows'] == [], str(s4['playingRows']))
    check("pill hidden", not s4['pillShown'])
    check("musicOn false", not s4['musicOn'])
    check("zero errors", s4['errs'] == 0, str(s4['errs']))

    # ---- Phase 5: digit key with music OFF (skipAutoPlay path) --------------
    # R1 fix: pressing '5' while music is off used to announce the OLD
    # songIndex first (setMusicToggle auto-played it) and then song 5 —
    # two announcements, the first naming a song stopped ms later. Now the
    # FIRST announcement must already be song 5.
    await c.nav(URL)
    if not await boot(c):
        print("FAIL: no boot (phase5)"); return 1
    await c.drain(1.5)
    await key(c, '5', 'Digit5', 53)
    await c.drain(1.5)
    s5 = await snap(c)
    print("phase5 digit-5 music off:", s5)
    check("ctx running after digit key", s5['ctx'] == 'running', s5['ctx'])
    check("announces song 5 directly (no stale song-1 announce)",
          s5['sr'] and 'Joy To The World' in s5['sr'] and 'song 5 of 8' in s5['sr'],
          repr(s5['sr']))
    check("highlight on row 4", s5['playingRows'] == [4], str(s5['playingRows']))
    check("zero errors", s5['errs'] == 0, str(s5['errs']))

    print("\nRESULT:", "ALL PASS" if not fails else f"FAILURES: {fails}")
    return 0 if not fails else 1

sys.exit(asyncio.run(main()))