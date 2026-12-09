"""Generate page-table rows (one markdown row per page_idx) from the OCR.

Usage:
    python3 scripts/gen_page_table.py [--part NAME | --range A B] [--inject FILE]

Columns: page_idx | printed | content | status | notes | remarks.
- printed: from project_config.py (ARABIC_START, ROMAN_START, PRINTED_OVERRIDES);
  check it against the page-number blocks of the OCR before injecting.
- content: the OCR titles on the page (provisional; the page loop corrects it).
- status: todo, or done for BLANK_PAGES.
- remarks: OCR warning signs (empty blocks, suspect block types, figures,
  tables), as a starting point for the page loop.

Without --inject the rows are printed. --inject FILE replaces the first
{{PAGE_ROWS}} placeholder in FILE (used at initialization: once for TODO.md in
the single-file layout, once per todo/pages/<part>.md in the split layout).
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ocrlib  # noqa: E402
import project_config as cfg  # noqa: E402


def clip(s, n):
    s = " ".join(s.split()).replace("|", "\\|")
    return s if len(s) <= n else s[: n - 1] + "…"


def row(page):
    titles = [clip(b.content, 50) for b in page.blocks if b.type == "title" and b.content]
    content = "; ".join(titles[:2]) + (" …" if len(titles) > 2 else "")
    empty = sum(1 for b in page.blocks if not b.content and b.type != "image")
    remarks = []
    if empty:
        remarks.append(f"OCR: {empty} empty block(s)")
    suspect = sorted({b.type for b in page.blocks if b.type in cfg.SUSPECT_TYPES})
    if suspect:
        remarks.append("OCR types: " + ",".join(suspect))
    if any(b.type == "image" for b in page.blocks):
        remarks.append("figure")
    if not page.blocks:
        remarks.append("OCR: no blocks")
    status = "todo"
    if page.idx in cfg.BLANK_PAGES:
        status, remarks = "done", ["blank page"]
    printed = ocrlib.printed_page(page.idx) or "–"
    return f"| {page.idx:03d} | {printed} | {content} | {status} | 0 | {'; '.join(remarks)} |"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--part")
    ap.add_argument("--range", nargs=2, type=int, metavar=("A", "B"))
    ap.add_argument("--inject")
    a = ap.parse_args()

    pages, _ = ocrlib.load_ocr()
    lo, hi = 0, len(pages) - 1
    if a.part:
        p = [p for p in ocrlib.parts() if p[0] == a.part]
        if not p:
            sys.exit(f"no part {a.part!r} in PARTS")
        lo, hi = p[0][1], p[0][2]
    elif a.range:
        lo, hi = a.range
    rows = [row(p) for p in pages if lo <= p.idx <= hi]

    if not a.inject:
        print("\n".join(rows))
        return
    text = open(a.inject, encoding="utf-8").read()
    if "{{PAGE_ROWS}}" not in text:
        sys.exit(f"no {{{{PAGE_ROWS}}}} placeholder in {a.inject}")
    open(a.inject, "w", encoding="utf-8").write(text.replace("{{PAGE_ROWS}}", "\n".join(rows), 1))
    print(f"{len(rows)} rows (page_idx {lo:03d}-{hi:03d}) written into {a.inject}")


if __name__ == "__main__":
    main()
