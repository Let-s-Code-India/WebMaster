#!/usr/bin/env python3
"""Pin GitHub Actions to immutable commit SHAs (standard library only; uses the GitHub API).

  python3 pin_actions.py .github/workflows --check      # exit 1 if any action is not pinned to a full SHA
  python3 pin_actions.py .github/workflows --write      # rewrite 'uses: owner/repo@v4' to 'uses: owner/repo@<sha> # v4'

Tags and branches can be moved; a commit SHA cannot, so pinning blocks a compromised action from changing under you.
Set GITHUB_TOKEN or GH_TOKEN to raise API rate limits. Review each action's source before trusting it. Re-run when updating versions
(dependabot can keep pinned SHAs updated).
"""
import argparse, json, os, re, subprocess, sys, urllib.error, urllib.request

USES = re.compile(r"^(\s*-?\s*uses:\s*)([^\s@#]+)@([^\s#]+)(\s*#.*)?$")
SHA = re.compile(r"^[0-9a-f]{40}$")
cache = {}


def api(path):
    req = urllib.request.Request("https://api.github.com" + path, headers={"Accept": "application/vnd.github+json", "User-Agent": "web-master-pin-actions"})
    tok = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if tok:
        req.add_header("Authorization", f"Bearer {tok}")
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode())


def ls_remote(owner_repo, ref):
    """Resolve a tag or branch to a commit SHA with git (no API rate limits). Annotated tags are dereferenced."""
    try:
        r = subprocess.run(["git", "ls-remote", f"https://github.com/{owner_repo}.git", f"refs/tags/{ref}", f"refs/tags/{ref}^{{}}", f"refs/heads/{ref}"],
                           capture_output=True, text=True, timeout=60, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
    except Exception:
        return None
    found = {}
    for line in r.stdout.splitlines():
        if "\t" in line:
            sha, name = line.split("\t", 1)
            found[name.strip()] = sha.strip()
    return found.get(f"refs/tags/{ref}^{{}}") or found.get(f"refs/tags/{ref}") or found.get(f"refs/heads/{ref}")


def resolve(repo, ref):
    key = (repo, ref)
    if key in cache:
        return cache[key]
    owner_repo = "/".join(repo.split("/")[:2])
    sha = ls_remote(owner_repo, ref)
    if sha:
        cache[key] = sha
        return sha
    for kind in ("tags", "heads"):
        try:
            d = api(f"/repos/{owner_repo}/git/ref/{kind}/{ref}")
            obj = d["object"]
            if obj["type"] == "tag":                      # annotated tag: dereference to the commit
                obj = api(f"/repos/{owner_repo}/git/tags/{obj['sha']}")["object"]
            sha = obj["sha"]
            break
        except urllib.error.HTTPError as e:
            if e.code not in (404,):
                raise
    cache[key] = sha
    return sha


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("path")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--check", action="store_true")
    g.add_argument("--write", action="store_true")
    a = ap.parse_args()
    files = []
    if os.path.isdir(a.path):
        for f in sorted(os.listdir(a.path)):
            if f.endswith((".yml", ".yaml")):
                files.append(os.path.join(a.path, f))
    else:
        files = [a.path]
    unpinned, changed = [], 0
    for f in files:
        lines = open(f, encoding="utf-8").read().split("\n")
        out = []
        for i, line in enumerate(lines, 1):
            m = USES.match(line)
            if not m or m.group(2).startswith(("./", "docker://")) or SHA.match(m.group(3)):
                out.append(line)
                continue
            prefix, repo, ref, _ = m.groups()
            if a.check:
                unpinned.append(f"{f}:{i}: {repo}@{ref}")
                out.append(line)
                continue
            try:
                sha = resolve(repo, ref)
            except Exception as e:
                print(f"ERROR resolving {repo}@{ref}: {e}")
                sha = None
            if sha:
                out.append(f"{prefix}{repo}@{sha} # {ref}")
                changed += 1
                print(f"pinned {repo}@{ref} -> {sha[:12]}")
            else:
                unpinned.append(f"{f}:{i}: {repo}@{ref} (could not resolve)")
                out.append(line)
        if a.write:
            open(f, "w", encoding="utf-8").write("\n".join(out))
    if a.check:
        for u in unpinned:
            print("UNPINNED", u)
        print(f"{len(unpinned)} unpinned action reference(s)")
        return 1 if unpinned else 0
    print(f"{changed} reference(s) pinned" + (f"; {len(unpinned)} unresolved" if unpinned else ""))
    return 1 if unpinned else 0


if __name__ == "__main__":
    sys.exit(main())
