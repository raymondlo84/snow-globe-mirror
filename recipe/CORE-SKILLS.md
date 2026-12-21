# Core skills

Everything you need to build — and safely evolve — a project like
`snow-globe-mirror`, grouped by domain. Each entry says *where it's used in this
build* and *why it matters* (usually: the trap that catches you).

Skills marked 🔬 caused the most rework when done wrong. Study those first.

---

## A. 3D graphics & rendering

**A1. three.js (r169) — scene construction.** 🔬
Scene graph, geometries, materials, lights, cameras, `GLTFLoader`, ES modules +
import map, no build step.
- *Here:* the entire scene is one `src/main.js` (~2,600 lines): dome-glass
  shader, snowman + figures, tiered tree base, garland lights, campfire,
  particles, bloom composer, music HUD, `animate()` loop.
- *Why:* r169 uses physically-based light units (PointLight in **candela**) —
  values from older tutorials are off by orders of magnitude. `THREE` is **not
  a global** in ESM, so probes must read `obj.matrixWorld.elements[12/13/14]`
  and find materials via `scene.traverse`.

**A2. WebGL & render targets.**
Framebuffers, drawing buffers, `HalfFloatType` render targets, reading
`gl.DEPTH_BITS` / `renderer.info`.
- *Here:* the post chain renders into half-float HDR targets; the background is
  a clip-space fullscreen quad; a boot watchdog catches module-load failure.
- *Why:* knowing the scene renders into an offscreen HDR buffer (not the screen)
  is the key that unlocks all of section B.

**A3. GLSL shader authoring.** 🔬
Vertex/fragment shaders, uniforms/varyings, fresnel, `pow`/`clamp`, noise,
dither.
- *Here:* dome glass (fresnel rim + specular + iridescence), aurora curtains,
  the background gradient quad, and the whole `LensShader` post pass (a dozen
  effects in one fragment shader).
- *Why:* `pow(1.0 - abs(dot(N,V)), k)` goes **negative-base on fast-math mobile
  GPUs → NaN → flickering black patches**. Clamp `NdV` to `[0,1]` *before*
  `pow`. And any shader writing into the composer must output **linear** values
  (see B1) — this is the single most repeated lesson in the project.

**A4. Post-processing pipeline.** 🔬
`EffectComposer`, `RenderPass`, `UnrealBloomPass`, `ShaderPass`, `OutputPass` —
ordering, and where tone-mapping actually happens.
- *Here:* `RenderPass → UnrealBloomPass → OutputPass (ACES + colorspace) →
  custom LensPass`.
- *Why:* `OutputPass` tone-maps + color-encodes **everything at the end of the
  chain**. A material that pre-encodes its own output gets double-processed.
  Bloom threshold operates in **linear** space.

**A5. Lighting & materials.** 🔬
PointLight (candela), emissive materials, `MeshStandardMaterial` vs
`ShaderMaterial`, additive-blend sprites, bloom-threshold interaction.
- *Here:* the campfire (emissive cones + point lights + glow sprites), colorful
  garland (linear values >1.0 so peaks cross the bloom threshold), warm accent
  PointLights on the gift box and teddy bear.
- *Why:* **additive sprites stack into white blowouts** (keep clusters sparse,
  sub-bloom, opacity-capped). Stacked emissives **sum against** the bloom
  threshold. Sprites give *presence* but cast no light — a decoration that must
  actually be lit needs a real PointLight (≥0.7 units off small objects to avoid
  hotspots).

## B. Color science — the deepest, most mistake-prone domain

**B1. Color spaces & gamma — sRGB vs linear.** 🔬🔬
The sRGB transfer function, sRGB↔linear conversion, why the composer expects
linear, `outputColorSpace`.
- *Here:* the project's #1 rule — **any custom ShaderMaterial feeding the HDR
  composer must output LINEAR values** (or carry the `tonemapping` +
  `colorspace` chunks). In-shader conversion:
  `mix(c/12.92, pow((c+0.055)/1.055, 2.4), step(0.04045, c))`.
- *Why:* this bug bit **twice** (aurora, then the dome): raw display-space
  constants written into the composer get **gamma-amplified by OutputPass** →
  bright, banded, blown-out gradients. It was the root cause of the "banding"
  the user rejected. Fix the color space first; dithering is not the cure.

**B2. HDR rendering & tone mapping.** 🔬
Half-float targets, values above 1.0, ACES filmic tone mapping, exposure,
highlight roll-off vs clipping.
- *Here:* the scene **always renders in HDR internally**; ACES is applied at
  `OutputPass`; the ✨ HDR toggle scales exposure.
- *Why:* ACES **rolls highlights off gracefully** — that's why *pre-tonemap
  exposure* is the safe brightness knob, and *post-tonemap gain* is not (it
  hard-clips and lifts darks = milky).

**B3. Banding & dithering.** 🔬
8-bit quantization, Interleaved Gradient Noise (IGN), luminance-scaled grain,
±0.5 LSB dither, float gradients.
- *Here:* IGN everywhere (**never** a sin-hash), luminance-scaled film grain,
  a final ±0.5 LSB full-range dither, and a float-precision background quad.
- *Why:* sin-hash dither (`fract(sin(dot(p,·))·43758)`) **aliases into a visible
  lattice moiré** at grain frequencies. Dither on near-black reads as mottle —
  scale grain by luminance (`smoothstep(0.08,0.45,lum)`). And banding is
  usually a color-space bug (B1), not a dithering problem.

**B4. Brightness control — the three knobs.** 🔬
Pre-tonemap **exposure** (the pixel knob — every pixel up, ACES rolls off,
safe) · post-tonemap **gain** (avoid — milky + clips) · scene-level
**emissive/lights** (the relight — powerful, dangerous). The emitter's core
factor is the **product** of the emissive and exposure scales.
- *Here:* HDR mode = exposure ×1.30 + fire emissive ×1.10 (a joint budget);
  "brighter but not over exposed" = raise the pixel knob and keep the warm
  clip color's **G channel under ~1.0** after scaling.
- *Why:* "higher brightness" ≠ "more clipping." An all-channel-clipped white
  mass gets rejected as overexposed *even when "max brightness" was asked for*.
  Lowering emissive alone can't save an exposure-driven close-up blowout
  (the additive stack dominates).

**B5. Wide gamut & platform HDR.**
Display-P3, `gl.drawingBufferColorSpace`, platform-support research.
- *Here:* the ✨ HDR toggle = Display-P3 output (three.js r169
  `DisplayP3ColorSpace` encodes the gamut matrix + auto-tags the buffer) +
  exposure scaling, with a capability-check fallback to sRGB.
- *Why:* true per-pixel HDR (PQ/HLG above SDR white) is **not available from a
  WebGL canvas on iPhone Safari** (WebKit bug 276502). **Never claim the toggle
  produces "true HDR" on an iPhone** — it produces wide gamut + extended range.
  Research platform status before making any capability claim.

## C. Verification & debugging

**C1. Headless browser testing (CDP).** 🔬
Chrome `--headless=new --remote-debugging-port`, driven over the Chrome DevTools
Protocol (navigate, eval, screenshot, real input events), SwiftShader software
GL.
- *Here:* `scripts/verify_probe.py` + a CDP driver prove boot/state/music/shake
  on every run, before any push.
- *Why:* you cannot verify a WebGL scene by eye. Beware tab throttling (rAF
  pauses ~5–10 s after navigation), stale tabs (assert `location.href`), and a
  managed browser that may expose **no WebGL at all** — launch your own Chrome
  with `--enable-unsafe-swiftshader --use-angle=swiftshader`.

**C2. Vision-based QA.** 🔬
Using a vision model as a QA gate — multi-angle, A/B, one targeted question per
round, contact-sheet triage.
- *Here:* every visual change passes a vision gate (default + close-up +
  gallery sheet); model swaps pass a **two-distance** gate.
- *Why:* vision **misses small dark objects** in grainy low-res renders — one
  "not visible" verdict is not evidence; confirm with numeric probes. Verdicts
  flip between rounds, so ask ONE targeted question and make ONE structural
  change per round.

**C3. Numeric pixel forensics.** 🔬
numpy strip/radial profiling, 8–16× contrast stretch, A/B elimination,
percentile stats.
- *Here:* this cracked the banding — strip profiling across pipeline variants,
  amplified diff heatmaps, and 14× stretched crops that made discrete bands
  unmistakable.
- *Why:* vision panels **cannot rank coexisting artifacts** — numbers can. Match
  the profile axis to the band orientation (per-column steps miss horizontal
  bands), mask DOM overlays (caption cards pollute strips), and isolate by
  pixel measurement, not vision A/B.

**C4. Debug instrumentation.**
`window.__mirror` hooks, URL params (`?cam`, `?ff`, `?bloom`, `?flare`, `?hdr`,
`?lite`), state readback, on-page error banner, boot watchdog.
- *Here:* every feature is probeable — `__mirror.setHdr/setNight/shake`,
  `glbStatus`, `auroraSkyUniforms`, `lensPass`, `bloomPass`.
- *Why:* instrumentation turns "looks broken" into "read the state." Assert the
  state variable and renderer values in **both** directions — vision reads the
  frame, the state object reads the truth.

## D. Web platform & audio

**D1. WebAudio synthesis & the autoplay policy.** 🔬
`AudioContext`, oscillator scheduling, gesture-gated audio, suspended-context
handling.
- *Here:* a music-box synth plays the product's 8-song cycle; **MUSIC is off by
  default** and flipping the toggle *is* the user gesture that creates the
  running `AudioContext`.
- *Why:* browsers hard-block sound with zero interaction, and a control that
  reads "ON" while making no sound reads as **broken**. The toggle must honestly
  represent state in every dimension (pulsing "tap for music" when suspended).

**D2. MIDI parsing.**
Note-on/off events, running status, tick→time conversion.
- *Here:* melodies extracted from CC0 carol MIDI arrangements; a `0x80`
  note-off parser bug was found and unit-tested.
- *Why:* music features need **verified note data, never a memory
  transcription**. Unit-test the parser against reference note tables.

**D3. Browser serving & caching.**
No-cache static server, ES-module caching, `file://` limits, cache-busting.
- *Here:* `serve.py` (no-cache, port 8473) is the only recommended runner.
- *Why:* plain `http.server` sends no cache headers, so **iOS Safari keeps stale
  ES modules** and a fix looks ineffective. `file://` breaks the import map.
  Always assert the new code is live in-page before believing a verification.

## E. 3D assets

**E1. GLB/glTF models & CC0 sourcing.** 🔬
`GLTFLoader`, bbox normalization, scaling, license verification (CC0 / public
domain), hand-built fallbacks.
- *Here:* snowman, gift box, and teddy bear are CC0 GLBs loaded via
  `loadModelGLB()` with hand-built fallbacks; the candy cane + bells **failed
  the gate** and stayed hand-built.
- *Why:* shot models **change read at scene scale** — always pass a two-distance
  vision gate (close-up AND gallery distance). Document rejected candidates in
  code + README + DAILY.md so no future round retries them.

**E2. Procedural textures & geometry.**
Canvas textures, `ExtrudeGeometry`, `Points` particle systems, sprite textures.
- *Here:* every flare/ghost/glow texture is a procedural canvas (zero assets);
  glitter/flake particles, the extruded star, the frond rings.
- *Why:* procedural = no asset pipeline, no licensing, instant load. Point
  sprites have a scale trap at distance (sub-pixel "wire" artifacts).

## F. Engineering & workflow

**F1. Git & GitHub.**
Repos, branches, commits, day-versioned snapshots, `latest`→`dayN` symlinks,
immutable day folders.
- *Here:* `day1/day2/day3/` snapshots; `new-version.sh` stamps the next day;
  you edit `latest/src/main.js`, **never** a hardcoded `dayN/` path.
- *Why:* the daily cron **repoints `latest` underneath you** — a fix written to
  a stale `dayN/` path lands in an archive and never reaches the served scene.

**F2. GitHub Pages publishing.** 🔬
Static-site publishing, the `node_modules` 404 gotcha, de-symlinking,
worktree-based builds, import-map rewriting.
- *Here:* `scripts/publish-pages.sh` → `gh-pages` branch →
  `raymondlo84.github.io/snow-globe-mirror`; three.js published under
  `vendor/`.
- *Why:* GitHub Pages **404s every `node_modules/` path** and won't follow
  symlinks. Publish real files under a served path and rewrite the import map.

**F3. Automation & the daily loop.**
Cron jobs, an instruction-sheet file (DAILY.md), verify-before-push gates,
continuity between runs.
- *Here:* a daily 6:00 AM cron reads DAILY.md — one focused improvement, fully
  verified, pushed **only if every check passes**.
- *Why:* automation without gates ships regressions. The instruction sheet
  encodes the user's non-regressable decisions so future runs (or other agents)
  can't undo them.

**F4. Two-round code review.**
Parallel reviewers with non-overlapping foci → fixes → a fresh reviewer on the
fixed code.
- *Here:* the user's standing gate before final delivery.
- *Why:* one review pass misses what a second catches. Hand round 2 the round-1
  fix list **plus** a fresh-eyes mandate.

## G. Product & research

**G1. Product research & fidelity.** 🔬
Sourcing official photos (from the **brand** site — retailers bot-wall
scrapers), SKU disambiguation, reading marketing overlays as spec data, and a
fidelity-comparison loop against the photo.
- *Here:* the whole globe was reverse-engineered from the Glitzhome listing +
  photos — proportions, poses, decorations, the exact 8-song tracklist, switch
  positions, timer specs.
- *Why:* the official photo set **is** the spec. Retailer copy conflates
  near-identical variants. Iterate against the photo, not memory — one targeted
  vision question per round.

**G2. Technical writing & documentation.**
README (purpose + feature gallery), instruction sheets, same-commit discipline.
- *Here:* a README with a purpose section ("one product image → living demo") +
  a 10-shot feature gallery; DAILY.md as the constraint sheet.
- *Why:* a deliverable ships with its story. Screenshots + README must be
  updated in the **same commit** as the code — they may never lag.

## H. Working discipline — the meta-skills that made this work

- **Verify before you claim.** Climb the ladder: syntax → liveness → render
  proof → A/B diff → behavior → **vision last, never alone**. Push only after
  every check passes; report a blocker instead of pushing a failure.
- **Deep investigation before answering.** Read/search all relevant code and
  docs before you speak. A quick guess loses to thorough research every time.
- **Lighting/tuning is a dialogue.** The user's *latest* directive defines the
  target. Verification gates protect previous fixes but **never override the
  latest directive**.
- **A feature too subtle to photograph is too subtle in the artifact.** If the
  camera can't capture it after 2–3 framing/timing attempts, boost the artifact
  (size/count/contrast) — or it doesn't exist for the user.
- **Never give up; make no mistakes.** Thoroughness over speed. Every "it
  works" is proven, not assumed.

---

**Go deeper:** the agent that built this carries two procedural skills with
code-level recipes — `xmas-snow-globe` (techniques §1–14) and
`headless-visual-verification` (the verification ladder + ~30 headless pitfalls
+ gallery QA). They live in the agent's skill store, not this public repo; this
folder is written to stand on its own.