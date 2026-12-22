# Stack decision guide

## Contents
1. Rendering strategies
2. Framework comparison
3. Decision checklist
4. Hosting implications
5. Migration and lock-in

## 1. Rendering strategies

| Strategy | What it means | Use for | Watch out |
|---|---|---|---|
| SSG (static generation) | HTML built at build time | Marketing, docs, blogs, portfolios | Rebuild needed for content changes (use a CMS webhook) |
| SSR (server rendering) | HTML rendered per request | Personalised or frequently changing pages | Server cost and latency; cache where possible |
| ISR / on-demand revalidation | Static pages regenerated in the background | Catalogues and content that changes occasionally | Host support and cache invalidation complexity |
| CSR (client rendering) | Browser builds the page from JSON | Authenticated dashboards | Poor SEO and slow first paint if misused |
| Islands | Static HTML with small interactive components | Content sites with a few widgets | Mixed mental model |
| Streaming / server components | Server sends UI progressively | Data-heavy pages in capable frameworks | Framework-specific; keep it simple |

Default order of preference for public pages: static first, then server rendering where data must be fresh, client rendering only behind login.

## 2. Framework comparison (verify current versions and status before choosing)

| Option | Strengths | Trade-offs |
|---|---|---|
| Plain HTML/CSS/JS | No build, fastest, easiest to host | Manual templating for many pages |
| Astro | Static output, islands, content collections, any UI library | Less suited to highly interactive apps |
| Next.js | Full-stack React, many rendering modes, huge ecosystem | Complexity, fast-moving APIs, hosting-specific features |
| React Router / Remix style frameworks | Web-standards data loading, progressive enhancement | Smaller ecosystem than Next |
| SvelteKit | Small bundles, simple reactivity | Smaller talent pool |
| Nuxt | Vue ecosystem with full-stack features | Vue-specific |
| Vite + React SPA | Simple tooling for apps behind login | No built-in SEO or server rendering |
| Headless CMS + static site | Editors work independently | Extra service and cost |
| Hosted commerce | Payments, taxes, inventory handled | Platform fees and theming limits |

## 3. Decision checklist

1. Do pages need to be found by search engines? Prefer static or server rendering.
2. Is content edited by non-developers? Add a CMS or Markdown workflow.
3. Is there login and per-user data? Plan auth (`wm-auth-and-identity`) and server rendering or an SPA.
4. Is it a store? Evaluate hosted commerce before custom (`wm-payments-and-commerce`).
5. How animation-heavy is it? Keep rendering simple so motion stays smooth.
6. Who maintains it after launch and what do they know? Choose their stack where reasonable.
7. Where will it be hosted and at what cost? (`wm-hosting-infra-and-cost`)
8. What is the smallest stack that satisfies the above? Choose that.

## 4. Hosting implications

Static output runs anywhere cheaply (object storage plus CDN, static hosts). Server rendering needs a Node or edge runtime; framework features sometimes depend on a particular host, so confirm compatibility with the chosen host before committing. Edge runtimes limit available libraries.

## 5. Migration and lock-in

Keep business logic out of framework-specific files; keep content in portable formats (Markdown, JSON, standard SQL); wrap vendor SDKs behind small modules; document environment and deployment steps in the README.
