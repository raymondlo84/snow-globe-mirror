// ============================================================================
// Glitzhome Snowman Water Globe — 150mm Musical Lighted Replica
// Model #2040300004 · HD Internet #337332485
//
// A faithful web replica of the Glitzhome 7.75" H Christmas Resin Lighted
// Musical Snowflakes Snowman Waterglobe:
//   • tiered fir-tree base with gold bead garland, jingle bells, teddy bear,
//     gift box, silver star, candy canes (a pair), teardrop drop & ornaments
//   • glass dome with a winter scene: snowman (top hat, red/gold scarf),
//     two children, snow-dusted firs, campfire at the snowman's feet
//   • continuous swirling glitter (tap/click the globe to swirl harder)
//   • warm-white interior LED (💡 LIGHT toggle), independent 🎵 MUSIC toggle
//   • music box playing 8 classic Christmas songs in cycle play
//
// Scale: 1 unit = 1 inch. Total height 7.75, dome R 2.95 (150mm globe).
// ============================================================================

import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';

// ---------------------------------------------------------------------------
// Verified melody data (extracted from CC0 carol MIDI arrangements,
// parser unit-tested; cross-checked against reference note tables).
// [midiPitch, beats] — product tracklist order.
// ---------------------------------------------------------------------------
const SONGS = [
  { name: "Jingle Bells", notes: [[63,0.5],[63,0.5],[72,0.5],[70,0.5],[68,0.5],[63,1.0],[63,0.25],[63,0.25],[63,0.5],[72,0.5],[70,0.5],[68,0.5],[65,1.5],[65,0.5],[65,0.5],[73,0.5],[72,0.5],[70,0.5],[67,1.5],[67,0.5],[67,0.5],[77,0.5],[75,0.5],[73,0.5],[72,1.5],[63,0.5],[63,0.5],[72,0.5],[70,0.5],[68,0.5],[63,1.5],[63,0.5],[63,0.5],[72,0.5],[70,0.5],[68,0.5],[65,1.5],[65,0.5],[65,0.5],[73,0.5],[72,0.5],[70,0.5],[67,0.5],[75,0.5],[74,0.5],[75,0.5],[77,0.5],[75,0.5],[73,0.5],[70,0.5],[68,2.0],[72,0.5],[72,0.5],[72,1.0],[75,0.5],[75,0.5],[75,1.0],[72,0.5],[72,0.5],[77,0.5],[77,0.25],[77,0.25],[76,2.0],[77,0.5],[73,0.5],[68,0.5],[77,0.5],[75,0.5],[72,0.5],[68,0.5],[68,0.25],[70,0.25],[72,0.5],[70,0.5],[68,0.5],[70,0.5],[72,2.0],[72,0.5],[72,0.5],[72,1.0],[75,0.5],[75,0.5],[75,1.0],[72,0.5],[72,0.5],[77,0.5],[77,0.5],[76,2.0],[65,0.5],[73,0.5],[72,0.5],[70,0.5],[68,0.5],[75,0.5],[74,0.5],[75,0.25],[75,0.25],[77,0.5],[75,0.5],[73,0.5],[70,0.5],[68,1.0]] },
  { name: "We Wish You A Merry Christmas", notes: [[63,1.0],[68,1.0],[68,0.5],[70,0.5],[68,0.5],[67,0.5],[65,1.0],[65,1.0],[65,1.0],[70,1.0],[70,0.5],[72,0.5],[70,0.5],[68,0.5],[67,1.0],[63,1.0],[63,1.0],[72,1.0],[72,0.5],[73,0.5],[72,0.5],[70,0.5],[68,1.0],[65,1.0],[63,0.5],[63,0.5],[65,1.0],[70,1.0],[67,1.0],[68,2.0],[63,1.0],[68,1.0],[68,1.0],[68,1.0],[67,2.0],[67,1.0],[68,1.0],[67,1.0],[65,1.0],[63,2.0],[70,1.0],[72,1.0],[70,1.0],[68,1.0],[75,1.0],[63,1.0],[63,0.5],[63,0.5],[65,1.0],[70,1.0],[67,1.0],[68,2.0]] },
  { name: "Silent Night", notes: [[65,0.75],[67,0.25],[65,0.5],[62,1.5],[65,0.75],[67,0.25],[65,0.5],[62,1.5],[72,0.75],[71,0.25],[72,0.5],[69,1.5],[70,0.75],[69,0.25],[70,0.5],[65,1.5],[67,1.0],[67,0.5],[70,0.75],[69,0.25],[67,0.5],[65,0.75],[67,0.25],[65,0.5],[62,1.0],[67,1.0],[67,0.5],[70,0.75],[69,0.25],[67,0.5],[65,0.75],[67,0.25],[65,0.5],[62,1.0],[72,1.0],[72,0.5],[75,0.75],[72,0.25],[69,0.5],[70,1.5],[74,1.0],[70,0.5],[65,0.5],[62,0.5],[65,0.75],[63,0.25],[60,0.5],[58,2.5]] },
  { name: "Deck The Halls", notes: [[72,1.5],[70,0.5],[69,1.0],[67,1.0],[65,1.0],[67,1.0],[69,1.0],[65,1.0],[67,0.5],[69,0.5],[70,0.5],[67,0.5],[69,1.5],[67,0.5],[65,1.0],[64,1.0],[65,2.0],[72,1.5],[70,0.5],[69,1.0],[67,1.0],[65,1.0],[67,1.0],[69,1.0],[65,1.0],[67,0.5],[69,0.5],[70,0.5],[67,0.5],[69,1.5],[67,0.5],[65,1.0],[64,1.0],[65,2.0],[67,1.5],[69,0.5],[70,1.0],[67,1.0],[69,1.5],[70,0.5],[72,1.0],[67,1.0],[69,0.5],[71,0.5],[72,1.0],[74,0.5],[76,0.5],[77,1.0],[76,1.0],[74,1.0],[72,2.0],[72,1.5],[70,0.5],[69,1.0],[67,1.0],[65,1.0],[67,1.0],[69,1.0],[65,1.0],[74,0.5],[74,0.5],[74,0.5],[74,0.5],[72,1.5],[70,0.5],[69,1.0],[67,1.0],[65,2.0]] },
  { name: "Joy To The World", notes: [[74,1.0],[73,0.75],[71,0.25],[69,1.5],[67,0.5],[66,1.0],[64,1.0],[62,1.5],[69,0.5],[71,1.5],[71,0.5],[73,1.5],[73,0.5],[74,1.5],[74,0.5],[74,0.5],[73,0.5],[71,0.5],[69,0.5],[69,0.75],[67,0.25],[66,0.5],[74,0.5],[74,0.5],[73,0.5],[71,0.5],[69,0.5],[69,0.75],[67,0.25],[66,0.5],[66,0.5],[66,0.5],[66,0.5],[66,0.5],[66,0.25],[67,0.25],[69,1.5],[67,0.25],[66,0.25],[64,0.5],[64,0.5],[64,0.5],[64,0.25],[66,0.25],[67,1.5],[66,0.25],[64,0.25],[62,0.5],[74,1.0],[71,0.5],[69,0.75],[67,0.25],[66,0.5],[67,0.5],[66,1.0],[64,1.0],[62,2.0]] },
  { name: "The First Noel", notes: [[66,0.5],[64,0.5],[62,1.5],[64,0.5],[66,0.5],[67,0.5],[69,2.0],[71,0.5],[73,0.5],[74,1.0],[73,1.0],[71,1.0],[69,2.0],[71,0.5],[73,0.5],[74,1.0],[73,1.0],[71,1.0],[69,1.0],[71,1.0],[73,1.0],[74,1.0],[69,1.0],[67,1.0],[66,2.0],[66,0.5],[64,0.5],[62,1.5],[64,0.5],[66,0.5],[67,0.5],[69,2.0],[71,0.5],[73,0.5],[74,1.0],[73,1.0],[71,1.0],[69,2.0],[71,0.5],[73,0.5],[74,1.0],[73,1.0],[71,1.0],[69,1.0],[71,1.0],[73,1.0],[74,1.0],[69,1.0],[67,1.0],[66,2.0],[66,0.5],[64,0.5],[62,1.5],[64,0.5],[66,0.5],[67,0.5],[69,2.0],[74,0.5],[73,0.5],[71,2.0],[71,1.0],[69,2.0],[69,1.0],[74,1.0],[73,1.0],[71,1.0],[69,1.0],[71,1.0],[73,1.0],[74,1.0],[69,1.0],[67,1.0],[66,2.0]] },
  { name: "Hark! The Herald Angels Sing", notes: [[62,1.0],[67,1.0],[67,1.5],[66,0.5],[67,1.0],[71,1.0],[71,1.0],[69,1.0],[74,1.0],[74,1.0],[74,1.0],[74,0.5],[72,0.5],[71,1.0],[69,1.0],[71,2.0],[62,1.0],[67,1.0],[67,1.5],[66,0.5],[67,1.0],[71,1.0],[71,1.0],[69,1.0],[74,1.0],[69,1.0],[69,1.5],[66,0.5],[66,1.0],[64,1.0],[62,2.0],[74,1.0],[74,1.0],[74,1.0],[67,1.0],[72,1.0],[71,1.0],[71,1.0],[69,1.0],[74,1.0],[74,1.0],[74,1.0],[67,1.0],[72,1.0],[71,1.0],[71,1.0],[69,1.0],[76,1.0],[76,1.0],[76,1.0],[74,1.0],[72,1.0],[71,1.0],[72,2.0],[69,1.0],[71,0.5],[72,0.5],[74,1.5],[67,0.5],[67,1.0],[69,1.0],[71,2.0],[76,1.0],[76,0.5],[76,0.5],[76,1.0],[74,1.0],[72,1.0],[71,1.0],[72,2.0],[69,1.0],[71,0.5],[72,0.5],[74,1.5],[67,0.5],[67,1.0],[69,1.0],[67,2.0]] },
  { name: "Oh Christmas Tree", notes: [[62,0.5],[67,0.75],[67,0.25],[67,1.0],[69,1.0],[71,0.75],[71,0.25],[71,1.5],[71,0.5],[69,0.5],[71,0.5],[72,1.0],[66,1.0],[69,1.0],[67,1.0],[74,0.5],[74,0.5],[71,0.5],[76,1.5],[74,0.5],[74,0.5],[72,0.5],[72,1.5],[72,0.5],[72,0.5],[69,0.5],[74,1.5],[72,0.5],[72,0.5],[71,0.5],[71,1.0],[62,1.0],[67,0.75],[67,0.25],[67,1.0],[69,1.0],[71,0.75],[71,0.25],[71,1.5],[71,0.5],[69,0.5],[71,0.5],[72,1.0],[66,1.0],[69,1.0],[67,1.0]] }
];

// ---------------------------------------------------------------------------
// Config
// ---------------------------------------------------------------------------
const CFG = {
  domeR: 2.95,          // 150 mm globe
  domeCY: 4.8,          // dome center height -> top at 7.75"
  baseTopY: 3.3,        // where the dome seats
  floorY: 3.32,         // interior snow floor
  glitterCount: 3800,   // desktop
  flakeCount: 34,       // bigger snowflake sprites
  secPerBeat: [0.36, 0.40, 0.52, 0.38, 0.46, 0.44, 0.42, 0.48],
};

// Full quality by default on every device (User's call, Dec 19 2026).
// ?lite=1 opts into the battery/performance lite path (fewer particles,
// no bloom/shadows). ?full=1 / ?hq=1 still work — they now request the default.
const LITE = /[?&]lite(?:=|&|#|$)/.test(location.search);
const IS_MOBILE = LITE;   // drives every lite-path toggle below
if (IS_MOBILE) { CFG.glitterCount = 1100; CFG.flakeCount = 14; }

// URL params (work on EVERY platform — never gate these behind IS_MOBILE)
const Q = new URLSearchParams(location.search);
const param = (k, d) => (Q.has(k) ? Q.get(k) : d);

// UX/accessibility (day7): honor the OS "reduce motion" setting. Read at
// boot for the defaults below; a change listener (after controls setup)
// keeps it live. When on: no auto-rotate on load, and the tap-swirl drops
// its vestibular triggers (full-screen zoom-blur pulse, dome wobble) while
// keeping the swirl itself — calmer, because the swirl IS the product.
const rmQuery = window.matchMedia('(prefers-reduced-motion: reduce)');
let REDUCED_MOTION = rmQuery.matches;
// A manual Spin click wins over OS flips until the next OS change (R1-B):
// the user just expressed a choice; absorbing one OS event keeps it honest.
let spinUserOverride = false;

// ---------------------------------------------------------------------------
// Renderer / scene / camera
// ---------------------------------------------------------------------------
// day25: degenerate-viewport guard. innerWidth/innerHeight can transiently
// read 0 (or NaN) — embedded webviews mid-layout, hidden prerender tabs,
// orientation glitches. Committing that raw bakes NaN/Infinity into
// camera.aspect (a NaN projection matrix renders garbage/black until a LATER
// resize happens to fix it) and zero-sized GL targets. viewportSize() reports
// whether the read is usable: applyResize() KEEPS the last good size/aspect
// while it isn't (resizePending retries each frame), and boot falls back to a
// clamped 1×1 so the projection is always finite.
function viewportSize() {
  const w = window.innerWidth, h = window.innerHeight;
  const ok = Number.isFinite(w) && Number.isFinite(h) && w > 0 && h > 0;
  // Raw values on the ok path — three.js floors internally in setSize, and
  // flooring here would shift camera.aspect by <0.1% under browser zoom.
  // Identical end state to the pre-day25 code for every valid viewport.
  return { ok, w: ok ? w : 1, h: ok ? h : 1 };
}
const canvas = document.getElementById('scene');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: param('aa', 'on') !== 'off', alpha: false });
renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, IS_MOBILE ? 1.5 : 2));
const bootVP = viewportSize();   // clamped — a degenerate boot viewport can never NaN the projection
renderer.setSize(bootVP.w, bootVP.h);
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
const BASE_EXPOSURE = renderer.toneMappingExposure;  // the HDR toggle scales THIS, never clobbers it
renderer.shadowMap.enabled = !IS_MOBILE;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.shadowMap.autoUpdate = false;   // day14: the depth pass renders ONLY when needsUpdate is armed (see below)
// --- throttled shadow map (performance, day14) ----------------------------
// Every shadow caster in this scene is static except the teddy's idle, and
// that idle is SUB-TEXEL: the 1024² depth map covers a 12×10-unit shadow
// frustum (≈0.01 unit/texel), and the bear's breath/sway (scale.y ±1.3%,
// rot ±0.02–0.03 rad on a ~1-unit body) moves its silhouette by ≈1 texel —
// invisible under PCFSoft's blur, on a textured base. The PCFSoft depth pass
// was nonetheless re-rendering the full 1024² map EVERY frame, including all
// the frames of the always-on camera auto-rotate, which never affects
// light-space shadows anyway. autoUpdate=false renders the map only when it
// is armed, and it is armed at the only points where a caster's geometry
// actually changes: boot, the three GLB swap-ins (which replace the hand-built
// fallbacks with castShadow GLB models), and GPU context restore (three keeps
// the flag across initGLContext but the depth target's GL backing dies with
// the context). r169 consumes needsUpdate after each shadow render (verified
// in the vendored source), so arming is idempotent. NO periodic heartbeat:
// the teddy's sub-texel idle needs none, and a heartbeat would make the
// per-frame draw-call count non-deterministic (it would flake the snow-out
// test's exact draw-call-delta gate). Tab-away needs no arm either:
// resumeLoop flushes only the frame delta, so elapsedTime still jumps by the
// hidden gap and the idle phase can snap on resume — but the snap lands
// within the idle's ~1-texel amplitude, so the frozen shadow stays at most
// ~1 texel from the bear and the cached map stays correct. Light-intensity
// changes (setNight/setLight/setHdr) do NOT need it — the depth map is geometry-only.
// ~97% less shadow-pass work, identical picture.
function markShadowsDirty() { renderer.shadowMap.needsUpdate = true; }
markShadowsDirty();             // the first RENDERED frame draws the depth map (the arm persists if the tab is hidden at boot)
renderer.info.autoReset = false;   // manual reset in animate() for true per-frame stats

const scene = new THREE.Scene();

const camera = new THREE.PerspectiveCamera(38, bootVP.w / bootVP.h, 0.1, 100);
camera.position.set(0, 5.0, 12.6);

const controls = new OrbitControls(camera, canvas);
controls.target.set(0, 3.9, 0);
controls.enableDamping = true;
controls.dampingFactor = 0.06;
controls.minDistance = 6.5;
controls.maxDistance = 24;
controls.maxPolarAngle = 1.52;      // don't go under the table
controls.autoRotate = !Q.has('cam') && !REDUCED_MOTION;  // ?cam / reduce-motion disable auto-rotate
controls.autoRotateSpeed = 0.7;

if (Q.has('cam')) {
  const v = param('cam').split(',').map(Number);
  // guard against malformed params (?cam=abc would NaN the camera silently)
  if (v.length >= 3 && v.every(Number.isFinite)) {
    camera.position.set(v[0], v[1], v[2]);
    if (v.length >= 6) controls.target.set(v[3], v[4], v[5]);
    controls.autoRotate = false;
  }
}

// --- reset view (UX, day11) ------------------------------------------------
// After orbiting/zooming there was no way back to the opening framing. The
// 🎯 Reset button (and the r key) glide the camera home over ~0.7 s. The
// home pose is captured AFTER ?cam parsing, so a ?cam link resets to ITS
// view, not the hardcoded default. Wall-clock driven on purpose: the dt
// clamp (0.05) would stretch the tween at low fps. Any user input
// (pointerdown/wheel) cancels the tween so it never fights the user.
// Reduced-motion: the glide is user-initiated, short, and bounded, so it
// plays the same for everyone (the vestibular triggers — zoom-blur/wobble —
// stay skipped under REDUCED_MOTION, as before).
const HOME = {
  pos: camera.position.clone(),
  target: controls.target.clone(),
};
const RESET_MS = 700;
let resetTween = null;                 // { t0, fromPos, fromTarget } | null
function resetView() {
  resetTween = {
    t0: performance.now(),
    fromPos: camera.position.clone(),
    fromTarget: controls.target.clone(),
  };
}
function cancelResetTween() { resetTween = null; }
function updateResetTween() {
  if (!resetTween) return;
  const p = Math.min(1, (performance.now() - resetTween.t0) / RESET_MS);
  // easeInOutCubic
  const e = p < 0.5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2;
  camera.position.lerpVectors(resetTween.fromPos, HOME.pos, e);
  controls.target.lerpVectors(resetTween.fromTarget, HOME.target, e);
  if (p >= 1) {
    // R1-A1: exact copy, not lerp(…,1) — a+(b−a) is float-inexact in general.
    // (controls.update() on this frame still clamps to min/maxDistance +
    // maxPolarAngle, so a ?cam HOME outside those constraints lands on the
    // clamped pose — same as orbiting there manually.)
    camera.position.copy(HOME.pos);
    controls.target.copy(HOME.target);
    resetTween = null;
  }
}

// ---------------------------------------------------------------------------
// Environment: day / night ambience (the product photos show both)
// ---------------------------------------------------------------------------
const ENV = {
  night: param('night', '1') === '1',   // night is the default look; ?night=0 for day
  day: {
    bgTop: new THREE.Color(0x2a3550), bgBot: new THREE.Color(0x0d1120),
    hemi: 0.55, key: 1.15, rim: 0.5, amb: 0.28,
  },
  nightEnv: {
    bgTop: new THREE.Color(0x070a14), bgBot: new THREE.Color(0x020308),
    hemi: 0.10, key: 0.22, rim: 0.60, amb: 0.07,
  },
};

// gradient background — procedural float-precision gradient quad ("the HDR
// way", User directive): the old 2x256 8-bit canvas texture posterized into
// visible bands when stretched, and dithering it just added noise. The
// shader computes the gradient analytically in float; the tonemapping +
// colorspace chunks make it behave like any built-in material in both
// pipeline paths (composer: OutputPass tone-maps it; direct/lite render:
// ACES in-shader), and the film grain dithers the final 8-bit conversion
// for free. Repainted via uniforms on day/night switch — no texture
// reallocation, no GPU leak.
const bgQuadMat = new THREE.ShaderMaterial({
  uniforms: {
    uTop: { value: new THREE.Color(ENV.day.bgTop) },
    uBot: { value: new THREE.Color(ENV.day.bgBot) },
  },
  vertexShader: /* glsl */`
    varying vec2 vUv;
    void main() {
      vUv = uv;
      gl_Position = vec4(position.xy, 0.999999, 1.0);  // fullscreen clip-space quad
    }`,
  fragmentShader: /* glsl */`
    uniform vec3 uTop, uBot;
    varying vec2 vUv;
    void main() {
      gl_FragColor = vec4(mix(uBot, uTop, vUv.y), 1.0);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`,
  depthTest: false,
  depthWrite: false,
});
const bgQuad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), bgQuadMat);
bgQuad.frustumCulled = false;
bgQuad.renderOrder = -999;
scene.add(bgQuad);
function paintBackground(top, bot) {
  bgQuadMat.uniforms.uTop.value.copy(top);
  bgQuadMat.uniforms.uBot.value.copy(bot);
}
paintBackground(ENV.day.bgTop, ENV.day.bgBot);

// ---------------------------------------------------------------------------
// Lights
// ---------------------------------------------------------------------------
const hemi = new THREE.HemisphereLight(0xbfd4ff, 0x3a2f22, ENV.day.hemi);
scene.add(hemi);

const amb = new THREE.AmbientLight(0xffffff, ENV.day.amb);
scene.add(amb);

const key = new THREE.DirectionalLight(0xfff2dd, ENV.day.key);
key.position.set(6, 9, 7);
if (!IS_MOBILE) {
  key.castShadow = true;
  key.shadow.mapSize.set(1024, 1024);
  key.shadow.camera.left = -6; key.shadow.camera.right = 6;
  key.shadow.camera.top = 9; key.shadow.camera.bottom = -1;
  key.shadow.camera.near = 2; key.shadow.camera.far = 30;
  key.shadow.bias = -0.0015;
}
scene.add(key);

const rim = new THREE.DirectionalLight(0x9fc4ff, ENV.day.rim);
rim.position.set(-7, 5, -8);
scene.add(rim);

// the product's warm-white LED: lives at the campfire inside the dome
const ledLight = new THREE.PointLight(0xffb347, 0.0, 7.5, 2.0);
ledLight.position.set(0.15, 4.5, 1.40);   // at the fire's z: warms the pool side, off the snowman's face (4cd at 0.9 = clipped white body)
scene.add(ledLight);

// soft warm fill from the LED so the whole scene glows when ON
const ledFill = new THREE.PointLight(0xffd9a0, 0.0, 9.0, 2.0);
ledFill.position.set(0, 4.6, 0.4);
scene.add(ledFill);

// secondary flickering fire light — local warmth on the snowman & snow
const ledFire2 = new THREE.PointLight(0xff8c2a, 0.0, 2.5, 2.0);
ledFire2.position.set(0.18, CFG.floorY + 0.40, 1.49);   // dead center of the flame cone (user directive; dark flame albedo keeps the mesh emissive-driven)
scene.add(ledFire2);

// ---------------------------------------------------------------------------
// Procedural textures
// ---------------------------------------------------------------------------
function canvasTexture(size, draw, repeat) {
  const c = document.createElement('canvas');
  c.width = c.height = size;
  draw(c.getContext('2d'), size);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  if (repeat) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(repeat[0], repeat[1]); }
  t.anisotropy = 4;
  return t;
}

// fir-needle texture for the base tiers
const needleTex = canvasTexture(512, (g, s) => {
  const grad = g.createLinearGradient(0, 0, 0, s);
  grad.addColorStop(0, '#2e7d32');
  grad.addColorStop(1, '#1b5e20');
  g.fillStyle = grad;
  g.fillRect(0, 0, s, s);
  for (let i = 0; i < 2600; i++) {
    const x = Math.random() * s, y = Math.random() * s;
    const len = 5 + Math.random() * 10;
    const a = Math.PI / 2 + (Math.random() - 0.5) * 1.1;
    const l = 18 + Math.random() * 30;
    g.strokeStyle = `hsla(${110 + Math.random() * 30}, ${45 + Math.random() * 25}%, ${16 + Math.random() * 26}%, .5)`;
    g.lineWidth = 1;
    g.beginPath();
    g.moveTo(x, y);
    g.lineTo(x + Math.cos(a) * len, y + Math.sin(a) * len);
    g.stroke();
  }
}, [3, 1]);

// soft round glitter sprite
const glitterTex = canvasTexture(64, (g, s) => {
  const grad = g.createRadialGradient(s / 2, s / 2, 0, s / 2, s / 2, s / 2);
  grad.addColorStop(0, 'rgba(255,255,255,1)');
  grad.addColorStop(0.35, 'rgba(255,250,240,.85)');
  grad.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = grad;
  g.fillRect(0, 0, s, s);
});

// six-arm snowflake sprite
const flakeTex = canvasTexture(128, (g, s) => {
  g.clearRect(0, 0, s, s);
  g.strokeStyle = 'rgba(255,255,255,.95)';
  g.lineWidth = 5;
  g.lineCap = 'round';
  const cx = s / 2, cy = s / 2, R = s * 0.42;
  for (let i = 0; i < 6; i++) {
    const a = (i / 6) * Math.PI * 2;
    const dx = Math.cos(a), dy = Math.sin(a);
    g.beginPath();
    g.moveTo(cx, cy);
    g.lineTo(cx + dx * R, cy + dy * R);
    g.stroke();
    // branchlets
    for (const t of [0.45, 0.7]) {
      const bx = cx + dx * R * t, by = cy + dy * R * t;
      for (const sgn of [-1, 1]) {
        const ba = a + sgn * 0.9;
        g.beginPath();
        g.moveTo(bx, by);
        g.lineTo(bx + Math.cos(ba) * R * 0.22, by + Math.sin(ba) * R * 0.22);
        g.stroke();
      }
    }
  }
});

// red diagonal stripe (ornament ball)
const stripeTex = canvasTexture(256, (g, s) => {
  g.fillStyle = '#f6f2ea';
  g.fillRect(0, 0, s, s);
  g.strokeStyle = '#c62828';
  g.lineWidth = s * 0.09;
  for (let i = -s; i < s * 2; i += s * 0.28) {
    g.beginPath();
    g.moveTo(i, 0);
    g.lineTo(i + s, s);
    g.stroke();
  }
});

// candy-cane stripes
const caneTex = canvasTexture(128, (g, s) => {
  g.fillStyle = '#f6f2ea';
  g.fillRect(0, 0, s, s);
  g.strokeStyle = '#c62828';
  g.lineWidth = s * 0.16;
  for (let i = -s; i < s * 2; i += s * 0.34) {
    g.beginPath();
    g.moveTo(i, 0);
    g.lineTo(i + s * 0.7, s);
    g.stroke();
  }
}, [1, 6]);

// subtle snow sparkle for the snowman/mound
const snowTex = canvasTexture(256, (g, s) => {
  g.fillStyle = '#f7f6f2';
  g.fillRect(0, 0, s, s);
  for (let i = 0; i < 900; i++) {
    const x = Math.random() * s, y = Math.random() * s;
    g.fillStyle = `rgba(${200 + Math.random() * 55 | 0},${205 + Math.random() * 50 | 0},255,${0.25 + Math.random() * 0.4})`;
    g.fillRect(x, y, 1.4, 1.4);
  }
}, [2, 2]);

// ---------------------------------------------------------------------------
// Material helpers
// ---------------------------------------------------------------------------
const MAT = {
  white: (rough = 0.85) => new THREE.MeshStandardMaterial({ color: 0xf7f6f2, roughness: rough, map: snowTex }),
  red: (rough = 0.55) => new THREE.MeshStandardMaterial({ color: 0xc62828, roughness: rough }),
  darkRed: (rough = 0.5) => new THREE.MeshStandardMaterial({ color: 0x9e1b1b, roughness: rough }),
  green: (rough = 0.7) => new THREE.MeshStandardMaterial({ color: 0x2e7d32, roughness: rough }),
  darkGreen: (rough = 0.75) => new THREE.MeshStandardMaterial({ color: 0x1b5e20, roughness: rough }),
  gold: () => new THREE.MeshStandardMaterial({ color: 0xdcb545, roughness: 0.32, metalness: 0.55, emissive: 0x6a5212, emissiveIntensity: 0.55 }),
  silver: () => new THREE.MeshStandardMaterial({ color: 0xe8ecf2, roughness: 0.28, metalness: 0.55, emissive: 0x30363e, emissiveIntensity: 0.4 }),
  black: (rough = 0.45) => new THREE.MeshStandardMaterial({ color: 0x1a1a1a, roughness: rough }),
  skin: () => new THREE.MeshStandardMaterial({ color: 0xf5d0b0, roughness: 0.75 }),
  tan: () => new THREE.MeshStandardMaterial({ color: 0xd7b98e, roughness: 0.85 }),
  brown: () => new THREE.MeshStandardMaterial({ color: 0x5d4030, roughness: 0.8 }),
  blue: (rough = 0.55) => new THREE.MeshStandardMaterial({ color: 0x1976d2, roughness: rough }),
  gray: () => new THREE.MeshStandardMaterial({ color: 0x6b7280, roughness: 0.7 }),
  orange: () => new THREE.MeshStandardMaterial({ color: 0xf57c00, roughness: 0.6 }),
  pink: () => new THREE.MeshStandardMaterial({ color: 0xf2a0a0, roughness: 0.8 }),
};

function mesh(geo, mat, x = 0, y = 0, z = 0, parent = scene) {
  const m = new THREE.Mesh(geo, mat);
  m.position.set(x, y, z);
  parent.add(m);
  return m;
}
function sphere(r, mat, x, y, z, parent, seg = 24) {
  return mesh(new THREE.SphereGeometry(r, seg, Math.max(8, seg >> 1)), mat, x, y, z, parent);
}
function cyl(rt, rb, h, mat, x, y, z, parent, seg = 20, open = false) {
  return mesh(new THREE.CylinderGeometry(rt, rb, h, seg, 1, open), mat, x, y, z, parent);
}
function cone(r, h, mat, x, y, z, parent, seg = 20) {
  return mesh(new THREE.ConeGeometry(r, h, seg), mat, x, y, z, parent);
}

// ---------------------------------------------------------------------------
// Glass dome — custom fresnel shader (cheap, mobile-safe, NaN-clamped)
// ---------------------------------------------------------------------------
const domeGroup = new THREE.Group();
scene.add(domeGroup);

const domeUniforms = {
  uCamPos: { value: new THREE.Vector3() },
  uTint: { value: new THREE.Color(0xbfd8e8) },
  uOpacity: { value: 0.075 },
  uFire: { value: 0.0 },
  uFirePos: { value: new THREE.Vector3(0.18, CFG.floorY + 0.4, 1.49) },
};
const domeMat = new THREE.ShaderMaterial({
  uniforms: domeUniforms,
  transparent: true,
  depthWrite: false,
  side: THREE.FrontSide,
  vertexShader: /* glsl */`
    varying vec3 vWorldPos;
    varying vec3 vNormalW;
    void main() {
      vec4 wp = modelMatrix * vec4(position, 1.0);
      vWorldPos = wp.xyz;
      vNormalW = normalize(mat3(modelMatrix) * normal);
      gl_Position = projectionMatrix * viewMatrix * wp;
    }`,
  fragmentShader: /* glsl */`
    uniform vec3 uCamPos;
    uniform vec3 uTint;
    uniform float uOpacity;
    uniform float uFire;
    uniform vec3 uFirePos;
    varying vec3 vWorldPos;
    varying vec3 vNormalW;
    // LINEAR-SPACE OUTPUT (the RULE — same bug class as the aurora, e6bada8):
    // this material feeds the HDR composer, so every display-space constant
    // must be converted to linear HERE; OutputPass applies ACES+sRGB at the
    // end. Raw display constants get gamma-amplified by that encode, which
    // steepened the fresnel rim gradient into visible concentric
    // posterization bands around the dome (User: "banding around the dome").
    vec3 sRGBToLinear(vec3 c) {
      return mix(c / 12.92, pow((c + 0.055) / 1.055, vec3(2.4)), step(0.04045, c));
    }
    void main() {
      vec3 N = normalize(vNormalW);
      vec3 V = normalize(uCamPos - vWorldPos);
      // clamp BEFORE pow — negative-base pow is NaN on fast-math mobile GPUs
      float NdV = clamp(dot(N, V), 0.0, 1.0);
      float fres = pow(1.0 - NdV, 3.6);
      vec3 L1 = normalize(vec3(0.55, 0.85, 0.5));
      vec3 H1 = normalize(L1 + V);
      float spec1 = pow(clamp(dot(N, H1), 0.0, 1.0), 110.0);
      vec3 L2 = normalize(vec3(-0.7, 0.25, -0.55));
      vec3 H2 = normalize(L2 + V);
      float spec2 = pow(clamp(dot(N, H2), 0.0, 1.0), 70.0) * 0.32;
      // faint prismatic sheen at grazing angles (product photos show rainbows)
      vec3 irid = 0.5 + 0.5 * cos(6.28318 * (fres * 1.4 + vec3(0.0, 0.33, 0.67)));
      // GLASS look per User ("too white or bright... feels more like glass"):
      // near-invisible body (tint weight 0.15), THIN cool rim (pow 3.6, not
      // white), sharp dimmer highlights — not a milky opaque band
      vec3 col = uTint * 0.15
               + fres * sRGBToLinear(mix(vec3(0.55, 0.68, 0.85), irid, 0.35)) * 0.60
               + (spec1 * 0.38 + spec2) * sRGBToLinear(vec3(1.0, 0.98, 0.92));
      // warm fire glow kissing the glass from below when the LED is on
      float fireD = distance(vWorldPos, uFirePos);
      float fireGlow = uFire * exp(-fireD * 0.55) * (1.0 - smoothstep(3.2, 6.0, vWorldPos.y));
      col += fireGlow * sRGBToLinear(vec3(1.0, 0.62, 0.25)) * 0.5;
      float alpha = clamp(uOpacity + fres * 0.42 + (spec1 * 0.6 + spec2) * 0.7 + fireGlow * 0.12, 0.0, 0.80);
      gl_FragColor = vec4(col, alpha);
    }`,
});
const dome = new THREE.Mesh(new THREE.SphereGeometry(CFG.domeR, 64, 48), domeMat);
dome.position.y = CFG.domeCY;
dome.renderOrder = 10;
domeGroup.add(dome);

// subtle inner liquid sheen (very faint, sells the "water globe" volume)
const liquidMat = new THREE.MeshBasicMaterial({
  color: 0x8fb4cc, transparent: true, opacity: 0.03,
  side: THREE.BackSide, depthWrite: false,
});
const liquid = new THREE.Mesh(new THREE.SphereGeometry(CFG.domeR - 0.06, 48, 32), liquidMat);
liquid.position.y = CFG.domeCY;
liquid.renderOrder = 9;
domeGroup.add(liquid);

// ---------------------------------------------------------------------------
// Tree-shaped base — stacked scalloped branch skirts
// ---------------------------------------------------------------------------
const baseGroup = new THREE.Group();
scene.add(baseGroup);

function tierGeometry(topR, botR, h, scallops, seed) {
  const geo = new THREE.CylinderGeometry(topR, botR, h, 110, 5, true);
  const pos = geo.attributes.position;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
    const r = Math.hypot(x, z);
    if (r < 1e-4) continue;
    const th = Math.atan2(z, x);
    const w = 1 - (y + h / 2) / h;              // 1 at bottom rim, 0 at top
    const ph = scallops * th + seed;
    // rounded frond lobes with creases between them (not a smooth ripple)
    const lobe = Math.sin(ph) + 0.38 * Math.sin(2 * ph + 0.7);
    const frond = 1 + 0.075 * lobe * Math.pow(w, 0.65);
    const needle = 1 + 0.018 * Math.sin(23 * th + 6.5 * y + seed * 3.1) * w;
    const s = frond * needle;
    pos.setX(i, x * s);
    pos.setZ(i, z * s);
    // frond tips droop over the lower half of each tier — the ruffled hem
    if (w > 0.4) {
      const ramp = (w - 0.4) / 0.6;
      pos.setY(i, y - 0.10 * Math.abs(Math.sin(ph)) * ramp * ramp
                  + 0.04 * Math.sin(ph + 1.7) * ramp);
    }
  }
  geo.computeVertexNormals();
  return geo;
}

const tierMat = new THREE.MeshStandardMaterial({ map: needleTex, roughness: 0.72, metalness: 0.02 });
const tiers = [
  { topR: 2.70, botR: 3.20, h: 1.30, y: 0.95, sc: 14, seed: 0.7 },
  { topR: 2.38, botR: 2.96, h: 1.15, y: 1.98, sc: 12, seed: 2.3 },
  { topR: 2.16, botR: 2.70, h: 1.00, y: 2.88, sc: 10, seed: 4.1 },
];
for (const t of tiers) {
  const m = mesh(tierGeometry(t.topR, t.botR, t.h, t.sc, t.seed), tierMat, 0, t.y, 0, baseGroup);
  m.castShadow = !IS_MOBILE;
  m.receiveShadow = !IS_MOBILE;
}
// solid core so no see-through gaps between skirts
mesh(new THREE.CylinderGeometry(2.2, 3.0, 3.1, 48, 1, false), MAT.darkGreen(0.8), 0, 1.6, 0, baseGroup);
// foot ring
const foot = mesh(new THREE.CylinderGeometry(3.12, 3.2, 0.34, 96), MAT.darkGreen(0.7), 0, 0.17, 0, baseGroup);
foot.receiveShadow = !IS_MOBILE;
// collar the dome seats into
mesh(new THREE.TorusGeometry(2.34, 0.13, 12, 72), MAT.darkGreen(0.6), 0, CFG.baseTopY, 0, baseGroup)
  .rotation.x = Math.PI / 2;

// --- frond ruffles: rings of drooping bough petals over each tier ---
// (the real base is layered pine-bough frills, not smooth cones)
const frondMat = new THREE.MeshStandardMaterial({
  map: needleTex, roughness: 0.75, metalness: 0.02, side: THREE.DoubleSide,
});
function makeFrondGeo(len, width, droop) {
  const segU = 9, segV = 6;
  const pos = [], idx = [], uv = [];
  for (let iu = 0; iu <= segU; iu++) {
    const u = iu / segU;
    // fan profile: narrow at the attach point, widest ~60% out, tapered tip
    const halfW = width * (0.30 + 0.70 * Math.sin(Math.min(u * 1.25, 1.0) * Math.PI * 0.72))
      * (1 - 0.25 * u * u);
    for (let iv = 0; iv <= segV; iv++) {
      const v = (iv / segV) * 2 - 1;
      const radial = u * len;
      const drop = -droop * u * u;                       // quadratic droop
      const cup = 0.10 * width * v * v * (0.4 + 0.6 * u); // edges curl up
      pos.push(v * halfW, drop + cup, radial);
      uv.push((v + 1) / 2, u);
    }
  }
  for (let iu = 0; iu < segU; iu++) {
    for (let iv = 0; iv < segV; iv++) {
      const a = iu * (segV + 1) + iv;
      const b = a + segV + 1;
      idx.push(a, b, a + 1, b, b + 1, a + 1);
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.setIndex(idx);
  geo.computeVertexNormals();
  return geo;
}
function addFrondRing(yAttach, rAttach, count, len, width, droop, phase) {
  const geo = makeFrondGeo(len, width, droop);
  const inst = new THREE.InstancedMesh(geo, frondMat, count);
  const m4 = new THREE.Matrix4();
  const q = new THREE.Quaternion();
  const e = new THREE.Euler();
  const p = new THREE.Vector3();
  const one = new THREE.Vector3(1, 1, 1);
  for (let i = 0; i < count; i++) {
    const a = phase + (i / count) * Math.PI * 2;
    p.set(Math.cos(a) * rAttach, yAttach, Math.sin(a) * rAttach);
    e.set((Math.random() - 0.5) * 0.14,
          Math.PI / 2 - a + (Math.random() - 0.5) * 0.10,
          (Math.random() - 0.5) * 0.12);
    q.setFromEuler(e);
    m4.compose(p, q, one);
    inst.setMatrixAt(i, m4);
  }
  inst.instanceMatrix.needsUpdate = true;
  inst.castShadow = !IS_MOBILE;
  inst.receiveShadow = !IS_MOBILE;
  baseGroup.add(inst);
}
addFrondRing(0.45, 3.10, 18, 0.40, 0.58, 0.28, 0.3);  // foot ruffle
addFrondRing(1.58, 2.72, 16, 0.55, 0.60, 0.45, 0.0);  // bottom tier
addFrondRing(2.53, 2.40, 14, 0.50, 0.60, 0.40, 0.4);  // middle tier
addFrondRing(3.30, 2.18, 12, 0.42, 0.62, 0.32, 0.2);  // top tier (under the glass)

// ---------------------------------------------------------------------------
// Base decorations
// ---------------------------------------------------------------------------
const deco = new THREE.Group();
scene.add(deco);

// --- gold bead garland swags (instanced) ---
const beadGeo = new THREE.SphereGeometry(0.055, 10, 8);
// Dedicated glowing bead material: warm emissive so the garland reads as a
// lit string; the thin string below keeps the plain gold (wire, not light).
const beadMat = new THREE.MeshStandardMaterial({
  color: 0xdcb545, roughness: 0.3, metalness: 0.55,
  emissive: 0xff9d3c, emissiveIntensity: 0.85,
});
const beadTransforms = [];
const swagDefs = [];
// outer radius of the tier cones at height y (tiers overlap; take outermost)
function tierRadiusAt(y) {
  let r = 0;
  for (const t of tiers) {
    const y0 = t.y - t.h / 2, y1 = t.y + t.h / 2;
    if (y >= y0 && y <= y1) {
      const f = (y - y0) / t.h;
      r = Math.max(r, t.botR + (t.topR - t.botR) * f);
    }
  }
  return r;
}
function addSwag(y0, a0, a1, sag, n = 17) {
  const pts = [];
  for (let i = 0; i <= n; i++) {
    const t = i / n;
    const a = a0 + (a1 - a0) * t;
    const drop = Math.sin(Math.PI * t) * sag;
    const y = y0 - drop;
    // hug the branch cone so swags drape over the tree, never bury into it
    const r = Math.max(0.2, tierRadiusAt(y)) + 0.08;
    const p = { x: Math.cos(a) * r, y, z: Math.sin(a) * r };
    beadTransforms.push(p);
    pts.push(new THREE.Vector3(p.x, p.y, p.z));
  }
  swagDefs.push(pts);
}
// swags around each tier (front arcs + sides)
addSwag(1.42, -0.4, 1.1, 0.34); addSwag(1.42, 1.5, 3.0, 0.34);
addSwag(1.42, 3.4, 4.9, 0.34); addSwag(1.42, 5.2, 5.9, 0.34);
addSwag(2.38, 0.2, 1.6, 0.30); addSwag(2.38, 2.1, 3.6, 0.30);
addSwag(2.38, 4.0, 5.6, 0.30);
addSwag(3.22, 0.6, 2.2, 0.26); addSwag(3.22, 3.0, 4.6, 0.26);
addSwag(3.22, 5.0, 5.8, 0.26);
const beads = new THREE.InstancedMesh(beadGeo, beadMat, beadTransforms.length);
{
  const m4 = new THREE.Matrix4();
  beadTransforms.forEach((b, i) => {
    m4.makeTranslation(b.x, b.y, b.z);
    beads.setMatrixAt(i, m4);
  });
}
beads.instanceMatrix.needsUpdate = true;
deco.add(beads);
// thin gold string through each swag so beads read as a garland, not floaters
for (const pts of swagDefs) {
  const curve = new THREE.CatmullRomCurve3(pts);
  deco.add(new THREE.Mesh(new THREE.TubeGeometry(curve, 48, 0.013, 6), MAT.gold()));
}

// twinkling fairy lights along the garland (the product's "twinkling lights")
const twinks = [];
{
  const twMat = new THREE.SpriteMaterial({
    map: glitterTex, transparent: true, opacity: 0.6,
    blending: THREE.AdditiveBlending, depthWrite: false,
  });
  // Hotter than 1.0 in linear working space: peaks cross the bloom
  // threshold (1.0) so every fairy light grows a real glow halo.
  twMat.color.setRGB(1.9, 1.45, 0.8);
  // Colorful festive palette — each entry boosted so colored lights ALSO
  // cross the bloom threshold (luminance > 1.0). Weighted: more gold, then
  // the classic multicolor mix.
  const TWINK_COLORS = [
    [1.90, 1.45, 0.80],  // gold   w 0.30
    [2.50, 0.75, 0.65],  // red    w 0.18
    [0.75, 2.50, 0.85],  // green  w 0.18
    [0.70, 1.10, 2.50],  // blue   w 0.16
    [2.50, 0.80, 1.70],  // pink   w 0.10
    [0.70, 2.30, 2.50],  // cyan   w 0.08
  ];
  const TWINK_W = [0.30, 0.18, 0.18, 0.16, 0.10, 0.08];
  function pickTwinkColor() {
    let r = Math.random(), acc = 0;
    for (let i = 0; i < TWINK_W.length; i++) {
      acc += TWINK_W[i];
      if (r <= acc) return TWINK_COLORS[i];
    }
    return TWINK_COLORS[0];
  }
  for (const pts of swagDefs) {
    for (let i = 2; i < pts.length - 1; i += 3) {
      const s = new THREE.Sprite(twMat.clone());
      const c = pickTwinkColor();
      s.material.color.setRGB(c[0], c[1], c[2]);
      const base = 0.19 + Math.random() * 0.09;   // bigger lights, bigger halos
      s.scale.set(base, base, 1);
      s.position.copy(pts[i]);
      s.position.y -= 0.03;
      s.renderOrder = 7;
      deco.add(s);
      twinks.push({ sprite: s, base, phase: Math.random() * Math.PI * 2, speed: 1.2 + Math.random() * 2.2 });
    }
  }
  // Sub-bloom colored-dot clusters (gift + bear): bright dots that read
  // against the foliage WITHOUT stacking halos into blowouts (additive
  // sprites stack — vision-gated twice).
  const CC = [
    [1.05, 0.80, 0.44], [1.30, 0.42, 0.38], [0.40, 1.15, 0.44],
    [0.40, 0.62, 1.30], [1.30, 0.44, 0.85], [0.40, 1.05, 1.15],
  ];
  const CW = [0.30, 0.18, 0.18, 0.16, 0.10, 0.08];
  // --- gift-box cluster ---
  {
    const gx = -2.05, gy = 0.34, gz = 2.28;   // gift anchor (matches gift group)
    const outA = Math.atan2(gz, gx);          // outward from the tree axis
    for (let i = 0; i < 4; i++) {
      const s = new THREE.Sprite(twMat.clone());
      let r = Math.random(), acc = 0, ci = 0;
      for (let k = 0; k < CW.length; k++) { acc += CW[k]; if (r <= acc) { ci = k; break; } }
      const c = CC[ci];
      s.material.color.setRGB(c[0], c[1], c[2]);
      const base = 0.12 + Math.random() * 0.05;
      s.scale.set(base, base, 1);
      const a = outA + (i / 3 - 0.5) * 2.2;   // wide arc: no additive overlap
      const rr = 0.45 + Math.random() * 0.17;
      s.position.set(gx + Math.cos(a) * rr,
                     gy + 0.05 + Math.random() * 0.38,
                     gz + Math.sin(a) * rr);
      s.renderOrder = 7;
      deco.add(s);
      twinks.push({ sprite: s, base, cluster: true,
                    phase: Math.random() * Math.PI * 2,
                    speed: 1.4 + Math.random() * 2.0 });
    }
  }
  // --- teddy-bear cluster: lights near the bear so no decoration reads flat
  {
    const bx = 0.33, by = 1.45, bz = 3.02;   // bear anchor (matches bear group)
    const outA = Math.atan2(bz, bx);          // outward from the tree axis
    for (let i = 0; i < 4; i++) {
      const s = new THREE.Sprite(twMat.clone());
      let r = Math.random(), acc = 0, ci = 0;
      for (let k = 0; k < CW.length; k++) { acc += CW[k]; if (r <= acc) { ci = k; break; } }
      const c = CC[ci];
      s.material.color.setRGB(c[0], c[1], c[2]);
      const base = 0.12 + Math.random() * 0.05;
      s.scale.set(base, base, 1);
      const a = outA + (i / 3 - 0.5) * 2.2;   // wide arc: no additive overlap
      const rr = 0.45 + Math.random() * 0.17;
      s.position.set(bx + Math.cos(a) * rr,
                     by - 0.05 + Math.random() * 0.45,
                     bz + Math.sin(a) * rr);
      s.renderOrder = 7;
      deco.add(s);
      twinks.push({ sprite: s, base, cluster: true,
                    phase: Math.random() * Math.PI * 2,
                    speed: 1.4 + Math.random() * 2.0 });
    }
  }
}
// --- anamorphic streaks on the garland bulbs: the anamorphic-lens
// signature — thin horizontal cyan flares on bright point lights --------
const garlandStreaks = [];
{
  const cv = document.createElement('canvas');
  cv.width = cv.height = 128;
  const ctx = cv.getContext('2d');
  ctx.save();
  ctx.translate(64, 64);
  ctx.scale(1, 0.09);
  const g = ctx.createRadialGradient(0, 0, 0, 0, 0, 64);
  g.addColorStop(0, 'rgba(235,248,255,0.95)');
  g.addColorStop(0.2, 'rgba(170,220,255,0.5)');
  g.addColorStop(1, 'rgba(120,180,255,0)');
  ctx.fillStyle = g;
  ctx.beginPath(); ctx.arc(0, 0, 64, 0, Math.PI * 2); ctx.fill();
  ctx.restore();
  const stTex = new THREE.CanvasTexture(cv);
  stTex.colorSpace = THREE.SRGBColorSpace;
  let idx = 0;
  for (const t of twinks) {
    if (t.cluster || idx++ % 6 !== 0) continue;
    const s = new THREE.Sprite(new THREE.SpriteMaterial({
      map: stTex, color: 0x9fd8ff, transparent: true, opacity: 0,
      blending: THREE.AdditiveBlending, depthTest: true, depthWrite: false,
    }));
    s.scale.set(1.5, 0.16, 1);
    s.position.copy(t.sprite.position);
    s.renderOrder = 8;
    deco.add(s);
    garlandStreaks.push(s);
  }
}
// warm accent light so the gift box itself is lit (follows the LIGHT toggle)
const giftLight = new THREE.PointLight(0xffc46a, 0, 2.6, 2.0);
giftLight.position.set(-2.05, 1.30, 2.85);   // farther out: soft pool, no hotspot
scene.add(giftLight);
// warm accent light for the teddy bear — sprites glow but cast nothing, so
// the bear needs a real light or it stays unlit no matter how many dots orbit it
const bearLight = new THREE.PointLight(0xffc46a, 0, 2.8, 2.0);
bearLight.position.set(0.85, 2.30, 3.70);    // front-right, ~0.9 out: soft pool
scene.add(bearLight);

// sparse golden dust motes drifting around the globe — ambient magic
const dustMotes = [];
{
  const dustMat = new THREE.SpriteMaterial({
    map: glitterTex, color: 0xffe9b0, transparent: true, opacity: 0.2,
    blending: THREE.AdditiveBlending, depthWrite: false,
  });
  for (let i = 0; i < 46; i++) {
    const s = new THREE.Sprite(dustMat.clone());
    const base = 0.05 + Math.random() * 0.09;
    s.scale.set(base, base, 1);
    s.renderOrder = 7;
    scene.add(s);
    dustMotes.push({
      sprite: s, base,
      r: 3.4 + Math.random() * 2.4,
      a: Math.random() * Math.PI * 2,
      y: 0.5 + Math.random() * 8.0,
      spin: (Math.random() - 0.5) * 0.06,
      rise: 0.05 + Math.random() * 0.12,
      tw: 0.6 + Math.random() * 1.4,
      phase: Math.random() * Math.PI * 2,
    });
  }
}

// ---------------------------------------------------------------------------
// Outdoor snowfall (day12 — magic/charm)
// The product is the "SnowFLAKES Snowman Waterglobe" — but until now nothing
// fell OUTSIDE the dome (only the golden dust motes drifted around it). Soft
// cool-white flakes now drift down through the night air around the globe:
// an annulus (r 3.9-12.5, clear of the base foot at r 3.2) spanning y 0.1 to
// 10.5, wrapping at the bottom. NIGHT-GATED like the aurora (eased on the
// same target and rate so the two fade together; the pass is skipped
// entirely in day mode). Motion is a pure function of time computed in the
// VERTEX SHADER — no per-frame CPU updates and no ?ff-loop state (same
// discipline as the smoke wisps, day10). Normal-blended: snow REFLECTS, it
// does not glow — additive would stack into white blowouts over bright
// areas. Depth-tested, so the opaque base/interior occlude the far side;
// near-faded so flakes passing close to the lens dissolve instead of
// smearing. ?nosnowout=1 is the A/B toggle (value-parsed, like ?nosmoke).
// ---------------------------------------------------------------------------
const SNOWOUT_OFF = param('nosnowout', '0') === '1';
const outdoorSnow = {
  count: IS_MOBILE ? 340 : 950,
  points: null,
  mat: null,
  off: SNOWOUT_OFF,
};
let snowNight = ENV.night ? 1.0 : 0.0;   // eases with the aurora target
{
  const n = outdoorSnow.count;
  const R0 = 3.9, R1 = 12.5;             // annulus: clear of the base foot
  const TOP = 10.5, BOT = 0.1;           // fall span (wraps at the bottom)
  const pos = new Float32Array(n * 3);
  const seed = new Float32Array(n * 4);  // y0, fall speed, sway amp, sway freq
  const twk = new Float32Array(n * 2);   // twinkle freq, phase 0..1
  const size = new Float32Array(n);
  for (let i = 0; i < n; i++) {
    // uniform-area annulus distribution (sqrt of lerped squares)
    const r = Math.sqrt(R0 * R0 + Math.random() * (R1 * R1 - R0 * R0));
    const a = Math.random() * Math.PI * 2;
    pos[i * 3] = Math.cos(a) * r;
    pos[i * 3 + 1] = 0;                  // y is computed in-shader from aSeed.x
    pos[i * 3 + 2] = Math.sin(a) * r;
    seed[i * 4] = Math.random() * (TOP - BOT);       // y0: even vertical spread
    seed[i * 4 + 1] = 0.22 + Math.random() * 0.5;    // fall speed (u/s, gentle)
    seed[i * 4 + 2] = 0.12 + Math.random() * 0.38;   // sway amplitude
    seed[i * 4 + 3] = 0.35 + Math.random() * 0.75;   // sway frequency
    twk[i * 2] = 0.6 + Math.random() * 1.5;          // twinkle frequency
    twk[i * 2 + 1] = Math.random();                  // twinkle phase
    size[i] = 0.7 + Math.random() * 0.9;
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  geo.setAttribute('aSeed', new THREE.BufferAttribute(seed, 4));
  geo.setAttribute('aTw', new THREE.BufferAttribute(twk, 2));
  geo.setAttribute('aSize', new THREE.BufferAttribute(size, 1));
  const mat = new THREE.ShaderMaterial({
    uniforms: {
      uMap: { value: glitterTex },
      uTime: { value: 0 },
      uPixelRatio: { value: renderer.getPixelRatio() },
      uNight: { value: snowNight },
    },
    transparent: true,
    depthWrite: false,
    blending: THREE.NormalBlending,
    vertexShader: /* glsl */`
      attribute vec4 aSeed;   // y0, fall, swayA, swayF
      attribute vec2 aTw;     // twinkle freq, phase 0..1
      attribute float aSize;
      uniform float uTime;
      uniform float uPixelRatio;
      uniform float uNight;
      varying float vA;
      void main() {
        // fall + wrap: a pure function of time (no CPU state, ?ff-safe)
        float span = 10.4;                          // TOP 10.5 - BOT 0.1
        float y = 10.5 - mod(aSeed.x + aSeed.y * uTime, span);
        float ph = aTw.y * 6.28318;
        float x = position.x + sin(uTime * aSeed.w + ph) * aSeed.z;
        float z = position.z + cos(uTime * aSeed.w * 0.83 + ph * 1.7) * aSeed.z * 0.7;
        vec4 mv = modelViewMatrix * vec4(x, y, z, 1.0);
        float dist = max(-mv.z, 0.001);
        // twinkle + near-fade: flakes passing the lens dissolve, not smear
        float tw = 0.78 + 0.22 * sin(uTime * aTw.x + ph * 40.0);
        vA = tw * uNight * smoothstep(1.0, 3.5, dist) * 0.85;
        float ps = aSize * uPixelRatio * (56.0 / dist);
        gl_PointSize = clamp(ps, 1.0, 26.0 * uPixelRatio);
        gl_Position = projectionMatrix * mv;
      }`,
    fragmentShader: /* glsl */`
      uniform sampler2D uMap;
      varying float vA;
      void main() {
        vec4 tex = texture2D(uMap, gl_PointCoord);
        // LINEAR-SPACE OUTPUT (the rule — this feeds the HDR composer):
        // cool moonlit-white tint, converted from display space HERE.
        vec3 tint = vec3(0.88, 0.92, 1.0);
        tint = mix(tint / 12.92, pow((tint + 0.055) / 1.055, vec3(2.4)),
                   step(0.04045, tint));
        gl_FragColor = vec4(tint * tex.rgb, tex.a * vA);
      }`,
  });
  const pts = new THREE.Points(geo, mat);
  pts.frustumCulled = false;   // shader displaces y; a static bbox would cull wrongly
  pts.renderOrder = 2;         // after aurora(1), before interior glitter(5) /
                               // sprites(6+) / liquid(9) / dome(10). Known,
                               // accepted inversion (R1-B): a flake passing IN
                               // FRONT of the dome gets the interior's order-5+
                               // sprites blended over it (both depthWrite:false)
                               // — inherent to the scene-wide transparent
                               // strategy; the 1.0-3.5 near-fade keeps it moot.
  pts.visible = !SNOWOUT_OFF;
  scene.add(pts);
  outdoorSnow.points = pts;
  outdoorSnow.mat = mat;
}

// --- generic GLB object upgrade -------------------------------------------
// Hand-built fallback shows instantly; the proper CC0 model swaps in on
// load. Normalized to targetH world units, bottom at sinkY, centered on the
// anchor; the parent group keeps position/rotation. glbStatus[file] tracks
// each load for the probe (exposed as __mirror.glbStatus).
const glbStatus = {};
const _glbLoader = new GLTFLoader();
function loadModelGLB(file, targetH, group, fallbackFactory, sinkY = 0) {
  glbStatus[file] = false;
  if (fallbackFactory) group.add(fallbackFactory());
  _glbLoader.load(new URL('../assets/' + file, import.meta.url).href, (gltf) => {
    const model = gltf.scene;
    model.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
    while (group.children.length) group.remove(group.children[0]);
    const box = new THREE.Box3().setFromObject(model);
    model.scale.setScalar(targetH / Math.max(box.max.y - box.min.y, 1e-4));
    const b2 = new THREE.Box3().setFromObject(model);
    model.position.set(-(b2.min.x + b2.max.x) / 2, sinkY - b2.min.y,
                       -(b2.min.z + b2.max.z) / 2);
    group.add(model);
    markShadowsDirty();   // day14: new castShadow geometry — refresh the depth map
    glbStatus[file] = true;
  }, undefined, () => { /* keep the hand-built fallback */ });
}

// --- teddy bear with red bow tie (front center, seated on tier 1) ---
function makeBear() {
  const g = new THREE.Group();
  const tan = MAT.tan();
  const dark = MAT.brown();
  sphere(0.24, tan, 0, 0.24, 0, g);                       // body
  sphere(0.17, tan, 0, 0.55, 0.02, g);                    // head
  sphere(0.065, tan, -0.12, 0.70, 0, g);                  // ears
  sphere(0.065, tan, 0.12, 0.70, 0, g);
  sphere(0.075, MAT.tan(), 0, 0.52, 0.15, g).scale.set(1, 0.8, 0.9); // muzzle
  sphere(0.028, dark, 0, 0.545, 0.215, g);                // nose
  sphere(0.02, MAT.black(0.3), -0.06, 0.60, 0.15, g);     // eyes
  sphere(0.02, MAT.black(0.3), 0.06, 0.60, 0.15, g);
  const armL = sphere(0.075, tan, -0.24, 0.30, 0.08, g); armL.scale.set(1, 1.5, 1);
  const armR = sphere(0.075, tan, 0.24, 0.30, 0.08, g); armR.scale.set(1, 1.5, 1);
  const legL = sphere(0.09, tan, -0.13, 0.07, 0.14, g); legL.scale.set(1, 0.8, 1.4);
  const legR = sphere(0.09, tan, 0.13, 0.07, 0.14, g); legR.scale.set(1, 0.8, 1.4);
  // red bow tie
  const bowL = mesh(new THREE.BoxGeometry(0.09, 0.055, 0.03), MAT.red(0.5), -0.05, 0.42, 0.16, g);
  const bowR = mesh(new THREE.BoxGeometry(0.09, 0.055, 0.03), MAT.red(0.5), 0.05, 0.42, 0.16, g);
  bowL.rotation.z = 0.5; bowR.rotation.z = -0.5;
  sphere(0.025, MAT.darkRed(0.5), 0, 0.42, 0.17, g);
  return g;
}
// Hero piece — proper 3D model (CC0 cartoon teddy with the product's red
// bow tie), hand-built bear kept as an instant fallback until the GLB lands.
const bear = new THREE.Group();
bear.position.set(0.33, 1.45, 3.02);
bear.rotation.y = -0.12;
const bearFallback = makeBear();
bearFallback.scale.set(1.35, 1.35, 1.35);
bear.add(bearFallback);
deco.add(bear);
let bearModelLoaded = false;
new GLTFLoader().load(
  new URL('../assets/teddy.glb', import.meta.url).href,
  (gltf) => {
    const model = gltf.scene;
    model.traverse((o) => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
    const box = new THREE.Box3().setFromObject(model);
    model.scale.setScalar(1.03 / (box.max.y - box.min.y)); // match the hand-built bear's height
    const box2 = new THREE.Box3().setFromObject(model);
    model.position.set(
      -(box2.min.x + box2.max.x) / 2,
      -box2.min.y,                                          // feet on the anchor
      -(box2.min.z + box2.max.z) / 2);
    bear.remove(bearFallback);
    bear.add(model);
    markShadowsDirty();   // day14: new castShadow geometry — refresh the depth map
    bearModelLoaded = true;
    if (window.__mirror) window.__mirror.bearLoaded = true;
  },
  undefined,
  () => { if (window.__mirror) window.__mirror.bearLoaded = false; }  // keep the fallback
);

// --- white ornament ball with red diagonal stitching ---
const stripedBall = mesh(new THREE.SphereGeometry(0.26, 28, 20),
  new THREE.MeshStandardMaterial({ map: stripeTex, roughness: 0.25 }), -1.20, 1.62, 2.79, deco);
stripedBall.rotation.z = 0.4;

// --- red gift box with gold bow ---
function makeGift() {
  const g = new THREE.Group();
  const box = mesh(new THREE.BoxGeometry(0.42, 0.34, 0.42), MAT.red(0.5), 0, 0.17, 0, g);
  mesh(new THREE.BoxGeometry(0.44, 0.06, 0.1), MAT.gold(), 0, 0.35, 0, g);
  mesh(new THREE.BoxGeometry(0.1, 0.06, 0.44), MAT.gold(), 0, 0.35, 0, g);
  mesh(new THREE.BoxGeometry(0.08, 0.36, 0.44), MAT.gold(), 0, 0.17, 0, g);
  mesh(new THREE.BoxGeometry(0.44, 0.36, 0.08), MAT.gold(), 0, 0.17, 0, g);
  const b1 = mesh(new THREE.TorusGeometry(0.07, 0.022, 8, 18), MAT.gold(), -0.06, 0.40, 0, g);
  const b2 = mesh(new THREE.TorusGeometry(0.07, 0.022, 8, 18), MAT.gold(), 0.06, 0.40, 0, g);
  b1.rotation.x = b2.rotation.x = Math.PI / 2.4;
  b1.rotation.y = 0.5; b2.rotation.y = -0.5;
  return g;
}
const gift = new THREE.Group();
gift.position.set(-2.05, 0.34, 2.28);
gift.rotation.y = 0.5;
deco.add(gift);
// GLB upgrade: wrapped-gift-box (CC0) — red box + gold bow = product colors.
loadModelGLB('gift.glb', 0.59, gift, () => {
  const f = makeGift(); f.scale.set(1.25, 1.25, 1.25); return f;
});

// --- gold jingle bells with red ribbon bow (upper front) ---
function makeBell() {
  const pts = [];
  for (let i = 0; i <= 10; i++) {
    const t = i / 10;
    pts.push(new THREE.Vector2(0.02 + 0.13 * Math.sin(t * 1.35), t * 0.24));
  }
  const geo = new THREE.LatheGeometry(pts, 20);
  const m = new THREE.Mesh(geo, MAT.gold());
  return m;
}
function makeBells() {
  const g = new THREE.Group();
  const bell1 = makeBell(); bell1.position.set(-0.09, 0, 0); bell1.rotation.z = 0.35;
  const bell2 = makeBell(); bell2.position.set(0.10, 0.02, 0.02); bell2.rotation.z = -0.3;
  g.add(bell1, bell2);
  sphere(0.035, MAT.gold(), -0.09, -0.02, 0, g);
  sphere(0.035, MAT.gold(), 0.10, 0.0, 0.02, g);
  // red ribbon bow
  const rb1 = mesh(new THREE.TorusGeometry(0.06, 0.02, 8, 16), MAT.red(0.5), -0.05, 0.26, 0, g);
  const rb2 = mesh(new THREE.TorusGeometry(0.06, 0.02, 8, 16), MAT.red(0.5), 0.05, 0.26, 0, g);
  rb1.rotation.set(Math.PI / 2.2, 0.4, 0); rb2.rotation.set(Math.PI / 2.2, -0.4, 0);
  sphere(0.028, MAT.darkRed(0.5), 0, 0.26, 0.01, g);
  return g;
}
const bells = new THREE.Group();
bells.position.set(0.77, 2.95, 2.37);
bells.rotation.y = -0.3;
// Hand-built pair kept: the CC0 bell-pair model's bells overlap and read as
// ONE bell at scene scale (vision-verified); the hand-built pair reads clearly.
const bellF = makeBells();
bellF.scale.set(1.25, 1.25, 1.25);
bells.add(bellF);
deco.add(bells);

// --- silver star ---
function starShape(outer, inner, points = 5) {
  const s = new THREE.Shape();
  for (let i = 0; i < points * 2; i++) {
    const r = i % 2 === 0 ? outer : inner;
    const a = (i / (points * 2)) * Math.PI * 2 - Math.PI / 2;
    const x = Math.cos(a) * r, y = Math.sin(a) * r;
    if (i === 0) s.moveTo(x, y); else s.lineTo(x, y);
  }
  s.closePath();
  return s;
}
const starGeo = new THREE.ExtrudeGeometry(starShape(0.24, 0.10), { depth: 0.05, bevelEnabled: false });
const star = mesh(starGeo, MAT.silver(), -1.85, 2.60, 1.85, deco);
star.rotation.set(0.2, 0.6, 0.15);
star.scale.set(1.3, 1.3, 1.3);

// --- candy cane ---
function makeCane() {
  const pts = [];
  for (let i = 0; i <= 8; i++) pts.push(new THREE.Vector3(0, i * 0.09, 0));       // straight part
  for (let i = 1; i <= 8; i++) {                                                   // hook
    const a = (i / 8) * Math.PI;
    pts.push(new THREE.Vector3(Math.sin(a) * 0.14 - 0.001, 0.72 + Math.cos(a) * 0.14 - 0.14 + 0.14, Math.sin(a) * 0.02));
  }
  const curve = new THREE.CatmullRomCurve3(pts);
  const g = new THREE.Group();
  mesh(new THREE.TubeGeometry(curve, 40, 0.045, 10),
    new THREE.MeshStandardMaterial({ map: caneTex, roughness: 0.35 }), 0, 0, 0, g);
  return g;
}
const cane = new THREE.Group();
cane.position.set(2.27, 1.68, 1.71);   // 0.07 deeper: base beds into foliage at every angle
cane.rotation.set(0.25, -0.4, -0.5);
// Hand-built cane kept: the chunky GLB silhouette reads as leaning/floating
// at normal distance (vision-verified); the thin hand-built cane passed at
// every distance in the gallery. Model stays available in candidates.
const caneF = makeCane();
caneF.scale.set(1.2, 1.2, 1.2);
cane.add(caneF);
deco.add(cane);

// --- second candy cane (product fidelity, day17) ---
// The listing photo shows TWO candy canes on the base — a white/red-striped
// cane at LEFT-CENTER and a hook-form cane at RIGHT near the bells (the
// full-base crop vision-reads both; three independent reads agree). The
// replica shipped with only the right cane (az ~37°); this adds the missing
// LEFT cane so the base matches the product. Seat: the mirrored azimuth is
// shifted FORWARD to az ~137.8° / y 1.68 (mid-height, mirroring the right
// cane's y 1.68) and bedded 0.06 into the displaced tier-2 surface (r_surf
// 2.762 → r_seat 2.702). The FULL cane extent (base→hook tip, scale 1.2,
// this rotation) is gap-checked against every solid deco and BOTH garland
// bands: min clearance 0.167 (to the red bauble). The true-mirror az 143° is
// BLOCKED by the red bauble (az 146.1°, r 0.17) over the cane's whole height,
// and the earlier az ~157° attempt READ AS FLOATING because it sat only ~10°
// inside the default camera's left silhouette (90°+acos(r/D) ≈ 166.7°) — the
// foliage behind it was edge-on against dark space. At az 137.8° the seat is
// 29.5° INSIDE that contour, so tier-2 foliage beds behind it at every angle
// (the §8 silhouette-seating rule). Rotation (0.25, 0.4, 0.6) is the yz-mirror
// family of the right cane's (0.25, -0.4, -0.5) with a firmer lean; it keeps
// the hook curve face-on to the front camera (|normal.z| ≈ 0.89) and the base
// planted. Hand-built like its pair — the GLB cane candidates failed the
// two-distance vision gate (see the README model-upgrades note).
const cane2 = new THREE.Group();
cane2.position.set(-2.00, 1.68, 1.81);
cane2.rotation.set(0.25, 0.4, 0.6);
const cane2F = makeCane();
cane2F.scale.set(1.2, 1.2, 1.2);
cane2.add(cane2F);
deco.add(cane2);

// --- scattered baubles ---
const baubles = [
  { c: 0xc2185b, p: [-0.88, 2.05, 2.62], r: 0.15 },   // magenta
  { c: 0x1976d2, p: [1.78, 2.30, 1.93], r: 0.16 },    // blue
  { c: 0xe64a19, p: [1.16, 2.95, 2.19], r: 0.13 },    // orange
  { c: 0xc62828, p: [-2.42, 1.75, 1.63], r: 0.17 },   // red
  { c: 0x00897b, p: [2.74, 1.45, 1.30], r: 0.15 },    // teal
  { c: 0xf6f2ea, p: [-1.67, 2.85, 1.91], r: 0.12 },   // white
  { c: 0xd4af37, p: [0.00, 2.45, 2.75], r: 0.13 },    // gold (front center)
  { c: 0xe91e63, p: [-1.32, 2.30, -2.31], r: 0.14 },  // pink (back left)
  { c: 0x2e7d32, p: [2.02, 1.90, -2.02], r: 0.15 },   // green (back right)
  { c: 0xd32f2f, p: [-0.59, 1.20, 2.91], r: 0.12 },   // red (front left, small)
];
const baubleMeshes = [];   // day15: glint anchors ride on these meshes
for (const b of baubles) {
  const m = sphere(b.r, new THREE.MeshStandardMaterial({ color: b.c, roughness: 0.15, metalness: 0.25 }),
    b.p[0], b.p[1], b.p[2], deco, 20);
  m.castShadow = !IS_MOBILE;
  baubleMeshes.push(m);
  cyl(0.03, 0.03, 0.05, MAT.gold(), b.p[0], b.p[1] + b.r + 0.02, b.p[2], deco, 8);
}

// --- product-fidelity ornaments verified against the listing photo's base
// inventory (3 vision reads agreed): magenta teardrop drop + cream tapered
// candle, front-left mid-tier. Seats are gap-checked against every solid deco
// (stripedBall az 1.98 / y 1.36-1.88, red bauble az 2.55 / y 1.58-1.92, gift
// bow top ~0.93, star y 2.29+, white bauble y 2.73+) and kept clear of BOTH
// garland bands — the lower swags (sag y 1.08-1.42, az 1.5-3.0) and the
// tier-2 swags (sag y 2.08-2.38; round-1 review caught the candle top at
// +0.087 from a tier-2 bead, so the candle sits at y 1.83-2.13: 0.344 to the
// drop cap and 0.173 to the nearest tier-2 bead — wider than the existing
// star's <=0.07 near-miss of that same swag, the scene's established
// precedent). Round-1 vision caught the first placement floating at the
// silhouette edge + clipping the striped ball; these seats bed on the tier-2
// cone (r ~2.59-2.91 at these heights) with the bottom-tier frond droop
// behind the drop. ---
{
  // teardrop: lathe profile — round bottom, pointed top. A stretched sphere
  // reads as an oval at globe distance; the lathe reads as a hanging drop.
  const dropH = 0.34, dropR = 0.13;
  const pts = [];
  for (let i = 0; i <= 18; i++) {
    const t = i / 18;
    const r = dropR * Math.sin(Math.PI * Math.pow(t, 0.7)) * Math.pow(1 - t, 0.6);
    pts.push(new THREE.Vector2(Math.max(r, 0.004), t * dropH));
  }
  const dropMat = new THREE.MeshStandardMaterial({ color: 0xc2185b, roughness: 0.15, metalness: 0.25 });
  const drop = mesh(new THREE.LatheGeometry(pts, 20), dropMat, -1.93, 1.50, 2.16, deco);
  drop.castShadow = !IS_MOBILE;
  cyl(0.024, 0.034, 0.06, MAT.gold(), -1.93, 1.50 + dropH + 0.015, 2.16, deco, 8);
  // cream tapered candle/pinecone — the photo's pale tapered shape; seated on
  // the tier-2 cone, cleared of the tier-2 garland sag above (review round 1)
  const candleMat = new THREE.MeshStandardMaterial({ color: 0xf3e5c0, roughness: 0.55, metalness: 0.05 });
  const candle = cyl(0.055, 0.105, 0.30, candleMat, -1.46, 1.98, 2.27, deco, 16);
  candle.castShadow = !IS_MOBILE;
}

// ---------------------------------------------------------------------------
// Interior scene — snow mound, snowman, children, firs, campfire
// ---------------------------------------------------------------------------
const interior = new THREE.Group();
scene.add(interior);

// snow floor mound (fits inside the dome at seat height)
{
  const geo = new THREE.SphereGeometry(2.32, 48, 24, 0, Math.PI * 2, 0, Math.PI / 2);
  const pos = geo.attributes.position;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), y = pos.getY(i), z = pos.getZ(i);
    const r = Math.hypot(x, z);
    const bump = 0.10 * Math.sin(x * 2.1 + 0.8) * Math.cos(z * 1.7 - 0.4) * (1 - r / 2.4);
    pos.setY(i, y * 0.14 + bump);
  }
  geo.computeVertexNormals();
  const mound = mesh(geo, new THREE.MeshStandardMaterial({ color: 0xf4f4f0, roughness: 0.9, map: snowTex }),
    0, 3.10, 0, interior, 48);
  mound.receiveShadow = !IS_MOBILE;
}

// --- snowman ---
function makeSnowman() {
  const g = new THREE.Group();
  const snowMat = MAT.white(0.82);
  // chubbier stacked balls with deeper overlaps (product-accurate silhouette)
  const bBall = sphere(0.66, snowMat, 0, 0.55, 0, g, 30); bBall.scale.y = 1.15;  // bottom
  const mBall = sphere(0.52, snowMat, 0, 1.52, 0, g, 28); mBall.scale.y = 1.22;  // middle
  sphere(0.40, snowMat, 0, 2.32, 0, g, 26);            // head (big, chibi)

  // top hat: black with red band + snow patch
  const hat = new THREE.Group();
  cyl(0.38, 0.38, 0.05, MAT.black(0.4), 0, 0, 0, hat, 28);           // brim
  cyl(0.26, 0.27, 0.36, MAT.black(0.4), 0, 0.20, 0, hat, 28);        // crown
  cyl(0.275, 0.275, 0.085, MAT.red(0.5), 0, 0.07, 0, hat, 28);       // red band
  const patch = sphere(0.15, MAT.white(0.9), 0.06, 0.38, -0.04, hat, 14);
  patch.scale.set(1.3, 0.45, 1.1);
  hat.position.set(0, 2.58, 0);
  hat.rotation.z = -0.09;
  g.add(hat);

  // face
  sphere(0.038, MAT.black(0.3), -0.13, 2.40, 0.35, g, 10);
  sphere(0.038, MAT.black(0.3), 0.13, 2.40, 0.35, g, 10);
  const nose = cone(0.052, 0.30, MAT.orange(), 0, 2.31, 0.57, g, 12);
  nose.rotation.x = Math.PI / 2;
  // smile: arc of small dark spheres
  for (let i = 0; i < 5; i++) {
    const a = -0.55 + (i / 4) * 1.1;
    sphere(0.021, MAT.black(0.4), Math.sin(a) * 0.19, 2.24 - Math.cos(a) * 0.05, 0.355, g, 8);
  }
  // blush cheeks
  const chL = sphere(0.06, MAT.pink(), -0.22, 2.28, 0.285, g, 10); chL.scale.z = 0.4;
  const chR = sphere(0.06, MAT.pink(), 0.22, 2.28, 0.285, g, 10); chR.scale.z = 0.4;

  // red scarf with gold trim + hanging tail + fringe
  const scarf = mesh(new THREE.TorusGeometry(0.34, 0.09, 12, 30), MAT.red(0.6), 0, 1.98, 0.02, g);
  scarf.rotation.x = Math.PI / 2 - 0.12;
  const trim = mesh(new THREE.TorusGeometry(0.345, 0.025, 8, 30), MAT.gold(), 0, 1.945, 0.02, g);
  trim.rotation.x = Math.PI / 2 - 0.12;
  const tail = mesh(new THREE.BoxGeometry(0.15, 0.48, 0.06), MAT.red(0.6), 0.18, 1.72, 0.31, g);
  tail.rotation.z = -0.18; tail.rotation.x = 0.15;
  const tailTrim = mesh(new THREE.BoxGeometry(0.155, 0.05, 0.065), MAT.gold(), 0.225, 1.50, 0.33, g);
  tailTrim.rotation.z = -0.18;
  for (let i = 0; i < 4; i++) {
    cyl(0.009, 0.009, 0.07, MAT.darkRed(0.6), 0.15 + i * 0.036, 1.45, 0.335, g, 6);
  }

  // two black buttons
  sphere(0.052, MAT.black(0.35), 0, 1.72, 0.50, g, 10);
  sphere(0.052, MAT.black(0.35), 0, 1.44, 0.48, g, 10);

  // stick arms with twig fingers + mitten hands, raised outward
  function arm(side) {
    const a = new THREE.Group();
    const stick = cyl(0.027, 0.036, 0.74, MAT.brown(), 0, 0.37, 0, a, 8);
    const t1 = cyl(0.013, 0.017, 0.17, MAT.brown(), 0.055, 0.62, 0, a, 6);
    t1.rotation.z = -0.7;
    const t2 = cyl(0.013, 0.017, 0.15, MAT.brown(), -0.045, 0.68, 0.02, a, 6);
    t2.rotation.z = 0.5;
    sphere(0.095, MAT.red(0.5), 0, 0.79, 0, a, 12);        // mitten hand
    a.position.set(side * 0.50, 1.66, 0.05);
    a.rotation.z = side * -0.95;   // raised outward
    a.rotation.x = -0.15;
    return a;
  }
  g.add(arm(-1), arm(1));
  return g;
}
const snowman = new THREE.Group();
snowman.position.set(0, CFG.floorY + 0.02, 0.30);
snowman.rotation.y = 0.06;
interior.add(snowman);
// GLB upgrade: classic-snowman (CC0) — three balls, black top hat + red band,
// red scarf, carrot nose, twig arms, coal buttons: full product match.
// Hand-built makeSnowman() stays as fallback; base sinks 0.21 into the mound.
loadModelGLB('snowman.glb', 3.2, snowman, makeSnowman, -0.21);

// --- child figures ---
function makeChild(opts) {
  // opts: {coat, hat, hatMat, hatTrim, scarf, pants, boots, hair, reachSide,
  //        hold, height, mitten} — hold:true builds the boy's product-photo
  //        pose (both arms bent, mittens cradling a dark sack); reachSide is
  //        ignored when hold is set.
  // Chibi proportions per the real product: big head (~1/4 of height),
  // stout body, arms spread wide.
  const g = new THREE.Group();
  const H = opts.height || 1.6;
  const S = H / 1.6;
  const coatMat = opts.coat;
  // stout coat body (wide cone)
  const coat = cone(0.44 * S, 0.95 * S, coatMat, 0, 0.62 * S, 0, g, 24);
  coat.scale.set(1, 1, 0.88);
  // coat hem trim
  const hem = mesh(new THREE.TorusGeometry(0.42 * S, 0.05 * S, 8, 26), opts.hatTrim || MAT.white(0.8), 0, 0.18 * S, 0, g);
  hem.rotation.x = Math.PI / 2;
  // big chibi head
  const headY = 1.34 * S;
  sphere(0.215 * S, MAT.skin(), 0, headY, 0, g, 22);
  // hair (back cap)
  const hair = sphere(0.225 * S, opts.hair, 0, headY + 0.03 * S, -0.05 * S, g, 18);
  hair.scale.set(1, 0.92, 0.9);
  // face
  sphere(0.028 * S, MAT.black(0.3), -0.09 * S, headY + 0.03 * S, 0.23 * S, g, 8);
  sphere(0.028 * S, MAT.black(0.3), 0.09 * S, headY + 0.03 * S, 0.23 * S, g, 8);
  const mouth = sphere(0.034 * S, MAT.darkRed(0.5), 0, headY - 0.09 * S, 0.235 * S, g, 8);
  mouth.scale.set(1.4, 0.6, 0.5);
  const chL = sphere(0.05 * S, MAT.pink(), -0.16 * S, headY - 0.03 * S, 0.19 * S, g, 8); chL.scale.z = 0.4;
  const chR = sphere(0.05 * S, MAT.pink(), 0.16 * S, headY - 0.03 * S, 0.19 * S, g, 8); chR.scale.z = 0.4;
  // hat
  if (opts.hat === 'santa') {
    const sh = new THREE.Group();
    const c = cone(0.27 * S, 0.46 * S, opts.hatMat, 0, 0.21 * S, 0, sh, 18);
    c.rotation.z = 0.35; c.position.x = -0.05 * S;
    sphere(0.08 * S, MAT.white(0.85), -0.22 * S, 0.36 * S, 0, sh, 10);
    const brim = mesh(new THREE.TorusGeometry(0.245 * S, 0.055 * S, 8, 24), MAT.white(0.85), 0, 0.02 * S, 0, sh);
    brim.rotation.x = Math.PI / 2;
    sh.position.y = headY + 0.16 * S;
    sh.rotation.z = -0.1;
    g.add(sh);
  } else {
    const sh = new THREE.Group();
    const cap = sphere(0.265 * S, opts.hatMat, 0, 0.05 * S, 0, sh, 18);
    cap.scale.set(1, 0.75, 1);
    const brim = mesh(new THREE.TorusGeometry(0.24 * S, 0.05 * S, 8, 24), opts.hatTrim, 0, 0, 0, sh);
    brim.rotation.x = Math.PI / 2;
    sphere(0.07 * S, MAT.white(0.85), 0, 0.24 * S, 0, sh, 10);
    sh.position.y = headY + 0.14 * S;
    g.add(sh);
  }
  // scarf
  if (opts.scarf) {
    const sc = mesh(new THREE.TorusGeometry(0.21 * S, 0.06 * S, 8, 22), opts.scarf, 0, headY - 0.24 * S, 0, g);
    sc.rotation.x = Math.PI / 2;
  }
  // arms: 'reach' pose (one arm raised toward the snowman — the girl) or
  // 'hold' pose (both arms bent, mittens meeting in front of the chest
  // cradling a small dark sack — the boy's product-photo pose)
  function arm(side, reach) {
    const a = new THREE.Group();
    const len = reach ? 0.50 * S : 0.38 * S;
    cyl(0.055 * S, 0.07 * S, len, coatMat, 0, -len / 2, 0, a, 10);
    sphere(0.08 * S, opts.mitten || MAT.skin(), 0, -len - 0.03 * S, 0, a, 10);
    a.position.set(side * 0.36 * S, 1.02 * S, 0.02);
    if (reach) {
      a.rotation.z = side * -1.35;   // raise toward center, spread wide
      a.rotation.x = -0.45;
    } else {
      a.rotation.z = side * -0.5;
    }
    return a;
  }
  // hold pose: two-segment arms aimed by quaternion so the elbow sits low
  // and the forearms angle up-inward-forward; the mitten centers land exactly
  // on the sack's flanks (gripping), verified numerically at build time.
  function holdArm(side) {
    // V: x/y scale with the figure's height factor S; z is an ABSOLUTE
    // forward offset (world units) — the reach-forward depth is tuned, not
    // scaled. Probe-verified: mitten centers land 0.177 from the sack center
    // (sack r 0.1706, mitten r 0.0887) = firm grip on its flanks.
    const V = (x, y, z) => new THREE.Vector3(x * S, y * S, z);
    const down = new THREE.Vector3(0, -1, 0);
    const shoulder = V(side * 0.36, 1.02, 0.02);
    const elbow = V(side * 0.30, 0.76, 0.12);
    const hand = V(side * 0.14, 0.92, 0.32);
    const a = new THREE.Group();
    const upLen = shoulder.distanceTo(elbow);
    cyl(0.058 * S, 0.066 * S, upLen, coatMat, 0, -upLen / 2, 0, a, 10);
    a.position.copy(shoulder);
    const qUp = new THREE.Quaternion().setFromUnitVectors(
      down, elbow.clone().sub(shoulder).normalize());
    a.quaternion.copy(qUp);
    const e = new THREE.Group();
    e.position.set(0, -upLen, 0);
    const foLen = elbow.distanceTo(hand) - 0.02 * S;
    cyl(0.05 * S, 0.058 * S, foLen, coatMat, 0, -foLen / 2, 0, e, 10);
    sphere(0.078 * S, opts.mitten || MAT.skin(), 0, -foLen - 0.02 * S, 0, e, 10);
    a.add(e);
    const qFore = new THREE.Quaternion().setFromUnitVectors(
      down, hand.clone().sub(elbow).normalize());
    e.quaternion.copy(qUp.clone().invert().multiply(qFore));
    return a;
  }
  if (opts.hold) {
    g.add(holdArm(-1), holdArm(1));
    // the held object: small dark rounded sack/snowball clump, cradled
    // between the mittens at chest level (product photo: matte black/charcoal)
    const sack = sphere(0.15 * S, new THREE.MeshStandardMaterial({
      color: 0x2a2724, roughness: 0.92,
    }), 0, 0.92 * S, 0.35 * S, g, 14);
    sack.scale.set(1, 0.9, 0.92);
  } else {
    g.add(arm(opts.reachSide, true));
    g.add(arm(-opts.reachSide, false));
  }
  // stubby legs + boots
  cyl(0.075 * S, 0.08 * S, 0.24 * S, opts.pants, -0.13 * S, 0.12 * S, 0, g, 10);
  cyl(0.075 * S, 0.08 * S, 0.24 * S, opts.pants, 0.13 * S, 0.12 * S, 0, g, 10);
  mesh(new THREE.BoxGeometry(0.14 * S, 0.10 * S, 0.20 * S), opts.boots, -0.13 * S, 0.03 * S, 0.03 * S, g);
  mesh(new THREE.BoxGeometry(0.14 * S, 0.10 * S, 0.20 * S), opts.boots, 0.13 * S, 0.03 * S, 0.03 * S, g);
  return g;
}

// girl — red coat/dress, red hat with white trim, white scarf, brown hair (left)
const girl = makeChild({
  coat: MAT.red(0.55), hatMat: MAT.red(0.55), hatTrim: MAT.white(0.8),
  scarf: MAT.white(0.7), pants: MAT.darkRed(0.6), boots: MAT.black(0.4),
  hair: MAT.brown(), reachSide: -1, height: 1.72, mitten: MAT.white(0.7),
});
girl.position.set(-1.30, CFG.floorY + 0.05, 0.72);
girl.rotation.y = 0.85;    // face the snowman
interior.add(girl);

// boy — blue jacket, red/white santa hat, gray pants, black boots, blue mittens
// (right). Product photo: he cradles a small dark sack with BOTH hands at chest
// level (arms bent, elbows low) — hold:true builds that pose + the sack.
const boy = makeChild({
  coat: MAT.blue(0.55), hatMat: MAT.red(0.55), hatTrim: MAT.white(0.8), hat: 'santa',
  scarf: MAT.darkRed(0.55), pants: MAT.gray(), boots: MAT.black(0.4),
  hair: MAT.brown(), hold: true, height: 1.82, mitten: MAT.blue(0.5),
});
boy.position.set(1.32, CFG.floorY + 0.05, 0.64);
boy.rotation.y = -0.8;     // face the snowman
interior.add(boy);

// --- snow-dusted firs (background) ---
function makeFir(h, r) {
  const g = new THREE.Group();
  const trunk = cyl(0.05 * h, 0.07 * h, 0.22 * h, MAT.brown(), 0, 0.11 * h, 0, g, 10);
  const layers = 3;
  for (let i = 0; i < layers; i++) {
    const t = i / layers;
    const lr = r * (1 - t * 0.55);
    const lh = h * 0.42 * (1 - t * 0.18);
    const geo = new THREE.ConeGeometry(lr, lh, 22, 3);
    // vertex-color gradient: green at bottom -> white (snow) at tip
    // Product fidelity (day22): the listing photo shows the interior firs
    // HEAVILY snow-dusted, and at night a dark-green cone reflects almost
    // nothing under the 0.1-0.2 ambient/key — the old tip-only dusting
    // (pow(tY,3)*0.55) read as black silhouettes at the default camera
    // (pixel probe: 1 green-ish px in the fir band). Pale snow albedo
    // reflects the EXISTING dim key/hemi/ledFill into readable brightness
    // with no new lights (campfire-spill constraint untouched) and far
    // below the bloom threshold. Broader + stronger dusting: white tier
    // tips, green showing through between them.
    const pos = geo.attributes.position;
    const colors = new Float32Array(pos.count * 3);
    const cGreen = new THREE.Color(0x2a5e2e), cSnow = new THREE.Color(0xeef2f4);
    for (let v = 0; v < pos.count; v++) {
      const y = pos.getY(v);
      const tY = THREE.MathUtils.clamp((y / lh) + 0.5, 0, 1);
      const c = cGreen.clone().lerp(cSnow, Math.pow(tY, 1.25) * 0.9);
      colors[v * 3] = c.r; colors[v * 3 + 1] = c.g; colors[v * 3 + 2] = c.b;
    }
    geo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
    const m = mesh(geo, new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 0.8 }),
      0, (0.18 + t * 0.62) * h + lh / 2, 0, g, 22);
    m.castShadow = !IS_MOBILE;
  }
  return g;
}
const firs = [
  { h: 3.85, r: 0.52, p: [0.05, CFG.floorY + 0.02, -1.15], ry: 0.4 },    // tallest, center-back
  { h: 3.45, r: 0.48, p: [-1.15, CFG.floorY + 0.02, -0.85], ry: 1.7 },   // left-back
  { h: 3.55, r: 0.50, p: [1.10, CFG.floorY + 0.02, -0.95], ry: 2.6 },    // right-back
  { h: 2.80, r: 0.44, p: [-1.70, CFG.floorY + 0.02, 0.30], ry: 0.9 },    // left flank
];
for (const f of firs) {
  const t = makeFir(f.h, f.r);
  t.position.set(f.p[0], f.p[1], f.p[2]);
  t.rotation.y = f.ry;
  interior.add(t);
}

// --- campfire at the snowman's feet (the LED source) ---
const fireGroup = new THREE.Group();
const logMat = new THREE.MeshStandardMaterial({
  color: 0x5d4030, roughness: 0.85, emissive: 0x000000, emissiveIntensity: 1.0,
});
{
  // crossed logs (they glow with embers when the light is on)
  for (let i = 0; i < 3; i++) {
    const log = cyl(0.035, 0.045, 0.34, logMat, 0, 0.045, 0, fireGroup, 8);
    log.rotation.z = Math.PI / 2 - 0.12;
    log.rotation.y = (i / 3) * Math.PI * 2;
    log.position.y = 0.04 + i * 0.012;
  }
  // stones ring
  for (let i = 0; i < 7; i++) {
    const a = (i / 7) * Math.PI * 2;
    const st = sphere(0.045, new THREE.MeshStandardMaterial({ color: 0x8d8d86, roughness: 0.95 }),
      Math.cos(a) * 0.22, 0.03, Math.sin(a) * 0.22, fireGroup, 8);
    st.scale.y = 0.7;
  }
}
// layered flames: outer / mid / core, each flickering on its own rhythm
// Dark albedo + strong amber emissive: the flames glow from within and stay
// immune to the nearby LED blast (bright albedo + 4 cd point light = white-hot
// blowout that erased the flame shape and merged it with the snowman —
// vision-gated twice before landing here).
const flameMat = new THREE.MeshStandardMaterial({
  color: 0x2a0d02, emissive: 0xff7a1a, emissiveIntensity: 0.25,
  roughness: 0.6, transparent: true, opacity: 0.96, depthWrite: false,
});
const flameMidMat = new THREE.MeshStandardMaterial({
  color: 0x331503, emissive: 0xff8c1a, emissiveIntensity: 0.3,
  roughness: 0.55, transparent: true, opacity: 0.97, depthWrite: false,
});
const flameCoreMat = new THREE.MeshStandardMaterial({
  color: 0x3a1a04, emissive: 0xff6a00, emissiveIntensity: 0.4,
  roughness: 0.5, transparent: true, opacity: 1.0, depthWrite: false,
});
const flame = cone(0.13, 0.62, flameMat, 0, 0.34, 0, fireGroup, 14);
const flameMid = cone(0.085, 0.40, flameMidMat, 0.008, 0.24, 0.008, fireGroup, 12);
const flameCore = cone(0.045, 0.20, flameCoreMat, -0.004, 0.14, -0.004, fireGroup, 10);
// bonfire tongues: smaller cones tilted around the core so the fire reads as
// a multi-tongue campfire instead of one blob
const tongueGroup = new THREE.Group();
for (let i = 0; i < 4; i++) {
  const a = (i / 4) * Math.PI * 2 + 0.45;
  const h = 0.30 + (i % 2) * 0.14;
  const t = cone(0.062, h, i % 2 ? flameMidMat : flameMat,
    Math.cos(a) * 0.085, h / 2 + 0.05, Math.sin(a) * 0.085, tongueGroup, 10);
  t.rotation.z = -Math.cos(a) * 0.30;
  t.rotation.x = Math.sin(a) * 0.30;
}
fireGroup.add(tongueGroup);
// glow sprite (blooms when lit)
const glowMat = new THREE.SpriteMaterial({
  map: glitterTex, color: 0xffb347, transparent: true, opacity: 0.0,
  blending: THREE.AdditiveBlending, depthWrite: false,
});
const fireGlow = new THREE.Sprite(glowMat);
fireGlow.scale.set(0.65, 0.65, 1);
fireGlow.position.y = 0.26;
fireGroup.add(fireGlow);
// warm light pool on the snow around the fire
const poolMat = new THREE.MeshBasicMaterial({
  map: glitterTex, color: 0xff9d3c, transparent: true, opacity: 0.0,
  blending: THREE.AdditiveBlending, depthWrite: false,
});
const firePool = new THREE.Mesh(new THREE.CircleGeometry(0.95, 28), poolMat);
firePool.rotation.x = -Math.PI / 2;
firePool.position.y = 0.055;
fireGroup.add(firePool);

// --- camera lens FX: flare at the fire's heart ----------------------------
// Glow + anamorphic streak are depth-tested additive sprites (the snowman
// occludes them for free); ghosts ride the camera->fire line at mirrored
// NDC offsets — true lens geometry. Everything fades with the LIGHT toggle
// and with occlusion (ray-vs-sphere test against the figures). ?flare=0 opts out.
const FLARE_OFF = param('flare', '1') === '0';
const _flameWorld = new THREE.Vector3(0.18, CFG.floorY + 0.42, 1.49);
let flareFade = 0;
const flareGhosts = [];
let flareGlow = null, flareStreak = null;
if (!FLARE_OFF) {
  const tex = (draw, s = 128) => {
    const cv = document.createElement('canvas');
    cv.width = cv.height = s;
    draw(cv.getContext('2d'), s);
    const t = new THREE.CanvasTexture(cv);
    t.colorSpace = THREE.SRGBColorSpace;
    return t;
  };
  const glowTex = tex((ctx, s) => {
    const g = ctx.createRadialGradient(s/2, s/2, 0, s/2, s/2, s/2);
    g.addColorStop(0, 'rgba(255,242,214,1)');
    g.addColorStop(0.22, 'rgba(255,186,96,0.6)');
    g.addColorStop(0.55, 'rgba(255,128,44,0.18)');
    g.addColorStop(1, 'rgba(255,110,30,0)');
    ctx.fillStyle = g; ctx.fillRect(0, 0, s, s);
  });
  const streakTex = tex((ctx, s) => {
    ctx.save();
    ctx.translate(s/2, s/2);
    ctx.scale(1, 0.085);
    const g = ctx.createRadialGradient(0, 0, 0, 0, 0, s/2);
    g.addColorStop(0, 'rgba(255,250,240,0.95)');
    g.addColorStop(0.18, 'rgba(205,228,255,0.5)');
    g.addColorStop(1, 'rgba(140,190,255,0)');
    ctx.fillStyle = g;
    ctx.beginPath(); ctx.arc(0, 0, s/2, 0, Math.PI * 2); ctx.fill();
    ctx.restore();
  });
  const ringTex = tex((ctx, s) => {
    // soft out-of-focus aperture disc with a gentle rim — real flare
    // ghosts are blurry blobs; a crisp ring reads as a UI selection ring
    const g = ctx.createRadialGradient(s/2, s/2, 0, s/2, s/2, s/2);
    g.addColorStop(0, 'rgba(170,205,255,0.42)');
    g.addColorStop(0.62, 'rgba(160,195,255,0.30)');
    g.addColorStop(0.78, 'rgba(195,218,255,0.48)');
    g.addColorStop(1, 'rgba(150,190,255,0)');
    ctx.fillStyle = g; ctx.fillRect(0, 0, s, s);
  });
  const hexTex = tex((ctx, s) => {
    ctx.beginPath();
    for (let i = 0; i < 6; i++) {
      const a = Math.PI / 6 + i * Math.PI / 3;
      const x = s/2 + Math.cos(a) * s * 0.33, y = s/2 + Math.sin(a) * s * 0.33;
      i === 0 ? ctx.moveTo(x, y) : ctx.lineTo(x, y);
    }
    ctx.closePath();
    ctx.strokeStyle = 'rgba(255,214,150,0.45)';
    ctx.lineWidth = s * 0.035;
    ctx.stroke();
  });
  const mk = (map, color, sx, sy) => {
    const s = new THREE.Sprite(new THREE.SpriteMaterial({
      map, color, transparent: true, opacity: 0,
      blending: THREE.AdditiveBlending, depthTest: true, depthWrite: false,
    }));
    s.scale.set(sx, sy, 1);
    s.position.copy(_flameWorld);
    s.renderOrder = 9;
    scene.add(s);
    return s;
  };
  flareGlow = mk(glowTex, 0xffab5e, 1.15, 1.15);
  flareStreak = mk(streakTex, 0xd6e4ff, 2.4, 0.42);
  // ghosts: mirrored across screen center, at fractions of the camera->fire ray
  for (const gd of [
    { f: 0.55, t: 0.30, map: ringTex, color: 0x9fc0ff, size: 0.42, op: 0.17 },
    { f: 1.15, t: 0.45, map: hexTex, color: 0xffd9a0, size: 0.32, op: 0.15 },
    { f: 1.75, t: 0.60, map: glowTex, color: 0xbfe0ff, size: 0.65, op: 0.11 },
  ]) {
    const s = mk(gd.map, gd.color, gd.size, gd.size);
    flareGhosts.push({ sprite: s, f: gd.f, t: gd.t, op: gd.op });
  }
}
// occlusion: ray camera->fire vs the figures (snowman + two children)
const _occ = [
  { c: new THREE.Vector3(0, 4.70, 0.30), r: 1.20 },
  { c: new THREE.Vector3(-1.30, 4.15, 0.72), r: 0.55 },
  { c: new THREE.Vector3(1.32, 4.20, 0.64), r: 0.55 },
];
const _rayV = new THREE.Vector3(), _ocV = new THREE.Vector3(),
      _ndcV = new THREE.Vector3(), _gvV = new THREE.Vector3();
function fireOccluded() {
  _rayV.subVectors(_flameWorld, camera.position);
  const dist = _rayV.length();
  _rayV.normalize();
  for (const o of _occ) {
    _ocV.subVectors(o.c, camera.position);
    const t = _ocV.dot(_rayV);
    if (t > 0 && t < dist && _ocV.lengthSq() - t * t < o.r * o.r) return true;
  }
  return false;
}
// rising embers (additive points; fade in with the light)
const EMBERS = 56;
const emberPos = new Float32Array(EMBERS * 3);
const emberData = [];
for (let i = 0; i < EMBERS; i++) {
  emberData.push({
    x: (Math.random() - 0.5) * 0.22, z: (Math.random() - 0.5) * 0.22,
    y: Math.random() * 0.9, vy: 0.35 + Math.random() * 0.55,
    phase: Math.random() * Math.PI * 2, sway: 0.1 + Math.random() * 0.2,
  });
}
const emberGeo = new THREE.BufferGeometry();
emberGeo.setAttribute('position', new THREE.BufferAttribute(emberPos, 3));
const emberMat = new THREE.PointsMaterial({
  map: glitterTex, color: 0xff7030, size: 0.13, transparent: true, opacity: 0.0,
  blending: THREE.AdditiveBlending, depthWrite: false, sizeAttenuation: true,
});
const embers = new THREE.Points(emberGeo, emberMat);
embers.frustumCulled = false;
fireGroup.add(embers);
fireGroup.position.set(0.18, CFG.floorY + 0.06, 1.49);   // breathing room from the snowman (user note)
interior.add(fireGroup);

// --- campfire smoke wisps (day10 — charm): soft warm-grey puffs that rise,
// sway, expand and dissolve above the flames. Positions are pure functions of
// `time` (no positional integration state), so nothing needs fast-forwarding
// in the ?ff loop and they read correctly after long background pauses; they
// never touch the locked flame values (emissive/lights/bloom untouched).
// Gated on the LIGHT toggle: no fire, no smoke — smokeLevel eases so the
// toggle never pops. Normal blending (not additive): smoke must NOT glow like
// fire.
const SMOKE_N = IS_MOBILE ? 5 : 9;
const smokeTex = canvasTexture(64, (g, s) => {
  const grad = g.createRadialGradient(s / 2, s / 2, 0, s / 2, s / 2, s / 2);
  grad.addColorStop(0, 'rgba(255,255,255,.85)');
  grad.addColorStop(0.45, 'rgba(255,255,255,.38)');
  grad.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = grad;
  g.fillRect(0, 0, s, s);
});
const smokeWisps = [];
for (let i = 0; i < SMOKE_N; i++) {
  const m = new THREE.SpriteMaterial({
    map: smokeTex, color: 0xc9b8a6, transparent: true, opacity: 0,
    depthWrite: false,
  });
  const s = new THREE.Sprite(m);
  s.renderOrder = 6;
  s.visible = false;
  fireGroup.add(s);
  smokeWisps.push({
    sprite: s,
    T: 4.2 + (i % 5) * 0.55,        // staggered life cycles — no synchronized pulsing
    phase: (i * 0.618) % 1,         // golden-ratio spread around the cycle
    swayA: 0.07 + (i % 3) * 0.03,
    swayF: 1.6 + (i % 4) * 0.5,
  });
}
let smokeLevel = 0;                 // eases 0..1 with the LIGHT toggle
// ?nosmoke=1 — A/B debug toggle (works on every platform, like ?bloom/?water):
// disables the wisps so the pixel-diff harness can isolate their contribution.
// Value-parsed (?nosmoke=0 stays ON), matching the ?flare convention.
const SMOKE_OFF = param('nosmoke', '0') === '1';
function updateSmoke(dt, time) {
  const target = (State.lightOn && !SMOKE_OFF) ? 1 : 0;
  smokeLevel += (target - smokeLevel) * Math.min(1, dt * 2.2);
  // snap the asymptote so the debug hook reports exact 0/1, not an epsilon
  if (smokeLevel < 0.001) smokeLevel = 0;
  else if (smokeLevel > 0.999) smokeLevel = 1;
  const vis = smokeLevel > 0.01;
  for (const w of smokeWisps) {
    const s = w.sprite;
    s.visible = vis;
    if (!vis) { s.material.opacity = 0; continue; }
    const u = ((time / w.T) + w.phase) % 1;   // 0..1 life progress
    const y = 0.70 + u * 1.45;                // local: flame tip → ~1.4 up
    const sway = Math.sin(time * w.swayF + w.phase * 9) * w.swayA * u;
    s.position.set(
      sway, y,
      Math.cos(time * w.swayF * 0.8 + w.phase * 7) * w.swayA * 0.7 * u);
    const sc = 0.20 + u * 0.60;               // puffs expand as they rise
    s.scale.set(sc, sc, 1);
    const fadeIn = Math.min(1, u / 0.18);
    const fadeOut = u < 0.55 ? 1 : Math.max(0, 1 - (u - 0.55) / 0.45);
    s.material.opacity = 0.40 * fadeIn * fadeOut * smokeLevel;
  }
}

// ---------------------------------------------------------------------------
// Firelight glints (day15 — charm): tiny warm catch-lights that flash on the
// metallic/glossy base decorations — the silver star, the bell pair, the
// glossy baubles, the candy-cane hooks, the teardrop cap — like the campfire's
// LED catching polished surfaces. Each glint is a CHILD of its host mesh,
// offset in the host's local space to a point provably outside the host
// surface (star arms at z>face, bell rims just outside the lathe, baubles at
// r+0.035 along an outward+up direction, cane above the hook apex) — no
// world-space math, no burial risk, and the glint rides any host transform.
// `comp` divides the sprite scale by the host scale so world size is uniform
// (only the star, scale 1.3, needs it). Twinkle is a pure f(time) sharp flash
// (sin^10, golden-ratio phase spread — deterministic, no Math.random, ff-safe
// like the smoke wisps; use the glintPeak hook for deterministic captures).
// day30 ADDS a music-box kick on top: opacity floor-lift (0.20) + scale swell
// (×1.22) both ride musicPulse, which is EXACTLY 0 at boot (music cannot be
// on without a gesture) — so ?ff captures and the rest state stay bit-identical
// to day29, and while the box actually sounds the catch-lights shimmer on every
// note (no-sound-no-dance for free; deliberately NOT reduced-motion gated,
// same call as the garland pulse / bell sway / swirl — a shimmer is not a
// vestibular trigger).
// Gated on the LIGHT toggle with the same eased-level pattern as smokeLevel
// so the toggle never pops. Sub-bloom by design: peak additive contribution
// 0.70 warm at rest (0.90 with the day30 music kick at full pulse) stays under
// the 1.15 HDR / 1.25 SDR thresholds — the garland owns the bloom, the
// glints just sparkle. Sprites cast no shadows (day14 throttle unaffected).
// While LIGHT is on AND settled, every glint stays sprite.visible=true
// (opacity 0 when dark) so the per-frame draw-call count is constant AT A
// FIXED CAMERA (sprites are frustum-culled, so an orbiting camera pops the
// far-side ones in/out — the draw-call tests pin ?cam for exactly this).
// `?noglint=1` opts out (A/B, every platform).
// ---------------------------------------------------------------------------
const GLINTS_OFF = param('noglint', '0') === '1';
const glintTex = canvasTexture(64, (g, s) => {
  const c = s / 2;
  const grad = g.createRadialGradient(c, c, 0, c, c, c * 0.45);
  grad.addColorStop(0, 'rgba(255,255,255,1)');
  grad.addColorStop(0.4, 'rgba(255,246,228,.75)');
  grad.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = grad;
  g.fillRect(0, 0, s, s);
  // 4-way cross spikes — the "catch-light" character up close
  g.strokeStyle = 'rgba(255,250,238,.9)';
  g.lineWidth = 2;
  g.beginPath();
  g.moveTo(c, 4); g.lineTo(c, s - 4);
  g.moveTo(4, c); g.lineTo(s - 4, c);
  g.stroke();
});
// [host, localX, localY, localZ, worldSize, scaleComp] — host null = world
// sprite at (x,y,z). FRONT-VIEW hosts come first so the lite path (first 8:
// star×2, bells×2, gold/magenta/blue/white baubles) keeps the default-camera
// sparkles; side/back baubles, canes and teardrop come last.
const GLINT_HOSTS = [
  // silver star (mesh scale 1.3): two upper-arm points, just in front of the
  // extrude face (z 0.05) — arm radius 0.19 sits between inner 0.10 / outer 0.24
  [star, 0.113, 0.155, 0.075, 0.17, 1 / 1.3],
  [star, -0.113, 0.155, 0.075, 0.17, 1 / 1.3],
  // bell pair rims (bells group, rotation.y -0.3): just outside each tilted
  // rim (rim center r 0.184 at y~0.28-0.31 in group space), lifted toward +z
  [bells, -0.16, 0.34, 0.19, 0.15, 1],
  [bells, 0.27, 0.36, 0.22, 0.15, 1],
  // glossy baubles: outward-from-axis + up, at r+0.035 (front set first)
  [baubleMeshes[6], 0.000, 0.090, 0.138, 0.13, 1],   // gold (front center)
  [baubleMeshes[0], -0.050, 0.100, 0.147, 0.13, 1],  // magenta
  [baubleMeshes[1], 0.111, 0.106, 0.120, 0.13, 1],   // blue
  [baubleMeshes[5], -0.086, 0.084, 0.098, 0.12, 1],  // white
  [baubleMeshes[7], -0.073, 0.095, -0.128, 0.13, 1], // pink (back left)
  [baubleMeshes[8], 0.110, 0.100, -0.110, 0.13, 1],  // green (back right)
  [baubleMeshes[4], 0.140, 0.100, 0.067, 0.13, 1],   // teal (right side)
  // red-front bauble stays late despite z 2.91: at y 1.20 it sits inside the
  // lower garland band (sag y 1.08-1.42) — kept out of the lite-8 so the
  // default view's sparkles stay on the upper decor (R2-N1).
  [baubleMeshes[9], -0.026, 0.084, 0.128, 0.12, 1],  // red (front left, small)
  // candy-cane hook (cane group): above/in front of the hook apex (~1.02 y)
  [cane, 0.084, 1.06, 0.10, 0.14, 1],
  // teardrop gold cap (block-scoped at build — world sprite): on the cap axis
  // (-1.93, ·, 2.16), just above the cap top y~1.885. GUARD: if the drop/cap
  // is ever reseated, update these coords or the glint silently floats
  // (review R1-G3 / R2-N2).
  [null, -1.93, 1.90, 2.16, 0.12, 1],
  // second candy-cane hook (cane2 — day17, the listing photo's LEFT cane):
  // identical LOCAL offset to its pair (same makeCane() geometry + 1.2 scale,
  // caneF seated at the group origin), so the sprite rides the hook apex under
  // cane2's own rotation. Appended LAST so every existing glint's index-derived
  // speed/phase/base stay undisturbed.
  [cane2, 0.084, 1.06, 0.10, 0.14, 1],
];
const GLINT_N = IS_MOBILE ? 8 : GLINT_HOSTS.length;
const glints = [];
for (let i = 0; i < GLINT_N; i++) {
  const [host, lx, ly, lz, size, comp] = GLINT_HOSTS[i];
  const m = new THREE.SpriteMaterial({
    map: glintTex, color: 0xfff0d0, transparent: true, opacity: 0,
    blending: THREE.AdditiveBlending, depthWrite: false,
  });
  const s = new THREE.Sprite(m);
  if (host) { host.add(s); s.position.set(lx, ly, lz); }
  else { s.position.set(lx, ly, lz); scene.add(s); }
  s.renderOrder = 6;
  s.visible = false;
  glints.push({
    sprite: s, size, comp,
    speed: 0.20 + (i % 5) * 0.065,      // 0.20-0.46 Hz — desynced flashes
    phase: (i * 0.6180339887) % 1,      // golden-ratio spread around the cycle
    base: 0.50 + (i % 3) * 0.10,        // 0.50-0.70 peak opacity (sub-bloom)
  });
}
let glintLevel = 0;                     // eases 0..1 with the LIGHT toggle
let glintPeak = false;                  // capture/QA hook: pin every flash on
let glintKickUsed = 0;                  // day30: the musicPulse the last updateGlints used (frame-consistent probe)
function updateGlints(dt, time) {
  const target = (State.lightOn && !GLINTS_OFF) ? 1 : 0;
  glintLevel += (target - glintLevel) * Math.min(1, dt * 2.2);
  // snap the asymptote so the debug hook reports exact 0/1, not an epsilon
  if (glintLevel < 0.001) glintLevel = 0;
  else if (glintLevel > 0.999) glintLevel = 1;
  const vis = glintLevel > 0.01;
  // day30: the music-box kick. musicPulse SETTLES to exactly 0 whenever the
  // box is silent — music off, ctx suspended/'interrupted' (the day28 gate),
  // or no note onsets (in the brief inter-song gap it carries the last note's
  // exp tail, exactly like the garland pulse / bell sway / swirl) — so the
  // two kick terms below vanish at rest and the glints are bit-identical to
  // day29 (no-sound-no-dance rides on musicPulse for free, same audio clock).
  // While the box ACTUALLY sounds, each note onset lifts a soft floor under
  // every catch-light (so the base decor shimmers between its own sharp
  // flashes) and swells the sprites ~22% — completing the music-box grammar;
  // the glints were the one decoration family that ignored the melody.
  const kick = musicPulse;
  glintKickUsed = kick;   // day30: frame-consistent probe for the kick gate
  for (const g of glints) {
    const s = g.sprite;
    s.visible = vis;
    if (!vis) { s.material.opacity = 0; continue; }
    // sharp single flash per cycle: sin^10 ≈ a glint, not a blinker
    const u = (time * g.speed + g.phase) % 1;
    const flash = glintPeak ? 1 : Math.pow(Math.sin(Math.PI * u), 10);
    // sub-bloom headroom: peak = base 0.70 + floor 0.20 = 0.90 opacity, under
    // the 1.15 HDR / 1.25 SDR thresholds (additive luminance ≈ 0.79 peak) —
    // the garland still owns the bloom; the Math.min is a future-value guard
    // that never fires at the current constants (transparent at rest).
    s.material.opacity = Math.min(1, g.base * flash * glintLevel + 0.20 * kick * glintLevel);
    const sc = g.size * g.comp * (0.72 + 0.5 * flash) * (1 + 0.22 * kick);
    s.scale.set(sc, sc, 1);
  }
}

// ---------------------------------------------------------------------------
// Dome frost sparkles (day24 — charm): tiny ice crystals caught ON the glass
// itself — the cool counterpoint to the warm firelight glints on the base
// decor. Placed as CHILDREN of domeGroup so they ride the shake wobble with
// the glass, on a deterministic golden-ratio height spread × golden-angle
// azimuth over the visible glass band (y 4.10-7.40: above the fire-glow kiss
// at y~3.7, below the crown) — no Math.random, ff-safe and capture-stable
// like the glints. Twinkle is a slow soft swell (sin^6 over a 0.30 floor —
// frost BREATHES, it does not blink; the glints' sharp sin^10 flashes stay
// the base-decor signature). LIGHT-gated with the same eased-level pattern
// as the glints: the frost catches the campfire's LED through the glass, so
// LIGHT off = frost gone. Sub-bloom by design: peak additive contribution
// ~0.70 cool (base 0.52-0.70 × full swell) stays well under the 1.25
// threshold — the garland owns the bloom, the frost just shimmers.
// Sprites cast no shadows (day14 throttle unaffected). While LIGHT is on AND
// settled, every frost sprite stays visible=true so the per-frame draw-call
// count is constant AT A FIXED CAMERA (the same invariant the glints keep for
// test_snow_out's frozen delta-1 proof). `?nofrost=1` opts out (A/B, every
// platform — never gated behind IS_MOBILE).
// ---------------------------------------------------------------------------
const FROST_OFF = param('nofrost', '0') === '1';
const frostTex = canvasTexture(64, (g, s) => {
  const c = s / 2;
  const grad = g.createRadialGradient(c, c, 0, c, c, c * 0.40);
  grad.addColorStop(0, 'rgba(255,255,255,1)');
  grad.addColorStop(0.45, 'rgba(214,234,255,.72)');
  grad.addColorStop(1, 'rgba(255,255,255,0)');
  g.fillStyle = grad;
  g.fillRect(0, 0, s, s);
  // 6-way ice spikes (3 strokes at 60°) — the frost-crystal character; the
  // glints' warm 4-way cross must stay distinguishable from these
  g.strokeStyle = 'rgba(224,240,255,.85)';
  g.lineWidth = 1.6;
  for (let k = 0; k < 3; k++) {
    const a = k * Math.PI / 3;
    g.beginPath();
    g.moveTo(c - Math.cos(a) * (c - 3), c - Math.sin(a) * (c - 3));
    g.lineTo(c + Math.cos(a) * (c - 3), c + Math.sin(a) * (c - 3));
    g.stroke();
  }
});
const FROST_Y0 = 4.10, FROST_Y1 = 7.40;  // visible glass band (see header)
const FROST_N = IS_MOBILE ? 12 : 26;
const frost = [];
for (let i = 0; i < FROST_N; i++) {
  // deterministic placement: golden-ratio height spread × golden-angle
  // azimuth — even coverage, no ring banding, no Math.random (ff-safe)
  const gy = (i * 0.6180339887) % 1;
  const y = FROST_Y0 + (FROST_Y1 - FROST_Y0) * gy;
  const az = i * 2.399963229728653;      // golden angle (rad)
  const dy = y - CFG.domeCY;
  const rr = Math.sqrt(Math.max(0.01, CFG.domeR * CFG.domeR - dy * dy)) + 0.02;
  const m = new THREE.SpriteMaterial({
    map: frostTex, color: 0xd8ecff, transparent: true, opacity: 0,
    blending: THREE.AdditiveBlending, depthWrite: false,
  });
  const s = new THREE.Sprite(m);
  s.position.set(Math.cos(az) * rr, y, Math.sin(az) * rr);
  s.renderOrder = 11;                    // over the dome glass (10)
  s.visible = false;
  domeGroup.add(s);                      // rides the shake wobble with the glass
  frost.push({
    sprite: s,
    // day24 visual gate, three rounds: pass 1 (size 0.11-0.177, base 0.34-0.48)
    // was INVISIBLE at the default camera (~57 px/unit → 6-10 px sprites at a
    // 0.10-0.14 opacity floor = sub-pixel contrast). Pass 2 (size 0.19-0.30)
    // read at the overview but the pinned-peak extreme close-up came back
    // "oversized/gaudy". Shipped middle: size ×~1.45 (0.16-0.25) + base ×1.5
    // (0.52-0.70) — the OPACITY is what carries overview readability (the
    // pass-1 failure was the 0.10-0.14 floor, not just the size), and the
    // softer scale pulse (0.88+0.22·sw, peak 1.10×) keeps the worst case from
    // ballooning. RESIDUAL (documented per the skill's arbitration rule, not
    // chased): the PINNED-PEAK extreme close-up (~2.8 u from the glass, any
    // sprite ≈34 px there) still reads "star sticker" — but that state is
    // artificial (all 26 at max simultaneously; phases are decorrelated, so
    // naturally only a few are near peak at any instant) and the CANONICAL
    // default view passes cleanly ("~a dozen noticeable points, reads as
    // frost, dome transparent"). Shrinking further re-breaks pass 1. The
    // gallery frost shot therefore uses a mid-distance natural framing.
    // Peak additive ≈ 0.70 cool — the SAME sub-bloom budget the glints
    // document (threshold 1.25); the 0.30 floor keeps frost breathing, never
    // blinking; sparse golden-angle spread → no additive stack blowout.
    size: 0.16 + (i % 4) * 0.030,        // 0.16-0.25 world units
    speed: 0.055 + (i % 5) * 0.026,      // 0.055-0.16 Hz — slower than the
                                         // glints' 0.20-0.46 (frost breathes)
    phase: (i * 0.7548776662) % 1,       // plastic-number spread, decorrelated
                                         // from the glint phases and the heights
    base: 0.52 + (i % 3) * 0.09,         // 0.52-0.70 peak opacity (sub-bloom)
  });
}
let frostLevel = 0;                      // eases 0..1 with the LIGHT toggle
let frostPeak = false;                   // capture/QA hook: pin every swell on
function updateFrost(dt, time) {
  const target = (State.lightOn && !FROST_OFF) ? 1 : 0;
  frostLevel += (target - frostLevel) * Math.min(1, dt * 2.2);
  // snap the asymptote so the debug hook reports exact 0/1, not an epsilon
  if (frostLevel < 0.001) frostLevel = 0;
  else if (frostLevel > 0.999) frostLevel = 1;
  const vis = frostLevel > 0.01;
  for (const f of frost) {
    const s = f.sprite;
    s.visible = vis;
    if (!vis) { s.material.opacity = 0; continue; }
    // soft swell from a 0.30 floor: frost breathes, it does not blink
    const u = (time * f.speed + f.phase) % 1;
    const sw = frostPeak ? 1 : Math.pow(Math.sin(Math.PI * u), 6);
    s.material.opacity = f.base * (0.30 + 0.70 * sw) * frostLevel;
    const sc = f.size * (0.88 + 0.22 * sw);
    s.scale.set(sc, sc, 1);
  }
}

// ---------------------------------------------------------------------------
// Magical accents — aurora shimmer, firefly wisps, tap sparkle bursts
// ---------------------------------------------------------------------------
const magicGroup = new THREE.Group();
scene.add(magicGroup);

// aurora bands drifting high inside the dome (subtle; stronger at night)
const auroras = [];
{
  const auroraCols = [0x4dd0b0, 0x9575cd, 0xffd54f, 0x4fc3f7];
  for (let i = 0; i < 4; i++) {
    const m = new THREE.SpriteMaterial({
      map: glitterTex, color: auroraCols[i], transparent: true, opacity: 0,
      blending: THREE.AdditiveBlending, depthWrite: false,
    });
    const s = new THREE.Sprite(m);
    s.scale.set(2.4 + i * 0.5, 0.85, 1);
    s.renderOrder = 6;
    magicGroup.add(s);
    auroras.push({ sprite: s, phase: i * 1.7, y: 6.25 + i * 0.3, r: 0.8 + i * 0.28, a: i * 1.6 });
  }
}

// firefly wisps drifting lazily inside the dome
const wisps = [];
{
  const wispMat = new THREE.SpriteMaterial({
    map: glitterTex, color: 0xffe9a8, transparent: true, opacity: 0.5,
    blending: THREE.AdditiveBlending, depthWrite: false,
  });
  for (let i = 0; i < 8; i++) {
    const s = new THREE.Sprite(wispMat.clone());
    const base = 0.07 + Math.random() * 0.06;
    s.scale.set(base, base, 1);
    s.renderOrder = 6;
    magicGroup.add(s);
    wisps.push({
      sprite: s, base,
      r: 0.8 + Math.random() * 1.6,
      a: Math.random() * Math.PI * 2,
      y: 3.9 + Math.random() * 2.6,
      spin: (Math.random() - 0.5) * 0.25,
      bob: 0.15 + Math.random() * 0.25,
      tw: 0.8 + Math.random() * 1.6,
      phase: Math.random() * Math.PI * 2,
    });
  }
}

// golden sparkle bursts fired from the campfire on every shake/tap
const SPARKS = 100;
const sparkPos = new Float32Array(SPARKS * 3);
const sparkData = [];
for (let i = 0; i < SPARKS; i++) {
  sparkData.push({ life: 0, age: 9, x: 0, y: -10, z: 0, vx: 0, vy: 0, vz: 0 });
}
const sparkGeo = new THREE.BufferGeometry();
sparkGeo.setAttribute('position', new THREE.BufferAttribute(sparkPos, 3));
const sparkMat = new THREE.PointsMaterial({
  map: glitterTex, color: 0xffd76a, size: 0.2, transparent: true, opacity: 0,
  blending: THREE.AdditiveBlending, depthWrite: false, sizeAttenuation: true,
});
const sparks = new THREE.Points(sparkGeo, sparkMat);
sparks.frustumCulled = false;
magicGroup.add(sparks);
let sparkTimer = 0;

function burstSparks() {
  sparkTimer = 2.2;
  for (let i = 0; i < SPARKS; i++) {
    const d = sparkData[i];
    d.life = 0.8 + Math.random() * 0.8;
    d.age = 0;
    d.x = (Math.random() - 0.5) * 0.5 + 0.18;
    d.z = (Math.random() - 0.5) * 0.5 + 1.49;   // sparks spawn at the fire
    d.y = CFG.floorY + 0.15 + Math.random() * 0.3;
    d.vx = (Math.random() - 0.5) * 0.7;
    d.vz = (Math.random() - 0.5) * 0.7;
    d.vy = 1.2 + Math.random() * 1.6;
  }
}

function updateMagic(dt, time) {
  for (const au of auroras) {
    au.a += dt * 0.05;
    au.sprite.position.set(
      Math.cos(au.a) * au.r,
      au.y + Math.sin(time * 0.3 + au.phase) * 0.15,
      Math.sin(au.a) * au.r);
    au.sprite.material.opacity =
      (State.night ? 0.16 : 0.07) * (0.6 + 0.4 * Math.sin(time * 0.5 + au.phase));
  }
  for (const w of wisps) {
    w.a += w.spin * dt;
    w.sprite.position.set(
      Math.cos(w.a) * w.r,
      w.y + Math.sin(time * w.bob + w.phase) * 0.25,
      Math.sin(w.a) * w.r);
    w.sprite.material.opacity =
      w.base * 6 * (0.4 + 0.6 * (0.5 + 0.5 * Math.sin(time * w.tw + w.phase)));
  }
  if (sparkTimer > 0) {
    sparkTimer -= dt;
    sparkMat.opacity = Math.min(1, Math.max(0, sparkTimer));
    for (let i = 0; i < SPARKS; i++) {
      const d = sparkData[i];
      d.age += dt;
      if (d.age < d.life) {
        d.x += d.vx * dt; d.z += d.vz * dt; d.y += d.vy * dt;
        d.vy -= 0.5 * dt;
      }
      sparkPos[i * 3] = d.x; sparkPos[i * 3 + 1] = d.y; sparkPos[i * 3 + 2] = d.z;
    }
    sparkGeo.attributes.position.needsUpdate = true;
  } else if (sparkMat.opacity > 0) {
    sparkMat.opacity = 0;
  }
}

// ---------------------------------------------------------------------------
// Night-sky aurora curtains (day3 — magic/charm)
// A huge inward-facing cylinder around the whole scene carries slow-drifting
// aurora bands. Additive + depthWrite off, so the opaque globe/base occlude
// it correctly through the depth test, and it fades out in day mode.
// ---------------------------------------------------------------------------
const auroraSkyUniforms = {
  uTime: { value: 0 },
  uNight: { value: ENV.night ? 1.0 : 0.0 },
};
const auroraSkyMat = new THREE.ShaderMaterial({
  uniforms: auroraSkyUniforms,
  transparent: true,
  depthWrite: false,
  blending: THREE.AdditiveBlending,
  side: THREE.BackSide,
  vertexShader: /* glsl */`
    varying vec2 vUv;
    void main() {
      vUv = uv;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }`,
  fragmentShader: /* glsl */`
    uniform float uTime;
    uniform float uNight;
    varying vec2 vUv;
    // soft vertical ray: product of sines — always >= 0, NaN-safe
    float ray(float x, float t, float seed) {
      float a = 0.5 + 0.5 * sin(x * 6.0 + t * 0.35 + seed);
      float b = 0.5 + 0.5 * sin(x * 11.0 - t * 0.22 + seed * 1.7);
      float c = 0.5 + 0.5 * sin(x * 23.0 + t * 0.50 + seed * 3.1);
      return a * b * (0.55 + 0.45 * c);
    }
    void main() {
      float u = vUv.x * 6.28318;   // around the cylinder
      float h = vUv.y;             // 0 bottom .. 1 top
      // three curtain layers drifting at different speeds
      float curtains =
          ray(u,        uTime * 0.55, 0.0) * 0.55
        + ray(u + 2.1,  uTime * 0.40, 4.2) * 0.30
        + ray(u + 4.7,  uTime * 0.70, 8.9) * 0.22;
      // vertical envelope: fade out at the horizon and the zenith
      float env = smoothstep(0.02, 0.30, h) * (1.0 - smoothstep(0.72, 0.98, h));
      // green low -> violet high (classic aurora palette) — authored as
      // display values, converted to linear HERE: this shader feeds the HDR
      // composer pipeline (OutputPass applies ACES+sRGB at the end). Raw
      // display constants would be gamma-amplified into bright banded
      // curtains — the "concentric banding" the User rejected.
      vec3 col = mix(vec3(0.06, 0.32, 0.18), vec3(0.22, 0.12, 0.40),
                     smoothstep(0.15, 0.85, h));
      col = mix(col / 12.92, pow((col + 0.055) / 1.055, vec3(2.4)), step(0.04045, col));
      float a = curtains * env * uNight * 0.5;
      // non-premultiplied output: AdditiveBlending is blendFunc(SRC_ALPHA,
      // ONE), so alpha must be applied exactly once — vec4(col, a), not
      // vec4(col*a, a) which would square the alpha (review round 1)
      gl_FragColor = vec4(col, a);
    }`,
});
const auroraSky = new THREE.Mesh(
  new THREE.CylinderGeometry(26, 26, 34, 96, 1, true), auroraSkyMat);
auroraSky.position.y = 12.0;   // spans y = -5 .. 29 — the camera always stays inside
auroraSky.renderOrder = 1;     // before glitter(5)/sprites(6)/liquid(9)/dome(10); additive + depthWrite:false keeps it order-safe
scene.add(auroraSky);
let auroraNightTarget = ENV.night ? 1.0 : 0.0;   // eased toward in animate()

// ---------------------------------------------------------------------------
// Swirling glitter + snowflakes inside the dome
// ---------------------------------------------------------------------------
const DOME_INNER_R = CFG.domeR - 0.12;
const FLOOR_R_AT = (y) => {
  // horizontal radius of the dome interior at height y
  const dy = y - CFG.domeCY;
  const v = DOME_INNER_R * DOME_INNER_R - dy * dy;
  return v > 0 ? Math.sqrt(v) : 0;
};

const glitter = {
  count: CFG.glitterCount,
  pos: null, vel: null, angle: null, radius: null, phase: null, size: null,
  swirl: 1.0, shakeEnergy: 0,
};
{
  const n = glitter.count;
  glitter.pos = new Float32Array(n * 3);
  glitter.angle = new Float32Array(n);
  glitter.radius = new Float32Array(n);
  glitter.phase = new Float32Array(n);
  glitter.size = new Float32Array(n);
  glitter.vel = new Float32Array(n);
  for (let i = 0; i < n; i++) resetGlitter(i, true);
}
function resetGlitter(i, initial) {
  const maxY = CFG.domeCY + DOME_INNER_R * 0.92;
  const minY = CFG.floorY + 0.05;
  const y = initial
    ? minY + Math.random() * (maxY - minY)
    : maxY - Math.random() * 0.4;
  const rMax = FLOOR_R_AT(y) * 0.92;
  const r = Math.sqrt(Math.random()) * Math.max(0.05, rMax);
  const a = Math.random() * Math.PI * 2;
  glitter.pos[i * 3] = Math.cos(a) * r;
  glitter.pos[i * 3 + 1] = y;
  glitter.pos[i * 3 + 2] = Math.sin(a) * r;
  glitter.angle[i] = a;
  glitter.radius[i] = r;
  glitter.phase[i] = Math.random();
  glitter.size[i] = 0.35 + Math.random() * 0.85;
  glitter.vel[i] = 0.10 + Math.random() * 0.22;   // settle speed
}

const glitterGeo = new THREE.BufferGeometry();
glitterGeo.setAttribute('position', new THREE.BufferAttribute(glitter.pos, 3));
glitterGeo.setAttribute('aSize', new THREE.BufferAttribute(glitter.size, 1));
glitterGeo.setAttribute('aPhase', new THREE.BufferAttribute(glitter.phase, 1));
// day26: base glitter brightness — the music kick is ADDED on top of this
// (single source of truth so the rest state is exactly the base value)
const GLITTER_BRIGHT_BASE = 0.85;
const glitterMat = new THREE.ShaderMaterial({
  uniforms: {
    uMap: { value: glitterTex },
    uTime: { value: 0 },
    uPixelRatio: { value: renderer.getPixelRatio() },
    uBright: { value: GLITTER_BRIGHT_BASE },
    uWarm: { value: 0.0 },
    // day26: music-box kick — 0 at rest, rises with musicSwirl × musicPulse.
    // Drives a brightness shimmer (uBright side, JS-written) and a small
    // point-size swell here. Peak brightness 0.85 + 0.22 = 1.07 (supremum —
    // both factors are asymptotic, so never exactly attained) stays under the
    // bloom threshold in BOTH modes: 1.25 SDR and 1.15 HDR (OutputPass
    // tonemaps AFTER bloom, so the threshold sees these pre-tonemap linear
    // values; the HDR exposure x1.30 cannot push them over). The garland keeps
    // the glow, the swirl only shimmers (sub-bloom by design, same rule as the
    // glints/frost).
    uKick: { value: 0.0 },
  },
  transparent: true,
  depthWrite: false,
  blending: THREE.NormalBlending,
  vertexShader: /* glsl */`
    attribute float aSize;
    attribute float aPhase;
    uniform float uTime;
    uniform float uPixelRatio;
    uniform float uKick;
    varying float vTw;
    void main() {
      vec4 mv = modelViewMatrix * vec4(position, 1.0);
      float tw = 0.6 + 0.4 * sin(uTime * (1.2 + aPhase * 2.4) + aPhase * 43.0);
      vTw = tw;
      gl_PointSize = aSize * uPixelRatio * (38.0 / -mv.z) * (0.7 + 0.45 * tw)
                   * (1.0 + uKick * 0.18);
      gl_Position = projectionMatrix * mv;
    }`,
  fragmentShader: /* glsl */`
    uniform sampler2D uMap;
    uniform float uBright;
    uniform float uWarm;
    varying float vTw;
    void main() {
      vec4 tex = texture2D(uMap, gl_PointCoord);
      vec3 tint = mix(vec3(1.0, 0.99, 0.96), vec3(1.0, 0.90, 0.76), uWarm);
      gl_FragColor = vec4(tint * tex.rgb * uBright, tex.a * vTw * 0.9);
    }`,
});
const glitterPoints = new THREE.Points(glitterGeo, glitterMat);
glitterPoints.frustumCulled = false;
glitterPoints.renderOrder = 5;
scene.add(glitterPoints);

// bigger snowflake sprites drifting slower
const flakes = [];
{
  const flakeMatBase = new THREE.SpriteMaterial({
    map: flakeTex, transparent: true, opacity: 0.8, depthWrite: false, color: 0xffffff,
  });
  for (let i = 0; i < CFG.flakeCount; i++) {
    const s = new THREE.Sprite(flakeMatBase.clone());
    const sc = 0.075 + Math.random() * 0.10;
    s.scale.set(sc, sc, 1);
    s.renderOrder = 6;
    s.userData = {
      angle: Math.random() * Math.PI * 2,
      radius: Math.random() * 2.2,
      y: CFG.floorY + 0.3 + Math.random() * 3.6,
      fall: 0.05 + Math.random() * 0.10,
      spin: (Math.random() - 0.5) * 0.8,
      phase: Math.random() * Math.PI * 2,
    };
    scene.add(s);
    flakes.push(s);
  }
}

function updateGlitter(dt, time) {
  glitter.shakeEnergy *= Math.exp(-dt * 1.1);
  const shake = glitter.shakeEnergy;
  // day26: the music box lifts the orbit ~35% while it actually sounds
  // (musicSwirl eases 0..1 in updateMusicSwirl, called each frame before this)
  const swirlBoost = 1 + shake * 3.2 + musicSwirl * 0.35;
  const lift = shake * 1.6;
  const n = glitter.count;
  const pos = glitter.pos;
  for (let i = 0; i < n; i++) {
    // differential rotation: inner particles orbit faster (real water-globe swirl)
    const rNorm = glitter.radius[i] / DOME_INNER_R;
    const omega = (0.22 + 0.5 * (1 - rNorm)) * swirlBoost;
    glitter.angle[i] += omega * dt;
    // gentle fall + turbulence + shake lift
    let y = pos[i * 3 + 1] + (-glitter.vel[i] * (1 - shake * 0.7) + lift * glitter.phase[i]) * dt;
    y += Math.sin(time * (0.7 + glitter.phase[i]) + glitter.phase[i] * 20) * 0.05 * dt;
    // respawn at top when settled or shaken out
    const maxY = CFG.domeCY + DOME_INNER_R * 0.92;
    if (y < CFG.floorY + 0.04 || y > maxY || shake > 0.55 && glitter.phase[i] < shake * 0.3) {
      resetGlitter(i, false);
      continue;
    }
    // keep inside the sphere
    const rMax = FLOOR_R_AT(y) * 0.92;
    let r = glitter.radius[i];
    if (r > rMax) { r = rMax; glitter.radius[i] = r; }
    const a = glitter.angle[i];
    pos[i * 3] = Math.cos(a) * r;
    pos[i * 3 + 1] = y;
    pos[i * 3 + 2] = Math.sin(a) * r;
  }
  glitterGeo.attributes.position.needsUpdate = true;

  // snowflake sprites
  for (const s of flakes) {
    const u = s.userData;
    u.angle += (0.10 + shake * 1.4) * dt * (1.4 - u.radius / 3);
    u.y -= u.fall * dt * (1 - shake * 0.8);
    u.y += Math.sin(time * 0.8 + u.phase) * 0.03 * dt;
    if (u.y < CFG.floorY + 0.1) {
      u.y = CFG.domeCY + DOME_INNER_R * 0.8 - Math.random() * 0.5;
      u.radius = Math.random() * 2.2;
    }
    const rMax = FLOOR_R_AT(u.y) * 0.9;
    const r = Math.min(u.radius, rMax);
    s.position.set(Math.cos(u.angle) * r, u.y, Math.sin(u.angle) * r);
    s.material.rotation += u.spin * dt;
    s.material.opacity = 0.55 + 0.35 * Math.sin(time * 1.3 + u.phase);
  }
}

// --- music-reactive garland pulse (day5 — magic/charm) ---------------------
// While the music box actually sounds, the fairy lights swell gently on each
// note onset and decay between notes — the tree dances with the melody.
// Purely additive on the tuned twinkle values: palette, bloom threshold and
// the sub-bloom cluster caps are untouched (clusters are EXCLUDED from the
// pulse — additive sprites stack, and their 0.75 opacity cap is a hard
// constraint). Gated on ctx.state === 'running': a suspended (blocked)
// context freezes the audio clock while performance.now() runs on, so the
// pulse must stay at 0 there — an honest "no sound, no dance".
let musicPulse = 0;
function musicPulseLevel(dt) {
  let target = 0;
  if (State.musicOn && Music.playing && Music.ctx &&
      Music.ctx.state === 'running' && Music.noteOnsets.length) {
    // Audio-clock position (see Music.audioStart): same clock as the onsets,
    // so suspend/resume and blocked starts can never desync light from sound.
    const pos = Music.ctx.currentTime - Music.audioStart;
    const ons = Music.noteOnsets;               // ascending, sorted by construction
    let lo = 0, hi = ons.length - 1, ans = -1;  // binary search: last onset <= pos
    while (lo <= hi) {
      const mid = (lo + hi) >> 1;
      if (ons[mid] <= pos) { ans = mid; lo = mid + 1; } else hi = mid - 1;
    }
    if (ans >= 0) target = Math.exp(-(pos - ons[ans]) * 3.2);  // ~5% after 1s
  }
  musicPulse += (target - musicPulse) * Math.min(1, dt * 10);
  if (musicPulse < 0.001) musicPulse = 0;
  return musicPulse;
}

// --- music-reactive swirl (day26 — charm) ----------------------------------
// The product's signature motion now listens to the music box: while the box
// ACTUALLY sounds, the interior glitter orbits ~35% faster and shimmers on
// every note onset — the same "no sound, no dance" audio-clock gate as the
// day5 garland pulse and the day19 bell sway (a suspended/blocked context
// freezes the audio clock, so `singing` is false there and the swirl stays
// at rest — honest by construction). Asymmetric ease (~0.6 s rise / ~0.25 s
// settle) so the swirl never trails a dead song into silence. Not registered
// in the ?ff loop on purpose: music cannot be on at boot (no autoplay), so
// ff captures always show the swirl at its exact baseline — bit-reproducible.
// NOT gated on prefers-reduced-motion, same deliberate choice as the bell
// sway: a gentle orbit-speed change is not a vestibular trigger (those are
// the zoom-blur pulse and dome wobble), and the swirl IS the product.
let musicSwirl = 0;
function updateMusicSwirl(dt) {
  const singing = State.musicOn && Music.playing && Music.ctx &&
      Music.ctx.state === 'running' && Music.noteOnsets.length;
  const target = singing ? 1 : 0;
  const rate = target > musicSwirl ? 1.6 : 4.0;
  musicSwirl += (target - musicSwirl) * Math.min(1, dt * rate);
  if (musicSwirl < 0.001) musicSwirl = 0;
  return musicSwirl;
}

// --- jingle-bell sway (day19 — charm) -------------------------------------
// While the music box ACTUALLY sounds, the gold bell pair on the base front
// sways gently like seated bells mid-jingle: a slow body sway plus a faster
// desynced ring shimmer and a slight nod, all scaled by the eased bellSway
// level and kicked by the note pulse (musicPulse — set earlier this frame by
// updateFireFx, same audio clock, so suspend/blocked states can never leave
// the bells dancing in silence — the honest "no sound, no dance" grammar of
// the day5 garland pulse). TRANSFORM-ONLY: no new lights/emissives/sprites,
// bloom threshold and the locked fire values untouched; the bells cast no
// shadows (day14 throttle unaffected) and the glints are children of the
// `bells` group, so they ride the sway with their build-time offsets intact.
// Rest state is EXACT: below the snap threshold the rotations are written to
// 0 (the build-time values), so music-off/orbit captures never see dust.
// NOT gated on prefers-reduced-motion — a deliberate choice: the sway is a
// ~3-7° local decor rotation, not a vestibular trigger (those are the
// zoom-blur pulse and dome wobble); the day5 garland pulse and the teddy
// idle are likewise ungated, and the motion IS the product's music-box
// character. Revisit only if a user reports motion sensitivity.
// Not registered in the ?ff loop on purpose: music cannot be on at boot
// (no autoplay), so ff captures always show the bells at exact rest.
let bellSway = 0;
let bellPhasePin = null;   // debug hook: pin the sway phase for deterministic captures
function updateBellSway(dt) {
  const singing = State.musicOn && Music.playing && Music.ctx &&
      Music.ctx.state === 'running' && Music.noteOnsets.length;
  const target = singing ? 1 : 0;
  // asymmetric ease (time constants ~0.4 s rise / ~0.17 s settle; the snap
  // below reaches imperceptible amplitude ~1.2 s after a full sway stops) so
  // the bells never trail a dead sway into silence. NOTE: during the ~0.9 s
  // inter-song gap noteOnsets persists until the next playSong, so `singing`
  // stays true there and the bells sway at base amplitude in near-silence —
  // inherited verbatim from the musicPulseLevel gate (consistent by design).
  const rate = target > bellSway ? 2.5 : 6.0;
  bellSway += (target - bellSway) * Math.min(1, dt * rate);
  if (bellSway < 0.001) bellSway = 0;
  const a = bellSway * (0.6 + 0.65 * musicPulse);   // notes kick the amplitude
  if (a < 1e-4) {
    bells.rotation.z = 0;
    bells.rotation.x = 0;
    return;
  }
  const t = bellPhasePin !== null ? bellPhasePin : clock.elapsedTime;
  bells.rotation.z = (Math.sin(t * 1.4) * 0.055
                    + Math.sin(t * 6.2 + 1.1) * 0.026
                    + Math.sin(t * 9.1 + 2.3) * 0.012) * a;
  bells.rotation.x = Math.sin(t * 1.1 + 0.6) * 0.028 * a;
}

function updateFireFx(dt, time) {
  // embers rise, sway and fade; they respawn at the fire
  const lit = State.lightOn;
  emberMat.opacity += ((lit ? 0.95 : 0.0) - emberMat.opacity) * Math.min(1, dt * 3);
  if (emberMat.opacity > 0.02) {
    for (let i = 0; i < EMBERS; i++) {
      const e = emberData[i];
      e.y += e.vy * dt;
      if (e.y > 1.25) {
        e.y = 0.02;
        e.x = (Math.random() - 0.5) * 0.22;
        e.z = (Math.random() - 0.5) * 0.22;
      }
      emberPos[i * 3] = e.x + Math.sin(time * 2.2 + e.phase) * e.sway * e.y;
      emberPos[i * 3 + 1] = e.y;
      emberPos[i * 3 + 2] = e.z + Math.cos(time * 1.7 + e.phase) * e.sway * e.y * 0.6;
    }
    emberGeo.attributes.position.needsUpdate = true;
  }
  // garland fairy lights twinkle — brighter at night, embers when LIGHT is off;
  // while music sounds they swell on each note (pulse; clusters excluded)
  const litF = State.lightOn ? 1.0 : 0.22;
  const mp = musicPulseLevel(dt);
  for (const t of twinks) {
    const p = 0.6 + 0.4 * (0.5 + 0.5 * Math.sin(time * t.speed + t.phase));
    // the bigger gift-cluster orbs dim further when off (true embers)
    const lf = t.cluster ? (State.lightOn ? 0.75 : 0.10) : litF;
    const pulse = t.cluster ? 0 : mp;
    t.sprite.material.opacity = Math.min(
      1, p * (State.night ? 1.0 : 0.75) * lf + 0.18 * pulse * lf);
    const s = t.base * (0.8 + 0.4 * p) * (1 + 0.22 * pulse);
    t.sprite.scale.set(s, s, 1);
  }
  // bead glow breathes with the LIGHT toggle; the music pulse adds a swell
  beadMat.emissiveIntensity = State.lightOn
    ? 0.85 + 0.18 * Math.sin(time * 1.3) + 0.30 * mp
    : 0.12;
  // gift accent light: warm pool on the presents, dimmer by day, off when dark
  giftLight.intensity = State.lightOn
    ? (State.night ? 1.2 + 0.25 * Math.sin(time * 2.1) : 0.5)
    : 0;
  // bear accent light: same recipe, breathing at a different rate
  bearLight.intensity = State.lightOn
    ? (State.night ? 1.6 + 0.3 * Math.sin(time * 1.9) : 0.6)
    : 0;
  // golden dust motes drift slowly around the globe
  for (const d of dustMotes) {
    d.a += d.spin * dt;
    d.y += d.rise * dt;
    if (d.y > 8.6) d.y = 0.6;
    d.sprite.position.set(Math.cos(d.a) * d.r, d.y, Math.sin(d.a) * d.r);
    d.sprite.material.opacity = d.base * (0.5 + 0.5 * Math.sin(time * d.tw + d.phase));
  }
}

// ---------------------------------------------------------------------------
// Table / ground shadow catcher
// ---------------------------------------------------------------------------
{
  const table = mesh(new THREE.CircleGeometry(14, 48),
    new THREE.ShadowMaterial({ opacity: 0.32 }), 0, 0.001, 0, scene, 48);
  table.rotation.x = -Math.PI / 2;
  table.receiveShadow = !IS_MOBILE;
  // soft warm pool of light under the globe
  const pool = mesh(new THREE.CircleGeometry(5.5, 48),
    new THREE.MeshBasicMaterial({ color: 0x1a2233, transparent: true, opacity: 0.5 }), 0, 0.0005, 0, scene, 48);
  pool.rotation.x = -Math.PI / 2;
}

// ---------------------------------------------------------------------------
// Bloom composer (desktop default; ?bloom=off|half|full)
// ---------------------------------------------------------------------------
let composer = null, bloomPass = null, bloomScale = 1.0, lensPass = null;
let fadeAnim = 0, expoAnim = 1, zoomPulse = 0;   // lens FX state: boot fade, metering, shake pulse
// Camera lens pass: gentle vignette + edge-only chromatic aberration +
// animated film grain — the "shot through a real lens" finish.
const LensShader = {
  name: 'LensShader',
  uniforms: {
    tDiffuse: { value: null },
    uTime: { value: 0 },
    uVignette: { value: 0.34 },
    uAberration: { value: 0.0022 },
    uGrain: { value: 0.032 },
    uDistort: { value: 0.018 },     // barrel lens warp
    uHalation: { value: 0.45 },     // red-orange film halo
    uDiffusion: { value: 0.55 },    // Pro-Mist-style diffusion filter (wide soft glow)
    uGodRays: { value: 0.0 },       // JS-driven: fire visibility
    uFireNDC: { value: new THREE.Vector2() },
    uExposure: { value: 1.0 },      // JS-driven: metering adaptation
    uFade: { value: 0.0 },          // JS-driven: boot fade-in
    uZoomBlur: { value: 0.0 },      // JS-driven: shake pulse
    uSpikes: { value: 0.0 },        // JS-driven: star-filter spikes at the fire
    uAnamorphic: { value: 0.0 },    // JS-driven: cyan streaks on bright areas
  },
  vertexShader: /* glsl */`
    varying vec2 vUv;
    void main() {
      vUv = uv;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }`,
  fragmentShader: /* glsl */`
    uniform sampler2D tDiffuse;
    uniform float uTime, uVignette, uAberration, uGrain;
    uniform float uDistort, uHalation, uGodRays;
    uniform vec2 uFireNDC;
    uniform float uExposure, uFade, uZoomBlur, uSpikes, uAnamorphic, uDiffusion;
    varying vec2 vUv;
    // Interleaved Gradient Noise — artifact-free dither. The old sin-hash
    // (fract(sin(dot)·43758)) aliased into visible lattice moire on smooth
    // gradients at grain frequencies (User: the banding "makes the images
    // look wrong"). IGN is the standard banding-breaker with no lattice.
    float ign(vec2 p) {
      return fract(52.9829189 * fract(dot(p, vec2(0.06711056, 0.00583715))));
    }
    void main() {
      vec2 uv = vUv;
      vec2 c = uv - 0.5;
      float d = length(c);
      // 1) barrel distortion — subtle lens-curvature warp
      vec2 suv = 0.5 + c * (1.0 + uDistort * d * d);
      vec2 dir = d > 1e-5 ? c / d : vec2(0.0);
      float ab = uAberration * d * d;            // edges only, subtle
      vec3 col = vec3(
        texture2D(tDiffuse, suv + dir * ab).r,
        texture2D(tDiffuse, suv).g,
        texture2D(tDiffuse, suv - dir * ab).b);
      // 2) god rays — radial shafts converging on the fire
      if (uGodRays > 0.001) {
        vec2 fireUV = uFireNDC * 0.5 + 0.5;
        vec2 rd = (fireUV - suv) * 0.0714;   // 14 steps reach fireUV exactly
        vec3 acc = vec3(0.0);
        float w = 1.0;
        vec2 p = suv;
        for (int i = 0; i < 14; i++) {
          p += rd;
          // per-sample dither: breaks the stepped concentric rings the
          // march would otherwise leave in smooth gradients
          acc += max(texture2D(tDiffuse, p).rgb - 0.35, vec3(0.0)) * w
               * (0.85 + 0.3 * ign(p * 57.0));
          w *= 0.82;
        }
        // LOCAL FALLOFF: god rays are a glow around the light source. Without
        // it the march accumulated bright globe content (snow, fire, figures)
        // into the distant dark flanks too — visible as concentric arc
        // banding with hard march-step edges + brightened pools (the User
        // rejected it). Rays stay near the fire; the flanks stay dark.
        float falloff = exp(-length(fireUV - suv) * 7.0);
        col += acc * 0.18 * uGodRays * falloff;
      }
      // 2b) star-filter diffraction spikes at the fire — rendered in the
      // lens pass (post-bloom) so the scene's own glow can't swallow them
      if (uSpikes > 0.001) {
        vec2 fireUV = uFireNDC * 0.5 + 0.5;
        vec2 dv = (uv - fireUV) * vec2(1.55, 1.0);
        float r = length(dv);
        float a = atan(dv.y, dv.x);
        float spike = pow(abs(cos(a * 3.0)), 30.0);   // 6 narrow lobes
        col += vec3(1.0, 0.82, 0.55) * spike * exp(-r * 7.5) * uSpikes;
      }
      // 2c) anamorphic streak — horizontal cyan smear of bright areas
      if (uAnamorphic > 0.001) {
        vec3 sm = vec3(0.0);
        for (int i = -6; i <= 6; i++) {
          vec3 s = texture2D(tDiffuse, suv + vec2(float(i) * 0.012, 0.0)).rgb;
          sm += max(s - 0.52, vec3(0.0));
        }
        col += (sm / 13.0) * vec3(0.10, 0.50, 1.0) * uAnamorphic;
      }
      // 3) halation — red-orange film halo around bright areas
      if (uHalation > 0.001) {
        vec3 hal = vec3(0.0);
        for (int i = 0; i < 6; i++) {
          float a = float(i) * 1.0472;
          vec3 s = texture2D(tDiffuse, suv + vec2(cos(a), sin(a)) * 0.014).rgb;
          hal += max(s - 0.65, vec3(0.0));
        }
        col += (hal / 6.0) * vec3(1.0, 0.28, 0.12) * uHalation * 2.2;
      }
      // 3b) DIFFUSION FILTER — FULL FRAME (User: "yea, the soft filter, but u
      // need apply it across the entire frame"): TWO layers, like a real
      // diffusion filter in front of the lens —
      //   (a) highlight glow: wide warm halos around bright areas
      //   (b) whole-frame softness: the SAME gather, unthresholded, mixed
      //       gently over the entire image so everything reads soft/dreamy
      // Golden-angle taps (even coverage, no lattice moire); layer (b) costs
      // zero extra texture fetches — it reuses the same samples.
      if (uDiffusion > 0.001) {
        vec3 difHi = vec3(0.0);
        vec3 difAll = vec3(0.0);
        float dw = 1.0;
        for (int i = 0; i < 20; i++) {
          float a = float(i) * 2.39996323;                    // golden angle
          float r = 0.010 + 0.058 * sqrt(float(i) / 20.0);    // dense near, sparse far
          vec3 s = texture2D(tDiffuse, suv + vec2(cos(a), sin(a)) * r).rgb;
          difHi += max(s - 0.52, vec3(0.0)) * dw;
          difAll += s * dw;
          dw *= 0.90;
        }
        col += (difHi / 6.5) * vec3(1.0, 0.90, 0.76) * uDiffusion;  // (a) glow
        col = mix(col, difAll / 7.5, uDiffusion * 0.40);            // (b) whole frame
      }
      // 4) zoom blur — radial pull during shake bursts
      if (uZoomBlur > 0.001) {
        vec3 zb = vec3(0.0);
        for (int i = 1; i <= 5; i++) {
          zb += texture2D(tDiffuse, suv - c * uZoomBlur * float(i) * 0.2).rgb;
        }
        col = mix(col, zb / 5.0, clamp(uZoomBlur * 18.0, 0.0, 0.85));
      }
      // 5) split-tone grade REMOVED per User ("remove the split tone grade")
      // — neutral color: no teal-shadow/warm-highlight tint, no saturation
      // push. lum is still computed: the luminance-scaled grain mask needs it.
      float lum = dot(col, vec3(0.299, 0.587, 0.114));
      // 6) vignette
      col *= 1.0 - uVignette * smoothstep(0.42, 1.25, d * 1.41421);
      // 7+8) film light leak + sensor dust REMOVED per User ("remove sensor
      // dusts and breathing light leak") — clean corners, no specks. The
      // leak's own ±0.006 dither went with it; the global ±0.5 LSB banding
      // dither in 10b remains.
      // 9) exposure adaptation + boot fade
      col *= uExposure * uFade;
      // 10) animated film grain — LUMINANCE-SCALED: invisible on near-black
      // backgrounds (the dither pattern itself read as banding/mottle there —
      // User: "makes the images look wrong"), full in mids/highlights where
      // film grain actually lives. lum is reused from the grade step above.
      col += (ign(gl_FragCoord.xy + vec2(uTime * 57.3, uTime * 41.7)) - 0.5)
           * uGrain * smoothstep(0.08, 0.45, lum);
      // 10b) full-range quantization dither — ±0.5 LSB (±0.002 sRGB): invisible
      // as texture, but it breaks the 8-bit contour steps of the gentle
      // background gradient (the concentric banding the User rejected). The
      // temporal shift keeps it from settling into a static pattern.
      col += (ign(gl_FragCoord.xy + vec2(uTime * 31.7, uTime * 17.3)) - 0.5) * 0.004;
      gl_FragColor = vec4(col, 1.0);
    }`,
};
const bloomMode = param('bloom', IS_MOBILE ? 'off' : 'full');
if (bloomMode !== 'off') {
  bloomScale = bloomMode === 'half' ? 0.5 : 1.0;
  // MSAA target: the default composer RT is not multisampled, so the
  // renderer's antialias:true would silently do nothing on the bloom path
  const dbs = renderer.getDrawingBufferSize(new THREE.Vector2());
  const msaaTarget = new THREE.WebGLRenderTarget(dbs.x, dbs.y, {
    type: THREE.HalfFloatType, samples: 4,
  });
  composer = new EffectComposer(renderer, msaaTarget);
  composer.addPass(new RenderPass(scene, camera));
  bloomPass = new UnrealBloomPass(
    new THREE.Vector2(bootVP.w * bloomScale, bootVP.h * bloomScale),
    0.5, 0.45, 1.25);
  composer.addPass(bloomPass);
  composer.addPass(new OutputPass());
  lensPass = new ShaderPass(LensShader);
  composer.addPass(lensPass);
  // addPass() resizes every pass to full resolution — re-apply the scale
  applyBloomScale();
}
function applyBloomScale() {
  if (!bloomPass || !composer) return;
  const vp = viewportSize();          // day25: never size bloom targets degenerate
  if (!vp.ok) return;
  const pr = renderer.getPixelRatio();
  bloomPass.setSize(vp.w * bloomScale * pr, vp.h * bloomScale * pr);
}

// ---------------------------------------------------------------------------
// Music engine — music-box synth, 8 songs, cycle play
// ---------------------------------------------------------------------------
// day20: screen-reader announcements. The song cycle auto-advances every
// ~40 s and the now-playing pill / tracklist highlight are visual-only, so
// an AT user got NO signal when a song changed. #sr-live (role=status,
// polite, visually hidden) announces song starts/changes, the blocked-audio
// state, and music-off. The repeated-message case (replaying the same song)
// is forced by clearing then re-setting on the next tick — identical
// textContent is not re-announced by most screen readers. The timer is
// TRACKED and cancelled on every new announcement (R1 race fix: a pending
// re-announce must never overwrite a newer, different message).
let srLast = '';
let srTimer = 0;
function announceSR(msg) {
  const el = document.getElementById('sr-live');
  if (!el) return;
  clearTimeout(srTimer);
  if (msg === srLast) {
    el.textContent = '';
    srTimer = setTimeout(() => {
      if (srLast === msg) el.textContent = msg;   // defensive: only if still current
    }, 120);
    return;
  }
  srLast = msg;
  el.textContent = msg;
}
function musicAnnounce() {
  // Honesty gate (R1): announce ONLY when music is actually on and a song
  // is scheduled/playing — a resume().then landing after a music-off must
  // not announce a song that is no longer sounding.
  if (!State.musicOn || !Music.playing) return;
  const song = SONGS[Music.songIndex];
  if (!song) return;
  const blocked = !Music.ctx || Music.ctx.state !== 'running';
  announceSR(blocked
    ? 'Music on — tap anywhere to start the music'
    : `Now playing: ${song.name}, song ${Music.songIndex + 1} of ${SONGS.length}`);
}

const Music = {
  ctx: null, master: null, musicBus: null, delay: null,
  playing: false, songIndex: 0, startedAt: 0, totalDur: 0,
  oscillators: [], timers: [],
  audioStart: 0,     // ctx.currentTime when the current song was scheduled
  noteOnsets: [],   // seconds-from-song-start of every note (drives the light pulse)
  ensureCtx() {
    if (this.ctx) return;
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    this.ctx = new AC();
    // day28: keep the switch/hint honest across context-state transitions
    // that happen WITHOUT a gesture. iOS moves the context to 'interrupted'
    // when a call or audio focus grabs it, and back to 'running' when the
    // interruption ends — on its own, with no resume() promise landing to
    // sync the chrome. Without this listener the switch's pending class,
    // its "tap for music" label and the hint could stay stale until the
    // next interaction (the day27 bar + cycle gate self-heal within
    // 500 ms / one frame regardless). Both helpers are null-guarded and
    // idempotent, so a stray statechange is always safe here.
    this.ctx.addEventListener('statechange', () => {
      syncSwitchUI();
      updateHint();
    });
    this.master = this.ctx.createGain();
    this.master.gain.value = 0.5;
    const comp = this.ctx.createDynamicsCompressor();
    comp.threshold.value = -18; comp.ratio.value = 6;
    this.master.connect(comp);
    comp.connect(this.ctx.destination);
    this.musicBus = this.ctx.createGain();
    const lp = this.ctx.createBiquadFilter();
    lp.type = 'lowpass'; lp.frequency.value = 5200;
    this.musicBus.connect(lp);
    lp.connect(this.master);
    // gentle space: feedback delay
    this.delay = this.ctx.createDelay(1.0);
    this.delay.delayTime.value = 0.26;
    const fb = this.ctx.createGain(); fb.gain.value = 0.22;
    const wet = this.ctx.createGain(); wet.gain.value = 0.16;
    lp.connect(this.delay);
    this.delay.connect(fb); fb.connect(this.delay);
    this.delay.connect(wet); wet.connect(this.master);
  },
  note(freq, t0, durBeats, secPerBeat) {
    const ctx = this.ctx;
    const decay = Math.min(2.4, 0.9 + durBeats * secPerBeat * 1.2);
    const t = ctx.currentTime + t0;
    const peak = 0.20;
    const g = ctx.createGain();
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(peak, t + 0.006);
    g.gain.exponentialRampToValueAtTime(0.0001, t + decay);
    g.connect(this.musicBus);
    // bell-ish partials
    const partials = [[1, 1.0], [2.0, 0.32], [3.01, 0.10], [4.2, 0.05]];
    for (const [mult, amp] of partials) {
      const o = ctx.createOscillator();
      o.type = 'sine';
      o.frequency.value = freq * mult;
      const og = ctx.createGain();
      og.gain.value = amp;
      o.connect(og); og.connect(g);
      o.start(t);
      o.stop(t + decay + 0.05);
      this.oscillators.push(o);
    }
  },
  playSong(index) {
    this.ensureCtx();
    if (!this.ctx) return;
    // day28: 'interrupted' (iOS) joins 'suspended' — a song started (or
    // skipped to) during a call still asks for a resume; the rejection is
    // swallowed and the statechange listener syncs the UI when audio frees up.
    if (this.ctx.state === 'suspended' || this.ctx.state === 'interrupted')
      this.ctx.resume().catch(() => {});
    this.stopNotes();
    this.songIndex = ((index % SONGS.length) + SONGS.length) % SONGS.length;
    const song = SONGS[this.songIndex];
    if (!song || !song.notes || !song.notes.length) return;
    const spb = CFG.secPerBeat[this.songIndex] || 0.44;
    let t = 0.06;
    this.noteOnsets = [];
    // Audio-clock anchor: the pulse reads ctx.currentTime - audioStart, the
    // SAME clock the onsets are scheduled on — so a suspended (blocked) ctx
    // freezes both together and the pulse can never lead or lag the sound
    // across a blocked-start resume or a mid-song interrupt.
    this.audioStart = this.ctx.currentTime;
    for (const [midi, beats] of song.notes) {
      const freq = 440 * Math.pow(2, (midi - 69) / 12);
      this.note(freq, t, beats, spb);
      this.noteOnsets.push(t);
      t += beats * spb;
    }
    this.totalDur = t;
    this.playing = true;
    this.startedAt = performance.now();   // wall-clock record (diagnostics +
                                          // the no-ctx fallback in tickProgress)
    UI.updateNowPlaying();
    musicAnnounce();   // day20: announce song start/change (also fires on cycle auto-advance)
    // cycle: advance to the next song after this one finishes — gated on the
    // AUDIO clock (day27, the same honesty rule as the garland pulse (day5),
    // the bell sway (day19), the swirl (day26) and the progress bar): a bare
    // wall-clock timeout fires while the context is suspended (iOS call,
    // audio-focus loss, throttled background tab) and its playSong(next)
    // would stopNotes() the still-pending tail of the current song — the
    // cycle would SILENTLY SKIP music and announce a song that never
    // sounded. Now the callback advances only when the audio position has
    // truly reached the song's end; while blocked it re-arms (tracked in
    // this.timers so stopNotes can always kill it) and waits — on resume
    // the song's tail still sounds before the cycle moves on.
    const cycleStep = (delayMs) => {
      let tm = 0;
      tm = setTimeout(() => {
        // Deregister FIRST: this timer has fired, so stopNotes has nothing
        // left to clear for it — keeps the tracking list from accumulating
        // one stale id per re-arm during a long block.
        const i = this.timers.indexOf(tm);
        if (i >= 0) this.timers.splice(i, 1);
        if (!this.playing || !State.musicOn) return;
        const ctx = this.ctx;
        const pos = ctx ? ctx.currentTime - this.audioStart : 0;
        if (!ctx || ctx.state !== 'running' || pos < t) {
          cycleStep(500);        // blocked or not at the end yet: wait
          return;
        }
        this.playSong(this.songIndex + 1);
      }, delayMs);
      this.timers.push(tm);
    };
    cycleStep((t + 0.9) * 1000);
  },
  stopNotes() {
    for (const tm of this.timers) clearTimeout(tm);
    this.timers = [];
    for (const o of this.oscillators) { try { o.stop(); } catch (e) { /* already stopped */ } }
    this.oscillators = [];
    this.noteOnsets = [];
    this.audioStart = 0;   // defensive: re-anchored in playSong before scheduling
    this.playing = false;
  },
  next() {
    this.playSong(this.songIndex + 1);
  },
};

// ---------------------------------------------------------------------------
// Switch state machine — OFF / MUSIC / ON exactly like the product
// ---------------------------------------------------------------------------
const State = {
  lightOn: true,    // default ON — the light has no browser restrictions
  musicOn: false,   // default OFF — flipping it on is a gesture: audio starts cleanly
  night: ENV.night,
  hdrOn: false,     // HDR mode: Display-P3 wide gamut + extended tone range (opt-in)
  hdrP3: false,     // true when the browser actually accepted the P3 buffer tag
  // Legacy 3-position view for debug hooks / old scripts: OFF / MUSIC / ON
  get switchPos() {
    if (!this.musicOn) return 'OFF';
    return this.lightOn ? 'ON' : 'MUSIC';
  },
};

// --- HDR mode (User: "create hdr toggle button so i can test it on iphone") ---
// Research (Dec 2026 — three.js r169 + WebKit/Chromium/W3C status):
//  • The scene ALREADY renders in HDR internally: HalfFloat composer targets
//    hold values above 1.0 and ACES tone-maps at the end ("HDR rendering").
//  • True per-pixel HDR DISPLAY output (PQ/HLG, luminance above SDR white)
//    is NOT available from a WebGL canvas on iPhone Safari: WebKit bug
//    276502 (reopened) — "Canvas WebGL: HDR not supported yet"; Chrome has
//    it behind chrome://flags; WebGPU HDR is Safari Tech Preview only. No
//    toggle can make an iPhone panel emit true HDR from WebGL today.
//  • What iPhone Safari DOES support: Display P3 wide gamut (iOS 15.1+;
//    gl.drawingBufferColorSpace is Baseline 2024), and three.js r169 has
//    first-class support — setting outputColorSpace = DisplayP3ColorSpace
//    encodes the output through the LinearSRGB→LinearDisplayP3 gamut matrix
//    + sRGB transfer AND auto-tags the drawing buffer 'display-p3'.
// This toggle = accurate P3 wide-gamut output + base exposure ×1.30
// (extended highlight headroom — the perceivable "HDR" difference on any
// device; on the iPhone's P3 panel the colors render through the wide-gamut
// pipeline instead of being squeezed into sRGB).
const HDR_EXPOSURE = 1.30;
// Fire intensity selector (User: "in hdr mode on, make the fire actually
// brighter to high max brightness" — then corrected: "no, brighter but not
// over exposed. it is just higher brightness"): SDR keeps the tuned
// controlled-spill values ("the cone may clip, the snowman may not" —
// DAILY.md); HDR mode burns BRIGHTER but stays controlled — a modest
// emissive scale (~×1.10 — paired with the ×1.30 pixel exposure: the
// close-up fire core must stay BELOW the verified-safe 1.35×1.15 factor,
// so 1.10×1.30 = 1.43; every OTHER pixel in the scene still gets the full
// +30% lift) keeps the core orange-hot with readable flame shapes, and the
// bloom threshold only widens slightly (1.25→1.15). The blown-out
// white-mass versions (×2.2; ×1.35 or ×1.18 fire stacked on ×1.30
// exposure) were rejected by the vision gate.
const fireVal = (sdr, hdr) => (State.hdrOn ? hdr : sdr);
function setHdr(on) {
  const gl = renderer.getContext();
  const p3capable = 'drawingBufferColorSpace' in gl;
  State.hdrOn = on;
  State.hdrP3 = false;
  if (on && p3capable) {
    renderer.outputColorSpace = THREE.DisplayP3ColorSpace;  // r169 encodes P3 + tags buffer
    if (gl.drawingBufferColorSpace === 'display-p3') State.hdrP3 = true;
    else renderer.outputColorSpace = THREE.SRGBColorSpace;  // browser rejected the tag
  } else {
    renderer.outputColorSpace = THREE.SRGBColorSpace;
  }
  renderer.toneMappingExposure = BASE_EXPOSURE * (on ? HDR_EXPOSURE : 1.0);
  // Fire brightness + bloom reach follow the mode (HDR = brighter, NOT
  // overexposed, per User): slightly wider bloom halo, refresh the static
  // fire values for the new mode (flicker loop handles the rest).
  if (bloomPass) bloomPass.threshold = on ? 1.15 : 1.25;
  setLight(State.lightOn);
  syncSwitchUI();
}

function setLight(on) {
  State.lightOn = on;
  ledLight.intensity = on ? fireVal(1.8, 2.2) : 0.0;
  ledFill.intensity = on ? 1.0 : 0.0;
  ledFire2.intensity = on ? fireVal(0.55, 0.75) : 0.0;
  // ON values: flame cones stay BLAZING per user directive ("lots brighter...
  // ok to look over exposed" — the cone core may clip), but the SPILL was
  // tamed after the User flagged the snowman blowing out: ledFire2 0.9 cd /
  // ledLight 2.6 cd (was 1.6/4.0), glow 0.24 / pool 0.26 (was 0.34), bloom
  // threshold 1.15. Fire reads bright; the center snowman keeps its form.
  // Dark albedo keeps the cone mesh emissive-driven.
  flameMat.emissiveIntensity = on ? fireVal(1.05, 1.16) : 0.25;
  flameMidMat.emissiveIntensity = on ? fireVal(1.15, 1.27) : 0.3;
  flameCoreMat.emissiveIntensity = on ? fireVal(1.30, 1.43) : 0.4;
  glowMat.opacity = on ? fireVal(0.12, 0.17) : 0.0;
  poolMat.opacity = on ? fireVal(0.16, 0.21) : 0.0;
  logMat.emissive.setHex(on ? 0x5a1e05 : 0x000000);
  logMat.emissiveIntensity = on ? fireVal(0.9, 1.1) : 0.0;
  domeUniforms.uFire.value = on ? 1.0 : 0.0;
  glitterMat.uniforms.uWarm.value = on ? 1.0 : 0.0;
}

// --- two independent switches: LIGHT and MUSIC ---
// Separated on purpose: the light has no browser restrictions (instant glow),
// while music is subject to autoplay policy and gets an honest pending state.
function syncSwitchUI() {
  const ls = document.getElementById('light-sw');
  const ms = document.getElementById('music-sw');
  const mlbl = document.getElementById('music-lbl');
  if (!ls || !ms) return;
  ls.classList.toggle('on', State.lightOn);
  ls.setAttribute('aria-checked', String(State.lightOn));
  const blocked = State.musicOn && (!Music.ctx || Music.ctx.state !== 'running');
  ms.classList.toggle('on', State.musicOn);
  ms.classList.toggle('pending', blocked);
  ms.setAttribute('aria-checked', String(State.musicOn));
  if (mlbl) mlbl.textContent = blocked ? '🎵 tap for music' : '🎵 MUSIC';
  const hs = document.getElementById('hdr-sw');
  if (hs) {
    hs.classList.toggle('on', State.hdrOn);
    hs.setAttribute('aria-checked', String(State.hdrOn));
  }
}

function setLightToggle(on) {
  setLight(on);
  syncSwitchUI();
  updateHint();
}

function setMusicToggle(on, skipAutoPlay = false) {
  // skipAutoPlay (day20 R1): the digit-key / track-row paths call this to
  // turn music on and then play a SPECIFIC song themselves — without the
  // flag they would first play+announce the OLD songIndex, so the AT user
  // heard a song that was stopped milliseconds later.
  State.musicOn = on;
  if (on) {
    Music.ensureCtx();
    if (Music.ctx && Music.ctx.state === 'running') {
      if (!Music.playing && !skipAutoPlay) Music.playSong(Music.songIndex);
    } else if (Music.ctx) {
      // Blocked: schedule now (plays from the start once the context
      // resumes) and best-effort resume; sync the UI when it's alive.
      if (!Music.playing && !skipAutoPlay) Music.playSong(Music.songIndex);
      Music.ctx.resume().then(() => {
        syncSwitchUI(); updateHint();
        musicAnnounce();   // day20: blocked -> running: announce the song now sounding
      }, () => {});
    }
  } else {
    Music.stopNotes();
    UI.updateNowPlaying();
    announceSR('Music off');   // day20
  }
  syncSwitchUI();
  updateHint();
}

// Music control click: a pending toggle RESUMES (stays on) — it only
// toggles off once the music is actually playing.
function musicClickAction() {
  // day28: 'interrupted' (iOS call / audio focus) joins 'suspended' in the
  // resume branch. With the exact-match check a tap during a call fell
  // through to setMusicToggle(false) and KILLED the music box mid-
  // interruption instead of resuming it. During an active interruption
  // resume() may not resolve until the call ends; the statechange listener
  // in ensureCtx() syncs the chrome the moment the state really changes.
  if (State.musicOn && Music.ctx &&
      (Music.ctx.state === 'suspended' || Music.ctx.state === 'interrupted')) {
    Music.ctx.resume().then(() => {
      if (State.musicOn && !Music.playing) Music.playSong(Music.songIndex);
      else if (State.musicOn) musicAnnounce();   // day20: song was already scheduled while blocked
      syncSwitchUI();
      updateHint();
    }, () => {});
    return;
  }
  setMusicToggle(!State.musicOn);
}

// Legacy 3-position API (debug hooks, old URLs, test probes)
function setSwitch(pos, opts = {}) {
  if (pos === 'OFF') {
    State.musicOn = false;
    Music.stopNotes();
    setLight(false);
    announceSR('Music off');   // day20 R1: legacy OFF path announces too
  } else {
    setLight(pos === 'ON');
    State.musicOn = true;
    if (!opts.silent) setMusicToggle(true);
  }
  UI.updateNowPlaying();
  syncSwitchUI();
  updateHint();
}

function updateHint() {
  const hint = document.getElementById('hint');
  if (!hint) return;
  const audioBlocked = State.musicOn &&
    (!Music.ctx || Music.ctx.state !== 'running');
  if (audioBlocked) {
    hint.textContent = '🔊 tap anywhere to start the music';
    hint.style.color = '#ffd76a';
  } else if (!State.lightOn && State.night) {
    hint.textContent = '💡 flip LIGHT on to glow the campfire';
    hint.style.color = '#ffd76a';
  } else {
    hint.textContent = 'Tap the globe to swirl the snow ✨ · drag to orbit · scroll to zoom · ? for help';
    hint.style.color = '';
  }
}

function setNight(night) {
  State.night = night;
  const e = night ? ENV.nightEnv : ENV.day;
  hemi.intensity = e.hemi;
  key.intensity = e.key;
  rim.intensity = e.rim;
  amb.intensity = e.amb;
  paintBackground(e.bgTop, e.bgBot);
  if (bloomPass) bloomPass.strength = night ? 0.55 : 0.5;
  auroraNightTarget = night ? 1.0 : 0.0;   // sky curtains fade in animate()
  expoAnim = 0.80;                         // lens: metering dip, recovers in animate()
  const btn = document.getElementById('btn-day');
  btn.textContent = night ? '🌙 Night' : '☀️ Day';   // label shows the CURRENT mode
  btn.classList.toggle('on', night);
  updateHint();
}

// ---------------------------------------------------------------------------
// Interaction — tap the globe to swirl
// ---------------------------------------------------------------------------
let shakeCooldown = 0;
let shakeCount = 0;   // day29: monotonic "a shake actually fired" counter (test gate —
                      // shakeEnergy decays and the SwiftShader clock crawls, so a count is
                      // the only deterministic proof a tap registered; see test_multitouch.py)
function shakeGlobe() {
  const now = performance.now();
  // R1-NIT (deliberate): the COOLDOWN stays handler-time (performance.now)
  // while the TAP window is input-time (e.timeStamp) — the cooldown spaces
  // the EFFECT (what the user perceives), not the input detection; under jank
  // two input-rapid taps landing in different handler frames still fire,
  // which is correct effect spacing, not a bug.
  if (now < shakeCooldown) return;
  shakeCooldown = now + 350;
  shakeCount++;
  glitter.shakeEnergy = REDUCED_MOTION ? 0.45 : 1.0;   // calmer swirl under reduce-motion
  if (!REDUCED_MOTION) {
    zoomPulse = 1.0;      // lens: radial zoom-blur pulse (vestibular trigger — skipped)
    // dome wobble (damped spring) — skipped under reduce-motion
    wobble.velX += (Math.random() - 0.5) * 2.0;
    wobble.velZ += (Math.random() - 0.5) * 2.0;
  }
  burstSparks();   // golden sparkle burst from the campfire (kept — small, localized)
}
const wobble = { x: 0, z: 0, velX: 0, velZ: 0 };

// --- multi-touch tap robustness (day29) ------------------------------------
// Two coupled fixes, both reproduced on the day28 build with REAL CDP touch
// input (scripts/test_multitouch.py): a touchStart(ts=T) + 1.5 s real gap +
// touchEnd(ts=T) tap was silently EATEN (0 ms input-time delta vs ~1500 ms
// handler-time delta), and the raw two-finger pinch exercised the OrbitControls
// r169 capture asymmetry below.
//
// 1. ORBITCONTROLS CAPTURE ASYMMETRY (verified in the vendored r169 source;
//    red/green-measured on this rig). onPointerDown captures ONLY the first
//    pointer (_pointers.length===0), but onPointerUp releases event.pointerId
//    when the count hits 0 — for a real two-finger pinch that release targets
//    a pointer that was never EXPLICITLY captured. Chrome 159 MASKS this with
//    implicit touch-pointer capture (measured: day28 pinch -> both pointers
//    hasPointerCapture=true, zero errors, clean state), but the masking is an
//    engine convenience, not a guarantee: on an engine without implicit touch
//    capture (or where the implicit release races the explicit one) the
//    release throws NotFoundError, which uncaught paints the error banner over
//    a WORKING scene and skips OrbitControls' cleanup (stale
//    pointermove/pointerup listeners + state). day29 captures EVERY pointer
//    inside the tap handler's pointerdown — the release stays symmetric on
//    ANY engine, independent of implicit-capture behavior, and a pointer
//    released OUTSIDE the window still delivers its pointerup to the canvas
//    (the old code leaked pDown there). try/catch + rollback: a failed capture
//    means the pointer is already gone and no up/cancel will ever arrive —
//    without the rollback the bookkeeping would latch multiTouch until reload.
//    (At-target, listeners fire in registration order regardless of the
//    capture flag — OrbitControls is constructed first, so its first-pointer
//    capture runs before ours; re-capturing the same pointer is a no-op.)
//
// 2. TAP DETECTION: single-pointer only + INPUT-time window.
//    - A pinch (two fingers) must NEVER shake: each finger lift would
//      otherwise read as a tap (the old dx/dy<7 px check only caught wide
//      pinches by accident). The multiTouch latch resets ONLY when the last
//      pointer leaves, and wasSingle is computed BEFORE that reset — the
//      pinch's final lift can never read as a fresh single-pointer tap.
//    - The 450 ms window measures e.timeStamp (INPUT time), not
//      performance.now() at handler-run time: under frame jank (software GL,
//      low-end phones — the target class) a delayed pointerup used to blow
//      the window and eat legitimate taps. Delta-only use is deliberate:
//      e.timeStamp is origin-independent, so down and up stay on one clock
//      even on engines with quirky epoch-based stamps.
let pDown = null;                 // { x, y, t, id } of the LAST pointer down
const activePtrs = new Set();     // tracked pointer ids — MEMBERSHIP, not a
                                  // count: a stray up for an untracked pointer
                                  // (pressed on a panel, released over the
                                  // canvas) can't corrupt the bookkeeping
let multiTouch = false;           // latches on the 2nd concurrent pointer,
                                  // resets only when the set empties
canvas.addEventListener('pointerdown', (e) => {
  cancelResetTween();   // any grab cancels an in-flight reset glide (never fight the user)
  activePtrs.add(e.pointerId);
  if (activePtrs.size > 1) multiTouch = true;
  pDown = { x: e.clientX, y: e.clientY, t: e.timeStamp, id: e.pointerId };
  try { canvas.setPointerCapture(e.pointerId); } catch (_) {
    // Pointer already gone — no up/cancel will ever arrive; roll back so a
    // failed capture can't leak the set and latch multiTouch until reload.
    activePtrs.delete(e.pointerId);
    if (activePtrs.size === 0) multiTouch = false;
    if (pDown && pDown.id === e.pointerId) pDown = null;
  }
});
const pointerDeparted = (e) => {
  activePtrs.delete(e.pointerId);
  if (activePtrs.size === 0) multiTouch = false;
};
canvas.addEventListener('pointercancel', (e) => {
  pointerDeparted(e);
  if (pDown && pDown.id === e.pointerId) pDown = null;
});
// Self-heal (R1/R2 finding): a pointer whose up AND cancel are both missed
// (page suspended mid-touch) would latch multiTouch and silently kill every
// future tap. Hidden-tab pointer state is unknowable — drop it; on return, a
// finger still down fires up/cancel against an empty set and is harmlessly
// ignored, and the next down starts clean.
document.addEventListener('visibilitychange', () => {
  if (document.hidden) { activePtrs.clear(); multiTouch = false; pDown = null; }
});
canvas.addEventListener('wheel', cancelResetTween, { passive: true });
canvas.addEventListener('pointerup', (e) => {
  const had = activePtrs.delete(e.pointerId);
  // wasSingle BEFORE the latch reset below (the last lift empties the set).
  const wasSingle = had && !multiTouch && activePtrs.size === 0;
  if (activePtrs.size === 0) multiTouch = false;
  // Stray up for an untracked pointer, or another finger's up: ignored — it
  // must not shake, and must not disturb the bookkeeping.
  if (!had || !pDown || e.pointerId !== pDown.id) return;
  const dx = e.clientX - pDown.x, dy = e.clientY - pDown.y;
  const dt = e.timeStamp - pDown.t;
  pDown = null;
  if (wasSingle && Math.hypot(dx, dy) < 7 && dt < 450) shakeGlobe();
});

// --- arrow-key orbit (day23, UX) ---------------------------------------------
// Keyboard-only users could reach every CONTROL (day16) but had NO way to move
// the CAMERA — arrows were dead keys (OrbitControls' own key handling is never
// enabled here, and its default action is PAN, which would slide the globe
// off-center). Arrows now ORBIT the globe around controls.target: ←/→ swing
// the azimuth, ↑/↓ tilt the polar angle — the same direction convention as
// OrbitControls' Shift+arrow handling (Shift+Left decreases theta = the camera
// swings left). Phi is clamped to the SAME maxPolarAngle the drag path
// respects, so the camera can never go under the table. Orbiting cancels an
// in-flight reset glide, like any other user input. Focus inside an open side
// panel keeps the arrows for scrolling the panel. User-initiated and
// self-limiting (a held key sweeps only while held, like the reset glide),
// so it plays the same under REDUCED_MOTION.
const ARROW_ORBIT = 0.06;   // rad per keydown (~3.4°); OS key-repeat makes holds smooth
const _arOff = new THREE.Vector3(), _arSph = new THREE.Spherical();
function orbitByArrow(dTheta, dPhi) {
  cancelResetTween();
  _arOff.subVectors(camera.position, controls.target);
  _arSph.setFromVector3(_arOff);
  _arSph.theta += dTheta;
  _arSph.phi = Math.max(controls.minPolarAngle,
                Math.min(controls.maxPolarAngle, _arSph.phi + dPhi));
  _arOff.setFromSpherical(_arSph);
  camera.position.copy(controls.target).add(_arOff);
  controls.update();   // re-clamps distance/angles identically to the drag path
}

window.addEventListener('keydown', (e) => {
  // Space belongs to whatever control has focus (switches, buttons, song
  // rows, panel ✕): activating a control must not ALSO shake the globe, and
  // the blanket preventDefault would swallow a native <button>'s Space
  // activation entirely (buttons fire on keyup). Only shake when no control
  // is focused — the documented "Space = swirl the snow" shortcut. (day16:
  // a focused LIGHT switch used to toggle AND shake; a focused button never
  // activated on Space at all.)
  const onControl = !!(e.target && e.target.closest && e.target.closest(
    'button, [role="switch"], [role="button"], a, input, select, textarea, [tabindex]'));
  if (e.code === 'Space') {
    if (onControl) return;   // the focused control activates itself
    e.preventDefault(); shakeGlobe();
  }
  else if (e.key === 'n' || e.key === 'N') setNight(!State.night);
  else if (e.key === 'm' || e.key === 'M') musicClickAction();
  else if (e.key === 'l' || e.key === 'L') setLightToggle(!State.lightOn);
  else if (e.key === 'h' || e.key === 'H') setHdr(!State.hdrOn);
  else if (!e.ctrlKey && !e.metaKey && (e.key === 'r' || e.key === 'R')) resetView();
  else if (!e.ctrlKey && !e.metaKey && e.key === '?') togglePanel('helppanel');   // day13: help panel
  else if (e.key === 'Escape') {                       // day13: close any open panel
    document.querySelectorAll('.sidepanel').forEach(p => p.classList.remove('show'));
  }
  else if (e.key === 'ArrowLeft' || e.key === 'ArrowRight' ||
           e.key === 'ArrowUp' || e.key === 'ArrowDown') {
    // day23: arrow-key camera orbit. Never steal arrows from a modifier-key
    // browser shortcut (ctrl/meta/alt/shift — Shift+arrow is the desktop
    // selection convention; the page has no text fields, so the guarded
    // combos simply do nothing), and let an OPEN side panel keep them for
    // scrolling. The panel guard is focus-based on purpose: with a panel
    // open but focus on a HUD control, arrows orbit (the panel is not the
    // focused target); focus inside the visible panel = the panel's job.
    if (e.ctrlKey || e.metaKey || e.altKey || e.shiftKey) return;
    if (e.target && e.target.closest && e.target.closest('.sidepanel.show')) return;
    e.preventDefault();
    if (e.key === 'ArrowLeft')       orbitByArrow(-ARROW_ORBIT, 0);
    else if (e.key === 'ArrowRight') orbitByArrow( ARROW_ORBIT, 0);
    else if (e.key === 'ArrowUp')    orbitByArrow(0, -ARROW_ORBIT);  // phi down = camera rises
    else                             orbitByArrow(0,  ARROW_ORBIT);  // phi up = camera lowers (clamped)
  }
  else if (e.key >= '1' && e.key <= '8') {
    const i = parseInt(e.key, 10) - 1;
    // day20 R1: skipAutoPlay — this path plays song i itself; without the
    // flag setMusicToggle would first play+announce the stale songIndex.
    if (!State.musicOn) setMusicToggle(true, true);
    Music.playSong(i);
  }
});

// ---------------------------------------------------------------------------
// Side panels (tracklist / about / help) — one open at a time. Module scope
// so the keydown handler (?) and the HUD buttons share one implementation.
// ---------------------------------------------------------------------------
function togglePanel(id) {
  const el = document.getElementById(id);
  if (!el) return;
  const showing = el.classList.contains('show');
  document.querySelectorAll('.sidepanel').forEach(p => p.classList.remove('show'));
  if (!showing) el.classList.add('show');
}

// ---------------------------------------------------------------------------
// HUD wiring
// ---------------------------------------------------------------------------
const UI = {
  init() {
    const lightSw = document.getElementById('light-sw');
    const musicSw = document.getElementById('music-sw');
    const hdrSw = document.getElementById('hdr-sw');
    lightSw.addEventListener('click', () => setLightToggle(!State.lightOn));
    musicSw.addEventListener('click', () => musicClickAction());
    if (hdrSw) hdrSw.addEventListener('click', () => setHdr(!State.hdrOn));
    const togKeys = (el, fn) => el.addEventListener('keydown', (e) => {
      if (e.repeat) return;   // one activation per press — native-button parity (no auto-repeat toggle spam)
      if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); fn(); }
    });
    togKeys(lightSw, () => setLightToggle(!State.lightOn));
    togKeys(musicSw, () => musicClickAction());
    if (hdrSw) togKeys(hdrSw, () => setHdr(!State.hdrOn));
    document.getElementById('btn-next').addEventListener('click', () => {
      if (!State.musicOn) setMusicToggle(true);
      else Music.next();
    });
    document.getElementById('btn-day').addEventListener('click', () => setNight(!State.night));
    const spinBtn = document.getElementById('btn-spin');
    spinBtn.addEventListener('click', () => {
      spinUserOverride = true;
      controls.autoRotate = !controls.autoRotate;
      spinBtn.classList.toggle('on', controls.autoRotate);
    });
    spinBtn.classList.toggle('on', controls.autoRotate);
    const resetBtn = document.getElementById('btn-reset');
    if (resetBtn) resetBtn.addEventListener('click', () => resetView());
    // tracklist
    const ol = document.getElementById('tracklist-ol');
    SONGS.forEach((s, i) => {
      const li = document.createElement('li');
      li.innerHTML = `<span class="num">${i + 1}</span><span>${s.name}</span>`;
      li.addEventListener('click', () => {
        // day20 R1: skipAutoPlay — this row plays song i itself.
        if (!State.musicOn) setMusicToggle(true, true);
        Music.playSong(i);
      });
      li.tabIndex = 0;
      li.setAttribute('role', 'button');
      li.addEventListener('keydown', (e) => {
        if (e.repeat) return;   // one activation per press (native-button parity)
        if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); li.click(); }
      });
      ol.appendChild(li);
    });
    // panels (togglePanel is the module-scope shared implementation — the
    // keydown handler's ? / Esc keys use the same one)
    document.getElementById('btn-list').addEventListener('click', () => togglePanel('tracklist'));
    document.getElementById('btn-info').addEventListener('click', () => togglePanel('infopanel'));
    const helpBtn = document.getElementById('btn-help');
    if (helpBtn) helpBtn.addEventListener('click', () => togglePanel('helppanel'));
    // panel ✕ close buttons: click AND keyboard (day16 a11y — markup carries
    // role=button/tabindex=0/aria-label; Enter/Space activate like any button,
    // and the global Space guard keeps the globe shake from double-firing).
    document.querySelectorAll('.sidepanel .close').forEach(c => {
      const closeIt = () => document.getElementById(c.dataset.close).classList.remove('show');
      c.addEventListener('click', closeIt);
      c.addEventListener('keydown', (e) => {
        if (e.repeat) return;   // one activation per press (closeIt is idempotent anyway)
        if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); closeIt(); }
      });
    });
    setNight(State.night);
    syncSwitchUI();
  },
  updateNowPlaying() {
    const np = document.getElementById('nowplaying');
    const txt = document.getElementById('np-text');
    if (!Music.playing || !State.musicOn || !SONGS.length) {
      np.classList.remove('show');
      // day20: clear the tracklist highlight too — it used to stay stuck on
      // the last song after MUSIC off, so the panel read as "still playing".
      document.querySelectorAll('#tracklist-ol li').forEach(li =>
        li.classList.remove('playing'));
      return;
    }
    np.classList.add('show');
    txt.textContent = `${Music.songIndex + 1}/${SONGS.length} — ${SONGS[Music.songIndex].name}`;
    document.querySelectorAll('#tracklist-ol li').forEach((li, i) =>
      li.classList.toggle('playing', i === Music.songIndex));
  },
  tickProgress() {
    if (!Music.playing) return;
    const bar = document.getElementById('np-bar');
    // day27: AUDIO clock, not wall clock — the same clock the notes, the
    // garland pulse and the cycle advance ride on. A suspended context
    // (iOS call, audio-focus loss) freezes ctx.currentTime while
    // performance.now() runs on, so a wall-clock bar would CRAWL OVER
    // SILENCE and read as "still playing" when nothing sounds. While the
    // context runs the two clocks agree to within a frame, so the visible
    // behavior is unchanged; while blocked the bar honestly freezes with
    // the music and resumes where it left off. startedAt (wall clock) is
    // kept only as the fallback for a context-less engine.
    const elapsed = Music.ctx
      ? Music.ctx.currentTime - Music.audioStart
      : (performance.now() - Music.startedAt) / 1000;
    bar.style.width = `${Math.min(100, (elapsed / Music.totalDur) * 100).toFixed(1)}%`;
  },
};

// ---------------------------------------------------------------------------
// Animate
// ---------------------------------------------------------------------------
const clock = new THREE.Clock();
let fpsFrames = 0, fpsLastMs = performance.now();
const fpsEl = document.getElementById('fps');

// --- visibility pause (performance) ---------------------------------------
// When the tab is hidden the browser throttles rAF anyway, but an explicit
// pause guarantees ZERO GPU work while hidden (some browsers keep firing
// rAF/compositing) and makes resume deterministic: we flush the accumulated
// clock delta so the first visible frame does not carry a huge dt. AUDIO IS
// UNAFFECTED — Music.playSong pre-schedules every note on the audio clock,
// so the music box keeps playing while hidden, exactly like the real globe.
let rafId = 0;
let frameCount = 0;
// WebGL context-loss state (robustness, day9): the browser can drop the GPU
// context at any time (mobile background pressure, GPU reset, driver crash,
// too many contexts). Without handling, the canvas freezes on the last frame
// with zero feedback and never recovers. We freeze the loop honestly, tell
// the user, and resume cleanly when 'webglcontextrestored' fires.
let contextLost = false;
// day21 (R1-N1) / day25: the resize-coalescing flags are declared HERE —
// above resumeLoop itself AND above the visibilitychange/pageshow/
// context-restored handlers below — so a module evaluation that throws AFTER
// handler registration can never leave a visibilitychange -> resumeLoop ->
// animate() path reading/writing `resizePending` in its temporal dead zone
// (which would mask the real boot error with a TDZ ReferenceError).
// applyResize() itself is a hoisted function declaration in the resize
// section, so it is always defined by the time any of this runs.
let resizePending = false;
let resizeApplies = 0;                 // verification hook: total applies (day21)
// day25: last APPLIED viewport size — lets resumeLoop re-arm ONLY when the
// size actually differs (renderer.setSize unconditionally resets the canvas
// buffer, so a blind re-arm would waste a realloc + buffer clear on every
// tab switch). Seeded from bootVP so a degenerate boot (clamped 1×1) still
// re-arms on the first resume once a real size is available.
let resizeLastW = bootVP.w, resizeLastH = bootVP.h;
function resumeLoop() {
  if (rafId || document.hidden || contextLost) return;
  // day25: re-arm the resize check on resume. A viewport change during the
  // pause (rotation while backgrounded, bfcache restore) does not always
  // re-fire a resize event; if the size now differs from the last applied
  // one, the first frame re-reads and applies it (coalesced + idempotent).
  const vp = viewportSize();
  if (!vp.ok || vp.w !== resizeLastW || vp.h !== resizeLastH) resizePending = true;
  // Flush the hidden-period delta so the first visible frame's dt is small.
  // (THREE.Clock also advances elapsedTime by the gap — a one-frame phase
  // jump in the sine-driven idles, same as before this change; benign.)
  clock.getDelta();
  // reset the fps baseline: the hidden gap would otherwise divide into the
  // first post-resume sample and print a bogus ~0 fps
  fpsFrames = 0; fpsLastMs = performance.now();
  // R1-B2: a reset glide interrupted by the pause would snap home on resume
  // (wall-clock p jumps to ≥1). Re-base it on the current pose so the glide
  // continues smoothly instead.
  if (resetTween) {
    resetTween.t0 = performance.now();
    resetTween.fromPos.copy(camera.position);
    resetTween.fromTarget.copy(controls.target);
  }
  animate();
}
function pauseLoop() {
  if (rafId) { cancelAnimationFrame(rafId); rafId = 0; }
}
// (resizePending / resizeApplies are declared above resumeLoop — day25 moved
// them up so the TDZ can never mask a boot error on the resume path.)
document.addEventListener('visibilitychange', () => {
  if (document.hidden) pauseLoop(); else resumeLoop();
});
// iOS Safari can restore a page from bfcache (back/forward) without firing
// visibilitychange — pageshow re-arms the loop defensively (idempotent:
// resumeLoop no-ops while a frame is already pending). pagehide (fired with
// persisted=true on bfcache entry) guarantees rafId=0 first, so a stale
// pending handle can never block the restore-resume.
window.addEventListener('pagehide', () => pauseLoop());
window.addEventListener('pageshow', () => resumeLoop());

// --- WebGL context loss / restore (robustness) ----------------------------
// The browser can drop the GPU context at any time (mobile background
// pressure, GPU/driver reset, too many live contexts). three.js r169 already
// calls preventDefault on 'webglcontextlost' (which is what makes restoration
// possible) and rebuilds ALL of its GL state — textures, programs, render
// targets, shadow map, info — in its 'webglcontextrestored' handler, so the
// scene recovers by itself. What was missing is the APP side: without this,
// the rAF loop kept rendering into a dead context (silently failing frames,
// frozen canvas, zero feedback). Now: freeze the loop honestly with a visible
// notice, then resume with a clean boot-fade re-entry when restored. AUDIO is
// unaffected either way (notes are pre-scheduled on the audio clock).
const errBanner = document.getElementById('err');
canvas.addEventListener('webglcontextlost', () => {
  contextLost = true;
  pauseLoop();
  errBanner.textContent =
    'GPU context lost — the scene paused to protect it. It resumes automatically ' +
    'if the browser restores the context; otherwise reload the page. (This can ' +
    'also happen if the tab was backgrounded for a long time.)';
  errBanner.classList.add('show');
});
canvas.addEventListener('webglcontextrestored', () => {
  contextLost = false;
  // day14: re-arm the throttled shadow map. Three's internal onContextRestore
  // (registered first, in the renderer ctor) rebuilds the shadowMap object and
  // restores the STALE needsUpdate=false, but the depth render target's GL
  // backing died with the context — without re-arming, shadows would silently
  // vanish after a GPU restore. This listener is registered after three's, so
  // it fires second and wins; the next frame re-renders the depth map.
  markShadowsDirty();
  fadeAnim = 0;                      // re-run the lens-pass boot fade: clean re-entry
  // Only clear OUR notice. If a real error was displayed before the loss (its
  // text is preserved in window.__errs by showErr) or arrives during the loss,
  // re-render that instead of leaving the banner blank — the real error must
  // not silently disappear (R1-B minor).
  const errs = window.__errs || [];
  if (errs.length) {
    // day25: re-render through the banner painter when available, so the
    // suppressed-count line survives a context-loss restore.
    if (window.__errRepaint) window.__errRepaint();
    else { errBanner.textContent = errs.join('\n'); errBanner.classList.add('show'); }
  } else if (errBanner.textContent.startsWith('GPU context lost')) {
    errBanner.textContent = '';
    errBanner.classList.remove('show');
  }
  resumeLoop();                      // no-ops if the tab is hidden; visibilitychange re-arms
});

function animate() {
  rafId = requestAnimationFrame(animate);
  frameCount++;
  // day21: drain a coalesced resize BEFORE anything reads the camera/renderer
  // size this frame, so the first frame after a resize draws at the new size
  if (resizePending) applyResize();
  const dt = Math.min(clock.getDelta(), 0.05);
  const time = clock.elapsedTime;
  // teddy idle: gentle breathing + sway — the hero piece feels alive
  bear.scale.set(1, 1 + Math.sin(time * 1.7) * 0.013, 1);
  bear.rotation.z = Math.sin(time * 0.9) * 0.022;
  bear.rotation.y = -0.12 + Math.sin(time * 0.5) * 0.03;

  // dome wobble spring
  const k = 26, c = 5.5;
  wobble.velX += (-k * wobble.x - c * wobble.velX) * dt;
  wobble.velZ += (-k * wobble.z - c * wobble.velZ) * dt;
  wobble.x += wobble.velX * dt;
  wobble.z += wobble.velZ * dt;
  domeGroup.rotation.x = wobble.x * 0.10;
  domeGroup.rotation.z = wobble.z * 0.10;

  // glitter swirl
  // day26: ease the music-swirl level FIRST — updateGlitter reads musicSwirl
  // for the orbit boost this same frame
  updateMusicSwirl(dt);
  updateGlitter(dt, time);
  glitterMat.uniforms.uTime.value = time;

  // night-sky aurora curtains: drift + ease the day/night fade
  auroraSkyUniforms.uTime.value = time;
  const au = auroraSkyUniforms.uNight;
  au.value += (auroraNightTarget - au.value) * Math.min(1, dt * 2.5);
  // skip the full-screen additive pass entirely once faded out (day mode)
  auroraSky.visible = au.value > 0.003;

  // outdoor snowfall (day12): eases on the SAME target and rate as the
  // aurora, so the two fade in/out together; skipped entirely in day mode
  if (!SNOWOUT_OFF) {
    snowNight += (auroraNightTarget - snowNight) * Math.min(1, dt * 2.5);
    // snap the asymptote so the debug hook reports exact 0/1 (same pattern
    // as smokeLevel, day10) — the visible threshold below is unaffected
    if (snowNight < 0.001) snowNight = 0;
    else if (snowNight > 0.999) snowNight = 1;
    outdoorSnow.mat.uniforms.uTime.value = time;
    outdoorSnow.mat.uniforms.uNight.value = snowNight;
    outdoorSnow.points.visible = snowNight > 0.003;
  }

  // campfire flicker — layered flames, each on its own rhythm
  const flick = 0.85 + 0.15 * Math.sin(time * 13.7) + 0.08 * Math.sin(time * 31.3);
  const flick2 = 0.8 + 0.2 * Math.sin(time * 17.1 + 1.3) + 0.1 * Math.sin(time * 27.7);
  const flick3 = 0.75 + 0.25 * Math.sin(time * 21.3 + 2.1);
  flame.scale.set(0.95 + 0.1 * flick2, flick, 0.95 + 0.1 * flick2);
  flame.rotation.y = time * 0.7;
  flameMid.scale.set(1, 0.9 + 0.2 * flick3, 1);
  flameMid.rotation.y = -time * 1.1;
  flameCore.scale.set(1, 0.85 + 0.3 * Math.sin(time * 25.9), 1);
  tongueGroup.scale.y = 0.9 + 0.14 * Math.sin(time * 9.3 + 0.7);
  tongueGroup.rotation.y = time * 0.55;
  updateFireFx(dt, time);
  updateBellSway(dt);   // after updateFireFx: reads this frame's musicPulse
  // day26: music-box kick on the swirl — note-synced brightness shimmer +
  // point-size swell, written AFTER updateFireFx so musicPulse is this frame's.
  // musicSwirl × musicPulse: 0 at rest (exact base), peak 0.85 + 0.22 = 1.07
  // stays sub-bloom (< 1.25 threshold) — the garland keeps the glow.
  const swirlKick = musicSwirl * musicPulse;
  glitterMat.uniforms.uKick.value = swirlKick;
  glitterMat.uniforms.uBright.value = GLITTER_BRIGHT_BASE + swirlKick * 0.22;
  updateSmoke(dt, time);
  updateGlints(dt, time);
  updateFrost(dt, time);
  updateMagic(dt, time);
  if (State.lightOn) {
    ledLight.intensity = fireVal(1.8, 2.2) * flick;
    ledFire2.intensity = fireVal(0.55, 0.75) * flick2;
    glowMat.opacity = fireVal(0.10, 0.14) + fireVal(0.04, 0.05) * flick;
    poolMat.opacity = fireVal(0.13, 0.17) + fireVal(0.045, 0.055) * flick3;
  }
  // --- camera lens FX: flare fade/occlusion + ghost placement -------------
  if (!FLARE_OFF) {
    const flicker = State.lightOn ? flick : 0;
    const target = State.lightOn && !fireOccluded() ? 1 : 0;
    flareFade += (target - flareFade) * Math.min(1, dt * 7);
    _ndcV.copy(_flameWorld).project(camera);
    const behind = _ndcV.z > 1;               // fire behind the camera
    if (!behind) {
      const fireDist = camera.position.distanceTo(_flameWorld);
      for (const g of flareGhosts) {
        _gvV.set(-g.f * _ndcV.x, -g.f * _ndcV.y, 0.5).unproject(camera);
        _gvV.sub(camera.position).normalize();
        g.sprite.position.copy(camera.position).addScaledVector(_gvV, fireDist * g.t);
      }
    }
    const vis = behind ? 0 : flareFade;
    // FLARE AT MINIMAL per User ("redunce lens flare to just minimal"):
    // glow/streak/ghosts/spikes/anamorphic all cut to ~25-30% — a whisper
    // of optical character, not a showpiece. God rays stay (light shafts,
    // not flare); halation/diffusion stay (film + diffusion, separate asks).
    flareGlow.material.opacity = fireVal(0.07, 0.09) * flicker * vis;
    flareStreak.material.opacity = fireVal(0.06, 0.08) * flicker * vis;
    for (const g of flareGhosts) g.sprite.material.opacity = g.op * flicker * vis;
    // god rays ride the same visibility (occlusion fade + LIGHT toggle)
    if (lensPass) {
      lensPass.uniforms.uGodRays.value = behind ? 0 : flareFade * (State.lightOn ? fireVal(0.45, 0.55) : 0);
      lensPass.uniforms.uSpikes.value = behind ? 0 : flareFade * (State.lightOn ? fireVal(0.06, 0.07) : 0);
      lensPass.uniforms.uFireNDC.value.set(_ndcV.x, _ndcV.y);
    }
  }
  // lens pass: boot fade + metering adaptation + shake zoom pulse
  fadeAnim = Math.min(1, fadeAnim + dt * 1.1);
  expoAnim += (1 - expoAnim) * Math.min(1, dt * 3.2);
  zoomPulse = Math.max(0, zoomPulse - dt * 2.4);
  if (lensPass) {
    const u = lensPass.uniforms;
    u.uTime.value = time;
    u.uFade.value = fadeAnim;
    u.uExposure.value = expoAnim;
    u.uZoomBlur.value = zoomPulse * 0.032;
    u.uAnamorphic.value = State.lightOn ? 0.22 : 0.0;   // minimal per User
  }
  // anamorphic garland streaks breathe with the light
  for (const gs of garlandStreaks) {
    gs.material.opacity = State.lightOn
      ? 0.50 + 0.10 * Math.sin(time * 1.7 + gs.position.x * 3.1)
      : 0;
  }

  // dome shader camera position — copied AFTER updateResetTween()/
  // controls.update() (R1-A4) so the dome's fresnel sees the exact camera
  // of the frame being rendered, not last frame's (was a 1-frame lag,
  // invisible in stills, visible during the 700 ms reset glide).
  updateResetTween();
  controls.update();
  domeUniforms.uCamPos.value.copy(camera.position);
  renderer.info.reset();
  if (composer) composer.render();
  else renderer.render(scene, camera);

  // fps + progress (wall-clock: clamped dt would underreport below 20fps)
  fpsFrames++;
  const nowMs = performance.now();
  if (nowMs - fpsLastMs >= 500) {
    fpsEl.textContent = `${Math.round(fpsFrames * 1000 / (nowMs - fpsLastMs))} fps · ${renderer.info.render.calls} calls`;
    fpsLastMs = nowMs; fpsFrames = 0;
  }
  UI.tickProgress();
}

// ---------------------------------------------------------------------------
// Resize
// ---------------------------------------------------------------------------
// --- resize coalescing (day21, performance) --------------------------------
// A window drag (or a mobile URL-bar show/hide burst) fires resize events
// every frame; each one used to synchronously reallocate the drawing buffer,
// the composer's MSAA HalfFloat targets and the bloom mip chain — visible
// jank on 4K/retina displays. Now an event only raises a flag and the
// animate loop drains it: at most ONE apply per rendered frame, reading
// innerWidth/devicePixelRatio at apply time. The applied end-state is
// identical to the old handler; only intermediate reallocations are skipped.
// While the loop is paused (hidden tab / lost context) the flag simply waits
// for the next frame — a resize during a pause is applied on resume before
// the first rendered frame, so no work is lost. (`resizePending` /
// `resizeApplies` are declared above resumeLoop — day25 moved them up from
// the visibilitychange-handler site — so the TDZ can never mask a boot error
// on ANY resume path; do not re-declare here.)
function applyResize() {
  // day25: degenerate-viewport guard — a 0×0 / NaN read (embedded webview
  // mid-layout, hidden prerender, orientation glitch) must NEVER reach the
  // projection matrix or the GL targets. Keep the last good size and leave
  // resizePending set so the next frame retries; the real resize applies
  // then. Identical end state for every usable viewport.
  const vp = viewportSize();
  if (!vp.ok) return;
  camera.aspect = vp.w / vp.h;
  camera.updateProjectionMatrix();
  // re-read devicePixelRatio (browser zoom / monitor moves change it)
  const pr = Math.min(window.devicePixelRatio || 1, IS_MOBILE ? 1.5 : 2);
  renderer.setPixelRatio(pr);
  renderer.setSize(vp.w, vp.h);
  glitterMat.uniforms.uPixelRatio.value = pr;
  outdoorSnow.mat.uniforms.uPixelRatio.value = pr;
  if (composer) {
    composer.setPixelRatio(pr);
    composer.setSize(vp.w, vp.h);
    applyBloomScale();
  }
  // day25: commit the coalescing bookkeeping LAST (R2 NIT) — if any sizing
  // step above throws, resizeLast stays stale so the resume/boot re-arm
  // retries instead of stranding the canvas at a half-applied size.
  resizePending = false;
  resizeApplies++;
  resizeLastW = vp.w; resizeLastH = vp.h;   // day25: remember for the resume re-arm check
}
window.addEventListener('resize', () => { resizePending = true; });

// ---------------------------------------------------------------------------
// Boot
// ---------------------------------------------------------------------------
// fast-forward the sim if requested (?ff=sec)
if (Q.has('ff')) {
  const ff = Math.min(60, parseFloat(param('ff', '0')) || 0);
  const step = 1 / 30;
  for (let t = 0; t < ff; t += step) updateGlitter(step, t);
}

UI.init();
if (param('hdr', '0') === '1') setHdr(true);   // ?hdr=1 — HDR mode for device testing

// Default state: night ambience + LIGHT on (instant — no browser policy on
// visuals). MUSIC is OFF by default: flipping it on is a click/keypress, so
// the AudioContext is created inside the gesture and the cycle starts
// immediately — no autoplay fight, no pending state.
setNight(ENV.night);
setLight(true);
State.musicOn = false;
syncSwitchUI();
updateHint();

// Boot-while-hidden guard: if the page loads in a background tab, don't run
// even one frame — the visibilitychange/pageshow handlers start the loop on
// first show (resumeLoop is idempotent).
// day25: a VISIBLE page that boots on a degenerate viewport (0×0 webview
// mid-layout) arms the resize flag so the first frame retries until a real
// size arrives — the clamped 1×1 boot size is never committed as final.
if (!bootVP.ok) resizePending = true;
if (!document.hidden) animate();

// Live OS preference changes (day7): if the user flips "reduce motion" while
// the page is open, follow it — stop auto-rotate when it turns on, restore
// it when it turns off (unless ?cam pinned the camera). A manual Spin click
// sets spinUserOverride, which absorbs the NEXT OS event (the user's choice
// stands until they express a new one); the flag then clears.
const onRmChange = (e) => {
  REDUCED_MOTION = e.matches;
  if (e.matches) {
    // Kill any in-flight vestibular FX at once (R1-A): someone who just asked
    // for less motion should not wait out a ~0.4 s zoom-blur / wobble ring-down.
    zoomPulse = 0;
    wobble.x = 0; wobble.z = 0; wobble.velX = 0; wobble.velZ = 0;
  }
  if (spinUserOverride) {
    spinUserOverride = false;   // absorbed this event; later flips apply normally
  } else if (!Q.has('cam')) {
    controls.autoRotate = !REDUCED_MOTION;
    const spinBtn = document.getElementById('btn-spin');
    if (spinBtn) spinBtn.classList.toggle('on', controls.autoRotate);
  }
};
if (rmQuery.addEventListener) rmQuery.addEventListener('change', onRmChange);
else if (rmQuery.addListener) rmQuery.addListener(onRmChange);   // legacy Safari

// debug / verification hook
window.__mirror = {
  booted: true,
  version: 'day30',
  glbStatus,
  isMobile: IS_MOBILE, lite: LITE,
  scene, renderer, camera, controls,
  state: State,
  music: Music,
  glitter,
  shake: shakeGlobe,
  setSwitch, setNight, setLightToggle, setMusicToggle, setHdr,
  resetView,
  get resetTweenActive() { return !!resetTween; },
  homeView: HOME,
  songs: SONGS,
  dome, baseGroup, interior, deco,
  auroraSky, auroraSkyUniforms,
  lensPass, bloomPass, garlandStreaks,
  get composer() { return composer; },
  get musicPulse() { return musicPulse; },
  get frameCount() { return frameCount; },
  get reducedMotion() { return REDUCED_MOTION; },
  get contextLost() { return contextLost; },
  get smokeLevel() { return smokeLevel; },
  smokeWisps,
  glints,
  get glintLevel() { return glintLevel; },
  get glintKick() { return glintKickUsed; },   // day30: the musicPulse the last updateGlints saw (latched beside the material writes; under ?noglint=1 the kick term is never applied to material)
  frost,
  get frostLevel() { return frostLevel; },
  setFrostPeak: (v) => { frostPeak = !!v; },
  bells,
  get bellSway() { return bellSway; },
  // day26: music-reactive swirl probes
  get musicSwirl() { return musicSwirl; },
  get glitterKick() { return glitterMat.uniforms.uKick.value; },
  get glitterBright() { return glitterMat.uniforms.uBright.value; },
  setBellPhase: (v) => {
    const n = v === null || v === undefined ? null : +v;
    bellPhasePin = (n !== null && Number.isFinite(n)) ? n : null;  // NaN-safe: a bad pin must never poison the rotation
  },
  setGlintPeak: (v) => { glintPeak = !!v; },
  outdoorSnow,
  get snowNight() { return snowNight; },
  get zoomPulse() { return zoomPulse; },
  get wobble() { return wobble; },
  get shakeCount() { return shakeCount; },   // day29: deterministic tap-registered gate
  get resizePending() { return resizePending; },
  get resizeApplies() { return resizeApplies; },
  pauseLoop, resumeLoop,
  setZoomPulse: (v) => { zoomPulse = v; },
};
document.getElementById('boot').classList.add('done');
// a slow boot can leave the watchdog banner up; clear it once we're alive
const errEl = document.getElementById('err');
if (errEl.textContent.includes('BOOT WATCHDOG')) {
  errEl.classList.remove('show');
  // Also drop the stale entry from __errs (R2-LOW): the context-loss restore
  // path re-renders __errs, and a resolved watchdog message must not resurface.
  // day25: decrement __errCount by what we remove so the suppressed-count line
  // (errCount - errs.length) stays honest, then re-render via the painter.
  if (Array.isArray(window.__errs)) {
    const before = window.__errs.length;
    window.__errs = window.__errs.filter((m) => !String(m).includes('BOOT WATCHDOG'));
    const removed = before - window.__errs.length;
    if (removed && typeof window.__errCount === 'number')
      window.__errCount = Math.max(0, window.__errCount - removed);
    if (window.__errRepaint) window.__errRepaint();
    else errEl.textContent = window.__errs.join('\n');
  }
}