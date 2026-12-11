"""Keep overnight results in git (user, 2026-12-10).

Raw result rows (`results/*.jsonl`) are large, so git holds a gzip copy of each (`results/*.jsonl.gz`) next to the
report `.txt` / `.md` files; the raw `.jsonl` stays local (git-ignored).

    python3 -I tools/pack_results.py pack   [SRC_DIR]   # gzip every .jsonl under SRC_DIR (default results/) into
                                                        # results/, and copy its .txt / .md reports there
    python3 -I tools/pack_results.py unpack             # restore results/*.jsonl from the .jsonl.gz copies, for
                                                        # tools that read plain .jsonl

A .jsonl.gz is only rewritten when its content changed, so packing again after a resumed run is cheap.
"""
import gzip
import os
import shutil
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEST = os.path.join(REPO, "results")


def pack(src):
    n = 0
    for root, _, files in os.walk(src):
        for name in files:
            path = os.path.join(root, name)
            rel = os.path.relpath(path, src)
            if name.endswith(".jsonl"):
                out = os.path.join(DEST, rel + ".gz")
                data = open(path, "rb").read()
                if os.path.exists(out):
                    with gzip.open(out, "rb") as f:
                        if f.read() == data:
                            continue
                os.makedirs(os.path.dirname(out), exist_ok=True)
                with gzip.GzipFile(out, "wb", compresslevel=9, mtime=0) as f:
                    f.write(data)
                n += 1
            elif name.endswith((".txt", ".md")) and os.path.abspath(src) != os.path.abspath(DEST):
                out = os.path.join(DEST, rel)
                os.makedirs(os.path.dirname(out), exist_ok=True)
                shutil.copyfile(path, out)
                n += 1
    print(f"packed {n} files into {os.path.relpath(DEST, REPO)}/")


def unpack():
    n = 0
    for root, _, files in os.walk(DEST):
        for name in files:
            if name.endswith(".jsonl.gz"):
                gz = os.path.join(root, name)
                out = gz[:-3]
                if not os.path.exists(out):
                    with gzip.open(gz, "rb") as f, open(out, "wb") as g:
                        shutil.copyfileobj(f, g)
                    n += 1
    print(f"restored {n} .jsonl files")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "pack":
        pack(sys.argv[2] if len(sys.argv) > 2 else DEST)
    elif cmd == "unpack":
        unpack()
    else:
        print(__doc__)
        sys.exit(1)
