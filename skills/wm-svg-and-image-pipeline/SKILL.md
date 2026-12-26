---
name: wm-svg-and-image-pipeline
description: Produces original website imagery with code so pages are never text only. Covers an SVG-first asset pipeline (seeded palette-driven art generator, illustration and pattern recipes, brand ghost layers, grain, duotone), measured text fitting, font embedding, SVG to PNG/WebP/AVIF rendering, responsive image variants with blur-up placeholders, icon and favicon sets, OG images, real-photo slots and AI image prompts. Use when a site needs hero art, illustrations, social cards, textures, icons or any images, when images look generic or stock-like, or when exporting and optimising images for the web.
---

# SVG and image pipeline

**Paths.** Every path here starts from this skill's own folder (the one holding `SKILL.md`), and `../<skill-name>/` is a neighbouring skill. Run a script by its full path while staying in the user's project folder, so output lands in the project. If a neighbouring skill is not installed, say so instead of guessing another location.

Most generated sites are text because images feel hard. In code they are not: SVG is a text format, a browser renders it, and scripts measure it. This skill makes original, brand-consistent imagery a normal part of every build.

Make many images a few at a time and record progress as in `../web-master/references/batching.md`.

For large image batches or GPU image work, see `../web-master/references/kaggle.md`.

## Operating contract

- Probe before promising: check which tools exist (code execution, browser, ffmpeg, network) and say what you could not verify.
- Measure before judging: prefer this skill's scripts and numeric checks to eyeballing; open screenshots only for flagged problems and the final review.
- Never invent facts such as versions, prices, quotas, API shapes, legal rules or quotes. Verify them, cite the source and date, or leave a clearly marked slot.
- Pair every prohibition with its replacement and apply the replacement.
- When the `web-master` skill is available, follow its routing, precedence order and release gate. Otherwise apply this order: safety, accessibility and law; client brand; these rules; reference databases; tool defaults.

## 1. The pipeline

```
asset plan -> spec (JSON/params) -> SVG (generator or template) -> fit check -> render -> optimise -> place with srcset
```

| Step | Tool |
|---|---|
| Plan every section's visual (`ASSET_PLAN.md`) | `wm-discovery-and-prd` |
| Generate abstract art from a palette and a seed | `scripts/generate_art.py` |
| Author illustrations, patterns, social cards | SVG recipes in `references/illustration-recipes.md` |
| Embed fonts so text renders everywhere | `scripts/embed_font.py` |
| Measure text overflow, margins, overlaps | `scripts/svg_fit_check.py` |
| Render SVG to PNG, WebP or JPEG in a real browser | `scripts/render_svg.py` |
| Responsive variants, AVIF/WebP, blur-up placeholder, `<picture>` markup | `scripts/make_responsive.py` |

Make it data-driven: keep content in JSON, templates in SVG, and a small build script that loops over items, checks fit, renders and reports `ok` or `CHECK`. Re-render only what changed.

## 2. What to produce (visual vocabulary)

| Asset | Method |
|---|---|
| Hero art, section backdrops | `generate_art.py` styles (arcs, waves, bars, mosaic) in the project palette, optionally with grain |
| Brand ghost layer (large, blurred, low-opacity logo or monogram behind content) | Recipe in `illustration-recipes.md` |
| Diagrams and data graphics | Hand-built SVG with tokens, direct labels, no chart junk |
| Textures | Grain (`feTurbulence`), halftone and line patterns, paper tone |
| Illustrations | Geometric or line vocabulary tied to the brand's objects; consistent stroke width and corner style |
| Photo treatments | Duotone or tinted grading to match the palette; real photo slots where faces or products must be authentic |
| Social cards and OG images (1200x630) | Template with measured text, rendered to PNG/JPEG |
| Icons | One family or a custom set on a 24 px grid, consistent stroke and caps, `currentColor` |
| Favicons | SVG favicon plus PNG 192 and 512, an Apple touch icon (180) and a maskable icon |

## 3. Authoring rules for SVG

1. Always a `viewBox`; no fixed pixel sizes inside; no external references (images, fonts, CSS).
2. Colours from tokens (the palette): either hard-coded values from the generated palette or CSS variables for inline SVG; use `currentColor` for icons.
3. Text: embed fonts (`embed_font.py`) or convert to outlines; otherwise the browser substitutes silently and metrics change. Keep text in a safe margin (4 percent of the shorter side) and give each `<text>` a `data-max-width` so `svg_fit_check.py` can enforce it.
4. Keep filters (`feGaussianBlur`, `feTurbulence`) on static art; rasterise to PNG/WebP if the art animates or sits on a long page. Avoid large animated filters.
5. Reuse with `<symbol>` and `<use>`; group logically with meaningful ids.
6. Accessibility: informative graphics get `role="img"` and a `<title>`; decorative ones get `aria-hidden="true"`.
7. Optimise with SVGO (install with `npm install --save-dev --save-exact svgo@4.1.0`, run `./node_modules/.bin/svgo`; check its current options) after the design is final, never before the fit check.
8. Keep each SVG under roughly 30 to 50 KB unless it is a rendered source; large detail belongs in raster.

## 4. Measured QA instead of screenshots

```
python3 scripts/svg_fit_check.py poster.svg            # prints CHECK lines for overflow, margin and overlap
python3 scripts/render_svg.py poster.svg poster.png --scale 2
```

Open the PNG only when the checker prints CHECK or for the final review. For a batch, render a contact sheet at low resolution and look once. Always compare the generated image against the palette (`wm-color-and-themes`) and, for text on art, run `../wm-color-and-themes/scripts/contrast.py` on the lightest and darkest regions under the text.

## 5. Generating art with a seed

```
python3 scripts/generate_art.py --style waves --palette vermilion-ink --mode light --seed 7 --grain --out hero.svg
python3 scripts/generate_art.py --style arcs  --palette midnight-brass --mode dark --seed 9 --out section.svg
python3 scripts/generate_art.py --list
```

Same seed gives the same file, so art is reproducible and version-controllable. Pick a style by feeling: waves for landscapes, depth and calm; arcs and mosaic for modular, Bauhaus-like confidence; bars for ledgers, finance and growth stories. Try several seeds, choose deliberately, then keep the seed in `ASSET_PLAN.md`. Use `--colors` with six hex values (bg, quiet, mid, brand, accent, ink) to match a client's own palette.

## 6. Responsive delivery

```
python3 scripts/make_responsive.py hero.png --out public/img --widths 480,800,1200,1600 --formats avif,webp,jpeg --alt "Hills at dawn" --sizes "100vw"
```

Result: variants without upscaling, a `<picture>` snippet, dimensions for `width`/`height`, and an inline blur-up placeholder. Rules: set `width`/`height` (prevents layout shift); keep the above-the-fold (LCP) image eager with `fetchpriority="high"` and everything else `loading="lazy"`; use `sizes` that match the layout; serve AVIF and WebP with a JPEG or PNG fallback; keep individual hero images in the tens of kilobytes where art allows (vector art compresses extremely well).

## 7. Real photographs, stock and AI images

- Faces, products, places and testimonials must be real: use labelled slots (`[[REAL: ...]]`) and brief the owner on size, ratio and light.
- If the owner supplies photos, treat them consistently (crop ratios, colour grading toward the palette, one shadow style).
- For stock or AI-generated images: verify the licence, record the source in the hand-off, keep a consistent style across the set, and never imply real people or events. State that AI-generated images are generated.
- When asked for generated imagery without an image model available, produce SVG art with the generator and say so; do not pretend a photograph exists.

## 8. Icons and favicons

Draw icons on a 24x24 grid, 1.5 to 2 px stroke, round caps and joins, consistent corner radius and optical sizing; export as a sprite (`<symbol>`) or inline. If using an existing family, choose it deliberately and verify its licence. Favicon set: `favicon.svg`, `icon-192.png`, `icon-512.png`, `apple-touch-icon.png` (180), and a maskable icon with a safe zone (content within the central 80 percent).

## 9. Agent pitfalls

- Shipping a page with no imagery and justifying it as "clean".
- Using emoji, icon rows or stock-style decoration instead of original visuals.
- Rendering text in fonts that are not embedded.
- Exporting giant PNGs; forgetting responsive variants and dimensions.
- Using gradient blobs and orbs as the default background art.
- Viewing every render instead of measuring.
- Inventing photography or customers.

## Scripts and references

- `scripts/generate_art.py`: seeded, palette-driven SVG art (arcs, waves, bars, mosaic) with optional grain.
- `scripts/render_svg.py`: browser-accurate SVG to PNG/WebP/JPEG.
- `scripts/svg_fit_check.py`: text overflow, safe margin and overlap measurement.
- `scripts/embed_font.py`: base64 WOFF2 embedding.
- `scripts/make_responsive.py`: responsive variants, AVIF/WebP, placeholder, markup.
- `references/illustration-recipes.md`: tested SVG recipes (brand ghost, grain, duotone, halftone, line draw, social card).
