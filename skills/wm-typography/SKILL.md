---
name: wm-typography
description: Selects and implements professional web typography. Chooses font pairings from product personality, builds modular and fluid type scales, sets line length and rhythm, self-hosts variable fonts, loads them without layout shift using fallback metrics, supports multiple scripts including Devanagari, and keeps text accessible. Use when choosing fonts, building a type system, when text looks generic or default, when fonts load slowly or cause layout shift, or when a site needs Hindi or other non-Latin scripts.
---

# Typography

**Paths.** Every path here starts from this skill's own folder (the one holding `SKILL.md`), and `../<skill-name>/` is a neighbouring skill. Run a script by its full path while staying in the user's project folder, so output lands in the project. If a neighbouring skill is not installed, say so instead of guessing another location.

Type carries most of a page's character. A deliberate pairing and a disciplined scale do more for perceived quality than any decoration.

## Operating contract

- Probe before promising: check which tools exist (code execution, browser, ffmpeg, network) and say what you could not verify.
- Measure before judging: prefer this skill's scripts and numeric checks to eyeballing; open screenshots only for flagged problems and the final review.
- Never invent facts such as versions, prices, quotas, API shapes, legal rules or quotes. Verify them, cite the source and date, or leave a clearly marked slot.
- Pair every prohibition with its replacement and apply the replacement.
- When the `web-master` skill is available, follow its routing, precedence order and release gate. Otherwise apply this order: safety, accessibility and law; client brand; these rules; reference databases; tool defaults.

## 1. Choose a pairing

1. Describe the brand in three adjectives, then open `assets/font-pairings.json` and pick the pairing whose `tone` and `best_for` fit. Each entry lists display, body and optional mono families, notes and when to avoid.
2. Test with the real headline, a real paragraph and real numerals at real sizes. Adjust weight and tracking, not the family, first.
3. Rules for pairing: one expressive face (display) plus one neutral workhorse (body); or one superfamily with serif, sans and mono voices. Do not combine two display faces. Keep to two families, three at most when a mono is needed.
4. Default faces (Inter, Geist, Space Grotesk) are acceptable only when the brand already uses them or you can state a design reason; record it in `DESIGN.md`.
5. Verify the licence of the chosen families (most listed are open fonts on Google Fonts under the SIL OFL) and self-host.

## 2. Build the scale

Pick a ratio by density: 1.125 to 1.2 for dense UI, 1.25 for general sites, 1.333 to 1.5 for editorial and hero-driven pages. Define steps as tokens and make them fluid so no breakpoints are needed:

```css
:root {
  --step--1: clamp(0.83rem, 0.80rem + 0.15vw, 0.92rem);
  --step-0:  clamp(1.00rem, 0.96rem + 0.20vw, 1.13rem);   /* body */
  --step-1:  clamp(1.25rem, 1.15rem + 0.50vw, 1.60rem);
  --step-2:  clamp(1.56rem, 1.33rem + 1.10vw, 2.25rem);
  --step-3:  clamp(1.95rem, 1.52rem + 2.10vw, 3.20rem);
  --step-4:  clamp(2.44rem, 1.60rem + 4.00vw, 4.80rem);   /* display */
  --step-5:  clamp(3.05rem, 1.50rem + 7.00vw, 7.50rem);   /* hero only */
}
```

Always use `rem` plus a `vw` term inside `clamp()` so browser zoom and user font-size settings still scale the text (WCAG 1.4.4). Never set `user-scalable=no`.

## 3. Rhythm and readability

| Property | Guidance |
|---|---|
| Measure (line length) | 45 to 75 characters for body; `max-width: 65ch` is a good default |
| Line height | Body 1.5 to 1.65; headings 1.0 to 1.2; large display 0.95 to 1.1; Devanagari 1.6 to 1.8 for body |
| Tracking | Display tightens slightly (about -0.01 to -0.03em); small caps and labels open up (+0.04 to +0.1em); body stays at 0 |
| Weight | Use 2 to 3 weights in total; heavier weight for hierarchy, not for emphasis everywhere |
| Numerals | `font-variant-numeric: tabular-nums` for prices, tables and counters; oldstyle numerals for editorial text |
| Wrapping | `text-wrap: balance` on headings and `text-wrap: pretty` on paragraphs (progressive enhancement; check support) |
| Alignment | Left-align body; centre only short statements; avoid justified text without hyphenation |
| Case | ALL CAPS for short labels only, with added tracking |
| Size floor | Body at least 16px (1rem); secondary text at least 14px; touch labels at least 14px |

## 4. Load fonts without jank

1. Self-host WOFF2 files; subset to the needed scripts (`latin`, `latin-ext`, `devanagari`) using a tool such as `pyftsubset` or `glyphhanger`. Prefer variable fonts when you use more than two weights.
2. Preload only the one or two files used above the fold: `<link rel="preload" as="font" type="font/woff2" crossorigin href="/fonts/x.woff2">`.
3. `@font-face { font-display: swap; }` for body; consider `optional` for decorative display faces if layout stability matters more than the exact face.
4. Prevent layout shift with a metric-matched fallback:

```css
@font-face { font-family: "Display Fallback"; src: local("Georgia"); size-adjust: 96%; ascent-override: 92%; descent-override: 24%; line-gap-override: 0%; }
:root { --font-display: "Fraunces", "Display Fallback", Georgia, serif; }
```

   Compute the percentages from the real font metrics (tools such as Capsize or Fontaine generate them); do not guess.
5. Limit weights and styles actually loaded; every extra file is a request.
6. Use system font stacks from `assets/font-pairings.json` (`fallback_stacks`) as the last fallbacks.

## 5. Multi-script support

- For Hindi and other Indic scripts choose families with real coverage (see `multi_script` in the data file): Eczar, Hind, Mukta, Noto Sans or Serif Devanagari, Tiro Devanagari Hindi.
- Increase line height and test conjuncts and matras for clipping; avoid tight `line-height` on headings in Devanagari.
- Do not apply letter-spacing to Devanagari; it breaks the connecting headline stroke (shirorekha).
- Set `lang` on the document and on inline foreign-language spans so fonts, hyphenation and screen readers behave.
- Mixed-script lines: pair a Latin face with a Devanagari face of similar x-height and weight, and check baseline alignment.
- For right-to-left languages use logical properties (`margin-inline-start`, `padding-inline`) and `dir="rtl"`.

## 6. Implementation checklist

1. Pairing chosen with an id and recorded in `DESIGN.md`.
2. Scale tokens defined; no ad-hoc font sizes in components.
3. Heading hierarchy semantic (`h1` to `h6` in order), styled independently of level.
4. Fonts self-hosted, subset, preloaded sparingly, with a metric-matched fallback.
5. Body at 16px or larger, measure under 75ch, contrast at least 4.5:1 (`wm-color-and-themes`).
6. Reduced zoom problems: text reflows at 200 percent zoom without horizontal scrolling.
7. Real copy tested in the hero and on mobile at 375px.

## 7. Avoid, and use instead

| Avoid | Use instead |
|---|---|
| One default face at one weight | Display plus body pairing with a scale |
| Fixed pixel sizes everywhere | Fluid rem and vw clamps |
| Three or more decorative fonts | Two families, one superfamily, or one family with an italic voice |
| Tiny pale grey captions | Meet 4.5:1 and a 14px minimum |
| Faux bold or faux italic | Load the real weights and styles |
| Letter-spaced body text | Tracking only on labels and display |
| Loading fonts from third-party CDNs by default | Self-host (privacy, speed, reliability) |

## 8. Agent pitfalls

- Naming a font that is not installed or not loaded and assuming it renders; confirm with `document.fonts.check()` or a screenshot.
- Rendering SVG or images with fonts that are not embedded; the browser substitutes silently (`wm-svg-and-image-pipeline`).
- Trusting a pairing on paper; always test with real content.

## Data

- `assets/font-pairings.json`: 15 pairings with tone, best use, notes, multi-script list and fallback stacks.
