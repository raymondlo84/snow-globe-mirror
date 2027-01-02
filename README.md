# snow-globe-mirror

### [▶ Open the live demo →](https://raymondlo84.github.io/snow-globe-mirror/)

[![Live demo — a real-time 3D snow globe you can spin, tap, light, and play](screenshots/demo-loop.gif)](https://raymondlo84.github.io/snow-globe-mirror/)

*↑ the live demo, spinning in real time — [open it interactive →](https://raymondlo84.github.io/snow-globe-mirror/): spin it, tap to swirl the snow, flip the 💡 light, play the 🎵 8-song music box, toggle ✨ HDR.*

A faithful web replica of the **Glitzhome 150mm Christmas Resin Lighted Musical
Snowflakes Snowman Waterglobe** (Model #2040300004, Home Depot Internet #337332485,
EAN 6926783220432) — the 7.75" H lighted musical snowman water globe.

## Purpose — one product image, brought to life

This demo answers a single question: **can a browser turn a product photo
into a living, interactive 3D object?**

![One product photo → a living, interactive 3D replica](recipe/photo-to-replica.png)

*The Home Depot listing photo (left) and the real-time three.js replica
(right), rendered at comparable scale. See [`recipe/`](recipe/) for the
skills, lessons, and build guide behind it.*

It started with one Home Depot listing — a photo of a $55.98 resin snow
globe — and every element was reverse-engineered from the official photos
and specs: the snowman's proportions, the children's poses, the campfire
the LED lights up, the frilled tree-skirt base, the exact 8-song cycle, and
the way real glitter swirls when you tap the globe.

Nothing is pre-rendered: it's real-time three.js in a single page, no build
step. Spin it, tap it, light it, play its music — the static SKU image
becomes an experience. That's the point of the demo: **product photography
→ living demo**, right in a browser tab — usable for e-commerce, marketing,
and education.

## What it replicates (from the official product photos & listings)

- **Scene inside the dome**: snowman — proper 3D model (CC0) carrying the
  product's black top hat w/ red band, carrot nose, red scarf w/ gold trim,
  stick arms, coal buttons — a girl in a red coat/hat (left), a boy in a blue
  jacket w/ Santa hat (right) cradling a small dark sack with both hands at
  chest level (the product photo's pose), snow-dusted firs (day22: heavier
  snow dusting so the evergreens read behind the figures at the default
  night view, matching the listing photo), and a small
  **campfire at the snowman's feet** (the LED source).
- **Base**: tiered fir-tree silhouette with scalloped branch skirts, gold bead
  garland swags strung with COLORFUL twinkling fairy lights (gold, red,
  green, blue, pink, cyan — bloom glow at night, embers when LIGHT is off,
  and they swell gently in time with the music box while it plays)
  plus warm accent lights + sub-bloom colored-dot clusters around the gift
  box and the teddy bear (no decoration reads flat), gold jingle bells +
  red ribbon, teddy bear w/ red bow tie
  (proper 3D model — gentle idle breathing + sway), red gift box w/ gold bow
  (proper 3D model), white ornament w/ red stitching, silver star, **a pair of
  candy canes** (left + right, mirroring the listing photo's two canes), magenta teardrop drop & cream candle, and colored baubles.
- **Light**: warm-white LED glowing from inside (💡 LIGHT toggle), with
  flicker + bloom. The 🌙/☀️ ambience button shows the CURRENT mode; it
  mirrors the product's Night/Day photos.
- **Camera lens FX (12)**: the blazing campfire throws a **whisper-level
  lens flare** (warm glow + anamorphic streak + ghost artifacts + star
  spikes + cyan streaks — all minimal per User, fading when the figures
  occlude them); rendered in the lens pass, post-bloom, so the
  scene's own glow can't swallow them; and the lens pass adds barrel
  distortion, god rays from the fire, film halation, a **Pro-Mist diffusion
  filter** (soft warm halos around highlights PLUS a gentle whole-frame
  softness — dreamy cinematic glow), vignette, edge chromatic aberration, luminance-scaled
  animated grain, auto-exposure
  adaptation on the day/night toggle, a boot fade-in, and a zoom-blur pulse
  when you shake the globe — `?flare=0` opts the fire FX out. Gradients render
  banding-free: HDR float background quad, Interleaved Gradient Noise dither,
  linear-space aurora and dome glass.
- **Music**: music-box synth playing the product's exact 8-song cycle — and
  the garland fairy lights dance with it: every note onset swells the
  twinkles (scale + bead glow) and they decay between notes, so the tree
  visibly plays the melody. The pulse is gated on the audio context actually
  running (no sound, no dance) and never touches the tuned light palette.
  The whole music box rides one **audio clock** (day27): the now-playing
  progress bar and the song-cycle advance follow `ctx.currentTime`, so a
  suspended context (iOS call, audio-focus loss) freezes the bar and waits
  out the block instead of crawling over silence or silently skipping the
  rest of a song. The cycle:
  1. Jingle Bells  2. We Wish You A Merry Christmas  3. Silent Night
  4. Deck The Halls  5. Joy To The World  6. The First Noel
  7. Hark! The Herald Angels Sing  8. Oh Christmas Tree
  Melodies extracted from CC0 carol MIDI arrangements (parser unit-tested,
  cross-checked against reference note tables).
- **Switches**: the real product couples light+music on one 3-position switch
  (OFF / MUSIC / ON). This replica splits them into two independent toggles —
  💡 LIGHT (default ON, instant) and 🎵 MUSIC (default OFF; flipping it on is
  a click gesture, so audio starts immediately with no autoplay fight — and
  if a browser ever suspends it, the toggle shows a pulsing "tap for music"
  state instead of pretending to play). The music switch stays honest through
  an iOS call or audio-focus loss (day28): the context's WebKit `'interrupted'`
  state counts as blocked everywhere (a tap on the switch RESUMES instead of
  killing the music box, and the cycle gate waits it out), and a `statechange`
  listener re-syncs the pending state, label and hint the moment the context
  state changes — even with no interaction, e.g. when a call ends and audio
  frees up on its own.
- **Swirling glitter**: continuous swirl (differential rotation like a real water
  globe); tap/click the globe (or press Space) for a shake vortex burst. Taps are
  measured in **input time** (day29): a laggy frame can no longer eat a
  legitimate tap, and a two-finger pinch never accidentally swirls the snow —
  day29 captures every pointer on down, so OrbitControls r169's
  first-pointer-only capture can't strand a pinch release on any engine
  (Chrome happens to mask that with implicit touch capture — the fix does not
  rely on the mask). And the
  swirl **listens to the music box** (day26): while the 8-song cycle actually
  sounds, the glitter orbits ~35% faster and shimmers on every note onset —
  brightness + point-size swell gated on the audio clock ("no sound, no dance",
  the same grammar as the garland pulse and bell sway), sub-bloom so the
  garland keeps the glow, and an exact rest state the instant the music stops.
- **Reset view**: orbit/zoom anywhere you like — the 🎯 **Reset** button (or the
  `r` key) glides the camera back to the opening framing over ~0.7 s; grabbing
  the globe or scrolling mid-glide cancels it. The hint pill sits above the
  control bar (its own row), so every button is always visible.
- **Help panel**: press `?` (or click ❓ **Help**) for an in-page list of every
  control and shortcut — drag/scroll/tap, the arrow-key orbit, the L/M/N/H/R
  keys, 1–8 song jumps — with a phone-note and the `?lite=1` battery-saver tip.
  `Esc` closes any open panel. The desktop hint pill points at it ("… · ? for help").
- **Campfire smoke**: soft warm-grey wisps rise, sway, expand and dissolve above
  the flames while the light is on — normal-blended (they never glow like fire),
  fading smoothly with the 💡 LIGHT toggle. `?nosmoke=1` opts them out.
- **Outdoor snowfall**: gentle cool-white snow drifts down through the night air
  around the globe (the product IS the "Snowflakes" waterglobe) — 950 flakes in
  a wide annulus, swaying, twinkling and wrapping as they fall; night-gated like
  the aurora (fades out in day mode), depth-correct behind the glass, and it
  dissolves near the lens instead of smearing. `?nosnowout=1` opts it out.
- **Firelight glints**: tiny warm catch-lights flash on the metallic base
  decor — the silver star, bell rims, glossy baubles, both candy-cane hooks and the
  teardrop cap — like the campfire's LED catching polished surfaces. Each is
  a sharp desynced flash (never a steady dot), fades with the 💡 LIGHT toggle,
  and stays sub-bloom so the garland keeps the glow. **They listen to the music
  box too** (day30): while the 8-song cycle actually sounds, every note onset
  lifts a soft shimmer floor under the catch-lights and swells them ~22%, so the
  whole base decor twinkles with the melody — the same "no sound, no dance"
  audio-clock gate as the garland pulse and bell sway, and exact rest (bit-for-
  bit the silent look) the moment the music stops. `?noglint=1` opts out.
- **Dome frost sparkles**: tiny cool ice-crystal twinkles scattered on the
  glass dome itself (day24) — the counterpoint to the warm base-decor glints:
  6-way pale-blue ice spikes that breathe slowly (a soft shimmer floor, never
  a blink), catch the campfire's LED through the glass, and ride the dome when
  you shake it. They fade with the 💡 LIGHT toggle and stay sub-bloom so the
  garland keeps the glow. `?nofrost=1` opts out.
- **Jingle-bell sway**: the product's namesake moment — while the music box
  actually sounds, the gold bell pair on the base front sways gently like
  seated bells mid-jingle: a slow body sway plus a faster desynced ring
  shimmer, kicked on every note onset and settling to exact rest when the
  music stops (the same "no sound, no dance" gate as the garland pulse).
  Transform-only — no new lights or glow, the bells keep their glints and
  cast no shadows.
- **Keyboard accessible**: every control — the 💡/🎵/✨ switches, the buttons,
  the song rows and the panel ✕ — is tab-reachable with a visible gold focus
  ring (`:focus-visible`, so pointer users never see it), and <kbd>Space</kbd>/
  <kbd>Enter</kbd> activate the focused control. Activating a control no longer
  double-fires the globe shake, and <kbd>Space</kbd> now works on the native
  buttons too (the old global handler swallowed it). <kbd>←</kbd><kbd>→</kbd>
  <kbd>↑</kbd><kbd>↓</kbd> orbit the globe around its center (day23 — the
  camera was pointer-only before; holding a key sweeps smoothly, and an open
  panel keeps the arrows for scrolling).
- **Screen-reader friendly**: the music box announces itself — a hidden
  `role="status"` live region speaks each song as it starts or auto-advances
  ("Now playing: Jingle Bells, song 1 of 8"), the blocked-audio state ("tap
  anywhere to start the music"), and music-off. Turning MUSIC off also clears
  the tracklist's playing highlight (it used to stay stuck on the last song).

Real-product facts shown in the info panel: 7.75" H x 6.25" L x 6.25" W,
60% resin / 30% water / 10% glass, handcrafted, 3 AA batteries,
6h-on/18h-off timer, indoor use.

## 3D model upgrades (CC0)

Selected objects use proper 3D models (CC0 public domain — no attribution
required) loaded through `loadModelGLB()`, with the hand-built versions kept
as instant fallbacks: **snowman** (`assets/snowman.glb`), **gift box**
(`assets/gift.glb`), **teddy bear** (`assets/teddy.glb`, with idle breathing
+ sway). Candidates that failed the two-distance vision gates stayed
hand-built: candy cane (chunky silhouette read as floating at distance),
bell pair (model's bells overlap — read as one), star (gold, not silver),
striped ornament (marbled swirl ≠ the product's diagonal stitching).

## Gallery — features, highlighted

- **Default load** — night ambience, campfire lit, 💡 LIGHT on instantly,
  🎵 MUSIC off until you flip it (no autoplay fight)

  ![default](screenshots/01-default-night-light.png)

- **Music on** — one click starts the 8-song cycle; now-playing bar + progress

  ![music](screenshots/02-music-on.png)

- **Day mode** — the product's Day/Night ambience toggle

  ![day](screenshots/03-day-mode.png)

- **Light off** — the campfire dark while the music keeps playing (the two
  switches are fully independent)

  ![light off](screenshots/04-night-light-off.png)

- **Tap → sparkle burst** — golden sparks rise from the campfire while the
  glitter swirls globe-wide

  ![swirl](screenshots/05-swirl-burst.png)

- **Three-quarter view** — the whole product, angled

  ![3/4](screenshots/06-three-quarter.png)

- **Base close-up** — frond ruffles, gold garland, teddy bear, ornaments

  ![base](screenshots/07-base-fronds.png)

- **Campfire close-up** — the LED flame lighting the scene

  ![fire](screenshots/08-campfire-closeup.png)

- **The split switches** — 💡 LIGHT and 🎵 MUSIC as independent toggles

  ![toggles](screenshots/09-toggles-closeup.png)

- **Teddy hero** — the base's centerpiece: a proper 3D-modeled teddy
  (CC0 "Cartoon Teddy Bear") wearing the product's red bow tie, with a
  gentle idle breathing + sway

  ![teddy](screenshots/10-teddy-hero.png)

- **Boy hero** — the product photo's pose: both arms bent, hands meeting in
  front of the chest cradling a small dark sack (day8 fidelity fix)

  ![boy](screenshots/11-boy-hero.png)

- **Help panel** — every control & shortcut in one place (`?` key or ❓ Help;
  `Esc` closes) (day13 UX)

  ![help](screenshots/12-help-panel.png)

- **Firelight glints** — warm catch-lights flashing on the star, bells, glossy
  baubles and both cane hooks (day15 charm; captured with every flash pinned on
  and the music-box shimmer floor active — day30: the catch-lights also listen
  to the melody, lifted on every note while the box sounds)

  ![glints](screenshots/13-glints-closeup.png)

- **Keyboard focus** — tab to any control and a gold ring shows where you are;
  Space/Enter activate it (day16 a11y; ring is keyboard-focus only)

  ![focus](screenshots/14-focus-ring.png)

- **Jingle-bell sway** — the gold bell pair gently sways while the music box
  plays, kicked on every note (day19 charm; captured mid-sway with the phase
  pinned — the motion itself is proven by `scripts/test_bell_sway.py`)

  ![bells](screenshots/15-bells-jingle.png)

- **Dome frost sparkles** — cool ice-crystal twinkles breathing on the glass
  dome, catching the campfire's LED through the glass (day24 charm; captured
  at a natural mid-distance framing — the behavior is proven by
  `scripts/test_frost.py`)

  ![frost](screenshots/16-frost-dome.png)

## Run

```bash
python3 serve.py          # http://localhost:8473 (no-cache)
```

Starts in **night mode with the LIGHT on** (campfire lit, glitter warm —
instant, no browser restrictions). **MUSIC is off by default**: flipping the
🎵 MUSIC toggle is a click, so the audio context is created inside that
gesture and the 8-song cycle starts immediately — no autoplay fight.

ES modules + import map; three.js r169 vendored in `node_modules/three`.
No build step.

## Daily improvement loop

This repo improves itself: a Hermes cron job fires **2–3 times a day
(6:00 AM, 11:00 AM, 4:00 PM)** and follows [`DAILY.md`](DAILY.md) — one
focused improvement per run
(product fidelity, magic/charm, UX, performance, or robustness, rotating),
day-versioned into `day3/`, `day4/`, … Each run verifies everything before
pushing (syntax check, headless boot with zero errors, audio-path tests,
and a vision-checked screenshot pass when visuals change) and **pushes to
GitHub only if every check passes**. Failed runs report the blocker instead
of pushing. The user's explicit product decisions (night + light-on default,
music-off default, split LIGHT/MUSIC toggles, verified 8-song melody data,
faithful replica look) are encoded as non-regressable constraints.

## Structure

- `day1/`, `day2/`, … — day-versioned snapshots (`index.html`, `src/main.js`, `assets/`)
- `latest` — symlink to the newest day
- `new-version.sh` — stamp the next day folder
- `serve.py` — no-cache static server (:8473)
- `recipe/` — **knowledge transfer**: `CORE-SKILLS.md`, `LESSONS.md`,
  `BUILD-GUIDE.md` — how to build the same thing

## Debug hooks

`window.__mirror` (scene, state, shake(), setSwitch() legacy shim,
setLightToggle(), setMusicToggle(), setNight(), resetView(), homeView,
resetTweenActive, songs, auroraSky,
auroraSkyUniforms, bearLoaded, glbStatus, musicPulse, frameCount,
reducedMotion, contextLost, smokeLevel, smokeWisps, outdoorSnow, snowNight,
glints, glintLevel, glintKick, setGlintPeak(),
frost, frostLevel, setFrostPeak(),
bells, bellSway, setBellPhase(),
musicSwirl, glitterKick, glitterBright,
shakeCount,
composer, zoomPulse, wobble,
resizePending, resizeApplies).
URL params: `?cam=x,y,z[,tx,ty,tz]` `?ff=sec` `?bloom=full|half|off` `?flare=0`
`?night=0` (day mode; night is the default) `?aa=off` `?nosmoke=1`
`?nosnowout=1` `?noglint=1` `?nofrost=1`
Error-banner globals (day25): `window.__errs` (first 12 messages),
`window.__errCount` (true total), `window.__errRepaint()` (re-render with
the suppressed-count line).
Full quality (bloom, shadows, full particle counts) is the **default on every
device**. `?lite=1` opts into the battery/performance lite path (fewer
particles, no bloom/shadows); `?full=1` / `?hq=1` are legacy aliases that
still work (they now just request the default).

**Battery/performance:** the render loop pauses entirely when the tab is
hidden (`visibilitychange` → `cancelAnimationFrame`, zero GPU work) and
resumes cleanly when you come back (the clock delta is flushed, so no
frame-time spike). The music box is unaffected — every note is
pre-scheduled on the audio clock, so it keeps playing while the tab is in
the background, exactly like the real globe. **Window resizes are
coalesced** (day21): a resize event only raises a flag and the render loop
applies at most ONE buffer/target reallocation per frame, so dragging the
window (or a phone URL-bar show/hide burst) no longer stutters — the
end-state is identical, and a resize during a pause is applied on resume
before the first rendered frame.

**Throttled shadow map (day14):** the 1024² PCFSoft depth pass re-renders
only when a shadow caster's geometry actually changes — at boot, when a CC0
model swaps in, and on GPU-context restore — instead of every frame. The
scene's only continuously moving caster (the teddy's idle) is sub-texel
(~1 texel at this map's resolution), so the picture is pixel-identical —
verified by a controlled A/B where the cached map's render delta sat at or
below the pure-animation noise floor — while every non-invalidation frame
skips the whole depth pass (~34 draw calls). Camera orbit/zoom never affects
light-space shadows, so the always-on auto-rotate was paying the full depth
pass every frame for nothing. `shadowMap.autoUpdate=false` + an explicit
`needsUpdate` arm at each invalidation point; r169 consumes the flag after
each render, so arming is idempotent.

**GPU context-loss resilience:** if the browser drops the WebGL context
(mobile background pressure, GPU/driver reset), the scene pauses with an
honest on-page notice instead of freezing silently, and resumes cleanly —
with a boot-fade re-entry — when the context is restored.

**Degenerate-state guards (day25):** a transient 0×0/NaN viewport (embedded
webview mid-layout, hidden prerender, orientation glitch) can never poison
the render — the resize path keeps the last good canvas size and retries
until a real size arrives, and a page that boots on such a viewport clamps
to a finite 1×1 and re-arms (a size change missed while the loop was paused
— bfcache restore, rotation in the background — is caught on resume). The
error banner is storm-capped too: since the render loop re-arms before
anything else, a per-frame throw would otherwise mean unbounded error
storage plus a full banner rebuild per frame; now the first 12 messages
show immediately, the rest collapse into a "… N more error(s) suppressed"
line, and `window.__errCount` keeps the true total.

**Accessibility — reduced motion:** the demo honors the OS "reduce motion"
setting (`prefers-reduced-motion`). With it on, the globe does not
auto-rotate on load, and tapping it keeps the glitter swirl (the product's
signature motion) but skips the vestibular triggers — the full-screen
zoom-blur pulse and the dome wobble. The 🔄 Spin button still opts back in,
and a live OS change while the page is open is followed automatically.

## Night-sky aurora curtains

At night, slow green→violet aurora bands drift across a large inward-facing
cylinder that surrounds the whole scene, so they read from every orbit angle.
They fade out smoothly in day mode (`setNight`) and are occluded correctly by
the opaque globe/base through the depth test (additive, `depthWrite:false`,
`renderOrder:1`). The shader is NaN-safe (products of sines, no negative-base
`pow`) and outputs **linear** colors (sRGB→linear in-shader) so the HDR
composer's OutputPass can't gamma-amplify the curtains into bright banded
arcs. Exposed on `window.__mirror.auroraSkyUniforms.uNight` for probing.
## HDR mode (✨ toggle)

**What it does**: switches the renderer to **Display-P3 wide-gamut
output** — three.js r169 encodes the final image through the
Linear-sRGB → Display-P3 gamut matrix + sRGB transfer and tags the WebGL
drawing buffer `display-p3` automatically — and opens the tone range with
base exposure ×1.30 (pure pixel-level brightness — pre-tonemap, ACES-safe). On an iPhone (P3 panel, Safari 15.1+) colors render
through the wide-gamut pipeline instead of being squeezed into sRGB, and
highlights breathe a little. In HDR mode the whole scene also gets a
**pixel-brightness lift (exposure ×1.30)** and the campfire burns a touch
brighter (flame emissive ×1.10, fire lights lifted, bloom halo slightly
widened). Normal viewing: bright, luminous, controlled — the only hot spot
is the fire's own core (a light source, as intended). Toggle: the ✨ HDR
pill, the `h` key, or `?hdr=1`. If a browser refuses the P3 tag, the
toggle degrades gracefully to exposure-only.

**Honest limitation (research, Dec 2026)**: true per-pixel HDR *display*
output (PQ/HLG — luminance above SDR white) is **not available from a
WebGL canvas on iPhone Safari** (WebKit bug 276502, reopened: "Canvas
WebGL: HDR not supported yet"; Chrome: behind `chrome://flags`; WebGPU
HDR: Safari Tech Preview only). This scene already *renders* in HDR
internally (HalfFloat composer targets hold values above 1.0; ACES
tone-maps at the end) — the toggle is the best *output* path WebGL can
take on an iPhone today: accurate wide gamut + extended range. A true HDR
panel will light up when WebGPU HDR ships in stable Safari (or via a
native EDR app).
