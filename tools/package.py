#!/usr/bin/env python3
"""Build upload-ready zips.

  python3 tools/package.py                 # dist/skills/<skill>.zip for each skill (skill folder at the zip root)
  python3 tools/package.py --all           # also dist/WebMaster-pack.zip with all 26 skill folders

Claude.ai custom-skill upload expects a zip whose top level is the skill folder (<name>/SKILL.md).
"""
import argparse, os, sys, zipfile

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SKIP = {"__pycache__", ".DS_Store"}


def add_dir(z, src, arcroot):
    for dp, dn, fn in os.walk(src):
        dn[:] = [d for d in dn if d not in SKIP]
        for f in fn:
            if f in SKIP or f.endswith(".pyc"):
                continue
            p = os.path.join(dp, f)
            z.write(p, os.path.join(arcroot, os.path.relpath(p, src)))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--all", action="store_true")
    a = ap.parse_args()
    skills = os.path.join(ROOT, "skills")
    out = os.path.join(ROOT, "dist", "skills")
    os.makedirs(out, exist_ok=True)
    names = sorted(d for d in os.listdir(skills) if os.path.isdir(os.path.join(skills, d)))
    for n in names:
        with zipfile.ZipFile(os.path.join(out, n + ".zip"), "w", zipfile.ZIP_DEFLATED) as z:
            add_dir(z, os.path.join(skills, n), n)
        print("built", os.path.join("dist", "skills", n + ".zip"))
    if a.all:
        with zipfile.ZipFile(os.path.join(ROOT, "dist", "WebMaster-pack.zip"), "w", zipfile.ZIP_DEFLATED) as z:
            for n in names:
                add_dir(z, os.path.join(skills, n), n)
        print("built dist/WebMaster-pack.zip")
    return 0


if __name__ == "__main__":
    sys.exit(main())
