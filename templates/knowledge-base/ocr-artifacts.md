<!--
TEMPLATE for kb/ocr-artifacts.md (math-ocr-latex skill).
INIT: add any patterns already seen during the document survey, then
delete this comment.
-->

# OCR artifacts — {{DOCUMENT_SHORT_TITLE}}

Recurring **symbol- and text-level misreadings** by the OCR (structural
failures such as missing blocks go in `failure-modes.md`). Each entry is
a rule to apply on every later page. Add an entry the second time a
pattern appears, or the first time if it's easy to miss. Keep entries
short. When a pattern recurs, add to its "seen" list rather than
writing a new entry; a "seen" list keeps the first three or so occurrences
plus a count ("012, 047, 103 … (9×)"), not every page. A rule is stated in
its current form only: when it changes, rewrite it (with at most a short
"changed <date>, see §9"); its history goes to the session log, not here.

## Scan damage (read first)

Damage in the scan image itself that imitates an error in the original.
**Candidates** are common kinds, not rules: an occurrence is handled as
usual (`\errnote*`/`\ambignote` with the evidence) and reported as a
candidate. A pattern becomes a rule only when the user has agreed to a
treatment (§7, "Damage in the scan image"); it then moves to "Decided".

### Candidates (not rules)
<!-- INIT: keep the catalogue; add what the document survey showed
(e.g. "survey: stops look erased on idx 5, 12"). -->
- Symbol-substituting compression (DjVu, JBIG2): look-alike swaps
  (3↔8, c↔e, bracket shapes, comma↔period).
- Cleaning filters erasing small marks: sentence-final full stops; dots of
  i and j (dotless j read as capital J; i read as 1, ı or `\iota`); ellipsis
  dots; primes and small superscripts, often leaving a gap; thin strokes
  and rules (fraction bars, overlines, the second bar of `≦`).
- Stray marks and specks read as symbols (a dot, a star, a prime).

### Decided
<!-- One entry per pattern: what it looks like, the treatment agreed
(typically: restore silently from context, weighing the visible gap, the
grammar, the meaning of the formula, the same symbol elsewhere and the
author's conventions recorded in conventions.md, with a
% comment where not obvious; \errnote only for what remains wrong), scope
and exceptions, decided <date, user>, seen (page_idx). -->
- (none yet)

## Quick table

| OCR output | Actually on the page | Context / how to tell | Resolution | Seen (page_idx) |
|---|---|---|---|---|
| {{e.g. `\stackrel{\downarrow}{\to}`}} | {{small ι over the arrow}} | {{embedding map K → E in exact sequences}} | {{`\xrightarrow{\iota}`}} | {{0, 3}} |

## Details

<!-- Only for patterns that need more than a table row: why it happens,
counterexamples (where the literal OCR was right), crops used.
Format:

### <short name>
- **Pattern:** …
- **Recognize:** …
- **Resolve:** …
- **Exceptions:** …
- **Seen:** page_idx …, block …
-->
