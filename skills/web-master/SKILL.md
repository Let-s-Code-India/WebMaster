---
name: web-master
description: Orchestrates professional website and web-app work end to end. Probes the environment to choose a Lite, Standard or Pro level, selects the right specialist wm-* skills (design, colour, typography, motion, WebGL, SVG and code-made imagery and video, frontend, backend, database, auth, payments, hosting cost, security, testing, CI/CD, legal and launch), runs a build-measure-fix loop and a release gate. Use first for any request to build, redesign, animate, improve or ship a website, landing page, portfolio, store, dashboard or web app, especially when it must look custom instead of AI-generated, include original imagery or video, or be production ready.
---

# Web Master

**Paths.** Every path here starts from this skill's own folder (the one holding `SKILL.md`), and `../<skill-name>/` is a neighbouring skill. Run a script by its full path while staying in the user's project folder, so output lands in the project. If a neighbouring skill is not installed, say so instead of guessing another location.

Web Master is a pack of 25 specialist skills plus this orchestrator. Knowledge depth is weighted roughly 60% frontend (design, motion, media, UI engineering), 30% backend and infrastructure, 10% planning and shipping. Every specialist also works alone; this skill decides which ones to load and enforces the loop that makes the result good.

## Operating rules (apply to every task)

1. **Probe before planning.** Learn what this environment can do (Step 0). Never promise renders, screenshots or builds the environment cannot run.
2. **Decide, do not interrogate.** Ask the user only when a missing fact blocks the work. Otherwise choose a sensible default, record it in `ASSUMPTIONS.md`, and keep moving. At most one short batch of questions per task.
3. **Visual first.** A page made only of headings, paragraphs and cards is a failure. Every section gets a visual idea: original SVG illustration, rendered PNG/WebP, code-made video loop, real photo slot, data graphic. Plan assets before layout (`wm-discovery-and-prd`, `wm-svg-and-image-pipeline`).
4. **Measure, then look.** Use scripts to measure text fit, contrast, overflow, motion cost, video weight and page audits. Open an image only when a measurement flags a problem or for the final review. Images cost many tokens; numbers cost few.
5. **Never invent facts.** Package versions, API shapes, prices, quotas, legal rules, testimonials, statistics and client logos are verified, supplied by the user, or left as clearly marked slots. Volatile facts get a source and a date.
6. **Positive defaults.** Every "avoid X" in the pack is paired with "use Y instead". When a rule blocks you, apply its replacement, do not improvise a different cliche.
7. **Follow the precedence order** in `references/conflict-precedence.md` when two sources disagree (safety and law first, then client brand, then the pack rules, then databases, then defaults).
8. **Build in verified slices.** Ship a thin vertical slice that runs, measure it, then extend. Never write a large unrun codebase.
9. **No "done" without evidence.** Run the gate in `wm-legal-and-launch` and show its report. State what was verified, what was assumed and what could not be checked.
10. **Be honest about limits.** If the level is Lite, say what Pro would add. If time or effort settings limit quality, say so plainly.

## Step 0: probe and choose a level

Stay in the user's project folder and run the probe by its full path (this skill's folder, then `scripts/capability_probe.py`):

```
python3 <this skill folder>/scripts/capability_probe.py --bench --human
```

`scripts/capability_probe.py` reports tools (node, python, ffmpeg, browsers), CPU and memory, and benchmarks frame capture plus encoding so video jobs are sized from measurement, not guesses. If you cannot run code at all, list the tools you do have and treat the level as minimal. Read `references/capability-levels.md` for what each level means and the exact time and effort message to give the user.

| Level | Typical environment | What to deliver |
|---|---|---|
| minimal | no code execution or no browser | Code-only work: HTML/CSS/SVG/JS, CSS animation, written specs. No renders or screenshots. State this. |
| lite | chat sandbox with a browser and ffmpeg but small compute | Full sites, SVG to PNG, short code-made clips (about 5 to 15 s), measured QA, chunked renders |
| standard | multi-core machine with tools | Longer or sharper clips, full responsive QA matrix, WebGL scenes with capture |
| pro | Claude Code or similar on a strong machine | Everything, plus long renders, heavier 3D, full test and CI setup |

Tell the user once, briefly: best results need the highest effort setting and some extra time, and quote the benchmark-based estimate for any render.

## Step 1: classify the request and load skills

Load only what the task needs. Read each chosen skill's `SKILL.md` fully before acting. Open `../<skill-name>/SKILL.md`. When installed as a plugin the same skill is also listed as `web-master:<skill-name>`. If it is not installed, say which specialist is missing.

| Request | Load, in this order |
|---|---|
| New marketing, brand or portfolio site | `wm-discovery-and-prd`, `wm-design-direction`, `wm-color-and-themes`, `wm-typography`, `wm-layout-and-composition`, `wm-svg-and-image-pipeline`, `wm-ui-interaction-rules`, `wm-frontend-architecture`, `wm-performance-a11y-seo`, `wm-testing-and-visual-qa`, `wm-legal-and-launch` |
| Animation-rich or immersive showcase | above, plus `wm-animation-foundations`, `wm-scroll-and-motion-choreography`, `wm-animation-debugging`, and `wm-webgl-and-3d` or `wm-code-video` / `wm-video-on-the-web` as needed |
| E-commerce store | `wm-discovery-and-prd`, `wm-design-direction`, `wm-ui-interaction-rules`, `wm-frontend-architecture`, `wm-backend-api-design`, `wm-database-and-data-modeling`, `wm-auth-and-identity`, `wm-payments-and-commerce`, `wm-security-hardening`, `wm-hosting-infra-and-cost`, `wm-legal-and-launch` |
| SaaS or dashboard app | `wm-discovery-and-prd`, `wm-frontend-architecture`, `wm-ui-interaction-rules`, `wm-backend-api-design`, `wm-database-and-data-modeling`, `wm-auth-and-identity`, `wm-security-hardening`, `wm-testing-and-visual-qa`, `wm-git-and-ci-cd` |
| Blog, docs or content site | `wm-discovery-and-prd`, `wm-typography`, `wm-layout-and-composition`, `wm-performance-a11y-seo`, `wm-services-and-integrations`, `wm-legal-and-launch` |
| Redesign or "make it look professional" | `wm-design-direction` (run `../wm-design-direction/scripts/slop_scan.py` first), `wm-color-and-themes`, `wm-typography`, `wm-layout-and-composition`, `wm-svg-and-image-pipeline` |
| Add video or animated imagery | `wm-code-video`, `wm-video-on-the-web`, `wm-svg-and-image-pipeline`, `wm-animation-foundations` |
| Animation looks janky or glitches | `wm-animation-debugging`, `wm-animation-foundations`, `wm-scroll-and-motion-choreography` |
| Colours look cheap or "AI" | `wm-color-and-themes`, `wm-design-direction` |
| Backend, API, database or auth only | `wm-backend-api-design`, `wm-database-and-data-modeling`, `wm-auth-and-identity`, `wm-security-hardening` |
| Which host, which database, what will it cost | `wm-hosting-infra-and-cost`, `wm-services-and-integrations` |
| Pre-launch review | `wm-testing-and-visual-qa`, `wm-performance-a11y-seo`, `wm-security-hardening`, `wm-legal-and-launch` |
| Analyse a reference site for ideas | `wm-design-direction` (reference study section), `wm-testing-and-visual-qa` |

Combine rows when the request spans several. If nothing fits, use `wm-discovery-and-prd` and decide from its output.

## Long jobs: always in batches

Start by running `scripts/checkpoint.py status`. Split anything long into small pieces, record each as it is finished, and continue from the record after any stop. Read `references/batching.md`.

## Heavy jobs: Kaggle (optional)

For long or high-resolution video, voice-over, image batches or heavy tests, read `references/kaggle.md` and offer it once. Without Kaggle, continue locally.

## Step 2: plan in writing, briefly

Create the spec pack described in `wm-discovery-and-prd` (PRD, design direction, tech stack, data model, flows, asset plan, task list, assumptions). Small tasks need only the asset plan, design direction and assumptions. Planning exists to prevent rework, so keep it proportional.

## Step 3: build loop

Repeat for each slice until the acceptance checks pass:

1. **Build** the smallest runnable slice.
2. **Run** it (dev server or static file) and capture evidence: lint, build, tests.
3. **Measure** with the relevant scripts: `../wm-design-direction/scripts/slop_scan.py`, `../wm-animation-foundations/scripts/motion_lint.py`, `../wm-svg-and-image-pipeline/scripts/svg_fit_check.py`, `../wm-testing-and-visual-qa/scripts/viewport_shots.py`, `../wm-performance-a11y-seo/scripts/page_audit.py`, `../wm-video-on-the-web/scripts/video_audit.py`.
4. **Fix** what the measurements flag. Stop a loop after three failed attempts at the same issue: change approach, simplify, or tell the user.
5. **Record** decisions in `WM_STATE.md` (goal, done, next, decisions) so work survives context resets.

Details on loop design, builder/reviewer passes and recovery are in `references/agent-operating-protocol.md`.

## Step 4: gate and hand-off

Run `../wm-legal-and-launch/scripts/ship_check.py` on the project and attach `RELEASE_REPORT.md`. Deliver: the project files, the report, a README with run/build/deploy commands and environment variables, the asset sources, and an honest list of remaining manual checks. Never deliver a "complete" site whose report is BLOCKED.

## The 25 specialists

| Layer | Skills |
|---|---|
| Plan and decide | `wm-discovery-and-prd` |
| Frontend design | `wm-design-direction`, `wm-color-and-themes`, `wm-typography`, `wm-layout-and-composition`, `wm-ui-interaction-rules` |
| Motion | `wm-animation-foundations`, `wm-scroll-and-motion-choreography`, `wm-animation-debugging`, `wm-webgl-and-3d` |
| Media | `wm-svg-and-image-pipeline`, `wm-code-video`, `wm-video-on-the-web` |
| Frontend engineering | `wm-frontend-architecture`, `wm-performance-a11y-seo` |
| Backend and infrastructure | `wm-backend-api-design`, `wm-database-and-data-modeling`, `wm-auth-and-identity`, `wm-payments-and-commerce`, `wm-hosting-infra-and-cost`, `wm-security-hardening`, `wm-services-and-integrations` |
| Ship | `wm-testing-and-visual-qa`, `wm-git-and-ci-cd`, `wm-legal-and-launch` |

## Script map

The one address for every script in the pack.

| Address | What it does |
|---|---|
| `scripts/checkpoint.py` | Record progress so long work can continue after a stop |
| `scripts/video_batch.py` | Render a long video in parts and join them |
| `scripts/kaggle_job.py` | Pack a video, voice-over, image or test job into a Kaggle notebook |
| `scripts/capability_probe.py` | Web Master capability probe (Python 3.8+, standard library only) |
| `../wm-animation-debugging/scripts/frame_probe.py` | Measure animation smoothness and layout stability of a page while it runs (and optionally scrolls) |
| `../wm-animation-foundations/scripts/motion_lint.py` | Static lint for animation performance and safety problems (CSS, JS, TS, JSX, TSX, Vue, Svelte, Astro, HTML) |
| `../wm-code-video/scripts/contact_sheet.py` | Make ONE image from N evenly spaced frames of a video, so a whole clip can be reviewed with a single look |
| `../wm-code-video/scripts/render_video.py` | Render a web page to video deterministically: seek to time t, screenshot, repeat, then encode |
| `../wm-color-and-themes/scripts/build_palettes.py` | Rebuild the colour skill's palette file (for maintainers) |
| `../wm-color-and-themes/scripts/contrast.py` | WCAG 2.x contrast checker |
| `../wm-color-and-themes/scripts/oklch_tools.py` | OKLab/OKLCH + WCAG helpers |
| `../wm-color-and-themes/scripts/palette_gen.py` | Generate a verified light+dark theme from a few seeds, in OKLCH space (stdlib only) |
| `../wm-design-direction/scripts/slop_scan.py` | Scan a web project for generic "AI-built website" tells and for text-only pages |
| `../wm-frontend-architecture/scripts/verify_deps.py` | Verify that dependencies are real, current, maintained and safe to adopt (npm registry; standard library only) |
| `../wm-git-and-ci-cd/scripts/pin_actions.py` | Pin GitHub Actions to immutable commit SHAs (standard library only; uses the GitHub API) |
| `../wm-hosting-infra-and-cost/scripts/cost_estimate.py` | Turn VERIFIED pricing into a monthly cost estimate with low/expected/high scenarios |
| `../wm-legal-and-launch/scripts/legal_fill.py` | List and fill [[PLACEHOLDER]] slots in legal and policy templates (standard library only) |
| `../wm-legal-and-launch/scripts/ship_check.py` | Release gate for a web project: automated pre-launch checks and a RELEASE_REPORT.md |
| `../wm-performance-a11y-seo/scripts/page_audit.py` | Rendered-DOM audit for SEO, accessibility basics and performance hints (heuristic, not a Lighthouse replacement) |
| `../wm-security-hardening/scripts/findings_report.py` | Turn machine-readable security findings into a verified report, enforcing finder/verifier separation (standard library only) |
| `../wm-security-hardening/scripts/headers_check.py` | Check security headers and cookie flags of a running site (standard library only) |
| `../wm-security-hardening/scripts/secret_scan.py` | Find committed secrets in a project tree and, optionally, in git history (standard library only) |
| `../wm-svg-and-image-pipeline/scripts/embed_font.py` | Embed WOFF2 fonts into an SVG as base64 @font-face so text renders identically everywhere (browsers, renderers, email) |
| `../wm-svg-and-image-pipeline/scripts/generate_art.py` | Generate original, palette-driven SVG artwork from a seed (no dependencies, deterministic) |
| `../wm-svg-and-image-pipeline/scripts/make_responsive.py` | Create responsive image variants, a tiny blur-up placeholder and ready-to-paste <picture> markup (needs Pillow) |
| `../wm-svg-and-image-pipeline/scripts/render_svg.py` | Render an SVG to PNG (or WebP/JPEG) with a real browser so fonts, filters and masks match what users see |
| `../wm-svg-and-image-pipeline/scripts/svg_fit_check.py` | Measure text in an SVG inside a real browser and report overflow, margin violations and overlaps |
| `../wm-testing-and-visual-qa/scripts/viewport_shots.py` | Responsive QA by measurement first, pictures second |
| `../wm-testing-and-visual-qa/scripts/visual_diff.py` | Compare two screenshots numerically so you only look at an image when something really changed (Pillow) |
| `../wm-video-on-the-web/scripts/play_check.py` | Check that <video> elements on a page really play (or correctly stay paused) in a browser |
| `../wm-video-on-the-web/scripts/video_audit.py` | Audit a video file for web delivery (hero loops, background video, short product clips) |

## References

- `references/agent-operating-protocol.md`: how coding agents work, loop and prompt engineering, state files, stop rules, recovery.
- `references/capability-levels.md`: levels, time and effort messaging, sizing video from the benchmark.
- `references/ai-failure-modes.md`: how AI-built sites fail (design, motion, engineering, process) and the fix for each.
- `references/conflict-precedence.md`: what wins when sources disagree, with worked examples.
- `references/batching.md`: splitting long work and resuming it.
- `references/kaggle.md`: optional free compute on Kaggle, voice-over, handing files back.
- `references/token-economy.md`: getting the most quality per token.
