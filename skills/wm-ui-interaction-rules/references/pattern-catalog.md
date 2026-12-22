# UI pattern catalogue

For each pattern: use it when, avoid it when, and the accessibility minimum. Prefer native HTML elements; when using a component library choose one with tested accessibility.

## Contents
1. Navigation and structure
2. Input and selection
3. Feedback and overlays
4. Content display
5. Flow and data

## 1. Navigation and structure

| Pattern | Use when | Avoid when | Accessibility minimum |
|---|---|---|---|
| Top navigation | 3 to 7 primary destinations | Many levels of hierarchy | `nav` landmark with a label, visible focus, `aria-current` |
| Mobile menu | Narrow screens | Desktop where links fit | Button with `aria-expanded`, focus trap not required for non-modal menus, Escape closes |
| Tabs | Switching related views on one page | Navigating routes (use links) | `role=tablist/tab/tabpanel`, arrow-key navigation, selected state |
| Breadcrumbs | Deep hierarchy | Flat sites | `nav` with `aria-label="Breadcrumb"`, `aria-current` on last |
| Sidebar | App with many sections | Marketing pages | Landmark, collapsible with state announced |
| Pagination | Findable, bookmarkable lists | Feeds | Links with labels, current page marked |
| Skip link | Every page | Never | First focusable element, visible on focus |

## 2. Input and selection

| Pattern | Use when | Avoid when | Accessibility minimum |
|---|---|---|---|
| Text field | Free text | Choices are known | Label, correct type, `autocomplete`, error association |
| Select | 5 to 15 fixed options | Fewer than 5 (radios) or hundreds (combobox) | Native `select` preferred |
| Combobox / autocomplete | Many options, search | Few options | `role=combobox`, listbox semantics, keyboard support, live result count |
| Radio group | Mutually exclusive, 2 to 5 options | Many options | `fieldset` and `legend`, arrow keys |
| Checkbox | Independent options, consent | Immediate toggles | Label click target, group labelled, never pre-ticked for consent |
| Switch | Immediate on/off setting | Needs a Save step | `role=switch`, state not by colour alone |
| Date picker | Dates with constraints | Birthdates (typing is faster) | Text input plus picker, keyboard operable, format hint |
| Slider | Range selection with fuzzy precision | Exact values | Label, value text, keyboard, optional numeric input |
| File upload | Documents and images | Large files without progress | Button plus drop zone, progress, type and size limits stated, remove option, errors per file |
| OTP input | One-time codes | Passwords | `autocomplete=one-time-code`, paste support, resend timer |
| Search | Findability | Tiny sites | `role=search`, clear button, suggestions, empty state |

## 3. Feedback and overlays

| Pattern | Use when | Avoid when | Accessibility minimum |
|---|---|---|---|
| Toast | Brief non-blocking confirmation | Errors needing action | `role=status`, enough time, pause on hover/focus, dismissible |
| Inline alert | Page-level or field-level messages | Transient confirmations | `role=alert` only for urgent; association with the field |
| Modal dialog | Confirmation or focused task | Content that should be a page | Native dialog or focus trap, Escape, return focus, labelled |
| Drawer / sheet | Secondary detail or filters on mobile | Critical decisions | Same as modal; swipe is optional, not required |
| Popover | Contextual controls | Required information | Trigger `aria-expanded`, Escape, focus handling |
| Tooltip | Short supplementary hint | Essential information, touch-only contexts | Shown on focus and hover, dismissible, not the only label |
| Progress and spinner | Waiting | Unknown long waits without cancel | `role=progressbar` with values or `aria-busy` region |
| Skeleton | Content layout known while loading | Instant responses | Hidden from screen readers, container `aria-busy` |

## 4. Content display

| Pattern | Use when | Avoid when | Accessibility minimum |
|---|---|---|---|
| Accordion | Long optional content (FAQ) | Primary content users need | Buttons with `aria-expanded`, panel association, headings |
| Carousel | Related media where order matters and a few items | Hiding important content | Pause control, no autoplay or pausable, keyboard and swipe, indicators labelled |
| Card | A distinct entity with image and actions | Plain lists | Single main link area; avoid nested interactive overlap |
| Data table | Comparing attributes | Layout | `th` scope, caption, sortable state, responsive strategy |
| Badge / chip | Status or filter token | Primary actions | Text label, not colour only |
| Avatar | Identity | Decoration | Alt text or name adjacent |
| Gallery / lightbox | Image sets | Single images | Keyboard, focus trap, captions, close button |
| Code block | Snippets | Long files | Language label, copy button with confirmation, horizontal scroll with focus |

## 5. Flow and data

| Pattern | Use when | Avoid when | Accessibility minimum |
|---|---|---|---|
| Stepper / wizard | Multi-step tasks with dependencies | Short forms | Step list with current marker, back navigation, summary before submit |
| Filter bar | Narrowing lists | Few items | Labelled controls, result count announced, clear all |
| Empty state | No data yet | Error | Explain, one primary action, visual |
| Confirmation | Destructive actions | Routine actions | Consequence text, safe default focus |
| Undo | Reversible actions | Irreversible | Visible for several seconds, keyboard accessible |
| Cookie consent | Where required by law | Strictly necessary storage only | Equal-weight accept and reject, preferences link, keyboard operable, no dark patterns |
| Onboarding tour | Complex apps | Simple sites | Skippable, resumable, not blocking |
