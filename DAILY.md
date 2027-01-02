# Daily improvement automation — snow-globe-mirror

This repo improves itself via a Hermes cron job ("snow-globe-mirror
daily improvement") that fires **2–3 times a day — 6:00 AM, 11:00 AM,
4:00 PM** — spaced so it never overlaps the 8:00 AM hogwarts-snow-globe
job or itself. This file is the job's instruction sheet — keep it current
as the project evolves.

## Mission

Make the demo better — ONE focused, verified improvement per run, with
**2–3 runs per day**. Never break what already works.

## Workflow (each run)

1. **Orient**: `cd ~/Desktop/snow-globe-mirror && git pull --rebase origin
   master && git log --oneline -5 && ls -d day*/`. Read this file + the
   README + your own previous run notes (the job has continuity) to see what
   was improved last time; pick a DIFFERENT next improvement.
2. **Pick ONE improvement**, rotating categories (never repeat the same one
   twice running):
   - product fidelity vs the official photos (proportions, decorations, materials)
   - magic/charm (lighting, particles, effects)
   - UX (controls, hints, accessibility)
   - performance
   - code robustness
   Keep it small and verifiable — no rewrites.

   > **Rejected direction (day18 — do NOT retry):** sky-based charm (shooting
   > stars / meteors / comets) cannot read in this framing. The dome fills the
   > default camera (screen ≈ x 222–558, y 23–360 of 780×493), leaving only
   > narrow side margins as open sky; a streak either projects onto the dome
   > glass (reads as glare/reflection), hides behind the title card, or lands
   > in the dim fade-out tail of its envelope at open-sky positions. The
   > feature rendered correctly (A/B pixel-diff proven, sub-bloom, comet shape
   > at 3× crop) but never communicated at 1× overview distance across many
   > shape/size/placement attempts — removed cleanly per the skill's "cannot
   > read after 2–3 attempts → remove, don't ship" rule. Charm belongs on the
   > globe / base / decorations (the prominent, well-lit areas), NOT the sky.

   > **Deferred candidate (Dec 31 run — gift box buried; faithful fix BLOCKED,
   > do NOT force a placement):** the red gift box (hard-constraint base deco)
   > sits at foot-ring level (y 0.34–0.93, r 3.07, az 132°) — buried in the
   > tier-1 skirt flare and projecting behind the control bar at the bottom
   > frame edge (NDC y≈-0.94; frozen A/B draws only ~598 px). It is effectively
   > invisible in the default view and below the base-closeup framing, while
   > the product photo (verified 3× zoom) shows it perched ON TOP of the upper
   > tier, fully visible, level with the bear. Repositioning to the faithful
   > front-left bear-height seat is blocked: that zone is densely packed with
   > verified, gap-checked ornaments (bear az 75–93°, small ball 98–104°,
   > striped ball 106–120°, teardrop 128–136°, cane 137°, red ornament 146°),
   > and TWO eval-tested candidate seats were both rejected by the close-up
   > vision gate — (y1.42, r3.0) sank into the frond ruffles + overlapped the
   > small ball beneath; (y1.62, r3.15) floated in front of the tree with no
   > tier beneath it. Root cause: the dense soft procedural fronds give no
   > clean perch, unlike the product's molded resin tiers. Fixing it needs a
   > decision, not a tweak: (a) build a small clean perch/pedestal front-left,
   > (b) relocate or resize one verified ornament to free a seat, (c) accept a
   > nestled placement with minor interpenetration, or (d) leave it at foot
   > level. Probe pattern is reproducible via the deco/InstancedMesh traversal
   > + frozen A/B + bbox-NDC projection used here.

   > **Gallery QA note (Jan 1 2027 run — shot 07 reframe; harness-only commit,
   > no day bump, precedent `509a8ad`):** fresh-eyes contact-sheet triage flagged
   > the committed gallery shot 07 (base close-up): the campfire's bloomed core —
   > clipped BY DESIGN at close range ("the cone may clip" is a user directive
   > about the fire, not about gallery framing) — ran across the TOP border as a
   > featureless warm band (measured across old-rig captures: 704-805 warm-white
   > px in the top-40 rows; the committed defect frame 704, with 224 touching the
   > border row). Reframed the rig in `capture_gallery.py` to
   > (1.35, 2.55, 5.1 → 0.1, 1.5, 1.8): with the scene's 38° vertical fov the
   > OLD rig's top-edge ray landed at y~3.40 at the fire's depth — INSIDE the
   > glow sprite's bottom (3.315) — clipping the core across the border; the new
   > rig's top edge lands at y~2.7, fully above the core, so only bloom/
   > diffusion spill (soft, non-clipped) kisses the edge and the
   > tiers/bear/ornaments sit fully framed above the UI bar. Gates:
   > `scripts/gallery_topband.py` warm-white count in the top-40 rows, mean of 6
   > captures = 154 ± 60 (max 210) vs the committed defect frame's 704, gate ≤ 300
   > (the defect sat ~4.6× above the new mean;
   > single-capture variance is flicker-phase, same class as day24's fir-band
   > lesson); targeted crop vision read = "soft natural gradually-fading halo,
   > not a hard-clipped band".
   > **Do NOT chase the fire or the rig with the full-frame vision verdict on
   > this shot**: on identical pixels one full-frame read called the 0.5%-coverage
   > halo "a clipped blown-out band" while the targeted crop read and the metric
   > called it soft and acceptable — the documented flip-flop class; numbers
   > arbitrate. The halo tail is geometrically irremovable at any pitch that
   > keeps the base above the UI bar (proven across three candidate rigs); the
   > soft kiss is the best achievable composition.
3. **Day-versioning**: run `./new-version.sh` (stamps the next `dayN` folder,
   repoints `latest`). Edit ONLY inside the new day folder
   (`dayN/src/main.js`, `dayN/index.html`). With 2–3 runs/day this stamps
   2–3 `dayN` folders per calendar day — each is one immutable update
   snapshot; `latest` always points at the newest. Continuity remembers
   your earlier runs today, so pick a DIFFERENT improvement each run.
4. **Verify before any push** — all must pass:
   a. `node --check dayN/src/main.js`
   b. Server: `curl -s -o /dev/null -w '%{http_code}' http://localhost:8473/`
      — if not 200, start `python3 serve.py` as a background process.
   c. Headless Chrome: `curl -s http://127.0.0.1:9333/json/version` — if it
      fails, start as a background process:
      `google-chrome --headless=new --remote-debugging-port=9333 --no-sandbox
      --enable-unsafe-swiftshader --use-angle=swiftshader --disable-dev-shm-usage
      --user-data-dir=/tmp/cdp-debug-sgm --window-size=780,580`
      and wait ~5s. **Pin the viewport**: `--window-size=780,580` yields a
      780×493 viewport (headless=new subtracts ~87px of window height), which
      is what the gallery framing AND shot 09's fixed clip are calibrated for.
      The environment default is an unreliable 1280×713 — without the flag the
      close-up shots come out zoomed-out and shot 09 clips empty scene.
      **Stale-port trap:** if ANOTHER process already holds :9333 (e.g. a
      verification Chrome left over from the 8am hogwarts job, launched with
      `--window-size=1280,800` and a different user-data-dir), the curl SUCCEEDS
      and you silently test the wrong viewport — `test_fir_snow` prints a
      viewport-size warning and FAILs phase 2 on it. Fix: find the listener
      (`ss -ltnp | grep 9333`), confirm its PGID differs from yours
      (`ps -o pgid= -p $$`), `kill -9 -<PGID>` (group kill, never a pattern
      scan), then start the pinned instance above.
   d. `python3 scripts/verify_probe.py` — must print `booted: True`,
      `errs: []`, 8 songs, no CDP exceptions.
   e. If music/switch behavior changed: `python3 scripts/test_audio_gestures.py`
      — phase 1 music off + ctx none; phase 3 toggle click = running +
      408 oscillators; phase 4 toggle off = stopped.
   f. If visuals changed: `python3 scripts/capture_gallery.py`, then inspect
      the new screenshots with vision_analyze to confirm the improvement
      landed and nothing regressed.
5. **Commit + push ONLY after every check passes**:
   `git add -A && git -c user.email=agent@local -c user.name=agent commit -m
   'dayN: <one-line improvement>' && git push origin master`
   - If push fails with `could not read Username for 'https://github.com'`:
     run `git config --global --unset-all credential.https://github.com.helper`
     and push again. The `~/.git-credentials` store helper is the working
     auth on this machine; gh CLI auth is BROKEN — never run `gh auth setup-git`.
   - **Public site** (after the master push, ONLY if every check passed):
     run `./scripts/publish-pages.sh` — it rebuilds the `gh-pages` branch
     from the latest day folder and force-pushes it, syncing the public site at
     https://raymondlo84.github.io/snow-globe-mirror/ . (three.js is published
     under `vendor/` because GitHub Pages 404s every `node_modules/` path;
     the script rewrites the importmap accordingly. Local dev is untouched.)
6. **Final response = a summary for the User.** The User asked for a summary
   with every update ("give me a summary here each time u update", Dec 22
   2026). End EVERY run with a short, skimmable summary: **what changed**
   (1–2 lines, plain language, no jargon), **why it's better**, **verification**
   (all gates green, or which), and the **commit hash** + that it's live at the
   tailscale link (http://100.116.122.71:8473/). If any check failed and you
   cannot fix it, DO NOT push — report the blocker as the summary instead.

   **Same-commit discipline (user's standing rule):** any change that alters
   appearance or documented behavior must update the gallery screenshots
   (`scripts/capture_gallery.py`) and the README in the SAME commit — the
   screenshots and README must never lag behind the code.

## Hard constraints (user's explicit decisions — never regress)

- Boots in **night mode** with 💡 **LIGHT on** by default; 🎵 **MUSIC off**
  by default (flipping it on is a click gesture, so audio starts immediately
  — no autoplay attempt at load).
- **LIGHT and MUSIC are independent toggles** (the product's 3-position
  switch was deliberately split at the user's request).
- **8-song cycle**: Jingle Bells, We Wish You A Merry Christmas, Silent Night,
  Deck The Halls, Joy To The World, The First Noel, Hark! The Herald Angels
  Sing, Oh Christmas Tree. Melodies are verified data — do NOT change note
  values.
- Keep the **faithful product-replica look**: snowman + two children + firs +
  campfire inside the dome; frilled tiered tree base with gold garland,
  teddy bear, bells, gift, star, candy canes (a pair), baubles.
- **Day folders are immutable snapshots**; the `latest` symlink always points
  to the newest day.
- **Full quality by default on every device** (bloom, shadows, full particle
  counts). The lite path is opt-in only via `?lite=1` — never re-enable
  automatic mobile downgrades.
- **Object model upgrades are locked in**: snowman (`assets/snowman.glb`),
  gift box (`assets/gift.glb`) and the teddy bear (`assets/teddy.glb`, with
  idle breathing/sway) are CC0 GLB models loaded via `loadModelGLB()` with
  hand-built fallbacks — keep them. The candy canes + bell pair stay HAND-BUILT
  (their GLB candidates failed the vision gates: floating silhouette at
  distance / single-bell read). Never re-swap any object to a model without
  passing the same two-distance vision gate.
- **Garland fairy lights stay bright, bloomed AND colorful** (User: the
  tree's LEDs should shine; colorful ones that light up the gifts): garland
  sprites use a weighted gold/red/green/blue/pink/cyan palette above 1.0 in
  linear space (peaks cross the bloom threshold); beads carry a warm emissive
  that breathes. The gift box and the teddy bear each keep a SUB-BLOOM
  colored-dot cluster (4 widely spread dots, opacity-capped 0.75 — no
  additive blowout); the gift box and the teddy bear each get a warm
  PointLight accent (gift 1.2 cd, bear 1.6 cd at night, positioned ~0.7–0.9
  out to avoid hotspots — sprites glow but cast nothing, so decorations
  need real lights). LIGHT toggle dims garland to embers (0.22), cluster to 0.10,
  accent off. Never revert to flat dim dots or monochrome; never re-crowd
  the cluster (additive sprites stack into white blowouts).
- **Campfire: BLAZING core, CONTROLLED spill** (two user directives that
  both stand: "lots brighter... light source directly in the middle of the
  fire cone... ok to look over exposed" for the CONE; then "light seem way
  too bright and now snowman is way overexposed" for the SPILL): flame
  emissive ON 1.05/1.15/1.30 with WARM clip colors (mid 0xff8c1a, core
  0xff6a00 — the clipped core reads orange-hot, never a white blowout);
  ledFire2 dead-center in the cone (0.18, floorY+0.40, 1.49) at 0.55 cd;
  ledLight 1.8 cd raised at y 4.5/z 1.40; glow 0.12 / pool 0.16; bloom
  threshold 1.25; god rays 0.45, spikes 0.20, flareGlow 0.26 (0xffab5e),
  flareStreak 0.24. Dark burnt-amber flame albedo keeps the cone mesh
  emissive-driven. Fire stays at z 1.49 (snowman separation). THE HERO
  SNOWMAN MUST STAY READABLE (buttons/form visible) at every angle —
  vision-gate the close-up (cam 1.4,4.2,4.4 → 0.1,3.7,0.8) before touching
  these values. Never re-raise the spill or re-whiten the flame emissive:
  the cone may clip, the snowman may not.
- **HDR toggle** (✨ HDR pill / `h` key / `?hdr=1`): Display-P3 wide-gamut
  output — three.js r169 first-class (`outputColorSpace =
  DisplayP3ColorSpace` encodes the P3 gamut matrix + auto-tags
  `gl.drawingBufferColorSpace`) + base exposure ×1.30 (pure pixel-level
  brightness — pre-tonemap, ACES rolls the highlights off, zero clipping
  risk). BASE_EXPOSURE
  (1.05) is captured at setup; the toggle SCALES it, never clobbers it
  (off must restore exactly 1.05). P3 capability check: `'drawingBufferColorSpace'
  in gl` + readback; fallback = sRGB + exposure only. RESEARCH (Dec 2026):
  true per-pixel HDR display output (PQ/HLG above SDR white) is NOT
  available from a WebGL canvas on iPhone Safari (WebKit bug 276502,
  reopened; Chrome = chrome://flags only; WebGPU HDR = Safari Tech
  Preview) — NEVER claim this toggle produces true HDR on an iPhone; it
  produces wide gamut + extended range. The scene always renders in HDR
  internally (HalfFloat composer targets).
  **HDR mode ALSO brightens the fire — brighter, NOT overexposed** (User:
  "make the fire actually brighter to high max brightness", then corrected:
  "no, brighter but not over exposed. it is just higher brightness" — the
  ×2.2 + threshold 0.95 blown-out white-mass version was REJECTED): the
  `fireVal(sdr, hdr)` selector — HDR: flame emissive 1.16/1.27/1.43 (×1.10),
  ledFire2 0.75 cd, ledLight 2.2 cd, glow 0.17 (flicker 0.14+0.05), pool
  0.21 (0.17+0.055), logMat 1.1, flareGlow 0.32, streak 0.28, god rays
  0.55, spikes 0.24, bloom threshold 1.15, **pixel exposure ×1.30** (the
  whole-scene lift the User asked for — "increase just the pixel
  brightness"); SDR: the tuned controlled-spill values above, unchanged.
  TRADE-OFF (vision-gated, three rounds): at ×1.30 exposure the EXTREME
  fire close-up clips the core white at ANY fire value tried (×1.35/×1.18/
  ×1.10) — the close-up is exposure-driven (additive stack), not
  emissive-driven; ×1.15 exposure passed the close-up but gave less lift.
  Shipped ×1.30 per the User's explicit ok: normal/default viewing PASSES
  ("blowout localized to the emitter core — desirable for a lit product").
  If the close-up ever matters: ×1.20 exposure is the compromise.
  setHdr refreshes statics via setLight(State.lightOn); the flicker loop
  carries the per-frame values.
- **Dome reads as GLASS, never milky** (User: "the dome seems too white or
  bright, adjust it so it feels more like glass"): body tint weight 0.15
  (near-invisible), rim = pow(1-NdV, 3.6) — THIN cool blue (0.55,0.68,0.85)
  × 0.60, NOT the old white (0.85,0.92,1.0) × 0.85; alpha clamp 0.80 (the
  rim never goes opaque); spec1 0.38 / spec2 0.32; liquid sheen 0x8fb4cc
  @ 0.03. The figures must stay clearly visible through the dome at every
  angle — vision-gate (default + top-down) before touching these values.
- **Camera lens FX are locked** (User: "add a few camera lens trick..."
  then "find 10 more camera and lens effects"): flare at the fire's heart
  is **MINIMAL per User** ("redunce lens flare to just minimal": glow
  0.07/0.09 SDR/HDR, streak 0.06/0.08, ghosts op 0.17/0.15/0.11, spikes
  0.06/0.07, anamorphic 0.22 light-on — whisper-level optical character;
  god rays, halation, diffusion UNTOUCHED — separate asks) — depth-tested,
  occlusion-faded via ray-vs-figure spheres, `?flare=0` opts out.
  LensPass after OutputPass adds:
  barrel distortion 0.018, halation 0.45, DIFFUSION
  FILTER 0.55 — FULL FRAME (User: "add diffusion filter effects so it glows
  better", then "yea, the soft filter, but u need apply it across the entire
  frame" — Pro-Mist/Glimmerglass style, TWO layers: (a) highlight glow — 20
  golden-angle taps, radius 0.010–0.068, threshold 0.52, decay 0.90, warm
  (1.0,0.90,0.76); (b) whole-frame softness — the SAME gather unthresholded,
  mixed over everything at uDiffusion×0.40 (~22%), zero extra texture
  fetches. The mix keeps blacks deep — no veiling milk, which the User
  rejects), god rays
  (uFireNDC tracks the flame, fades with occlusion), PASS-BASED star
  spikes (uSpikes — scene sprites get swallowed by the fire's bloom; keep
  them in the pass) + pass anamorphic streaks (uAnamorphic 0.22 light-on —
  minimal per User, cyan
  (0.10,0.50,1.0) smear of bright areas, LIGHT-gated — reads warm on the
  clipped fire core by physics, cyan at the halo edges), god rays as a
  14-step dithered march WITH LOCAL FALLOFF exp(-d·7) from the fire (without
  it the march accumulated bright globe content into the distant dark
  flanks — visible as concentric arc banding), vignette 0.34, CA 0.0022,
  boot fade, metering dip on
  setNight (expoAnim 0.80), zoom-blur pulse on shakeGlobe (zoomPulse;
  test hook __mirror.setZoomPulse). Split-tone grade REMOVED per User
  ("remove the split tone grade") — neutral color now; do not re-add.
  Sensor dust + breathing light leak REMOVED per User ("remove sensor dusts
  and breathing light leak") — clean corners, no specks; do not re-add. Film grain 0.032 is LUMINANCE-SCALED
  (smoothstep(0.08, 0.45, lum): invisible on near-black backgrounds — the
  dither pattern itself read as banding/mottle there — full in mids and
  highlights). All dither/noise (grain, god-ray march) uses
  Interleaved Gradient Noise `ign()`, NEVER a sin-hash (fract(sin(dot)·
  43758)): at grain frequencies the sin-hash aliases into a visible lattice
  moire on smooth gradients. A final ±0.5 LSB full-range IGN dither breaks
  any residual 8-bit contour steps. The background is a procedural
  float-precision gradient quad (bgQuad — clip-space ShaderMaterial with
  tonemapping + colorspace chunks, "the HDR way" per User: the old 8-bit
  canvas texture posterized into bands, and dithering it added noise the
  User rejected). Keep the occlusion fade — a flare leaking through the
  snowman reads as a bug. Don't crank CA/grain/dust (product-demo
  tasteful).
- **Aurora shader outputs LINEAR colors** (sRGB→linear conversion in-shader,
  muted palette 0.06/0.32/0.18 + 0.22/0.12/0.40): it feeds the HDR composer
  pipeline, so raw display constants get gamma-amplified by OutputPass into
  bright banded curtains — that WAS the "concentric banding" the User
  rejected (diagnosed via flank-strip profiling: aurora-on flanks 78-85/255
  vs aurora-off 7-24). Any future custom ShaderMaterial in this scene must
  output linear values (or carry the tonemapping+colorspace chunks) — the
  same rule bgQuad follows.
- **Dome glass shader ALSO outputs LINEAR** (fixed Dec 21 — the dome was
  MISSED in the e6bada8 aurora sweep): its rim/spec/fire-glow constants
  (0.55/0.68/0.85 + irid, 1.0/0.98/0.92, 1.0/0.62/0.25) were raw
  display-space values feeding the composer → OutputPass gamma-amplified
  them → the fresnel rim gradient posterized into CONCENTRIC BANDS hugging
  the dome (User: "banding around the dome"). Diagnosed by A/B elimination
  (arcs persisted bloom-off, vanished dome-off → the dome shader's own
  output) + 14× contrast stretch (discrete parallel bands → smooth after
  fix). Fix: in-shader `sRGBToLinear()` on all four constant sites. The rim
  is now correctly DIMMER (physically right) — do NOT re-gamma-amplify it
  to "brighten" it; that reintroduces the banding. Dome still reads as
  glass (vision-gated: thin cool rim, transparent body, not milky).

## Verification harness (scripts/)

- `verify_probe.py` — boot + state + music + shake check via CDP
- `capture_gallery.py` — 16-shot feature gallery (screenshots/; shot 09 is a
  DOM clip close-up of the split LIGHT/MUSIC control bar; shot 11 is the
  boy-figure hero close-up — the product-photo hold pose; shot 12 is the
  help panel open, captured at a 760px-tall emulated viewport so every row
  fits without its scrollbar; shot 13 pins the glint flashes on; shot 14 is
  the keyboard-focus-ring DOM clip — trusted Tab, live-rect coords so it is
  viewport-size robust; shot 15 is the day19 jingle-bell close-up — music on
  via trusted click, sway phase pinned via setBellPhase(1.122) for a
  deterministic mid-sway frame; shot 16 is the day24 dome-frost mid-distance
  natural framing — frostLevel asserted > 0.9 before the shot)
- `capture_boy.py` — single-shot boy close-up (un-clamps OrbitControls
  minDistance so the pose can be inspected up close; takes an output path +
  optional `cam` override)
- `test_audio_gestures.py` — trusted-click audio-path test (4 phases)
- `test_music_pulse.py` — trusted-click music-reactive garland pulse test
  (3 phases: off → pulse 0; on → pulse oscillates with the notes; off again
  → pulse decays to 0)
- `test_bell_sway.py` — day19 jingle-bell sway test (4 phases: fresh load →
  music off, bellSway 0 + bells at exact rest rotation; trusted music-toggle
  click → ctx running, bellSway rises >0.5 and bells.rotation.z swings
  >0.004 rad over 3s of samples; toggle off → bellSway decays to 0 and the
  bells return to EXACT rest (rz/rx === 0); zero errors). The sway is the
  music-box charm: bells sway while the music ACTUALLY sounds (same
  audio-clock gate as the garland pulse — no sound, no dance), kicked by
  musicPulse on each note. `setBellPhase(t)` pins the sway phase for
  deterministic captures (gallery shot 15).
- `test_music_swirl.py` — day26 music-reactive swirl test (trusted clicks;
  phases: fresh load → music off, musicSwirl/glitterKick 0 + glitterBright
  === 0.85 EXACT; trusted music-toggle click → ctx running, musicSwirl
  eases to ≥0.98 (poll — the sim clock crawls under SwiftShader), ORBIT
  PROOF via the median per-frame glitter angle delta measured in an OFF
  window BEFORE and an OFF window AFTER the ON window: the population
  drifts faster over time (differential rotation — respawns enter at the
  dome top, small radius → fast omega), so the lift ratio uses the
  GEOMETRIC MEAN of the two OFF medians as the age-matched baseline
  (measured 1.368 vs the 1+0.35 theoretical 1.34); glitterKick oscillates
  with the notes (max >0.03, spread >0.005) and glitterBright stays in
  [0.85, 1.071] — the sub-bloom cap (0.85 + 1×0.22 < the 1.25 threshold);
  toggle off → musicSwirl decays to EXACT 0, kick 0, bright === 0.85
  EXACT; zero errors). MEASUREMENT PITFALL (learned here): the angle delta
  must be normalized PER FRAME — the window delta accumulates ~0.02
  rad/frame × ~20 frames ≈ 0.4 rad, so a raw-window filter (|d| < 0.2)
  discards nearly the whole population (measured 20/3800 survivors).
- `test_music_clock.py` — day27 audio-clock honesty test (trusted clicks +
  key; 7 phases: fresh load → music off, ctx none, bar hidden; trusted
  music-toggle click → ctx running, bar ADVANCES while running (sampled
  ~2 s apart); `ctx.suspend()` → bar FREEZES exactly across a 3 s wall-clock
  wait AND `ctx.currentTime` is truly frozen (proves a real suspension, not
  a stalled bar) + pulse decays to ~0; `ctx.resume()` → bar advances again
  from the frozen point, same songIndex; CYCLE-GATE PROOF: trusted '8' key →
  song 8, suspend + rewind `audioStart` so the audio position is past the
  song's end while blocked, wait for the cycle timer's natural fire (~17.8 s)
  → songIndex must NOT advance (the old wall-clock timer silently skipped the
  song) + re-arm loop stays tracked (`timers` small, no leak); resume → gate
  advances 7→0 within ~1.5 s; music off → playing false, pill hidden,
  `timers.length === 0` (re-arm loop killable); zero errors). The `audioStart`
  rewind is a controlled fast-forward of the AUDIO position only (note
  schedule untouched) — it exercises the gate's pos branch without an 18 s
  natural wait per assertion. Phase 5b additionally proves the `pos < t`
  WAIT branch with the ctx RUNNING (audioStart shifted +10 s into the future
  so the natural ~18.6 s fire lands mid-song: songIndex must stay, and
  0 < audioPos < totalDur at the sample). NOTE (resolved by day28 — the
  iOS `'interrupted'`-state fallthrough + missing `statechange` listener
  documented here were the day28 improvement; see test_music_interrupt.py):
  musicClickAction's resume branch used to check `ctx.state === 'suspended'`
  exactly, so an iOS `'interrupted'` context (call / audio focus) fell
  through to toggling music OFF, and there was no ctx `statechange`
  listener — after an interruption ended, the switch's pending class / hint
  text could stay stale until the next interaction. day28 handles both
  (`'interrupted'` joins `'suspended'` in the resume branch + playSong's
  resume attempt; a `statechange` listener in ensureCtx() re-syncs
  syncSwitchUI + updateHint on every gesture-less transition).
- `test_music_interrupt.py` — day28 iOS-interruption honesty test (6 phases +
  zero-error gates, ALL trusted CDP input except the documented suspensions):
  fresh load → music off, no pending; trusted toggle click → ctx running,
  song 1, switch ON not pending; `ctx.suspend()` with NO click → the
  statechange listener (day28) flips the chrome by itself within a bounded
  poll — pending class + "🎵 tap for music" label + "tap anywhere" hint,
  aria-checked stays true (pre-day28 nothing listened, chrome went stale);
  `ctx.resume()` → pending cleared, label/hint restored, no click; phase 5
  (the core fix): Chrome has no real 'interrupted' state (WebKit-only), so
  the test shadows the instance `state` getter with a configurable own
  property returning 'interrupted' (the real context keeps running — same
  simulation class as test_music_clock's audioStart rewind) plus a resume()
  call-count spy; trusted '3' key first (songIndex 2, so the
  songIndex-unchanged assertion is meaningful), then a trusted switch click
  must take the RESUME branch: resumeCalls ≥ 1, #sr-live becomes "Music on —
  tap anywhere to start the music" (only reachable via the resume branch's
  musicAnnounce(); the pre-day28 fallthrough announced 'Music off' and
  killed the song), musicOn/playing stay true, song stays, notes stay
  scheduled; the shadow is deleted and the readback asserts the prototype
  getter is restored (own:false, state 'running'); music off → everything
  cleared, no stale pending, timers 0). The shadow/restore is standard JS
  semantics (`state` lives on BaseAudioContext.prototype; deleting the
  configurable own getter restores the chain).
- `test_sr_announce.py` — day20 screen-reader announcement test (5 phases +
  zero-error gate: fresh load → #sr-live exists role=status aria-live=polite,
  empty at boot; trusted music-toggle click → announces "Now playing:
  Jingle Bells, song 1 of 8" + tracklist row 0 highlighted; trusted '2' key →
  song-2 announcement + highlight moves; trusted toggle off → "Music off" +
  NO stale .playing rows (the stale-highlight fix) + pill hidden; trusted '5'
  key with music OFF → announces song 5 DIRECTLY (the skipAutoPlay fix — no
  stale song-1 announcement first)). All interactions use REAL trusted input.
- `test_visibility_pause.py` — render-loop pause test (3 phases: live loop
  climbs; simulated hidden → frameCount frozen; visible → climbs again)
- `test_context_loss.py` — WebGL context-loss test (3 phases: live loop;
  forced `WEBGL_lose_context` loss → frameCount frozen + honest banner +
  `contextLost` true; restore → loop resumes, banner cleared, scene draws
  again with zero errors)
- `test_smoke.py` — campfire smoke-wisp test (3 phases: light on → wisps
  visible with opacity; light off → smokeLevel eases to 0, wisps invisible;
  light back on → wisps recover; zero errors throughout). NOTE: the ease is
  frame-rate bound — SwiftShader needs long drains (~25 s), don't tighten.
- `test_snow_out.py` — outdoor snowfall test (5 phases: night → snowNight eases
  to 1 + points visible + uTime advancing; draw-call delta of exactly 1 when the
  Points object is removed (objective render proof — FROZEN measurement since
  day21: pauseLoop + manual reset+render, because live-frame measurement drifts
  ±1-3 calls when falling snowflake/dust sprites cross frustum boundaries
  mid-window); day → snowNight 0 + pass skipped; night again → recovers;
  `?nosnowout=1` → off from the start; zero errors). Uses the counter-variable
  + drain pattern (the CDP bridge does not resolve promise-returning evals).
- `test_resize_coalesce.py` — day21 resize-coalescing test (5 phases: fresh
  load baseline; 50-event synthetic burst → ≤3 applies, not 50, pending
  cleared; REAL viewport change via Emulation.setDeviceMetricsOverride →
  canvas backing store + camera.aspect reach the exact end state; resize
  during a simulated hidden pause → pending survives, applies on resume
  (≥1 apply, no loss) with the loop climbing again; override cleared → canvas
  back to window size; zero errors). Reads `__mirror.resizePending/resizeApplies`.
- `test_fir_snow.py` — day22 snow-dusted-fir fidelity test (4 phases: fresh
  cache-busted load → the 4 interior firs exist as 12 vertex-colored cones,
  all visible, and the day22 snow gradient is live — fir-cone tip vertex
  color reads pale (linear r > 0.6; pre-day22 tip-only dusting gave ~0.48),
  proving the code under test runs; default home-view capture → the fir band
  behind the figures shows the firs reading (pale-pixel count >= 6000;
  pre-fix ~5550 with firs invisible, day22 ~6600) and NOT blown out (mean
  luminance <= 140 — albedo-only fix); LIGHT off → firs stay scene geometry
  and the band darkens with the scene (pale drops); zero errors). Pairs with
  `fir_band_probe.py` (the viewport-ratio pixel-band prober; run it with
  `/usr/bin/python3 -I` — the venv PIL is broken). day24 HARNESS FIX: the
  band's pale count carries ±500-640 sd of fire-flicker/snowfall-phase
  variance even with identical code (measured: 18 captures, min 5391 / max
  7356; a single-capture gate false-failed ~1 run in 5, and even a mean-of-3
  once — 5888 on a globally dark load); phase 2 now takes the MEAN of 6
  captures at 2.0 s drains (sd shrinks ~√6 → ~0.3% false-fail; threshold
  6000 unchanged, mean_lum checked on every capture) — same hardening class
  as day21's frozen test_snow_out measurement. The deterministic structural
  phase-1 tip-color check remains the primary day22-regression gate. NOTE:
  `new-version.sh`
  now auto-bumps the in-page `version: 'dayN'` marker to match the new day
  folder (the version-gate tests derive the expectation from the `latest`
  symlink), so a stale marker can no longer fail `test_sr_announce` /
  `test_keyboard_a11y` on a version bump.
- `test_shadow_throttle.py` — day14 throttled-shadow-map test (5 phases:
  autoUpdate===false + steady-state needsUpdate consumed; A/B draw calls prove
  the depth pass costs ~34 calls that throttling skips and reverting restores;
  arming needsUpdate re-renders on demand (peak recorder); GPU context
  restore re-arms + loop resumes; `?lite=1` shadowMap disabled + clean boot).
  Uses `Network.setCacheDisabled` so it provably runs the code under test.
  NOTE: the shadow map is throttled (`shadowMap.autoUpdate=false`) — if a
  future change adds or animates a SHADOW-CASTING object, call
  `markShadowsDirty()` at its invalidation point or its shadow will freeze.
- `test_glints.py` — day15 firelight-glint test (5 phases: light on + peak
  pinned → every glint visible/opaque; LIGHT off → level 0 + hidden; light on
  again → recovers; natural twinkle fires in ≥2/8 samples; `?noglint=1` off
  from the start; zero errors). Glints are CHILDREN of their host decor meshes
  (star/bells/baubles/cane) with provably-outside local offsets — no world
  math, no burial. Sub-bloom by design (peak additive ~0.7 < 1.25 threshold);
  while LIGHT is on all glints stay `visible` (opacity 0 when dark) so the
  per-frame draw-call count is constant — test_snow_out's delta-1 proof relies
  on that.
- `test_glint_music.py` — day30 music-reactive glint test (8 phases; trusted
  clicks for the music toggle; glintPeak pinned so flash===1 and the kick
  formula is exact: fresh load → music OFF, glintKick === 0 EXACT + every
  glint matches the KICK-FREE formula bit-for-bit (maxDev < 1e-9) + maxOp
  capped at the 0.70 rest ceiling (no floor leak at rest); trusted music click
  → poll glintKick > 0.05, then ONE frame-consistent eval (glintKick is
  latched by updateGlints next to the material writes — no rAF frame can land
  mid-eval) proves every glint matches the KICK formula
  min(1, base·level + 0.20·kick·level) / size·comp·1.22·(1+0.22·kick) to
  <1e-9 with maxOp ≤ 0.9001 (sub-bloom budget) — the formula match IS the
  wiring proof (an unwired kick term deviates by ~0.20·kick ≫ 1e-9; absolute
  lower floors would be flaky because the kick sits mid-decay at the probe
  moment); ctx.suspend() → kick decays to 0 EXACT + kick-free formula (the
  no-sound-no-dance gate on the new path, inheriting the day28
  interrupted-state fix); ctx.resume() → kick rises + formula holds; LIGHT off
  while the kick is live → every opacity === 0 (the kick multiplies by
  glintLevel — it can never leak through the LIGHT gate; note the probe skips
  the scale formula when glintLevel ≤ 0.01 because the day15 early-return
  freezes scale on invisible sprites); light back on → recovers; music off
  again → kick 0 EXACT + rest formula bit-for-bit; `?lite=1` clean boot
  (8 glints). The kick rides musicPulse — the same audio clock as the garland
  pulse (day5) / bell sway (day19) / swirl (day26) — so at rest (music off,
  suspended, 'interrupted', or no onsets) the glints are bit-identical to
  day29 and ?ff captures stay deterministic (music cannot be on at boot).
- `run_regression.py` — sequential whole-suite runner (every test above
  against the shared :9333 Chrome, one tab per test, collected PASS/FAIL +
  durations; `python3 scripts/run_regression.py [test ...]` for a subset).
  Use it instead of N hand-run invocations for the pre-push regression gate.
- `test_keyboard_a11y.py` — day16 keyboard-accessibility test (7 phases: ARIA
  DOM reachability — switches role=switch+tabindex, ✕ buttons role=button,
  8 song rows role=button; trusted Tab paints the styled gold :focus-visible
  ring; Space on a focused switch toggles WITHOUT shaking the globe (the
  double-trigger fix); Space on a native button activates it — the old global
  preventDefault swallowed it; Space with nothing focused still shakes;
  panel ✕ closes via trusted Enter and Space; zero errors). NOTE: the global
  Space handler deliberately IGNORES Space when a control is focused — do not
  "fix" it back; the shake is the no-control-focused shortcut. Reset ALL FOUR
  wobble components (x, z, velX, velZ) between shake-sensitive phases — the
  spring re-kicks velocity from a leftover position, and the decay crawls on
  the SwiftShader sim clock.
- `test_reset_view.py` — Reset View test (5 phases: homeView == boot pose +
  resetView() converges; wheel cancels an in-flight tween; trusted click on
  🎯 Reset converges; trusted `r` key converges; `?cam` launch homes to the
  ?cam pose; zero errors). Disables damping on the rig for deterministic
  asserts (auto-rotate damping residual would leave a ~0.07-unit settle
  offset) — shipped defaults untouched.
- `test_help_panel.py` — Help panel test (5 phases + zero-error gate: trusted
  `?` keydown opens #helppanel; trusted Escape closes it; trusted click on
  ❓ Help opens + ✕ closes; `?` swaps out of an open tracklist (exclusivity);
  hint pill mentions "? for help"). All interactions use REAL trusted input —
  panel state is read from the DOM, never from a debug hook.
- `capture_smoke.py` / `frozen_ab_smoke.py` / `ab_diff.py` / `side_by_side.py`
  / `crop_upscale.py` / `downscale.py` — smoke QA harness: dedicated column
  close-up, frozen same-time composer A/B (isolates the smoke from animation
  phase noise), pixel diff, labeled side-by-side composite, crop+upscale and
  sheet downscale helpers.
- `test_reduced_motion.py` — prefers-reduced-motion test (7 phases: default
  auto-rotate on; live OS flip → auto-rotate off + Spin unlit; reload under
  emulation → same; Spin opt-in under RM then absorbed OS flip (manual choice
  stands, flag consumed); shake under RM → calm swirl 0.45, zero zoom-pulse,
  zero wobble; emulation cleared → normal shake restored)
- `test_arrow_orbit.py` — day23 arrow-key camera-orbit test (7 phases +
  zero-error gate over every probe: trusted ArrowLeft ×3 rotates theta exactly
  −3×ARROW_ORBIT with radius/phi unchanged and no shake; ArrowRight ×3 returns
  home; ArrowUp raises the camera and ArrowDown ×40 clamps phi at exactly
  controls.maxPolarAngle (1.52 — the camera can never go under the table); an
  in-flight reset glide is cancelled by an arrow key; the help panel keeps the
  arrows for scrolling while focus is inside it (theta must not move) and
  Escape restores orbiting; the help panel documents the keys). QA rig disables
  autoRotate + damping via eval (test_reset_view pattern) — shipped defaults
  untouched.
- `test_frost.py` — day24 dome-frost sparkle test (5 phases + zero-error gate
  over every probe: light on + frostPeak pinned → frostLevel eases to 1, all
  26 sprites visible/opaque, and the structural triple holds — every sprite is
  a domeGroup child (rides the shake wobble), ON the glass sphere (world
  distance from the dome center in tolerance), and inside the y 4.10-7.40
  visible band; LIGHT off → frostLevel 0 + hidden; light on again → recovers;
  natural shimmer (peak off) → the sin^6 swell fires (≥2/8 samples maxOp >
  0.25), the 0.30 floor keeps every sprite breathing (global min > 0.08 —
  frost never blinks off), and the swell varies (max−min > 0.10);
  `?nofrost=1` → off from the start). QA uses setFrostPeak via eval — the
  shimmer itself is pure f(time), ff-safe like the glints.
- `make_gallery_sheet.py` — labeled contact sheet of the gallery for one-pass vision triage
- `test_multitouch.py` — day29 multi-touch tap robustness test (14 checks,
  ALL real CDP touch/mouse input — synthetic PointerEvents
  cannot prove pointer-capture behavior): fresh load -> shakeCount 0, zero
  errors; fast tap (explicit input-time stamps, 80ms delta) -> registers;
  JANK tap (touchStart ts=T + 1.5s REAL gap + touchEnd ts=T; input delta 0ms,
  handler delta ~1500ms) -> registers [day28 build EATS this tap — the
  discriminating regression gate, red/green proven: day28 EATEN -> day29
  REGISTERED]; two-finger pinch -> mid-gesture hasPointerCapture TRUE for BOTH
  pointer ids (invariant guard — Chrome 159 MASKS the vendored r169
  first-pointer-only-capture asymmetry via implicit touch capture, measured
  day28 pinch = both captured/zero errors, so this is a guard, not a
  discriminator; the fix removes the dependence on implicit capture entirely),
  pinch NEVER shakes (single-pointer guard), zero errors + controls.state NONE
  + _pointers empty (cleanup ran); tap after pinch -> registers (bookkeeping
  recovered); single-finger drag -> no shake; pointercancel recovery (a
  cancelled touch leaves no latched bookkeeping — the next tap still
  registers); mouse drag after pinch -> orbit alive (theta moved); zero errors
  on the gesture page (read BEFORE the
  ?lite=1 nav); ?lite=1 boots clean; zero errors on the final reload.
  CDP timestamp note (measured here): Input.dispatchTouchEvent's timestamp
  param is in SECONDS (e.timeStamp = param*1000 ms), and default-ts dispatch
  adds ~400ms latency under SwiftShader — tap phases use explicit
  time.time()-based stamps for deterministic input-time deltas. Debug hook:
  shakeCount (monotonic — shakeEnergy decays and the sim clock crawls, so the
  count is the only deterministic "a shake fired" proof).
- `test_robust_guards.py` — day25 degenerate-state guards test (5 phases + zero-error
  gates: runtime degenerate viewport — innerWidth/innerHeight overridden to 0 via
  saved-and-restored descriptors (NEVER `delete` — the own accessor is gone for good),
  dispatch resize → applies FROZEN + pending stays true + aspect/canvas UNCHANGED, then
  restore → exact end state; silent size change DURING a pause (no resize event — the
  bfcache/rotation case) → resumeLoop re-arms and the missed resize applies on resume;
  degenerate BOOT via addScriptToEvaluateOnNewDocument → module still signs in, aspect
  === 1 (finite, never NaN), canvas >= 1px, retry armed, then script removed + reload →
  normal boot; error storm → one error paints immediately (counted/stored/no suppressed
  line), 200 more in one eval → __errCount exact (201), __errs capped at 12, suppressed
  line correct (189), banner DOM bounded, render loop still climbing, zero non-synthetic
  errors). Tab close in finally — a mid-test exception can never leak a target holding
  the viewport override on the shared :9333 Chrome.