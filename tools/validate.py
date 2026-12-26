#!/usr/bin/env python3
"""Validate every skill in ./skills against the Agent Skills format and this repository's own rules.

  python3 tools/validate.py            # human report, exit 1 on any error

Rules: frontmatter has name+description (only known keys); name equals the folder name (lowercase letters, digits,
hyphens, max 64, no reserved words); description is 1-1024 characters without angle-bracket tags; SKILL.md body is
under 500 lines; every relative file reference resolves; long reference files have a contents list; scripts compile
and respond to --help; JSON files parse; the repository is English-only (no Devanagari script) and contains no
inspiration/credits file.
"""
import json, os, re, subprocess, sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SKILLS = os.path.join(ROOT, "skills")
ALLOWED_KEYS = {"name", "description", "license", "compatibility", "metadata", "allowed-tools"}
NAME_RX = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
EXPECTED = 26
errors, warns = [], []


def err(m): errors.append(m)
def warn(m): warns.append(m)


def parse_frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", text, re.S)
    if not m:
        return None, text
    fm, cur = {}, None
    for line in m.group(1).splitlines():
        if re.match(r"^[A-Za-z-]+:", line):
            k, v = line.split(":", 1)
            cur = k.strip()
            fm[cur] = v.strip().strip('"').strip("'")
        elif cur and (line.startswith(" ") or line.startswith("\t")):
            fm[cur] += " " + line.strip()
    return fm, m.group(2)


def main():
    dirs = sorted(d for d in os.listdir(SKILLS) if os.path.isdir(os.path.join(SKILLS, d)))
    if len(dirs) != EXPECTED:
        err(f"expected {EXPECTED} skill folders (1 main + 25), found {len(dirs)}")
    for d in dirs:
        base = os.path.join(SKILLS, d)
        sm = os.path.join(base, "SKILL.md")
        if not os.path.exists(sm):
            err(f"{d}: SKILL.md missing"); continue
        text = open(sm, encoding="utf-8").read()
        fm, body = parse_frontmatter(text)
        if fm is None:
            err(f"{d}: frontmatter missing"); continue
        for k in fm:
            if k not in ALLOWED_KEYS:
                err(f"{d}: unknown frontmatter key '{k}'")
        name, desc = fm.get("name", ""), fm.get("description", "")
        if name != d: err(f"{d}: name '{name}' must equal folder name")
        if not NAME_RX.match(name) or len(name) > 64: err(f"{d}: invalid name format")
        if re.search(r"claude|anthropic", name): err(f"{d}: reserved word in name")
        if not 1 <= len(desc) <= 1024: err(f"{d}: description length {len(desc)} (must be 1-1024)")
        if re.search(r"<[^>]+>", desc): err(f"{d}: description contains tag-like text")
        if re.match(r"(?i)^(i |you |we )", desc): warn(f"{d}: description should be third person")
        if "use when" not in desc.lower() and "use for" not in desc.lower() and "when " not in desc.lower(): warn(f"{d}: description should say when to use the skill")
        n = len(body.splitlines())
        if n >= 500: err(f"{d}: SKILL.md body has {n} lines (limit 500)")
        # references
        for rx in (r"\]\(((?:references|scripts|assets|data)/[^)#\s]+)", r"`((?:references|scripts|assets|data)/[^`\s]+)`"):
            for ref in set(re.findall(rx, body)):
                ref = ref.rstrip(".,;:")
                if not os.path.exists(os.path.join(base, ref)):
                    err(f"{d}: referenced file not found: {ref}")
        for sub in ("references",):
            sd = os.path.join(base, sub)
            if os.path.isdir(sd):
                for f in os.listdir(sd):
                    t = open(os.path.join(sd, f), encoding="utf-8").read()
                    if len(t.splitlines()) > 100 and not re.search(r"(?im)^#+\s*contents|^contents", t):
                        err(f"{d}/references/{f}: >100 lines needs a Contents section")
                    if f"references/{f}" not in text and f not in text:
                        warn(f"{d}: references/{f} is not mentioned in SKILL.md")
        sd = os.path.join(base, "scripts")
        if os.path.isdir(sd):
            for f in sorted(os.listdir(sd)):
                p = os.path.join(sd, f)
                if f.endswith(".py"):
                    src = open(p, encoding="utf-8").read()
                    try:
                        compile(src, p, "exec")
                    except SyntaxError as e:
                        err(f"{d}/scripts/{f}: syntax error: {e}"); continue
                    if "argparse" in src and "__main__" in src:
                        r = subprocess.run([sys.executable, p, "--help"], capture_output=True, text=True, timeout=60)
                        if r.returncode != 0:
                            err(f"{d}/scripts/{f}: --help exited {r.returncode}")
                    if f"scripts/{f}" not in text:
                        warn(f"{d}: scripts/{f} is not mentioned in SKILL.md")
    # repo-wide
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [x for x in dn if x not in {".git", "__pycache__", "node_modules", "dist"}]
        for f in fn:
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, ROOT)
            if re.search(r"inspiration|credits", f, re.I): err(f"{rel}: inspiration/credits files are not part of this repo")
            if f.endswith(".json"):
                try: json.load(open(p, encoding="utf-8"))
                except Exception as e: err(f"{rel}: invalid JSON ({e})")
            if os.path.splitext(f)[1].lower() in {".md", ".py", ".json", ".yml", ".yaml", ".html", ".svg", ".txt", ".sh", ".css", ".js"}:
                try:
                    t = open(p, encoding="utf-8").read()
                except Exception:
                    continue
                if re.search(r"[\u0900-\u097F]", t) and "fixtures" not in rel and "font-pairings" not in rel:
                    err(f"{rel}: contains Devanagari text; repository content must be English")
    print(f"Validated {len(dirs)} skills.")
    for w in warns: print("WARN ", w)
    for e in errors: print("ERROR", e)
    print("RESULT:", "FAIL" if errors else "PASS", f"({len(errors)} errors, {len(warns)} warnings)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
