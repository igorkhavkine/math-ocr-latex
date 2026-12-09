# Transcription conventions

These conventions are pasted, adapted to the agreed macros and language,
into the TODO set's §2 "Transcription rules" and `kb/conventions.md`.
Later sessions only see those copies.

## Fidelity

- The output is a **faithful transcription** of the original's content:
  text, formulas, statements, figures, references. It is written as
  semantically coherent LaTeX (proper environments, labels, macros)
  rather than as a visual copy.
- **Don't add or change content** to clarify meaning: no added words,
  no notation changes, no "improved" arguments. Where the original is
  genuinely unclear, transcribe it and add a note (below).
- **Never invent text, not even for technical reasons.** A typical
  temptation: a short section title to keep math out of a running head.
  Use `\texorpdfstring` around the printed title instead.
- **Old or unusual notation is kept**, through semantic macros decided
  at its first occurrence (e.g. an ε-shaped membership sign → `\elem`
  defined as the printed glyph), recorded in `kb/conventions.md` before
  the second use.
- Follow the document's own conventions consistently. Once a
  representation is chosen for something (a symbol, a term, a
  structure), record it in `kb/conventions.md` and reuse it everywhere.
- **The author's writing conventions are learned, not assumed.** Some
  habits are specific to an author or document but applied uniformly
  within it, e.g. how formulas are punctuated (a stop after a display
  that ends a sentence, or none; commas before "where"). Don't decide
  them in advance. Observe them as pages are processed; when the
  practice is clear, or when cases conflict, confirm it with the user
  and record it in `kb/conventions.md` with its exceptions. Once
  recorded, it is evidence for restoring what the scan lost (see
  "Damage in the scan image itself").

## Three kinds of discrepancy, three treatments

| Kind | Example | During the page loop | Logged in |
|---|---|---|---|
| **OCR/scan misreading**: the original is correct, the OCR is not | `\downarrow` where the scan clearly shows `ι`; dropped line | **Fix silently** to what the page shows. That *is* transcription. | `kb/ocr-artifacts.md` if it recurs or is instructive |
| **Unresolved reading**: can't tell what the original says | illegible symbol; two plausible readings | Transcribe the most plausible reading literally and add `\ambignote[ID]{…}` stating the alternatives and evidence. | open notes, `scripts/list_notes.sh`; `kb/note-summaries.tsv` |
| **Error in the original**: the page clearly shows something wrong | author's typo, wrong cross-reference number, sign error, misspelled name | Once confirmed and the intended reading is clear: **correct it in diff style**, `\correction{<printed>}{<fixed>}`, with `\errnote[ID]{…}` immediately before it. Until confirmed: printed text + `\errnote*[ID]{…}`. Intended reading unsettled: printed text + `\ambignote[ID]{…}` with the candidates. **Never fix silently** in the loop. | `kb/source-errors.md`; `kb/note-summaries.tsv` |

A **gap in the author's argument** (a step that jumps, an unstated
assumption, an argument that only covers a special case) is none of the
three, provided the scan shows that the text is complete and the
statements are correct as printed. It is the author's mathematics, not a
transcription problem: no note and no `\correction` in the page loop, one
line in Stage 6's last-pass list, and the user decides there whether it
gets an `\ambignote`. A statement that is false as printed (a missing
hypothesis, a wrong sign) is an error in the original.

The difference between the first and third rows matters. Before
calling something an error in the original, confirm on the scan that
the original actually says it, preferably with a crop and with any
secondary OCR source. If an "error" turns out to be an OCR misreading,
fix it silently. If it is unclear which case applies, use `\ambignote`.

**A note that names a fix applies it.** The drafting pass has no scan, so
it keeps the printed text and only ever writes `\errnote*` (with the
suspected fix in the note). `@checker` (from the scan and the same page)
and `@contexter` (from the document so far and `kb/`) confirm it: once
the error is confirmed and the intended reading is clear, they write the
`\correction` and drop the star; if it was an OCR misreading, they fix it
silently and remove the note. The printed text stays only while the error
is unconfirmed (`\errnote*`) or when the intended reading is unsettled
(`\ambignote` with the candidates, not an `\errnote` saying what "should
be"). An `\errnote` whose text gives a fix while the passage still shows
the printed text is a defect: apply the correction.

Every `\correction` has its note (`\errnote`, or `\ambignote` where the
choice of fix is a judgment call, e.g. a wrong cross-reference)
immediately before it; the note says what is printed. Only corrections
get markup: a silent fix of an OCR misreading is plain text, and printed
text that is kept carries only its note. Depart from this only on the
user's instruction.

### Damage in the scan image itself

Sometimes the image is damaged in a way that imitates an error in the
original. Each scan has its own kinds of damage, so the list below is a
catalogue of **candidates to recognize**, not rules to apply. Copy it into
the project's `kb/ocr-artifacts.md` ("Scan damage") at initialization,
marked as candidates.

- *Symbol-substituting compression* (DjVu, JBIG2): a glyph swapped for a
  look-alike in the image (3↔8, c↔e, bracket shapes, comma↔period).
- *Cleaning filters* (despeckle, threshold) erasing small marks:
  sentence-final full stops; the dots of i and j (a dotless j read as
  capital J, i read as 1 or ı/`\iota`); ellipsis dots (two dots, or a gap);
  primes and other small superscripts, often leaving a gap
  (`f_t` for `f'_t`); thin strokes and rules (fraction bars,
  overlines, the second bar of `≦`).
- *Stray marks and specks* read as symbols (a dot, a star, a prime).

A pattern becomes a project rule only with the user:

1. Until a pattern is decided, treat each occurrence as usual
   (`\errnote*` or `\ambignote` with the evidence) and report it as a
   candidate.
2. When it recurs, or the survey shows it clearly, the main session
   presents it to the user once: the pattern, the evidence, and the
   suggested treatment (restore silently from context, as an OCR
   misreading, with a `%` comment where it isn't obvious; an `\errnote`
   only for what is still wrong after allowing for the damage).
3. Record the decision, with its scope and exceptions, in
   `kb/ocr-artifacts.md` → "Scan damage", and apply it from then on. Earlier
   notes of that pattern are revisited at the next batch review.

Restoring from context means weighing together the visible gap (if any),
the grammar, the meaning of the formula, the same symbol elsewhere
(its definition, nearby lines), and the document's own conventions as
recorded in `kb/conventions.md` (e.g. how it punctuates formulas). A gap alone does not decide it either way:
at a line or paragraph end there is never one. Spots that context can't
decide (a missing numeral) keep an `\ambignote`.

Don't present "transcribe literally vs. silently correct" to the user
as an open question during the loop. The default above already decides
it.

## Notes: style

- Every `\ambignote`/`\errnote` has an ID: three random consonants from
  `python3 scripts/new_note_id.py` (never invented by hand), given as
  optional argument: `\ambignote[qkt]{…}`. IDs make notes easy to discuss
  with the user, to cite in commits and `kb/source-errors.md`, and to list
  in an optional Index of Transcription Notes. Each ID gets a line
  `ID<TAB>a few words` in `kb/note-summaries.tsv`.

- Place the note **immediately before** the word it concerns, not at the
  start of the sentence or paragraph. For a display, the note goes before
  the display, never inside it (margin notes inside displays break builds).
- **A note has two stages.**
  - *Working* (`\errnote*`, `\ambignote`, and an `\errnote` with its
    `\correction` not yet approved by the user): self-contained, for the
    next agent and for the user's review. What is printed, the
    alternatives, the evidence (e.g. "consistent with (2.3) and p. 7"; how
    it was checked on the scan), and for `\errnote*` the suggested fix.
  - *Final* (a correction approved by the user): only a brief explanation
    of the logic behind the correction ("$y$ as in (2.3)";
    "singular, as in the definition"), plus anything the user wants
    added. Nothing that the markup already shows or that concerns the
    process: no "Printed …" (the diff shows the printed text), no
    "confirmed on the scan", "corrected", "supplied". The evidence trail
    stays in `kb/source-errors.md` (Evidence column).
  Stripping the references to the scan assumes that the reader can check
  the original printed text. At the start of a session in which the user
  approves corrections, ask once whether they have the original printed
  text at hand (don't ask again for each note). If they don't, approved
  notes keep their references to the scan.
- An `\ambignote` that stays at the end is short: the reading kept, the
  candidates, a few words of reason ("$Y$ probably meant; kept").
- Keep notes short: about a line, at most two. A longer explanation
  belongs in the knowledge base, and the note can refer to the entry there.
- `\editnote{…}` is for editorial remarks that are neither ambiguities
  nor errors (e.g. "figure redrawn from the scan", a dated term flagged
  in a translation).

## Resolving notes

1. **Autonomously first.** Many `\ambignote`s resolve with context from
   later pages, notation fixed elsewhere, or a second look at the scan
   (`@contexter` does this page by page). Make the best-supported call,
   apply it, and remove the note. Keep a trimmed note only if real doubt
   remains, with the reasoning. Don't ask the user one note at a time if
   the evidence decides it.
2. **Then with the user, per batch**: at the end of each page-loop batch,
   present the batch's remaining open notes together (ID, location,
   reading, alternatives, recommendation), and record the decisions. The
   consistency pass handles whatever is still open at the end. When the
   user approves a correction, reduce its note to the final form (Notes:
   style, above) and set its `kb/source-errors.md` row to `approved`.
3. **Errors in the original** are corrected in the page loop as soon as
   they are confirmed (above), not at the batch review.
   `\correction{<printed>}{<fixed>}` renders the printed text struck
   through in red next to the fix in wavy blue (latexdiff style), so the
   printed source stays visible for anyone checking against the scan; the
   note before it explains it and keeps it in the notes index.

## Corrections: markup

- **Wrap minimally.** In running text, wrap the whole wrong word, never
  part of a word: `\correction{tehorem}{theorem}`, `\correction{an}{and}`.
  Inside math, wrap only the wrong, missing or extra symbol. A lone
  punctuation mark may be a bare insertion or deletion, without its
  neighbouring word: `prove\correction{}{:}`, `theorem.\correction{.}{}`.
- Put spaces inside the arguments if the text continues
  (`\correction{Parameterabhängikeiten }{Parameterabhängigkeiten }`), so
  marked text doesn't run into the next word.
- **Inside math**, put the correction in `\text{…}` with `$…$` around math
  arguments: `x_{\text{\correction{$2$}{$1$}}}` (bare letters inside
  `\text` would come out upright). In subscripts and superscripts the
  `\text{…}` wrapper is required, a bare `\correction` there fails:
  `g^{\text{\correction{$*$}{}}}`.
- An inserted or replaced **relation or operator** keeps its spacing with
  `\mathrel`/`\mathbin` around the wrapper:
  `f(x)\mathrel{\text{\correction{}{$=$}}}g(x)`,
  `a\mathbin{\text{\correction{$-$}{$+$}}}b`.
- **Several separate wrong symbols** in one display: one minimal
  `\correction` each, with a single note before the display; don't merge
  them into one large correction.
- **Wrong cross-reference**: correct only the number part and keep the
  printed word; the fix is the proper `\ref`:
  `Theorem~\correction{2.7}{\ref{thm:3.2}}`, or
  `\correction{\ref{…}}{\ref{…}}` when the printed number was already
  converted to a `\ref`. A wrong kind of statement ("Theorem" for a
  Proposition) is a separate whole-word correction. Correct references
  next to it stay plain.

## Cross-references and citations

- Convert printed references to this document's own numbered objects
  into `\ref`/`\eqref` using the label scheme from `latex-setup.md`:
  "Satz 1.1" → `Satz~\ref{thm:1.1}`, "(2.3)" → `\eqref{eq:2.3}`,
  "1.1.(3)" → `\ref{thm:1.1}.\eqref{thm:1.1(3)}`.
- **Check the context before converting a bare number.** `[17], 3.5.`
  is a locator in an external work, not this document's 3.5.
- References within a proof to its own items ("(1) ⇒ (2)" right after
  the statement) may stay literal. Confirm this scope with the user the
  first time it comes up and record the decision.
- Forward references (to objects on later pages) are written as `\ref`
  right away. They show as undefined until that page is done. That is
  expected and shouldn't be "fixed".
- Citations: `\cite{<key>}` with keys following the printed labels.

### Wrong cross-references

- **Find the intended target from the text,** not the nearest number:
  the statement whose content is actually used, the numbering of nearby
  statements, a self-reference (a statement citing itself).
- Correct it with `\correction` on the number part, the fix being the
  proper `\ref` (see "Corrections: markup"), and put an **`\ambignote`**
  before it, not an `\errnote`: the target is a judgment of what the author
  meant. The working note gives the reasoning; if a second-best target is
  plausible, name it in the note as a clickable `\ref`.
- If no target fits (the printed number doesn't exist and nothing matches
  the content), keep the printed reference with an `\ambignote`, no
  `\correction`.
- External locators (`[17], 3.5`) are never corrected against this
  document's own numbering.
- Whether a mismatch in the kind of statement is an error (a lower-case
  "the theorem" for a Proposition; "Theorem" used for every kind of
  statement) depends on the author's usage: learn it and record it as an
  author's convention in `kb/conventions.md`, don't assume it. A
  capitalized, numbered reference to the wrong kind ("Theorem 2.10" for
  Proposition 2.10) is a candidate for a whole-word correction once that
  usage is known.

## Typography of old sources

- How environments look (italic statement bodies, head formats) is set
  in the preamble by options or macros, never by markup around the text.

- Typewriter underlining means emphasis → `\emph`/`\textit` (or the
  italic body of a theorem environment), **not** `\underline`.
- Letter-spaced text means emphasis → `\emph`.
- Hand-inserted symbols: use the semantically right macro
  (`\mathcal`, `\mathscr`, `\mathbb`, a project macro), recorded in
  `kb/conventions.md`.
- Displays: the environment matches the printed structure (`align*`,
  `multline*`, `gather*`, `cases`, matrices); never `array` just to stack
  lines, even where the OCR gives one.
- Hyphenation at line ends in the scan: rejoin words. Keep real
  hyphens (compound words).
- Don't reproduce line breaks, page breaks, or running heads. Mark each
  scanned page's start with a comment marker (see the page loop).

## Figures

- **Commutative diagrams**: `tikz-cd` in the page loop. Sloped or curved
  arrows that the grid doesn't place easily get a `to path`, a bend or
  extra cells, not an approximation; an approximation that remains goes on
  Stage 6's last-pass list. Read hand-drawn arrows by the accompanying text
  when the drawing is ambiguous (e.g. an arrow that stops short of its
  target), not by geometry alone.
- **Drawn figures** (sketches, plots, surfaces): in the page loop, the OCR
  engine's figure crop if it's clean, otherwise a crop of the page image
  (`scripts/crop_box.py … --out figures/pNNN-<name>.png`). The source image
  stays in `figures/` for good.
- **Redrawing drawn figures in TikZ** is an optional item at the end of
  Stage 6: offer it, never do it by default. If the user wants it:
  1. redraw one or two samples first and get them approved; they fix the
     style (line weights, gray fills instead of the scan's dithering, label
     font and placement);
  2. redraw the rest with the original crop shown next to each redraw for
     comparison (commented out once approved);
  3. check every label and symbol against the scan (a redraw is also a
     re-reading: primes and indices get lost);
  4. keep the original images in `figures/` as the reference.
- Keep the figure's labels and caption as printed.

## Working style

- Relative paths only. Scratch files go inside the project directory.
- Non-trivial logic goes in `scripts/`, not in inline `-c` one-liners.
- Pages are processed strictly in order. Each page builds on the state
  left by the previous ones.
- Page markers go exactly where the page's text begins, also inside a
  paragraph, statement or display. An environment cut off at the end of a
  drafting call is closed with a `% TEMP-CLOSE` line and reopened by the
  next call.
- The build is clean at every commit point (no errors; warnings
  explained).
