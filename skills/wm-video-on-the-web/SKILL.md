---
name: wm-video-on-the-web
description: Delivers video on websites without hurting speed, accessibility or reliability. Covers hero and background video markup, codec and container choices, ffmpeg encoding recipes, posters and Largest Contentful Paint, lazy and visibility-based playback, autoplay policies, reduced-motion and pause controls, captions, social embeds, CDN and caching, and audits and playback checks. Use when adding any video to a page, converting GIFs, compressing or encoding clips, fixing videos that will not autoplay or load slowly, or auditing video weight and accessibility.
---

# Video on the web

**Paths.** Every path here starts from this skill's own folder (the one holding `SKILL.md`), and `../<skill-name>/` is a neighbouring skill. Run a script by its full path while staying in the user's project folder, so output lands in the project. If a neighbouring skill is not installed, say so instead of guessing another location.

Video is the heaviest asset on most pages and the easiest to get wrong. A small, well-encoded, correctly marked-up loop beats a large file every time.

## Operating contract

- Probe before promising: check which tools exist (code execution, browser, ffmpeg, network) and say what you could not verify.
- Measure before judging: prefer this skill's scripts and numeric checks to eyeballing; open screenshots only for flagged problems and the final review.
- Never invent facts such as versions, prices, quotas, API shapes, legal rules or quotes. Verify them, cite the source and date, or leave a clearly marked slot.
- Pair every prohibition with its replacement and apply the replacement.
- When the `web-master` skill is available, follow its routing, precedence order and release gate. Otherwise apply this order: safety, accessibility and law; client brand; these rules; reference databases; tool defaults.

## 1. Decide the role of the video

| Role | Behaviour | Budget guidance (starting points, test them) |
|---|---|---|
| Decorative background or hero loop | Muted, looping, autoplay when visible, no audio track, pause control, poster fallback | 5 to 15 s, 720p or less, a few MB at most (code-made loops are often under 1 MB) |
| Product or feature demo | User-initiated, controls, captions, audio allowed | 1080p max, streamed if long |
| Long-form content | Hosted player or HLS; facade before load | Do not self-host large files without streaming |
| Social embed (YouTube, Vimeo) | Click-to-load facade to avoid heavy third-party scripts and cookies before consent | Thumbnail first |

Prefer code-made loops (`wm-code-video`) for background motion: they are brand-exact, tiny and loop seamlessly.

## 2. Markup for a background loop

```html
<div class="hero-media" style="aspect-ratio: 16 / 9">
  <video data-bg autoplay muted loop playsinline preload="metadata"
         poster="/media/hero-poster.webp" width="1280" height="720">
    <source src="/media/hero.webm" type="video/webm">
    <source src="/media/hero.mp4" type="video/mp4">
  </video>
  <button type="button" data-video-toggle aria-pressed="false">Pause background video</button>
</div>
<script type="module">import { initBackgroundVideos } from '/media/bg-video.js'; initBackgroundVideos();</script>
```

Rules:
- `muted`, `playsinline`, `loop`, a `poster`, and explicit `width`/`height` or `aspect-ratio` (prevents layout shift). `object-fit: cover` on the video when it fills a container.
- Order sources from the smallest modern codec to the widest fallback, and always include H.264 MP4 for universal support. Do not rely on a `media` attribute on video `<source>` for responsive selection; choose the file in JavaScript from viewport and connection, or ship one lean file.
- No audio track in decorative video (`-an` when encoding).
- `assets/bg-video.js` (tested) plays only while visible, pauses in hidden tabs, keeps the poster under `prefers-reduced-motion`, honours Save-Data, and wires pause/play toggles. A visible pause control is required for motion that autoplays for more than five seconds (WCAG 2.2.2).
- Test that the page degrades: with JavaScript disabled the poster and the autoplay attribute still give a reasonable result.

## 3. Performance and Core Web Vitals

- The poster is usually the LCP candidate: give it `fetchpriority="high"` (preload it in `<head>`), serve WebP/AVIF, and size it to the container. Never lazy-load the first-viewport poster.
- Use `preload="metadata"` (or `none` for below-the-fold videos) so the video does not compete with critical resources.
- Below the fold: let the helper start playback only when visible; do not request the file earlier than needed.
- Reserve space with `aspect-ratio` to avoid CLS.
- Keep the file small: raise CRF, lower fps to 24, reduce resolution, shorten the loop. Measure with `video_audit.py`.
- Serve with correct `Content-Type`, byte-range support, long immutable caching for hashed filenames, and a CDN close to users (consider a Mumbai or Indian edge for Indian audiences).
- On slow or data-saving connections (`navigator.connection.saveData`, effective type) skip the video and keep the poster.

## 4. Encoding (full commands in `references/encoding-recipes.md`)

| Target | Codec | Notes |
|---|---|---|
| Universal | H.264 in MP4, `yuv420p`, `+faststart`, no audio | Required fallback; moov atom first so playback starts before download finishes |
| Smaller | VP9 WebM, optionally AV1 | Often a fraction of the size; check player support and encoder availability |
| Stills | WebP/AVIF posters | Extract a representative frame, not a transition frame |
| Old GIFs | Convert to MP4/WebM | Typically many times smaller than GIF |
| Long videos | HLS/DASH or a video host | Adaptive bitrate; poster and facade first |

Measured on an 8 s code-made 640x360 loop: GIF 221 KB, H.264 107 KB, VP9 24 KB, AV1 16 KB. Always encode a representative sample and compare.

## 5. Accessibility

- Auto-playing motion longer than five seconds needs a pause, stop or hide control; provide it and make it keyboard operable with `aria-pressed` state.
- Respect `prefers-reduced-motion`: show the poster and do not autoplay (the helper does this).
- Videos with speech need captions (`<track kind="captions" srclang="en" src="...vtt" default>`) and a transcript; essential visual information needs a text or audio description.
- Never autoplay with sound; do not trap focus in video controls; ensure custom controls have labels and visible focus.
- Flashing content: no more than three flashes per second.

## 6. Autoplay and platform behaviour

- Browsers allow autoplay when the video is muted (and, on iOS, `playsinline`). Low-power mode and data-saver modes can still block it: the poster must look finished, and you may offer a play button.
- Call `video.play()` only after checking the promise result (`.catch(() => {})`), because it can reject.
- Test on at least one real iOS and one Android device before sign-off when possible; otherwise list them as untested.

## 7. Embeds and third-party players

Use a facade (static thumbnail with a play button) that loads the player on click; use privacy-enhanced embed domains where available; gate third-party players behind consent if they set cookies; give the iframe a descriptive `title`; reserve space with `aspect-ratio`. Verify current embed options and consent requirements.

## 8. Audit and test

```
python3 scripts/video_audit.py hero.mp4 --max-mb 4 --max-seconds 15
python3 scripts/play_check.py --url http://localhost:4173            # videos must advance, be muted, have poster and playsinline
python3 scripts/play_check.py --url http://localhost:4173 --reduced-motion   # background videos must stay paused
```

`video_audit.py` checks codec, pixel format, faststart, size, duration, fps, even dimensions, bitrate, audio and loop seam. `play_check.py` loads the page in a browser and verifies real playback behaviour in both motion preferences. Serve over HTTP when pages use ES modules.

## 9. Agent pitfalls

- Shipping a large MP4 with sound as a background.
- Missing `muted`/`playsinline`, so autoplay fails or goes fullscreen on iPhones.
- No poster, no dimensions, no pause control, no reduced-motion handling.
- Lazy-loading the hero poster, which hurts LCP.
- Using GIFs for anything longer than a tiny icon.
- Assuming it plays because the file exists; always run `play_check.py`.

## Assets, scripts and references

- `assets/bg-video.js`: accessible visibility-based playback helper.
- `scripts/video_audit.py`: static file audit for web delivery.
- `scripts/play_check.py`: browser playback and reduced-motion verification.
- `references/encoding-recipes.md`: tested ffmpeg commands (H.264, VP9, AV1, posters, GIF conversion, trimming, HLS).
