---
name: wm-git-and-ci-cd
description: Sets up version control, continuous integration and safe deployment for web projects on GitHub. Covers repository hygiene (README, licence, gitignore, env example, agent instructions), commit and branch conventions, pull request templates and review of AI-generated code, a hardened GitHub Actions workflow, pinning actions to commit SHAs with a tool, dependency update automation, environments and secrets, preview and production deployment, releases, rollback and large-file handling. Use when creating or organising a repository, writing CI or deployment pipelines, hardening workflows, preparing a project for contributors or agents, or handling a leaked secret in history.
---

# Git and CI/CD

**Paths.** Every path here starts from this skill's own folder (the one holding `SKILL.md`), and `../<skill-name>/` is a neighbouring skill. Run a script by its full path while staying in the user's project folder, so output lands in the project. If a neighbouring skill is not installed, say so instead of guessing another location.

A good pipeline makes the safe path the easy path: every change is reviewed, built, tested, scanned and previewed before it can reach users, and every deploy can be undone.

## Operating contract

- Probe before promising: check which tools exist (code execution, browser, ffmpeg, network) and say what you could not verify.
- Measure before judging: prefer this skill's scripts and numeric checks to eyeballing; open screenshots only for flagged problems and the final review.
- Never invent facts such as versions, prices, quotas, API shapes, legal rules or quotes. Verify them, cite the source and date, or leave a clearly marked slot.
- Pair every prohibition with its replacement and apply the replacement.
- When the `web-master` skill is available, follow its routing, precedence order and release gate. Otherwise apply this order: safety, accessibility and law; client brand; these rules; reference databases; tool defaults.

## 1. Repository hygiene (day one)

| File | Purpose | Template |
|---|---|---|
| `README.md` | What it is, how to run, build, test, deploy; environment variables; links | write for a new developer |
| `LICENSE` | Terms of use (or "proprietary") | choose deliberately |
| `.gitignore` | Keep dependencies, build output, secrets, artefacts out | `assets/gitignore-web.txt` |
| `.env.example` | Names of all environment variables, no values | one line each with a comment |
| `AGENTS.md` (or the agent tool's own instruction file) | Commands, conventions, boundaries and definition of done for coding agents | `assets/AGENTS.md.template` |
| `.github/pull_request_template.md` | Verification evidence and risk notes | `assets/pull_request_template.md` |
| `.github/dependabot.yml` | Automated dependency and action updates | `assets/dependabot.yml` |
| `CODEOWNERS` | Required reviewers for sensitive paths (auth, payments, infra) | as needed |
| `SECURITY.md` | How to report vulnerabilities | short contact policy |

Commit `package-lock.json` (or equivalent) for reproducible builds. Keep large media out of Git: use object storage or a CDN; use Git LFS only when binaries must be versioned.

## 2. Branching and commits

- Trunk-based with short-lived branches (`feat/checkout-summary`, `fix/mobile-overflow`); merge by pull request; keep `main` deployable.
- Small pull requests that do one thing; link the task; include screenshots or a contact sheet for visual changes and command output for behaviour.
- Conventional Commits (`feat:`, `fix:`, `docs:`, `chore:`, `refactor:`, `test:`, `perf:`) with imperative subjects; explain why in the body when it is not obvious. This enables changelogs and semantic versioning.
- Protect `main`: require pull requests, passing checks, up-to-date branches and at least one review (two for sensitive paths); disallow force pushes; require signed commits if the organisation uses them.

## 3. Reviewing (including AI-generated code)

Review the diff as if a stranger wrote it. Check authorisation and input validation on every endpoint, error handling, new dependencies (verify they exist and are maintained), secrets, logging of personal data, accessibility, performance (bundle size, images), and whether tests prove the behaviour. Look for convincing but wrong code: invented APIs, silent catch blocks, disabled checks, copied license-incompatible code. Require evidence in the PR description rather than assertions.

## 4. Continuous integration

`assets/ci-node.yml` is a hardened starting workflow: read-only token (`permissions: contents: read`), no persisted credentials, concurrency cancellation, timeouts, install with a lockfile, lint, typecheck, tests, build, dependency audit, secret scan with history, artifacts, and an optional Playwright job (`wm-testing-and-visual-qa`).

Add as the project grows: matrix builds for supported Node versions, caching, Lighthouse or page-audit budgets on a preview URL, container image scans, database migration dry-runs, and link checks.

### Workflow security rules

1. Least privilege: set `permissions` at the top and widen per job only when needed (for example `id-token: write` for cloud login, `pull-requests: write` for comments).
2. Pin third-party actions to full commit SHAs:
   ```
   python3 scripts/pin_actions.py .github/workflows --check
   python3 scripts/pin_actions.py .github/workflows --write
   ```
   The tool resolves tags to commit SHAs (annotated tags dereferenced) and keeps the tag as a comment; dependabot can update pinned actions.
3. Prefer actions from verified creators; read what an action does before using it; avoid actions that need broad secrets.
4. Never run untrusted code with secrets: be careful with `pull_request_target` and `workflow_run`; do not check out and execute fork code in privileged contexts.
5. Never echo secrets; use environment-scoped secrets and protected environments with required reviewers for production.
6. Use short-lived credentials via OpenID Connect to cloud providers instead of long-lived access keys where supported.
7. Treat script injection: never interpolate `${{ github.event.* }}` text (titles, branch names) directly into shell commands; pass values through environment variables.
8. Cache only non-sensitive paths; set artifact retention; avoid uploading `.env` or credentials.

## 5. Deployment

| Stage | Practice |
|---|---|
| Preview per pull request | Automatic preview URL for review, QA scripts and stakeholders; protected from indexing (`noindex`, basic auth or platform protection) |
| Production | Deploy from `main` after checks pass; use a protected environment and required approval for risky changes |
| Database changes | Run migrations before or with the release following expand and contract (`wm-database-and-data-modeling`); take a backup first |
| Configuration | Environment variables per environment; validate at startup; no secrets in the build output |
| Feature flags | Ship incomplete features dark; remove flags after rollout |
| Smoke test | After deploy, run a minimal journey and header check against the live URL |
| Rollback | Redeploy the previous artefact or revert the commit within minutes; document the command |
| Observability | Error tracking, uptime checks and a deploy marker so regressions are traceable |

Keep the deploy mechanism simple and repeatable: a platform's Git integration, or a workflow that builds once and promotes the same artefact from staging to production.

## 6. Releases and versioning

Use semantic versioning for libraries and APIs; for sites use dated or sequential releases with tags. Generate changelogs from conventional commits. Tag the commit that went to production; attach the release report (`wm-legal-and-launch`).

## 7. When a secret was committed

Rotate the credential immediately (this is the real fix); then remove it from the current code; rewrite history only if needed (`git filter-repo` or a similar tool) and force-push with team coordination; ask GitHub support or use secret scanning alerts if the repository is public; invalidate caches and forks as far as possible; add the scan to CI (`../wm-security-hardening/scripts/secret_scan.py`, push protection). Assume anything pushed to a public repository is compromised.

## 8. Working with coding agents in the repository

Provide `AGENTS.md`; let agents work on branches and open pull requests rather than pushing to `main`; require the PR template evidence; keep CI as the arbiter; restrict agent credentials to the least privilege (no production secrets); review agent diffs the same way as human ones.

## 9. Agent pitfalls

- Using `actions/...@main` or unpinned third-party actions; broad `permissions: write-all`.
- Committing `.env`, build output, `node_modules` or large media.
- Force-pushing to shared branches; huge unfocused commits.
- Passing secrets to pull requests from forks; interpolating untrusted text into shell steps.
- CI that only builds: no tests, no audit, no scan.
- Deploying from a laptop without a record or rollback path.

## Scripts and assets

- `scripts/pin_actions.py`: check and pin GitHub Actions to commit SHAs (uses `git ls-remote`, falls back to the GitHub API).
- `assets/ci-node.yml`, `assets/dependabot.yml`, `assets/pull_request_template.md`, `assets/gitignore-web.txt`, `assets/AGENTS.md.template`.
