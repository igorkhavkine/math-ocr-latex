# Step 6 — Project scripts

The skill's `scripts/` holds reference implementations. At initialization
they are **copied into the project's `scripts/`**, configured, adapted if
needed, and tested on the project's real files. Later sessions use only
the project copies.

Tested with: Python 3.14 + Pillow 12, poppler 26.07 (pdfimages, pdfinfo,
pdftoppm), bash + awk. Tested on MinerU 3.4 middle JSON (hybrid backend)
and on `content_list.json`, with typewritten CCITT scans, JPEG scans with
duplicate image draws, and born-digital pages. `ocr_rescan.py` tested
against the mineru.net API v4 (December 2026, a crop of a synthetic page;
bboxes mapped back to within ~2 pt of the PDF's own word positions); the
`mineru-local` runner follows the MinerU 4.x docs but is untested: check
its output layout on the first run.

Copy `ocr_submit.py`, `ocr_rescan.py` and `ocrservice.py` only if the
project has an OCR service (`initial-ocr.md`); set `OCR_SERVICE`,
`OCR_TOKEN_FILE`, `OCR_SETTINGS`, `OCR_RUN_DIR` and, only after the user's
explicit agreement to the upload, `UPLOAD_CONFIRMED`. Test with
`ocr_submit.py --dry-run`; a real test run sends data, so only with that
agreement.

## Files

| File | Role |
|---|---|
| `project_config.py` | **The only file to edit at initialization**: source PDF, OCR file and format, figure-crop directory, page-image directory, scratch directory, gap threshold, suspect block types, parts, printed-page map, page-table location, build command, notes files |
| `ocrlib.py` | Shared library: loads the primary OCR into a uniform page/block model (bboxes in PDF points), finds page images, computes the per-page px/pt scale, estimates the text-line height; reads rescans with bboxes mapped back to the page (`load_rerun`). **Engine support lives here.** A new engine means a new loader, and the scripts stay unchanged. `OCR_FORMAT = "none"`: no OCR, pages from the PDF, no blocks |
| `ocrservice.py` | Shared library: runs the configured OCR service (`OCR_SERVICE`: `mineru-api`, `mineru-local`) on a PDF or image and unpacks the result (raw archive, `middle.json`, `result.md`, `images/`). **Service support lives here**: a new service is one runner function. Refuses a remote service unless `UPLOAD_CONFIRMED` is set; reads the token from `OCR_TOKEN_FILE` (outside the project) and never prints it |

## Interface (keep it stable when adapting or reimplementing)

All scripts run from the project root, take relative paths, print usage
with `--help`, and print plain text meant to be read by an agent.

| Script | Usage | Purpose | Relies on |
|---|---|---|---|
| `extract_pages.py` | `python3 scripts/extract_pages.py [--force] [--dpi 300]` | One image per page as `pg-NNN.<ext>`. Picks the largest image per page (duplicate draws can't shift the numbering), keeps JPEG/PNG streams byte-for-byte, decodes CCITT/JBIG2/JPX to PNG, and rasterizes pages without a full-page scan | `pdfimages`, `pdftoppm`, `pdfinfo` |
| `verify_pages.py` | `python3 scripts/verify_pages.py [--no-ocr]` | Count and numbering vs. the PDF and the OCR, duplicate images (pixel hash), x/y scale agreement, and a geometry summary for `TODO.md`. Exit status 1 on problems | Pillow, `pdfinfo` |
| `inspect_ocr.py` | `python3 scripts/inspect_ocr.py [--titles] [--pages]` | Engine/version, page sizes, block-type counts, pages with warning signs; `--titles` gives a first outline and the bibliography pages | — |
| `list_boxes.py` | `python3 scripts/list_boxes.py <page_idx> [--all] [--no-content]` | Blocks in the engine's reading order with type, bbox, content, and flags (`EMPTY`, `SUSPECT-TYPE`, `WHOLE-PAGE?`, `ORDER?`, `MERGE-PREV`, `LINES-DELETED`, `BOTTOM`, `BOUNDARY?`); **uncovered vertical ranges** of the text area with ready-to-run crop commands; discarded blocks (footnotes!) | — |
| `list_image_blocks.py` | `python3 scripts/list_image_blocks.py` | Figure-like blocks on all pages, with their exported crop files | — |
| `crop_box.py` | `python3 scripts/crop_box.py <page_idx> <x0> <y0> <x1> <y1> [--pad PT] [--out PATH]` | Crops a region in OCR coordinates at native resolution (no magnification: it adds no information); scale computed per page; output `scratch/crops/` | Pillow |
| `crop_page.py` | `python3 scripts/crop_page.py <page_idx> [--strips N] [--overlap F]` | Overlapping horizontal strips of a page, each with its y-range in points | Pillow |
| `ocr_submit.py` | `python3 scripts/ocr_submit.py [--pages A-B] [--name RUN] [--dry-run]` | Initial OCR pass with `OCR_SERVICE` on the whole scan or a page_idx range; results in `<OCR_RUN_DIR>/<RUN>/`; prints engine, version and page count for §1b. Only if the project has an OCR service | `ocrservice.py`, network or a local install |
| `ocr_rescan.py` | `python3 scripts/ocr_rescan.py <page_idx> (--box X0 Y0 X1 Y1 [--pad PT] \| --strip K/N \| --show TAG) [--tag T] [--force]` | Re-OCR of a crop of one page as extra evidence; files input, `meta.json` (page, box, service, settings, date) and result under `<OCR_RUN_DIR>/reruns/pNNN<tag>/`; prints the blocks in page coordinates. At most `RESCAN_CAP_PER_PAGE` per page | `ocrservice.py`, Pillow |
| `truncate_tex.sh` | `bash scripts/truncate_tex.sh <page_idx> [tex=main.tex] [top=main.tex]` | `scratch/main_upto_pNNN.tex`: everything before the page's marker (whole file if there is no marker yet). With a chapter file as `tex`: the full top-level file (preamble), a `% ##### TRUNCATED … #####` line, then the chapter cut before the page | bash, grep |
| `page_tex.sh` | `bash scripts/page_tex.sh <page_idx> [--context N] [tex ...] > scratch/page_pNNN.tex` | One page's LaTeX, from its marker to the next marker, `\end{document}` or the end of the file, preceded by N (default 15) lines of context between `% --- context ---` lines; searches `main.tex` and `chapters/*.tex` by default | bash, awk |
| `list_notes.sh` | `bash scripts/list_notes.sh [--kind K] [--pages A-B] [tex ...]` | Every `\ambignote`/`\errnote`/`\errnote*`/`\editnote`/`\correction` with file, line, page, kind and ID, and counts; commented-out lines ignored | bash, awk |
| `next_page.py` | `python3 scripts/next_page.py [--next N] [--update] [--check]` | Progress per part and the next page not done (with the file holding its row); `--update` refreshes the status block in `TODO.md`; `--check`: start-of-session checks (uncommitted changes, pages drafted but not closed, leftover `TEMP-CLOSE`/`DROPOUT`, size of the TODO set) | git (optional) |
| `gen_page_table.py` | `python3 scripts/gen_page_table.py [--part NAME \| --range A B] [--inject FILE]` | Page-table rows from the OCR: printed page from the config, titles as content, OCR warning signs as remarks; `--inject` fills `{{PAGE_ROWS}}` | — |
| `new_note_id.py` | `python3 scripts/new_note_id.py [-n N]` | Unused random three-consonant note IDs | — |
| `build_summary.py` | `python3 scripts/build_summary.py [--tag TAG] [--log-only] [--expect REGEX]` | Runs `BUILD_CMD`, keeps the full output in `scratch/build_TAG.txt`, prints ≤ 15 lines: exit code, errors with file:line and page_idx, undefined references/citations, overfull boxes. The whole job of `@builder` | latexmk |
| `notes_appendix.py` | `python3 scripts/notes_appendix.py [--check]` | Optional: Index of Transcription Notes from the notes and `kb/note-summaries.tsv`; `--check` finds notes without ID or summary and duplicate IDs | — |

Page markers in the `.tex` files (`main.tex` or the chapter files), placed
exactly where the page's text begins:

```latex
% === page_idx 007 (printed p. 8) ===
```

The configuration also describes the document's **parts** (`PARTS`: name,
page_idx range, `.tex` file), the printed-page map (`ARABIC_START`,
`ROMAN_START`, `PRINTED_OVERRIDES`), `BLANK_PAGES`, where the page table
lives (`PAGE_TABLE`: `TODO.md` or `todo/pages`), the size of `TODO.md` at
initialization (`TODO_INIT_SIZE`, for the split suggestion), and the build
command (`BUILD_CMD`). `next_page.py`, `gen_page_table.py`,
`build_summary.py` and `notes_appendix.py` read them.

Don't have scripts glob for "the" OCR file. Name it explicitly in
`project_config.py`. Globbing broke in an earlier project once targeted
re-run JSONs appeared next to the primary one.

## Notes on behaviour (for adapting)

- **Line height.** Newer MinerU backends report one "line" per block, so
  line boxes can't be used to measure line height. `ocrlib.median_line_height`
  pools single-line items (titles, headers, page numbers, the smallest
  line boxes) instead. If gap detection is too noisy or too quiet on a
  document, adjust `GAP_LINES` rather than the estimator.
- **Gaps are found by coverage, not by reading order.** The engine's
  reading order can be wrong (e.g. a mis-typed block listed first). So
  `list_boxes.py` reports vertical ranges of the usual text area that
  no block covers. Footnotes from the discarded blocks count as
  covering. Expect harmless hits on title pages and around large
  displays. A hit in running text is worth a crop.
- **Single-column assumption.** Coverage gaps and `ORDER?` assume one text
  column. For two-column layouts, compute coverage per column (split at the
  page's vertical centre line), or turn the gap report off and rely on the
  full-page look.
- **`SUSPECT_TYPES`.** Default `code`, `table`, `chart`. Remove `code` for
  documents that really contain code listings, and `table` for documents
  with real tables.
- **Page images.** `pdfimages -png` decodes CCITT fax and JBIG2 itself,
  so `fax2tiff`/`jbig2dec` aren't needed. Page images may be mixed
  `.jpg`/`.png`. Scripts find `pg-NNN.*` by globbing. Several files for
  one page is an error.

## Adapting at initialization

1. Copy all files and fill in `project_config.py`.
2. Check the OCR format against `ocrlib.LOADERS`. For another engine (or
   an unfamiliar MinerU variant), add a loader that returns the same
   model, following the engine file's "Script adaptation notes".
3. If a tool is missing, either (a) the user installs it, (b) switch to
   the fallback listed in `environment.md` (e.g. PyMuPDF instead of
   poppler in `extract_pages.py` and `ocrlib.pdf_page_sizes`), or (c)
   rewrite the script in whatever the user prefers. Keep the interface
   above unchanged, so the TODO set's procedures still work.
4. **Test every script on this project:** `extract_pages` +
   `verify_pages`; `inspect_ocr --titles`; `list_boxes` on page 0, a
   dense page, and a page `inspect_ocr` flags; `crop_box` on a known
   block, **viewing the crop** to check alignment (this catches wrong
   scale factors or misnumbered page images); `crop_page` once;
   `truncate_tex`/`page_tex`/`list_notes` on a small dummy `.tex` with two
   markers and a note (delete it afterwards); `gen_page_table` on a few
   pages (check the printed column against the scan); `new_note_id`;
   `next_page` once the page table exists; `build_summary` in the skeleton
   build.
5. List the scripts with their usage in the TODO set's §3.

New helpers written later (e.g. a one-off citation converter) also go in
`scripts/` with a `--help` text, and get added to that list.
