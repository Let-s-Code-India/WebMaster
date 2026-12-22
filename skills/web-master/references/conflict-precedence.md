# Conflict precedence

Different sources disagree: a design database recommends glassmorphism, the pack bans it, the client's brand uses it. Resolve every conflict with the same order so decisions are predictable and defensible.

## Contents
1. The order
2. Worked examples
3. Recording decisions
4. Rules that never bend

## 1. The order (highest wins)

1. **Safety, security, accessibility and law.** Contrast minimums, keyboard access, reduced motion, consent, privacy, payment safety, licence compliance. Nothing overrides these; a brand or a taste rule cannot lower them.
2. **Explicit user or client instruction and existing brand.** Logo, palette, fonts, tone and mandatory components that the owner states or already uses. If a brand choice conflicts with level 1, keep the brand's identity and adjust the minimum necessary (for example a darker shade of the brand colour for text).
3. **Web Master rules** in the specialist skills (anti-cliche rules, positive defaults, hierarchy rules).
4. **Reference databases and external guidance** (design databases, framework templates, component registries, blog advice). Use as option lists, never as authority.
5. **Framework and tool defaults.**

## 2. Worked examples

| Situation | Decision |
|---|---|
| A design database suggests glassmorphism for a SaaS landing page; the pack discourages blur surfaces | Level 3 beats level 4: use solid tinted surfaces. If the client brand uses glass (level 2), keep it on one element, ensure text contrast in level 1. |
| Client's brand blue fails 4.5:1 on white for body links | Level 1 beats level 2 for the text use. Keep the brand blue for fills and large text; derive a darker step from the same hue for links. |
| Client demands autoplaying sound on load | Level 1 (accessibility, browser policy) wins: offer muted autoplay with an explicit sound toggle. |
| Client wants Inter because it is their brand font | Level 2 beats the pack's "avoid Inter by default" rule: use it, and pair it deliberately. |
| Template ships a three-card feature row | Level 3: replace with a composition driven by the content, unless the content really has three equal items. |
| A tutorial recommends scroll-jacking | Levels 1 and 3: do not hijack native scroll; use pinned sections and scroll-linked animation instead. |
| Component registry offers a ready component with heavy dependencies | Level 4 is advice: vet it (licence, size, accessibility), then adopt, trim or rewrite. |
| User asks for a risky shortcut (store card numbers, skip consent) | Level 1: decline that part, explain, propose the compliant route. |

## 3. Recording decisions

When a conflict changes the outcome, add one line to `WM_STATE.md` under Decisions: `Conflict: <A> vs <B>; chose <X> because level <n>`. At hand-off, list brand-driven exceptions to the pack's defaults so the owner knows they are deliberate.

## 4. Rules that never bend

- Do not fabricate testimonials, metrics, logos, reviews or legal text.
- Do not ship secrets in client bundles or repositories.
- Do not copy another site's code, copy, imagery or brand identity.
- Do not remove accessibility features (focus outlines, labels, alt text, reduced-motion handling) to achieve a look.
- Do not claim verification that was not performed.
