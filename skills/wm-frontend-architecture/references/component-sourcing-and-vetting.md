# Component sourcing and vetting

> Paths in this file start from the skill folder (the one holding `SKILL.md`), not from this file's folder.

Ready-made components (registries, copy-in libraries, open-source examples) save time. Adopting one means owning its code, bugs and licence.

## Contents
1. Sources
2. Vetting checklist
3. Adoption procedure
4. When to write your own

## 1. Sources

| Source | Notes |
|---|---|
| Native HTML elements | First choice: `dialog`, `details`, `select`, `input` types |
| Headless primitives (Radix, React Aria, Base UI, Ark) | Accessibility and behaviour without styling |
| Copy-in component sets (the shadcn/ui model) | You own the source; style with your tokens |
| Community registries (for example 21st.dev) and AI component tools | Fast inspiration and starting points; quality varies widely |
| Open-source examples and templates | Read, learn the pattern, rewrite to your standards |

## 2. Vetting checklist

| Check | Pass condition |
|---|---|
| Licence | Permissive (MIT, Apache-2.0, BSD, ISC) or permission in writing; keep licence notices where required |
| Dependencies | Few, maintained, verified with `verify_deps.py`; no install scripts |
| Accessibility | Keyboard operable, correct roles/labels, focus visible, no focus traps, reduced motion respected |
| Responsiveness | Works from 320px up; no fixed pixel widths |
| States | Default, hover, focus, active, disabled, loading, error, empty handled |
| Tokens | Colours, radii, spacing, type map to your tokens (no hard-coded hex or font names) |
| Size | Bundle impact acceptable; no giant animation library for one effect |
| Animation | Transform and opacity only; no layout thrash (`../wm-animation-foundations/scripts/motion_lint.py`) |
| Code quality | Typed, readable, no `any`-driven hacks, no leftover demo code |
| Content | No placeholder copy, fake logos or invented claims |

## 3. Adoption procedure

1. Read the source completely; run it in isolation.
2. Remove what you do not need; replace styling values with tokens.
3. Fix accessibility and state gaps.
4. Add it to `components/` (shared) or the owning feature; write a short usage example and test the key behaviour.
5. Record provenance (source URL and licence) in a code comment or `THIRD_PARTY.md` where the licence asks for attribution.
6. Re-run lint, motion lint, build and the page audits.

## 4. When to write your own

Write your own when the component is small (a button, a badge), when it carries brand identity (hero, navigation, signature element), when the vetted version would need more changes than a rewrite, or when licences or dependencies are unclear.
