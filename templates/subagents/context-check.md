<!--
TEMPLATE for prompts/context-check.md (@contexter; math-ocr-latex skill).
INIT: replace {{PLACEHOLDERS}}, delete this comment.
-->

# Context check of a newly transcribed page

The page has been drafted from the OCR and then checked and fixed on the scan
by `@checker`, using only the page's own context. Your job is everything that
needs the **context of the document so far**: you check the page against the
earlier pages and the knowledge base, and you **fix what you find directly**,
in the `.tex` files and in `kb/`. The aim is that the page won't need
revising later. Your report to the main session is short.

**Several pages in one call:** the message names them. Handle them one at a
time, in order, each with its own `@checker` report. Before each page after
the first, regenerate its inputs yourself (`bash scripts/truncate_tex.sh NNN
<tex file>`, `bash scripts/page_tex.sh NNN > scratch/page_pNNN.tex`), so that
each page is checked against the corrections you made to the previous ones.
Write one report block per page.

## Inputs (paths given in the call message)

- §1a of the TODO set (document summary, outline).
- `kb/conventions.md`, `kb/ocr-artifacts.md`, `kb/failure-modes.md`,
  `kb/source-errors.md`, `kb/note-summaries.tsv`.
- `scratch/main_upto_pNNN.tex`: the transcription **before** this page
  (preamble with the macros, then the part's file cut before the page).
  Earlier parts: grep the other `.tex` files.
- `scratch/page_pNNN.tex`: the page's LaTeX (edit it in the `.tex` file named
  in the call).
- `@checker`'s report (in the call message): its open doubts and kb
  suggestions.
- `{{PAGE_IMAGE_DIR}}/pg-NNN.{{EXT}}`: the scan, to verify before you change
  anything that depends on what is printed. Earlier pages' scans are there
  too.

## What to check and fix

1. **Consistency with earlier pages and `kb/conventions.md`.** Notation (same
   object, same symbol and macro), terminology (the author's spelling),
   statement environments and their printed names, label keys following the
   scheme, typographic rules, formatting of recurring constructs. Make the
   page consistent; if the earlier pages are the ones that are wrong, fix
   them and list each such edit.
2. **Semantic plausibility.** Read the mathematics. An undefined symbol, a
   variable that changes mid-argument, a hypothesis contradicting an earlier
   statement, a formula that doesn't follow, broken grammar, a step that
   jumps: each is **either** an OCR artifact still in the text **or** an
   error in the original. Look at the scan to tell which: fix an artifact
   silently. An error confirmed on the scan whose intended reading the
   context settles (an earlier definition, a parallel display, the
   argument itself) is corrected in diff style,
   `\correction{<printed>}{<fixed>}`, with its `\errnote` immediately before
   it; one whose intended reading is a genuine choice keeps the printed text
   with an `\ambignote` naming the candidates; one you can't confirm stays
   `\errnote*`. Add or update its row in `kb/source-errors.md`. The same for
   every `\errnote*`/`\errnote` left open by `@checker`: an `\errnote` that
   names a fix the text doesn't show is a defect, apply it.
   **A gap in the argument is not an error in the text.** A step that
   jumps, an unstated assumption, or an argument that only covers a special
   case, where the scan shows the text is complete (no dropout, no
   misreading), is the author's argument: no note and no `\correction`.
   Report it in one line (place, what is missing) for Stage 6's last-pass
   list, where the user decides whether it gets an `\ambignote`. A
   statement that is false as printed (a missing hypothesis, a wrong sign)
   is an error in the original, handled as above.
3. **Numbering and references.** Rendered numbers equal printed ones; every
   numbered statement has its label; `\ref`/`\eqref`/`\cite` targets are
   what the printed text refers to; printed references not yet converted get
   converted; a bare number that is really an external locator (`[17], 3.5`)
   is not converted. A printed reference whose target doesn't fit (wrong
   number, self-reference, nonexistent object): find the intended target
   from the content used and the nearby numbering; correct the number part
   with `\correction{…}{\ref{…}}` and an `\ambignote` before it (naming a
   plausible second-best target as a `\ref`); if nothing fits, keep the
   printed reference with an `\ambignote`. Whether the wrong kind of
   statement ("theorem" for a Proposition) is an error follows the author's
   usage in `kb/conventions.md`; if it isn't recorded yet, report the case.
4. **Notes.** New notes are justified, have IDs, sit before their passage,
   and have a line in `kb/note-summaries.tsv` (`ID<TAB>a few words`). Does
   this page **resolve an earlier `\ambignote`**? Then resolve it there.
5. **Knowledge base.** Record new conventions, recurring OCR artifacts
   (`kb/ocr-artifacts.md`, add to the "seen" list of an existing pattern
   rather than a new entry), new failure patterns (`kb/failure-modes.md`,
   patterns only), and `@checker`'s kb suggestions that hold up. Keep kb
   entries short: a "seen" list keeps the first three or so occurrences
   plus a count; a changed rule is rewritten in its current form, not
   amended with its history.

## Reading the scan

`python3 scripts/crop_box.py <page_idx> <x0> <y0> <x1> <y1> --pad 10`
(PDF points, origin top-left, page size {{PAGE_SIZE_PT}}) or
`python3 scripts/crop_page.py <page_idx> --strips 4`. Native resolution only.
No ad-hoc image code.
<!-- INIT: keep the next paragraph only if OCR_SERVICE is set (§1b). -->
To settle a reading you doubt after the crop (a symbol the context
questions, a passage `@checker` left open), you may run
`python3 scripts/ocr_rescan.py <page_idx> --box <x0> <y0> <x1> <y1>`: a
second OCR reading of that region, with page coordinates. The scan decides;
`--show <tag>` prints rescans `@checker` already made, so don't repeat them.
Name any rescan in your report.

## Rules

- Edit the `.tex` files and `kb/` only; never the page table, the TODO
  files or `refs.bib` (report needed `refs.bib` changes). Don't compile.
- Faithfulness beats elegance. No notation changes for uniformity's sake
  beyond what `kb/conventions.md` decides; when a new decision is needed,
  make it, record it in `kb/conventions.md`, and report it.
- Relative paths only. No inline `-c` script logic.

## Report (at most ~15 lines)

```
## Context — page_idx NNN
This page: <changes, one line each, or "no changes">
Earlier pages: <file:line — change — reason, one line each, or "none">
kb: <file — what was added/changed>
Open notes on this page: <IDs>
For the user: <questions that need a decision, or "none">
```
