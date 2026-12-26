# PostgreSQL patterns

Every `sql` block in this file is syntax-checked by the repository tests with a real PostgreSQL parser. Test behaviour against your own database before relying on it.

## Contents
1. Keyset pagination
2. Optimistic locking
3. Atomic stock decrement
4. Upsert
5. Row-level security
6. Full-text search
7. Soft delete uniqueness
8. Safe migrations (expand and contract)
9. Diagnosing slow queries
10. Operations checklist

## 1. Keyset pagination

```sql
SELECT id, name, created_at
FROM products
WHERE is_active AND (created_at, id) < ($1, $2)
ORDER BY created_at DESC, id DESC
LIMIT 21;
```

Fetch one extra row to know whether another page exists; the last returned row supplies the next cursor values. Back it with `CREATE INDEX ... (created_at DESC, id DESC)`.

## 2. Optimistic locking

```sql
UPDATE products
SET name = $1, price_minor = $2, version = version + 1
WHERE id = $3 AND version = $4
RETURNING id, version;
```

Zero rows returned means someone else changed the row: return 409 and let the client reload.

## 3. Atomic stock decrement

```sql
UPDATE products
SET stock = stock - $2
WHERE id = $1 AND stock >= $2
RETURNING stock;
```

One statement, no race. If no row returns, the item is out of stock. For reservations, insert into a `reservations` table with an expiry and reduce available stock in the same transaction.

## 4. Upsert

```sql
INSERT INTO products (sku, name, price_minor)
VALUES ($1, $2, $3)
ON CONFLICT (sku) DO UPDATE SET name = EXCLUDED.name, price_minor = EXCLUDED.price_minor
RETURNING id;
```

The conflict target needs a matching unique index or constraint.

## 5. Row-level security

```sql
ALTER TABLE invoices ENABLE ROW LEVEL SECURITY;
ALTER TABLE invoices FORCE ROW LEVEL SECURITY;
CREATE POLICY invoices_owner ON invoices
  FOR ALL
  USING (owner_id = current_setting('app.user_id', true)::uuid)
  WITH CHECK (owner_id = current_setting('app.user_id', true)::uuid);
```

Rules: enable RLS on every table in an exposed schema; policies are default-deny; test as a non-owner role; table owners and superusers bypass RLS unless forced; privileged keys (service role) must never reach a browser; avoid `SECURITY DEFINER` functions without careful `search_path` and checks; write a test that proves user A cannot read user B's rows. Managed platforms (such as Supabase) make RLS central to their security model: confirm it is enabled and tested for every table before launch.

## 6. Full-text search

```sql
ALTER TABLE products
  ADD COLUMN search tsvector GENERATED ALWAYS AS (to_tsvector('simple', coalesce(name, '') || ' ' || coalesce(description, ''))) STORED;
CREATE INDEX products_search_idx ON products USING gin (search);
SELECT id, name FROM products WHERE search @@ websearch_to_tsquery('simple', $1) LIMIT 20;
```

Choose a text-search configuration that matches your language; consider trigram indexes for typo tolerance or a dedicated search service at scale.

## 7. Soft delete uniqueness

```sql
CREATE UNIQUE INDEX users_email_active_uq ON users (lower(email)) WHERE deleted_at IS NULL;
```

Soft delete complicates every query and privacy deletion: prefer hard delete plus an audit table, or anonymise records when law requires erasure.

## 8. Safe migrations (expand and contract)

```sql
ALTER TABLE orders ADD COLUMN shipping_minor bigint;
ALTER TABLE orders ADD CONSTRAINT orders_shipping_chk CHECK (shipping_minor IS NULL OR shipping_minor >= 0) NOT VALID;
ALTER TABLE orders VALIDATE CONSTRAINT orders_shipping_chk;
CREATE INDEX CONCURRENTLY orders_status_idx ON orders (status);
```

Sequence: expand (add nullable column, new table), deploy code that writes both, backfill in batches, switch reads, then contract (drop old column) in a later release. Never edit an applied migration; make migrations forward-only and reviewed; test on a copy of production-like data; use `CONCURRENTLY` for large indexes outside transactions.

## 9. Diagnosing slow queries

```sql
EXPLAIN (ANALYZE, BUFFERS) SELECT * FROM orders WHERE user_id = $1 ORDER BY created_at DESC LIMIT 20;
```

Look for sequential scans on large tables, row estimate mismatches, sorts spilling to disk, and repeated nested loops (N+1 from the application). Add the index that matches filter plus sort order, then re-measure.

## 10. Operations checklist

- Automated backups with point-in-time recovery; a tested restore.
- Connection pooling for serverless (pooler in transaction mode; prepared statement caveats).
- Separate roles: migration role, application role with least privilege, read-only analytics role.
- Monitoring of slow queries, connections, disk, replication lag.
- Secrets rotated; database not publicly reachable unless required, with TLS enforced.
- Retention and deletion policies for personal data (`wm-legal-and-launch`).
