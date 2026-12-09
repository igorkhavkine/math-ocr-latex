"""Page-loop progress, the next page to do, and start-of-session checks.

Usage:
    python3 scripts/next_page.py [--next N] [--update] [--check]

Reads the page table (single-file layout: the rows in TODO.md; split layout:
todo/pages/<part>.md, one file per entry of PARTS in project_config.py).
A row looks like  | 007 | 8 | content | status | notes | remarks |
and its status is one of: todo, in progress, done, done (out-of-loop).

Default output: progress per part, then the next N pages that are not done,
with the file that holds their rows.

  --next N   list N upcoming pages (default 1)
  --update   rewrite the status table in TODO.md between the lines
             <!-- STATUS:BEGIN --> and <!-- STATUS:END --> (if present)
  --check    start-of-session checks; run at the start of every session:
             * uncommitted changes in git (inspect them before continuing);
             * page markers in the .tex files for pages whose row is not
               done (drafted but not closed: an interrupted page), and done
               rows without a marker;
             * leftover "% TEMP-CLOSE" lines that are not at the end of the
               file being drafted, and leftover "% DROPOUT" markers;
             * size of the TODO set (suggests splitting, see 'Splitting' in TODO.md).
             Exit status 1 if anything needs attention.
"""

import argparse
import glob
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ocrlib  # noqa: E402
import project_config as cfg  # noqa: E402

ROW = re.compile(r"^\|\s*(\d{3,4})\s*\|([^|]*)\|([^|]*)\|([^|]*)\|")
MARK = re.compile(r"^% === page_idx (\d+) ")
BEGIN, END = "<!-- STATUS:BEGIN -->", "<!-- STATUS:END -->"


def table_files():
    if cfg.PAGE_TABLE.endswith(".md"):
        return {name: cfg.PAGE_TABLE for name, *_ in ocrlib.parts()}
    return {name: os.path.join(cfg.PAGE_TABLE, f"{name}.md") for name, *_ in ocrlib.parts()}


def read_rows():
    """{page_idx: (status, file)}"""
    rows = {}
    for path in sorted(set(table_files().values())):
        if not os.path.exists(path):
            sys.exit(f"missing page-table file {path}")
        for line in open(path, encoding="utf-8"):
            m = ROW.match(line)
            if m:
                rows[int(m.group(1))] = (m.group(4).strip(), path)
    return rows


def is_done(status):
    return status.startswith("done")


def progress(rows):
    lines, pending = [], []
    for name, lo, hi, tex in ocrlib.parts():
        idxs = range(lo, hi + 1)
        done = [i for i in idxs if i in cfg.BLANK_PAGES or is_done(rows.get(i, ("todo", ""))[0])]
        missing = [i for i in idxs if i not in rows and i not in cfg.BLANK_PAGES]
        if len(done) == len(idxs):
            status = "done"
        elif not done:
            status = "todo"
        else:
            first = min(i for i in idxs if i not in done)
            status = f"in progress (first not done: {first:03d})"
        if missing:
            status += f"; {len(missing)} rows missing"
        lines.append((name, lo, hi, tex, len(done), len(idxs), status))
        pending += [i for i in idxs if i not in done]
    return lines, pending


def update_status(lines):
    path = "TODO.md"
    text = open(path, encoding="utf-8").read()
    if BEGIN not in text or END not in text:
        print(f"(no {BEGIN} ... {END} block in {path}; nothing to update)")
        return
    files = table_files()
    tab = ["| Part | page_idx | Page table | .tex file | Status |", "|---|---|---|---|---|"]
    for name, lo, hi, tex, *_rest, status in lines:
        tab.append(f"| {name} | {lo:03d}–{hi:03d} | `{files[name]}` | `{tex}` | {status} |")
    head, rest = text.split(BEGIN, 1)
    _, tail = rest.split(END, 1)
    open(path, "w", encoding="utf-8").write(head + BEGIN + "\n" + "\n".join(tab) + "\n" + END + tail)
    print(f"updated the status table in {path}")


def markers():
    """{page_idx: (file, line)} for every page marker, and per file its lines."""
    found, contents = {}, {}
    for tex in ocrlib.tex_files():
        if not os.path.exists(tex):
            continue
        lines = open(tex, encoding="utf-8").read().splitlines()
        contents[tex] = lines
        for n, line in enumerate(lines, 1):
            m = MARK.match(line)
            if m:
                found.setdefault(int(m.group(1)), (tex, n))
    return found, contents


def check(rows):
    problems = 0

    def say(msg):
        nonlocal problems
        problems += 1
        print("  - " + msg)

    print("== git")
    try:
        # safe.directory: the project directory may be owned by another user
        # than the one running the agent (sandboxes, shared directories)
        out = subprocess.run(["git", "-c", f"safe.directory={os.path.abspath('.')}", "status", "--porcelain"],
                             capture_output=True, text=True)
        if out.returncode != 0:
            print(f"  (not a git repository, or git failed: {out.stderr.strip()[:200]})")
        else:
            changed = [l for l in out.stdout.splitlines() if l.strip()]
            if changed:
                say(f"{len(changed)} uncommitted change(s): inspect them (git status, git diff) before continuing")
                for l in changed[:10]:
                    print("      " + l)
            else:
                print("  clean")
    except FileNotFoundError:
        print("  (git not available)")

    print("== page markers vs page table")
    found, contents = markers()
    open_pages = sorted(i for i in found if not is_done(rows.get(i, ("todo", ""))[0]))
    for i in open_pages:
        tex, n = found[i]
        say(f"page_idx {i:03d} has a marker ({tex}:{n}) but its row is not done: finish this page first")
    for i, (status, _path) in sorted(rows.items()):
        if status == "done" and i not in found and i not in cfg.BLANK_PAGES:
            say(f"page_idx {i:03d} is done but has no page marker")
    if not open_pages:
        print("  consistent")

    print("== leftover markers")
    for tex, lines in contents.items():
        last_text = max((n for n, l in enumerate(lines, 1) if l.strip()), default=0)
        for n, line in enumerate(lines, 1):
            if "% TEMP-CLOSE" in line and last_text - n > 3:
                say(f"{tex}:{n}: TEMP-CLOSE in the middle of the file (should have been reopened)")
            elif "% TEMP-CLOSE" in line:
                print(f"  {tex}:{n}: TEMP-CLOSE at the end of the file (the next page continues it)")
            if re.match(r"\s*% DROPOUT\b", line):
                say(f"{tex}:{n}: unresolved DROPOUT marker")

    print("== size of the TODO set")
    lim_l, lim_c = cfg.SPLIT_LIMIT
    if cfg.PAGE_TABLE.endswith(".md"):
        text = open("TODO.md", encoding="utf-8").read()
        init_l, init_c = cfg.TODO_INIT_SIZE
        dl, dc = text.count("\n") - init_l, len(text) - init_c
        if dl > lim_l or dc > lim_c:
            say(f"TODO.md has grown by {dl} lines / {dc} characters since initialization: "
                f"suggest to the user splitting it ('Splitting' in TODO.md)")
        else:
            print(f"  TODO.md grew by {dl} lines / {dc} characters since initialization (limit {lim_l} / {lim_c})")
    else:
        files = ["TODO.md"] + sorted(glob.glob("todo/*.md")) + sorted(glob.glob(os.path.join(cfg.PAGE_TABLE, "*.md")))
        big = 0
        for f in files:
            text = open(f, encoding="utf-8").read()
            if text.count("\n") > lim_l or len(text) > lim_c:
                big += 1
                say(f"{f}: {text.count(chr(10))} lines / {len(text)} characters: split it (page tables by page range)")
        if not big:
            print(f"  all files within {lim_l} lines / {lim_c} characters")
    for f in sorted(glob.glob("kb/*.md")):
        text = open(f, encoding="utf-8").read()
        if text.count("\n") > lim_l or len(text) > lim_c:
            print(f"  note: {f} is {text.count(chr(10))} lines / {len(text)} characters; "
                  f"keep kb to patterns (instances belong in the page table remarks)")
    return problems


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--next", type=int, default=1)
    ap.add_argument("--update", action="store_true")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()

    rows = read_rows()
    lines, pending = progress(rows)
    print(f"{'part':<14} {'page_idx':<9} {'done':>5} {'total':>5}  status")
    for name, lo, hi, tex, done, total, status in lines:
        print(f"{name:<14} {lo:03d}-{hi:03d}  {done:>5} {total:>5}  {status}")
    if pending:
        files = table_files()
        print(f"\nnext page(s) not done:")
        for i in pending[: a.next]:
            part = ocrlib.part_of(i)
            status = rows.get(i, ("(no row)", ""))[0]
            print(f"  page_idx {i:03d} (printed p. {ocrlib.printed_page(i) or '-'}), part {part[0]}, "
                  f"status {status}, row in {files[part[0]]}, text in {part[3]}")
    else:
        print("\nall pages done")
    if a.update:
        update_status(lines)
    if a.check:
        print()
        n = check(rows)
        print(f"\n{n} item(s) need attention" if n else "\nstart-of-session checks: nothing to do")
        return 1 if n else 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
