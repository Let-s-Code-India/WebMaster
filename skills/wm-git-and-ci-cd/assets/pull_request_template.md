## What and why
<!-- One paragraph: the change and the reason. Link the task or issue. -->

## How it was verified
<!-- Paste command output: build, tests, scripts (viewport_shots, page_audit, slop_scan, motion_lint, secret_scan). -->
- [ ] Build, lint, typecheck and tests pass
- [ ] Responsive check at 375 / 768 / 1280 / 1920 (no horizontal overflow)
- [ ] Accessibility: keyboard path, focus visible, reduced motion respected
- [ ] No secrets, keys or personal data added; environment variables documented in `.env.example`

## Risk and rollout
<!-- Data migrations, breaking changes, feature flags, rollback plan. -->

## Review notes for the reviewer
- [ ] AI-generated code reviewed line by line (authorisation checks, input validation, error handling)
- [ ] New dependencies verified (exist, maintained, licence acceptable)
- [ ] Screenshots or contact sheet attached for visual changes

## Not verified
<!-- Be explicit: real devices, live payments, email deliverability, etc. -->
