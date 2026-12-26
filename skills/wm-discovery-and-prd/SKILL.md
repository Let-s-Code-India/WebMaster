---
name: wm-discovery-and-prd
description: Plans a website or web app before any code is written. Classifies the project, captures the brief with proposed defaults instead of long questionnaires, and produces a compact spec pack (PRD, design direction, tech stack, data model, user flows, asset plan, motion plan, tasks, assumptions) with measurable acceptance criteria and scope limits. Use at the start of any new build or major redesign, when requirements are vague or a client brief is thin, when deciding what to build first, or when the user asks what to consider before building.
---

# Discovery and PRD

**Paths.** Every path here starts from this skill's own folder (the one holding `SKILL.md`), and `../<skill-name>/` is a neighbouring skill. Run a script by its full path while staying in the user's project folder, so output lands in the project. If a neighbouring skill is not installed, say so instead of guessing another location.

Planning exists to prevent rework. Keep it proportional: a one-page brochure site needs a half-page plan; a store needs the full pack.

## Operating contract

- Probe before promising: check which tools exist (code execution, browser, ffmpeg, network) and say what you could not verify.
- Measure before judging: prefer this skill's scripts and numeric checks to eyeballing; open screenshots only for flagged problems and the final review.
- Never invent facts such as versions, prices, quotas, API shapes, legal rules or quotes. Verify them, cite the source and date, or leave a clearly marked slot.
- Pair every prohibition with its replacement and apply the replacement.
- When the `web-master` skill is available, follow its routing, precedence order and release gate. Otherwise apply this order: safety, accessibility and law; client brand; these rules; reference databases; tool defaults.

## 1. Classify the project (write the answers down)

| Question | Why it matters |
|---|---|
| What is the business or purpose, in one sentence? | Drives voice, imagery and structure |
| Who is the audience and what device do they use (phone first in India and most markets)? | Drives layout, performance budget, payment methods |
| What is the single primary action (call, buy, book, sign up, read)? | Drives hierarchy and CTA design |
| Site type: brand/marketing, portfolio, store, SaaS app, dashboard, content/blog, docs, event | Selects routing in `web-master` and the stack |
| Content source: provided, to be written, to be generated, CMS later? | Drives copy, asset plan and CMS choice |
| Languages and scripts (Latin, Devanagari, RTL)? | Drives fonts, layout, i18n |
| Existing brand (logo, colours, fonts, tone)? | Brand wins over pack defaults |
| Motion ambition: calm, standard, high-end, immersive? | Sets the motion plan and performance budget |
| Backend needs: forms only, accounts, payments, admin, API? | Sets backend skills to load |
| Constraints: budget, hosting, compliance, deadline-driven scope | Drives stack and cuts |

## 2. Intake: ask little, default the rest

Ask at most 8 questions, once, each with your proposed default, so "go with defaults" is a valid reply. Typical blockers: business name and offer, audience, brand assets, primary action, languages, whether payments or accounts exist, hard constraints. For everything else choose a default and log it in `ASSUMPTIONS.md`. If the user cannot answer, proceed on the defaults and show them at hand-off.

## 3. The spec pack

Create files from `assets/spec-templates.md` (copy the relevant templates):

| File | Contents |
|---|---|
| `PRD.md` | Goal, audience, scope (MVP vs later), pages/features, success measures, acceptance criteria |
| `DESIGN.md` | Design thesis, palette id, type pairing, composition motif, imagery style, motion personality (from `wm-design-direction`) |
| `TECH_STACK.md` | Chosen stack, why, rejected alternatives, verified versions (from `wm-frontend-architecture`) |
| `DATA_MODEL.md` | Entities, relations, constraints, privacy-sensitive fields (only if there is a backend) |
| `USER_FLOWS.md` | Key flows as numbered steps including error and empty paths |
| `ASSET_PLAN.md` | Every section with its visual idea and production method |
| `MOTION_PLAN.md` | Motion level, hero moment, scroll beats, micro-interactions, reduced-motion plan, budgets |
| `TASKS.md` | Ordered vertical slices with acceptance checks per slice (no calendar dates) |
| `ASSUMPTIONS.md` | Defaults you chose, why, and what would change them |

Scale down: for small sites merge into one `PLAN.md` with the same headings.

## 4. Asset plan (mandatory)

Text-only pages fail. For every section list: purpose, visual idea, production method, format and size, alt text, owner, status.

| Production method | Use for | Skill |
|---|---|---|
| Original SVG illustration or pattern | Concepts, abstract hero art, brand motifs, diagrams | `wm-svg-and-image-pipeline` |
| Rendered PNG/WebP/AVIF from SVG or HTML | Social cards, hero composites, textures | `wm-svg-and-image-pipeline` |
| Code-made video or animated loop | Hero background, product teasers, explainers | `wm-code-video`, `wm-video-on-the-web` |
| WebGL or shader scene | Immersive hero, product viewer | `wm-webgl-and-3d` |
| Real photography or product capture slot | Faces, products, places that must be real | marked slot `[[REAL: ...]]` |
| Data graphic | Numbers, comparisons, timelines | `wm-svg-and-image-pipeline` |

Rules: at least one signature visual per page; the hero always has a visual plan; never fake testimonials, logos, metrics or product screenshots (use clear slots); plan sizes and formats up front for performance.

## 5. Motion plan

Choose a level: calm (state transitions only), standard (reveals, hover, one hero moment), high-end (choreographed scroll story, layered parallax, typographic motion), immersive (WebGL or video-led). For each level define: hero moment, scroll beats, micro-interactions, reduced-motion alternative, and a performance budget (target 60 fps on mid-range phones, no layout-property animation). See `wm-animation-foundations`.

## 6. Information architecture and content

Sitemap, page templates, navigation model, content inventory (who writes or supplies each item), SEO targets per page (primary topic, title pattern), required legal pages. Mark content dependencies that block launch.

## 7. Acceptance criteria (make them measurable)

Examples: "page_audit.py has no FAIL"; "viewport_shots.py reports no horizontal overflow at 375, 768, 1280"; "contrast checks pass for all token pairs"; "hero media under the agreed weight budget"; "release gate verdict is not BLOCKED"; "primary action reachable in two taps on mobile". Add business criteria the owner states.

## 8. Scope control

Split into MVP and later. Cut anything that does not serve the primary action or the launch date the owner gave. Record cuts in `PRD.md` under "Later". Flag risks (third-party dependencies, content not yet available, legal entity details).

## 9. Redesign and reference studies

For an existing site: run `../wm-design-direction/scripts/slop_scan.py` and `../wm-performance-a11y-seo/scripts/page_audit.py` first and base the plan on findings. For reference sites: record observable facts and principles only; follow the protocol in `wm-design-direction`.

## 10. Agent pitfalls

- Asking many questions instead of proposing defaults.
- Planning for hours: stop when the next action is clear.
- Writing a plan without acceptance criteria, so nothing can be verified.
- Omitting the asset plan, which produces text-only sites.
- Choosing a heavy stack for a brochure site.

## References

- `assets/spec-templates.md`: copy-ready templates for the spec pack.
