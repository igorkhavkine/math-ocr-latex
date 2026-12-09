# Step 3 — Page images

Every later stage looks at the scan through `page_images/pg-NNN.<ext>`
(NNN = 0-based `page_idx`, zero-padded to 3 digits), one file per PDF
page. Wrong alignment here silently corrupts everything downstream. A
subagent shown the wrong image will "transcribe" a duplicate of an
earlier page and not complain. So verify every time.

## Extraction

Run **`python3 scripts/extract_pages.py`**, then
**`python3 scripts/verify_pages.py`**. The extraction script handles the
known pitfalls below. They are listed here so its decisions can be
checked, and so the script can be reimplemented correctly if poppler
is unavailable.

Principle: take each page's **embedded scan image as stored**
(`pdfimages -all`, no re-encoding), the closest copy of the original
scan, at its **native resolution**. Rasterizing (`pdftoppm`) is a
fallback; then rasterize at least at the scan's own resolution
(`pdfimages -list` shows it), never below. Later stages read details on
crops of these images, and a crop can't recover resolution the image
doesn't have (magnifying only interpolates pixels), so there is no zoom
option in the crop scripts.

1. **One image per page, chosen from `pdfimages -list`.** Use the `page`
   column, not the sequential file numbering of a whole-document dump.
2. **Duplicated or extra images.** A page may embed its scan image several
   times (same object ID), or carry extra images (stamps, overlays,
   masks). In a sequential dump, every `pg-NNN` after the first such
   page silently drifts out of sync with the page index. A subagent
   shown the wrong image transcribes a duplicate of the previous page
   without complaint. The script takes the largest `image`-type entry per
   page and ignores masks and stencils.
3. **Encodings viewers can't open.** CCITT G4 fax (bilevel scans of
   typewritten pages), JBIG2, and JPEG2000 come out of `pdfimages -all` as
   raw streams (e.g. `.ccitt` + `.params`). `pdfimages -png` decodes all
   of them losslessly, so no `fax2tiff`/`jbig2dec` step is needed.
   JPEG and PNG are kept as stored.
4. **Pages without a full-page scan** (born-digital pages, scans split
   into strips, a cover added later): the script rasterizes the page
   with `pdftoppm -r 300 -png` when the largest image's aspect ratio
   differs from the page's by more than 3%. It reports which pages were
   rasterized. Record them in `TODO.md`.
5. **Mixed resolutions, rotation.** `verify_pages.py` reports the
   geometry per group of pages and warns if x and y scales disagree. A
   rotated page (`/Rotate`) shows up this way. MinerU's bboxes are given in
   the displayed orientation, so rotate the image to match.

Without poppler: PyMuPDF (`page.get_images()`, `doc.extract_image(xref)`
for stored streams; `page.get_pixmap(dpi=300)` for rasterizing) can do
the same steps. Reimplement `extract_pages.py` with the same output
convention (see `scripts.md`).

## Verification (always)

- File count == PDF page count == OCR page count (`len(pdf_info)`).
- No duplicate hashes, unless the pages really are identical (e.g. blank
  pages; confirm visually).
- **Spot-check alignment visually.** View a page early, in the middle,
  and at the end, and compare with the OCR's text for that `page_idx`
  (the first heading or the page number in `discarded_blocks`).
- Record in the TODO set's §1b → "Page geometry": page count, PDF page size(s) in
  points, image size(s) in pixels, scale factor(s) px/pt, image format,
  extraction method, and any pages that needed special handling (e.g.
  blank pages stored in a different format).

## Printed page numbers

Scanned documents rarely start at printed page 1 (journal offprints,
front matter). Build a `page_idx → printed page` map from the page-number
blocks (MinerU: `discarded_blocks` of type `page_number`) or by looking.
Record it in `scripts/project_config.py` (`ARABIC_START`, `ROMAN_START`,
`PRINTED_OVERRIDES`): `gen_page_table.py` fills the page table's printed
column from it, and the page markers carry it. Check it against the OCR's
page-number blocks at a few places across the document (misprints and
unnumbered plates show up as `PRINTED_OVERRIDES`). Use `page_idx`
consistently in scripts and markers; use the printed page only in
human-facing places (page table, markers, notes).

## Scans in several segments

If the scan and its OCR arrived as several files, merge them first; the
procedure is in `ocr-engines/README.md` → "Inputs in several segments".
