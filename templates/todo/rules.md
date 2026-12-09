# §2 Transcription rules

_Part of the TODO set; the section map and the reading order are in `TODO.md`._

Summary; details in `kb/conventions.md`.

- **Faithful transcription.** Write the original's content as coherent
  LaTeX. Add no words, change no notation, improve no arguments. Never
  invent text, not even for technical reasons (e.g. a short title to keep
  math out of a running head: use `\texorpdfstring` around the printed
  title instead).
- **Three kinds of discrepancy:**
  - *OCR/scan misreading* (the original is correct, the OCR is wrong) →
    fix silently. Log it in `kb/ocr-artifacts.md` if it recurs.
  - *Unresolved reading* → transcribe the most plausible reading and add
    `\ambignote[ID]{…}` with the alternatives and evidence.
  - *Error in the original* → **a note that names a fix applies it.** Once
    the error is confirmed (`@checker` on the scan, or `@contexter` from
    the document so far) and the intended reading is clear, correct it in
    diff style, `\correction{<printed>}{<fixed>}`, with `\errnote[ID]{…}`
    immediately before it. While it is unconfirmed, keep the printed text
    with `\errnote*[ID]{…}` (the drafting pass, which has no scan, always
    uses this form). When the intended reading is unsettled, keep the
    printed text with an `\ambignote[ID]{…}` naming the candidates. An
    `\errnote` that gives a fix while the text still shows the printed
    reading is a defect: apply the correction. Log every error in
    `kb/source-errors.md`. **Never fix silently in the loop.**
  - *Gap in the author's argument* (a step that jumps, an unstated
    assumption, a special case only; the text itself is complete and
    correct as printed) → no note, no `\correction`; one line in the
    "Last-pass items" of Stage 6 (§5), where the user decides whether it
    gets an `\ambignote`.
  - Every `\correction` has its `\errnote` or `\ambignote` immediately
    before it. Only corrections get markup: silent fixes are plain text,
    kept printed text has only its note.
  - Don't ask the user "literal or corrected?" for single cases during the
    loop. The rules above decide it; open notes are reviewed with the user
    per batch (§7 step 8).
- Every note gets an ID from `python3 scripts/new_note_id.py`, and a summary
  line in `kb/note-summaries.tsv`. Notes go **immediately before** the
  word they concern; for a display, before the display, never inside it.
  Keep them to about a line.
- **Note stages.** A *working* note (`\errnote*`, `\ambignote`, an
  `\errnote` whose correction the user hasn't approved yet) carries what
  is printed, the alternatives and the evidence, including how it was
  checked on the scan. Once the user approves a correction, its note is
  reduced to a brief explanation of the logic behind the correction,
  plus anything the user adds: no "Printed …" (the diff shows it), no
  "confirmed on the scan" or "corrected"; the evidence stays in
  `kb/source-errors.md`. References to the scan are dropped only if the
  user has the original printed text at hand: ask once at the start of
  each review session, not per note.
- **Rendered numbers equal printed numbers.** Label keys are derived from
  printed numbers (see the label scheme); every numbered statement gets its
  label, cited or not. Printed cross-references become `\ref`/`\eqref`/
  `\cite` (check the context: `[17], 3.5` is an external locator). Forward
  references stay undefined until their page is done. That is expected.
- Reuse the macros and representations recorded in `kb/conventions.md`.
  A new recurring symbol or term gets a decision recorded there before
  its second use.
- How environments look (italic statement bodies, heads, spacing) is set by
  options or macros in the preamble, never by markup around the text (e.g.
  no `\emph` around a statement body).
- {{TYPOGRAPHIC_RULES}} <!-- INIT: e.g. "Typewriter underlining →
  \emph, never \underline." -->
- **Page markers** `% === page_idx NNN (printed p. N) ===` go exactly where
  the page's text begins, also in the middle of a paragraph, statement,
  list or display (a `%` line breaks nothing). An environment cut off at the
  end of a drafting call is closed temporarily with `% TEMP-CLOSE` (§7).
- Relative paths only. Scratch files go under `scratch/` in the project.
  Non-trivial logic goes in `scripts/`, never in inline `python3 -c`/`bash -c`.
- At every commit point the build is clean: no errors, and every warning is
  either explained or fixed.
