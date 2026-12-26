---
name: wm-testing-and-visual-qa
description: Verifies websites by measurement before eyeballing. Provides a QA loop and scripts for responsive overflow, tap targets and console errors across viewports with contact sheets, numeric screenshot diffs, plus a test strategy (unit, integration, end-to-end with Playwright, accessibility with axe, performance budgets, cross-browser and real-device checks), state and device matrices, test data and flaky-test policy, and evidence-based completion for AI agents. Use when testing or reviewing a site, setting up automated tests, checking responsive layout and visual regressions, verifying fixes, or preparing the evidence for a release.
---

# Testing and visual QA

**Paths.** Every path here starts from this skill's own folder (the one holding `SKILL.md`), and `../<skill-name>/` is a neighbouring skill. Run a script by its full path while staying in the user's project folder, so output lands in the project. If a neighbouring skill is not installed, say so instead of guessing another location.

Tests are how an agent earns the word "done". Measure first, look second, and show the output.

For heavy test runs beyond this machine, see `../web-master/references/kaggle.md`.

## Operating contract

- Probe before promising: check which tools exist (code execution, browser, ffmpeg, network) and say what you could not verify.
- Measure before judging: prefer this skill's scripts and numeric checks to eyeballing; open screenshots only for flagged problems and the final review.
- Never invent facts such as versions, prices, quotas, API shapes, legal rules or quotes. Verify them, cite the source and date, or leave a clearly marked slot.
- Pair every prohibition with its replacement and apply the replacement.
- When the `web-master` skill is available, follow its routing, precedence order and release gate. Otherwise apply this order: safety, accessibility and law; client brand; these rules; reference databases; tool defaults.

## 1. The QA loop

1. **Define checks before building:** acceptance criteria from the PRD turned into commands, thresholds or yes/no questions.
2. **Run cheap measurements after every slice:**

| Question | Tool |
|---|---|
| Does it overflow, have tiny tap targets, broken images or console errors at each width? | `scripts/viewport_shots.py --widths 375,768,1280,1920 --sheet` |
| Did the page change visually since the last good state? | `scripts/visual_diff.py before.png after.png` |
| SEO, accessibility basics, performance hints in the rendered DOM | `../wm-performance-a11y-seo/scripts/page_audit.py` |
| Is animation smooth and stable? | `../wm-animation-debugging/scripts/frame_probe.py` |
| Do videos play, pause under reduced motion, and weigh little? | `../wm-video-on-the-web/scripts/play_check.py`, `../wm-video-on-the-web/scripts/video_audit.py` |
| Does generated art fit its text? | `../wm-svg-and-image-pipeline/scripts/svg_fit_check.py` |
| Generic AI look or text-only pages? | `../wm-design-direction/scripts/slop_scan.py` |
| Motion anti-patterns in code? | `../wm-animation-foundations/scripts/motion_lint.py` |
| Secrets, headers, packages | `wm-security-hardening` and `wm-frontend-architecture` scripts |

3. **Look only where flagged** and at one contact sheet for the final review.
4. **Fix, rerun the full set**, and record results in `WM_STATE.md`.
5. **Gate:** run `../wm-legal-and-launch/scripts/ship_check.py` and attach the report.

## 2. Responsive and visual checks

```
python3 scripts/viewport_shots.py --file dist/index.html --out qa --widths 375,768,1280,1920 --scroll-through --sheet --downscale 0.5
python3 scripts/viewport_shots.py --url http://localhost:4173 --out qa-rm --reduced-motion --widths 375,1280
python3 scripts/visual_diff.py qa-baseline/w375.png qa/w375.png --out qa/diff375.png --max-diff-pct 0.5
```

`viewport_shots.py` measures horizontal overflow (and names the overflowing elements), tap targets under 24 px on small widths, broken images, console and page errors, failed and 4xx/5xx requests, and writes full-page screenshots, a `report.json` and an optional contact sheet. `visual_diff.py` reports the percentage of changed pixels, the changed regions and a highlighted diff image, and treats a size change as a layout change. Serve pages over HTTP when they use ES modules or fetch.

Matrix details (viewports, themes, states, devices) are in `references/qa-matrix.md`.

## 3. Test strategy

| Layer | Tests | Tools |
|---|---|---|
| Unit | Pure logic: money maths, validators, formatters, state machines, permission policies | The framework's test runner |
| Integration | API handlers with a test database: success, validation failure, unauthenticated, forbidden, not found, conflict, rate limit | Handler-level tests, test containers or an isolated database |
| End to end | Critical journeys in a real browser: signup and login, search, add to cart and checkout (sandbox), contact form, error states | Playwright Test (`assets/playwright.config.mjs`, `assets/example.spec.mjs`) |
| Accessibility | Automated rules plus keyboard and screen-reader passes | axe via `@axe-core/playwright`, manual script in `wm-performance-a11y-seo` |
| Visual | Screenshot comparisons for stable components and key pages | Playwright snapshots or `visual_diff.py` with deterministic data |
| Performance | Budgets for LCP, CLS, INP, JavaScript and image weight | Lighthouse CI, field data, `../wm-performance-a11y-seo/scripts/page_audit.py`, `../wm-animation-debugging/scripts/frame_probe.py` |
| Security | Authorisation tests, dependency and secret scans | `wm-security-hardening` |
| Load | Capacity of critical endpoints on staging | A load tool such as k6 or autocannon, with agreement |

Write tests for the behaviour that would hurt if it broke: money, permissions, data loss, sign-in, forms that bring revenue. Do not chase coverage numbers on trivial code.

## 4. End-to-end tests with Playwright

- Use role and label locators (`getByRole`, `getByLabel`) so tests double as accessibility checks; avoid brittle CSS selectors.
- Wait for conditions, not time: rely on auto-waiting and `expect` polling; never `waitForTimeout` as a fix.
- Isolate: each test creates its own data and cleans up; reuse authenticated state through storage state files.
- Control the network: mock third parties; use sandbox keys for payments; block analytics.
- Run across Chromium, WebKit (a proxy for Safari) and mobile device profiles; real devices remain the final check.
- Capture traces on retry and screenshots on failure; publish the HTML report in CI.
- Template files: `assets/playwright.config.mjs` and `assets/example.spec.mjs` (verified to load and list tests with current packages). Patterns and recipes are in `references/playwright-patterns.md`.

## 5. Test data, environments and flakiness

- Separate environments (local, preview, staging, production) with separate secrets and data.
- Seed deterministic data; freeze time and random values in tests where results depend on them.
- Quarantine a flaky test within a day: fix the cause (timing, shared state, network) or delete it; never ignore red builds.
- Keep tests fast: parallelise, avoid redundant logins, test one thing per test.

## 6. Cross-browser and real-device checks

Chromium for everyday work; WebKit and Firefox for engine differences; at least one real iPhone and one mid-range Android before sign-off when possible, otherwise state them as untested. Check: touch targets, viewport units, video autoplay, fonts, form controls, scroll behaviour, safe areas, dark mode, low-power mode, slow network and CPU throttling.

## 7. Evidence-based completion (for AI agents)

Before saying "done": list the acceptance checks, run each command, paste the final lines of output, and name anything unverified (real devices, payment live mode, email deliverability). If a check fails, fix it or report it; never weaken a test to make it pass. Re-run everything after the last edit, since fixes regress other things.

## 8. Agent pitfalls

- Claiming responsiveness from one desktop screenshot.
- Looking at images after every edit instead of measuring.
- Writing tests that only assert that elements exist, never behaviour.
- Fixing flaky tests with arbitrary sleeps.
- Testing only the happy path; forgetting empty, error and slow states.
- Updating snapshots blindly.
- Skipping the keyboard and reduced-motion runs.

## Scripts, assets and references

- `scripts/viewport_shots.py`: multi-viewport measurement, screenshots, contact sheet.
- `scripts/visual_diff.py`: numeric screenshot comparison with region reporting.
- `assets/playwright.config.mjs`, `assets/example.spec.mjs`: Playwright Test templates.
- `references/qa-matrix.md`: viewports, themes, states, devices, pre-release test pass.
- `references/playwright-patterns.md`: stable locators, auth reuse, network mocking, accessibility, CI.
