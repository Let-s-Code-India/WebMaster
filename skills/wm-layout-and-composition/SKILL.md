---
name: wm-layout-and-composition
description: Composes page layouts with rhythm, hierarchy and a signature instead of template sections. Covers spacing and grid systems, deriving section layouts from content shape, hero patterns, asymmetric composition, pacing, responsive strategy with fluid sizing and container queries, navigation, and section sequences for portfolios, landing pages, stores, restaurants, agencies, docs and dashboards. Use when laying out pages, fixing flat or repetitive sections, planning responsive behaviour, or deciding how a landing page, store, portfolio or app screen should be structured.
---

# Layout and composition

Layout is the visible argument of the page: what matters most, what comes next, where the eye rests. Template layouts repeat one argument shape (three boxes) for every message.

## Operating contract

- Probe before promising: check which tools exist (code execution, browser, ffmpeg, network) and say what you could not verify.
- Measure before judging: prefer this skill's scripts and numeric checks to eyeballing; open screenshots only for flagged problems and the final review.
- Never invent facts such as versions, prices, quotas, API shapes, legal rules or quotes. Verify them, cite the source and date, or leave a clearly marked slot.
- Pair every prohibition with its replacement and apply the replacement.
- When the `web-master` skill is available, follow its routing, precedence order and release gate. Otherwise apply this order: safety, accessibility and law; client brand; these rules; reference databases; tool defaults.

## 1. Foundations

| Element | Rule |
|---|---|
| Spacing scale | One base unit (4 or 8 px) and a scale such as 4, 8, 12, 16, 24, 32, 48, 64, 96, 128; define as tokens (`--space-1` to `--space-9`); no ad-hoc values |
| Container | Content width 1100 to 1280px for marketing, narrower (about 65ch) for reading; padding clamps with viewport: `padding-inline: clamp(1rem, 4vw, 3rem)` |
| Grid | 12 columns for flexible pages, with deliberate asymmetry (for example 5/7, 4/8, offset 1 column); align to a few strong vertical axes |
| Vertical rhythm | Section padding from the scale (96 to 160px desktop, 56 to 80px mobile); consistent gaps inside groups; larger gaps between groups than within them |
| Hierarchy | Create it with scale contrast (at least 2:1 between heading and body), weight, space and position before colour |
| Radius, border, elevation | Few values, assigned by element role (media, input, button, chip, card) |

## 2. From content shape to layout

Do not start from "three cards". Look at what the content is:

| Content shape | Layout that fits |
|---|---|
| One key promise with proof | Large statement left, evidence (number, image, quote slot) right; or full-bleed image with overlaid type |
| 2 to 4 parallel items of equal weight | Row or grid sized to the count, with the primary one given slightly more space if one is the default |
| One flagship plus supporting items | Dominant tile spanning two columns, supporting items stacked beside it |
| Sequence or process | Numbered steps along a spine, or a horizontal rail with scroll-snap |
| Catalogue of many items | Responsive grid with consistent aspect ratio, filter and sort, skeleton states |
| Comparison | Table with sticky header; or two columns before and after |
| Story or case study | Alternating media and text, scale-contrasted images, pull quote |
| Evidence and numbers | Large figures with short labels; chart with direct labels |
| FAQ or reference | Disclosure list, or two-column index with anchors |
| Conversion | Single focused column: promise, proof, one form or button |

## 3. Composition techniques that read as designed

- **Alignment axes:** choose two or three vertical lines and align headings, images and rules to them; break the line on purpose once.
- **Scale contrast:** pair a very large element (numeral, headline, image crop) with small precise text.
- **Cropping:** crop imagery to create tension and direction; avoid centred full images with equal margins.
- **Overlap and layering:** type crossing an image edge, a tinted panel overlapping a photo; keep text on solid enough backgrounds for contrast.
- **Whitespace as structure:** group by proximity; let one section breathe fully.
- **Pacing:** alternate loud (large type, full-bleed visual) and quiet (dense information) sections; avoid five similar sections in a row.
- **Edge treatments:** rules, tabs, labels and captions that repeat the signature element.
- **Optical alignment:** large type needs negative left offset or tighter tracking to align visually.

## 4. Hero patterns

| Pattern | When |
|---|---|
| Type-led: oversized headline with one precise visual accent | Strong brand voice, editorial, portfolios |
| Image-led: full-bleed photo or illustration with overlaid type | Hospitality, travel, products with strong imagery |
| Split: copy on one side, product or visual on the other | Services, tools, apps with a clear UI to show or a slot for it |
| Video-led: muted looping scene behind or beside copy | Brand storytelling (see `wm-code-video`, `wm-video-on-the-web`) |
| Immersive: WebGL or shader scene | Creative studios, launches (see `wm-webgl-and-3d`) |

Every hero contains the value statement, a primary action and a visual idea. Plan the LCP element (usually the hero image or heading) for performance.

## 5. Page archetypes (section sequences)

| Archetype | Sequence (adapt to content) |
|---|---|
| Portfolio or studio | Hero statement, selected work (varied sizes), approach, services, clients (real), contact |
| SaaS or product landing | Hero with product visual slot, problem and outcome, how it works (steps), key capability with proof, pricing or request demo, FAQ, final CTA |
| E-commerce | Home with featured collection, listing with filters, product page (gallery, price, variants, delivery, reviews real), cart, checkout, order confirmation |
| Restaurant or local business | Hero with place imagery, menu or services, story, hours and map, reservation or contact |
| Agency | Hero, capabilities, case studies, process, team (real), contact |
| Docs or content | Sidebar navigation, readable column, table of contents, search |
| Dashboard | Summary row, primary chart or table, filters, detail drawer; dense, consistent, keyboard friendly |

## 6. Responsive strategy

- Mobile first; design the smallest layout, then enhance. Test at 375, 768, 1280, 1920 (`wm-testing-and-visual-qa`).
- Prefer intrinsic layouts: `grid-template-columns: repeat(auto-fit, minmax(min(100%, 18rem), 1fr))`, `clamp()` spacing, `aspect-ratio`.
- Container queries for components that live in several contexts: `container-type: inline-size` on the wrapper and `@container (min-width: 32rem) { ... }`.
- Use `svh`/`dvh` instead of `100vh`; avoid fixed heights for text containers.
- Reorder with CSS only when it does not break reading order for keyboard and screen readers.
- Tap targets at least 44px (24px is the WCAG 2.2 minimum); spacing between targets.
- Art-direct images with `<picture>` and `object-position`; do not crop faces or key product details on phones.
- Tables: horizontal scroll inside their own container, or transform to cards with labels.
- Navigation: visible primary links on desktop; on mobile a menu button with `aria-expanded`, large targets, and the primary action kept visible.

## 7. Navigation and orientation

Header with logo, 4 to 6 links and one primary action; sticky only if it earns its space (shrink on scroll, keep contrast). Footer with secondary links, legal pages, contact. Breadcrumbs for deep structures. Skip link first in the tab order.

## 8. Review checklist

1. Can you name the section's one message and see how the layout expresses it?
2. Do at least two consecutive sections use different structures?
3. Is every spacing value from the scale?
4. At 375px: no horizontal scroll, text readable, primary action visible, targets large enough?
5. Does the hero have a visual and a primary action?
6. Does any section exist only because templates have it? Remove it.

## 9. Avoid, and use instead

| Avoid | Use instead |
|---|---|
| Three equal cards for any list | Layout from the content shape table |
| Everything centred | Strong left axis with deliberate asymmetry |
| Uniform section padding and background bands | Varied density and pacing |
| Fixed pixel widths | Fluid containers and `minmax()` grids |
| Decorative sections with no content | Remove or give them evidence |
| Hamburger menu on desktop | Visible navigation |
