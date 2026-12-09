"""Verify page images against the PDF and the primary OCR output.

Usage:
    python3 scripts/verify_pages.py [--pdf PATH] [--outdir DIR] [--no-ocr]

Checks:
  * exactly one pg-NNN.* per PDF page, numbered 0..N-1 without gaps;
  * page count of the PDF == page count of the OCR output;
  * no two page images with identical content (duplicates mean the page
    numbering drifted; confirm visually if the pages really are identical,
    e.g. blank pages);
  * per page: image size, pixel scale (px/pt) against the OCR page size,
    and agreement of the x and y scales (catches misaligned or rotated images).

Prints a geometry summary for TODO.md. Exits with status 1 if any check fails.
Finally, ALWAYS also view a few pages and compare them with the OCR text for
that page_idx. This script cannot check that the content matches.
"""

import argparse
import collections
import glob
import hashlib
import os
import re
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ocrlib  # noqa: E402
import project_config as cfg  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pdf", default=cfg.SOURCE_PDF)
    ap.add_argument("--outdir", default=cfg.PAGE_IMAGE_DIR)
    ap.add_argument("--no-ocr", action="store_true", help="skip comparisons with the OCR output")
    a = ap.parse_args()

    problems = []
    pdf_sizes = ocrlib.pdf_page_sizes(a.pdf)
    n = len(pdf_sizes)

    files = sorted(glob.glob(os.path.join(a.outdir, "pg-*.*")))
    files = [f for f in files if re.fullmatch(r"pg-\d{3}\.\w+", os.path.basename(f))]
    idxs = [int(os.path.basename(f)[3:6]) for f in files]
    if sorted(idxs) != list(range(n)):
        dup = [i for i, c in collections.Counter(idxs).items() if c > 1]
        missing = sorted(set(range(n)) - set(idxs))
        extra = sorted(set(idxs) - set(range(n)))
        problems.append(
            f"page images do not match PDF pages 0..{n - 1}: {len(files)} files; "
            f"missing {missing}, extra {extra}, multiple files for {dup}"
        )

    pages = None
    if not a.no_ocr:
        pages, _ = ocrlib.load_ocr()
        if len(pages) != n:
            problems.append(f"OCR has {len(pages)} pages, PDF has {n}")

    hashes = collections.defaultdict(list)
    geometry = collections.Counter()
    for f, i in zip(files, idxs):
        with Image.open(f) as im:
            # hash decoded pixels: the same scan stored twice may differ in bytes
            pix = hashlib.md5(im.tobytes()).hexdigest()
            size = im.size
            mode = im.mode
        hashes[pix].append(i)
        ext = os.path.splitext(f)[1]
        if pages is not None and i < len(pages):
            page = pages[i]
            sx = size[0] / page.size[0]
            sy = size[1] / page.size[1]
            if abs(sx - sy) / max(sx, sy) > 0.02:
                problems.append(f"pg-{i:03d}: x/y scale mismatch {sx:.3f} vs {sy:.3f} px/pt")
            geometry[(tuple(round(v, 2) for v in page.size), size, round(sx, 3), ext, mode)] += 1
        else:
            geometry[(tuple(round(v, 2) for v in pdf_sizes[i]) if i < n else None, size, None, ext, mode)] += 1

    for pix, lst in hashes.items():
        if len(lst) > 1:
            problems.append(f"identical page images: {['pg-%03d' % i for i in lst]}")

    print("Geometry (OCR/PDF page size pt, image px, scale px/pt, format, mode: count):")
    for (psize, isize, scale, ext, mode), c in sorted(geometry.items(), key=lambda kv: -kv[1]):
        print(f"  {psize} pt, {isize[0]}x{isize[1]} px, {scale} px/pt, {ext}, {mode}: {c} pages")
    if len(geometry) > 1:
        print("  NOTE: geometry is not uniform; record the per-page differences in TODO.md")

    if problems:
        print("\nPROBLEMS:")
        for p in problems:
            print("  - " + p)
        sys.exit(1)
    print(f"\nOK: {n} pages, one image each, no duplicates" + ("" if a.no_ocr else ", OCR page count matches"))
    print("Now view a few pages (start, middle, end) and compare with the OCR text for that page_idx.")


if __name__ == "__main__":
    main()
