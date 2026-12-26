# Measurement snippets

Paste into the browser console (or run through automation) to get numbers instead of impressions.

## Contents
1. Frame time logger
2. Long tasks and long animation frames
3. Layout shift sources
4. Which animations are running
5. Finding forced reflows
6. DevTools settings worth turning on
7. Memory leak check
8. Throttling

## 1. Frame time logger

```js
(() => {
  const d = []; let last = performance.now(); let on = true;
  const tick = (t) => { d.push(t - last); last = t; if (on) requestAnimationFrame(tick); };
  requestAnimationFrame(tick);
  window.stopFrames = () => { on = false; const s = [...d].slice(1).sort((a, b) => a - b); const p = (q) => s[Math.floor(q * (s.length - 1))];
    console.table({ frames: s.length, mean: +(s.reduce((a, b) => a + b, 0) / s.length).toFixed(1), p50: p(0.5), p95: p(0.95), worst: s[s.length - 1], over33ms: s.filter(x => x > 33.4).length }); };
})();
// scroll or interact for a few seconds, then call stopFrames()
```

## 2. Long tasks and long animation frames

```js
new PerformanceObserver((l) => l.getEntries().forEach((e) => console.log('longtask', Math.round(e.duration), 'ms'))).observe({ type: 'longtask', buffered: true });
try { new PerformanceObserver((l) => l.getEntries().forEach((e) => console.log('LoAF', Math.round(e.duration), 'ms', e.scripts.map((s) => s.sourceURL + ':' + s.invoker)))).observe({ type: 'long-animation-frame', buffered: true }); } catch (e) { console.log('long-animation-frame not supported here'); }
```

## 3. Layout shift sources

```js
new PerformanceObserver((l) => l.getEntries().forEach((e) => { if (!e.hadRecentInput) console.log('CLS', e.value.toFixed(4), e.sources.map((s) => s.node)); }))
  .observe({ type: 'layout-shift', buffered: true });
```

Click the logged node references in DevTools to see which elements moved.

## 4. Which animations are running

```js
document.getAnimations().map((a) => ({ type: a.constructor.name, target: a.effect.target, name: a.animationName || a.transitionProperty, state: a.playState }));
```

Use it to confirm that a transition or keyframe animation targets only `transform` and `opacity` (inspect `a.effect.getKeyframes()`).

## 5. Finding forced reflows

In the Performance panel, record while the glitch happens and look for red "Forced reflow" or purple "Recalculate Style / Layout" blocks inside event handlers or animation frames. The call stack names the line that reads layout (`offsetHeight`, `getBoundingClientRect`, `scrollTop`) after a style write. Batch reads before writes or use FLIP.

## 6. DevTools settings worth turning on

- Rendering tab: Paint flashing (what repaints), Layout Shift Regions, Frame Rendering Stats, Layer borders.
- Performance panel: CPU throttling 4x or 6x, network throttling, screenshots.
- Layers panel: count promoted layers and memory.
- Performance insights or Lighthouse: LCP, CLS, INP, long tasks.

## 7. Memory leak check

Take a heap snapshot, navigate away and back (or open and close the animated component) several times, force garbage collection, take another snapshot and compare detached DOM nodes and listener counts. Growth per cycle indicates missing cleanup of observers, tickers, timelines or canvases.

## 8. Throttling

DevTools: Performance, gear icon, CPU 4x slowdown. Automation: the probe uses the DevTools protocol command `Emulation.setCPUThrottlingRate` (`--cpu-throttle 4`). Real devices remain the final test.
