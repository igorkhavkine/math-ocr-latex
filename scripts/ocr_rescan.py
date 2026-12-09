"""Re-OCR a region of one page with the project's OCR service, as extra
evidence for a doubtful spot (a DROPOUT range, an empty or mistyped
block, dense math where the OCR and the reading disagree).

Usage:
    python3 scripts/ocr_rescan.py <page_idx> --box X0 Y0 X1 Y1 [--pad PT] [--tag a]
    python3 scripts/ocr_rescan.py <page_idx> --strip K/N [--tag a]
    python3 scripts/ocr_rescan.py <page_idx> --show <tag>

  --box      region in page coordinates (PDF points, origin top-left, as in
             list_boxes.py); --pad extends it (default 5 pt)
  --strip    horizontal strip K of N (15% overlap, as crop_page.py)
  --tag      suffix of the rescan directory (default: next free letter)
  --show     print an existing rescan again, without running anything
  --force    run even if the page already has RESCAN_CAP_PER_PAGE rescans

Crops the page image at native resolution, sends the crop to OCR_SERVICE
(project_config.py; a remote service only with UPLOAD_CONFIRMED set), and
files everything under <OCR_RUN_DIR>/reruns/pNNN<tag>/: input.png,
meta.json (page, box, service, settings, date), the raw result archive,
middle.json, result.md. Prints the result's blocks with bboxes in **page**
coordinates, for comparison with list_boxes.py and the scan.

A rescan is evidence, not a replacement for the primary OCR: the scan
decides. Never rescan a whole document for one doubtful block.
"""

import argparse
import datetime
import glob
import json
import os
import string
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ocrlib  # noqa: E402
import ocrservice  # noqa: E402
import project_config as cfg  # noqa: E402


def rerun_dirs(idx):
    return sorted(glob.glob(os.path.join(cfg.OCR_RUN_DIR, "reruns", f"p{idx:03d}*")))


def show(rerun_dir):
    meta, blocks = ocrlib.load_rerun(rerun_dir)
    x0, y0, x1, y1 = meta["box"]
    print(f"=== rescan {rerun_dir}: page_idx {meta['page_idx']}, box {x0:.0f},{y0:.0f}-{x1:.0f},{y1:.0f} pt, "
          f"{meta['service']} ({meta.get('backend')} {meta.get('version')}), {meta['date']}")
    if not blocks:
        print("(no blocks)")
    for b in blocks:
        bx0, by0, bx1, by1 = b.bbox
        print(f"[{b.index}] {b.type} y={by0:.0f}-{by1:.0f} x={bx0:.0f}-{bx1:.0f}")
        for line in (b.content or "(empty)").splitlines():
            print("    " + line)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("page_idx", type=int)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--box", nargs=4, type=float, metavar=("X0", "Y0", "X1", "Y1"))
    g.add_argument("--strip", metavar="K/N")
    g.add_argument("--show", metavar="TAG")
    ap.add_argument("--pad", type=float, default=5.0)
    ap.add_argument("--tag")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    idx = a.page_idx

    if a.show is not None:
        show(os.path.join(cfg.OCR_RUN_DIR, "reruns", f"p{idx:03d}{a.show}"))
        return

    existing = rerun_dirs(idx)
    if len(existing) >= cfg.RESCAN_CAP_PER_PAGE and not a.force:
        sys.exit(f"page_idx {idx} already has {len(existing)} rescans (cap {cfg.RESCAN_CAP_PER_PAGE}); "
                 "read the scan instead, or use --force if there is a reason.")
    service = ocrservice.check_allowed()

    pages, _ = ocrlib.load_ocr()
    page = ocrlib.get_page(pages, idx)
    pw, ph = page.size
    if a.box:
        x0, y0, x1, y1 = a.box
        if x1 <= x0 or y1 <= y0:
            ap.error("need X0 < X1 and Y0 < Y1")
        x0, y0, x1, y1 = max(0, x0 - a.pad), max(0, y0 - a.pad), min(pw, x1 + a.pad), min(ph, y1 + a.pad)
    else:
        try:
            k, n = (int(v) for v in a.strip.split("/"))
            assert 1 <= k <= n
        except (ValueError, AssertionError):
            ap.error("--strip needs K/N with 1 <= K <= N")
        overlap = 0.15
        h = ph / (n - (n - 1) * overlap)
        y0 = (k - 1) * h * (1 - overlap)
        x0, y1, x1 = 0.0, min(ph, y0 + h), pw

    tag = a.tag
    if tag is None:
        used = {os.path.basename(d)[4:] for d in existing}
        tag = next(c for c in string.ascii_lowercase if c not in used)
    out_dir = os.path.join(cfg.OCR_RUN_DIR, "reruns", f"p{idx:03d}{tag}")
    if os.path.exists(out_dir):
        sys.exit(f"{out_dir} exists; choose another --tag")
    os.makedirs(out_dir)

    img_path = ocrlib.page_image_path(idx)
    with Image.open(img_path) as im:
        sx, sy = ocrlib.scale_for(page, im.size)
        crop = im.crop((round(x0 * sx), round(y0 * sy), round(x1 * sx), round(y1 * sy)))
        if crop.mode in ("1", "P"):
            crop = crop.convert("L")
        input_png = os.path.join(out_dir, "input.png")
        crop.save(input_png)

    meta = {"page_idx": idx, "box": [x0, y0, x1, y1], "scale_px_per_pt": [sx, sy],
            "page_image": img_path, "service": service, "settings": getattr(cfg, "OCR_SETTINGS", {}),
            "date": datetime.date.today().isoformat(), "format": "mineru-middle"}
    meta_path = os.path.join(out_dir, "meta.json")
    with open(meta_path, "w") as f:  # written first, so a failed run is still documented
        json.dump(meta, f, indent=1)
    result = ocrservice.run(input_png, out_dir, f"p{idx:03d}{tag}")
    meta.update(backend=result.get("backend"), version=result.get("version"))
    with open(meta_path, "w") as f:
        json.dump(meta, f, indent=1)
    show(out_dir)


if __name__ == "__main__":
    main()
