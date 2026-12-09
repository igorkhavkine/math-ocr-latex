<!--
TEMPLATE for kb/failure-modes.md (math-ocr-latex skill).
INIT: paste the engine's "Known failure modes" list (e.g. from
references/ocr-engines/mineru.md §6) and the engine-independent list from
references/ocr-engines/README.md into "Known failure modes", adapted to this
project's script names. Add patterns already seen during the survey to the
table. Delete this comment.
-->

# OCR failure modes — {{DOCUMENT_SHORT_TITLE}} ({{ENGINE}} {{VERSION}})

**Structural** failures of the OCR: content missing, misplaced,
mis-typed, or invented. They are dangerous because the OCR data often
shows no sign of them. The page loop catches them in stages: `@drafter`
marks gaps and empty or mistyped blocks (`% DROPOUT`) from the
`list_boxes.py` flags; `@checker` reads those places and the page's ends on
the scan; `@rereader` gives a page an independent reading on escalation.
Symbol-level misreadings go in `ocr-artifacts.md`.

Keep this file to **patterns**. Individual occurrences go in the page
table's remarks; here a pattern only gets its "seen on" list extended,
which keeps the first three or so occurrences plus a count
("012, 047, 103 … (9×)").

## Known failure modes

{{ENGINE_FAILURE_MODES}}

## Patterns seen in this document

One row per pattern (a known mode, or one specific to this document).
Extend "seen on" rather than adding rows; keep it to a few page_idx and a
count once it is long. "Caught by" shows which check is earning its keep: if
a check keeps missing things, tighten §7.

| Pattern | Recognize | Resolve | Caught by | Seen on (page_idx) |
|---|---|---|---|---|
