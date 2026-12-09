# Contents and indexes: know-how

General know-how from earlier projects. It matters only for documents with
a printed table of contents or back-of-book indexes. If the survey finds
indexes, ask the user at setup how to handle them (below), record the
choice in §1c, add the matching Stage 4/6 items, and copy the relevant part
of this file into the project's `kb/conventions.md` → "Indexes" (later
sessions can't read the skill).

## Table of contents

- A printed contents list is the document's outline: transcribe it early
  (front matter, Stage 4) as printed, page numbers included. It is the
  reference for section titles and the page map.
- In the finished document, a generated `\tableofcontents` is usually more
  useful (linked, consistent). Then keep the transcribed version as a
  separate file that is not included, and compare the two: entries crossed
  out where they match. Differences point to transcription problems (a
  heading invented or altered during the page loop, e.g. a short title made
  up for a running head) or misprints in the original contents.
- Math in titles: `\texorpdfstring{<math>}{<text>}` keeps bookmarks and
  running heads working without changing the printed title.
- A contents list that announces parts not in the scan (later volumes):
  transcribe it as printed; the generated contents can't contain them.

## Indexes: three approaches (ask the user)

1. **Transcribe** the index as printed (columns, levels, page numbers).
   Simplest and faithful; page numbers stay those of the original and
   aren't linked.
2. **Generate** it from markers in the text (`\index{…}`, processed by
   `makeindex`/`upmendex`). Linked and consistent with the transcription,
   but the choice of terms is new editorial work and won't match the
   book's index.
3. **Combine**: transcribe it, then place markers in the text from the
   transcribed entries, generate, and cross-check the two.

Do indexes last if they are to be generated or linked: they need the
final labels and pages. A transcribed-only index can be done any time
(out of the loop).

## Generating indexes: tools and method

- Several indexes in one document: `imakeidx` (`\makeindex[name=notation,
  title=…]`, `\index[notation]{…}`), one style file per index if they
  look different; `upmendex` handles Unicode sort keys (`.latexmkrc`:
  `$makeindex = 'upmendex %O -o %D %S';`, or a small wrapper script that
  picks the style by index name).
- **Author index:** biblatex `indexing=cite` indexes the authors of every
  cited work where it is cited; names mentioned without a citation need an
  explicit marker (`\index{Family, G.}` or a small `\authormention` macro).
  Check the name format and sorting against the printed index (particles
  such as "van der", accents).
- **Notation index:** a marker macro at the place where each symbol is
  introduced, with a sort key (`\index[notation]{A@$\mathfrak{A}$}`).
- **Subject index from the transcribed one:** parse the transcribed
  entries (term path main/sub/subsub, references), and place a marker for
  each reference: at the cited statement or section when the reference
  names one, otherwise by searching for the term on the cited page (check
  these placements: a single-word search can pick the wrong occurrence).
  "See" / "see also" cross-references become `|see{…}` / `|seealso{…}`
  markers next to the entry's first marker. Write the placement as an
  idempotent project script with a dry-run mode, and review its report of
  unplaced or doubtful references.
- **Cross-check:** compare the generated index with the transcribed one
  number by number (cross out matched page numbers in the transcribed
  file). In practice this finds OCR page-number misreadings (look-alike
  digits) and a few misprints in the original index; settle the remaining
  numbers with the user.
- **Page numbers:** a generated index prints the new document's pages, not
  the original's. If the original page numbers are wanted as well, carry
  them in the `\index` entries (e.g. from the page markers) rather than as
  an encap, so that ranges still merge. This needs a custom design; ask
  the user first.
- Keep the transcribed indexes until the user decides which version the
  document includes.
