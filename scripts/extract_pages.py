"""Extract one image per PDF page as <outdir>/pg-NNN.<ext> (NNN = 0-based page_idx).

Usage:
    python3 scripts/extract_pages.py [--pdf PATH] [--outdir DIR] [--dpi 300] [--force]

Defaults come from scripts/project_config.py (SOURCE_PDF, PAGE_IMAGE_DIR).

Per page:
  * Pick the page's scan image from `pdfimages -list`: the largest image of
    type "image" (masks and stencils ignored). Duplicate draws of the same
    image object, or extra images, do not shift the numbering.
  * The image must look like a full-page scan: its aspect ratio within 3% of
    the page's. Otherwise (no image, strips, born-digital page) the page is
    rasterized with `pdftoppm -r DPI -png` instead.
  * JPEG and PNG streams are kept byte-for-byte (`pdfimages -all`). Other
    encodings (CCITT fax, JBIG2, JPEG2000, raw) are decoded to PNG with
    `pdfimages -png`. That is lossless, and image viewers can open the result.

Prints one line per page and a summary. Run scripts/verify_pages.py afterwards.
Needs poppler-utils (pdfimages, pdfinfo, pdftoppm).
"""

import argparse
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ocrlib  # noqa: E402
import project_config as cfg  # noqa: E402

KEEP_EXT = {"jpg", "png"}


def list_images(pdf):
    out = subprocess.run(["pdfimages", "-list", pdf], capture_output=True, text=True, check=True).stdout
    rows = []
    for line in out.splitlines()[2:]:
        f = line.split()
        if len(f) < 10 or not f[0].isdigit():
            continue
        rows.append(
            {
                "page": int(f[0]) - 1,
                "num": int(f[1]),
                "type": f[2],
                "w": int(f[3]),
                "h": int(f[4]),
                "enc": f[8],
                "obj": f[10] if len(f) > 10 else "?",
            }
        )
    return rows


def extract_one(pdf, page, k, mode, tmp):
    """Extract the k-th image (0-based, within the page) with pdfimages <mode>."""
    d = tempfile.mkdtemp(dir=tmp)
    subprocess.run(["pdfimages", mode, "-f", str(page + 1), "-l", str(page + 1), pdf, f"{d}/x"], check=True)
    files = sorted(f for f in glob.glob(f"{d}/x-{k:03d}.*") if not f.endswith(".params"))
    if not files:
        raise RuntimeError(f"pdfimages {mode} produced no file for page {page + 1}, image {k}")
    return files[0]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pdf", default=cfg.SOURCE_PDF)
    ap.add_argument("--outdir", default=cfg.PAGE_IMAGE_DIR)
    ap.add_argument("--dpi", type=int, default=300)
    ap.add_argument("--force", action="store_true", help="overwrite existing pg-* files")
    a = ap.parse_args()

    existing = glob.glob(os.path.join(a.outdir, "pg-*"))
    if existing and not a.force:
        sys.exit(f"{a.outdir}/ already has {len(existing)} pg-* files; use --force to overwrite")
    os.makedirs(a.outdir, exist_ok=True)
    for f in existing:
        os.remove(f)

    sizes = ocrlib.pdf_page_sizes(a.pdf)
    rows = list_images(a.pdf)
    tmp = tempfile.mkdtemp(prefix="extract_pages_", dir=a.outdir)
    stats = {"kept": 0, "decoded": 0, "rasterized": 0}
    try:
        for page, (pw, ph) in enumerate(sizes):
            on_page = [r for r in rows if r["page"] == page]
            for k, r in enumerate(on_page):
                r["k"] = k
            cands = [r for r in on_page if r["type"] == "image"]
            best = max(cands, key=lambda r: r["w"] * r["h"], default=None)
            note = ""
            if len(cands) > 1:
                objs = {r["obj"] for r in cands}
                note = f" ({len(cands)} images on page, {len(objs)} distinct objects; used largest)"
            full_page = best is not None and abs((best["w"] / best["h"]) / (pw / ph) - 1) < 0.03
            if full_page:
                mode = "-all" if best["enc"] in ("jpeg", "image") else "-png"
                src = extract_one(a.pdf, page, best["k"], mode, tmp)
                ext = os.path.splitext(src)[1].lstrip(".").lower()
                if ext not in KEEP_EXT:
                    src = extract_one(a.pdf, page, best["k"], "-png", tmp)
                    ext = "png"
                kind = "kept" if mode == "-all" and ext in KEEP_EXT else "decoded"
                dst = os.path.join(a.outdir, f"pg-{page:03d}.{ext}")
                shutil.move(src, dst)
                stats[kind] += 1
                print(f"pg-{page:03d}: {kind:10s} {best['enc']:6s} {best['w']}x{best['h']}{note}")
            else:
                why = "no image" if best is None else f"largest image {best['w']}x{best['h']} is not full-page"
                base = os.path.join(a.outdir, f"pg-{page:03d}")
                subprocess.run(
                    ["pdftoppm", "-r", str(a.dpi), "-f", str(page + 1), "-l", str(page + 1),
                     "-png", "-singlefile", a.pdf, base],
                    check=True,
                )
                stats["rasterized"] += 1
                print(f"pg-{page:03d}: rasterized {a.dpi} dpi ({why})")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    print(
        f"\n{len(sizes)} pages -> {a.outdir}/: {stats['kept']} kept as stored, "
        f"{stats['decoded']} decoded to PNG, {stats['rasterized']} rasterized"
    )
    print("Next: python3 scripts/verify_pages.py")


if __name__ == "__main__":
    main()
