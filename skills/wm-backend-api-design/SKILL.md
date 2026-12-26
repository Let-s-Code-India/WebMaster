---
name: wm-backend-api-design
description: Designs and builds reliable, secure web backends and APIs. Decides whether a backend is needed and which architecture fits, chooses REST, RPC or GraphQL, applies conventions for resources, status codes, RFC 9457 errors, pagination, idempotency, caching, CORS and rate limits, validates input at the boundary, shapes output, handles uploads, webhooks, long jobs and observability, and ships tested helpers and an OpenAPI starter. Use when creating or reviewing server code, API endpoints, serverless functions, form handlers or integrations for a website or app.
---

# Backend and API design

**Paths.** Every path here starts from this skill's own folder (the one holding `SKILL.md`), and `../<skill-name>/` is a neighbouring skill. Run a script by its full path while staying in the user's project folder, so output lands in the project. If a neighbouring skill is not installed, say so instead of guessing another location.

A backend is a promise: given valid input, behave predictably, safely and observably. Most backend failures in AI-built sites come from skipped validation, leaky outputs, missing limits and happy-path-only code.

## Operating contract

- Probe before promising: check which tools exist (code execution, browser, ffmpeg, network) and say what you could not verify.
- Measure before judging: prefer this skill's scripts and numeric checks to eyeballing; open screenshots only for flagged problems and the final review.
- Never invent facts such as versions, prices, quotas, API shapes, legal rules or quotes. Verify them, cite the source and date, or leave a clearly marked slot.
- Pair every prohibition with its replacement and apply the replacement.
- When the `web-master` skill is available, follow its routing, precedence order and release gate. Otherwise apply this order: safety, accessibility and law; client brand; these rules; reference databases; tool defaults.

## 1. Do you need a backend?

| Requirement | Lightest option |
|---|---|
| Static content only | None |
| Contact form or newsletter | A form service or one serverless function with validation, spam protection and email delivery |
| Content edited by non-developers | Headless CMS or Git-based Markdown |
| Accounts, saved data, payments | A real backend (functions, framework server or backend-as-a-service) |
| Heavy or long-running jobs | Queue plus workers |

Prefer managed services where they remove risk (auth, payments, email), but keep your data model and business rules in code you control. Record the choice in `TECH_STACK.md` (`wm-frontend-architecture`).

## 2. Architecture options

| Option | Good for | Watch for |
|---|---|---|
| Framework route handlers / server actions (Next, Remix-style, SvelteKit) | Apps whose API serves one frontend | Coupling; keep logic in service modules |
| Serverless or edge functions | Spiky, small APIs and form handlers | Cold starts, runtime limits, connection pooling |
| Long-running service (Node, Python FastAPI, Go) in a container | Steady traffic, WebSockets, workers | Operations and cost |
| Backend-as-a-service (Postgres + auth + storage) | MVPs and small teams | Security rules are your responsibility (`wm-database-and-data-modeling`) |
| Monolith first | Almost every new product | Modularise inside it; split only when forced |

## 3. API style

| Style | Use when |
|---|---|
| REST over JSON | Default for public and cross-team APIs; cacheable, simple tooling |
| Typed RPC (tRPC, server functions) | One TypeScript frontend and one backend in the same repo |
| GraphQL | Many clients with varied data needs and a team ready to run it |
| Webhooks | Notifying other systems of events (outbound) or receiving provider events (inbound) |

Design contract-first when more than one team or client consumes the API: write `openapi.yaml` (`assets/openapi-starter.yaml` validates) and generate types and docs from it.

## 4. Conventions

| Topic | Rule |
|---|---|
| Resources | Plural nouns (`/orders`, `/orders/{id}/items`); verbs only for true actions (`POST /orders/{id}/cancel`) |
| Methods | GET read (safe, cacheable), POST create or action, PUT replace, PATCH partial update, DELETE remove; PUT and DELETE idempotent |
| Status codes | 200 OK, 201 Created (with `Location`), 202 Accepted (async), 204 No Content, 400 malformed, 401 unauthenticated, 403 forbidden, 404 not found, 409 conflict, 422 validation failed, 429 rate limited, 5xx server faults. Never return 200 with an error body |
| Errors | RFC 9457 problem details (`application/problem+json`): `type`, `title`, `status`, `detail`, `errors[]` for field messages; no stack traces, no internals (`problem()` in `assets/api-helpers.mjs`) |
| Pagination | Cursor-based (opaque, optionally signed cursor) for feeds and large sets; limit with a maximum; include `nextCursor` |
| Filtering and sorting | Whitelisted fields only; parameterised queries; stable sort with a unique tiebreaker |
| Idempotency | `Idempotency-Key` header on POSTs that charge or create; store key plus response; same key returns the same result |
| Versioning | Prefer additive changes; version in the path (`/v1`) when breaking; document deprecation |
| Caching | `Cache-Control` and `ETag`/`If-None-Match` for GETs; `no-store` for private or sensitive responses |
| Time and money | ISO 8601 UTC timestamps; money as integer minor units plus currency code; never floats |
| IDs | Opaque IDs (UUID v7/ULID); do not expose sequential database IDs for sensitive resources |
| Naming | Consistent casing (camelCase JSON), consistent envelope, no abbreviations the client must guess |

## 5. Validate at the boundary, shape the output

- Parse and validate every input (body, query, params, headers) with a schema library (Zod, Valibot, Pydantic, JSON Schema); reject unknown fields where it matters; enforce lengths, formats and ranges; limit body size and nesting.
- Validate on the server even when the client validates. Return field-level messages with 422.
- Authorise every request on the server and check ownership of every record (`wm-auth-and-identity`); never trust IDs or roles from the client (IDOR).
- Output through explicit response shapes (DTOs), never raw database rows: no password hashes, tokens, internal flags or other users' data.
- Parameterised queries or an ORM; no string-built SQL.

## 6. Cross-cutting behaviour

- **CORS:** explicit allowlist of origins; never `*` with credentials; handle preflight; use `corsHeaders()` or framework config; same-origin APIs need no CORS at all.
- **Rate limiting:** per IP and per user on login, signup, password reset, search, expensive endpoints, and AI calls; return 429 with `Retry-After`; use a shared store when running multiple instances (`createRateLimiter()` is the in-memory pattern).
- **Request IDs and logging:** generate an ID per request, return it in a header, log structured JSON (level, id, route, status, duration) without secrets or personal data.
- **Timeouts and retries:** timeout every outbound call; retry only idempotent operations with exponential backoff and jitter; circuit-break flaky dependencies.
- **Health:** `/healthz` (process up) and `/readyz` (dependencies reachable).
- **Compression and HTTP caching:** enabled at the edge or server.

## 7. Long work, uploads and webhooks

- **Long operations:** return 202 with a status URL (`/jobs/{id}`), process in a queue worker, expose progress and final result; make workers idempotent.
- **Uploads:** direct-to-storage with short-lived presigned URLs; enforce size and content-type limits; verify content (magic bytes), scan if untrusted, store outside the web root, never trust the filename.
- **Inbound webhooks:** verify the signature on the raw body with a timing-safe compare (`verifyHmacSignature`), check timestamp tolerance, dedupe by event ID, respond 2xx quickly, process asynchronously, tolerate out-of-order and duplicate delivery.
- **Outbound webhooks:** sign payloads, include event ID and timestamp, retry with backoff, allow endpoint rotation and disabling, publish a replay tool.

## 8. Testing

- Contract and integration tests on real handlers: success, validation failure, unauthenticated, forbidden (another user's resource), not found, conflict, rate limit.
- Negative tests for malicious input (oversized bodies, wrong types, SQL metacharacters, unexpected fields).
- Run the OpenAPI document through a validator; test examples against schemas.
- Load-test critical endpoints to learn limits before launch (`wm-testing-and-visual-qa`).

## 9. Performance

Avoid N+1 queries (batch or join), index query patterns (`wm-database-and-data-modeling`), paginate everything, cache read-heavy responses at the CDN or in memory with explicit invalidation, offload heavy work to queues, and stream large responses.

## 10. Agent pitfalls

- No validation; trusting the client for prices, roles or user IDs.
- Returning stack traces and database errors; returning whole database rows.
- `Access-Control-Allow-Origin: *` with cookies; permissive CORS "to make it work".
- Unbounded queries without pagination or limits.
- Parsing webhook JSON before verifying the signature over the raw bytes.
- Using floats for money; local timestamps without time zones.
- Secrets in code or client bundles; no rate limits on auth endpoints.
- 200 responses for failures; inconsistent error shapes.

## Assets and references

- `assets/api-helpers.mjs`: tested helpers (`problem`, cursors, `corsHeaders`, `createRateLimiter`, `createIdempotency`, `verifyHmacSignature`, `requestId`).
- `assets/openapi-starter.yaml`: validated OpenAPI 3.1 contract with pagination, idempotency and problem details.
- `references/api-patterns.md`: concrete request and response examples and a status-code cheat sheet.
