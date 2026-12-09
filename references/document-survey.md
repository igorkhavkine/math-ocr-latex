# Step 4 — Document survey

A quick look, not a transcription. Inputs: the OCR's block list
(titles, `ref_text`, image blocks, page numbers), the whole-document
Markdown if there is one, and **3–6 page images** viewed directly: the
first page, a dense mathematical page, a page with a figure, the
bibliography, and the worst-looking page. Summarize the findings for the
user and record them in the TODO set's §1a "Document summary".

## What to determine

**Bibliographic identity.** Title, author(s), venue/year, and kind of
document (lecture notes, article, thesis, book chapter, problem
collection).

**Language(s).** Main language; other languages present (an
English abstract in a German paper, quotations). This sets the language
packages and the translation question.

**Kind of source and scan quality.** For each kind found:

- *Typeset* (letterpress/phototypeset/TeX). OCR is usually good;
  errors are local.
- *Typewritten* with hand-inserted symbols. Expect typewriter
  conventions (underlining for emphasis, `x` for ×, hand-drawn script
  letters, Greek letters, and arrows), and misreads of the hand-inserted
  symbols.
- *Handwritten*. Expect letter-shape ambiguity (n/m, u/v, ι/ı), dropped
  diacritics, symbol soup in dense proofs, and frequent block dropouts.

Also note: resolution (dpi), bilevel vs. greyscale, skew, bleed-through,
faint or broken characters, cramped sub/superscripts. Look for signs of
**damage in the image itself** (`conventions.md` → "Damage in the scan image
itself"): compression artifacts (DjVu/JBIG2 origin, look-alike glyphs),
marks erased by cleaning (missing stops, dotless i/j, gaps where primes or
ellipsis dots should be). Record what you see as candidates in
`kb/ocr-artifacts.md` → "Scan damage" and mention it to the user. A
treatment is agreed with the user only once the pattern is clear (rarely
already here, usually in the page loop); never adopt one by default.

**Verification level for the page loop.** Propose one, explain why,
and let the user confirm. It can differ per page range.

The page loop drafts each page from the OCR alone (`@drafter`), then has
it checked and fixed on the scan (`@checker`); the level sets how closely
`@checker` reads the scan:

| Level | When | Per-page visual verification by `@checker` |
|---|---|---|
| **A — spot-check** | Clean typeset scan, OCR largely correct | Views the full page once (catches dropouts) and crops every doubtful spot: every `% DROPOUT` marker, flagged blocks, unusual symbols, every place where OCR and context disagree. |
| **B — block-check** | Typewritten, or typeset with poor scan quality | As A, plus: crop and read **every block containing math**. |
| **C — independent re-read** | Handwritten, or OCR known to drop much content | As B, plus `@rereader` on every page: a transcription from the image alone, without the OCR or the draft, which `@checker` then reconciles with the draft. |

The full-page look is mandatory at every level. Dropouts are invisible
in the OCR data (see the engine's failure modes). At levels A and B,
`@rereader` still runs when `@checker` escalates a page.

For handwritten documents whose OCR is mostly unusable, drafting from the
OCR alone gives little; discuss with the user whether `@drafter` should get
the page image too (record the deviation in §4 of the TODO set). Without
any external OCR (`initial-ocr.md`, option 3) the drafter always works
from the image: raise the level by one step.

**Structure.** Answers here drive the skeleton and the out-of-loop work:

- front matter: title page, abstract(s), table of contents (if
  printed, it gives the section outline), dedication, MSC/keywords;
- sectioning: printed numbering scheme (`§2`, `2.`, `II.`, `2.1.3`),
  unnumbered parts (Introduction, Appendix);
- numbered statements: names (Theorem/Satz/Věta, Lemma, Definition,
  Remark/Bemerkung, Example…), whether they **share** a counter, how the
  number is formed (`1.3`, `(1.3)`, `3`), and whether the numbering is
  regular or has gaps, primes, or duplicates;
- equations: numbered how (`(1)`, `(2.3)`, `(*)`, `(I)`, left or right),
  per section or global; enumerated conditions referenced from elsewhere
  ("1.1.(3)");
- proofs: marker word, end-of-proof symbol;
- figures and diagrams: count; drawn or typeset; commutative diagrams
  (→ `tikz-cd`); plots;
- tables, code listings, algorithms;
- footnotes, marginalia;
- bibliography: present? label style (`[17]`, `[Hö63]`, author–year),
  number of entries, pages it occupies, grouping (e.g. by author with
  per-author numbers); citation style in the text. Its handling is agreed
  with the user in step 5;
- index(es), list of symbols, appendices. Indexes get special handling
  only if present (step 5, `back-matter.md`);
- large tables spanning several pages (handled case by case with the
  user; know-how in `latex-setup.md`);
- **parts**: the chapter-sized units (front matter, chapters, references,
  indexes) with their page_idx ranges. They become `PARTS` in
  `scripts/project_config.py`, the chapter files (if any), and in the
  split TODO layout one page-table file each.

**Existing transcriptions.** Ask the user whether any part of the document
already exists as a trusted transcription (hand-made LaTeX, a careful
earlier edition), as opposed to just another OCR (a secondary source).
Record it with its page range; how it is incorporated, and whether those
pages still get a scan check, is decided with the user.

**Notation hot spots.** Special symbols that will recur (blackboard bold,
script letters, unusual operators, the author's own glyphs). Each needs
a macro decision in the skeleton, so the page loop uses it consistently
(e.g. a `\eprod` binary operator).

**Typographic conventions to reinterpret.** E.g. underlining as
emphasis on a typewriter (→ italics, not `\underline`); spaced-out text
as emphasis; hand-drawn boxes around results.

## Output

Write a short outline for `TODO.md`:

```
Subject: <one paragraph: field, main objects, goal>
Outline (page_idx ranges):
- Title, abstract — 0
- §1 <title> — 0–4
- …
- Bibliography — 23–26
```

Mark ranges as provisional where they come from OCR titles. The page
loop corrects them. Subagents read this section for context, so keep it
accurate.
