#!/usr/bin/env python3
"""Turn VERIFIED pricing into a monthly cost estimate with low/expected/high scenarios.

  python3 cost_estimate.py estimate.json [--max-age-days 30] [--strict] [--markdown out.md]

The script does arithmetic only. It never knows prices: every line item must carry unit_price, source_url and
verified_on (date you read the official page). Stale or unsourced items are flagged; --strict makes them fail.
See data/estimate-example.json for the input shape (the example numbers are deliberately unverified).
"""
import argparse, datetime as dt, json, sys

TODAY = dt.date.today()


def parse_date(s):
    try:
        return dt.date.fromisoformat(s)
    except Exception:
        return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--max-age-days", type=int, default=30)
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--markdown")
    a = ap.parse_args()
    d = json.load(open(a.file))
    cur = d.get("currency", "USD")
    scen = d.get("scenarios", {"low": 0.5, "expected": 1.0, "high": 3.0})
    fx = d.get("fx")
    rows, totals, flags = [], {k: 0.0 for k in scen}, []
    for it in d["items"]:
        qty = float(it.get("quantity", 0))
        free = float(it.get("free_allowance", 0))
        price = float(it.get("unit_price", 0))
        per = it.get("billing", "monthly")
        div = 12.0 if per == "annual" else 1.0
        usage_based = it.get("usage_based", per == "monthly" and qty > 0 and free >= 0 and it.get("unit") not in (None, "month", "seat-month"))
        costs = {}
        for k, mult in scen.items():
            q = qty * (mult if usage_based else 1.0)
            costs[k] = max(0.0, q - free) * price / div
            totals[k] += costs[k]
        ver = parse_date(it.get("verified_on", "") or "")
        status = "ok"
        if not it.get("source_url"):
            status = "UNSOURCED"
        elif not ver:
            status = "UNVERIFIED"
        elif (TODAY - ver).days > a.max_age_days:
            status = f"STALE({(TODAY - ver).days}d)"
        if status != "ok":
            flags.append(f"{it.get('service')} / {it.get('dimension')}: {status}")
        cliff = ""
        if free and qty * scen.get("high", 1) > free:
            cliff = f"free tier exceeded in high case; overage: {it.get('overage_behavior', 'unknown - check')}"
        rows.append((it.get("service", "?"), it.get("dimension", ""), f"{qty:g} {it.get('unit', '')}", f"{free:g}", f"{price:g}", costs, status, cliff))
    out = []
    out.append(f"# Cost estimate: {d.get('project', 'project')} ({cur}/month, computed {TODAY})\n")
    head = "| Service | Dimension | Qty | Free | Unit price | " + " | ".join(scen) + " | Source status |"
    out += [head, "|" + "---|" * (6 + len(scen))]
    for s, dim, q, free, price, costs, status, cliff in rows:
        out.append(f"| {s} | {dim} | {q} | {free} | {price} | " + " | ".join(f"{costs[k]:.2f}" for k in scen) + f" | {status} |")
    out.append("| **Total** | | | | | " + " | ".join(f"**{totals[k]:.2f}**" for k in scen) + " | |")
    if fx and cur == "USD" and fx.get("USD_INR"):
        r = float(fx["USD_INR"])
        out.append(f"\nINR at {r} (FX verified {fx.get('verified_on', '?')}, source {fx.get('source', '?')}): " +
                   ", ".join(f"{k} Rs {totals[k] * r:,.0f}" for k in scen) + ". Check GST/tax treatment separately.")
    cl = [r[7] for r in rows if r[7]]
    if cl:
        out.append("\n## Free-tier cliffs\n" + "\n".join(f"- {r[0]}: {r[7]}" for r in rows if r[7]))
    if flags:
        out.append("\n## Data-quality flags (resolve before presenting numbers as facts)\n" + "\n".join(f"- {f}" for f in flags))
    text = "\n".join(out)
    print(text)
    if a.markdown:
        open(a.markdown, "w").write(text + "\n")
    return 1 if (a.strict and flags) else 0


if __name__ == "__main__":
    sys.exit(main())
