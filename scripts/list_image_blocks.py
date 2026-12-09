"""List figure-like blocks (image, chart, table) of all pages.

Usage:
    python3 scripts/list_image_blocks.py

For each: page_idx, block index, type, bbox (PDF points), caption text if
any, and the engine's exported crop file (checked for existence in
OCR_IMAGE_DIR).

Not every figure is a figure block. Small sketches inside text blocks are
missed, so the full-page look in the page loop is still needed.
"""

import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ocrlib  # noqa: E402
import project_config as cfg  # noqa: E402

FIGURE_TYPES = ("image", "chart", "table")


def main():
    if len(sys.argv) > 1:
        print(__doc__)
        sys.exit(0 if sys.argv[1] in ("-h", "--help") else 1)
    pages, _ = ocrlib.load_ocr()
    n = 0
    for p in pages:
        for b in p.blocks:
            if b.type not in FIGURE_TYPES:
                continue
            n += 1
            files = re.findall(r"\[(?:image|chart|table): ([^\]]*)\]", b.content)
            status = []
            for f in files:
                if not f:
                    continue
                ok = cfg.OCR_IMAGE_DIR and os.path.exists(os.path.join(cfg.OCR_IMAGE_DIR, f))
                status.append(f"{f} ({'found' if ok else 'NOT in ' + str(cfg.OCR_IMAGE_DIR)})")
            caption = re.sub(r"\[(?:image|chart|table): [^\]]*\]|<\w+>", "", b.content)
            caption = " ".join(caption.split())
            print(f"page_idx {p.idx:3d}  [{b.index}] {b.type:5s} "
                  f"[{', '.join(f'{v:.0f}' for v in b.bbox)}]  "
                  f"{'; '.join(status) or '(no exported crop)'}"
                  + (f"\n      text: {caption[:200]}" if caption else ""))
    print(f"\n{n} figure-like blocks. Sketches inside text blocks are NOT listed; check the page images.")


if __name__ == "__main__":
    main()
