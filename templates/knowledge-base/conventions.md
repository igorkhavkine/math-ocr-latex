<!--
TEMPLATE for kb/conventions.md (math-ocr-latex skill).
INIT: fill the sections from the decisions recorded in §1a–§1c of the TODO set and
from the skill's references/conventions.md. Delete INIT comments. Keep
the file short. It's read at the start of every session.
-->

# Conventions — {{DOCUMENT_SHORT_TITLE}}

The single source of truth for how things are represented in the `.tex` files.
Check it before writing a page. Record a decision here **before** a new
symbol, term, or structure is used a second time. Each entry: what is
on the page → how it is written, plus where it was decided (page_idx)
when that helps. Each rule is stated in its current form only: when it
changes, rewrite it (with at most a short "changed <date>, see §9"); its
history goes to the session log. Per-page instances of a rule go in the
page table's remarks, not in a file here.

## Fidelity and discrepancies

- Faithful transcription as coherent LaTeX. Add no words, change no
  notation, improve no arguments. Never invent text, not even for
  technical reasons (math in a section title: `\texorpdfstring` around the
  printed title, not a made-up short title).
- Two passes: `@drafter` works from the OCR block list only, `@checker` and
  `@contexter` verify on the scan. A rule that needs the scan is applied by
  them; the drafter decides from context or leaves an `\ambignote`.
- OCR/scan misreading → fix silently (log it in `ocr-artifacts.md` if it recurs).
- Unresolved reading → most plausible reading + `\ambignote[ID]{…}`
  (alternatives + evidence).
- Error in the original → **a note that names a fix applies it**: once
  confirmed (`@checker` on the scan, `@contexter` from the context) and the
  intended reading is clear, `\correction{<printed>}{<fixed>}` with
  `\errnote[ID]{…}` immediately before it. Printed text kept only while
  unconfirmed (`\errnote*[ID]{…}`) or when the intended reading is
  unsettled (`\ambignote[ID]{…}` with the candidates). Plus a row in
  `source-errors.md`. Never fix silently in the loop.
- Note IDs: three random consonants from `python3 scripts/new_note_id.py`,
  never invented; each ID gets a line `ID<TAB>a few words` in
  `note-summaries.tsv`. IDs name notes in conversation, commits, and
  `source-errors.md`.
- Notes go immediately **before** the word they concern; for a display,
  before the display, never inside it. Keep them to about a line. Details
  go here or in the other kb files. Inside `multicols` or a float, margin
  notes get lost: use the inline variant (`\ambignoteinline`).
- Working notes (not yet approved by the user) carry what is printed, the
  alternatives and the evidence, including scan checks. A note of an
  approved correction is reduced to a brief explanation of the logic behind
  the correction (plus anything the user adds): no "Printed …", no process
  words; scan references are dropped only if the user has the original
  printed text (asked once per review session).
- Corrections: `\correction{<printed>}{<fixed>}`, diff style (struck
  printed text, fix in wavy blue), always with its `\errnote`/`\ambignote`
  immediately before it. Only corrections get markup: silent fixes are
  plain text, kept printed text has only its note. Wrap minimally: the whole wrong
  word in running text, never part of a word; only the wrong symbol inside
  math; a lone punctuation mark may be a bare insertion
  (`prove\correction{}{:}`). Inside math use `\text{\correction{$m$}{$n$}}`,
  with `$…$` around math arguments; in sub- and superscripts the `\text`
  wrapper is required; an inserted relation or operator gets
  `\mathrel{…}`/`\mathbin{…}` around it. Several wrong symbols in a display:
  one `\correction` each, one note before the display. A wrong
  cross-reference: only the number part, the fix is the proper `\ref`
  (`Theorem~\correction{2.7}{\ref{…}}`). Put spaces inside the arguments if
  the text continues.

## Language and typography

- Main language: {{LANGUAGE}} ({{POLYGLOSSIA_OR_BABEL_SETUP}}); other languages: {{OTHER_LANGUAGES}} → `\textlang{…}{…}` / `otherlanguage` environment
- {{TYPOGRAPHIC_RULES}}
  <!-- INIT: e.g.
  - typewriter underlining → \emph (theorem bodies are already italic), never \underline
  - letter-spaced words → \emph
  - hyphenated line breaks in the scan → rejoin the word; keep real hyphens
  - quotation marks → \enquote / language-appropriate „…“ -->
- Line breaks, page breaks, and running heads are not reproduced. Each
  scanned page starts with `% === page_idx NNN (printed p. N) ===`.

## Author's writing conventions (learned during the page loop)

Habits specific to this author or document, applied uniformly within it,
e.g. how formulas are punctuated. Not decided in advance: record one when
the practice is clear from the pages, or confirmed by the user where cases
conflict, with its exceptions and the pages it was learned from. Once
recorded, it is evidence for restoring what the scan lost
(`ocr-artifacts.md` → "Scan damage").

- (none yet)

## Numbering and labels

- Rendered numbers equal printed numbers. Mechanism: {{NUMBERING_MECHANISM}}
  (default: the printed number is given explicitly, e.g.
  `\begin{pthm}{Theorem}{2.3}`, `\tag{…}` on starred displays; automatic
  counters only for perfectly regular numbering).
- **Every numbered statement gets its label** right after `\begin`, even if
  nothing cites it yet: some items are cited only much later.
- Label keys come from printed numbers:

| Object | Printed form | LaTeX | Label key |
|---|---|---|---|
| Section | {{e.g. "§2." / "2.1"}} | `\section{…}` | `sec:2`, `sec:2.1` |
| Statement | {{e.g. "1.1. Satz."}} | `\begin{pthm}{Satz}{1.1}` | `thm:1.1` |
| Equation | {{e.g. "(2.3)", "(*)"}} | `equation*` + `\tag{2.3}` | `eq:2.3`, `eq:star` |
| Condition item | {{e.g. "(3)" inside 1.1}} | `\item[(3)]\itemlabel{3}{thm:1.1(3)}` | `thm:1.1(3)` |
| Bibliography | {{e.g. "[17]"}} | `shorthand = {17}` | `ref17` |

- Cross-references: "Satz 1.1" → `Satz~\ref{thm:1.1}`; "(2.3)" →
  `\eqref{eq:2.3}`; "1.1.(3)" → `\ref{thm:1.1}.\eqref{thm:1.1(3)}`;
  "[17], 3.5" → `\cite[3.5]{ref17}` (check the context: a locator in an external work is not one of our numbers).
- Self-references inside the statement's own proof: {{CONVERT|KEEP_LITERAL|UNDECIDED (ask the user the first time)}}
- Forward references are written as `\ref` right away. They stay
  undefined until their page is done.
- Wrong cross-references: find the intended target from the text (content
  used, nearby numbering, self-references); `\correction` on the number
  part with the proper `\ref`, and an `\ambignote` before it (a judgment,
  not an `\errnote`), naming a plausible second-best target as a `\ref`.
  No target fits → printed reference + `\ambignote`, no `\correction`.
  Whether the wrong kind of statement ("theorem" for a Proposition) is an
  error depends on the author's usage: see "Author's writing conventions".

## Displays

- Each display uses the environment that matches its printed structure:
  `align*` (aligned relation chains), `multline*` (one long formula broken
  across lines), `gather*` (centred unaligned lines), `cases`/`pmatrix`
  etc. (real case distinctions, matrices). Never `array` just to stack
  lines, even where the OCR gives one. Printed tags: `\tag{…}` on the line
  that carries them.

## Statement environments

How environments look (italic or upright body, head format, numbering
display) is set in the preamble (options, `\newtheoremstyle`, custom
macros), never by markup around the text: no `\emph` around a statement
body.

| Printed name | Environment | Style | Notes |
|---|---|---|---|
| {{e.g. Satz}} | `pthm` | plain (italic body) | shares numbering with Lemma, Korollar |
| {{e.g. Definition}} | `pdef` | definition (upright) | |
| {{e.g. Beweis.}} | `proof` | | `\proofname` = {{…}}; end symbol: {{as printed / none}} |

## Macros for recurring notation

| On the page | LaTeX | Meaning / first seen | Notes |
|---|---|---|---|
| {{e.g. script L in "ℒ_∞-Raum"}} | `\mathscr{L}` | ℒ_∞-spaces, p2 | OCR reads plain L, see ocr-artifacts |
| | | | |

## Notation and terminology decisions

<!-- Decisions that aren't macros: letter usage that changes between
pages, spelling variants of terms (keep the author's?), abbreviations
(e.g. "A.E." = Approximationseigenschaft, kept as printed), symbol
choices among visually identical glyphs. -->

- (none yet)

## References

<!-- INIT: the bibliography data model and key scheme agreed at setup: how a
printed citation ("[17]", "Hahn [3; p. 219]") is written as \cite, which
field carries the printed label, how errors and doubts in refs.bib are
marked (% ERR:, % AMBIG:). -->

- {{BIB_CONVENTIONS}}

## Indexes

<!-- INIT: only if the document has indexes. The approach agreed with the
user (transcribe / generate / combine) and the relevant know-how from the
skill's references/back-matter.md. Otherwise delete this section. -->

- {{INDEX_APPROACH}}

## Figures

- Commutative diagrams: `tikz-cd`; sloped or curved arrows with a `to path`,
  a bend or extra cells; a remaining approximation goes on the last-pass list.
- Drawn figures: a crop ({{EXPORT_CROPS|CROP_FROM_PAGE}}) in `figures/`,
  named `pNNN-<short-name>.png`; kept for good, also if redrawn later.
- Redrawing drawn figures in TikZ: optional, offered at the end of Stage 6
  (samples approved first, original shown next to each redraw, labels
  checked against the scan).
- Hand-drawn arrows and diagrams: read endpoints from the accompanying text when the drawing is ambiguous.

## Numbered objects register (optional)

<!-- Filled in Stage 4 if used: expected numbered statements/equations
with page_idx, ticked when transcribed. Helps with forward references and
the final numbering check. -->

| Printed number | Kind | page_idx | Label | Done |
|---|---|---|---|---|
