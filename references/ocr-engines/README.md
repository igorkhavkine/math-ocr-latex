# OCR engine notes

One file per initial-OCR engine. Each file must cover the same topics, so
that initialization (SKILL.md step 2) and the `TODO.md` template can
treat engines interchangeably:

1. **Obtaining output**: the ways the user may have produced it (web app,
   demo, CLI, API), and what each produces (file names, archive layout).
   If the project can run the engine itself (`../initial-ocr.md`), a
   **"Running it"** subsection: local install and requirements, web-API
   authentication and protocol, settings, limits, hosts to allowlist, and
   whether it accepts single images or crops (for rescans).
2. **Recognizing it**: file-name patterns and format fingerprints, so
   existing output in a directory can be identified.
3. **Unpacking layout**: where each file goes in the project
   (convention: `ocr/<engine>/…`), and which file is the **primary**
   source for the page loop.
4. **Data model**: how to get, per page: an ordered list of blocks with
   type, bounding box (and its coordinate system), and text/LaTeX
   content. Also: where figures, headers/footers, footnotes, and
   bibliography entries end up.
5. **Coordinate mapping**: how a block's bbox maps to page-image pixels
   (needed by `crop_box.py`).
6. **Known failure modes**: what to watch for in the page loop, written
   so it can be copied into the project's `kb/failure-modes.md`.
7. **Targeted re-runs**: how to re-OCR a single page or region, and how
   to file the result.
8. **Script adaptation notes**: what `inspect_ocr.py`, `list_boxes.py`,
   and `list_image_blocks.py` need for this engine.

Available:

- `mineru.md`: MinerU (mineru.net web app and API, Hugging Face /
  ModelScope Gradio demo, local `mineru-kit` CLI). Has "Running it".

Planned / known secondary engines (no file yet): dots.ocr (Markdown,
whole-document; useful for cross-checking), olmOCR (HTML+KaTeX), Mathpix,
Nougat, TeleOCR, LlamaParse. If the user's initial OCR comes from one of
these, follow the topic list above. Ask the user how it was produced,
inspect the files, and write the equivalent notes directly into the
project's `TODO.md` (and, if worthwhile, into a new file here).

## Engine-independent failure modes

Copy these into the project's `kb/failure-modes.md` together with the
engine's own list:

- **Printed equation tags in the left margin are missing** from the OCR:
  the tag sits outside the block's bbox. *Detect:* a display whose block
  starts further right than the untagged displays on the same page;
  `@checker` looks at the left margin of every display on the scan.
  *Do:* add the tag from the scan.
- **Two-column pages** (indexes, some bibliographies, tables): the coverage
  gap and `ORDER?` heuristics assume one column, so they are noisy there.
  *Do:* rely on the full-page look and read each column separately.

## Inputs in several segments

Long scans sometimes arrive as several PDFs, each OCR'd separately (each
OCR output then numbers its pages from 0). Merge them at onboarding, with a
project script written for the case:

1. Establish the segment order from the content (first and last pages of
   each segment), not from the file names: names often state approximate
   page ranges only.
2. Concatenate the PDFs in that order into the one `SOURCE_PDF`
   (`pdfunite`, `qpdf --empty --pages …`, or PyMuPDF).
3. Merge the OCR outputs into one primary file with the same structure,
   renumbering `page_idx` globally; keep each page's origin (segment and
   page within it) in the merged data, and write a segments table
   (segment file, page_idx range) for §1b.
4. Merge exported figure crops into one directory (check for name clashes).
5. Keep the originals unmodified; the merged files are regenerable (list
   them in `.gitignore` if the originals are kept in the project).
6. Verify: page count of the merged PDF = merged OCR page count, and
   `verify_pages.py` plus a visual alignment check at each segment
   boundary.

## Secondary sources

Any engine's output can also serve as a **secondary source**: a second
transcription that is consulted, but not trusted on its own, wherever
the primary is doubtful or missing a block. Secondary sources are listed
in the TODO set's §1b "Inputs". `@checker` must consult them for
**every** page, not only when it seems needed. A recorded lesson: a secondary
whole-document pass was available but silently skipped, and it would
have recovered a block the primary dropped.
