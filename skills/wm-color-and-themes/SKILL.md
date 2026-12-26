---
name: wm-color-and-themes
description: Designs verified, professional colour systems. Explains why AI-built sites get cheap or garish colours, builds OKLCH tonal scales with tinted neutrals, one brand hue and a restrained accent, generates light and dark tokens with contrast checks, adapts a client's brand colour safely, and ships 15 curated rich palettes. Use when choosing or fixing colours, building themes or dark mode, when a site looks cheap, garish, muddy or AI-generated, when gradients or brand colours need judgement, or when contrast and chart colours need verification.
---

# Colour and themes

**Paths.** Every path here starts from this skill's own folder (the one holding `SKILL.md`), and `../<skill-name>/` is a neighbouring skill. Run a script by its full path while staying in the user's project folder, so output lands in the project. If a neighbouring skill is not installed, say so instead of guessing another location.

Good colour is a system with roles, budgets and measurements. This skill produces palettes that are rich, restrained and provably readable.

## Operating contract

- Probe before promising: check which tools exist (code execution, browser, ffmpeg, network) and say what you could not verify.
- Measure before judging: prefer this skill's scripts and numeric checks to eyeballing; open screenshots only for flagged problems and the final review.
- Never invent facts such as versions, prices, quotas, API shapes, legal rules or quotes. Verify them, cite the source and date, or leave a clearly marked slot.
- Pair every prohibition with its replacement and apply the replacement.
- When the `web-master` skill is available, follow its routing, precedence order and release gate. Otherwise apply this order: safety, accessibility and law; client brand; these rules; reference databases; tool defaults.

## 1. Why AI-chosen colours look bad

| Cause | Result | Cure in this skill |
|---|---|---|
| Colours chosen as hex strings, never seen | Muddy or clashing combinations | Generate scales from hue and chroma in OKLCH, which tracks perceived lightness |
| Training-data mode | Indigo/violet gradients, black and purple | Select by sector and mood from curated palettes |
| Every component picks its own hue | Rainbow soup | One brand hue, one accent, muted status colours |
| High chroma everywhere | Garish or neon | Chroma budget by area: low for large surfaces, high only for small accents |
| Pure white and black, grey neutrals | Sterile, cheap | Tinted neutrals toward the brand or a chosen warm/cool temperature |
| Same lightness steps for every hue | Uneven contrast | Lightness targets per step, chroma curve per step |
| Contrast never measured | Unreadable text, failed accessibility | `contrast.py` and generated token pairs that already pass |
| Dark mode = inverted light mode | Glaring, flat | Dark tokens rebuilt: tinted near-black, lighter and slightly less saturated accents |
| Gradients as decoration | The AI look | Flat fills; one-hue tonal shift if needed |

## 2. Method

1. **Pick the starting point.**
   - Client has a brand colour: run `palette_gen.py --brand "#hex"`; keep the hue, adapt lightness and chroma per role (section 6).
   - No brand: choose a palette id from the catalogue below, or generate from a hue chosen for the sector and mood.
2. **Generate and verify.**
   ```
   python3 scripts/palette_gen.py --name "Harbour" --brand "#355bb1" --neutral-hue 85 --accent-hue 38 --format both
   ```
   `--format css` prints variables for `:root`, `prefers-color-scheme: dark` and `[data-theme="dark"]`; `--format json` prints scales, tokens and every contrast check (non-zero exit if a required pair fails). Add `--dataviz 6` for categorical chart colours.
3. **Apply with an area budget (60-30-10).** About 60 percent neutral background and surface, 30 percent secondary neutrals and type, up to 10 percent brand and accent. Brand colour fills at most one primary action per view; accent is a pin-prick.
4. **Assign roles, not hexes.** Components consume tokens such as `--color-bg`, `--color-surface`, `--color-text`, `--color-text-muted`, `--color-border`, `--color-brand`, `--color-on-brand`, `--color-brand-text`, `--color-accent`, `--color-success-text`. Never hard-code hex in components.
5. **Verify pairs again after any manual edit.** `python3 scripts/contrast.py "#fg" "#bg"` (exit 1 on failure; `--min 3` for large text and UI boundaries).
6. **Review both themes** at the real sizes. Check images and illustrations against the background; grade photography toward the palette (duotone or a slight tint) instead of recolouring the UI to match a photo.

## 3. Token reference

| Token | Light usage | Dark usage |
|---|---|---|
| `bg` | page background (tinted off-white) | page background (tinted near-black) |
| `surface`, `surface-2` | cards, panels, inputs | raised surfaces one step lighter |
| `border`, `border-strong` | dividers; input outlines (3:1 against bg) | same roles, rebuilt for dark |
| `text`, `text-muted` | body (7:1 target) and secondary (4.5:1 minimum) | same |
| `brand`, `on-brand`, `brand-hover` | primary button fill, label, hover | lighter or more luminous step with a dark label |
| `brand-text` | links and brand-coloured text (4.5:1) | adjusted for dark |
| `accent`, `accent-text`, `accent-subtle` | secondary emphasis, highlights | adjusted |
| `success/warning/danger/info` `-bg`, `-text` | alerts, validation, badges (4.5:1 on their bg) | rebuilt |

The generator may choose a bright brand fill with a dark label (saffron, citrus, brass) or a deep fill with a light label (cobalt, forest, oxblood); both are verified.

## 4. Palette catalogue (`assets/palettes.json`)

Each palette contains scales, light and dark tokens and a verified check summary. Choose by mood, then adapt.

| Id | Mood | Suits |
|---|---|---|
| `vermilion-ink` | editorial, confident | magazines, restaurants, culture, portfolios |
| `forest-ledger` | grounded, trustworthy | finance, sustainability, wellness, legal |
| `saffron-charcoal` | warm, heritage, energetic | food, commerce, festivals, Indian heritage brands |
| `ultramarine-bone` | precise, human | B2B tools, studios, education |
| `oxblood-cream` | luxurious, tactile | boutiques, wine, hospitality, jewelry |
| `teal-atlas` | clear, calm | travel, health tech, data products |
| `clay-sage` | earthy, gentle | interiors, ceramics, slow food, wellness |
| `graphite-citrus` | technical, sharp (dark-first) | developer tools, automotive, hardware |
| `midnight-brass` | premium, serious (dark-first) | fintech, private banking, watches |
| `mulberry-linen` | refined, expressive | beauty, fashion, editorial commerce |
| `slate-ember` | industrial, dependable | engineering, logistics, energy |
| `moss-bone` | organic, practical | outdoor, agriculture, craft, community |
| `garnet-stone` | formal, warm | education, law, heritage, institutions |
| `deep-sea-sand` | coastal, hospitable | real estate, hospitality, marine, travel |
| `newsprint-signal` | stark, editorial | portfolios, publications, manifesto sites |

Rebuild after editing seeds: `python3 scripts/build_palettes.py` (fails if any palette misses contrast).

## 5. CSS delivery pattern

```css
:root { color-scheme: light dark; /* tokens from palette_gen.py --format css */ }
body { background: var(--color-bg); color: var(--color-text); }
.btn-primary { background: var(--color-brand); color: var(--color-on-brand); }
a { color: var(--color-brand-text); }
```

Support both `prefers-color-scheme` and a manual `data-theme` toggle stored in `localStorage` (guard reads in try/catch); set the attribute before first paint to avoid a flash. Use `color-mix(in oklch, ...)` for transient states if needed, and verify the result.

## 6. Adapting a client's brand colour

- Keep the brand hue and the identity. Derive a scale; use the exact brand hex only where it passes (large fills, logo).
- If the brand colour fails as text on the background, use a darker step of the same hue for text and links, never a different hue.
- If the brand is saturated neon or pastel, keep it as a small accent and build large areas from tinted neutrals.
- Provide the owner a one-page token table with the original hex, the derived steps and where each is used.

## 7. Gradients, imagery and charts

- Gradients: default none. Allowed: one hue, lightness change under about 8 percent, one large background area, optionally with fine grain; or a subtle vignette on a photograph. Never multi-hue or purple-to-pink.
- Imagery: grade photos and illustrations to the palette; keep skin tones natural; keep generated illustration colours inside the token set.
- Charts: use `--dataviz N` colours for categories (equal lightness and chroma, spaced hue), a single-hue lightness ramp for sequential data, and a diverging pair only for data with a true midpoint. Label series directly, vary line or marker style, and test greyscale; colour alone is not accessible.
- Status: success, warning, danger, info use the muted generated scales, with an icon or text label as well as colour.

## 8. Agent pitfalls

- Choosing colours from names ("teal", "navy") without generating scales.
- Using the brand colour for text, borders, fills and backgrounds at once.
- Dark mode by `filter: invert()` or swapping bg and text.
- Declaring contrast fine without running the checker.
- Adding a third and fourth hue "for variety".

## Scripts and data

- `scripts/palette_gen.py`: scales, tokens, CSS, data-viz colours, contrast verification.
- `scripts/contrast.py`: WCAG ratio for a pair or a JSON list of pairs.
- `scripts/oklch_tools.py`: OKLab/OKLCH and WCAG helpers (importable).
- `scripts/build_palettes.py`: regenerates `assets/palettes.json` and verifies it.
- `assets/palettes.json`: the 15 curated palettes.
