# Motion recipes: usage

The tested helpers live in `assets/motion-recipes.js` and `assets/motion-recipes.css`. Copy them into the project (`src/motion/`) and import what you need.

## Contents
1. Setup
2. Scroll reveal with stagger
3. FLIP for layout changes
4. Accordion without animating height
5. Number counters
6. Safe animation loop
7. Web Animations API patterns
8. View Transitions with fallback
9. Reduced-motion helper
10. Line mask headline reveal
11. Gotchas found in testing

## 1. Setup

In `<head>`, before CSS loads, mark JavaScript availability so content never stays hidden if scripts fail:

```html
<script>document.documentElement.classList.add('js')</script>
<link rel="stylesheet" href="/motion/motion-recipes.css">
<script type="module">
  import { revealOnScroll, stagger } from '/motion/motion-recipes.js';
  stagger(document.querySelector('.feature-list'), 80);
  revealOnScroll();
</script>
```

Mark elements with `data-reveal`. Under reduced motion, or without IntersectionObserver, everything is revealed immediately.

## 2. Scroll reveal with stagger

`stagger(container, 80)` writes `--i` on children; the CSS turns `--i` and `--stagger` into transition delays. Keep total stagger under about 600 ms: with 80 ms steps, no more than seven items per group.

## 3. FLIP for layout changes

```js
import { flip } from './motion-recipes.js';
await flip(card, () => card.classList.toggle('is-expanded'), { duration: 400 });
```

`flip` measures before and after, then animates only `transform`. Scale distorts child content: for cards with text, animate position and use `clip-path` or the grid trick for size.

## 4. Accordion without animating height

```html
<div class="acc" data-open="false"><div class="acc-inner">...</div></div>
```

Toggle `data-open` between `"true"` and `"false"` and keep `aria-expanded` on the button in sync. The wrapper animates `grid-template-rows` from `0fr` to `1fr`, so the content height is never measured by script.

## 5. Number counters

```js
countUp(el, 1234567, { duration: 1400 });   // 12,34,567 in en-IN grouping
countUp(el, 99.5, { format: (n) => n.toFixed(1) + '%' });
```

Start counters when they enter the viewport (use the same IntersectionObserver pattern), and set the final text for assistive tech via `aria-label` on the element if the animation would be read mid-count.

## 6. Safe animation loop

```js
const loop = createLoop((dt, t) => { sprite.style.transform = `translateX(${Math.sin(t) * 40}px)`; });
loop.start();            // pauses automatically while the tab is hidden
// later
loop.destroy();
```

`dt` is clamped to 50 ms so a paused tab never causes a jump. Stop loops when the element leaves the viewport.

## 7. Web Animations API patterns

```js
const a = el.animate(
  [{ opacity: 0, transform: 'translateY(12px)' }, { opacity: 1, transform: 'none' }],
  { duration: 420, easing: 'cubic-bezier(.2,.7,.2,1)', fill: 'both' }
);
await a.finished;        // resolves when done
a.commitStyles();        // write final state if you cancel later
a.cancel();
```

For exit animations remove the element only after `await el.animate(...).finished`.

## 8. View Transitions with fallback

```js
function transition(update) {
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (!document.startViewTransition || reduce) return update();
  return document.startViewTransition(() => update()).finished;
}
```

Name shared elements with `view-transition-name: product-image;` (unique per page at a time). Feature support differs by browser and version: always feature-detect and verify against current compatibility data.

## 9. Reduced-motion helper

```js
export const reduce = matchMedia('(prefers-reduced-motion: reduce)');
reduce.addEventListener('change', () => { /* stop or start loops, pause video */ });
```

CSS-only sites rely on the media block in `motion-recipes.css`. JavaScript animation libraries need an explicit check before creating timelines.

## 10. Line mask headline reveal

```html
<h1 data-reveal-lines>
  <span class="line"><span style="--i:0">Books kept</span></span>
  <span class="line"><span style="--i:1">for small harbours</span></span>
</h1>
```

Add `is-revealed` to the heading (or each `.line`) from your observer. Split lines with a tested method (measure with `Range.getClientRects()` after fonts load, re-split on resize) and keep an `aria-label` with the full text on the heading when you split into many spans.

## 11. Gotchas found in testing

- A negative bottom `rootMargin` stops elements at the very end of the page from ever intersecting. The helper reveals pending elements when the user reaches the bottom; reproduce this fix in any custom observer.
- Test harnesses that evaluate a string expression returning a function may call that function (cleanup callbacks). Wrap calls in an arrow function.
- `toLocaleString('en-IN')` groups digits the Indian way (12,34,567); confirm the format your audience expects.
- Modules do not load from `file://` in Chromium: serve the folder over HTTP when testing.
