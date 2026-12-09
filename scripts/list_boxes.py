"""List the OCR blocks of a page in reading order, with warning flags.

Usage:
    python3 scripts/list_boxes.py <page_idx> [--all] [--no-content]

For each block: index, type, bbox (PDF points, origin top-left), flags, and
the OCR content (lines kept as separate lines, inline math as $...$).
After the main blocks come the DISCARDED blocks (headers, page numbers, and
also FOOTNOTES, which MinerU files there).

Block flags, all meaning "check this on the scan":
  EMPTY            block without content (dropped text if not a figure)
  SUSPECT-TYPE     type listed in SUSPECT_TYPES (e.g. "code" in a math text)
  WHOLE-PAGE?      an empty block covering most of the page
  ORDER?           starts above the previous block in the same column: the
                   engine's reading order may be wrong; transcribe in page order
  MERGE-PREV       continues the previous block (possibly from the last page)
  LINES-DELETED    the engine removed lines from this block
  BOTTOM           lowest block: check where the page really ends (text from
                   the next page is sometimes appended, and the last line is
                   sometimes dropped)
  BOUNDARY?        page-boundary transfer suspected (seen with MinerU): the
                   topmost block of the next page is EMPTY, so this page's
                   BOTTOM block may carry the next page's opening lines; or,
                   on the EMPTY topmost block, the previous page's BOTTOM block
                   may carry this text. The estimate "~N lines" is the EMPTY
                   block's height divided by the line height. Cut the text at
                   the scan's last line and put the rest after the next marker.

After the blocks, UNCOVERED vertical ranges of the usual text area (no
block overlaps them) are listed with a crop_box.py command. Content
silently dropped by the OCR shows up here. Small ranges between paragraphs
and around displays are normal.

  --all         list every page
  --no-content  only the block table (for a quick structural view)
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ocrlib  # noqa: E402
import project_config as cfg  # noqa: E402


def text_area(pages):
    """Usual top/bottom of the text area: 10th/90th percentile over pages of
    the topmost block top and the lowest block bottom."""
    tops = sorted(min(b.bbox[1] for b in p.blocks) for p in pages if p.blocks)
    bottoms = sorted(max(b.bbox[3] for b in p.blocks) for p in pages if p.blocks)
    if not tops:
        return None, None
    return tops[len(tops) // 10], bottoms[(len(bottoms) * 9) // 10]


def fmt_bbox(b):
    return "[" + ", ".join(f"{v:.0f}" for v in b) + "]"


def uncovered(page, area, limit):
    """Vertical ranges inside the text area not covered by any block."""
    top, bottom = area
    if top is None:
        return []
    # footnotes are real content even though the engine files them as discarded
    covering = page.blocks + [b for b in page.discarded if "footnote" in b.type]
    spans = sorted((b.bbox[1], b.bbox[3]) for b in covering)
    gaps, y = [], min(top, spans[0][0]) if spans else top
    for y0, y1 in spans:
        if y0 - y > limit:
            gaps.append((y, y0))
        y = max(y, y1)
    if bottom - y > limit:
        gaps.append((y, bottom))
    return gaps


def overlaps_x(a, b):
    return min(a.bbox[2], b.bbox[2]) - max(a.bbox[0], b.bbox[0]) > 0


def topmost(page):
    return min(page.blocks, key=lambda b: b.bbox[1], default=None)


def lowest_block(page):
    return max(page.blocks, key=lambda b: b.bbox[3], default=None)


def is_empty(b):
    return b is not None and not b.content and b.type != "image"


def boundary_hints(page, by_idx, line_h):
    """{block index: hint} for suspected page-boundary transfers."""
    hints = {}
    nxt, prv = by_idx.get(page.idx + 1), by_idx.get(page.idx - 1)
    low, top = lowest_block(page), topmost(page)
    if nxt is not None and low is not None and is_empty(topmost(nxt)):
        t = topmost(nxt)
        n = max(1, round((t.bbox[3] - t.bbox[1]) / line_h))
        hints[low.index] = f"BOUNDARY?(next page starts EMPTY, ~{n} lines)"
    if prv is not None and is_empty(top) and lowest_block(prv) is not None:
        n = max(1, round((top.bbox[3] - top.bbox[1]) / line_h))
        hints[top.index] = f"BOUNDARY?(~{n} lines; see BOTTOM block of page_idx {prv.idx})"
    return hints


def show_page(page, line_h, area, show_content, by_idx=None):
    limit = cfg.GAP_LINES * line_h
    print(f"=== page_idx {page.idx}  (page {page.size[0]:.0f}x{page.size[1]:.0f} pt, "
          f"{len(page.blocks)} blocks, {len(page.discarded)} discarded)")
    lowest = lowest_block(page)
    hints = boundary_hints(page, by_idx or {}, line_h)
    prev = None
    for b in page.blocks:
        flags = []
        if not b.content and b.type != "image":
            flags.append("EMPTY")
        if b.type in cfg.SUSPECT_TYPES:
            flags.append("SUSPECT-TYPE")
        if not b.content and (b.bbox[3] - b.bbox[1]) > 0.6 * page.size[1]:
            flags.append("WHOLE-PAGE?")
        if prev is not None and b.bbox[1] < prev.bbox[1] - line_h and overlaps_x(b, prev):
            flags.append("ORDER?")
        if b.flags.get("merge_prev"):
            flags.append("MERGE-PREV")
        if b.flags.get("lines_deleted"):
            flags.append("LINES-DELETED")
        if b is lowest:
            flags.append("BOTTOM")
        if b.index in hints:
            flags.append(hints[b.index])
        extra = ""
        if b.sub_types:
            extra += f" sub={','.join(b.sub_types)}"
        if "level" in b.flags:
            extra += f" level={b.flags['level']}"
        print(f"\n[{b.index}] {b.type}{extra} {fmt_bbox(b.bbox)}" + (f"  !! {' '.join(flags)}" if flags else ""))
        if show_content and b.content:
            for line in b.content.splitlines():
                print("    " + line)
        prev = b
    gaps = uncovered(page, area, limit)
    print(f"\n--- uncovered vertical ranges > {limit:.0f} pt ({cfg.GAP_LINES} lines) of the text area ---")
    if not gaps:
        print("(none)")
    x0 = min((b.bbox[0] for b in page.blocks), default=0)
    x1 = max((b.bbox[2] for b in page.blocks), default=page.size[0])
    for g0, g1 in gaps:
        print(f"y {g0:.0f}-{g1:.0f} ({g1 - g0:.0f} pt):  "
              f"python3 scripts/crop_box.py {page.idx} {x0:.0f} {g0:.0f} {x1:.0f} {g1:.0f} --pad 5")
    if page.discarded:
        print("\n--- discarded blocks (headers, page numbers, FOOTNOTES) ---")
        for b in page.discarded:
            content = b.content.replace("\n", " / ")
            print(f"[d{b.index}] {b.type} {fmt_bbox(b.bbox)}  {content if show_content else ''}")
    print()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("page_idx", nargs="?", type=int)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--no-content", action="store_true")
    a = ap.parse_args()
    if a.page_idx is None and not a.all:
        ap.error("give a page_idx or --all")

    pages, _ = ocrlib.load_ocr()
    line_h = ocrlib.median_line_height(pages)
    area = text_area(pages)
    by_idx = {p.idx: p for p in pages}
    todo = pages if a.all else [ocrlib.get_page(pages, a.page_idx)]
    for p in todo:
        show_page(p, line_h, area, not a.no_content, by_idx)


if __name__ == "__main__":
    main()
