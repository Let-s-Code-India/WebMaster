# Glitch catalogue

Symptom, likely cause, fix. Work top to bottom within the matching group. Browser behaviour changes over time: confirm the fix in the current browser versions you target.

## Contents
1. Load and flash
2. Frame rate
3. Visual artifacts
4. Scroll and library
5. State and timing

## 1. Load and flash

| Symptom | Likely cause | Fix |
|---|---|---|
| Content visible, then jumps hidden, then animates in | Initial hidden state set in JS after first paint | Put the hidden state in CSS under `.js` (class added in `<head>`); reveal with a class; for GSAP `from()` tweens rely on immediate render or use `fromTo` |
| Content never appears when scripts fail or load slowly | Hidden state in CSS with no fallback | Scope hidden state under `.js`; add `<noscript>` style that resets it; time out reveals |
| Layout jumps when web fonts arrive | Fallback metrics differ from the web font | Preload critical fonts, `font-display`, metric overrides (`size-adjust`, `ascent-override`) |
| Layout jumps when images arrive | Missing dimensions | `width`/`height` attributes or `aspect-ratio`; skeletons sized to final content |
| Flash of wrong theme (light then dark) | Theme applied after paint | Set `data-theme` in an inline script in `<head>` before CSS paints |
| SSR page flickers when the client mounts animations | Client computes initial state | Render the initial state in markup/CSS; apply motion after mount only |
| Fake preloader hides slow loading | Masking performance problems | Remove; fix payloads; use skeletons for real data |

## 2. Frame rate

| Symptom | Likely cause | Fix |
|---|---|---|
| Stutter while animating size or position | Layout properties animated | `transform`, FLIP, grid-rows trick |
| Scroll jank with glass or blur surfaces | `backdrop-filter` or large blur repainting | Remove, shrink area, use solid tinted surfaces |
| Jank when many items animate | Too many layers or elements | Animate groups, reduce count, use canvas for particles, content-visibility for off-screen |
| Jank on image-heavy pages | Large images decoded during animation | Properly sized images, `decoding="async"`, avoid animating large unoptimised images |
| Long frames in the Performance panel from scripts | Main-thread work (parsing, rendering, analytics) | Split tasks, defer scripts, move heavy work to workers, reduce third parties |
| Scroll handler causes layout thrash | Reading layout and writing styles in each event | IntersectionObserver, passive listeners, batch reads then writes |
| React re-renders each scroll or frame | State used for per-frame values | Refs, CSS variables, WAAPI; memoise |
| Animation too fast or slow on 120 Hz screens | Per-frame increments | Delta-time or WAAPI/CSS animations |
| Uneven pacing | `setInterval` / `setTimeout` loops | `requestAnimationFrame`, WAAPI, CSS |
| Jump after returning to the tab | `requestAnimationFrame` paused in background | Clamp delta time; pause and resume loops with `visibilitychange` |
| Memory or GPU pressure, tiles flicker | Too many promoted layers (`will-change` everywhere) | Limit to elements about to animate; remove afterwards |

## 3. Visual artifacts

| Symptom | Likely cause | Fix |
|---|---|---|
| Text blurry during or after animation | Scaled or fractionally translated text; `will-change` rasterising at a different scale | Avoid scaling text; animate opacity; remove `will-change` when done; end on whole-pixel positions |
| Flicker with 3D transforms | Backface or compositing artifacts | `backface-visibility: hidden`, review `transform-style`, reduce layers |
| Sub-pixel jitter | Fractional positions | Round computed values; use transforms for motion and whole pixels for rest |
| Rounded corners not clipping children in Safari | `overflow: hidden` + `border-radius` + transformed child | `isolation: isolate` on the container; if needed a mask on the container |
| Shadows cut off | Ancestor `overflow: hidden` | Add padding, move shadow to a sibling, or clip elsewhere |
| Stacking order changes after animation | `transform`, `opacity`, `filter` create stacking contexts | Restructure z-index layers; use `isolation: isolate` deliberately |
| Fixed element scrolls with the page | Transformed ancestor becomes the containing block | Remove the transform from ancestors or render the fixed element at body level |
| `position: sticky` does nothing | Ancestor has `overflow: hidden/auto`, or no `top` set | Use `overflow: clip`; set `top`; ensure parent is tall enough |
| Horizontal scrollbar appears | Off-screen or translated elements extend the page | Contain with `overflow-x: clip` on the wrapper (avoid `hidden` on `body` with sticky) |
| Section height jumps on mobile | `100vh` changes with the browser toolbar | `100svh` / `100dvh` |
| Split-text headline reads wrongly to screen readers or loses ligatures | Per-letter spans | `aria-label` on the heading, `aria-hidden` on spans, split by line or word, re-split on resize |
| Video does not autoplay | Autoplay policy, missing `muted`/`playsinline`, low-power mode | `muted playsinline`, poster fallback, play after user gesture |
| Canvas looks blurry on retina | Canvas size ignores device pixel ratio | Set backing size to CSS size x DPR (cap about 2) |
| WebGL goes black | Context lost or too many contexts | Handle `webglcontextlost/restored`, dispose resources, limit contexts |
| SVG animation janky | Animating path data or heavy filters | Animate transform/opacity; simplify paths; avoid large filters |
| Lottie heavy | Many layers/expressions | Optimise export, pause off-screen, or replace with CSS/SVG |

## 4. Scroll and library

| Symptom | Likely cause | Fix |
|---|---|---|
| ScrollTrigger start/end wrong | Layout changed after setup | `ScrollTrigger.refresh()` after fonts/images/lazy content; `invalidateOnRefresh` |
| Pinned section jumps or leaves a gap | Transforms or overflow on ancestors, `pinSpacing` mismatch, mobile toolbar | Remove ancestor transforms, review `pinSpacing`, `anticipatePin`, consult current mobile options |
| Effects doubled after navigation or in dev | No cleanup; React StrictMode runs effects twice | `gsap.context()` / `useGSAP`; kill triggers on unmount |
| `from()` tween shows the final state first | Immediate render semantics | `fromTo`, or set the start state in CSS |
| CSS transition fights a JS tween | Both animate the same property | Remove the CSS transition on GSAP-controlled properties |
| Smooth scroll breaks anchors, focus or inner scrollers | Library intercepts scroll | Use the library's `scrollTo`, mark inner scrollers per docs, or remove smooth scroll |
| Scroll position wrong after Back | Restoration versus pins and lazy content | Refresh after restore; test back/forward explicitly |
| Layout breaks after rotation or resize | No refresh or stale measurements | Debounced refresh; `invalidateOnRefresh`; `matchMedia` setups |
| Horizontal pinned track fights native swipe on touch | Gesture conflict | Fall back to native scroll-snap rail on touch/small screens |
| Hover effects stick on touch | `:hover` persists after tap | Wrap in `@media (hover: hover)` |

## 5. State and timing

| Symptom | Likely cause | Fix |
|---|---|---|
| Animation restarts on re-render | Elements recreated or keys unstable | Stable keys; apply animations to persisted nodes |
| Transition does not run when toggling `display` | No computed start state | `@starting-style` + `transition-behavior: allow-discrete`, or set display then toggle class in the next frame |
| Cannot animate `height: auto` | Not interpolable | Grid-rows trick; measured FLIP; check support for `interpolate-size` before relying on it |
| Interrupted animation jumps | Restarts from original values | Reverse from current state (WAAPI `reverse`, springs, CSS variables) |
| Element snaps back after finishing | No fill mode | `fill: forwards/both` or `commitStyles()` |
| Listeners and tickers pile up | No cleanup | `AbortController`, remove listeners, `kill()` timelines |
| Memory grows during navigation | Observers, tickers, canvases not disposed | Disconnect/dispose on teardown; profile heap snapshots |
| Reduced motion not respected | JS animation ignores the preference | Check `matchMedia` before creating timelines; listen for changes |
| Focus lost or hidden behind animating overlay | Focus management missing | Move focus intentionally; avoid trapping |
| Invisible animated layers block clicks | Opacity 0 still receives pointer events | `pointer-events: none` and `visibility: hidden` after fade-out |
