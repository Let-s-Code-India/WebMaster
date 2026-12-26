# API patterns

## Contents
1. Error response
2. Pagination
3. Idempotent create
4. Async operation
5. Webhook delivery
6. Authorisation checks
7. Status-code cheat sheet
8. Security review questions

## 1. Error response (RFC 9457)

```
HTTP/1.1 422 Unprocessable Content
Content-Type: application/problem+json
Cache-Control: no-store

{
  "type": "https://example.test/problems/validation",
  "title": "Validation failed",
  "status": 422,
  "detail": "2 fields are invalid.",
  "instance": "/v1/orders",
  "errors": [
    { "field": "email", "message": "Enter a valid email address." },
    { "field": "quantity", "message": "Must be between 1 and 10." }
  ]
}
```

The same shape for every error. Messages are for humans; codes and `type` URIs are for programs. Never include internals.

## 2. Pagination

```
GET /v1/items?limit=20&cursor=eyJpZCI6NDJ9.k3j...

200 OK
{ "items": [ ... 20 items ... ], "nextCursor": "eyJpZCI6NjJ9.p9x..." }
```

Cursor encodes the last seen sort key; the query is `WHERE (created_at, id) < ($1, $2) ORDER BY created_at DESC, id DESC LIMIT 21` (fetch one extra to know whether there is a next page). Offset pagination is acceptable only for small, stable, admin-style lists.

## 3. Idempotent create

```
POST /v1/orders
Idempotency-Key: 7f3c2d3e-5f1a-4c52-9f5e-0b8a6d7c1e11
```

Server: look up the key; if found return the stored status and body; if not found execute inside a transaction that also stores the key and response (unique constraint on key plus user). Expire keys after about 24 hours. Reject a reused key with a different payload (422 or 409).

## 4. Async operation

```
POST /v1/reports      -> 202 Accepted, Location: /v1/jobs/9a1
GET  /v1/jobs/9a1     -> 200 { "status": "running", "progress": 0.4 }
GET  /v1/jobs/9a1     -> 200 { "status": "succeeded", "result": "/v1/reports/55" }
```

## 5. Webhook delivery (outbound)

```
POST https://customer.example/webhooks
X-Event-Id: evt_01HV...
X-Timestamp: 1765800000
X-Signature: <hex HMAC-SHA256 of "<timestamp>.<raw body>" with the endpoint secret>
{ "type": "order.paid", "data": { ... } }
```

Receiver verifies timestamp window (for example 5 minutes) and signature over the exact raw bytes, dedupes on event ID, returns 2xx quickly. Sender retries on non-2xx with exponential backoff and a maximum attempts policy.

## 6. Authorisation checks (every handler)

```
1. Authenticate: who is calling? (session or token)
2. Authorise the action: may this role do this operation?
3. Authorise the object: does this record belong to / is it visible to this caller?
4. Validate input.
5. Perform the operation inside a transaction when several writes must succeed together.
6. Return only the permitted fields.
```

Query by both `id` and owner (`WHERE id = $1 AND owner_id = $2`) so a guessed ID returns 404, not someone else's data.

## 7. Status-code cheat sheet

| Situation | Code |
|---|---|
| Success with body | 200 |
| Created | 201 + `Location` |
| Accepted for later processing | 202 |
| Success, nothing to return | 204 |
| Malformed JSON or missing required header | 400 |
| Not logged in or bad credentials | 401 |
| Logged in but not allowed | 403 |
| Missing resource (or hide existence) | 404 |
| Duplicate or state conflict | 409 |
| Body too large | 413 |
| Wrong content type | 415 |
| Valid JSON, invalid values | 422 |
| Too many requests | 429 + `Retry-After` |
| Bug or unexpected failure | 500 |
| Dependency down or overloaded | 503 + `Retry-After` |

## 8. Security review questions

1. Can I read or change another user's record by changing an ID?
2. What happens with a 10 MB body, a deeply nested JSON, or an array of 100,000 items?
3. Which fields in the response should not leave the server?
4. Which endpoints can be abused for cost (email, SMS, AI) and are rate limited?
5. Are all external calls time-limited, and failures handled?
6. Is every secret outside the repository and client bundle?
7. Is CORS an explicit allowlist, and are cookies protected (`wm-auth-and-identity`)?
