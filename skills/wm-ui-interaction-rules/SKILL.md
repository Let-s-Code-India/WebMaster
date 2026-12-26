---
name: wm-ui-interaction-rules
description: Defines how interface elements behave and rank. Covers button hierarchy (primary, secondary, tertiary, destructive) with checkout and form examples, the five states every component needs, forms and validation, dialogs and confirmations, feedback and notifications, navigation, tables, loading and empty states, and a catalogue of about thirty UI patterns with when-to-use rules and accessibility requirements. Use when building or reviewing UI components, forms, checkout or ordering flows, dashboards and admin screens, or when deciding which control, pattern or action emphasis to use.
---

# UI interaction rules

**Paths.** Every path here starts from this skill's own folder (the one holding `SKILL.md`), and `../<skill-name>/` is a neighbouring skill. Run a script by its full path while staying in the user's project folder, so output lands in the project. If a neighbouring skill is not installed, say so instead of guessing another location.

Interfaces fail when everything shouts, when states are missing, and when the wrong control is used for the job. These rules make decisions mechanical.

## Operating contract

- Probe before promising: check which tools exist (code execution, browser, ffmpeg, network) and say what you could not verify.
- Measure before judging: prefer this skill's scripts and numeric checks to eyeballing; open screenshots only for flagged problems and the final review.
- Never invent facts such as versions, prices, quotas, API shapes, legal rules or quotes. Verify them, cite the source and date, or leave a clearly marked slot.
- Pair every prohibition with its replacement and apply the replacement.
- When the `web-master` skill is available, follow its routing, precedence order and release gate. Otherwise apply this order: safety, accessibility and law; client brand; these rules; reference databases; tool defaults.

## 1. Button hierarchy (one primary action per view)

| Rank | Purpose | Visual spec | Position |
|---|---|---|---|
| Primary | The one action the view exists for | Filled with the brand colour (`--color-brand` / `--color-on-brand`), largest size, strongest weight, 48px high on mobile, full width on small screens | Where the eye ends: bottom right of a form or card, or bottom of a mobile screen |
| Secondary | Common alternative that continues the flow | Outline or tonal fill, same height as primary, medium emphasis | Next to the primary, visually quieter |
| Tertiary | Low-stakes navigation (back, learn more, skip) | Text button with underline on hover, small | Far from the primary or inline |
| Destructive | Irreversible or costly action (cancel order, delete) | Small, text or outline style in the danger colour, never the most prominent; confirmation required | Separated from the primary by space so it is not hit by mistake |

Rules:
- Never two filled primaries in one view. If two actions feel equal, the screen mixes two tasks: split it.
- The label is a verb plus object ("Pay Rs 1,499", "Add to cart", "Cancel order"), not "Submit" or "OK".
- Loading state replaces the label with a spinner and keeps the width; the button is disabled with `aria-busy`, and double submits are prevented server-side too.
- Disabled buttons are used sparingly; prefer enabled buttons that explain what is missing on click.
- Minimum target 44x44px on touch; 8px or more between adjacent targets.

### Example: order review page

| Action | Rank | Treatment |
|---|---|---|
| Pay now | Primary | Large filled brand button, full width on mobile, shows the amount, lock icon optional, loading state, focus ring |
| Continue shopping | Secondary | Medium outline button placed beside or above the payment area, never competing with Pay now |
| Cancel order | Destructive tertiary | Small danger-coloured text button set apart; on click open a confirmation dialog |

Cancel confirmation dialog pattern: title states the object ("Cancel this order?"), body states the consequence ("Your cart is kept. Any payment started will be reversed within 5 to 7 business days."), actions are "Keep order" (primary, safe default focus) and "Cancel order" (destructive). Prefer undo ("Order cancelled. Undo") when the action is reversible for a short period.

## 2. The five states (every component, every time)

| State | Requirement |
|---|---|
| Default and interactive (hover, focus, active) | Visible focus ring that meets 3:1 contrast; hover is not the only affordance; pressed feedback within 100 ms |
| Loading | Skeleton shaped like the content for page or list loads, spinner for short inline actions, progress for long tasks; `aria-busy` and live-region updates |
| Empty | Why it is empty, what to do, one primary action, an illustration or visual |
| Error | What happened in plain words, how to fix, retry action, error details only in logs; keep user input |
| Success and partial | Confirmation with the next step; partial failures list what succeeded |

Also: disabled, read-only, offline, permission-denied, and long-content states (very long names, 200 characters, no spaces, RTL, numbers like 1,00,000.00).

## 3. Forms

- Visible labels above fields; placeholder is a hint, never the label; group related fields with `fieldset` and `legend`.
- Correct `type`, `inputmode`, `autocomplete` (for example `email`, `tel`, `one-time-code`, `postal-code`) so mobile keyboards and autofill work.
- Validate on blur and on submit, not on every keystroke; show errors inline beside the field, link an error summary at the top for long forms; associate errors with `aria-describedby` and set `aria-invalid`.
- Mark required fields and optional ones consistently; ask only for what is needed.
- Preserve input on error; never clear a form on failure.
- Single column by default; two columns only for short related pairs (city and postal code).
- Submit button states per section 1; after success move focus to a confirmation or the next step.
- Long forms: save progress, show steps and a progress indicator, allow going back.
- Passwords: allow paste and a show/hide toggle; no arbitrary complexity rules; show requirements before typing.
- Phone numbers: accept country codes; for India support +91 and 10-digit input patterns without forcing spaces.

## 4. Dialogs, overlays and feedback

| Need | Use | Not |
|---|---|---|
| Confirm a destructive or irreversible action | Modal dialog with consequence text | A toast |
| Short success or info message | Toast (auto-dismiss 4 to 6 s, `role="status"`, pause on hover/focus) | Modal |
| Error that blocks progress | Inline message plus focus management | Toast only |
| Extra detail or secondary task | Drawer or popover | New page when context matters |
| Choose from a few options | Radio group or segmented control | Dropdown for under 5 options |
| Choose from many options | Select or combobox with search | Long radio lists |
| Turn a setting on or off immediately | Switch with a label and state text | Checkbox that needs a save |
| Opt in to something or multiple selections | Checkbox | Switch |

Modals: use the native `<dialog>` with `showModal()` or a vetted primitive; trap focus, close on Escape, return focus to the trigger, prevent background scroll, label with `aria-labelledby`, keep one modal at a time, and never open one on page load for marketing.

## 5. Loading, skeletons and optimistic UI

- Skeletons mirror the final layout (same heights and aspect ratios) to prevent layout shift; shimmer is subtle and removed under `prefers-reduced-motion`.
- Show skeletons only after about 150 to 200 ms and keep them at least 300 ms to avoid flashes.
- Use optimistic updates for low-risk actions (like, reorder), roll back with a clear message on failure.
- Long operations show progress and allow leaving the page where possible.

## 6. Navigation and structure

- Primary navigation visible on desktop, a menu button on mobile with `aria-expanded` and `aria-controls`.
- Current location indicated with `aria-current="page"` and a visual cue not relying on colour alone.
- Tabs switch content within a page (use `role="tablist"` patterns or links for routes); breadcrumbs for hierarchy; pagination or infinite scroll with a "load more" fallback and preserved position.
- Search: visible, forgiving, with result counts, empty-state suggestions and recent queries.
- Footers carry legal links, contact and secondary navigation.

## 7. Tables, lists and data

- Tables only for tabular data; sticky header, sortable columns with `aria-sort`, row hover and keyboard focus, density option for dashboards.
- On mobile: horizontal scroll within a container or convert rows to labelled cards.
- Numbers right-aligned and tabular; dates in a consistent unambiguous format (for example 12 Dec 2026); currency with symbol and locale formatting (en-IN groups as 1,00,000).
- Bulk actions: selection with count, destructive bulk actions confirmed.

## 8. Pattern catalogue

`references/pattern-catalog.md` lists about thirty patterns (accordion, tabs, carousel, combobox, date picker, toast, tooltip, stepper, file upload, filter bar and more) with when to use, when to avoid and accessibility requirements. Read it when choosing or building a pattern you are unsure about.

## 9. Checkout and commerce specifics

Show total cost early (shipping, taxes, fees); guest checkout; address autocomplete; delivery estimate; payment methods local to the audience (UPI, cards, netbanking, wallets in India); order summary always visible or one tap away; trust cues that are real (policies, contact, secure payment provider name); clear errors for failed payments with recovery options; confirmation page and email. Payment logic and amounts must be computed on the server (`wm-payments-and-commerce`).

## 10. Agent pitfalls

- Using multiple primary buttons or equal-weight buttons side by side.
- Generic "Submit" labels and error messages like "Something went wrong".
- Hover-only controls that are unusable on touch.
- Custom selects, modals and menus built without keyboard and ARIA support; prefer native elements or tested primitives.
- Forgetting empty, loading and error states.
- Disabling the browser's zoom or autofill.

## Reference

- `references/pattern-catalog.md`: about thirty UI patterns with rules.
