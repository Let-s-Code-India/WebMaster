---
name: wm-animation-foundations
description: Builds smooth, high-end web animation that does not look cheap or AI-made. Covers the browser rendering pipeline and which properties are safe to animate, choosing between CSS, WAAPI, GSAP, Motion and Lottie, timing and easing tokens, motion design principles for premium feel, reduced-motion and accessibility policy, performance budgets, and a static motion linter. Use when adding or reviewing any animation, hover or page motion, when animation feels janky, generic or excessive, when planning a motion system, or when a client wants advanced animation on a website.
---

# Animation foundations

**Paths.** Every path here starts from this skill's own folder (the one holding `SKILL.md`), and `../<skill-name>/` is a neighbouring skill. Run a script by its full path while staying in the user's project folder, so output lands in the project. If a neighbouring skill is not installed, say so instead of guessing another location.

Premium motion is restrained, consistent and cheap for the browser to render. Cheap-looking motion is everywhere, generic and expensive.

## Operating contract

- Probe before promising: check which tools exist (code execution, browser, ffmpeg, network) and say what you could not verify.
- Measure before judging: prefer this skill's scripts and numeric checks to eyeballing; open screenshots only for flagged problems and the final review.
- Never invent facts such as versions, prices, quotas, API shapes, legal rules or quotes. Verify them, cite the source and date, or leave a clearly marked slot.
- Pair every prohibition with its replacement and apply the replacement.
- When the `web-master` skill is available, follow its routing, precedence order and release gate. Otherwise apply this order: safety, accessibility and law; client brand; these rules; reference databases; tool defaults.

## 1. The rendering pipeline and what is safe to animate

Each frame the browser may run style, layout, paint and composite. At 60 Hz the whole frame budget is 16.7 ms; at 120 Hz it is 8.3 ms. Animations that stay on the compositor never touch layout or paint.

| Cost | Properties | Rule |
|---|---|---|
| Compositor only (cheap) | `transform` (translate, scale, rotate), `opacity` | Animate these by default |
| Paint (moderate to costly) | `background-color`, `color`, `box-shadow`, `border-radius`, `clip-path`, `filter`, `backdrop-filter`, `background-position` | Fine on small elements; avoid on large areas, lists and anything with a big blur |
| Layout (expensive) | `width`, `height`, `top`, `left`, `right`, `bottom`, `margin`, `padding`, `font-size`, `line-height`, `border-width`, `flex-basis`, `gap`, grid tracks | Never animate; use the substitutes below |

Substitutes:

| Instead of animating | Use |
|---|---|
| `top`/`left`/`margin` | `transform: translate()` |
| `width`/`height` | `transform: scale()` on a wrapper, `clip-path: inset()`, or the grid trick `grid-template-rows: 0fr` to `1fr` for accordions |
| `box-shadow` | Fade the opacity of a pre-rendered shadow pseudo-element |
| `filter: blur()` growing or shrinking | Pre-blur once; animate `opacity` or `transform` of that layer |
| Gradient colour changes | Cross-fade stacked layers or move an oversized gradient with `transform` |
| `font-size` | `transform: scale()` carefully, or a variable-font axis for small text |
| Size or position change caused by layout | FLIP: measure first and last, animate the inverse transform (`assets/motion-recipes.js`, `flip`) |

Supporting rules:
- Read layout (`getBoundingClientRect`, `offsetHeight`) in one batch, then write styles in another; interleaving forces synchronous layout (thrashing).
- `will-change: transform` only on elements about to animate, removed afterwards; each promoted layer costs memory. Never `will-change: all`.
- Use `contain: layout paint` and `content-visibility: auto` on large off-screen sections to cut work.
- Drive JavaScript animation with `requestAnimationFrame` and elapsed time (delta time), not fixed per-frame steps, so speed is identical on 60 and 120 Hz screens. Pause loops when the tab is hidden or the element is off-screen.
- Never animate by setting React or framework state every frame; write to refs, CSS variables or the Web Animations API.

## 2. Choose the right tool

| Need | Tool | Notes |
|---|---|---|
| Hover, focus, toggles, simple enter states | CSS transitions | Zero JavaScript |
| Looping or keyframed decoration | CSS `@keyframes` | Transform and opacity only |
| Imperative sequences and finished callbacks | Web Animations API (`el.animate`) | Native, cancellable, no dependency |
| Complex timelines, scroll storytelling, SVG | GSAP (+ ScrollTrigger) | Verify the current licence terms and bundle cost before adopting |
| React enter/exit, layout and gesture animation | Motion (formerly Framer Motion) | Use `layout` for FLIP, `AnimatePresence` for exits |
| Designer-authored vector animation | Lottie / dotLottie | Offscreen pause; prefer SVG/CSS for simple cases |
| Page-to-page continuity | View Transitions API | Feature-detect; fall back to no transition |
| Scroll-linked effects | CSS scroll-driven animations (`animation-timeline`) with `@supports`, or GSAP ScrollTrigger | See `wm-scroll-and-motion-choreography` |
| Particles, shaders, 3D | Canvas 2D or WebGL | See `wm-webgl-and-3d` |

Prefer the lightest tool that does the job; check version and licence facts live.

## 3. Timing, easing and motion tokens

Define a tiny set once (`assets/motion-recipes.css` has tokens) and reuse everywhere. Consistency reads as quality.

| Role | Duration |
|---|---|
| Hover, press, focus | 100 to 180 ms |
| Small UI (toggle, tooltip, menu) | 180 to 280 ms |
| Panels, modals, reveals | 300 to 500 ms |
| Section and hero choreography | 500 to 900 ms (up to 1200 ms for one hero moment) |
| Loops and ambient | 6 s or longer, subtle amplitude |

Easing: entering elements decelerate (`cubic-bezier(0.2, 0.7, 0.2, 1)`); exiting elements accelerate (`cubic-bezier(0.4, 0, 1, 1)`); moves between states use ease-in-out (`cubic-bezier(0.65, 0, 0.35, 1)`). Avoid `linear` except for continuous loops and progress. Scale duration with distance and element size. Stagger related items by 30 to 80 ms and cap total stagger near 600 ms. Overshoot and bounce only in playful brands and only on small elements.

## 4. What makes motion feel high-end

1. **A motion budget.** One memorable hero moment per view; everything else is quiet state feedback.
2. **Large, slow, eased movement** for atmosphere; small, fast, precise movement for interaction.
3. **Depth by layering.** Two or three decorative planes at different speeds (transform only); never parallax body text.
4. **Typography in motion.** Line masks (`.line` pattern), per-word reveals with accessible text, variable-font weight shifts.
5. **Masks and clip-path reveals** instead of generic fades.
6. **Continuity.** Shared-element transitions (View Transitions or FLIP) so the interface feels like one object.
7. **One easing family** across the site, matched to the brand personality (precise, soft, cinematic).
8. **Texture and light.** Static grain overlays, subtle vignettes, specular movement that follows pointer on desktop only.
9. **Silence.** Leave sections still. Contrast between moving and still is what makes motion read as designed.

Avoid: bouncing everything, infinite floating shapes, decorative spinners, autoplaying carousels, scroll hijacking, typewriter effects on body copy, laggy cursor trails, particles with no purpose, animations that block interaction.

## 5. Accessibility and preferences

- Honour `prefers-reduced-motion: reduce`: remove parallax, auto-moving content, large translations and zoom; keep short opacity fades and instant state changes. Use a CSS media query plus `matchMedia` in JS (listen for changes).
- Moving content that starts automatically, lasts more than five seconds and sits next to other content needs a pause, stop or hide control (WCAG 2.2.2).
- No content flashes more than three times per second (WCAG 2.3.1).
- Never rely on animation alone to convey information; keep focus visible during and after transitions; do not trap input while animating.
- Offer a site-level "reduce motion" toggle for heavy sites.

## 6. Performance budgets and verification

- Animate only compositor properties on large surfaces; keep concurrently animated layers low (tens, not hundreds).
- Pause offscreen loops (IntersectionObserver) and hidden-tab loops.
- Test under CPU throttling (4x approximates a mid-range phone) and on a real device before sign-off.

```
python3 scripts/motion_lint.py <project>          # static: layout animation, transition: all, missing reduced-motion, leaks
python3 ../wm-animation-debugging/scripts/frame_probe.py --file index.html --scroll --cpu-throttle 4   # runtime frame times
```

`motion_lint.py` flags layout-property animation in keyframes, transitions, GSAP and Motion, `transition: all`, large animated blur, `will-change` abuse, non-passive scroll listeners, `setInterval` animation, `100vh`, missing cleanup for ScrollTrigger in components, and a missing reduced-motion branch.

## 7. Workflow

1. Write the motion plan (`wm-discovery-and-prd`): level, hero moment, beats, reduced-motion alternative.
2. Define motion tokens (durations, easings) and use them.
3. Build the hero moment first, then state feedback, then ambient motion.
4. Add the reduced-motion branch immediately, not at the end.
5. Run `motion_lint.py`, then `../wm-animation-debugging/scripts/frame_probe.py` with throttling; fix by section 1 substitutes.
6. Review at real speed in a browser; remove anything that does not serve meaning or brand.

## 8. Agent pitfalls

- Animating `width`, `height`, `top` or `left` because the first tutorial did.
- Adding a fade-up to every element.
- Using `transition: all`.
- Starting animations before fonts and images are ready, causing jumps.
- Forgetting cleanup (observers, tickers, listeners) in components.
- Declaring smoothness from a desktop machine only.

## Assets and references

- `assets/motion-recipes.js`: tested helpers (`revealOnScroll`, `stagger`, `flip`, `countUp`, `createLoop`, `pointerParallax`).
- `assets/motion-recipes.css`: motion tokens, scroll reveal, grid-rows accordion, line mask, marquee, link and button feedback, `@starting-style`, scroll progress, reduced-motion block.
- `references/motion-recipes.md`: how to use the recipes and extra snippets (WAAPI, View Transitions, reduced-motion helper).
- `scripts/motion_lint.py`: static motion linter.
