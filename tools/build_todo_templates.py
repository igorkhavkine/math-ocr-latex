"""Maintainer tool (not copied into projects): build the two TODO templates
from the pieces in templates/todo/.

    python3 tools/build_todo_templates.py

Writes
  templates/TODO.md        single-file layout: _head-single.md + _protocol.md
                           + every section file, headings demoted to "##"
  templates/TODO-split.md  split-layout skeleton: _head-split.md + _protocol.md
The section files themselves (templates/todo/*.md, templates/todo/pages/PART.md)
are the split layout's todo/ files. Edit only the pieces, then rerun this.
"""

import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
T = os.path.join(ROOT, "templates")
D = os.path.join(T, "todo")
SECTIONS = ["config-document.md", "config-environment.md", "config-latex.md", "rules.md",
            "scripts.md", "subagents.md", "stages.md", "pages/PART.md", "loop.md",
            "questions.md", "log.md"]
PART_LINE = re.compile(r"^_Part of the TODO set;.*_\n\n?", re.M)


def read(name):
    return open(os.path.join(D, name), encoding="utf-8").read()


def as_section(name):
    text = PART_LINE.sub("", read(name))
    if name == "pages/PART.md":
        text = re.sub(r"^# §6 .*$", "# §6 Page table", text, count=1, flags=re.M)
        text = text.replace("<!-- INIT: rows from `python3 scripts/gen_page_table.py --part <name>\n--inject <this file>`",
                            "<!-- INIT: rows from `python3 scripts/gen_page_table.py --inject TODO.md`")
    text = re.sub(r"^# ", "## ", text, count=1, flags=re.M)
    return text.rstrip() + "\n"


def main():
    protocol = read("_protocol.md").rstrip() + "\n"
    single = read("_head-single.md") + protocol + "\n---\n\n" + "\n---\n\n".join(as_section(s) for s in SECTIONS)
    split = read("_head-split.md") + protocol
    for name, text in (("TODO.md", single), ("TODO-split.md", split)):
        with open(os.path.join(T, name), "w", encoding="utf-8") as fh:
            fh.write(text)
        print(f"wrote templates/{name} ({text.count(chr(10))} lines)")


if __name__ == "__main__":
    main()
