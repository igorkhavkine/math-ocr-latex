"""Crop a region of a page image, given in OCR coordinates.

Usage:
    python3 scripts/crop_box.py <page_idx> <x0> <y0> <x1> <y1> [--pad PT] [--out PATH]

Coordinates are PDF points with the origin at the top left, the same as the
bboxes printed by list_boxes.py. The px/pt scale is computed for each page
from the OCR page size and the image size, never hard-coded.

  --pad PT   extend the box by PT points on every side (default 0). Use ~10
             to check whether a line above or below a block was dropped.
  --out PATH output file (default scratch/crops/pNNN_x0_y0_x1_y1.png)

Prints the output path. View that file to read the crop. The crop keeps the
scan's native resolution: it isolates a region for close reading, and there is
deliberately no magnification option (upscaling only interpolates pixels and
adds no information). If the page images are coarser than the scan stored in
the PDF, re-extract them at native resolution instead.
"""

import argparse
import os
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ocrlib  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("page_idx", type=int)
    ap.add_argument("coords", nargs=4, type=float, metavar="X0 Y0 X1 Y1")
    ap.add_argument("--pad", type=float, default=0.0)
    ap.add_argument("--out")
    a = ap.parse_args()

    x0, y0, x1, y1 = a.coords
    if x1 <= x0 or y1 <= y0:
        ap.error("need x0 < x1 and y0 < y1")

    pages, _ = ocrlib.load_ocr()
    page = ocrlib.get_page(pages, a.page_idx)
    img_path = ocrlib.page_image_path(a.page_idx)

    with Image.open(img_path) as im:
        sx, sy = ocrlib.scale_for(page, im.size)
        box = (
            max(0, round((x0 - a.pad) * sx)),
            max(0, round((y0 - a.pad) * sy)),
            min(im.size[0], round((x1 + a.pad) * sx)),
            min(im.size[1], round((y1 + a.pad) * sy)),
        )
        crop = im.crop(box)
        if crop.mode in ("1", "P"):
            crop = crop.convert("L")  # viewers handle 8-bit greyscale better than bilevel

    out = a.out or ocrlib.scratch("crops", f"p{a.page_idx:03d}_{x0:.0f}_{y0:.0f}_{x1:.0f}_{y1:.0f}.png")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    crop.save(out)
    print(f"{out}  ({crop.width}x{crop.height} px from {img_path}, scale {sx:.3f} px/pt)")


if __name__ == "__main__":
    main()
