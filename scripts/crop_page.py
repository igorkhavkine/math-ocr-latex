"""Cut a page image into overlapping horizontal strips for close reading.

Usage:
    python3 scripts/crop_page.py <page_idx> [--strips N] [--overlap F] [--margin PT]

  --strips N   number of strips (default 4)
  --overlap F  fraction of a strip's height shared with the next (default 0.15),
               so that no text line is only ever seen cut in half
  --margin PT  trim this many points from the left/right page edges (default 0)

Writes scratch/crops/pNNN_strip_K_of_N.png. For each strip, prints its
y-range in OCR coordinates (PDF points), so positions found in a strip can
be passed to crop_box.py.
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
    ap.add_argument("--strips", type=int, default=4)
    ap.add_argument("--overlap", type=float, default=0.15)
    ap.add_argument("--margin", type=float, default=0.0)
    a = ap.parse_args()
    if a.strips < 1 or not 0 <= a.overlap < 1:
        ap.error("need --strips >= 1 and 0 <= --overlap < 1")

    pages, _ = ocrlib.load_ocr()
    page = ocrlib.get_page(pages, a.page_idx)
    img_path = ocrlib.page_image_path(a.page_idx)
    pw, ph = page.size
    # strip height h with overlap: N*h - (N-1)*overlap*h = ph
    h = ph / (a.strips - (a.strips - 1) * a.overlap)
    step = h * (1 - a.overlap)

    with Image.open(img_path) as im:
        sx, sy = ocrlib.scale_for(page, im.size)
        for k in range(a.strips):
            y0 = k * step
            y1 = min(ph, y0 + h)
            box = (round(a.margin * sx), round(y0 * sy), round((pw - a.margin) * sx), round(y1 * sy))
            crop = im.crop(box)
            if crop.mode in ("1", "P"):
                crop = crop.convert("L")
            out = ocrlib.scratch("crops", f"p{a.page_idx:03d}_strip_{k + 1}_of_{a.strips}.png")
            crop.save(out)
            print(f"{out}  y {y0:.0f}-{y1:.0f} pt  ({crop.width}x{crop.height} px)")


if __name__ == "__main__":
    main()
