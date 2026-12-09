# §1c LaTeX setup, verification level, page-loop settings, translation

_Part of the TODO set; the section map and the reading order are in `TODO.md`._

### LaTeX setup

- Engine: {{ENGINE_LATEX}}; class: {{DOCUMENTCLASS}}
- Files: {{SINGLE_MAIN_TEX|MAIN_TEX_PLUS_CHAPTER_FILES}}
  <!-- INIT: with chapter files: "main.tex holds the preamble and one
  \include{chapters/<name>} per part; the page markers live in the chapter
  files. To speed up builds, restrict them with \includeonly{...} in
  main.tex; never comment out \include lines. With \include, the .aux files
  of excluded chapters still supply their labels, so cross-references to them
  keep resolving; remove \includeonly before the final build (Stage 6)."
  Current \includeonly: none. -->
- Bibliography: {{BIB_APPROACH}} (`refs.bib`); keys and printed labels: {{BIB_KEY_SCHEME}}
  <!-- INIT: the approach agreed with the user (direct transcription or
  subagent batches, rendering style, key scheme). -->
- Numbering and labels: {{NUMBERING_MECHANISM}}. Label scheme: {{LABEL_SCHEME}}
- Notes: `\editnote`, `\ambignote[ID]`, `\errnote[ID]` (confirmed on the scan),
  `\errnote*[ID]` (not yet confirmed); IDs from `python3 scripts/new_note_id.py`.
  Corrections: `\correction{printed}{fixed}` in diff style (struck printed
  text, the fix in wavy blue), applied as soon as an error is confirmed and
  its intended reading is clear, always with its `\errnote`/`\ambignote`
  immediately before it (§2).
- Indexes: {{NONE|TRANSCRIBE|GENERATE|COMBINE}} <!-- INIT: only if the
  document has indexes; decided with the user at setup; the relevant
  know-how is in kb/conventions.md → Indexes. -->
- Agreed preamble (the skeleton stage writes it; afterwards `main.tex` is authoritative):

```latex
{{PREAMBLE}}
```

### Verification level for the page loop

**{{LEVEL}}** ({{REASON}}). <!-- INIT: keep only the chosen level's line,
or list page ranges with different levels. -->

The drafting pass (`@drafter`) never sees the scan, at every level. The
levels set how closely `@checker` reads it:

- **A, spot-check:** `@checker` views the full page once and crops every
  doubtful spot: every `% DROPOUT` marker, flagged or empty blocks, unusual
  symbols, places where OCR and context disagree.
- **B, block-check:** A, plus a crop of every block that contains math.
- **C, independent re-read:** B, plus `@rereader` on every page (otherwise
  `@rereader` runs only when `@checker` escalates).

### Page-loop settings

- Pages per call of `@drafter`, `@checker`, `@contexter`: **{{PAGES_PER_CALL}}**
  (confirmed with the user; `@rereader` always 1)
- Commit interval: **{{COMMIT_INTERVAL}} pages** (a multiple of the pages per
  call; confirmed with the user; also the build interval)
- Batch size: **{{BATCH_SIZE}} pages** (a multiple of the commit interval;
  confirmed with the user)
- Rescans (only with an OCR service, §1b): at most **{{RESCAN_CAP_PER_PAGE}}**
  per page (`RESCAN_CAP_PER_PAGE`, default 3); a checker report with more
  than ~**{{RESCAN_FIX_THRESHOLD}}** fixes (default 10) or an `ESCALATE` gets
  a rescan of its doubtful regions before `@rereader` (§7 step 3)
  <!-- INIT: without an OCR service, delete this item. -->

### Translation

- Wanted: {{YES|NO|UNDECIDED}}; source → target: {{SRC}} → {{TGT}}
- Handling of errors in the original in translation: {{DECIDED_IN_STAGE_7}}
