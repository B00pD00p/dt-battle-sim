#!/usr/bin/env python3
"""Read the big docs a section at a time instead of whole.

  python3 -I tools/outline.py docs/mechanics-notes.md          # headings: line, ~tokens, title
  python3 -I tools/outline.py docs/*.md                         # several files
  python3 -I tools/outline.py docs/mechanics-notes.md -s kurumi # print every section whose heading matches
  python3 -I tools/outline.py docs/findings.md -s "setup used" -s "current state"

A section runs from its heading to the next heading of the same or a higher level,
so asking for "Unit notes" prints all unit subsections, "Kurumi" only hers.
~tokens is characters / 3.5 (the docs are dense with ids and numbers).
"""
import argparse
import re
import sys

HEAD = re.compile(r"^(#{1,6})\s+(.*)$")


def sections(lines):
    heads = []
    fence = False
    for i, line in enumerate(lines):
        if line.startswith("```"):
            fence = not fence
        if fence:
            continue
        m = HEAD.match(line)
        if m:
            heads.append((i, len(m.group(1)), m.group(2).strip()))
    out = []
    for k, (start, level, title) in enumerate(heads):
        end = len(lines)
        for j in range(k + 1, len(heads)):
            if heads[j][1] <= level:
                end = heads[j][0]
                break
        out.append((start, end, level, title))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("-s", "--section", action="append", default=[],
                    help="case-insensitive text in the heading; repeatable")
    a = ap.parse_args()
    for path in a.files:
        with open(path, encoding="utf-8") as f:
            lines = f.read().split("\n")
        secs = sections(lines)
        if not a.section:
            total = sum(len(l) + 1 for l in lines)
            print(f"== {path}  ({len(lines)} lines, ~{total / 3.5 / 1000:.1f}k tokens)")
            for start, end, level, title in secs:
                # size of the heading's own text up to the next heading of any level
                nxt = min([s for s, _, _, _ in secs if s > start] + [len(lines)])
                size = sum(len(l) + 1 for l in lines[start:nxt])
                print(f"{start + 1:6d} {size / 3.5 / 1000:5.1f}k  {'  ' * (level - 1)}{title[:110]}")
            continue
        wanted = [s.lower() for s in a.section]
        hits = [s for s in secs if any(w in s[3].lower() for w in wanted)]
        if not hits:
            print(f"== {path}: no heading matches {a.section}", file=sys.stderr)
            continue
        printed = set()
        for start, end, level, title in hits:
            if any(p[0] <= start < p[1] for p in printed):
                continue  # already inside a printed parent section
            printed.add((start, end))
            print(f"== {path}:{start + 1}-{end}")
            print("\n".join(lines[start:end]).rstrip() + "\n")


if __name__ == "__main__":
    main()
