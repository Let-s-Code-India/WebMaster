#!/usr/bin/env python3
"""Keep a progress list on disk so long work can stop at any point and continue without repeating.

  checkpoint.py init "2 minute video" "script" "scene 1" "scene 2" "join"
  checkpoint.py done 1 --note "narration.txt written"
  checkpoint.py fail 2 --note "font missing"
  checkpoint.py status          # what is finished, what is next

The list lives in .webmaster/progress.json inside the current project folder.
"""
import argparse, json, os, pathlib, sys

FILE = pathlib.Path(".webmaster/progress.json")


def save(data):
    FILE.parent.mkdir(exist_ok=True)
    tmp = FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2), encoding="utf-8")
    os.replace(tmp, FILE)  # a crash never leaves half a file


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["init", "done", "fail", "status"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--note", default="")
    ap.add_argument("--replace", action="store_true", help="init: discard an existing list")
    a = ap.parse_args()
    if a.command == "init":
        if len(a.args) < 2:
            ap.error("init needs a task name and at least one step")
        if FILE.exists() and not a.replace:
            print("A progress list already exists. Run 'status' and continue it, or pass --replace.")
            return 1
        data = {"task": a.args[0], "steps": [{"name": s, "state": "todo", "note": ""} for s in a.args[1:]]}
        save(data)
    elif not FILE.exists():
        print("No progress list here yet. Start with 'init'.")
        return 1
    else:
        data = json.loads(FILE.read_text(encoding="utf-8"))
        if a.command != "status":
            n = int(a.args[0]) if a.args and a.args[0].isdigit() else 0
            if not 1 <= n <= len(data["steps"]):
                ap.error(f"give a step number from 1 to {len(data['steps'])}")
            data["steps"][n - 1].update(state=a.command, note=a.note)
            save(data)
    print(f"Task: {data['task']}")
    for i, s in enumerate(data["steps"], 1):
        print(f"  {i}. [{s['state']}] {s['name']}" + (f" - {s['note']}" if s["note"] else ""))
    nxt = next((i for i, s in enumerate(data["steps"], 1) if s["state"] != "done"), None)
    print(f"NEXT: step {nxt}" if nxt else "ALL DONE")
    return 0


if __name__ == "__main__":
    sys.exit(main())
