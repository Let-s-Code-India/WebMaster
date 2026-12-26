# Live research protocol

## Contents
1. Source hierarchy
2. Procedure per service
3. What to record
4. Handling gaps and conflicts
5. Quick verification queries
6. Reporting rules

## 1. Source hierarchy

1. The provider's official pricing page, documentation limits page and terms of service.
2. The provider's status or changelog or blog announcement for recent changes.
3. The account console or calculator (when the user can share it).
4. Reputable third-party comparisons, only to find the official page, never as the number.
5. Forums and social posts: hints only; never cite as price evidence.

## 2. Procedure per service

1. Search the exact product name plus "pricing" and "limits" (the catalogue's `verify_query` is a starting point); open the official domain.
2. Select the right plan, region and currency; note whether prices exclude tax.
3. Read free-tier terms: allowances, overage behaviour, inactivity pausing, commercial-use rules.
4. Open the calculator or write the arithmetic for your usage numbers.
5. Read the fine print for minimums, per-seat charges, support plans and add-ons you need (backups, extra environments).
6. Record the facts below with the URL and today's date.

## 3. What to record (one JSON item per priced dimension for `cost_estimate.py`)

```
service, dimension, unit, unit_price, free_allowance, quantity (your usage), billing (monthly or annual),
overage_behavior (stops, throttles, bills), source_url, verified_on (YYYY-MM-DD), usage_based (true/false), notes
```

Also note region availability, plan name, and anything that would change the price (volume tiers, commitments).

## 4. Handling gaps and conflicts

- If a price is "contact sales", record it as unknown, do not guess, and show the range of alternatives.
- If two official pages disagree, prefer the plan page and docs updated most recently, and flag the conflict.
- If you cannot access the page, say so and mark the item UNVERIFIED rather than estimating.
- If the information is older than 30 days, re-verify before presenting.

## 5. Quick verification queries (examples; adjust to the service)

- "<service> pricing"
- "<service> free tier limits"
- "<service> usage limits per day"
- "<service> terms commercial use"
- "<service> pricing India INR GST"
- "<provider> region Mumbai <service> available"

## 6. Reporting rules

- Every number carries a source and date.
- Separate verified facts from assumptions about usage.
- Round money for readability but keep the computed values in the estimate file.
- Name the services you did not verify.
- Offer to refresh the report later; prices change.
