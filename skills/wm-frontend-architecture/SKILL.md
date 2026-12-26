---
name: wm-frontend-architecture
description: Chooses and structures the frontend stack for websites and web apps. Covers stack selection by project type (static, content, app, store, dashboard), rendering strategy, feature-based folder structure with one-way imports, state layers, data fetching, forms, styling with design tokens, accessible component primitives and vetted component registries, dependency verification against hallucinated or risky packages, environment variables, i18n, and keeping small sites simple. Use when starting a project, picking a framework, structuring code, adding libraries or components, or reviewing frontend code quality.
---

# Frontend architecture

**Paths.** Every path here starts from this skill's own folder (the one holding `SKILL.md`), and `../<skill-name>/` is a neighbouring skill. Run a script by its full path while staying in the user's project folder, so output lands in the project. If a neighbouring skill is not installed, say so instead of guessing another location.

The best architecture is the simplest one that meets the requirements and will not embarrass the next developer. Choose from facts in the PRD, then structure for change.

## Operating contract

- Probe before promising: check which tools exist (code execution, browser, ffmpeg, network) and say what you could not verify.
- Measure before judging: prefer this skill's scripts and numeric checks to eyeballing; open screenshots only for flagged problems and the final review.
- Never invent facts such as versions, prices, quotas, API shapes, legal rules or quotes. Verify them, cite the source and date, or leave a clearly marked slot.
- Pair every prohibition with its replacement and apply the replacement.
- When the `web-master` skill is available, follow its routing, precedence order and release gate. Otherwise apply this order: safety, accessibility and law; client brand; these rules; reference databases; tool defaults.

## 1. Choose the stack from the project, not from habit

| Project | Default choice | Why | Escalate when |
|---|---|---|---|
| Brochure or portfolio, up to about ten pages | Plain HTML, CSS and a little JavaScript, or Astro | Fastest, simplest, most robust; zero framework tax | Many content editors, dynamic data |
| Marketing or content site with SEO, blog, docs | Astro, or Next.js with static generation, plus Markdown/MDX or a headless CMS | Static output, islands for interactivity | Heavy personalisation |
| Animation-heavy brand site | Astro or Next static plus GSAP/CSS and the motion skills | Control over rendering and performance | Complex app state |
| Interactive web app with accounts and server data | Next.js App Router, Remix/React Router framework, SvelteKit or Nuxt | Routing, data loading, server rendering | Offline-first or native needs |
| Dashboard or admin behind login | Vite + React (or Vue/Svelte) SPA with a typed data layer | SEO irrelevant, rapid iteration | Very large teams |
| Online store | Hosted commerce (Shopify storefront, a headless commerce engine) before custom | Payments, tax, inventory, compliance are costly to build | Unusual catalogue/pricing logic |

`references/stack-decision-guide.md` gives rendering strategies (SSG, SSR, ISR, CSR, islands, streaming), a comparison of frameworks and a decision checklist. Record the choice and rejected alternatives in `TECH_STACK.md`.

## 2. Verify before you depend

AI agents invent package names and use stale versions. Before adding a dependency:

```
python3 scripts/verify_deps.py package.json          # NOT_FOUND, DEPRECATED, NEW_RELEASE, YOUNG, STALE, LICENSE, SCRIPTS, LOW_USE
python3 scripts/verify_deps.py --packages gsap,lenis
```

Then: install it (do not assume), import it in a smoke test, check the licence fits the client (copyleft and non-commercial licences need review), prefer well-maintained packages with a clear API, pin through the lockfile, and run `npm audit` or the package manager equivalent. Do not adopt a version published in the last two weeks without reading its changelog. Treat install scripts and unknown maintainers as risks. Fewer dependencies mean fewer problems.

## 3. Folder structure (feature-based, one-way imports)

```
src/
  app/            routes, layouts, providers, global styles entry
  features/
    <feature>/    components/, api/, hooks/, types.ts, index.ts   (owns its UI, data and logic)
  components/     shared presentational primitives (Button, Dialog, Field)
  lib/            api client, formatters, helpers, config, env validation
  styles/         tokens.css (from wm-color-and-themes), base.css, utilities
  assets/         images, fonts, svg
```

Rules: imports flow one way (`lib`, `components` -> `features` -> `app`); features do not import from other features (compose them in `app`); avoid barrel files that hide cycles and defeat tree shaking; colocate tests; name by domain, not by type, when features grow. Small sites can stay flat.

## 4. State, data and forms

| Kind of state | Where it lives |
|---|---|
| Server data (lists, records, user profile) | A data library with caching (TanStack Query, SWR, framework loaders/server components); never copy it into global stores |
| URL state (filters, pagination, tabs, search) | Route params and search params so links and back/forward work |
| Form state | A form library with schema validation (for example React Hook Form + Zod) or native form handling with server validation |
| Local UI state (open/closed, hover, draft) | Component state |
| Cross-cutting client state (cart draft, theme) | Small store or context, persisted deliberately (guard `localStorage` in try/catch) |

Always validate on the server as well as the client. Model loading, empty, error and success states for every fetch (`wm-ui-interaction-rules`). Handle errors with boundaries and meaningful fallbacks, and log them (`wm-services-and-integrations`).

## 5. Styling system

- Design tokens (colour, type, spacing, radius, motion) as CSS custom properties generated from `wm-color-and-themes` and `wm-typography`. Components consume tokens only.
- One styling method per project: CSS Modules, utility CSS or a CSS-in-JS solution that supports server rendering. If using a utility framework, map its theme to the tokens and check its current major version and configuration style before writing config.
- Use logical properties (`margin-inline`) for internationalisation; use container queries for reusable components; keep specificity low.
- Animation code lives beside components but cleans up after itself (`wm-animation-foundations`).

## 6. Components and accessibility

- Build on accessible primitives rather than hand-rolled widgets: native elements first (`dialog`, `details`, `button`, `select`), then headless libraries (Radix, React Aria, Base UI, Ark UI) for complex widgets.
- Component registries and copy-in libraries (the shadcn/ui model, community registries such as 21st.dev) speed up work. Treat each component as third-party code you now own: follow `references/component-sourcing-and-vetting.md` (licence, dependencies, accessibility, size, tokens, states) before adopting.
- API design: small, composable props; `children` and slots over configuration objects; controlled and uncontrolled variants; forward refs; sensible defaults; no boolean-prop explosions.

## 7. Configuration and environment

- Separate public and secret variables. Variables exposed to the browser (framework prefixes such as `NEXT_PUBLIC_`, `VITE_`, `PUBLIC_`) must never contain secrets.
- Validate environment at startup with a schema; fail fast with clear messages; provide `.env.example`.
- Centralise constants and feature flags; no magic strings in components.

## 8. Internationalisation and content

- Use an i18n library when more than one language is planned; keep strings out of components; plan for text expansion (30 percent) and scripts such as Devanagari (`wm-typography`).
- Format dates, numbers and currency with `Intl` (en-IN grouping for rupees: 12,34,567).
- Content in Markdown/MDX or a headless CMS with typed schemas; image handling through the pipeline in `wm-svg-and-image-pipeline`.

## 9. Quality gates

- TypeScript in strict mode for apps (JavaScript with JSDoc is fine for small static sites).
- Linting and formatting wired into the editor and CI (ESLint or Biome, Prettier or equivalent); accessibility lint rules on.
- Build, typecheck, lint and test run in CI (`wm-git-and-ci-cd`) and locally with one command.
- Bundle budget: measure with the framework's analyser; load heavy features (3D, charts, editors) on demand.

## 10. Agent pitfalls

- Choosing a heavy framework for a five-page site, or a static generator for an authenticated app.
- Importing a package that does not exist or using an outdated API; skipping the install-and-build check.
- Fetching data in `useEffect` and storing it in global state.
- Putting secrets in client-exposed environment variables.
- Copying a component with its own colour values and ignoring tokens.
- Cross-feature imports and circular dependencies.
- Adding libraries for things the platform now does natively (dialogs, popovers, smooth anchors, container queries).

## Scripts and references

- `scripts/verify_deps.py`: registry check for invented, deprecated, new, stale or risky packages.
- `references/stack-decision-guide.md`: rendering strategies, framework comparison, checklist.
- `references/component-sourcing-and-vetting.md`: how to adopt components from registries and libraries safely.
