#!/usr/bin/env python3
"""List and fill [[PLACEHOLDER]] slots in legal and policy templates (standard library only).

  python3 legal_fill.py --list assets/*.template.md                       # every placeholder and where it appears
  python3 legal_fill.py --fill assets/privacy-policy.template.md --values values.json --out privacy-policy.md [--strict]

values.json is a flat object: {"LEGAL_ENTITY_NAME": "Harbour Ledger Pvt Ltd", "CONTACT_EMAIL": "hello@example.test", ...}.
Unresolved placeholders are reported (and left visible in the output) so nothing ships half-filled by accident;
--strict exits 1 if any remain. Values must come from the owner: never invent entity names, addresses or legal terms.
"""
import argparse, json, re, sys

PH = re.compile(r"\[\[([A-Z0-9_ :\-]{3,})\]\]")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--list", nargs="+", metavar="FILE")
    ap.add_argument("--fill", metavar="TEMPLATE")
    ap.add_argument("--values")
    ap.add_argument("--out")
    ap.add_argument("--strict", action="store_true")
    a = ap.parse_args()
    if a.list:
        total = {}
        for f in a.list:
            txt = open(f, encoding="utf-8").read()
            for k in PH.findall(txt):
                total.setdefault(k, set()).add(f.split("/")[-1])
        for k in sorted(total):
            print(f"{k:<38} {', '.join(sorted(total[k]))}")
        print(f"\n{len(total)} distinct placeholder(s)")
        return 0
    if a.fill:
        vals = json.load(open(a.values)) if a.values else {}
        txt = open(a.fill, encoding="utf-8").read()
        used = set()

        def sub(m):
            k = m.group(1)
            if k in vals and str(vals[k]).strip():
                used.add(k)
                return str(vals[k])
            return m.group(0)

        out = PH.sub(sub, txt)
        out = out.replace("> TEMPLATE.", "> DRAFT (generated from a template).") if not PH.search(out) else out
        left = sorted(set(PH.findall(out)))
        if a.out:
            open(a.out, "w", encoding="utf-8").write(out)
        print(f"filled {len(used)} placeholder(s); {len(left)} remaining" + (f": {', '.join(left)}" if left else ""))
        if left:
            print("Do not publish until every placeholder is resolved and a lawyer has reviewed the text.")
        return 1 if (a.strict and left) else 0
    ap.error("use --list or --fill")


if __name__ == "__main__":
    sys.exit(main())
