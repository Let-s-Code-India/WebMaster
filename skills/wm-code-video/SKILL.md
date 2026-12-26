---
name: wm-code-video
description: Creates website videos with code instead of cameras or paid generators. Builds deterministic HTML, canvas, SVG or WebGL scenes driven by a time function, renders them frame by frame in a headless browser with a resumable job, encodes H.264 and WebM with poster frames, loops seamlessly, and sizes every job from the machine's measured benchmark so it fits Lite, Standard or Pro environments. Use when a site needs a hero background loop, product teaser, animated explainer, kinetic typography clip or social video, when a client wants video but no footage exists, or when video must match the brand palette exactly. Can add a voice-over and use Kaggle for bigger renders.
---

# Code-made video

**Paths.** Every path here starts from this skill's own folder (the one holding `SKILL.md`), and `../<skill-name>/` is a neighbouring skill. Run a script by its full path while staying in the user's project folder, so output lands in the project. If a neighbouring skill is not installed, say so instead of guessing another location.

A video is a function from time to pixels. Write that function as a web page, sample it at every frame, and encode the result. The output is exactly on brand, tiny, loopable and reproducible.

## Operating contract

- Probe before promising: check which tools exist (code execution, browser, ffmpeg, network) and say what you could not verify.
- Measure before judging: prefer this skill's scripts and numeric checks to eyeballing; open screenshots only for flagged problems and the final review.
- Never invent facts such as versions, prices, quotas, API shapes, legal rules or quotes. Verify them, cite the source and date, or leave a clearly marked slot.
- Pair every prohibition with its replacement and apply the replacement.
- When the `web-master` skill is available, follow its routing, precedence order and release gate. Otherwise apply this order: safety, accessibility and law; client brand; these rules; reference databases; tool defaults.

## 1. When this is the right tool

| Situation | Choice |
|---|---|
| Hero background loop, abstract atmosphere, brand motion | Code-made video (this skill), or CSS/SVG animation if it is tiny |
| Kinetic typography, animated diagrams, number stories, UI mock walkthroughs built from components | Code-made video |
| Real people, real products, real places | The owner's footage in a labelled slot; code can wrap it with titles and grading |
| Photoreal or generative imagery | Needs an external model; keep a slot and say so |
| Very small decorative motion | CSS or SVG animation (`wm-animation-foundations`) |

**Longer than about 15 seconds?** Render in parts with `../web-master/scripts/video_batch.py`, which resumes after a stop; see `../web-master/references/batching.md`.

**Bigger jobs.** For long or 1080p video, or an English voice-over, offer Kaggle: see `../web-master/references/kaggle.md`. Everything here also works without it.

## 2. The determinism contract

Every pixel is a pure function of time `t`. The renderer calls `window.__wmSeek(t)` (or, for plain CSS and Web Animations scenes, pauses every animation and sets its `currentTime`). Therefore:

- No `Date.now()`, `performance.now()` for visuals, unseeded `Math.random()`, network requests, autoplay media or timers.
- Use seeded randomness (`mulberry32`) and closed-form easing, not accumulated state: `state(t)` must not depend on previous frames.
- Wait for fonts and images: set `window.__wmReady = true` (or a promise on `window.__wmReadyPromise`) when everything is loaded.
- Design loops as periodic functions: every moving thing completes a whole number of cycles per `DURATION`, so `state(0) == state(DURATION)`.
- Screen-recording a live page is not allowed: it drops frames, depends on machine speed and cannot resume.

Templates that follow the contract: `assets/scene-template.html` (three beats: title rises, rule draws, orbs drift) and `assets/hero-waves-loop.html` (seamless layered-band background with grain; edit its CSS variables to the project palette).

## 3. Size the job from the benchmark (never from guesses)

```
python3 ../web-master/scripts/capability_probe.py --bench --out probe.json     # measured ms per frame on this machine
python3 scripts/render_video.py plan --probe probe.json --width 1280 --height 720 --fps 30 --duration 12 --complexity 1.5
```

`plan` prints frames, estimated ms per frame, frames per tool call and total time. Rules:

1. Decide the creative need first (duration, resolution, fps), then check it against the measured budget.
2. Heavy scenes (large blurs, many shadows, WebGL, huge canvases) cost two to three times a flat scene: pass `--complexity`.
3. Render the first ten frames of the real scene, recompute, and tell the user the real estimate before the long run.
4. If the estimate is too long, lower fps (24 is fine for loops), resolution (720p suits backgrounds), or duration, and simplify the scene. Do not lower design quality.
5. Report the numbers you measured, not remembered figures. Ranges (5 to 15 s clips) are starting points to test.

Levels (`../web-master/references/capability-levels.md`): Lite environments render short clips in chunks; Standard and Pro can render longer or sharper clips and capture WebGL.

## 4. Render, encode, verify

```
python3 scripts/render_video.py frames --html scene.html --out frames --width 1280 --height 720 --fps 30 --duration 8 --time-limit 240
# exit code 3 = partial: run the SAME command again to resume
python3 scripts/render_video.py encode --frames frames --fps 30 --out out/hero --webm --poster
python3 ../wm-video-on-the-web/scripts/video_audit.py out/hero.mp4
python3 scripts/contact_sheet.py out/hero.mp4 --out out/sheet.png
```

- `frames` is resumable and respects `--time-limit` so a call never exceeds the tool limit. JPEG frames (quality 92) are fastest; use `--format png` for flat graphics or when gradients show banding. `--scale 2` supersamples for crisper text (four times the pixels).
- `encode` writes H.264 (`yuv420p`, `+faststart`, no audio) and, optionally, VP9 WebM plus poster JPEG and WebP. Adjust `--crf` (higher means smaller).
- `contact_sheet.py` produces one image of six frames and the first-versus-last difference (near zero means a seamless loop). Look at the sheet once, not at every frame.
- Check the audit: codec, size, faststart, duration, loop seam. Fix by scene or encoding, not by excuses.

## 5. Designing a scene that looks professional

1. **Storyboard in beats** (title, build, hold, resolve) with durations before coding; hero loops use ambient motion with no narrative beats.
2. **Tokens, not hexes:** colours and fonts from the project palette and pairing; embed fonts (`document.fonts.ready` before render).
3. **Hierarchy and restraint:** one focal element; slow large movements; 20 to 30 percent of the frame empty; consistent easing (see `references/scene-authoring.md`).
4. **Safe areas:** keep text 5 percent inside edges; for vertical formats (9:16) respect platform UI zones.
5. **Motion blur and smoothness:** for fast movement render at higher fps and blend, or keep speeds low; 24 to 30 fps is enough for calm motion.
6. **Texture:** subtle seeded grain and vignette make flat graphics feel finished (see `hero-waves-loop.html`).
7. **Typography motion:** line masks, per-word stagger, number counters computed from `t`; never rely on CSS transitions (they run in real time).
8. **Aspect ratios:** 16:9 for hero, 9:16 for stories/reels, 1:1 for feeds; render each from the same scene with a layout switch.
9. **Audio:** none by default for background video. If audio is needed, mix with ffmpeg from licensed or generated sources and keep it optional on the page.
10. **Captions:** speech needs WebVTT captions and a transcript.

## 6. Techniques by scene type

| Scene | Approach |
|---|---|
| Abstract background loop | Canvas 2D bands or shapes with periodic phase (`hero-waves-loop.html`); closed paths for drifting accents |
| Kinetic title card | HTML text with `transform`/`opacity` computed from eased progress; line masks; seeded sparkle-free motion |
| Diagram build | SVG paths with `stroke-dashoffset` driven by `t`; labels fade after their lines |
| Data story | Counters and bars from data arrays with easing; direct labels |
| UI walkthrough | Real components rendered at fixed states stepped by time; cursor drawn as an element |
| 3D or shader | `window.__wmSeek` sets uniforms and renders once; create the WebGL context with `preserveDrawingBuffer: true` |
| Photo-based ken-burns | Slow scale (under 8 percent) and pan on real photos supplied by the owner |

## 7. Failure handling

| Problem | Fix |
|---|---|
| Tool call times out | Use `--time-limit`, re-run to resume; check exit code 3 |
| Fonts differ from the page | Wait for `document.fonts.ready`; embed or install fonts |
| Frames identical | The scene ignores `__wmSeek`; confirm the function updates the DOM/canvas synchronously |
| Flicker or popping | Hidden dependence on previous frames or randomness; make `state(t)` pure |
| Loop jumps at the seam | Non-integer cycles per loop; fix periods; check `contact_sheet.py` difference |
| Banding in gradients | PNG frames, add grain, avoid long smooth gradients on large areas |
| File too heavy | Raise CRF, lower fps or size, shorten, simplify details; WebM is usually smaller |
| Render too slow | Lower resolution or complexity; reduce overdraw and blur; split into chunks or move to a stronger environment |

## 8. Hand-off

Deliver `hero.mp4`, `hero.webm`, poster images, the scene HTML and render command in the README, the benchmark numbers used, and the placement markup from `wm-video-on-the-web`. Mention any assumptions (fps, resolution) and what a stronger environment would add.

## 9. Agent pitfalls

- Promising durations or resolutions before measuring.
- Recording the screen instead of seeking by time.
- Using real-time CSS transitions in a scene.
- Forgetting the poster, faststart and a muted-autoplay-safe file.
- Encoding audio into a silent background video.
- Looking at every frame instead of one contact sheet.

## Scripts, assets and references

- `scripts/render_video.py`: `frames` (resumable seek-based capture), `encode` (MP4/WebM/poster), `plan` (sizing from the probe).
- `scripts/contact_sheet.py`: one-image review and loop-seam difference.
- `assets/scene-template.html`, `assets/hero-waves-loop.html`: contract-compliant scenes.
- `references/scene-authoring.md`: easing library, timeline helpers, text and SVG techniques, WebGL capture, looping maths.
