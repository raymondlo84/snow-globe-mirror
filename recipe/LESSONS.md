# Lessons learned

Every hard-won lesson from building `snow-globe-mirror`, organized by domain.
Each entry: the **principle**, *what happened* (the root cause / concrete
example), and the **rule** that now governs the project. These are the mistakes
that cost real iterations — read the relevant section before you touch the
area.

Numbering is stable so you can cite a lesson (e.g. "see L3").

---

## 1. Color science & the HDR pipeline

**L1 — The composer expects LINEAR. Any custom ShaderMaterial must output
linear values.** 🔬🔬
- *What happened:* the scene renders into a half-float HDR composer;
  `OutputPass` applies ACES tone-mapping + sRGB encoding to **everything at the
  end of the chain**. The aurora shader wrote display-space color constants
  (`vec3(0.10,0.85,0.45)`) straight into that buffer. OutputPass treated them
  as linear and gamma-amplified them (0.85 linear ≈ 0.94 display) → bright
  teal flanks with sine-curtain bands — the "concentric banding" the user
  rejected. **The same bug hit a second time** in the dome-glass shader (see
  L2): it was missed in the first sweep.
- *Rule:* any custom `ShaderMaterial` feeding the composer outputs **linear**
  values — or carries `#include <tonemapping_fragment>` +
  `#include <colorspace_fragment>`. Convert display-space constants in-shader
  with `sRGBToLinear(c) = mix(c/12.92, pow((c+0.055)/1.055, 2.4),
  step(0.04045, c))`. **Audit every shader for this** — it is the #1 recurring
  defect.

**L2 — The dome was the second instance; sweep ALL shaders, not just the
obvious one.**
- *What happened:* after fixing the aurora, the user still saw "banding around
  the dome." The dome-glass shader's rim/spec/fire-glow constants
  (`(0.55,0.68,0.85)`, `(1.0,0.98,0.92)`, `(1.0,0.62,0.25)`, the iridescence)
  were also raw display-space → gamma-amplified → the fresnel rim gradient
  posterized into concentric bands hugging the glass.
- *Rule:* when you find one color-space bug, **grep the whole file for every
  `ShaderMaterial`/`gl_FragColor` and check each one**. One fix is never enough.

**L3 — Brightness has three knobs; pick the right one.** 🔬
- *What happened:* "make the fire brighter" can mean (a) **pre-tonemap
  exposure** — every pixel up, ACES rolls highlights off, *safe*; (b)
  **post-tonemap gain** — lifts darks (milky) and hard-clips, *avoid*; (c)
  **scene-level emissive/lights** — a real relight, *powerful but dangerous*.
  Pushing the fire's emissive to ×2.2 produced an all-channel-clipped white
  mass that swallowed the snowman — rejected even though "max brightness" had
  been asked for.
- *Rule:* the emitter's core factor is the **product** of the emissive and
  exposure scales. For "brighter but not over exposed," raise the **pixel knob**
  (exposure) and keep the warm clip color's **G channel under ~1.0** after
  scaling, so the core stays orange-hot instead of turning white.

**L4 — "Higher brightness" ≠ "more clipping."**
- *What happened:* the rejected ×2.2 fire pushed every color channel past 1.0;
  the result was a featureless white blob, not "bright fire."
- *Rule:* a brighter fire keeps its **shape and warm color** — the core may clip
  *warm* (orange), never *white*. The cone may clip; the neighboring hero
  (snowman) may not.

**L5 — The HDR toggle scales the base exposure; it never clobbers it.**
- *What happened:* the first HDR implementation set `toneMappingExposure`
  *to* the HDR value, so toggling HDR off dropped the default from 1.05 to 1.0.
- *Rule:* capture `BASE_EXPOSURE` once at setup; the toggle **multiplies** it
  (`BASE × 1.30` on, `BASE × 1.0` off). Off must restore the base **exactly**.
  Verify the readback in both directions.

**L6 — Never claim "true HDR" on iPhone Safari — it isn't possible from WebGL.**
- *What happened:* research (Dec 2026) showed true per-pixel HDR *display*
  output (PQ/HLG above SDR white) is unavailable from a WebGL canvas on iPhone
  Safari (WebKit bug 276502, reopened; Chrome = `chrome://flags` only; WebGPU
  HDR = Safari Tech Preview).
- *Rule:* the ✨ HDR toggle delivers **wide gamut (Display-P3) + extended range
  (exposure)** — document it honestly. The scene already *renders* in HDR
  internally (half-float targets); the toggle is the best *output* path WebGL
  can take on an iPhone today. **Research platform status before any capability
  claim.**

## 2. Banding — diagnosis & cure

**L7 — Banding is usually a color-space bug, not a dithering problem.**
- *What happened:* the instinct was to add dither noise; the user rejected it
  ("makes the images look wrong, keep the HDR way"). The real cause was
  display-space constants gamma-amplified by OutputPass (L1/L2).
- *Rule:* fix the **source** (linear output) first. Dither is the last resort,
  not the first.

**L8 — Diagnose banding with numbers, not just vision.** 🔬
- *What happened:* repeated "disabled X, artifact remains" vision verdicts
  never converged — several artifacts coexisted and each round removed one.
- *Rule:* extract **same-coordinate pixel strips** (numpy) from each pipeline
  variant and compare **absolute levels** (not just presence/absence) — the
  stage that moves dark-region levels by tens of /255 is the contributor.
  Absolute levels expose gamma/color-space bugs that look "smooth" in a panel.

**L9 — Contrast-stretch faint banding 8–16× before believing it's clean.**
- *What happened:* an 8–16× stretch of the dark region
  (`clip((v−lo)/(hi−lo)·255)`, lo/hi ≈ 1/14) made discrete parallel bands
  unmistakable where raw pixels read "clean" — and confirmed the fix (smooth
  falloff) afterward.
- *Rule:* stretch first; match the **profile axis to the band orientation**
  (per-column steps miss horizontal bands and vice versa); **mask DOM overlays**
  (caption cards pollute strips no 3D toggle can remove).

**L10 — Use Interleaved Gradient Noise (IGN), never a sin-hash.**
- *What happened:* the old `fract(sin(dot(p,·))·43758)` dither aliased into a
  visible **lattice moiré** at grain frequencies (~7.6 rad/px at ~1.7 px cells).
- *Rule:* `ign(p) = fract(52.9829189·fract(dot(p, vec2(0.06711056,
  0.00583715))))` for all dither/grain/noise. It is artifact-free at these
  frequencies.

**L11 — Scale grain by luminance; dither on near-black reads as mottle.**
- *What happened:* a full-strength dither pattern on the near-black background
  was itself perceived as banding/mottle.
- *Rule:* gate grain with `smoothstep(0.08, 0.45, lum)` — invisible on
  near-black, full in mids/highlights. Add a final **±0.5 LSB full-range IGN
  dither** to break residual 8-bit contours.

**L12 — God rays need a local falloff or they smear bright content into dark
flanks.**
- *What happened:* a 14-step radial god-ray march accumulated bright globe
  content into the distant dark background → visible concentric arcs.
- *Rule:* multiply the march by a local falloff `exp(-d·7)` from the emitter so
  it only affects the near-emitter region.

**L13 — The background must be a float-precision gradient, not an 8-bit canvas
texture.**
- *What happened:* the original 2×256 8-bit canvas gradient posterized into
  bands; dithering it added noise the user rejected.
- *Rule:* render the background as a **clip-space fullscreen quad** with float
  precision ("the HDR way"), carrying the tonemapping + colorspace chunks.

## 3. Lens & post effects

**L14 — Lens artifacts belong in the post-bloom pass, not the scene.**
- *What happened:* scene-space additive spike/streak sprites near the blazing
  fire were **swallowed by bloom** across three tuning rounds — physics, not
  tuning.
- *Rule:* render lens artifacts (star spikes, anamorphic streaks) in the lens
  `ShaderPass` **after** bloom, where they can't be drowned.

**L15 — "Lens flare" means the flare family only — never collateral-reduce
others.**
- *What happened:* "reduce lens flare to minimal" was correctly scoped to the
  flare family (glow, streak, ghosts, spikes, anamorphic) → ~25–30%, **not
  zero**. God rays, halation, and the diffusion filter were separate user asks
  and stayed untouched.
- *Rule:* scope removals to the named family. "Minimal" ≈ 25–30%, not off. Each
  effect family is a separate commitment.

**L16 — Removal = check what downstream code depends on the intermediates.**
- *What happened:* removing the split-tone grade required **keeping** the
  `lum` computation, because the luminance-scaled grain mask used it. Removing
  the light leak took its local dither with it, but the global ±0.5 LSB dither
  stayed.
- *Rule:* before deleting an effect block, grep for variables it computes that
  later blocks consume. Keep the dependency, delete the effect.

**L17 — Diffusion is two layers sharing one gather (zero extra fetches).**
- *What happened:* the user wanted the soft filter "across the entire frame,"
  not just highlights.
- *Rule:* Pro-Mist style = (a) a **thresholded** highlight glow + (b) the **same
  unthresholded** gather mixed over the whole frame (~22%), reusing the same
  golden-angle taps. The mix keeps blacks deep — **no veiling milk** (which the
  user rejects).

**L18 — Effects are modular and reversible by design.**
- *Rule:* every lens effect is a uniform (`uVignette`, `uDiffusion`,
  `uGodRays`, …) so the user can ask for it brighter, dimmer, or removed without
  surgery. Document each in DAILY.md with its value and the user directive that
  set it.

## 4. Lighting

**L19 — Sprites give presence; real lights give illumination.**
- *What happened:* the user asked "why didn't the light illuminate the bear?" —
  colored-dot sprite clusters *glowed* but cast nothing, so the bear read flat.
- *Rule:* every decoration that must actually be **lit** gets a real PointLight
  (gift 1.2 cd, bear 1.6 cd at night), positioned ~0.7–0.9 units out to avoid
  hotspots. Sprites are for glow/presence only.

**L20 — Additive sprites stack into blowouts.**
- *Rule:* glow clusters stay **sparse, widely spread, sub-bloom, and
  opacity-capped** (0.75). Never re-crowd a cluster.

**L21 — Stacked emissives sum against the bloom threshold.**
- *What happened:* three nested emissive flame cones stacked to a high summed
  luminance; too low and the fire read "off" (under the ~1.05 threshold), too
  high and it blew out white.
- *Rule:* the fire's stacked luminance sits in a **narrow band** — above the
  bloom threshold (else it reads "off") but below the white-blowout tier. Tune
  the **sum**, not each cone in isolation.

**L22 — Warm clip colors keep a clipped core orange, not white.**
- *Rule:* flame emissive uses warm clip hues (mid `0xff8c1a`, core `0xff6a00`)
  with dark burnt-amber albedo, so the clipped core reads orange-hot. The cone
  mesh stays emissive-driven.

**L23 — "Too bright / neighbor overexposed" splits the target, it doesn't
retract it.**
- *What happened:* the user first said "lots brighter… ok to look over
  exposed," then "the snowman is way overexposed." Both stand.
- *Rule:* keep the **emitter core hot**, suppress the **spill** it casts on the
  hero (lights → additive sprites → bloom threshold → flare opacities; warm the
  clip color first), and **vision-gate the hero close-up** where the emitter
  sits between camera and subject. The gate never overrides the user's latest
  directive.

## 5. 3D models & fidelity

**L24 — Use a real CC0 model when one wins; keep hand-built where you're already
product-accurate.**
- *Here:* snowman, gift box, teddy bear → CC0 GLBs via `loadModelGLB()` with
  hand-built fallbacks; candy cane + bells → stayed hand-built.

**L25 — Every model swap passes a TWO-DISTANCE vision gate.** 🔬
- *What happened:* shot models change read at scene scale — bells that overlap
  in the model read as ONE bell at globe distance; a chunky candy-cane silhouette
  read as "floating" at distance.
- *Rule:* gate at **close-up AND default/gallery distance**. A model failing
  either stays hand-built. **Document the rejection** in code + README +
  DAILY.md so no future round retries it.

**L26 — The official photo set IS the spec; iterate against it, not memory.**
- *Rule:* source photos from the **brand** site (retailers bot-wall scrapers);
  disambiguate the SKU (families ship near-identical variants); read marketing
  overlays (tracklists, switch positions, timer specs) as real spec data;
  composite render + photo side-by-side and ask **one targeted vision question
  per round**. Verdicts flip between rounds — never chase contradictory
  feedback with scale tweaks.

**L27 — Music needs verified note data, never a memory transcription.**
- *Rule:* extract melodies from CC0 MIDI, **unit-test the parser** (a `0x80`
  note-off bug was caught this way), and cross-check against reference note
  tables. The 8-song cycle is fixed data — do not change note values.

## 6. Audio (the WebAudio music box)

**L28 — Music off by default; the toggle IS the gesture.**
- *What happened:* browsers hard-block audio with zero interaction; an autoplay
  attempt at load produced a control that read "ON" but made no sound → reported
  as broken.
- *Rule:* MUSIC defaults **off**; flipping it on is a click, so the
  `AudioContext` is created **inside that gesture** and born `running`. No
  AudioContext at load, no pending state. LIGHT (visuals) is unaffected and on
  by default.

**L29 — Controls must honestly represent state in every dimension.**
- *Rule:* a mode toggle shows the **current** mode (🌙 Night while night), never
  the destination. If a browser suspends a running context, the music control
  pulses "tap for music" instead of pretending to play. Schedule notes
  immediately (a suspended context's `currentTime` is frozen) rather than
  gating on `resume().then`, which never fires when blocked.

**L30 — Split coupled product switches into independent toggles.**
- *What happened:* the real product couples light+music on one 3-position
  switch; the web version decoupled them at the user's request.
- *Rule:* 💡 LIGHT and 🎵 MUSIC are independent. A coupled switch made "ON" look
  broken when autoplay was blocked.

**L31 — Prove audio paths with trusted input, not eval.**
- *Rule:* CDP `Input.dispatchMouseEvent` carries real user activation; eval-only
  checks cannot show the gesture path works. Test: fresh load (no ctx, music
  off) → gesture click (running + oscillator count) → second click (stopped).

## 7. Mobile / iOS quirks

**L32 — Clamp before `pow` or mobile GPUs render NaN black patches.** 🔬
- *What happened:* `pow(1.0 - abs(dot(normalize,normalize)), k)` goes
  negative-base under the fast-math `rsq` normalization common on mobile GPUs →
  NaN → flickering black patches.
- *Rule:* `clamp(dot(N,V), 0.0, 1.0)` **before** `pow`. There is also a camera
  NaN watchdog for degenerate pinch.

**L33 — Full quality by default on every device; the lite path is opt-in only.**
- *Rule:* bloom, shadows, and full particle counts run everywhere by default;
  `?lite=1` is the battery/performance escape hatch. **Never re-enable automatic
  mobile downgrades.** A perf "optimization" that defaults a hero visual off on
  phones (e.g. water reflections → a dark static ring) reads as "the element is
  missing" — render the fallback under mobile emulation before shipping.

**L34 — iOS Safari clings to stale ES modules.**
- *Rule:* serve with no-cache headers (`serve.py`), cache-bust, and **assert the
  new code is live in-page** (grep a marker string in the loaded module) before
  believing any verification. Advise hard-refresh/incognito when a user says a
  change "doesn't show."

## 8. Verification discipline

**L35 — Climb the verification ladder; vision last, never alone.** 🔬
- *Rule:* (1) static syntax (`node --check`) → (2) runtime liveness probe
  (`errCount:0 + rafCount>0`) → (3) objective render proof (draw-call delta with
  the subject present vs removed) → (4) A/B pixel diff → (5) behavioral
  instrumentation → (6) **vision last**. Each step settles what the previous
  couldn't; vision models miss small dark objects, so one "not visible" is not
  evidence.

**L36 — Same-commit discipline.**
- *Rule:* any change that alters appearance or documented behavior updates the
  **gallery screenshots AND the README in the same commit**. They may never lag
  the code. New features get a hero shot added to the capture harness.

**L37 — Push only after every check passes; report blockers, don't ship
failures.**
- *Rule:* syntax + headless boot (zero errors) + audio-path tests + a
  vision-checked screenshot pass, **all** green, before `git push`. A failed run
  reports the blocker instead of pushing.

**L38 — Two-round code review before final delivery.**
- *Rule:* round 1 = parallel reviewers with non-overlapping foci (logic vs
  compatibility), every claim traced to `file:line` + severity; round 2 = a
  **fresh** reviewer on the fixed code, handed the round-1 fix list plus a
  fresh-eyes mandate. Deliver only after round-2 fixes pass the smoke test.

**L39 — A feature too subtle to photograph is too subtle in the artifact.**
- *Rule:* if a capture keeps failing to show an effect after 2–3 framing/timing
  attempts, **boost the artifact** (size/count/lifetime/contrast) — the subtlety
  that defeats the camera defeats the user.

## 9. Publishing & DevOps

**L40 — GitHub Pages 404s every `node_modules/` path; publish under `vendor/`.**
- *What happened:* the public site 404'd on `three.module.js` because the
  import map pointed into `node_modules/`, which Pages refuses to serve.
- *Rule:* publish three.js under `vendor/three/` and **rewrite the import map**
  in the copied `index.html`. `scripts/publish-pages.sh` does this in a throwaway
  detached worktree (the main tree is never touched) and force-pushes `gh-pages`.

**L41 — De-symlink for Pages; symlinks and `latest` don't survive publishing.**
- *Rule:* the repo uses `latest→dayN` and `node_modules→../` symlinks for local
  dev; the published branch must contain **real files only**. The publish script
  resolves `latest` itself (and fails loud if it is missing/broken) and copies
  that day's `{index.html,src,assets}` + vendored three.js as real files.

**L42 — Edit `latest/src/main.js`, never a hardcoded `dayN/` path.**
- *What happened:* a fix written to a stale `dayN/` path landed in an archive
  while `latest` had been repointed — the live scene kept serving the old build.
- *Rule:* the daily cron **repoints `latest` underneath you**. Always edit
  through the symlink (or `readlink latest` for the real path). Day folders are
  immutable snapshots.

**L43 — gh CLI auth is broken on this machine; use git credentials + the API.**
- *Rule:* push via the `~/.git-credentials` store helper; for repo/Pages API
  calls, read the token from `~/.git-credentials` in a script and **never print
  it**. Never run `gh auth setup-git`.

## 10. Process & meta

**L44 — Lighting/tuning is a dialogue; the user's latest directive is the
target.**
- *Rule:* verification gates protect previous fixes, but when the user changes
  the target ("brighter," "minimal," "remove this"), the **latest** directive
  wins. Encode every settled value + the directive that set it in DAILY.md so
  future runs don't undo it.

**L45 — Deep investigation before answering.**
- *Rule:* read/search all relevant code and docs before speaking. This project's
  standing instruction is "go online and search all code before you talk" — a
  thorough answer beats a quick guess every time.

**L46 — One focused, verified improvement per daily run; never break what works.**
- *Rule:* the daily loop makes ONE small, verifiable change (rotating category:
  fidelity / magic / UX / performance / robustness), verifies it fully, and
  pushes only if green. No rewrites, no regressions.

**L47 — Never give up; make no mistakes.**
- *Rule:* the user's standing directive. Thoroughness over speed; every "it
  works" is proven by the harness, not assumed. When blocked, report honestly
  rather than inventing a result.