---
name: wm-animation-debugging
description: Diagnoses and fixes animation glitches on websites with a measure-first method and a catalogue of about fifty known problems. Covers jank, flash of hidden content, layout shift, blurry or flickering text, ScrollTrigger and sticky or fixed positioning bugs, double or leaking animations in React, mobile viewport and Safari quirks, video and canvas issues, and reduced-motion gaps, with causes and fixes. Use when an animation stutters, flashes, jumps, replays, breaks on mobile or Safari, causes layout shift, or when reviewing a motion-heavy site before launch.
---

# Animation debugging

**Paths.** Every path here starts from this skill's own folder (the one holding `SKILL.md`), and `../<skill-name>/` is a neighbouring skill. Run a script by its full path while staying in the user's project folder, so output lands in the project. If a neighbouring skill is not installed, say so instead of guessing another location.

Glitches have a small number of causes. Reproduce, classify, measure, apply the catalogued fix, then measure again. Do not guess and do not change five things at once.

## Operating contract

- Probe before promising: check which tools exist (code execution, browser, ffmpeg, network) and say what you could not verify.
- Measure before judging: prefer this skill's scripts and numeric checks to eyeballing; open screenshots only for flagged problems and the final review.
- Never invent facts such as versions, prices, quotas, API shapes, legal rules or quotes. Verify them, cite the source and date, or leave a clearly marked slot.
- Pair every prohibition with its replacement and apply the replacement.
- When the `web-master` skill is available, follow its routing, precedence order and release gate. Otherwise apply this order: safety, accessibility and law; client brand; these rules; reference databases; tool defaults.

## 1. Method

1. **Reproduce under stress.** Throttle the CPU (4x approximates a mid-range phone), use a narrow viewport, slow network, and a hard reload. Many glitches only appear on slow devices or first load.
2. **Classify the symptom:**
   - Stutter during motion (jank) → section 2 rows in the catalogue "Frame rate".
   - Flash, jump or empty content at load → "Load and flash".
   - Wrong appearance (blur, flicker, clipped, wrong stacking) → "Visual artifacts".
   - Scroll effects misplaced, doubled or stuck → "Scroll and library".
   - State problems (restart, leak, stuck pointer) → "State and timing".
3. **Measure.** Run `scripts/frame_probe.py` (frame times, long tasks, layout shift) and the browser's Performance panel. Record numbers before changing anything.
4. **Hypothesise one cause** using `references/glitch-catalog.md`; change one thing; re-measure.
5. **Verify across conditions:** desktop and mobile widths, reduced motion, dark mode, back/forward navigation, a second visit with cache.
6. **Add a regression guard:** a lint rule (`../wm-animation-foundations/scripts/motion_lint.py`), a test, or a note in the hand-off.

## 2. Measuring with the probe

```
python3 scripts/frame_probe.py --file index.html --scroll --duration 6 --cpu-throttle 4
python3 scripts/frame_probe.py --url http://localhost:4173 --width 390 --json
```

Outputs frame count, mean and p95 frame time, worst frame, share of frames over twice the budget (jank), long tasks, cumulative layout shift with individual shifts, and console errors. Exit code 1 when jank exceeds 10 percent or CLS exceeds 0.1 (adjustable). Headless software rendering is slower than a phone's GPU path, so use the numbers for before/after comparison on the same machine, not as absolute device truth. In a measured example a page animating `width` with a large blur ran at about 13 fps with 100 percent jank and CLS above 1, while the same motion done with `transform` ran at 60 fps with zero jank and no layout shift.

Browser-side snippets (frame logger, long animation frames, layout shift sources, forced reflow hunting, leak checks) are in `references/measurement-snippets.md`.

## 3. The twelve most common causes and their fixes

| # | Cause | Fix |
|---|---|---|
| 1 | Animating layout properties (`width`, `height`, `top`, `left`, `margin`) | Transform and opacity, FLIP, grid-rows trick |
| 2 | Hidden initial state applied by JavaScript after first paint | Hide in CSS under a `.js` class set in `<head>`; reveal by class |
| 3 | Large animated blur, box-shadow or backdrop-filter | Pre-render once; animate opacity/transform of that layer |
| 4 | Fonts or images arriving late and moving content | Dimensions, `aspect-ratio`, preload, fallback metrics |
| 5 | ScrollTrigger positions computed before layout settled | `ScrollTrigger.refresh()` after fonts and images; `invalidateOnRefresh` |
| 6 | Effects created twice (React StrictMode, route changes) | Scope with `gsap.context`/`useGSAP`; revert on unmount |
| 7 | `position: fixed` or `sticky` broken by transformed or overflow ancestors | Remove transform from ancestors; use `overflow: clip`; portal |
| 8 | `100vh` jumping on mobile browsers | `100svh` or `100dvh` |
| 9 | Main-thread work competing with animation | Split long tasks, defer, workers, fewer scroll handlers |
| 10 | Blur on text after transforms | Avoid scaling text; remove `will-change` after animation; end on whole pixels |
| 11 | Animation speed differs on 120 Hz screens | Time-based progress (delta time), not per-frame increments |
| 12 | Reduced motion ignored in JS libraries | `matchMedia` branch before creating timelines |

## 4. The catalogue

`references/glitch-catalog.md` lists about fifty glitches in five groups (load and flash, frame rate, visual artifacts, scroll and library, state and timing). Each row gives the symptom, the likely cause and the fix. Open it when the top twelve do not explain the problem.

## 5. When to simplify instead of fixing

If an effect needs layout animation on large areas, heavy filters, or constant scripting to look right, change the design: reduce the area, pre-render the effect as a video or sprite, replace with a still image plus a subtle transform, or drop the effect. Premium motion is cheap to render.

## 6. Reporting a fix

State: symptom, cause, change, and before/after numbers from the probe. Mention conditions you could not test (real device, Safari, low-power mode).

## 7. Agent pitfalls

- Fixing the visible symptom (hiding a flash with a delay) instead of the cause.
- Testing only on a fast desktop with no throttling.
- Adding `will-change` everywhere as a "performance fix".
- Increasing durations to hide jank.
- Changing animation libraries before measuring.
- Declaring Safari or iOS fine without testing; list it as untested instead.

## Scripts and references

- `scripts/frame_probe.py`: frame time, long task and layout-shift probe with CPU throttling.
- `references/glitch-catalog.md`: about fifty glitches with causes and fixes.
- `references/measurement-snippets.md`: console and DevTools measurement recipes.
