# Audit protocol

A structured way to find real vulnerabilities and avoid both false alarms and blind spots. The central rule: the agent or person who finds a problem is not the one who confirms it.

## Contents
1. Phases
2. Roles
3. Finding format
4. Independent verification
5. Severity
6. Coverage ledger
7. Reporting and retest

## 1. Phases

1. **Scope and rules.** What is in scope (repositories, environments, URLs), what is not, what testing is allowed, where to test (staging), and who is the contact. Write it down.
2. **Reconnaissance.** Map entry points: routes and API endpoints, authentication flows, data stores, file uploads, outbound requests, third-party integrations, background jobs, admin features, build and deploy pipeline, secrets locations.
3. **Threat model.** List assets (user data, payments, admin access, brand), actors (anonymous, user, other user, staff, attacker with a stolen token), and trust boundaries (browser to server, server to database, server to third party, CI to production). For each boundary ask what could go wrong.
4. **Hypothesis generation.** Walk the categories in `web-app-checklist.md` against each component and write candidate findings as specific, testable claims ("user A can read user B's order via GET /orders/:id").
5. **Evidence gathering.** For each candidate collect evidence: code location, request and response, screenshot, log line. A candidate without evidence stays a candidate.
6. **Independent verification.** A second pass (a different reviewer or a fresh agent context) receives only the claim and the evidence pointers and tries to disprove it or reproduce it. Outcomes: confirmed, disproved, needs-info.
7. **Severity and fix.** Rate confirmed findings, propose a minimal fix, and name a regression test.
8. **Coverage and report.** Record what was and was not reviewed; produce the report (`scripts/findings_report.py`).
9. **Retest.** After fixes, repeat verification for each confirmed item.

## 2. Roles

| Role | Does | Must not |
|---|---|---|
| Finder | Recon, hypotheses, evidence | Mark its own findings as confirmed |
| Verifier | Reproduces or disproves with fresh eyes, challenges severity | Rely on the finder's reasoning without checking evidence |
| Fixer | Implements the fix and regression test | Close a finding without verifier retest |
| Owner | Decides risk acceptance | Accept risk silently |

With one agent only, simulate separation: finish the finding list, then start a new pass with only the claims and evidence, and write down the attempts to disprove each one.

## 3. Finding format (machine-readable)

```json
{
  "id": "F-001",
  "title": "Orders readable by any signed-in user",
  "severity": "high",
  "category": "access-control",
  "location": "src/api/orders.ts:42",
  "evidence": "GET /api/orders/2 with user 1 session returns order 2 (owner user 2)",
  "impact": "Customer names, addresses and purchases exposed",
  "fix": "Query by id and owner; return 404 when not owned; add test",
  "status": "confirmed",
  "found_by": "finder",
  "verification": { "verifier": "reviewer", "result": "confirmed", "notes": "Reproduced on staging with two accounts" }
}
```

## 4. Independent verification checklist

- Can I reproduce it from the evidence alone?
- Is there a mitigating control elsewhere (CDN rule, database policy, framework default)?
- Is the precondition realistic (does the attacker need admin access already)?
- Is the impact as claimed (data exposure, account takeover, money loss)?
- Is the proposed fix complete, and does a regression test cover it?

## 5. Severity

| Level | Meaning | Examples |
|---|---|---|
| Critical | Remote compromise or mass data exposure with little effort | Exposed service key with write access, unauthenticated admin, SQL injection on login |
| High | Serious impact with low or moderate effort | IDOR on personal data, stored XSS on authenticated pages, payment amount tampering |
| Medium | Limited impact or needs favourable conditions | Missing rate limits on login, weak session expiry, CSRF on low-risk actions |
| Low | Hardening gaps | Missing referrer policy, verbose server banner |
| Info | Observations | Outdated but unaffected dependency |

Consider likelihood, impact, required privileges, user interaction and data sensitivity.

## 6. Coverage ledger

A table of areas and status (reviewed, partial, not-reviewed) with notes, for example: authentication, authorisation, payments, file uploads, outbound requests, admin, third-party scripts, infrastructure, CI/CD, secrets, dependencies, logging. Unreviewed areas are stated in the report; "no findings" never means "no problems", only "nothing found in what was reviewed".

## 7. Reporting and retest

Report confirmed findings first (severity order), then unverified claims, disproved candidates (shows diligence and prevents re-reporting), open questions and the coverage ledger. Block launch on confirmed critical and high findings unless the owner explicitly accepts the risk in writing. After fixes, rerun the verifier on each item and the baseline tools.
