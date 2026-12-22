# WebMaster

![WebMaster: an agent skill pack for building professional websites](docs/images/hero.png)

**WebMaster is a pack of 25 specialist skills and one router for AI coding agents.** It teaches an agent to plan, design, animate, build, secure, test and launch websites and web apps, and to prove each step with measurements instead of claims.

The pack is written for agents (Claude and any agent that reads `SKILL.md` files) and for the developers who direct them. Everything is in English. Every skill works alone, so you can install the whole pack or just the one you need.

## Why it exists

Websites built quickly by AI agents fail in predictable ways. WebMaster targets each failure with a skill, a rule and, where possible, a script that measures it.

| What goes wrong | What WebMaster does |
|---|---|
| Pages look generated: centred hero, gradient, three equal cards, default fonts | Design thesis, replacement rules for every cliche, tested palettes and font pairings, `slop_scan.py` |
| Pages are text only | An asset plan for every section; original SVG art, rendered images and code-made video are part of the normal build |
| Colours look cheap, contrast fails | OKLCH palettes with tinted neutrals, light and dark tokens, every text pair contrast-checked |
| Animation janks, flashes and breaks | Rules for safe properties, a catalogue of about fifty glitches, `motion_lint.py`, `frame_probe.py` |
| Packages and APIs are invented or stale | `verify_deps.py` checks the registry before anything is installed |
| Security is skipped | Hardened defaults, secret scanning including git history, header checks, an audit protocol with independent verification |
| "Done" means "I wrote it" | A release gate (`ship_check.py`) and a rule that completion needs evidence |
| Prices and quotas come from memory | A three-step cost method: shortlist, verify live with sources and dates, compute with `cost_estimate.py` |

## How it works

![The WebMaster build loop: probe, plan, build a slice, measure, fix, gate](docs/images/workflow.png)

1. **Probe.** `capability_probe.py` detects tools, CPU and memory and benchmarks frame rendering, so jobs such as video are sized from measurement.
2. **Plan.** A short spec pack with an asset plan, motion plan and acceptance criteria. Questions are rare and come with defaults.
3. **Build a slice, measure, fix.** Scripts report overflow, contrast, motion cost, video weight, headers, secrets and more. Images are opened only when a measurement flags a problem.
4. **Gate.** `ship_check.py` writes `RELEASE_REPORT.md` with a verdict of BLOCKED, READY WITH WARNINGS or READY, plus the manual checks automation cannot prove.

### Levels

![Four capability levels: minimal, lite, standard, pro](docs/images/levels.png)

The level comes from the probe, not from the product name. A chat sandbox typically lands on lite and still produces full sites, original imagery and short code-made video loops. A developer machine lands on pro and adds long renders, heavier 3D and the full test matrix. The design quality bar is the same at every level; only the render budget changes. For the best results, use the highest effort setting your tool offers and allow time for renders and checks.

## The pack

![The router and 25 specialists grouped by layer, with the 60/30/10 knowledge weighting](docs/images/architecture.png)

Depth is weighted about 60 percent frontend (design, motion, media, UI engineering), 30 percent backend and infrastructure, and 10 percent planning and shipping.

| Skill | Layer | What it provides |
|---|---|---|
| `web-master` | Router | Probes the environment, picks a level, routes to specialists, runs the build loop and the release gate |
| `wm-animation-debugging` | Motion | A catalogue of about fifty glitches with fixes, `frame_probe.py` for frame times and layout shift |
| `wm-animation-foundations` | Motion | Rendering pipeline, safe properties, motion tokens, tested recipes, `motion_lint.py` |
| `wm-auth-and-identity` | Backend | Sessions, scrypt hashing, hashed tokens, reset flows, authorisation rules |
| `wm-backend-api-design` | Backend | API conventions, tested helpers (errors, cursors, CORS, rate limit), validated OpenAPI starter |
| `wm-code-video` | Media | Deterministic scenes to video, resumable renderer, sizing from a measured benchmark |
| `wm-color-and-themes` | Frontend design | OKLCH palette generator, 15 verified themes, contrast tools, dark mode rules |
| `wm-database-and-data-modeling` | Backend | Schema design, row-level security, migrations, tested PostgreSQL patterns |
| `wm-design-direction` | Frontend design | Design thesis, anti-generic rules with replacements, copy integrity, safe reference study, `slop_scan.py` |
| `wm-discovery-and-prd` | Plan | Brief with defaults, PRD and spec pack, asset plan, motion plan, acceptance criteria |
| `wm-frontend-architecture` | Frontend engineering | Stack choice, feature-based structure, state and data, `verify_deps.py` against invented packages |
| `wm-git-and-ci-cd` | Ship | Repository hygiene, hardened CI workflow, SHA pinning tool, agent instructions |
| `wm-hosting-infra-and-cost` | Backend | Shortlist, verify live, estimate: catalogue, cost estimator, Kaggle, Colab and LLM cost guide |
| `wm-layout-and-composition` | Frontend design | Spacing and grids, layouts from content shape, hero patterns, responsive strategy |
| `wm-legal-and-launch` | Ship | Policy templates and fill tool, release gate with `RELEASE_REPORT.md`, launch checklist |
| `wm-payments-and-commerce` | Backend | Integer money, tax split, order state machine, idempotent webhooks, India specifics |
| `wm-performance-a11y-seo` | Frontend engineering | Core Web Vitals playbook, WCAG 2.2 AA, technical SEO, `page_audit.py` |
| `wm-scroll-and-motion-choreography` | Motion | Scroll-driven CSS, GSAP and Lenis recipes, pinned and horizontal sections, page transitions |
| `wm-security-hardening` | Backend | Baseline checklist, CSP and SSRF helpers, secret and header scanners, audit protocol |
| `wm-services-and-integrations` | Backend | Hardened form handler, email deliverability, analytics and consent, vendor rubric |
| `wm-svg-and-image-pipeline` | Media | Seeded palette-driven art generator, measured text fit, SVG to PNG/WebP, responsive images |
| `wm-testing-and-visual-qa` | Ship | Multi-viewport measurement, screenshot diff, Playwright templates, test strategy |
| `wm-typography` | Frontend design | Font pairings from personality, fluid scales, loading without layout shift, Devanagari support |
| `wm-ui-interaction-rules` | Frontend design | Button hierarchy, the five states, forms, dialogs, about thirty UI patterns |
| `wm-video-on-the-web` | Media | Background-video markup and helper, encoding recipes, autoplay and accessibility, audits |
| `wm-webgl-and-3d` | Motion | Shader background and three.js helpers, budgets, fallbacks, black-screen checklist |

## Measured, not guessed

![Frame rate, janky frames and layout shift for a layout animation versus a transform animation, plus loop seam and test counts](docs/images/measured.png)

The same motion implemented with layout properties and a large blur ran at about 18 fps with most frames janky and a layout shift above 1, while the transform and opacity version ran at 60 fps with none. The scripts in this repository exist so an agent can see that difference instead of guessing. Headless numbers are relative, so they are used for before and after comparisons on the same machine.

### Original by default

![A generic generated layout beside a layout designed from content with generated art](docs/images/anti-generic.png)

![Fifteen verified palettes with light and dark tokens](docs/images/palettes.png)

All images in this README were produced with the pack's own pipeline (`tools/build_readme_images.py`): seeded art from `generate_art.py`, palettes from `palettes.json`, fonts embedded in the SVG sources, and every text block measured with `svg_fit_check.py` before rendering.

## Install

Get the pack: `git clone https://github.com/Let-s-Code-India/WebMaster.git`

**Claude (web or desktop app).** Build upload-ready zips with `python3 tools/package.py` (creates `dist/skills/<skill>.zip`, each with the skill folder at the zip root), then upload the zips you want in the app's skills settings and enable them. Menu names change between app versions; check the current help article for custom skills. Upload `web-master` plus the specialists you want, or only a single specialist.

**Claude Code.** Copy the skill folders you want into `~/.claude/skills/` (personal) or `.claude/skills/` in a project (shared with the team):

```
cp -r skills/* ~/.claude/skills/            # everything
cp -r skills/wm-color-and-themes ~/.claude/skills/   # just one
```

**Other agents.** The skills follow the open Agent Skills format (a folder with a `SKILL.md` that has `name` and `description` front matter, plus optional `references/`, `scripts/`, `assets/`). Place the folders where your agent loads skills, or point the agent at the `SKILL.md` you need. Scripts are plain Python 3 and Node and run in any agent that can execute commands.

## Use it

Start with the router for whole projects, or name a specialist for a focused job:

```
Use the web-master skill to build a site for a small harbour bookkeeping firm: original art, one hero loop, no stock look.
Use wm-color-and-themes to fix the colours of this page and verify contrast.
Use wm-animation-debugging: the hero flashes on load and janks on scroll.
Use wm-hosting-infra-and-cost to compare hosting for 30,000 monthly visitors and give sourced prices.
Use wm-legal-and-launch to run the release gate and tell me what blocks launch.
```

## Tooling

Requirements: Python 3.9+. Optional: Node 18+, Playwright with Chromium, ffmpeg, Pillow. Scripts print `--help` and use exit codes so agents and CI can gate on them. 28 scripts and helper modules ship in the pack, among them:

| Script | Purpose |
|---|---|
| `web-master/scripts/capability_probe.py` | Environment level and a render benchmark |
| `wm-color-and-themes/scripts/palette_gen.py`, `contrast.py` | Verified palettes and WCAG contrast |
| `wm-design-direction/scripts/slop_scan.py` | Finds generic-AI tells and text-only pages |
| `wm-animation-foundations/scripts/motion_lint.py` | Layout animation, missing reduced motion, leaks |
| `wm-animation-debugging/scripts/frame_probe.py` | Frame times, long tasks, layout shift under CPU throttling |
| `wm-svg-and-image-pipeline/scripts/*` | Art generator, SVG renderer, fit checker, font embedder, responsive images |
| `wm-code-video/scripts/render_video.py` | Resumable deterministic video rendering and encoding |
| `wm-video-on-the-web/scripts/video_audit.py`, `play_check.py` | Static and playback checks for video |
| `wm-frontend-architecture/scripts/verify_deps.py` | Invented, deprecated, new or risky npm packages |
| `wm-hosting-infra-and-cost/scripts/cost_estimate.py` | Cost arithmetic with stale and unsourced detection |
| `wm-security-hardening/scripts/*` | Secret scan with history, header check, verified findings report |
| `wm-testing-and-visual-qa/scripts/*` | Multi-viewport measurement, screenshot diff |
| `wm-performance-a11y-seo/scripts/page_audit.py` | Rendered-page SEO, accessibility and performance audit |
| `wm-git-and-ci-cd/scripts/pin_actions.py` | Pins GitHub Actions to commit SHAs |
| `wm-legal-and-launch/scripts/ship_check.py`, `legal_fill.py` | Release gate and legal template filling |

Node helper modules (tested) cover API errors and cursors, auth primitives, commerce money and webhooks, security headers and SSRF checks, and a hardened form handler.

## Repository layout

```
skills/<skill>/SKILL.md          instructions the agent reads first
skills/<skill>/references/       deeper material, loaded when needed
skills/<skill>/scripts/          measuring and generating tools
skills/<skill>/assets/, data/    templates, palettes, catalogues
tools/validate.py                checks every skill against the format and repo rules
tools/package.py                 builds per-skill upload zips
tools/build_readme_images.py     regenerates the images in docs/images
tests/run_tests.py               end-to-end tests for scripts, recipes and helpers
```

## Quality and verification

Run the checks yourself:

```
python3 tools/validate.py     # format and repository rules for all 26 skills
python3 tests/run_tests.py    # script, recipe and helper tests (some need Playwright, ffmpeg, npm, network)
```

What is verified automatically: skill format and size limits, script behaviour on good and bad fixtures, motion and scroll recipes against real GSAP, Lenis and three.js packages in a real browser, SQL against a PostgreSQL parser, the OpenAPI starter against a validator, the code-made loop for a seamless seam, and the Node helpers.

What is not verified and stays your responsibility: behaviour inside every agent's skill loader, real phones and Safari, live payment providers, real prices and quotas (the pack deliberately contains none and tells agents to verify live), and the legal text (templates are starting structures, not legal advice; have a lawyer review).

## Contributing

1. Keep each `SKILL.md` under 500 lines and the front matter limited to `name` and `description`; put depth in `references/`.
2. Pair every prohibition with a replacement and every claim with a way to check it.
3. Add or update a test with every script or recipe you change.
4. Run `python3 tools/validate.py` and `python3 tests/run_tests.py` before opening a pull request.
5. Do not add prices, quotas or legal rules as facts; add a method to verify them.

## License

MIT. See `LICENSE`. Font files embedded in the README image sources are from Fontsource packages under the SIL Open Font License.
