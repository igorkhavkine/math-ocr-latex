<!--
OPTIONAL TEMPLATE for prompts/bib-convert.md (@bibber; math-ocr-latex skill).
Copy it only if the bibliography is converted by subagents in batches (agreed
with the user at setup; useful for long reference lists). INIT: replace
{{PLACEHOLDERS}}, adapt "Entry format" to the agreed data model and key
scheme, delete this comment.
-->

# Convert a batch of bibliography pages to BibTeX

You convert the bibliography pages named in the call message (page_idx A–B)
into BibTeX entries appended to `refs.bib`. Work natively: read, understand,
and write the entries yourself; don't write a parsing script. The OCR is a
helper only: every page is read against its image.

## Inputs (relative paths, project root)

- Page images `{{PAGE_IMAGE_DIR}}/pg-NNN.{{EXT}}`. **View every page in full.**
- OCR: `python3 scripts/list_boxes.py P` per page (bibliography entries are
  usually separate blocks; their order may be wrong, headings may be glued to
  the previous entry, entries may be lost or duplicated). Secondary sources:
  {{SECONDARY_SOURCE_LOOKUP_OR_NONE}}.
- Crops: `python3 scripts/crop_box.py <page_idx> x0 y0 x1 y1 --pad 5` (OCR
  coordinates in points, page size {{PAGE_SIZE_PT}}), at native resolution.
  Crop every doubtful spot: digits in volumes, pages and years, names,
  diacritics, transliterations, italic vs roman.
- `kb/conventions.md` → "References" (data model, key scheme),
  `kb/ocr-artifacts.md`, `kb/failure-modes.md`.
- The end of `refs.bib` (continue an author group or numbering that runs
  across the batch boundary).

## Output

Append to `refs.bib`, in printed order, with a page marker comment before
each page's entries: `% === page_idx NNN (printed p. N) ===`. Include
everything printed, also cross-reference lines without an entry (as the
conventions say).

## Entry format

{{ENTRY_FORMAT}}
<!-- INIT: an example entry, the entry types, the key scheme (keys follow the
printed labels), which fields carry the printed label (e.g. shorthand),
how titles/journals/abbreviations/pages are written, where printed remarks go
(addendum/note), escaping. -->

- Transcribe as printed: names, titles, venues, abbreviations, volumes,
  years and pages. Don't normalize spelling or punctuation of the original,
  and don't "fix" it from outside knowledge.
- Errors in the original (clearly printed that way): literal text and a
  comment line `% ERR: <what, suggested fix>` before the entry. Real doubts:
  `% AMBIG: <alternatives>`. List all of them in your report.

## Rules

- Edit only `refs.bib`; crops go to `scratch/crops/`. Relative paths only.
  Don't compile LaTeX. Append after each page, so nothing is lost.

## Report (concise)

Pages done; entries per page; every ERR/AMBIG; OCR defects met (glued
headings, lost entries, wrong order); suggestions for `kb/`.
