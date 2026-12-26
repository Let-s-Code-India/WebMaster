---
name: wm-webgl-and-3d
description: Adds WebGL, shader and 3D scenes to websites responsibly. Decides when 3D is worth its cost, chooses between three.js, React Three Fiber, raw WebGL and shader backgrounds, sets performance budgets (pixel ratio cap, off-screen pause, draw calls, texture and model compression), provides tested helpers for a grainy shader background and a well-behaved three.js scene, plans fallbacks and reduced-motion behaviour, integrates with scroll, and debugs black screens, blur and context loss. Use when a site needs an immersive hero, product viewer, particle or shader effect, or any canvas-based graphics.
---

# WebGL and 3D

**Paths.** Every path here starts from this skill's own folder (the one holding `SKILL.md`), and `../<skill-name>/` is a neighbouring skill. Run a script by its full path while staying in the user's project folder, so output lands in the project. If a neighbouring skill is not installed, say so instead of guessing another location.

3D can make a site unforgettable or unusable. The craft is choosing the lightest technique that delivers the effect, and making it degrade gracefully.

## Operating contract

- Probe before promising: check which tools exist (code execution, browser, ffmpeg, network) and say what you could not verify.
- Measure before judging: prefer this skill's scripts and numeric checks to eyeballing; open screenshots only for flagged problems and the final review.
- Never invent facts such as versions, prices, quotas, API shapes, legal rules or quotes. Verify them, cite the source and date, or leave a clearly marked slot.
- Pair every prohibition with its replacement and apply the replacement.
- When the `web-master` skill is available, follow its routing, precedence order and release gate. Otherwise apply this order: safety, accessibility and law; client brand; these rules; reference databases; tool defaults.

## 1. Decide: is 3D worth it?

| Goal | Better option than full 3D | Use WebGL when |
|---|---|---|
| Atmospheric hero background | CSS/SVG gradient with grain, or a code-made video loop (`wm-code-video`) | You need continuous, resolution-independent, interactive fluidity: use a shader background |
| Product showcase | High-quality image sequence or short video | Users must rotate, zoom or configure the product |
| Data visualisation | SVG or Canvas 2D | Tens of thousands of points or 3D relationships |
| "Wow" intro | Strong typography and one scroll moment | The brand is about 3D, games, architecture or spatial products |

Rule: if a looped video or an image does the job, ship that. WebGL adds payload, battery drain, accessibility work and a fallback requirement.

## 2. Choose the stack

| Need | Choice |
|---|---|
| A full-screen generative background | `assets/shader-background.js` (raw WebGL2, about 100 lines, no dependencies) |
| A handful of meshes, lights, a model viewer | three.js with `assets/three-minimal.js` |
| React application with 3D | React Three Fiber (+ drei helpers); use `frameloop="demand"` when the scene is mostly static |
| Many identical objects | Instancing (`InstancedMesh`) |
| Visual effects with post-processing | Only on capable devices; provide a no-post fallback |
| Designer-driven scenes | Export glTF and optimise it; or a tool-exported scene with a bundle-size check |

Verify package versions and current APIs before use (`npm view three version`); APIs change between releases.

## 3. Performance rules

1. **Cap device pixel ratio** at 2 (lower for fragment-heavy shaders: render at 0.5 to 0.75 scale and let CSS scale up).
2. **Pause when not visible:** IntersectionObserver for the canvas, `visibilitychange` for tabs; render a single frame under reduced motion. Both helpers do this.
3. **Budget draw calls and triangles for mid-range phones** (as a starting guideline: tens of draw calls, a few hundred thousand triangles); measure with `renderer.info`.
4. **Reuse geometries and materials; instance repeated meshes; dispose** geometry, materials and textures when removing objects. The three helper disposes everything on teardown.
5. **Textures:** size to display need, compress (KTX2/Basis where tooling allows, otherwise WebP), generate mipmaps, avoid huge alpha textures.
6. **Models:** glTF binary, mesh compression (Draco or meshopt), merged materials, baked lighting where possible. Use a glTF optimisation tool and read its `--help` for current options.
7. **Lighting and effects:** prefer baked or environment lighting over many dynamic lights; avoid real-time shadows and heavy post-processing on mobile.
8. **Colour management:** set `renderer.outputColorSpace = THREE.SRGBColorSpace`; textures that hold colour are sRGB; data textures are linear. Wrong settings cause washed-out or too-dark scenes.
9. **Avoid per-frame allocations** (new vectors, arrays) inside render loops.
10. **Bundle size:** import only what you use; load the 3D code lazily after the page is interactive (dynamic import on intersection).

## 4. Fallbacks and failure handling (required)

- Detect WebGL2 (`canvas.getContext('webgl2')`). If it fails, show a static poster image or CSS background: `shaderBackground()` returns `null` for that purpose.
- Handle `webglcontextlost` and `webglcontextrestored`; avoid creating many contexts on one page (browsers cap them).
- `prefers-reduced-motion`: render a still frame or show the poster; remove autonomous camera moves.
- Low-power or slow devices: reduce scale, disable post-processing, or fall back to the poster.
- Provide a text alternative: the canvas gets `role="img"` with `aria-label`, or `aria-hidden="true"` when decorative; interactive scenes need keyboard controls and visible instructions.

## 5. Shader backgrounds

`assets/shader-background.js` renders a slow, grainy, domain-warped noise gradient mixing three palette colours, tested for compilation, animation and clean teardown. Choose colours from `wm-color-and-themes` tokens (dark base, mid tone, small accent) and keep text on top at AA contrast by checking the darkest and lightest regions with `../wm-color-and-themes/scripts/contrast.py`. Add a CSS fallback behind the canvas. Typical use is a hero background behind a headline; it should cover the viewport but never carry essential content.

## 6. three.js scenes

`assets/three-minimal.js` creates renderer, scene and camera with correct colour space, a capped pixel ratio, resize handling, off-screen and hidden-tab pausing, reduced-motion behaviour and full disposal. Add objects to `scene`, animate in `onFrame(dt, t)` using elapsed time, and call `dispose()` on route change or unmount.

## 7. Scroll integration

Drive scene state from scroll progress through a variable updated by ScrollTrigger or a scroll-driven timeline, and read that variable inside `onFrame` (do not run a second render loop). Keep the canvas `position: sticky` or fixed behind content, and keep text in the DOM. See `wm-scroll-and-motion-choreography`.

## 8. Capturing a scene as video or poster

For hero videos or poster frames from a WebGL scene, expose a deterministic `window.__wmSeek(t)` that sets scene state for time `t` and renders once, create the context with `preserveDrawingBuffer: true` while capturing, and render with `../wm-code-video/scripts/render_video.py`. Software rendering is slow: size the job from the capability probe.

## 9. Debugging

| Symptom | Checks |
|---|---|
| Black or empty canvas | Canvas has non-zero CSS size; camera position and near/far planes; lights present for lit materials; texture paths and CORS; shader compile logs; `gl.getError()`; context not lost |
| Washed-out or too-dark colours | Colour space and tone mapping settings; sRGB textures; lighting intensity |
| Blurry on retina | Pixel ratio set; canvas backing size matches CSS size times DPR |
| Low frame rate | Pixel ratio, fragment shader cost, post-processing, draw calls (`renderer.info`), shadows |
| Memory grows | Missing `dispose()`; textures kept alive; many contexts |
| Works on desktop, fails on phone | Precision qualifiers, texture size limits, too many uniforms, power-saving modes |
| Canvas does not resize | ResizeObserver on the canvas; `setSize(w, h, false)` so CSS controls layout |

## 10. Agent pitfalls

- Choosing 3D when a video or image would do.
- No fallback, no reduced-motion handling, no cleanup.
- Rendering at full device pixel ratio on large screens.
- Loading large unoptimised models and textures.
- Using a second `requestAnimationFrame` loop alongside the library's loop.
- Placing essential content only inside the canvas.

## Assets and references

- `assets/shader-background.js`: WebGL2 grain-noise gradient background (tested).
- `assets/three-minimal.js`: disciplined three.js scene factory (tested with three r187).
- `references/webgl-recipes.md`: usage snippets, React Three Fiber pattern, asset pipeline, black-screen checklist.
