# Step 5 — LaTeX setup (agree with the user)

Propose concrete choices based on the survey (`document-survey.md`),
explain each in one line, and let the user confirm or change them. Put
the agreed preamble in the TODO set's §1c (the skeleton stage writes it to
`main.tex`). Run the smoke test from `environment.md` on it before
finishing initialization.

The last section, "LaTeX know-how", collects solutions to problems met in
earlier projects. They are suggestions for when such a problem comes up,
not policies: documents differ in their conventions.

## Engine

- **LuaLaTeX (default).** Native UTF-8 source (diacritics, Unicode math
  symbols copied from OCR work as they are), `fontspec` for fonts,
  `unicode-math`. No `inputenc`/`fontenc`.
- **pdfLaTeX** if LuaLaTeX is unavailable or broken here and can't be
  fixed, or the user prefers it (e.g. for journal submission). Then:
  `\usepackage[T1]{fontenc}`, `babel`, no `fontspec`/`unicode-math`,
  and Unicode math characters from the OCR must be converted to
  macros. Record this in the conventions.
- Build: `latexmk -lualatex -interaction=nonstopmode -file-line-error
  main.tex` (or `-pdf` for pdfLaTeX), set as `BUILD_CMD` in
  `scripts/project_config.py`. In the page loop only `@builder` builds,
  through `scripts/build_summary.py`, at commit points; a full log never
  reaches the main session. latexmk handles reruns and biber.
- **Sandbox + LuaLaTeX:** if the font cache isn't writable (see
  `environment.md`), there are two fixes. Either allowlist the
  `TEXMFVAR` directory in the sandbox settings (user's decision), or
  build with a project-local cache: `TEXMFVAR=.texmf-var latexmk …`.
  The second needs no settings change, but costs about a minute the
  first time while the font database is built, and the directory should
  be git-ignored. Record the chosen build command verbatim in §1b.

## Document class

| Source | Suggested class |
|---|---|
| Journal article, short paper | `article` (or `amsart` if the user wants AMS look) |
| Lecture notes with chapters, thesis, book | `report` / `book`, or `scrreprt`/`scrbook` (KOMA) |
| Short handout / overview sheet | `article` |

The goal is a faithful **content** transcription, not a facsimile of the
layout. Don't reproduce page breaks, running heads, or the original page
size unless the user asks.

## Files: one `main.tex`, or chapter files

Suggest **chapter files** whenever the document has chapters (or other
chapter-sized parts) of several tens of pages; a single `main.tex`
otherwise. With chapter files:

- `main.tex` holds the preamble and one `\include{chapters/<part>}` per
  part (front matter, each chapter, references, indexes). The page markers
  live in the chapter files; `PARTS` in `scripts/project_config.py` names
  each part's page range and file.
- Use `\include`, not `\input`. Explain the reason to the user when it
  comes up: large builds get slow, and `\includeonly{chapters/chV,…}` in
  `main.tex` restricts a build to the chapters being worked on, while the
  `.aux` files of the excluded chapters still supply their labels, so
  cross-references into them keep resolving and page numbers stay put.
  **Never comment out `\include` lines** to speed up a build: every reference
  into the missing chapters turns undefined, which buries real problems,
  and the lines are easy to forget. Remove `\includeonly` before the final
  build (Stage 6). `\include` always starts a new page, which is what
  chapters do anyway.
- Each chapter file starts with an outline comment only (sections with
  their first page_idx). No section stubs: the page loop writes every
  heading with its label, and stubs would end up duplicated.
- `scripts/truncate_tex.sh P chapters/<part>.tex` gives subagents the
  preamble plus the chapter up to page P.

## Packages (LuaLaTeX baseline)

```latex
\usepackage[left=2.5cm,right=4.5cm,top=2.5cm,bottom=2.5cm,
            marginparwidth=3cm,marginparsep=0.5cm]{geometry} % wide margin for notes
\usepackage{fontspec}
\usepackage{polyglossia}                 % or babel with the language option
\setmainlanguage{<language>}             % + \setotherlanguage{english} for abstracts
\usepackage{amsmath,amsthm}
\usepackage{unicode-math}                % after amsmath
\setmathfont{Latin Modern Math}
\usepackage{graphicx}
\usepackage{xcolor}
\usepackage[normalem]{ulem}              % \sout, \uwave for corrections
\usepackage[textsize=footnotesize]{todonotes}
\usepackage[style=numeric,sorting=none,backend=biber]{biblatex}
\addbibresource{refs.bib}
\usepackage{hyperref}                    % late; cleveref after it if wanted
```

Add as needed: `tikz-cd` (commutative diagrams), `tikz` (redrawn
figures), `mathrsfs` (a more cursive `\mathscr`), `wrapfig`, `listings`,
`longtable` (notes index, long tables), `multicol` (two-column indexes).

Default fonts: Latin Modern (OpenType). Check that it covers the
language's characters. Check the margin width, because `todonotes` warns
about margins narrower than 2 cm.

**Known interaction:** babel/polyglossia **German** makes `"` an active
shorthand character, which breaks `tikz-cd`'s `\arrow[r, "f"]` label
syntax. Wrap diagrams in an environment that turns the shorthand off:
`\newenvironment{cdgroup}{\begingroup\shorthandoff{"}}{\endgroup}` around
`tikzcd` (works with polyglossia too). Test this in the smoke test if the
document has diagrams.

## Numbering and labels: reproduce what is printed

General approach:

1. **Rendered numbers equal printed numbers.** Every section, statement,
   equation, and enumerated condition shows the same number as in the
   original, including irregular ones (`1.2a`, `(3')`, `(*)`, gaps,
   author's duplicates).
2. **Label keys are derived from the printed number**, with a type prefix,
   so a reference in the scan can be turned into a `\ref` directly:
   `sec:2`, `sec:2.1`, `thm:1.1` (any numbered statement: Theorem, Lemma,
   Definition, Remark… when they share a numbering sequence), `eq:2.3`,
   `eq:star` (for `(*)`), `thm:1.1(3)` (condition (3) of 1.1). If the
   statement kinds have *separate* sequences, use the kind as prefix
   (`lem:2`, `def:2`) so keys stay unique. In a document with chapters,
   qualify keys with the chapter (`thm:II.3.23`), so a key never depends
   on where it is used. Record the scheme in `kb/conventions.md`.
3. **Every numbered statement gets its label** right away, even when
   nothing cites it yet: some items are cited only much later, and adding
   labels afterwards means a pass over the whole document.

Mechanisms (all compile-tested with LuaLaTeX + hyperref):

```latex
% Numbered statements with the printed number given explicitly.
% Robust against irregular numbering; \ref prints the given number.
\newtheorem{printedthm}{\printedthmname}
\newcommand{\printedthmname}{}
\renewcommand{\theHprintedthm}{printedthm.\arabic{printedthm}} % unique hyperref anchors
\newenvironment{pthm}[2]{\renewcommand{\printedthmname}{#1}%
  \renewcommand{\theprintedthm}{#2}\begin{printedthm}}{\end{printedthm}}
% same pattern under \theoremstyle{definition} for upright bodies (pdef)
% usage: \begin{pthm}{Satz}{1.1}\label{thm:1.1} ... \end{pthm}

% Labels on manually numbered items: \item[(3)]\itemlabel{3}{thm:1.1(3)}
% (a bare \def\@currentlabel before \label does NOT work with hyperref)
\newcounter{itemtag}
\renewcommand{\theHitemtag}{itemtag.\arabic{itemtag}}
\newcommand{\itemlabel}[2]{\renewcommand{\theitemtag}{#1}%
  \refstepcounter{itemtag}\label{#2}}

% Equations with printed numbers: use \tag in starred environments
% (unstarred + \tag gives duplicate hyperref anchors):
% \begin{equation*}\tag{2.3}\label{eq:2.3} ... \end{equation*}
% \begin{align*} a&=b \tag{2.4}\label{eq:2.4} \\ ... \end{align*}
```

If the original numbering is completely regular (e.g. `Theorem 2.3`
numbered within sections, no gaps), automatic counters
(`\newtheorem{satz}{Satz}[section]`) are an acceptable alternative. In
that case the build check must include **comparing rendered numbers
against the scan**, because one missing or extra environment shifts
every later number. Offer both and recommend the explicit form for
scans.

How a statement looks (italic or upright body, head format such as
"23 THEOREM." with the number first) is set in the preamble with
`\newtheoremstyle` and the environment definitions, never by markup
around the text (an `\emph` around an italic statement body comes out
upright).

Sections: normally `\section{…}` with automatic numbering, with the
section counter set (`\setcounter{section}{…}`) where the original
starts or skips differently. Use `\section*` plus
`\addcontentsline` for unnumbered parts. Choose the sectioning level by
the printed number's depth (`2.1.3` → `\subsubsection`), not by OCR
heading levels.

## Bibliography

**Agree on the approach with the user at setup**, from what the survey
found (size, label style, grouping): how the list is transcribed (directly
in the out-of-loop stage, or by `@bibber` subagents in batches of pages for
a long list, with `templates/subagents/bib-convert.md`), how it is rendered,
and the key scheme. Convert it **before the page loop**: then every printed
citation in the text can become a `\cite` right away.

Recommend **biblatex + biber** with a `refs.bib` file. Fallbacks: BibTeX +
`natbib` (pdfLaTeX-only setups, user preference), or a literal
`thebibliography` environment if the user wants the reference list
transcribed verbatim rather than restyled.

- **Keys follow the printed labels**: `[17]` → key `ref17` (purely numeric
  keys work with biber but are easy to confuse with numbers; confirm with
  the user), `[Hö63]` → `Hoe63` or `Hö63` (biber accepts Unicode keys,
  BibTeX doesn't), author–year → `Hoermander1963`, author + per-author
  number ("Hahn [3]") → `Hahn:3`.
- **Printed labels are reproduced exactly**: set
  `shorthand = {17}` (or `{Hö63}`) on every entry. Otherwise `numeric`
  style renumbers in citation order and `[17]` becomes `[1]`.
  `sorting=none` plus entries listed in printed order keeps the list in
  the original order. Print with `\nocite{*}` + `\printbibliography`
  so uncited entries still appear.
- **Content fidelity**: transcribe author names, titles, venues, volumes,
  years, and pages as printed (including the original's abbreviations).
  Mark errors in the original (wrong year, misspelled name) the same way
  as in the text (see `conventions.md`), e.g. `% ERR:` comments, and doubts
  as `% AMBIG:` comments resolved in the consistency pass. Don't silently
  "fix" them from outside knowledge.
- Citations in the text: `\cite{ref17}`, `\cite[Satz 3.5]{ref17}` for
  locators printed as `[17, Satz 3.5]` or `[17], 3.5.`.

## Margin-note and correction macros

Defined in the preamble from the start, so the page loop can use them
(details and usage rules in `conventions.md`). Every `\ambignote` and
`\errnote` carries an ID (three random consonants from
`scripts/new_note_id.py`) as optional argument; the macros plant an anchor
and a label `note:ID`, so an optional Index of Transcription Notes can
link to them at the end. Compile-tested with LuaLaTeX + hyperref (the
label format assumes hyperref):

```latex
\makeatletter
% \notemark{ID}: anchor + aux label "note:ID" (text: the current section
% number; page: the current page). Empty ID: nothing.
\newcommand{\notemark}[1]{%
  \ifx\relax#1\relax\else
    \hypertarget{note:#1}{}%
    \protected@write\@auxout{}{\string\newlabel{note:#1}{{\thesection}{\thepage}{}{note:#1}{}}}%
  \fi}
\newcommand{\notetag}[1]{\ifx\relax#1\relax\else\ [\texttt{#1}]\fi}
\newcommand{\editnote}[2][]{\todo[color=yellow!40]{#2}}                     % editorial remark
\newcommand{\ambignote}[2][]{\notemark{#1}\todo[color=orange!40]{\textbf{Unclear}\notetag{#1}: #2}}
% inside multicols and floats margin notes get lost: inline variant
\newcommand{\ambignoteinline}[2][]{\notemark{#1}\todo[inline,color=orange!40]{\textbf{Unclear}\notetag{#1}: #2}}
% \errnote[ID]{...}: error in the original, confirmed on the scan;
% \errnote*[ID]{...}: suspected, not yet confirmed (the drafting pass uses only this form)
\newcommand{\errnote}{\@ifstar{\errnote@q}{\errnote@c}}
\newcommand{\errnote@c}[2][]{\notemark{#1}\todo[color=red!30]{\textbf{Error}\notetag{#1}: #2}}
\newcommand{\errnote@q}[2][]{\notemark{#1}\todo[color=red!30]{\textbf{Error?}\notetag{#1}: #2}}
\makeatother

% \correction{printed}{fixed}: a confirmed error in the original, in diff
% style (printed text struck through in red, the fix in wavy blue); always
% preceded by its \errnote or \ambignote; no thin space when one side is
% empty (a pure insertion or deletion)
\newcommand{\correction}[2]{%
  \if\relax\detokenize{#1}\relax\else{\color{red}\sout{#1}}\fi
  \if\relax\detokenize{#1}\relax\else\if\relax\detokenize{#2}\relax\else\,\fi\fi
  \if\relax\detokenize{#2}\relax\else{\color{blue}\uwave{#2}}\fi}
```

Only corrections get markup. Silent fixes of OCR misreadings are plain
text, and printed text that is kept has only its note.

Optional Index of Transcription Notes (Stage 6; `scripts/notes_appendix.py`
writes the rows, needs `longtable`):

```latex
\newenvironment{notesindex}
  {\small\setlength{\tabcolsep}{4pt}%
   \begin{longtable}{@{}l l l r p{0.45\textwidth}@{}}
   \textbf{ID} & \textbf{Kind} & \textbf{Section} & \textbf{Printed p.} & \textbf{Summary}\\\hline\endhead}
  {\end{longtable}}
\newcommand{\noteshead}[1]{\multicolumn{5}{@{}l}{\rule{0pt}{3ex}\textbf{#1}}\\*}
\newcommand{\noteentry}[4]{\hyperlink{note:#2}{\texttt{#2}} & #1 & \ref{note:#2} & #3 & #4\\}
% in main.tex, e.g. at the end: \chapter*{Index of transcription notes}\input{notes-index}
```

Translate the fixed words ("Unclear", "Error") into the document language
if the user prefers. `\listoftodos` at the end gives a review list.

## Skeleton contents (written in the skeleton stage)

- Preamble as agreed, plus macros for the notation hot spots from the
  survey (one macro per recurring special symbol).
- Title/author block as printed (`\title`, `\author`, `\date` or a
  custom title block). Abstract environment(s).
- Single `main.tex`: section stubs following the printed outline, each
  with its `\label{sec:…}`. Chapter files: the `\include` lines, and an
  outline comment in each chapter file (no stubs, see above).
- `\printbibliography` (or the `thebibliography` stub) where the original
  has its reference list.
- No content yet. It must compile cleanly (apart from expected
  "empty bibliography" notices).

## LaTeX know-how

Solutions from earlier projects. Use them when the problem comes up;
whether they fit depends on the document's own conventions.

**Cross-references in the original's shortest form.** Many books cite a
numbered item by the shortest number that is unambiguous from where it is
cited: "Theorem V.4.7" from another chapter, "Theorem 4.7" within chapter
V, "Lemma 7" within section V.4. With full chapter-qualified labels, small
macros reproduce each form from the same label: `\ref{thm:V.4.7}` →
"V.4.7"; a `\refsec{thm:V.4.7}` that strips the chapter → "4.7"; a
`\refitem{thm:V.4.7}` that keeps the last component → "7". (Implement them
with `\getrefnumber` from `refcount` and a delimited macro that splits at
the dots, and wrap the result in `\hyperref[…]{…}` to keep the link.)

**Equation tags.** A verbatim printed mark that is not a number in
parentheses: `\tag*{[*]}` (`\tag*` prints the tag without parentheses),
cited with `\ref`. Tags printed on the left: class option `leqno`. A
numbered statement's own displayed items (i), (ii): `\tag{i}` with a label
qualified by the statement (`eq:VIII.1.i`).

**Package pitfalls met before:**

- KOMA classes add a stray "." after a caption or heading number when the
  chapter number is Roman (`\autodot` sees a Roman numeral and appends a
  dot); fix with `\renewcommand*{\autodot}{}` or the class option
  `numbers=noenddot`.
- In a KOMA class, `\caption*` and `\captionsetup` (from the `caption`
  package) may not work as expected; use KOMA's own caption commands and
  options (`\captionabove`, `\setcapindent`, `\addtokomafont{caption}`).
- `\QED` is a symbol of `unicode-math`: don't define a macro of that name
  (e.g. use `\qedtext` for a printed "Q.E.D.").
- Math in a section title breaks running heads and PDF bookmarks: use
  `\texorpdfstring{<math>}{<plain text>}` inside the printed title. Never
  replace the title by an invented short one.
- "duplicate destination" warnings from hyperref around displayed
  equations: use the starred environment with `\tag` instead of an
  unstarred one with `\tag`, and give manually numbered counters a unique
  `\theH…`.
- Margin notes disappear inside `multicols` and floats: use the inline
  note variant there.

**Long reference lists** (hundreds of entries):

- A list grouped by author with per-author numbers ("Smith, A. / 1. … /
  2. …") and cross-reference lines ("see also …") can be rendered with a
  custom biblatex style: one driver that prints the author heading from a
  field holding it as printed, the per-author number from another field,
  and cross-reference lines as stub entries.
- Keep the printed order with a `sortkey` field (the entry's position) and
  a sorting template on it: `\DeclareSortingTemplate{printed}{\sort{\field{sortkey}}}`.
- Write `.\ ` after interior abbreviation periods in journal names and
  publishers (`Trans.\ Amer.\ Math.\ Soc.`), so TeX doesn't treat them as
  sentence ends.
- Several keys in one `\cite` render ungrouped by default ("Hahn [1], Hahn
  [2]"); reproducing a grouped printed form ("Hahn [1, 2]") needs a custom
  cite macro: a good last-pass item.
- Batches of about 10 pages per `@bibber` call worked for a list of about
  100 pages. Comparing the rendered list with the scan entry by entry is
  worth it for short lists; for long ones it is costly, so ask the user.

**Large tables** (several printed pages): one `table` float per printed
page, with a `\caption` on each ("… (continued)"), keeps the page markers
and the printed layout aligned; fixed-width column types
(`>{\raggedright\arraybackslash}p{…}` from `array`) for long text cells;
footnotes of the table as a list below it. How to handle a specific table
is decided with the user when it comes up.
