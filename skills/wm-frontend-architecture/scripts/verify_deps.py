#!/usr/bin/env python3
"""Verify that dependencies are real, current, maintained and safe to adopt (npm registry; standard library only).

  python3 verify_deps.py package.json                # all dependencies and devDependencies
  python3 verify_deps.py --packages gsap,lenis,three # explicit list
  python3 verify_deps.py package.json --json

Flags per package:
  NOT_FOUND    no such package: a typo or an AI-invented name. Never install it.
  DEPRECATED   the latest version is deprecated
  NEW_RELEASE  latest version published within --min-age-days (default 14); wait or pin an older reviewed version
  YOUNG        package created within 90 days: typosquat and abandonment risk, review the source and maintainers
  STALE        no release for over 24 months
  LICENSE      missing or copyleft/non-commercial-style licence (GPL, AGPL, SSPL, BUSL, CC-BY-NC) needing review
  SCRIPTS      the latest version runs install-time scripts (preinstall/install/postinstall)
  LOW_USE      under 1,000 downloads last week (when the downloads API is reachable)
Exit code 1 if any NOT_FOUND or DEPRECATED. Needs network access to registry.npmjs.org.
"""
import argparse, datetime as dt, json, os, sys, urllib.error, urllib.parse, urllib.request

REG = "https://registry.npmjs.org/"
DL = "https://api.npmjs.org/downloads/point/last-week/"
RISKY = ("GPL", "AGPL", "SSPL", "BUSL", "CC-BY-NC", "UNLICENSED", "SEE LICENSE")


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "web-master-verify-deps", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=15) as r:
        return json.loads(r.read().decode())


def parse(ts):
    return dt.datetime.fromisoformat(ts.replace("Z", "+00:00")).replace(tzinfo=None)


def check(name, min_age):
    flags, info = [], {"name": name}
    try:
        d = get(REG + urllib.parse.quote(name, safe="@"))
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return {"name": name, "flags": ["NOT_FOUND"], "latest": None}
        return {"name": name, "flags": [f"ERROR_{e.code}"], "latest": None}
    except Exception as e:
        return {"name": name, "flags": [f"ERROR_{type(e).__name__}"], "latest": None}
    latest = d.get("dist-tags", {}).get("latest")
    v = d.get("versions", {}).get(latest, {}) if latest else {}
    t = d.get("time", {})
    now = dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)
    pub = parse(t[latest]) if latest in t else None
    created = parse(t["created"]) if "created" in t else None
    info.update({"latest": latest, "published": pub.date().isoformat() if pub else None, "created": created.date().isoformat() if created else None})
    if v.get("deprecated"):
        flags.append("DEPRECATED")
    if pub and (now - pub).days < min_age:
        flags.append("NEW_RELEASE")
    if created and (now - created).days < 90:
        flags.append("YOUNG")
    if pub and (now - pub).days > 730:
        flags.append("STALE")
    lic = v.get("license") or d.get("license")
    lic_s = lic if isinstance(lic, str) else (lic or {}).get("type") if isinstance(lic, dict) else None
    info["license"] = lic_s
    if not lic_s or any(r in lic_s.upper() for r in RISKY):
        flags.append("LICENSE")
    sc = v.get("scripts", {}) or {}
    if any(k in sc for k in ("preinstall", "install", "postinstall")):
        flags.append("SCRIPTS")
    try:
        n = get(DL + urllib.parse.quote(name, safe="@")).get("downloads")
        info["weekly_downloads"] = n
        if n is not None and n < 1000:
            flags.append("LOW_USE")
    except Exception:
        info["weekly_downloads"] = None
    info["flags"] = flags
    return info


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("package_json", nargs="?")
    ap.add_argument("--packages")
    ap.add_argument("--min-age-days", type=int, default=14)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    if a.packages:
        names = [x.strip() for x in a.packages.split(",") if x.strip()]
    elif a.package_json:
        pj = json.load(open(a.package_json))
        names = sorted({*pj.get("dependencies", {}), *pj.get("devDependencies", {}), *pj.get("optionalDependencies", {})})
    else:
        ap.error("give package.json or --packages")
    res = [check(n, a.min_age_days) for n in names]
    if a.json:
        print(json.dumps(res, indent=2))
    else:
        for r in res:
            f = ",".join(r["flags"]) or "ok"
            extra = f"{r.get('latest')} published {r.get('published')} license {r.get('license')} dl/wk {r.get('weekly_downloads')}" if r.get("latest") else ""
            print(f"{r['name']:<34} {f:<28} {extra}")
        bad = [r["name"] for r in res if "NOT_FOUND" in r["flags"]]
        if bad:
            print("\nDo not install:", ", ".join(bad), "(not on the registry: typo or invented name)")
    return 1 if any(("NOT_FOUND" in r["flags"] or "DEPRECATED" in r["flags"]) for r in res) else 0


if __name__ == "__main__":
    sys.exit(main())
