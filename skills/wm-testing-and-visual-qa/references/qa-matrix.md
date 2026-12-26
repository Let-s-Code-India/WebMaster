# QA matrix

> Paths in this file start from the skill folder (the one holding `SKILL.md`), not from this file's folder.

## Contents
1. Viewports
2. Themes and preferences
3. States to see on every key page
4. Devices and browsers
5. Network and CPU conditions
6. Pre-release test pass (30 minutes)

## 1. Viewports (CSS pixels)

| Width | Represents | Why |
|---|---|---|
| 320 | Small phones, 400 percent zoom reflow | WCAG reflow and the narrowest layouts |
| 375 | Typical phone | Primary mobile design target |
| 768 | Tablet portrait | Layout switch zone |
| 1024 | Tablet landscape, small laptop | Navigation and grid changes |
| 1280 | Laptop | Primary desktop design target |
| 1920 | Large desktop | Maximum widths, empty space, image quality |

Check portrait and landscape on phones; very wide (2560) for max-width containers.

## 2. Themes and preferences

- Light and dark colour schemes (`prefers-color-scheme`), and the manual toggle.
- `prefers-reduced-motion: reduce`.
- Increased text size (200 percent zoom) and forced colours (high contrast) where relevant.
- JavaScript disabled: content still readable.
- Language and script variants (Hindi, long strings, RTL if supported).

## 3. States to see on every key page

Loading (skeletons), empty, error, offline, partial data, very long content, very short content, no images, slow images, logged out, logged in, permission denied, expired session, form validation errors, success confirmation.

## 4. Devices and browsers

| Target | Minimum coverage |
|---|---|
| Chromium (Chrome, Edge) | Every build |
| WebKit (Safari engine) | Every release; iOS Safari on a real device when possible |
| Firefox | Every release |
| Mid-range Android | Real device or reliable emulation; check performance |
| Older but supported versions | As defined in the PRD browser list |

## 5. Network and CPU conditions

Slow 4G with 4x CPU throttling for performance checks; offline and flaky network for error handling; high latency for forms and payments; ad blockers on and off for analytics-dependent features.

## 6. Pre-release test pass (30 minutes)

1. Run all scripts: `viewport_shots.py`, `../wm-performance-a11y-seo/scripts/page_audit.py`, `../wm-animation-debugging/scripts/frame_probe.py`, `../wm-video-on-the-web/scripts/video_audit.py`/`../wm-video-on-the-web/scripts/play_check.py`, `../wm-design-direction/scripts/slop_scan.py`, `../wm-animation-foundations/scripts/motion_lint.py`, security scripts, `../wm-legal-and-launch/scripts/ship_check.py`.
2. Click through every navigation item and footer link.
3. Complete the primary conversion flow on phone and desktop.
4. Submit every form with valid, invalid and empty data.
5. Check 404, 500 and offline pages.
6. Keyboard-only run of the main flow; reduced-motion run.
7. Dark mode and zoom 200 percent.
8. Read the page as the audience: copy, numbers, links, legal pages, contact details.
9. Verify analytics and consent behaviour, email delivery, payment sandbox, webhooks.
10. Write the release report with any untested areas.
