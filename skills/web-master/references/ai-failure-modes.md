# How AI-built websites fail, and the fix for each

> Paths in this file start from the skill folder (the one holding `SKILL.md`), not from this file's folder.

Use this as a pre-mortem before building and a diagnosis guide when a result "feels AI-made". Each row names the symptom, the cause, how to detect it with a measurement, and where the fix lives.

## Contents
1. Root causes
2. Visual design failures
3. Colour failures
4. Imagery and "text-only" failures
5. Motion failures
6. Engineering failures
7. Process failures
8. Content and legal failures

## 1. Root causes

| Root cause | What happens | Countermeasure |
|---|---|---|
| Central-tendency collapse | The model outputs the most frequent web design in its training data: centred hero, gradient, three cards, Inter, indigo, rounded everything | Make specific decisions from the brief (palette id, font pairing, composition) before writing markup |
| Specificity deficit | With no concrete facts about the business the model fills space with generic copy and stock structure | Collect or invent nothing: gather real facts, or leave marked slots; write copy from specifics |
| Text bias | Code and prose are cheap to produce; images, illustration and video need a pipeline, so pages end up text only | Plan assets first; use the SVG/PNG and code-video pipelines |
| No perceptual feedback | Colours and spacing are chosen as strings, never seen or measured | Generate palettes in OKLCH, verify contrast with scripts, measure layouts |
| Unconstrained choice | Every component picks its own hue, radius, shadow and font size | One token set; a limited vocabulary; lint for deviations |
| Local optimisation | Each component looks fine alone; the page lacks rhythm, hierarchy and a signature | Compose at page level: pacing, scale contrast, one memorable element |
| Stale knowledge | Old APIs, package names that do not exist, deprecated patterns | Verify packages and versions, read current docs, install before importing |
| Optimism | "Done" is announced without running anything | Evidence-based completion and the release gate |

## 2. Visual design failures

| Symptom | Cause | Detect | Fix |
|---|---|---|---|
| Looks like every template: gradient hero, three feature cards, pricing tiers, footer | Central-tendency collapse | `../wm-design-direction/scripts/slop_scan.py` | `wm-design-direction`, `wm-layout-and-composition` |
| Everything centred and symmetric | Safe default | Visual review of the contact sheet | Use alignment axes, asymmetric composition, scale contrast |
| Same radius, shadow and padding on all elements | No hierarchy of surfaces | Count distinct radii/shadows in CSS | Token set with 2 to 3 radii, 1 shadow, spacing scale |
| Weak hierarchy: five competing buttons and headings | No primary action rule | Review: can you name the primary action in 2 seconds? | `wm-ui-interaction-rules` button hierarchy |
| Inter/Geist/Space Grotesk everywhere | Default font bias | `../wm-design-direction/scripts/slop_scan.py` rule `font.generic-default` | `wm-typography` pairings |
| Icons are all one default set, sparkles for "AI" | Default icon bias | `../wm-design-direction/scripts/slop_scan.py` | Deliberate icon family or custom SVG set |
| Generic hover (scale 1.05, lift) on everything | Copy-paste motion | `../wm-animation-foundations/scripts/motion_lint.py`, `../wm-design-direction/scripts/slop_scan.py` | One purposeful hover per role |
| Buttons and cards crowded; no breathing room | Missing spacing scale | Visual review; spacing token audit | `wm-layout-and-composition` rhythm |

## 3. Colour failures

| Symptom | Cause | Detect | Fix |
|---|---|---|---|
| Indigo/purple gradients everywhere | Training-data mode | `../wm-design-direction/scripts/slop_scan.py` `color.purple-gradient` | Single brand hue, flat fills (`wm-color-and-themes`) |
| Rainbow of unrelated hues | Each component picked its own colour | Count distinct hues in CSS | One brand hue, one accent, muted status colours |
| Pastel everything or neon everything | Chroma not managed by role | Inspect chroma of large areas | Low chroma for large areas, high chroma only for small accents |
| Pure white and pure black | Lazy neutrals | `../wm-design-direction/scripts/slop_scan.py` `color.pure-bw-background` | Tinted neutrals from `../wm-color-and-themes/scripts/palette_gen.py` |
| Flat grey neutrals that clash with a warm or cool brand | Neutrals not tinted toward the brand | Compare neutral hue vs brand hue | Tint neutrals (chroma 0.004 to 0.014) toward brand or a chosen warm/cool |
| Text fails contrast | Colours chosen by name or eye | `../wm-color-and-themes/scripts/contrast.py`, `../wm-performance-a11y-seo/scripts/page_audit.py` | Use verified tokens; link text from a darker step |
| Dark mode is inverted light mode | Naive inversion | Review dark screenshot | Re-map tokens: near-black tinted bg, lighter and slightly desaturated accents |
| Status colours scream (neon green/red) | Defaults like #00ff00 | Visual review | Muted status scales from `../wm-color-and-themes/scripts/palette_gen.py` |
| Accent used on 30 percent of the page | No area budget | Review | Brand colour on at most one primary action per view; 60-30-10 rule |
| Gradients as the main design idea | Substitute for composition | `../wm-design-direction/scripts/slop_scan.py` | Real imagery, texture, type, composition; at most one subtle tonal shift |

## 4. Imagery and "text-only" failures

| Symptom | Cause | Detect | Fix |
|---|---|---|---|
| Page is headings, paragraphs and cards only | Text bias | `../wm-design-direction/scripts/slop_scan.py` `visuals.text-only` | Asset plan in `wm-discovery-and-prd`; produce assets with `wm-svg-and-image-pipeline` |
| Stock-looking emoji or icon rows instead of imagery | Cheapest visual | `../wm-design-direction/scripts/slop_scan.py` emoji rule | Original SVG illustration, rendered graphics, real photos |
| Hero has no visual at all | Skipped assets | Review | Composite hero: type + illustration or image + subtle motion or code-made loop |
| Images are huge, unoptimised or missing dimensions | No pipeline | `../wm-performance-a11y-seo/scripts/page_audit.py` | AVIF/WebP, srcset, width/height (`wm-performance-a11y-seo`) |
| Fake product screenshots or invented demos | Filling space | Review | Marked slots for real captures; schematic illustrations that are clearly illustrations |
| Video is a big heavy MP4 or autoplays with sound | No video pipeline | `../wm-video-on-the-web/scripts/video_audit.py` | `wm-code-video`, `wm-video-on-the-web` |
| Text baked into images is unreadable or cropped | No fit measurement | `../wm-svg-and-image-pipeline/scripts/svg_fit_check.py` | Measure text before export |

## 5. Motion failures

| Symptom | Cause | Detect | Fix |
|---|---|---|---|
| Janky scroll or hover | Animating layout properties; large blur; too many layers | `../wm-animation-foundations/scripts/motion_lint.py`, performance trace | `wm-animation-foundations` |
| Content flashes then hides before animating | Initial state set late in JS | Reload test with throttled CPU | `wm-animation-debugging` |
| Animations replay or stack on route changes | No cleanup; React StrictMode double run | Navigate back and forth | Scoped contexts and cleanup |
| Layout jumps while loading | No reserved space; late fonts | CLS in `../wm-performance-a11y-seo/scripts/page_audit.py`/Lighthouse | Dimensions, font fallbacks |
| Scroll feels hijacked or stuck | Scroll-jacking libraries misused | Manual scroll test | Native scroll plus scroll-linked effects |
| Fixed header breaks after a transform | Transform creates a containing block | Inspect ancestors | Move transforms off ancestors of fixed elements |
| Everything animates, nothing has meaning | No motion budget | Review | Motion plan: 1 hero moment, subtle state transitions, reduced-motion variant |
| Ignores reduced motion | Not considered | `../wm-animation-foundations/scripts/motion_lint.py` `a11y.no-reduced-motion` | Reduced-motion branch |

## 6. Engineering failures

| Symptom | Cause | Detect | Fix |
|---|---|---|---|
| Imports a package that does not exist or the wrong version | Hallucination | Install fails; registry lookup | Verify before use (`wm-frontend-architecture`) |
| Works in dev, breaks in production build | Untested build | Run build and preview | Build in the loop |
| Missing loading, empty and error states | Happy-path coding | `../wm-design-direction/scripts/slop_scan.py` `states.no-loading` | `wm-ui-interaction-rules` five states |
| Not responsive; horizontal scroll on phones | Desktop-only testing | `../wm-testing-and-visual-qa/scripts/viewport_shots.py` | `wm-layout-and-composition`, `wm-testing-and-visual-qa` |
| Auth done client-side only; roles trusted from the browser | Shortcut | Code review | `wm-auth-and-identity`, `wm-security-hardening` |
| Secrets in the repo or exposed through public env prefixes | Shortcut | `../wm-legal-and-launch/scripts/ship_check.py`, `../wm-security-hardening/scripts/secret_scan.py` | `wm-security-hardening` |
| Price or amount computed in the browser | Shortcut | Review checkout flow | `wm-payments-and-commerce` |
| Database without constraints or row-level security | Shortcut | Schema review | `wm-database-and-data-modeling` |
| Over-engineered: monorepo, microservices, state library for a brochure site | Pattern showing off | Count moving parts vs requirements | Simplest stack that meets the PRD |
| No tests, no CI, no README | Skipped hygiene | `../wm-legal-and-launch/scripts/ship_check.py` | `wm-git-and-ci-cd` |

## 7. Process failures

| Symptom | Cause | Fix |
|---|---|---|
| "Done" with no evidence | Optimism | Show command output and the release report |
| Asks ten questions before starting | Fear of assumptions | Decide, record assumptions, ask only blockers |
| Rewrites everything after each comment | No slices | Slice work, edit surgically |
| Endless polishing loop | No exit criteria | Caps and acceptance checks (`agent-operating-protocol.md`) |
| Looks at screenshots after every edit | No measurement habit | `token-economy.md` |
| Forgets earlier decisions in long sessions | Context loss | `WM_STATE.md` and `ASSUMPTIONS.md` |

## 8. Content and legal failures

| Symptom | Cause | Fix |
|---|---|---|
| Invented testimonials, logos, metrics, awards | Filling space | Marked slots, real data only (`wm-design-direction` copy rules) |
| "It is not X, it is Y" constructions, em dashes everywhere, vague superlatives | Model prose habits | `../wm-design-direction/scripts/slop_scan.py` copy rules; write from specific facts |
| Missing privacy policy, terms, cookie notice | Forgotten | `wm-legal-and-launch` templates and `../wm-legal-and-launch/scripts/ship_check.py` |
| Legal text invented as if authoritative | Overreach | Templates with placeholders, "have a lawyer review" |
| Copying a reference site too closely | Mimicry | Study structure and principles; rebuild with original design decisions and assets |
