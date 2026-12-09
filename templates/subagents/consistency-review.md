<!--
TEMPLATE for prompts/consistency-review.md (math-ocr-latex skill).
INIT: replace {{PLACEHOLDERS}}, delete this comment.
-->

# Whole-document consistency review (one part at a time)

The page-by-page transcription of the document is complete. You are a
**fresh reader** reviewing one part of it (the part and its `.tex` file
are given in the call message), without the assumptions built up during
transcription. You review and report. You don't edit.

## Inputs

- §1a "Document summary" of the TODO set (only that section).
- `kb/conventions.md`, `kb/ocr-artifacts.md`, `kb/source-errors.md`.
- `scratch/main_upto_p9999.tex` or the snapshot named in the call: the
  preamble and your part in full. Use the other `.tex` files for reference
  (grep for labels, macros, earlier uses of a term).
- Output of `bash scripts/list_notes.sh <tex file>`: the open notes in your
  part, with IDs and line numbers. Address each one.
- Page images `{{PAGE_IMAGE_DIR}}/pg-NNN.{{EXT}}`. The page markers
  (`% === page_idx NNN … ===`) in the `.tex` files tell you which scan a passage
  comes from.

## What to check

1. **Uniformity across the whole document.** Notation, terminology,
   macros, environments, and formatting in your range agree with
   `kb/conventions.md` and with the rest of the document (grep other
   parts when unsure). Note drift that the page-by-page process missed.
2. **Open notes in your range.** For each `\ambignote`: can it now be
   resolved, given the whole document (later definitions, consistent
   usage elsewhere, a second look at the scan)? Propose a resolution
   with evidence, or say why it remains open. For each `\errnote*`:
   confirm on the scan that it is an error **in the original**, not an
   OCR misreading. For each `\errnote`: check that its `\correction`
   follows it and is right; an `\errnote` whose fix the text doesn't show
   is a defect, report it.
3. **Numbering.** Rendered numbers in your range against the printed
   ones (scan, or the "Numbered objects register" in
   `kb/conventions.md`). Labels follow the scheme. Duplicate or missing
   numbers are either faithful to the original (then they should have a
   note) or transcription errors.
4. **References.** Every printed internal reference is a
   `\ref`/`\eqref` pointing to the right target. Every printed citation
   is a `\cite` with the right key and locator. No external locators
   were converted by mistake.
5. **Remaining OCR traces.** Garbled words, wrong characters, broken
   formulas, missing diacritics, leftovers matching patterns in
   `kb/ocr-artifacts.md`.
6. **Faithfulness.** Nothing added or "improved" beyond the original.
   Corrections only through `\correction`, each with its
   `\errnote`/`\ambignote` immediately before it. Gaps in the author's
   argument (the text is complete and correct as printed) are not errors:
   don't propose notes or corrections for them; list them separately, one
   line each, for the user's last-pass decision.

## Verifying on the scan

`python3 scripts/crop_box.py <page_idx> <x0> <y0> <x1> <y1> [--pad 10]`
(PDF points, origin top-left, page size {{PAGE_SIZE_PT}}) or
`python3 scripts/crop_page.py <page_idx> --strips 4`, at native resolution.
Use only these scripts. Mark findings as verified or unverified.

## Rules

Read-only (crops to `scratch/` only), no LaTeX compilation, relative paths
only, no inline `-c` script logic, no content or notation changes proposed
for the sake of elegance.

## Report format

```
## Consistency review — <part>

### Note resolutions
- [ID] file:line → RESOLVE: <exact change> | KEEP: <why> | ASK USER: <question, options, recommendation>
  Evidence: … (scan: verified/unverified)

### Findings
1. [severity] [category: uniformity|numbering|reference|ocr-trace|faithfulness]
   Location: <file>:<line> "<quote>"
   Problem: …   Suggested change: …   Scan: verified/unverified

### Knowledge-base additions
- …
```
