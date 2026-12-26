---
name: wm-database-and-data-modeling
description: Designs databases and data models for web projects. Chooses between Postgres, SQLite or edge SQL, document stores and Redis, models entities and constraints, handles keys, UTC time and money as integer minor units, indexes from query patterns, safe migrations, row-level security, concurrency (optimistic locking, atomic stock decrement), search, backups, privacy and retention, with a validated Postgres schema starter and tested SQL patterns. Use when designing a schema, choosing a database or managed service, writing migrations or queries, securing data access, or reviewing data handling in an app.
---

# Database and data modelling

**Paths.** Every path here starts from this skill's own folder (the one holding `SKILL.md`), and `../<skill-name>/` is a neighbouring skill. Run a script by its full path while staying in the user's project folder, so output lands in the project. If a neighbouring skill is not installed, say so instead of guessing another location.

Data outlives code. A schema with the right constraints prevents whole classes of bugs, and a missing access rule leaks the whole product.

## Operating contract

- Probe before promising: check which tools exist (code execution, browser, ffmpeg, network) and say what you could not verify.
- Measure before judging: prefer this skill's scripts and numeric checks to eyeballing; open screenshots only for flagged problems and the final review.
- Never invent facts such as versions, prices, quotas, API shapes, legal rules or quotes. Verify them, cite the source and date, or leave a clearly marked slot.
- Pair every prohibition with its replacement and apply the replacement.
- When the `web-master` skill is available, follow its routing, precedence order and release gate. Otherwise apply this order: safety, accessibility and law; client brand; these rules; reference databases; tool defaults.

## 1. Choose the store

| Need | Choice | Notes |
|---|---|---|
| General relational data (users, orders, content) | PostgreSQL | Default for most apps: constraints, transactions, JSON, search, extensions |
| Small, read-heavy or single-node apps; edge deployment | SQLite-family (libSQL/Turso, D1) | Simple and fast; mind write concurrency and SQL differences |
| Flexible nested documents with few relations | Document store (MongoDB, Firestore) | You still need schema discipline; per-operation pricing can surprise |
| Cache, rate limits, queues, sessions | Redis-compatible store | Not the system of record |
| Files and media | Object storage | Store URLs and metadata in the database |
| Search at scale | Search service (Meilisearch, Typesense, Algolia) or Postgres FTS first | Keep the database as source of truth |
| Analytics events | Analytics service or columnar store | Do not overload the app database |

Choose managed offerings when they cut operations (`wm-hosting-infra-and-cost` for cost, free-tier behaviour and live pricing verification). Record the decision in `TECH_STACK.md`.

## 2. Model carefully

1. **Entities and relations:** list nouns and their cardinalities (one-to-many, many-to-many via a join table). Draw it in `DATA_MODEL.md`.
2. **Keys:** surrogate primary keys, UUID or ULID/UUIDv7 (time-ordered) for public-facing records; do not expose sequential integers where guessing matters. Natural unique keys get unique constraints.
3. **Constraints belong in the database:** `NOT NULL`, `UNIQUE`, `CHECK` (ranges, enums as checked text or lookup tables), foreign keys with deliberate `ON DELETE` (RESTRICT for financial records, CASCADE for owned children).
4. **Time:** store `timestamptz` in UTC; convert at the edge; keep `created_at` and `updated_at` honest (triggers).
5. **Money:** integer minor units (paise, cents) plus a currency code; never floating point; snapshot prices on order lines.
6. **Text:** length checks; case-insensitive uniqueness via `lower(email)` indexes; normalise Unicode; store phone numbers in E.164.
7. **JSON columns:** for genuinely flexible attributes only; validate shape at write time; index paths you query.
8. **Soft delete versus hard delete:** soft delete complicates queries, uniqueness and privacy erasure; prefer hard delete with an audit log, or anonymisation.
9. **Multi-tenancy:** `tenant_id` on every tenant-owned table, composite uniqueness, and row-level security or enforced query scoping.
10. **Auditing:** append-only audit tables for sensitive actions (who, what, when, from where) without storing secrets.
11. **Sensitive data:** classify personal and payment data; never store card numbers or CVV (`wm-payments-and-commerce`); hash passwords with a slow algorithm (`wm-auth-and-identity`); consider column encryption for the most sensitive fields; keep retention policies.

`assets/schema-starter.sql` is a validated PostgreSQL starter (users, products, orders, order items) showing these conventions plus triggers and row-level security. Parse-check your own DDL before applying it.

## 3. Index from queries, not from hope

List the real queries first (filters, sorts, joins). Index columns used in `WHERE`, `JOIN` and `ORDER BY`, with multi-column indexes ordered by equality filters then sort. Use partial indexes for hot subsets, covering indexes sparingly, and drop unused ones. Every index slows writes and costs storage. Verify with `EXPLAIN (ANALYZE, BUFFERS)` on realistic data volumes; watch for sequential scans, wrong row estimates and N+1 patterns from the application (`references/postgres-patterns.md`).

## 4. Migrations

- Use a migration tool (Drizzle, Prisma, Atlas, Alembic, Flyway) and commit migrations; never edit an applied migration.
- Expand and contract for zero downtime: add, dual-write, backfill in batches, switch reads, then remove.
- Use `NOT VALID` plus `VALIDATE` for constraints on big tables; `CREATE INDEX CONCURRENTLY`.
- Test migrations on production-like data and keep a rollback or forward-fix plan; take a backup first.
- Seed data separately from migrations; keep seeds idempotent.

## 5. Access control and row-level security

- Application code must authorise every query; defence in depth means the database enforces it too where possible.
- On Postgres-based platforms, enable row-level security on every exposed table, write default-deny policies, and test them as an ordinary user. A new table without RLS on a public API surface is an open door. Privileged keys (service role) stay on the server.
- Use least-privilege database roles: one for migrations, one for the app, a read-only one for analytics. No superuser in application connection strings.
- Never build SQL from strings; use parameters.

## 6. Concurrency and consistency

| Problem | Pattern |
|---|---|
| Two admins edit the same record | Optimistic locking with a `version` column (409 on conflict) |
| Overselling stock | Single-statement conditional decrement (`stock >= qty`), or reservations with expiry |
| Duplicate submissions | Unique constraint plus idempotency key |
| Multi-step writes | Transactions; keep them short; avoid network calls inside |
| Double processing of jobs | `SELECT ... FOR UPDATE SKIP LOCKED` queues or a proper queue service |
| Read-your-writes with replicas | Read from the primary after writes, or sticky routing |

## 7. Performance and scale basics

Paginate with keyset pagination; select only needed columns; batch inserts; use connection pooling for serverless; cache read-heavy results with explicit invalidation; archive old data; measure before adding replicas, caches or sharding.

## 8. Backups, recovery and operations

Automated backups with point-in-time recovery where available, tested restores, retention matched to policy, encrypted storage, monitored disk and connections, alerts on failed backups. A backup that has never been restored is a guess.

## 9. Privacy and retention

Collect only needed personal data; document purpose and retention in the privacy policy (`wm-legal-and-launch`); support export and deletion requests; keep personal data out of logs; separate identifiers from behavioural data where practical; apply current Indian, EU or other regional requirements after verifying them with a professional.

## 10. Agent pitfalls

- A schema with no constraints, only nullable text columns.
- Storing money as floats, times as local strings.
- Exposing database rows directly through APIs; missing ownership checks.
- Forgetting row-level security or leaking a service key to the browser.
- Indexing everything, or nothing.
- Editing applied migrations; running destructive migrations without backups.
- Doing read-modify-write in application code instead of atomic statements.
- Storing passwords, card data or secrets in plain text.

## Assets and references

- `assets/schema-starter.sql`: validated PostgreSQL schema (constraints, triggers, RLS).
- `references/postgres-patterns.md`: tested SQL patterns (keyset pagination, optimistic locking, atomic decrement, upsert, RLS, full-text search, migrations, EXPLAIN) and an operations checklist.
