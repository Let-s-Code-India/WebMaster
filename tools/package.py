#!/usr/bin/env python3
"""Build upload-ready zips.

  python3 tools/package.py                 # dist/skills/<skill>.zip for each skill (skill folder at the zip root)
  python3 tools/package.py --all           # also dist/WebMaster-pack.zip with all 26 skill folders
  python3 tools/package.py --plugin        # only dist/<plugin>-plugin.zip, for "Upload plugin" in Claude

Claude.ai custom-skill upload expects a zip whose top level is the skill folder (<name>/SKILL.md).
"""
import argparse, json, os, sys, zipfile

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
    ap.add_argument("--plugin", action="store_true")
    a = ap.parse_args()
    if a.plugin:
        name = json.load(open(os.path.join(ROOT, ".claude-plugin", "plugin.json"), encoding="utf-8"))["name"]
        target = os.path.join(ROOT, "dist", name + "-plugin.zip")
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as z:
            for f in sorted(os.listdir(os.path.join(ROOT, ".claude-plugin"))):
                if f != "marketplace.json":  # without it the zip is one plugin, not a marketplace
                    z.write(os.path.join(ROOT, ".claude-plugin", f), ".claude-plugin/" + f)
            for d in ("skills", os.path.join("docs", "images")):
                add_dir(z, os.path.join(ROOT, d), d)
            for f in ("README.md", "LICENSE"):
                z.write(os.path.join(ROOT, f), f)
        print("built", os.path.relpath(target, ROOT))
        return 0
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
