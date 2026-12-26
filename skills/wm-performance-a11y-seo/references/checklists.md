# Checklists

## Contents
1. Accessibility (WCAG 2.2 AA)
2. Performance
3. SEO
4. Manual test script (10 minutes)

## 1. Accessibility (WCAG 2.2 AA)

Perceivable
- [ ] Meaningful images have text alternatives; decorative images have empty `alt`.
- [ ] Video has captions; audio has transcripts; visual-only information has a text description.
- [ ] Reading order matches visual order; content works without CSS.
- [ ] Contrast: text 4.5:1 (large 3:1), UI components and focus indicators 3:1.
- [ ] Information is not conveyed by colour alone.
- [ ] Text resizes to 200 percent; content reflows at 320 CSS px without horizontal scroll (except data tables, maps).
- [ ] Text spacing overrides do not break layout.

Operable
- [ ] All functionality works with a keyboard; no traps; shortcuts can be turned off or remapped.
- [ ] Skip link; descriptive page titles; logical focus order; visible focus; focus not obscured by sticky UI.
- [ ] Link purpose clear from text; multiple ways to find pages.
- [ ] Pointer gestures have simple alternatives; dragging has an alternative; targets at least 24x24 px.
- [ ] No content flashes more than three times per second; auto-moving content over 5 s can be paused.
- [ ] Time limits adjustable; session timeouts warned.

Understandable
- [ ] `lang` set; labels and instructions for inputs; errors identified in text with suggestions.
- [ ] Consistent navigation and help placement; no redundant entry; accessible authentication (no puzzles, allow paste).
- [ ] No unexpected context changes on focus or input.

Robust
- [ ] Valid, semantic HTML; names, roles and values exposed for custom controls.
- [ ] Status messages announced via live regions without moving focus.

## 2. Performance

- [ ] LCP element identified, preloaded, not lazy, correct size and format.
- [ ] Hero image and fonts do not block rendering; no layout shift from late resources.
- [ ] JavaScript split by route; no large unused libraries; third parties audited.
- [ ] Images responsive (`srcset`, `sizes`), modern formats, lazy-loaded below the fold, dimensions set.
- [ ] Fonts self-hosted, subset, limited weights, fallback metrics.
- [ ] Caching headers set; compression enabled; CDN used.
- [ ] Long tasks under control (INP): no heavy synchronous handlers.
- [ ] Animations use transform and opacity; off-screen loops paused.
- [ ] Budget defined and checked; tested with CPU and network throttling.

## 3. SEO

- [ ] Unique title and meta description per page; canonical set; `lang` set.
- [ ] One `h1`; descriptive headings; semantic landmarks.
- [ ] Open Graph and Twitter tags with image; favicon set.
- [ ] `robots.txt`, `sitemap.xml`, custom 404, 301 redirects for moved URLs.
- [ ] Important content present in initial HTML; internal links with descriptive text.
- [ ] Structured data valid and truthful; no invented reviews.
- [ ] hreflang for multi-language/region sites.
- [ ] Search console and analytics connected with consent handling.

## 4. Manual test script (10 minutes)

1. Unplug the mouse: tab through the home page and the main conversion flow; check focus visibility and order.
2. Zoom to 200 percent and 400 percent; check reflow.
3. Enable reduced motion in the OS; check animations and videos.
4. Throttle to Slow 4G and 4x CPU; reload; watch LCP and layout shifts.
5. Run a screen reader on one form and one navigation menu.
6. Disable JavaScript; confirm the page still shows its content.
7. Test at 320, 375, 768, 1280 px.
8. Run `page_audit.py`, Lighthouse and an accessibility scanner; fix, then re-run.
