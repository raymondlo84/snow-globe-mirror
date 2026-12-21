# Recipe — Building a faithful real-time 3D product replica

A knowledge-transfer package distilled from **`snow-globe-mirror`**: a faithful,
real-time three.js replica of a retail product (the Glitzhome 7.75″ H lighted
musical snowman water globe, Model #2040300004) built from a single product
photo + listing, then improved over dozens of verified, day-versioned rounds.

## The result, in one image

![One product photo → a living, interactive 3D replica](photo-to-replica.png)

*The whole project in a single frame: the Home Depot listing photo (left) and
the real-time three.js replica (right), rendered at a comparable scale. Every
file in this folder is the path from the left panel to the right panel.*

**Who this is for:** an engineer (or an AI agent) who wants to build the same
class of thing — a browser, real-time 3D replica of a physical product, with
lighting, lens effects, music, headless verification, and a daily
self-improvement loop.

## What's in this folder

| File | What it gives you |
|---|---|
| [`CORE-SKILLS.md`](CORE-SKILLS.md) | Every core skill/capability needed, grouped by domain, each with *where it's used in this build* and *why it matters* (the trap that catches you). A curriculum. |
| [`LESSONS.md`](LESSONS.md) | The hard-won lessons, organized by domain — the mistakes, root causes, and fixes that took real iterations to learn. A reference you read when you hit a problem. |
| [`BUILD-GUIDE.md`](BUILD-GUIDE.md) | The step-by-step recipe: how this project was actually built, phase by phase, from product photo to published daily-improving demo. |

**How to use it:** read in order the first time — CORE-SKILLS (what you need)
→ BUILD-GUIDE (how to build it) → LESSONS (what to avoid). After that, use
LESSONS.md as a lookup when something bites you.

## The source project

- **Code (public):** `github.com/raymondlo84/snow-globe-mirror`
- **Live demo:** `raymondlo84.github.io/snow-globe-mirror`
- **The product replicated:** Glitzhome 7.75″ H Christmas Resin Lighted Musical
  Snowflakes Snowman Waterglobe — Model #2040300004, Home Depot Internet
  #337332485, EAN 6926783220432.

## A note on the agent skills

This build was produced with an AI agent (Hermes) that carries two deep
procedural skills: **`xmas-snow-globe`** (the three.js snow-globe builder —
techniques §1–14: glass-dome tuning, anti-blowout lighting laws, GLB import
sweeps, lens FX, banding forensics, HDR/P3 output, fidelity comparison) and
**`headless-visual-verification`** (the verification ladder + ~30 headless
pitfalls + gallery QA). Those skills hold even deeper, code-level recipes — but
they live in the agent's skill store, **not** in this public repo. This folder
is therefore written to be **self-contained**; the skills are referenced only
as "go deeper" pointers.

## State captured

Written at **day3 (December 2026)**. All values reflect the shipped state. If
you fork and change something, update this folder in the **same commit** as the
code (the project's same-commit discipline — docs and screenshots must never
lag the code).