"""Overview of the primary OCR output (for onboarding and the document survey).

Usage:
    python3 scripts/inspect_ocr.py [--titles] [--pages]

Prints the engine metadata, page count, distinct page sizes, block-type
counts (main and discarded), and the pages with structural warning signs
(empty blocks, suspect types, very few blocks).
  --titles  also list every title block (page_idx, level, text): a first
            outline of the document
  --pages   also print a one-line summary for every page
"""

import argparse
import collections
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ocrlib  # noqa: E402
import project_config as cfg  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--titles", action="store_true")
    ap.add_argument("--pages", action="store_true")
    a = ap.parse_args()

    pages, meta = ocrlib.load_ocr()
    print(f"File: {cfg.OCR_PRIMARY} (format {cfg.OCR_FORMAT})")
    for k, v in meta.items():
        print(f"  {k}: {v}")
    print(f"Pages: {len(pages)}")

    sizes = collections.Counter(tuple(round(v, 2) for v in p.size) for p in pages)
    print("Page sizes (pt): " + ", ".join(f"{s[0]}x{s[1]} ({c} pages)" for s, c in sizes.items()))
    if len(sizes) > 1:
        common = sizes.most_common(1)[0][0]
        odd = [p.idx for p in pages if tuple(round(v, 2) for v in p.size) != common]
        print(f"  NOTE: page size varies; pages differing from {common}: {odd}")
    print(f"Median text-line height: {ocrlib.median_line_height(pages):.1f} pt")

    main_types = collections.Counter(b.type for p in pages for b in p.blocks)
    disc_types = collections.Counter(b.type for p in pages for b in p.discarded)
    print("Block types: " + ", ".join(f"{t} {c}" for t, c in main_types.most_common()))
    print("Discarded:   " + ", ".join(f"{t} {c}" for t, c in disc_types.most_common()))
    if disc_types.get("page_footnote"):
        print("  NOTE: footnotes are only in the discarded blocks; list_boxes.py shows them")

    print("\nPages with warning signs:")
    any_warn = False
    for p in pages:
        w = []
        empty = [b for b in p.blocks if not b.content and b.type not in ("image",)]
        if empty:
            w.append(f"{len(empty)} empty block(s) [{', '.join(b.type for b in empty)}]")
        sus = [b for b in p.blocks if b.type in cfg.SUSPECT_TYPES]
        if sus:
            w.append(f"suspect types: {', '.join(b.type for b in sus)}")
        if len(p.blocks) <= 2:
            w.append(f"only {len(p.blocks)} block(s)")
        h = p.size[1]
        big_empty = [b for b in empty if (b.bbox[3] - b.bbox[1]) > 0.6 * h]
        if big_empty:
            w.append("EMPTY BLOCK COVERING MOST OF THE PAGE (whole-page dropout?)")
        if w:
            any_warn = True
            print(f"  page_idx {p.idx}: " + "; ".join(w))
    if not any_warn:
        print("  (none)")

    if a.pages:
        print("\nPer page: page_idx, blocks, discarded, types, chars of content")
        for p in pages:
            t = collections.Counter(b.type for b in p.blocks)
            chars = sum(len(b.content) for b in p.blocks)
            print(f"  {p.idx:3d}: {len(p.blocks):3d} blocks, {len(p.discarded)} disc, {chars:5d} chars  "
                  + ", ".join(f"{k} {v}" for k, v in t.items()))

    if a.titles:
        print("\nTitles (page_idx, level, text):")
        for p in pages:
            for b in p.blocks:
                if b.type == "title":
                    lvl = b.flags.get("level", "")
                    print(f"  {p.idx:3d}  {lvl!s:2}  {b.content.replace(chr(10), ' ')[:100]}")
        refs = [p.idx for p in pages for b in p.blocks if b.type == "ref_text"]
        if refs:
            print(f"\nBibliography entries (ref_text): {len(refs)} on page_idx {sorted(set(refs))}")


if __name__ == "__main__":
    main()
