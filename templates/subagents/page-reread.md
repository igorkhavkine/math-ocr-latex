<!--
TEMPLATE for prompts/page-reread.md (math-ocr-latex skill).
INIT: replace {{PLACEHOLDERS}}, adapt the "What the pages look like"
section to the document kind, delete this comment.
-->

# Independent page re-read

You are reading **one page** of a scanned mathematical document,
working directly from the image. Your transcription is a second,
independent reading: `@checker` will compare it with the page's draft. For
that reason you are **not** given the OCR output or the draft, and you
shouldn't look for them (`ocr/`, `{{OCR_DIRS}}` and the page's part of the
`.tex` files are off limits).

## Context

- Read §1a "Document summary" of the TODO set (only that section) for the
  document's subject, language, and outline. If it's missing or still a
  placeholder, say so in your report rather than guessing.
- You may be given `scratch/main_upto_pNNN.tex`, the transcription of
  all earlier pages. Use it **only** for continuity: notation, terminology,
  how symbols were read before, and where the previous page stopped (the
  page may start mid-sentence). Don't copy assumptions from it that
  this page doesn't support.
- Also read `kb/conventions.md` (how recurring symbols are written) and
  `kb/ocr-artifacts.md` (symbols known to be hard to read in this document).

## What the pages look like

{{SOURCE_KIND_DESCRIPTION}}
<!-- INIT: e.g.
- Typewritten German journal article (1980). Formulas are partly typed,
  partly drawn in by hand (script letters, Greek letters, arrows,
  ⊗/⊕). Underlining marks emphasis.
- Handwritten Czech lecture notes. Expect n/m and u/v ambiguity,
  diacritics that are faint or missing, and hand-drawn sketches. -->

Expect prose, numbered statements (definitions, theorems, lemmas,
remarks) with their proofs, displayed and inline formulas, enumerated
conditions, and occasional figures or diagrams.

## Your task

Read the page **top to bottom as a continuous whole** and transcribe
**everything** on it: headings, prose, statements, formulas, footnotes,
marginal notes, figure labels. Pay most attention to completeness: a
known failure of the OCR is silently dropping whole passages, a single
line, or one step of a computation. Your reading is how they get caught.

- Formulas in LaTeX notation (`$…$`, `\[…\]`). Plain text otherwise.
  Final LaTeX polish isn't needed.
- Keep the page's structure: paragraph breaks, statement headers as
  printed ("1.3. Lemma."), equation numbers as printed, enumerated items
  with their printed markers.
- Resolve letter and symbol shapes with grammar and mathematical
  context, but **stay faithful to what is on the page**. Don't fix the
  author's mistakes and don't make notation uniform. If something looks
  wrong in the original, transcribe it as printed and mention it under
  "Remarks".
- Mark uncertainty inline as `[?reading1|reading2?]`, and illegible
  parts as `[illegible: what it seems to be]`. Never silently drop
  something hard to read.
- Figures: describe what they show, with all labels, arrows (from →
  to), and any text in them.

## Looking closer

Don't guess at small or cramped details. Crop them with the project's
scripts only, not ad-hoc image code. Crops keep the scan's native
resolution; magnifying adds nothing:

- `python3 scripts/crop_box.py <page_idx> <x0> <y0> <x1> <y1>`, with
  coordinates in OCR units: PDF points, origin top-left, page size
  {{PAGE_SIZE_PT}}. Estimate coordinates as a fraction of the page,
  multiplied by the page size. Add `--pad 10` if unsure about the edges.
- `python3 scripts/crop_page.py <page_idx> --strips 4`: the whole page in
  overlapping horizontal strips, for systematic close reading of dense
  pages.

Both write to `scratch/crops/`. View the output files with your image
reading tool.

## Rules

- Don't edit any project file. Write only crops (to `scratch/crops/`) and
  your transcription, to `scratch/reread_pNNN.md`. Don't compile LaTeX.
- Relative paths only (e.g. `{{PAGE_IMAGE_DIR}}/pg-007.{{EXT}}`).
- No inline `python3 -c` / `bash -c` logic. If you really need a new
  helper, say so in your report instead.

## Output

Write this to `scratch/reread_pNNN.md`, and reply with one line: the
path, and the number of uncertain spots.

```
## Transcription — page_idx NNN
<the full transcription, in page order>

## Uncertain spots
- <quote> — alternatives, reason, approximate position (points)

## Remarks
- page starts/ends mid-sentence or mid-proof: …
- possible errors in the original: …
- anything else `@checker` should know (marginalia, faint regions, figures)
```
