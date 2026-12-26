#!/usr/bin/env python3
"""Check that every file address written inside the skills points at a real file.

  python3 tools/check_paths.py        # exit 1 if any address is broken or ambiguous

Rules: an address starting with ../, scripts/, references/, assets/ or data/ is read from the skill's own folder
and must exist; another skill is always written ../wm-name/...; a script of another skill is never named without
its address; every wm- name must be a real skill; the plugin and marketplace manifests must agree.
"""
import collections, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILLS = ROOT / "skills"
NAMES = {p.name for p in SKILLS.iterdir() if p.is_dir()}
TEXT = {".md", ".py", ".mjs", ".js", ".yml", ".json", ".template"}
ADDRESS = re.compile(r"(?<![\w/.\-<])((?:\.\./)+[A-Za-z0-9_.*\-]+(?:/[A-Za-z0-9_.*\-]+)+|(?:scripts|references|assets|data)/[A-Za-z0-9_.*\-/]+)")
SHORT = re.compile(r"(?<![\w/.\-])(" + "|".join(sorted(NAMES)) + r")/(?:scripts|references|assets|data)/")
BARE = re.compile(r"`(?:python3 |node )?([A-Za-z0-9_\-]+\.(?:py|mjs))(?=[` ])")


def main():
    owner = collections.defaultdict(set)
    for p in SKILLS.rglob("*"):
        if p.suffix in (".py", ".mjs"):
            owner[p.name].add(p.relative_to(SKILLS).parts[0])
    errors, checked = [], 0
    for f in sorted(SKILLS.rglob("*")):
        if not f.is_file() or f.suffix not in TEXT:
            continue
        skill = f.relative_to(SKILLS).parts[0]
        for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            where = f"{f.relative_to(ROOT).as_posix()}:{n}"
            if f.suffix in (".md", ".template"):
                for m in ADDRESS.finditer(line):
                    address = m.group(1).rstrip("./")
                    if "." not in address.split("/")[-1]:
                        continue  # a folder mention, not a file
                    checked += 1
                    base = SKILLS / skill
                    found = any(base.glob(address)) if "*" in address else (base / address).resolve().is_file()
                    if not found:
                        errors.append(f"{where}: no file at '{address}'")
                for m in SHORT.finditer(line):
                    errors.append(f"{where}: '{m.group(0)}' needs ../ in front")
                for m in BARE.finditer(line):
                    owners = owner.get(m.group(1), set())
                    if owners and skill not in owners:
                        errors.append(f"{where}: '{m.group(1)}' belongs to {sorted(owners)[0]}; write its address")
            for m in re.finditer(r"(?<![\w\-])wm-[a-z0-9]+(?:-[a-z0-9]+)*", line):
                if m.group(0) not in NAMES:
                    errors.append(f"{where}: unknown skill '{m.group(0)}'")
    try:
        plugin = json.loads((ROOT / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
        market = ROOT / ".claude-plugin/marketplace.json"
        if not plugin.get("version"):
            errors.append("plugin.json: version missing")
        if market.exists():
            entry = json.loads(market.read_text(encoding="utf-8"))["plugins"][0]
            if entry["name"] != plugin["name"]:
                errors.append("marketplace.json and plugin.json name the plugin differently")
    except (OSError, ValueError, KeyError, IndexError) as e:
        errors.append(f".claude-plugin: {e}")
    for e in errors:
        print("BROKEN ", e)
    print(f"Checked {checked} file addresses in {len(NAMES)} skills: {len(errors)} problem(s).")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
