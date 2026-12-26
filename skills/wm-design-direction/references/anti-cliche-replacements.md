# Cliche replacements

> Paths in this file start from the skill folder (the one holding `SKILL.md`), not from this file's folder.

Each row: what to avoid by default, why it reads as AI-made, and the replacement to install. A brand that requires the flagged choice overrides the default (see precedence in `web-master`).

## Contents
1. Colour and surface
2. Icons and decoration
3. Typography
4. Layout and components
5. Interaction and motion
6. Copy and content
7. Production elements

## 1. Colour and surface

| Avoid | Why it reads as AI | Use instead |
|---|---|---|
| Harsh multi-stop gradients | Used as a substitute for composition; every template has one | Flat tonal fills; if a gradient is needed, one hue, lightness change under about 8 percent, one large background only, optionally with fine grain |
| Rainbow or multi-hue palettes | Each component picked its own hue | One brand hue, one accent hue, muted status colours (`../wm-color-and-themes/scripts/palette_gen.py`) |
| Neon accents | Default "tech" look | Mid-chroma colours; reserve high chroma for a small area (under 5 percent of the page) |
| Basic pastels | Safe, weightless, undifferentiated | Mid-to-deep tones with tinted neutrals; pastel only as a subtle tint behind text |
| Purple-and-black default | Most common generated theme | Choose from `../wm-color-and-themes/assets/palettes.json` by mood; build dark mode as tinted charcoal with the brand hue at lower lightness steps |
| Pure white background | Unconsidered default | Tinted off-white (lightness about 0.97 to 0.985, chroma 0.006 to 0.014) or a paper tone; cards slightly lighter than the page |
| Heavy drop shadows | Fake depth | Tonal elevation and hairline borders; one small shadow token (for example `0 1px 2px` at 8 percent ink) |
| Liquid glass / backdrop blur surfaces | Trend copying, weak contrast | Solid tinted surfaces; translucency only for a single overlay with a functional reason and a solid fallback |
| Radial orbs and blurred blobs | Filler behind headings | A real image, an illustration, a texture, or confident typography |
| Dot-grid backgrounds | Filler texture | Hairline rules, paper grain, or a technical grid drawn as real structure when the domain is technical |

## 2. Icons and decoration

| Avoid | Why | Use instead |
|---|---|---|
| Lucide as the unexamined default | Identical look across generated sites | Choose a family on purpose (verify licence): a stroke set whose weight matches your type, or a small custom SVG set on a 24 px grid with consistent stroke and caps |
| Sparkle icons for "AI" or "magic" | Marketing shorthand with no meaning | Name the capability plainly; use a glyph that depicts the action |
| Emoji as UI | Cheap, inconsistent across platforms | Icons or imagery; emoji only in user-generated content |
| Animated arrows on every link | Decoration | Static arrow or none; motion only where it conveys direction once |
| Stock-style three-icon feature rows | Template residue | Specific illustrations or diagrams per feature, or prose with one strong visual |

## 3. Typography

| Avoid | Why | Use instead |
|---|---|---|
| Inter, Geist, Space Grotesk by habit | Default of generated UIs | Pairing from `../wm-typography/assets/font-pairings.json`; use a default face only when the brand requires it |
| Uniform weights and sizes | No hierarchy | Scale with a ratio, strong size contrast, one expressive display face |
| Excess em dashes | Strong AI prose tell | Commas, periods, parentheses; at most one or two per page |
| ALL CAPS paragraphs, tiny grey text | Legibility failure | Caps for short labels only; body at 16px or more with AA contrast |

## 4. Layout and components

| Avoid | Why | Use instead |
|---|---|---|
| Three equal feature cards in a row | Most common template section | Content-driven options: one dominant feature with two supporting; numbered sequence; alternating media rows; a comparison table; a single statement with evidence |
| Bento grids as default | Trend; implies equal importance | Editorial grid with clear hierarchy; use bento only when tiles truly differ in role |
| Coloured left-border stripes | Callout cliche | Tinted background, leading icon with meaning, or bold lead-in |
| Same soft radius on everything | No system | Radius per role: sharp or tiny for media and tables, small for inputs and buttons, full only for chips and avatars |
| Checkmark bullet lists | Marketing filler | Plain lists, definition lists, tables, numbered steps, or prose |
| Three pricing tiers by reflex | Template habit | Reflect the real offer: single price, quote, two plans, or three only when they exist; comparison table when needed |
| Fake terminal windows | Decoration | Real code block with language label and copy button, or a real screenshot slot |
| Centred everything | Safe default | Strong left axis, asymmetry, deliberate whitespace |

## 5. Interaction and motion

| Avoid | Use instead |
|---|---|
| Lift-and-scale hover on every card | Links: underline offset animates; buttons: background shift in 120 ms plus 1px press; cards: border colour or media zoom inside a clipped frame |
| Fade-up on every element | One hero moment, staggered reveals only for related groups, state transitions elsewhere |
| Parallax on text | Parallax on decorative layers only, two or three depth planes, transform only |

## 6. Copy and content

| Avoid | Use instead |
|---|---|
| "It is not X, it is Y" contrast formula | State what it is, with a number, name or example |
| Filler superlatives (seamless, revolutionary, supercharge, unlock) | Concrete outcomes and mechanisms |
| Invented testimonials, logos, statistics, awards | Real quotes with permission, case study facts, or an explicit slot |
| Fake product demos or screenshots | A labelled slot with aspect ratio and caption, or an honest schematic illustration |

## 7. Production elements

| Required | Implementation |
|---|---|
| Loading states | Skeletons sized to the final layout, `aria-busy`, shimmer disabled under reduced motion, minimum display time to avoid flashes, error fallback |
| Privacy Policy and Terms | Pages from `wm-legal-and-launch` templates with `[[PLACEHOLDER]]` slots, linked from the footer |
| Empty and error states | Written copy, a visual, and a next action |
