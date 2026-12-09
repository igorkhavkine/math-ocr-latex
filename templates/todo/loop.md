# §7 Page loop procedure (repeat for the next `todo` page P)

_Part of the TODO set; the section map and the reading order are in `TODO.md`._

The loop separates readers by their evidence. `@drafter` sees only the OCR
block list and marks what the OCR lost; `@checker` sees the scan and fixes the
page with same-page context; `@contexter` fixes what needs the context of the
document so far; `@rereader` gives an independent reading when `@checker`
escalates. The main session coordinates, keeps the state, and talks to the
user. It doesn't read page images or full build logs itself.

With **{{PAGES_PER_CALL}}** page(s) per call of `@drafter`, `@checker` and
`@contexter` (§1c), P below is the first page of the call. A call never
crosses the end of a part; commit points and batch ends fall on call
boundaries (their sizes are multiples of the pages per call). The order stays
strictly sequential: `@drafter` drafts the call's pages in order, then
`@checker` checks them in order (reporting per page), then `@contexter`
handles them in order, so each page sees the corrections to the previous
ones. Each page of the call gets its own fresh `page_tex.sh` extract and
`truncate_tex.sh` snapshot (steps 3–4 say who makes them), and step 5 runs
for each page. `@rereader` always works on one page.

1. **Prepare.** `python3 scripts/next_page.py` gives P, its part and `.tex`
   file. `bash scripts/truncate_tex.sh P <tex file>` (fresh).
2. **Draft** (`@drafter`, `prompts/page-transcribe.md`). Message: P (and the
   following pages of the call), the `.tex` file, the snapshot path. The
   drafter:
   - reads the end of the snapshot for what is still open (a statement,
     proof or display continued across the page boundary; a `% TEMP-CLOSE`
     to undo);
   - reads `python3 scripts/list_boxes.py P` (blocks, flags, discarded
     blocks with footnotes, uncovered ranges);
   - appends the page, starting with the page marker exactly where the
     page's text begins, assembled in printed order, with the conventions
     of `kb/` applied;
   - marks every uncovered range and every empty or mistyped block with
     `% DROPOUT page_idx P y=A-B (N pt)` at its place in the text flow, and
     never invents the missing text;
   - uses `\errnote*` (never the confirmed form) and `\ambignote` with IDs
     from `new_note_id.py`;
   - closes an environment cut off at the end of its last page with the
     `% TEMP-CLOSE` lines (§3).
3. **Check on the scan** (`@checker`, `prompts/page-check.md`), one call for
   the pages of the call: `bash scripts/page_tex.sh P > scratch/page_pPPP.tex`
   for each page, then the call. It edits the pages in order (§4.2) and
   reports per page. With an OCR service (§1b) it may
   rescan doubtful regions (`ocr_rescan.py`) as a second reading. On
   `ESCALATE`, or when the report shows many fixes (more than
   ~{{RESCAN_FIX_THRESHOLD}}): if a service is configured and the doubtful
   regions haven't been rescanned yet, have `@checker` rescan them first and
   tag the page row's remark `rescan`; if the page is still doubtful (or at
   level C), run `@rereader` (`prompts/page-reread.md`) on the page, then
   `@checker` again with "reconcile with `scratch/reread_pPPP.md`".
   `@rereader` never sees the OCR, the draft or the rescans.
4. **Check in context** (`@contexter`, `prompts/context-check.md`), one call
   for the pages of the call: fresh `truncate_tex.sh` and `page_tex.sh` for
   the first page (it regenerates them itself for the following ones), plus
   `@checker`'s reports. It handles the pages in order, edits
   them, earlier pages if needed, and `kb/` (§4.4), and reports briefly per
   page.
5. **Close the page** (main session). Read both reports. Update the page row
   (status `done`, number of open notes, a few words of remarks), run
   `python3 scripts/next_page.py --update`, correct §1a's outline if needed,
   and add the report's questions for the user to §8 (or ask right away if
   they block progress).
6. **Commit point** (every {{COMMIT_INTERVAL}} pages, §0 item 6): `@builder`
   (§4.5). Fix errors it reports (by reading the named lines; a fix that needs
   the scan goes back to `@checker`), rebuild until clean, then commit.
7. Go on with P+1.
8. **End of a batch** (§0 item 6): **notes review with the user**. List the
   batch's open notes (`bash scripts/list_notes.sh --pages A-B --kind
   'ambignote|errnote'`) and present them in one list: ID, location, the
   reading, alternatives, recommendation. At the start of the review, ask
   once whether the user has the original printed text at hand (§2, note
   stages). Apply and record the decisions (`kb/`, `kb/source-errors.md`,
   page rows); reduce the notes of approved corrections to their final
   form and set their rows to `approved`. Then the log line, the commit,
   and the report.

**Damage in the scan image.** When a reported candidate from
`kb/ocr-artifacts.md` → "Scan damage" recurs (look-alike glyph swaps from
compression, marks erased by cleaning filters, stray specks), present it to
the user once: the pattern, the pages, the evidence, and the suggested
treatment (restore silently from context, weighing the visible gap, the
grammar, the meaning of the formula, the same symbol elsewhere and the
author's conventions recorded in `kb/conventions.md`, with a
`%` comment when the change isn't obvious; an `\errnote` only for what
remains wrong after allowing for the damage). Record the decision, with its
scope and exceptions, under "Decided", and revisit the earlier notes of
that pattern at the next batch review. Don't apply an undecided candidate
as a rule.
