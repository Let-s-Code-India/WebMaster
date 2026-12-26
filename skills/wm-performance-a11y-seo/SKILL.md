---
name: wm-performance-a11y-seo
description: Makes websites fast, accessible and findable. Covers Core Web Vitals (LCP, INP, CLS) with a fix playbook for images, fonts, JavaScript, CSS and third parties, performance budgets, WCAG 2.2 AA essentials, keyboard and screen-reader behaviour, technical SEO (titles, canonical, sitemap, structured data, social cards, rendering) and a rendered-page audit script. Use when a page is slow, when building or reviewing for accessibility, when preparing a site for search engines, before launch, or when mobile users on slower devices and networks must be served well.
---

# Performance, accessibility and SEO

**Paths.** Every path here starts from this skill's own folder (the one holding `SKILL.md`), and `../<skill-name>/` is a neighbouring skill. Run a script by its full path while staying in the user's project folder, so output lands in the project. If a neighbouring skill is not installed, say so instead of guessing another location.

These three share a foundation: semantic, lean, predictable HTML delivered quickly. Fixing one usually helps the others.

## Operating contract

- Probe before promising: check which tools exist (code execution, browser, ffmpeg, network) and say what you could not verify.
- Measure before judging: prefer this skill's scripts and numeric checks to eyeballing; open screenshots only for flagged problems and the final review.
- Never invent facts such as versions, prices, quotas, API shapes, legal rules or quotes. Verify them, cite the source and date, or leave a clearly marked slot.
- Pair every prohibition with its replacement and apply the replacement.
- When the `web-master` skill is available, follow its routing, precedence order and release gate. Otherwise apply this order: safety, accessibility and law; client brand; these rules; reference databases; tool defaults.

## 1. Core Web Vitals (field thresholds at the 75th percentile)

| Metric | Good | Needs work | Poor |
|---|---|---|---|
| Largest Contentful Paint (LCP) | 2.5 s or less | up to 4 s | over 4 s |
| Interaction to Next Paint (INP) | 200 ms or less | up to 500 ms | over 500 ms |
| Cumulative Layout Shift (CLS) | 0.1 or less | up to 0.25 | over 0.25 |

Lab tools (Lighthouse, this pack's scripts) find problems; field data (Chrome UX Report, PageSpeed Insights, a RUM library such as `web-vitals`) says whether real users are affected. Test with mobile settings and throttling: many visitors, including in India, use mid-range Android phones on variable networks.

## 2. Performance playbook

| Goal | Actions |
|---|---|
| Better LCP | Serve HTML fast (static or cached, CDN); make the LCP element discoverable in HTML (not injected by JS); preload it with `fetchpriority="high"`; never lazy-load it; compress and size it; avoid render-blocking CSS/JS; keep server response time low |
| Better INP | Break long tasks, yield to the main thread, debounce handlers, avoid heavy work in event handlers, reduce hydration cost (islands, partial hydration), move work to workers, trim third-party scripts, use `content-visibility: auto` for long pages |
| Better CLS | `width`/`height` or `aspect-ratio` on all media and embeds; reserve space for dynamic content; font fallback metrics (`wm-typography`); never insert content above existing content; animate with transform |
| Images | AVIF/WebP with `srcset`/`sizes`; lazy-load below the fold; right-size; art direction with `<picture>` (`wm-svg-and-image-pipeline`) |
| Fonts | Self-host, subset, preload one or two files, `font-display`, limit weights |
| JavaScript | Ship less: code-split by route, load heavy features on demand (3D, charts, editors), remove unused dependencies, avoid large polyfills, defer non-critical scripts. Starting guideline: a few hundred KB or less of compressed JavaScript on critical routes; justify more |
| CSS | Keep critical CSS small, remove unused rules, avoid huge frameworks without purging |
| Third parties | Audit each script: business value versus cost; load after interaction or consent; use facades for embeds; self-host where licences allow |
| Caching | Hashed assets with long immutable caching; HTML short-lived or stale-while-revalidate; Brotli/gzip; HTTP/2 or 3 via the CDN |
| Resource hints | `preconnect` only to critical origins; `preload` the LCP image/font; avoid hint overuse |
| Video | `wm-video-on-the-web` |

Set a performance budget in the PRD (for example LCP target, JS and image weights, request counts) and check it in CI or before release. Measure with `python3 scripts/page_audit.py --file dist/index.html` for quick checks and Lighthouse for scores.

## 3. Accessibility (WCAG 2.2 AA essentials)

Build accessibility in from the start; it is cheaper and often a legal or procurement requirement. `references/checklists.md` has the full checklist; the essentials:

1. **Semantics:** one `h1`, ordered headings, landmarks (`header`, `nav`, `main`, `footer`), real `button` and `a`, lists and tables for lists and data. No clickable `div`s.
2. **Keyboard:** every interactive element reachable and operable; logical order; visible focus (3:1 contrast, not removed); skip link; no keyboard traps; focus not hidden behind sticky headers (2.4.11).
3. **Forms:** visible labels, correct `type` and `autocomplete`, errors linked with `aria-describedby`, error summary, no placeholder-only labels; accessible authentication (no cognitive tests, allow paste and password managers); no redundant re-entry of data.
4. **Colour and contrast:** 4.5:1 for body text, 3:1 for large text and UI boundaries; never colour alone to convey meaning (`wm-color-and-themes`).
5. **Targets:** at least 24x24 CSS px (2.5.8), 44px recommended on touch; alternatives to dragging (2.5.7).
6. **Motion and media:** honour `prefers-reduced-motion`; pause control for auto-playing motion over 5 s; captions and transcripts; no flashing over three per second.
7. **Text and zoom:** reflow at 400 percent zoom (320 CSS px wide) without two-dimensional scrolling; allow text resizing; do not disable zoom.
8. **Images:** meaningful `alt`; empty `alt` for decoration; text in images avoided.
9. **ARIA:** native HTML first; ARIA only to fill real gaps; correct roles, states and names; live regions for status messages (`role="status"`).
10. **Language:** `lang` on `html` and on foreign-language passages.

Test with three tools: automated checks (axe or Lighthouse accessibility), keyboard-only navigation of the main flows, and a screen reader pass on key pages. Automation finds only part of the problems.

## 4. Technical SEO

| Area | Requirements |
|---|---|
| Crawlability | HTTPS everywhere; correct status codes; helpful 404; 301 redirects for moved URLs; `robots.txt` that references the sitemap and does not block assets; no accidental `noindex` |
| Rendering | Important content in the HTML delivered (static or server rendered); avoid content that only appears after client-side fetches |
| Metadata | Unique `title` (about 30 to 60 characters) and `meta description` (about 120 to 160) per page; canonical URL; `lang`; viewport |
| Social cards | Open Graph and Twitter card tags with a 1200x630 image |
| Structure | Semantic headings, descriptive link text, internal links between related pages, breadcrumbs for hierarchy |
| Structured data | JSON-LD for Organization/WebSite, Product, Article, LocalBusiness, BreadcrumbList as relevant; validate with a rich-results tool; check which rich result types are currently supported |
| Sitemaps | `sitemap.xml` generated from the route list, submitted in search consoles |
| International | `hreflang` for language/region variants, one canonical per variant |
| Performance and mobile | Core Web Vitals, responsive layout, readable text, tap targets |
| Local and commerce | Consistent business name, address and phone; product pages with price, availability and reviews that are real; merchant feeds where relevant |
| Measurement | Search console verification, analytics respecting consent (`wm-services-and-integrations`) |

Content matters most: pages that satisfy a specific need with original, accurate information earn visibility. Do not stuff keywords, invent reviews or generate thin pages in bulk.

## 5. Workflow

1. Set budgets and requirements in the PRD.
2. Build semantic HTML first, then style, then enhance.
3. Run `scripts/page_audit.py` on built pages for title, description, canonical, lang, headings, alt text, form labels, landmarks, blocking scripts, image dimensions and weights, console errors.
4. Run Lighthouse and an accessibility scanner in CI where possible; fix regressions before merging.
5. Do manual passes: keyboard, screen reader, zoom, reduced motion, slow network.
6. Include results in the release report (`wm-legal-and-launch`).

## 6. Agent pitfalls

- Div soup and click handlers on non-interactive elements.
- Lazy-loading the hero image; shipping a 2 MB hero video.
- Removing focus outlines for aesthetics.
- Placeholder-only form labels; unlabeled icon buttons.
- Auto-generated alt text like "image of"; or missing alt.
- Heavy client-side rendering for marketing pages.
- Stuffing JSON-LD with invented ratings or reviews.
- Declaring Lighthouse 100 means accessible; it does not.

## Scripts and references

- `scripts/page_audit.py`: rendered-DOM audit for SEO, accessibility basics and performance hints (`--json`, exit 1 on FAIL).
- `references/checklists.md`: WCAG 2.2 AA checklist, performance checklist, SEO checklist, testing steps.
