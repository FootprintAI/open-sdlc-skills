#!/usr/bin/env python3
"""Inventory of the rule sentences in the skill files, and a before/after diff.

A rule sentence is one that holds a never / do not / must / only when-if /
refuse / stop and / confirm. A tidy that claims "no behaviour change" should
show that every such sentence it removed or reworded is still in force
somewhere; this prints exactly which ones are no longer there word for word.

    python3 tools/rules_inventory.py list [--root DIR]
        one line per rule sentence: <file><TAB><sentence>

    python3 tools/rules_inventory.py diff BASE_REF [--root DIR]
        compare BASE_REF (any git ref) with the working tree and print the
        counts, then each sentence that is no longer verbatim ("lost") and
        each new one. "Lost" is not "deleted": a reworded rule shows up here
        and must be checked by reading. Exit status is always 0.

Only <dir>/<name>.md files one level down are read (the layout the installer
uses), and code blocks are ignored. Needs git for `diff`.
"""
import argparse
import glob
import os
import re
import subprocess
import sys

RULE = re.compile(r"\b(never|do not|don't|must|only (when|if|after)|refuse|stop and|confirm)\b", re.I)
SPLIT = re.compile(r"(?<=[.;:!?])\s+|\s+[-–—]\s+|\s+- ")


def sentences(text):
    """Rule sentences of one file's text, normalised (lowercase, one line, 200 chars)."""
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = " ".join(text.split())
    found = []
    for s in SPLIT.split(text):
        s = re.sub(r"^[\s>*-]+", "", s)  # a list marker is not part of the rule
        if RULE.search(s) and len(s) > 25:
            found.append(s.strip().lower()[:200])
    return found


def worktree(root):
    out = set()
    for path in sorted(glob.glob(os.path.join(root, "*", "*.md"))):
        rel = os.path.relpath(path, root)
        with open(path, encoding="utf-8") as fh:
            out.update((rel, s) for s in sentences(fh.read()))
    return out


def at_ref(root, ref):
    names = subprocess.run(["git", "-C", root, "ls-tree", "-r", "--name-only", ref],
                           capture_output=True, text=True, check=True).stdout.split()
    out = set()
    for rel in names:
        if rel.endswith(".md") and rel.count("/") == 1:
            body = subprocess.run(["git", "-C", root, "show", f"{ref}:{rel}"],
                                  capture_output=True, text=True, check=True).stdout
            out.update((rel, s) for s in sentences(body))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("list").add_argument("--root", default=".")
    d = sub.add_parser("diff")
    d.add_argument("base_ref")
    d.add_argument("--root", default=".")
    args = ap.parse_args(argv)

    if args.cmd == "list":
        for rel, s in sorted(worktree(args.root)):
            print(f"{rel}\t{s}")
        return 0

    before, after = at_ref(args.root, args.base_ref), worktree(args.root)
    lost, new = sorted(before - after), sorted(after - before)
    print(f"rules: {args.base_ref} {len(before)} | working tree {len(after)} | "
          f"lost verbatim {len(lost)} | new {len(new)}")
    for tag, rows in (("lost", lost), ("new", new)):
        for rel, s in rows:
            print(f"  {tag}: [{rel}] {s}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
