# Scroll recipes

> Paths in this file start from the skill folder (the one holding `SKILL.md`), not from this file's folder.

Copy-ready patterns. The GSAP and Lenis helpers are tested by the source repository's test suite; the CSS patterns are verified in Chromium and need `@supports` fallbacks elsewhere.

## Contents
1. CSS reveal and progress bar
2. Pinned story with GSAP
3. Horizontal track
4. Lenis smooth scroll synced with ScrollTrigger
5. React component with cleanup
6. Parallax depth planes
7. Sticky storytelling with steps
8. Native scroll-snap rail
9. Debugging checklist

## 1. CSS reveal and progress bar

```css
@supports (animation-timeline: view()) {
  .reveal { animation: rise linear both; animation-timeline: view(); animation-range: entry 0% cover 35%; }
  @keyframes rise { from { opacity: 0; transform: translateY(40px); } to { opacity: 1; transform: none; } }
  .progress { position: fixed; inset: 0 0 auto 0; height: 3px; transform-origin: left; animation: grow linear both; animation-timeline: scroll(root block); }
  @keyframes grow { from { transform: scaleX(0); } to { transform: scaleX(1); } }
}
@media (prefers-reduced-motion: reduce) { .reveal, .progress { animation: none; } }
```

## 2. Pinned story with GSAP

```js
import gsap from 'gsap'; import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { createScroll } from './gsap-scroll-recipes.js';
const scroll = createScroll({ gsap, ScrollTrigger, Lenis: null });
scroll.whenMotionOK(() => {
  scroll.pinnedStory('.story', (tl) => {
    tl.from('.story h2', { yPercent: 30, opacity: 0, ease: 'power2.out' }, 0)
      .to('.story .layer-back', { yPercent: -10, ease: 'none' }, 0)
      .from('.story .diagram path', { drawSVG: 0 }, 0.3);   // DrawSVG is a separate plugin: check availability and licence
  }, { length: 2200, scrub: 0.6 });
});
```

Without a drawing plugin, animate `stroke-dashoffset` from the path length to 0 using `path.getTotalLength()`.

## 3. Horizontal track

```html
<section class="hs"><div class="track"><div class="panel">1</div><div class="panel">2</div><div class="panel">3</div></div></section>
```
```css
.hs { height: 100svh; overflow: hidden; } .track { display: flex; width: max-content; height: 100%; } .panel { flex: none; width: 100vw; }
```
```js
scroll.whenMotionOK(() => scroll.horizontal('.hs', document.querySelector('.track')));
```

On narrow screens or reduced motion, remove the pin and let `.track` be `overflow-x: auto; scroll-snap-type: x mandatory` (section 8).

## 4. Lenis smooth scroll synced with ScrollTrigger

```js
const smooth = scroll.smoothScroll({ lerp: 0.1 });   // null when reduced motion is requested
// the helper does: lenis.on('scroll', ScrollTrigger.update); gsap.ticker.add(t => lenis.raf(t * 1000)); gsap.ticker.lagSmoothing(0);
```

For anchor links use `lenis.scrollTo('#id', { offset: -80 })`. Destroy on route teardown.

## 5. React component with cleanup

```jsx
import { useRef } from 'react';
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { useGSAP } from '@gsap/react';
gsap.registerPlugin(ScrollTrigger, useGSAP);

export function Story() {
  const root = useRef(null);
  useGSAP(() => {
    const mm = gsap.matchMedia();
    mm.add('(prefers-reduced-motion: no-preference)', () => {
      gsap.timeline({ scrollTrigger: { trigger: root.current, start: 'top top', end: '+=1800', scrub: 0.6, pin: true } })
        .to('.layer-back', { yPercent: -10, ease: 'none' });
    });
  }, { scope: root });          // selectors resolve inside root; everything reverts on unmount
  return <section ref={root} className="story">...</section>;
}
```

In Next.js mark the component `"use client"`; check the current `@gsap/react` package API.

## 6. Parallax depth planes

```css
@supports (animation-timeline: view()) {
  .plane { animation: drift linear both; animation-timeline: view(); }
  .plane--back  { --dist: 60px; } .plane--mid { --dist: 110px; }
  @keyframes drift { from { transform: translateY(var(--dist)); } to { transform: translateY(calc(var(--dist) * -1)); } }
}
@media (prefers-reduced-motion: reduce) { .plane { animation: none; } }
```

Back planes move less than front planes; keep travel small; decorative only.

## 7. Sticky storytelling with steps

```html
<section class="story-grid"><div class="sticky-visual"></div><ol class="steps"><li data-step="1">...</li><li data-step="2">...</li></ol></section>
```
```css
.story-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 4rem; } .sticky-visual { position: sticky; top: 10vh; height: 80svh; } .steps li { min-height: 80svh; }
```
```js
const io = new IntersectionObserver((es) => es.forEach(e => e.isIntersecting && document.querySelector('.sticky-visual').setAttribute('data-active', e.target.dataset.step)),
  { rootMargin: '-45% 0px -45% 0px' });
document.querySelectorAll('.steps li').forEach(li => io.observe(li));
```

Drive the visual from `[data-active]` with CSS transitions. Note: ancestors with `overflow: hidden` break `position: sticky`; use `overflow: clip`.

## 8. Native scroll-snap rail

```css
.rail { display: flex; gap: 1rem; overflow-x: auto; scroll-snap-type: x mandatory; scrollbar-width: thin; }
.rail > * { flex: 0 0 min(80%, 22rem); scroll-snap-align: start; }
```

Accessible by default with keyboard (focusable container, `tabindex="0"` and a label) and touch.

## 9. Debugging checklist

1. Wrong start or end positions: call `ScrollTrigger.refresh()` after fonts and images; enable `markers: true`.
2. Pin jumps: check for transforms on ancestors, `overflow` on ancestors, mobile address bar.
3. Effects doubled after navigation: missing cleanup or StrictMode; use `useGSAP`/`gsap.context`.
4. Content invisible without JS: hidden state set in JS rather than under a `.js` class.
5. Janky scrub: animating layout or large blur; run `../wm-animation-debugging/scripts/frame_probe.py --scroll --cpu-throttle 4`.
