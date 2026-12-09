"""Run the project's OCR service on the whole scan (the initial OCR pass),
or on a page range of it (for documents above the service's page limit).

Usage:
    python3 scripts/ocr_submit.py [--pages A-B] [--name RUN] [--dry-run]

  --pages A-B  page_idx range (0-based, inclusive); default: all pages
  --name RUN   result directory under OCR_RUN_DIR (default "full", or
               "pages_AAA-BBB" with --pages)
  --dry-run    print what would be sent where, and stop

Uses OCR_SERVICE and OCR_SETTINGS from project_config.py; a remote service
only with UPLOAD_CONFIRMED set (the user agreed to send this document to
it). Writes <OCR_RUN_DIR>/<RUN>/: the raw result archive (keep it
unmodified), middle.json, result.md, images/. Prints the paths, the
engine's backend and version, and the page count found, for §1b; then set
OCR_PRIMARY (and OCR_IMAGE_DIR) in project_config.py, or merge the ranges
first ("Inputs in several segments").
"""

import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ocrlib  # noqa: E402
import ocrservice  # noqa: E402
import project_config as cfg  # noqa: E402


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pages", metavar="A-B")
    ap.add_argument("--name")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()

    n_pages = len(ocrlib.pdf_page_sizes(cfg.SOURCE_PDF))
    page_range = None
    if a.pages:
        try:
            first, last = (int(v) for v in a.pages.split("-"))
            assert 0 <= first <= last < n_pages
        except (ValueError, AssertionError):
            ap.error(f"--pages needs A-B with 0 <= A <= B < {n_pages}")
        page_range = f"{first + 1}-{last + 1}"  # services count PDF pages from 1
    name = a.name or (f"pages_{first:03d}-{last:03d}" if a.pages else "full")
    out_dir = os.path.join(cfg.OCR_RUN_DIR, name)

    service = ocrservice.check_allowed()
    print(f"{cfg.SOURCE_PDF} ({n_pages} pages; sending {'pages ' + page_range if page_range else 'all'}) "
          f"→ {service}, settings {json.dumps(getattr(cfg, 'OCR_SETTINGS', {}))} → {out_dir}/")
    if a.dry_run:
        return
    if os.path.exists(out_dir) and os.listdir(out_dir):
        sys.exit(f"{out_dir} exists and is not empty; choose another --name")

    result = ocrservice.run(cfg.SOURCE_PDF, out_dir, name, page_range)
    with open(result["middle"]) as f:
        got = len(json.load(f).get("pdf_info", []))
    print(f"middle JSON: {result['middle']} ({got} pages; backend {result.get('backend')}, "
          f"version {result.get('version')})")
    print(f"Markdown:    {result.get('md')}")
    print(f"archive:     {result.get('archive')}")


if __name__ == "__main__":
    main()
