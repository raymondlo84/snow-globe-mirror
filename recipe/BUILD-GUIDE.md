# Build guide — how to build the same thing

The step-by-step recipe, in the order this project was actually built. Each
phase gives you **what to do**, the **key patterns** (with code), the **pitfalls**
(→ `LESSONS.md`), and **how to verify** before moving on.

**Target:** a single-page, real-time three.js replica of a retail product —
interactive, lit, with music and lens effects — that verifies itself headlessly
and improves on a daily automation loop.

**Read [`CORE-SKILLS.md`](CORE-SKILLS.md) first.** The 🔬 skills there are the
ones that bite if skipped. This guide assumes you have them (or know where to
learn them).

---

## Phase 0 — Mindset & ground rules

Internalize the three rules that govern everything before you write code:

1. **Verify before you claim** (L35, L37). Every "it works" is proven by the
   harness, never assumed.
2. **The composer expects linear** (L1). Audit every shader's color space — it
   is the #1 recurring defect.
3. **The user's latest directive is the target** (L44). Verification gates
   protect previous fixes; they never override the present instruction.

And the standing directive: **never give up; make no mistakes.** Thoroughness
over speed.

---

## Phase 1 — Research the product (one photo → a spec)

**Goal:** a complete, verified spec of the physical product, sourced from the
official photos — not memory.

**Do this:**
1. **Source photos from the brand site, not the retailer.** Retailer pages
   bot-wall scrapers; brand sites serve full-size product images. Grep the page
   HTML for image-CDN URLs and download every product photo.
2. **Disambiguate the SKU.** Families ship near-identical variants under one
   name; retailer copy conflates them. Confirm the model # / EAN on the brand
   site and vision-check one downloaded photo against the listing.
3. **Read the marketing overlays.** Feature panels printed in the photos
   (song tracklists, switch positions, timer specs, materials) are real spec
   data — ask vision about overlay text, not just the object.
4. **Per-photo vision questions:** figures + poses + accessories; base
   shape/decorations; light color + placement; proportions; text/plaques; and
   what differs from the front view.
5. **Verify any music feature against real note data** (L27) — extract from CC0
   MIDI, never transcribe from memory.

**Pitfalls:** L26 (the photo set *is* the spec), L27 (verified note data).

**Verify:** you can state the product's dimensions, materials, feature list,
and (if musical) its exact tracklist — each traced to a photo or spec sheet.

---

## Phase 2 — Scaffold the repo (day-versioned, no build step)

**Goal:** a repo structure that supports immutable snapshots, a `latest`
pointer, and zero-dependency local serving.

**Do this — the layout:**
```
snow-globe-mirror/
  day1/ day2/ day3/        # immutable snapshots, never deleted
    index.html             # the page (HUD + import map + boot watchdog)
    src/main.js            # THE ENTIRE SCENE (one file, no bundler)
    assets/                # GLB models, textures
    node_modules -> ../node_modules   # symlink to shared vendored three.js
  latest -> day3           # symlink to the newest day
  index.html -> latest/index.html     # root passthrough symlinks
  src -> latest/src
  assets -> latest/assets
  new-version.sh           # stamps the next dayN + repoints latest
  serve.py                 # no-cache static server (:8473)
  scripts/                 # verification harness (Phase 4)
  screenshots/             # the feature gallery
  DAILY.md                 # the automation instruction sheet (Phase 8)
  README.md                # purpose + feature gallery
```

**Key patterns:**
- **Vendor three.js** (r169) into `node_modules/three` and **commit it** — no
  npm install, no build step. ES modules + an import map in `index.html`:
  ```html
  <script type="importmap">
  { "imports": {
      "three": "./node_modules/three/build/three.module.js",
      "three/addons/": "./node_modules/three/examples/jsm/" } }
  </script>
  ```
- **`serve.py`** must send **no-cache** headers — plain `http.server` makes iOS
  Safari keep stale ES modules (L34).
- **Debug hooks from day one:** a `window.__mirror` object (scene, state,
  toggle functions, asset-status maps), an on-page error banner registered
  *before* any throw-capable code, and a boot watchdog for module-load failure.
- **URL params for A/B:** `?cam=x,y,z[,tx,ty,tz]`, `?ff=sec`, `?bloom=off`,
  `?flare=0`, `?lite=1`, `?hdr=1`, `?night=0`. They must work on **every**
  platform (gating them behind a mobile check makes headless verify the wrong
  path).

**Pitfalls:** L34 (caching), L42 (edit `latest/`, never a hardcoded `dayN/`).

**Verify:** `python3 serve.py` → `curl` the entry URL for a 200; the page boots
in headless Chrome with zero console errors.

---

## Phase 3 — Build the scene (one `main.js`)

**Goal:** the full scene in a single `src/main.js`, in a deliberate order so
tuning constants stay at the top.

**Scene map (the order to build):**
```
constants / config  →  renderer + lights  →  procedural textures  →
contact shadows  →  sky / background quad  →  dome glass shader  →
trees / base  →  figures (snowman, children)  →  decorations  →
campfire  →  particles (glitter, flakes, sparks)  →  aurora  →
bloom composer  →  resize  →  HUD / music  →  animate() loop
```

**Key patterns:**
- **Dome glass = a custom fresnel `ShaderMaterial`** (cheap, fake, mobile-safe)
  — *not* `MeshPhysicalMaterial` transmission (which forces an extra full-scene
  pass). Anti-milky tuning: near-invisible body (tint weight ~0.15), a **thin
  cool rim** `pow(1−NdV, 3.6)` in blue `(0.55,0.68,0.85)`, alpha clamped to
  ~0.80 so the rim never goes opaque. **Clamp `NdV` before `pow`** (L32).
- **Every custom shader outputs LINEAR** (L1) — see the `sRGBToLinear` helper
  in Phase 6.
- **Keep tuning constants at the top** of the file so a round is a small edit,
  not a refactor.
- **Full quality by default** on every device; the lite path is opt-in via
  `?lite=1` (L33).

**Pitfalls:** L32 (NaN before `pow`), L33 (no auto mobile downgrade), L1 (linear
output), L13 (float background quad).

**Verify:** headless boot, zero errors, the scene renders at the default camera
(vision + a draw-call delta proof — L35 step 3).

---

## Phase 4 — Build the verification harness (`scripts/`)

**Goal:** stable, versioned tooling so every change — human or automated — is
proven the same way.

**Do this — four scripts:**
1. **`verify_probe.py`** — boot + state + music + shake check over CDP. Must
   print `booted: True`, `errs: []`, the song count, no CDP exceptions.
2. **`capture_gallery.py`** — a 10-shot feature gallery (default load → each
   control's effect → hero interaction → detail close-ups → UI close-up), in
   user-judgment order.
3. **`test_audio_gestures.py`** — trusted-click audio-path test (CDP
   `Input.dispatchMouseEvent`, not eval — L31): fresh load (no ctx) → gesture
   click (running + oscillator count) → second click (stopped).
4. **A CDP driver** (`cdp_driver.py`) — connect / attach / nav / eval /
   screenshot / event drain for a self-launched Chrome debug port.

**Launch the verification browser yourself** (the managed one may expose no
WebGL):
```bash
google-chrome --headless=new --remote-debugging-port=9333 --no-sandbox \
  --enable-unsafe-swiftshader --use-angle=swiftshader --disable-dev-shm-usage \
  --user-data-dir=/tmp/cdp-debug-sgm
```

**Pitfalls:** the whole of `headless-visual-verification` — tab throttling,
stale tabs, `dt`-clamped slow motion, "booted fires before async GLBs finish"
(drain until the status map is all-true), screenshots at the capture window's
actual size.

**Verify:** the harness runs green on the current build; commit it so the daily
automation inherits stable tooling.

---

## Phase 5 — Iterate to fidelity (the comparison loop)

**Goal:** the render matches the product photo at a glance.

**Do this — the fidelity loop:**
1. Render headlessly at a fixed `?cam` matching the hero photo's angle.
2. Composite render + official photo side-by-side at equal height (PIL, labeled
   panels).
3. `vision_analyze` the composite with **ONE targeted question** per round
   (figures / base / silhouette / "the single biggest remaining difference").
4. Apply the top fix. Repeat until the verdict is "convincing match at a
   glance."

**Rules:**
- Verdicts **flip between rounds** — one targeted question + one structural
  change per round; never chase contradictory feedback with scale tweaks.
- Prefer **real geometry** over displacement/amplitude tweaks.
- **Object swaps pass a two-distance gate** (L25): close-up AND gallery
  distance. A model failing either stays hand-built, and the rejection is
  documented so it's never retried.

The finished comparison is this recipe's hero image —
[`photo-to-replica.png`](photo-to-replica.png): the listing photo (left) next
to the shipped replica (right) at comparable scale.

**Verify:** the composite verdict is "convincing match"; the gallery sheet is
re-captured in the same commit (L36).

---

## Phase 6 — Lighting & effects layers (with color-science discipline)

**Goal:** the magical layer — campfire, colorful garland, lens FX, diffusion,
HDR — added **without** breaking the color pipeline.

**Do this, in order, gating each with vision:**

1. **The campfire** — emissive cones + point lights + glow sprites. Keep the
   stacked luminance in the narrow band (L21): above the bloom threshold (~1.05,
   else it reads "off"), below the white-blowout tier. Warm clip colors (L22).
   The hero snowman must stay readable at every angle (L23).
2. **Decorative lights** — garland fairy lights in a weighted palette **above
   1.0 in linear space** so peaks cross the bloom threshold; each decoration
   that must be *lit* gets a real PointLight (L19), clusters stay sub-bloom and
   opacity-capped (L20).
3. **The lens pass** — a `ShaderPass` **after** `OutputPass` carrying vignette,
   edge chromatic aberration, luminance-scaled grain, god rays (with local
   falloff, L12), halation, a Pro-Mist diffusion filter (two layers, L17), and
   the flare family. Lens artifacts live **in the pass**, not the scene (L14).
4. **The HDR toggle** — Display-P3 output + exposure scaling (L5, L6).

**The one pattern you must get right — linear output (L1):**
```glsl
// any custom ShaderMaterial feeding the composer:
vec3 sRGBToLinear(vec3 c) {
  return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(0.04045, c));
}
// ...then wrap every display-space constant:
col += fres * sRGBToLinear(mix(vec3(0.55,0.68,0.85), irid, 0.35)) * 0.60;
```

**The brightness pattern — scale the base, never clobber it (L5):**
```js
const BASE_EXPOSURE = renderer.toneMappingExposure;   // captured once (1.05)
const HDR_EXPOSURE  = 1.30;
function setHdr(on) {
  renderer.outputColorSpace = on ? THREE.DisplayP3ColorSpace : THREE.SRGBColorSpace;
  renderer.toneMappingExposure = BASE_EXPOSURE * (on ? HDR_EXPOSURE : 1.0);
  // ...capability-check fallback to sRGB + exposure if P3 is refused
}
```

**The fire-selector pattern — SDR vs HDR values (L3, L4):**
```js
const fireVal = (sdr, hdr) => (State.hdrOn ? hdr : sdr);
flameCoreMat.emissiveIntensity = on ? fireVal(1.30, 1.43) : 0.4;  // joint budget
```

**Pitfalls:** L1–L6 (all of color science), L14 (lens FX in the pass), L19–L23
(lighting), L32 (NaN).

**Verify:** every effect passes a multi-angle vision gate (default + close-up +
gallery sheet); the HDR toggle's state reads back correctly in both directions;
the banding check (L9 stretched crop) is clean around every emitter and the dome.

---

## Phase 7 — Audio (the music box)

**Goal:** the product's exact song cycle, played without fighting the browser.

**Do this:**
1. Extract the melodies from CC0 MIDI; **unit-test the parser** (L27, the
   `0x80` note-off bug).
2. **MUSIC off by default**; the toggle *is* the gesture (L28) — create the
   `AudioContext` inside the click so it's born `running`.
3. Schedule notes immediately (a suspended context's `currentTime` is frozen —
   L29); show an honest "tap for music" pulse if suspended.
4. Keep LIGHT and MUSIC **independent** (L30).

**Verify:** `test_audio_gestures.py` green (fresh load → gesture → stop).

---

## Phase 8 — Set up the daily automation

**Goal:** the repo improves itself, safely, every day.

**Do this:**
1. Write **`DAILY.md`** — the instruction sheet: the workflow (orient → pick ONE
   improvement → day-version → verify → push only if green), and the **hard
   constraints** (the user's non-regressable decisions, each with its verified
   values and the directive that set it).
2. Create a **cron job** (e.g. 6:00 AM) whose prompt is *minimal* — it just
   points at DAILY.md. The workflow lives in the file, not the prompt.
3. Confirm **no overlap** with other scheduled jobs.

**Rules:**
- One focused, verified improvement per run; rotating category; no rewrites
  (L46).
- **Verify before any push** (L37); a failed run reports the blocker.
- **Same-commit discipline** (L36): gallery + README updated with the code.

**Verify:** a dry run completes green and pushes; the next run reads the
previous run's notes and picks a *different* improvement.

---

## Phase 9 — Publish (GitHub + Pages)

**Goal:** the code on GitHub, the demo live on a public URL.

**Do this:**
1. **Push master** via the git-credentials helper (gh CLI auth is broken — L43).
2. **Publish to GitHub Pages** with `scripts/publish-pages.sh`:
   - build a throwaway **detached worktree** (main tree never touched),
   - copy `day3/{index.html,src,assets}` as **real files** (de-symlink — L41),
   - copy three.js under **`vendor/three/`** and **rewrite the import map**
     (`./node_modules/three/` → `./vendor/three/`) because **Pages 404s every
     `node_modules/` path** (L40),
   - force-push the `gh-pages` branch.
3. Enable Pages on `gh-pages` `/` via the API (token from `~/.git-credentials`,
   never printed).
4. **Verify the public URL boots** — not just a 200: load it headlessly, assert
   `booted`, zero errors, and that the GLB assets load.

**Verify:** `https://<user>.github.io/<repo>/` renders the full scene with
zero errors.

---

## Phase 10 — Review gate & delivery

**Goal:** nothing ships on one pass.

**Do this — two rounds (L38):**
1. **Round 1:** parallel reviewers with non-overlapping foci (logic/correctness
   + compatibility/robustness); every claim traced to `file:line` + severity.
   Apply fixes; re-run `node --check` + a browser smoke test.
2. **Round 2:** a **fresh** reviewer on the fixed code, handed the round-1 fix
   list **plus** a fresh-eyes mandate. Vision-check the riskiest fix (lighting /
   materials) right after applying it.
3. Deliver only after round-2 fixes pass the smoke test.

**Verify:** both rounds clean; the harness green; the gallery + README current;
the commit pushed.

---

## The whole loop, one breath

> Research the product → scaffold the day-versioned repo → build the scene
> (linear shaders, NaN-safe) → stand up the verification harness → iterate to a
> photo-match with vision gates → add light/effects under color-science
> discipline → wire the gesture-gated music → encode the constraints in DAILY.md
> and let a cron improve it daily → publish to GitHub + Pages → two-round review
> before anything ships. **Verify at every step; never give up; make no
> mistakes.**