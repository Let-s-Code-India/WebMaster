---
name: wm-scroll-and-motion-choreography
description: Designs and implements scroll-driven and choreographed motion without hijacking the page. Covers planning motion beats, native CSS scroll-driven animations, IntersectionObserver reveals, GSAP ScrollTrigger pinning and scrubbing, horizontal sections, parallax depth planes, sticky storytelling, Lenis smooth scroll integration, page and route transitions, mobile behaviour and accessibility. Use when building scroll storytelling, animated landing pages, pinned or horizontal sections, parallax, page transitions or any site where motion must be sequenced across a page.
---

# Scroll and motion choreography

**Paths.** Every path here starts from this skill's own folder (the one holding `SKILL.md`), and `../<skill-name>/` is a neighbouring skill. Run a script by its full path while staying in the user's project folder, so output lands in the project. If a neighbouring skill is not installed, say so instead of guessing another location.

Choreography is sequencing: what moves, when, in response to what, and how it ends. Scroll effects work when native scrolling stays intact and motion has a reason.

## Operating contract

- Probe before promising: check which tools exist (code execution, browser, ffmpeg, network) and say what you could not verify.
- Measure before judging: prefer this skill's scripts and numeric checks to eyeballing; open screenshots only for flagged problems and the final review.
- Never invent facts such as versions, prices, quotas, API shapes, legal rules or quotes. Verify them, cite the source and date, or leave a clearly marked slot.
- Pair every prohibition with its replacement and apply the replacement.
- When the `web-master` skill is available, follow its routing, precedence order and release gate. Otherwise apply this order: safety, accessibility and law; client brand; these rules; reference databases; tool defaults.

## 1. Principles

1. **Keep native scroll.** Do not replace the scroll mechanism with custom wheel handling. Smooth-scroll libraries are optional polish, never a requirement for the page to work.
2. **Scroll is a timeline.** Map progress to meaning: a section enters, a diagram builds, a number resolves. Each beat answers "what should the visitor understand now?"
3. **Content first.** The page is readable and complete without JavaScript, and under reduced motion it becomes a calm static layout.
4. **Transform and opacity only.** Scroll-linked animation must not trigger layout (`wm-animation-foundations`).
5. **One story, not twelve effects.** A few well-timed beats beat constant movement.

## 2. Plan the beats (write this table before coding)

| Beat | Trigger (enter, pin, progress range) | Elements | Motion and easing | Duration or scrub | Reduced-motion version |
|---|---|---|---|---|---|
| 1 Hero settles | on load | headline lines, visual | line mask reveal, slow scale-in | 900 ms | instant, no movement |
| 2 Evidence builds | section enters at 20% | three figures | count-up and fade | 600 ms stagger | final numbers shown |
| 3 Process pins | pin for 2 viewports | steps 1 to 4 | step highlight and diagram draw | scrub 0.6 | steps stacked vertically |

Keep pinned sections short (about 2 to 3 viewport heights) and give each a clear start and end so users never feel stuck.

## 3. Choose the technique

| Need | Use | Why |
|---|---|---|
| Reveal on entry | IntersectionObserver + class (`wm-animation-foundations` recipes) | Simple, robust, cheap |
| Reveal or progress tied to scroll position, simple | CSS scroll-driven animations (`animation-timeline: view()` or `scroll()`) inside `@supports` | No JavaScript, runs off the main thread where supported |
| Pinned sections, scrubbed timelines, horizontal tracks, complex sequences | GSAP + ScrollTrigger | Mature, handles pin spacing, refresh and matchMedia |
| Sticky storytelling with steps | `position: sticky` + IntersectionObserver to set the active step | No pinning library needed |
| Smooth inertial scrolling (brand wants it) | Lenis synced to ScrollTrigger | Only when justified; disable for reduced motion |
| Page to page continuity | View Transitions API with fallback, or router-level transitions | Shared elements, short durations |
| Parallax | Decorative layers with transform on scroll-driven timelines | Never on body text |

Check the current licence terms for GSAP and the current API of each library before adopting; versions and terms change.

## 4. Native CSS scroll-driven animations

```css
@supports (animation-timeline: view()) {
  .reveal { animation: rise linear both; animation-timeline: view(); animation-range: entry 0% cover 35%; }
  @keyframes rise { from { opacity: 0; transform: translateY(40px); } to { opacity: 1; transform: none; } }
  .progress { transform-origin: left; animation: grow linear both; animation-timeline: scroll(root block); }
  @keyframes grow { from { transform: scaleX(0); } to { transform: scaleX(1); } }
}
```

Elements stay visible where unsupported because the animated state is declared only inside `@supports`. Put the reduced-motion override after it. Browser support evolves: verify against current compatibility data.

## 5. GSAP + ScrollTrigger essentials

`assets/gsap-scroll-recipes.js` is a tested module (against GSAP 3.15 and Lenis 1.3) exposing `createScroll({ gsap, ScrollTrigger, Lenis })` with `whenMotionOK`, `pinnedStory`, `horizontal`, `smoothScroll` and `refresh`.

Rules that prevent most bugs:
1. Register the plugin once; create triggers inside `gsap.matchMedia()` (via `whenMotionOK`) so reduced motion and breakpoints revert cleanly.
2. Call `ScrollTrigger.refresh()` after fonts and images are ready (the module does this on `fonts.ready` and `load`); use `invalidateOnRefresh: true` when values depend on measured sizes.
3. In components, scope and clean up: `gsap.context()` / `useGSAP()` and revert on unmount; this also fixes React StrictMode double execution.
4. Do not animate layout inside a pinned section; do not nest pins.
5. Use `scrub: true` or a small number (0.3 to 0.8) for smoothing; `snap` only for deliberate stepping.
6. Turn on `markers: true` while developing, remove before shipping.
7. If pins jump when the mobile address bar shows or hides, consult the current ScrollTrigger docs for `ignoreMobileResize` and `normalizeScroll` options.

## 6. Smooth scrolling (only if the brand needs it)

```js
const smooth = scroll.smoothScroll();   // returns null under reduced motion
// later: smooth?.destroy();
```

It wires Lenis to ScrollTrigger (`lenis.on('scroll', ScrollTrigger.update)`, driven by `gsap.ticker`, with `lagSmoothing(0)`). Verify anchor links, focus-into-view, keyboard scrolling, find-in-page, and nested scroll containers still work; fix or disable if not.

## 7. Horizontal sections, parallax and sticky storytelling

- **Horizontal:** pin a section and translate a wide track by the overflow distance (`horizontal()`); on small screens fall back to a native horizontally scrollable, scroll-snap list or a vertical stack.
- **Parallax:** two or three decorative planes, speeds such as 0.9, 0.7, 0.5 of scroll; transform only; subtle (under about 15 percent of viewport height of travel); off for reduced motion.
- **Sticky storytelling:** a sticky visual on one side and text steps scrolling on the other; an IntersectionObserver marks the active step and the visual cross-fades or draws accordingly.

## 8. Page and route transitions

- Keep transitions under about 500 ms in total; exit and enter overlap.
- Use `document.startViewTransition` with feature detection and a no-animation fallback; name shared elements (`view-transition-name`).
- After navigation: restore or reset scroll deliberately, move focus to the new page heading, and announce the route change to assistive tech.
- Never block navigation on an animation that can fail; set a timeout.

## 9. Mobile and performance

- Test on a real phone: address-bar resizing, touch inertia, rubber-banding, low-power mode.
- Prefer fewer, simpler scroll effects on touch devices; disable parallax and pointer effects there.
- Use `100svh`/`100dvh`, not `100vh`.
- Pause or destroy effects off-screen; keep the number of active ScrollTriggers modest.
- Measure: `../wm-testing-and-visual-qa/scripts/viewport_shots.py --scroll-through` for reveals and layout, `../wm-animation-debugging/scripts/frame_probe.py --scroll --cpu-throttle 4` for smoothness (`wm-animation-debugging`).

## 10. Accessibility

- Keyboard and screen-reader users reach all content with the same order as the DOM; pinned content is not duplicated or hidden.
- Anchor links, Tab focus and Page Down work; focused elements scroll into view and are not obscured by pinned or sticky UI.
- Reduced motion: static or cross-fade-only version; no parallax, no pinning that changes reading position.
- Provide a way to pause long autoplaying motion (WCAG 2.2.2).

## 11. Agent pitfalls

- Hijacking the wheel event to build a custom scroller.
- Starting every element hidden in JavaScript, causing a flash and empty page without scripts.
- Forgetting `refresh()` after web fonts or images, so triggers fire at wrong positions.
- Pinning on mobile without testing the address bar behaviour.
- Creating triggers in a component with no cleanup, doubling effects on every navigation.
- Using scroll-jacking to force pacing.

## Assets and references

- `assets/gsap-scroll-recipes.js`: tested helpers for pinned stories, horizontal tracks, smooth scroll and reduced-motion-safe setup.
- `references/scroll-recipes.md`: copy-ready patterns (CSS scroll-driven, GSAP, Lenis sync, React, parallax, sticky steps, scroll-snap).
