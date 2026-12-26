#!/usr/bin/env python3
"""Turn machine-readable security findings into a verified report, enforcing finder/verifier separation (standard library only).

  python3 findings_report.py findings.json --out SECURITY_REPORT.md

Input: {"scope": "...", "coverage": [{"area": "...", "status": "reviewed|partial|not-reviewed", "notes": "..."}],
        "findings": [{"id","title","severity","category","location","evidence","impact","fix",
                      "status": "candidate|confirmed|disproved|needs-info",
                      "verification": {"verifier","result","notes"}}]}
Rules enforced: only independently verified findings count as confirmed; a high or critical finding without a
verification record is reported as UNVERIFIED; confirmed findings need a fix; unreviewed areas are listed. Exit 1 if any confirmed
critical/high finding exists or the input is malformed.
"""
import argparse, json, sys

SEV = ["critical", "high", "medium", "low", "info"]
REQ = ["id", "title", "severity", "category", "location", "evidence", "status"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("findings")
    ap.add_argument("--out", default="SECURITY_REPORT.md")
    a = ap.parse_args()
    d = json.load(open(a.findings))
    errors, conf, unver, disproved, other = [], [], [], [], []
    for f in d.get("findings", []):
        miss = [k for k in REQ if not f.get(k)]
        if miss:
            errors.append(f"{f.get('id', '?')}: missing {miss}")
            continue
        if f["severity"] not in SEV:
            errors.append(f"{f['id']}: bad severity {f['severity']}")
            continue
        v = f.get("verification") or {}
        independent = bool(v.get("verifier")) and v.get("verifier") != f.get("found_by", "")
        if f["status"] == "confirmed":
            if not independent or v.get("result") != "confirmed":
                unver.append(f)
            elif not f.get("fix"):
                errors.append(f"{f['id']}: confirmed finding has no fix")
            else:
                conf.append(f)
        elif f["status"] == "disproved":
            disproved.append(f)
        else:
            other.append(f)
    conf.sort(key=lambda f: SEV.index(f["severity"]))
    L = ["# Security report", "", f"Scope: {d.get('scope', 'not stated')}", "",
         f"Confirmed (independently verified): **{len(conf)}**  |  Unverified claims: **{len(unver)}**  |  Disproved: **{len(disproved)}**  |  Open candidates: **{len(other)}**", ""]
    L += ["## Confirmed findings", ""]
    for f in conf:
        L += [f"### [{f['severity'].upper()}] {f['id']}: {f['title']}", f"- Category: {f['category']}", f"- Location: {f['location']}", f"- Evidence: {f['evidence']}",
              f"- Impact: {f.get('impact', 'not stated')}", f"- Fix: {f['fix']}", f"- Verified by: {f['verification']['verifier']} ({f['verification'].get('notes', '')})", ""]
    if not conf:
        L += ["None confirmed.", ""]
    if unver:
        L += ["## Unverified claims (do not treat as facts)", ""] + [f"- [{f['severity']}] {f['id']}: {f['title']} (needs an independent verification record)" for f in unver] + [""]
    if disproved:
        L += ["## Disproved candidates", ""] + [f"- {f['id']}: {f['title']}: {(f.get('verification') or {}).get('notes', '')}" for f in disproved] + [""]
    if other:
        L += ["## Open candidates", ""] + [f"- {f['id']}: {f['title']} ({f['status']})" for f in other] + [""]
    L += ["## Coverage ledger", "", "| Area | Status | Notes |", "|---|---|---|"]
    cov = d.get("coverage", [])
    L += [f"| {c.get('area')} | {c.get('status')} | {c.get('notes', '')} |" for c in cov] or ["| (no coverage recorded) | not-reviewed | |"]
    gaps = [c["area"] for c in cov if c.get("status") != "reviewed"]
    if gaps or not cov:
        L += ["", "**Not fully reviewed:** " + (", ".join(gaps) if gaps else "coverage not recorded")]
    open(a.out, "w").write("\n".join(L) + "\n")
    for e in errors:
        print("ERROR", e)
    print(f"{a.out}: {len(conf)} confirmed, {len(unver)} unverified, {len(disproved)} disproved, {len(other)} open")
    blocking = [f for f in conf if f["severity"] in ("critical", "high")]
    return 1 if (blocking or errors) else 0


if __name__ == "__main__":
    sys.exit(main())
