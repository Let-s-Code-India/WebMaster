# Spec templates

Copy the ones you need into the project root. Replace every `<...>`. Keep each file short.

## Contents
- PRD.md
- DESIGN.md
- TECH_STACK.md
- DATA_MODEL.md
- USER_FLOWS.md
- ASSET_PLAN.md
- MOTION_PLAN.md
- TASKS.md
- ASSUMPTIONS.md

## PRD.md

```
# <Project> PRD
Goal: <one sentence outcome for the owner>
Audience: <who, device, language, context>
Primary action: <the one thing visitors should do>
Success measures: <e.g. enquiry form submissions, checkout completion; no invented targets>
Scope (MVP): <pages and features>
Later: <cut list>
Out of scope: <explicit>
Acceptance criteria:
- [ ] <measurable check>
- [ ] release gate verdict is not BLOCKED
Risks: <dependencies, missing content, legal details>
```

## DESIGN.md

```
Design thesis: For <audience>, <brand> feels <three adjectives>, expressed through <palette id>, <font pairing>, <composition motif>, <imagery style>, <motion personality>.
Signature element: <the one memorable thing>
Palette: <id from wm-color-and-themes/assets/palettes.json> (light/dark)
Typography: <pairing id>, scale <ratio>, body <size>
Composition: <grid, density, alignment axes>
Imagery: <illustration style, photo treatment, video role>
Iconography: <family or custom set rules>
Copy voice: <3 rules with an example sentence>
Brand constraints: <logo clear space, mandatory colours>
```

## TECH_STACK.md

```
Frontend: <framework + rendering mode> because <reason>
Styling: <system> using tokens from DESIGN.md
Backend: <none | functions | service> because <reason>
Data: <database or CMS>
Auth: <approach>   Payments: <provider>
Hosting: <host + region>   CI: <GitHub Actions workflow>
Versions (verified <date> via <registry command>): <package@version list>
Rejected: <alternative and why>
```

## DATA_MODEL.md

```
Entity <Name>: id, <fields with types>, created_at, updated_at
Relations: <A 1-N B>
Constraints: <unique, not null, checks>
Sensitive fields (PII/payment): <list, retention, access>
Money: integer minor units + currency code
```

## USER_FLOWS.md

```
Flow: <name>
1. <step>
2. <step>
Errors: <what the user sees when ...>
Empty state: <...>
```

## ASSET_PLAN.md

```
| Section | Purpose | Visual idea | Method | Format/size | Alt text | Owner | Status |
|---|---|---|---|---|---|---|---|
| Hero | <...> | <...> | SVG + code loop | webm+mp4 <=15 s, poster webp | <...> | agent | todo |
```

## MOTION_PLAN.md

```
Level: calm | standard | high-end | immersive
Hero moment: <...>
Scroll beats: <beat, trigger, duration, easing>
Micro-interactions: <hover, press, focus, toasts>
Reduced motion: <what changes>
Budget: no layout-property animation; <fps target>; <max concurrent animated layers>
```

## TASKS.md

```
Slice 1: <thin end-to-end slice> | check: <command or measurement>
Slice 2: ...
Hardening: tests, audit, security, release gate
```

## ASSUMPTIONS.md

```
- Assumed <default> because <reason>. Change if <condition>.
```
