# Capability levels

> Paths in this file start from the skill folder (the one holding `SKILL.md`), not from this file's folder.

Web Master adapts to the machine it runs on. The level comes from measurement (`scripts/capability_probe.py --bench`), not from assumptions about the product name. The user may override ("use pro settings"), but never claim a level the probe contradicts.

## Contents
1. Level definitions
2. What to produce at each level
3. Sizing video from the benchmark
4. Time and effort message
5. If the probe cannot run
6. Environment notes

## 1. Level definitions

| Level | Probe result | Meaning |
|---|---|---|
| minimal | no browser, or no way to run code | Write code and specs only. No renders, no screenshots, no measured QA. Say that everything is unverified. |
| lite | browser present, small compute (fewer than 4 effective CPUs or under 8 GB RAM) | Full site work. Render images and short clips. Keep scenes light, work in resumable chunks, prefer measurement over screenshots. |
| standard | browser and ffmpeg, 4 or more CPUs, 8 GB or more RAM | Longer or higher-resolution clips, full viewport matrix, heavier scenes. |
| pro | 8 or more CPUs, 16 GB or more RAM (typically a developer machine) | Long renders, WebGL capture, parallel chunks, full CI and test setup. |

Level is also bounded by features: if ffmpeg is missing, video is off even on a powerful machine.

## 2. What to produce at each level

| Capability | minimal | lite | standard | pro |
|---|---|---|---|---|
| Static site, CSS and SVG animation | yes (unverified) | yes | yes | yes |
| SVG to PNG/WebP pipeline with fit checks | no | yes | yes | yes |
| Code-made video loop | no | 5 to 15 s, sized from benchmark | longer, up to 1080p | long form, 1080p to 4K, multiple takes |
| WebGL / shader hero | code only | simple scenes, DPR capped | moderate scenes | rich scenes and captured fallbacks |
| Responsive QA matrix | manual checklist | 3 widths, contact sheet | 4+ widths, reduced-motion and dark mode | full matrix plus CI |
| Test suite and CI | outline | smoke tests | unit + e2e | unit + e2e + visual regression + CI |

Lite is not a lesser design standard. It is a smaller render budget: the visual quality bar (palette, type, composition, motion design) is the same at every level.

## 3. Sizing video from the benchmark

The probe reports `capture_ms_per_frame` and `encode_ms_per_frame` for a moderately complex 1280x720 scene and a `video_plan` table for 480p, 720p and 1080p. Use it like this:

1. Decide the creative need first: duration (hero loops 5 to 15 s), resolution (720p is enough for a background; 1080p for a featured clip), fps (24 to 30).
2. frames = duration x fps. Estimated total time = frames x ms_per_frame at that resolution x a complexity multiplier (1.0 for flat shapes and text; 1.5 to 3 for heavy blur, many shadows, large canvases or WebGL).
3. Compare with the per-call budget (the probe default is 240 s to stay under a 300 s tool limit). If the job fits one call, run it; otherwise run `../wm-code-video/scripts/render_video.py frames --time-limit` repeatedly (it resumes) and encode at the end.
4. If the estimated total exceeds what the user will tolerate, reduce resolution, fps or duration, simplify the scene, or offer to continue in a stronger environment. State the estimate before starting.
5. Measure the first 10 frames of the real scene, update the estimate, and tell the user if it changed materially.

`python3 ../wm-code-video/scripts/render_video.py plan --probe probe.json --width 1920 --height 1080 --fps 30 --duration 12 --complexity 1.5` prints the plan.

Do not hard-code durations or resolutions in advance. Ranges in this pack are starting points to test against the benchmark.

## 4. Time and effort message

Give this once, in plain words, before long work:

> Quality work here takes time. For the best result use the highest effort setting available. I measured this environment: <level>, and a <duration>s clip at <resolution> should take about <estimate> to render. I will work in verified steps and report evidence at the end.

Do not apologise or hedge beyond this. If the user cannot wait, offer a smaller scope with the same design quality.

## 5. If the probe cannot run

List the tools you can call. Assume minimal if you cannot execute code. If you can execute code but the script fails, run the checks by hand: `node -v`, `python3 -V`, `ffmpeg -version`, `python3 -c "import playwright"`, and a one-frame browser screenshot. Record the result in `WM_STATE.md`.

## 6. Environment notes

- Chat sandboxes usually lack persistent servers: build static output and open it from `file://` for checks, or start a server and test within the same command.
- Network may be restricted to package registries; fonts, images and libraries must be installed locally or embedded, not fetched at render time.
- Developer machines have GPUs and more cores, but still apply budgets: the user's time matters.
- Other agents (IDE assistants, command-line agents) read the same `SKILL.md` files; scripts are plain Python 3 with optional Playwright and ffmpeg.
