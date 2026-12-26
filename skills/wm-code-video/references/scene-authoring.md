# Scene authoring

> Paths in this file start from the skill folder (the one holding `SKILL.md`), not from this file's folder.

Helpers and techniques for deterministic scenes.

## Contents
1. Timeline helpers
2. Easing library
3. Looping mathematics
4. Text motion
5. SVG line drawing and diagrams
6. Counters and data
7. WebGL and canvas capture
8. Quality checklist

## 1. Timeline helpers

```js
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const map = (x, a, b) => clamp((x - a) / (b - a));              // progress of x between a and b
const lerp = (a, b, k) => a + (b - a) * k;
const beat = (t, start, dur, ease = easeOutCubic) => ease(map(t, start, start + dur));
// usage: el.style.opacity = beat(t, 0.4, 0.8)
```

Plan beats in seconds on a table (start, duration, element, easing); scenes read like the plan.

## 2. Easing library

```js
const easeOutCubic = (x) => 1 - Math.pow(1 - x, 3);
const easeInOutCubic = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
const easeOutExpo = (x) => (x === 1 ? 1 : 1 - Math.pow(2, -10 * x));
const easeInOutSine = (x) => -(Math.cos(Math.PI * x) - 1) / 2;
const spring = (x, damping = 0.6, freq = 4) => 1 - Math.exp(-6 * damping * x) * Math.cos(freq * Math.PI * x); // for playful brands, small elements
```

Use one family per scene: out-cubic or out-expo for entrances, in-out-sine for ambient drifts.

## 3. Looping mathematics

A loop of length D is seamless when each periodic term completes a whole number of cycles:

```js
const p = (t % D) / D;                    // 0..1
const x = A * Math.sin(2 * Math.PI * (n * p) + phase);   // n integer
```

For non-periodic entrances inside a loop, fade the whole scene from and to the same state at the boundary, or hold the entrance outside the looping region and export only the periodic segment. Verify with `contact_sheet.py` (first-versus-last difference near zero).

## 4. Text motion

- Split headlines into lines by hand (measure and fix them once); animate each line wrapper with `overflow: clip` and the inner span by `translateY(105% -> 0)`.
- Per-word stagger: `delay_i = i * 0.06`; progress `beat(t, start + delay_i, 0.7)`.
- Avoid animating `letter-spacing` or font-size; scale transforms on large display text are acceptable at modest ranges.
- Wait for fonts before measuring: `await document.fonts.ready`.

## 5. SVG line drawing and diagrams

```js
const path = document.querySelector('#route'); path.setAttribute('pathLength', 1);
path.style.strokeDasharray = 1;
window.__wmSeek = (t) => { path.style.strokeDashoffset = 1 - beat(t, 0.5, 1.6, easeInOutCubic); };
```

Label elements appear after their lines complete; keep labels horizontal and measured (`../wm-svg-and-image-pipeline/scripts/svg_fit_check.py`).

## 6. Counters and data

```js
const value = Math.round(lerp(0, 1234567, beat(t, 1.0, 1.2)));
el.textContent = value.toLocaleString('en-IN');
```

Bars and lines come from a data array; compute geometry from the array and progress, not from stored previous frames.

## 7. WebGL and canvas capture

- Create contexts with `preserveDrawingBuffer: true` while capturing so screenshots read the drawn frame.
- Render exactly once per `__wmSeek(t)` call, after setting all uniforms for time `t`; do not run a free-running animation loop.
- Software WebGL in a headless browser is slow: benchmark the scene, lower resolution, or use `--scale 1`.
- Canvas 2D: draw everything from scratch each call (clear, then paint); avoid accumulating trails unless you recompute them from `t`.

## 8. Quality checklist

1. First frame and last frame are intentional (poster-worthy first frame).
2. Motion has one focal point and consistent easing.
3. Text readable at the target size, inside safe margins, AA contrast.
4. No flicker between adjacent frames (compare three consecutive frames).
5. Loop seam verified (if looping).
6. File size within the audit budget; poster provided.
7. Scene source and render command saved in the repo.
