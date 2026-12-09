<!--
TEMPLATE for the project's TODO.md, single-file layout (math-ocr-latex skill).
GENERATED from templates/todo/ by tools/build_todo_templates.py: edit the
pieces there, not templates/TODO.md.
At initialization:
- Replace every {{PLACEHOLDER}}. Follow and then DELETE every "INIT:" comment.
- Mark steps already done during initialization as [x], with a short note.
- The section structure (§ numbers, sub-sections) is a starting point: adapt
  it to the project, and keep the section map below in step with it.
- Keep everything else. Later sessions don't have the skill and rely only on
  this file, kb/, prompts/, and scripts/.
-->

# TODO — {{DOCUMENT_SHORT_TITLE}}

This file drives the transcription of `{{SOURCE_PDF}}` into LaTeX. It is the
project's plan, configuration record, and memory.

## Reading order for a session

1. This file: §0 completely; the other sections when the work at hand needs
   them (§7 and §2 for the page loop; §1a is read by subagents).
2. `kb/conventions.md`, `kb/ocr-artifacts.md`, `kb/failure-modes.md`.
3. `python3 scripts/next_page.py --check` (start-of-session checks, §0 item 2).

## Section map

| § | Heading | File after a split |
|---|---|---|
| 0 | Session protocol | `TODO.md` |
| 1a | Document summary | `todo/config-document.md` |
| 1b | Inputs, environment, page geometry | `todo/config-environment.md` |
| 1c | LaTeX setup, verification level, page-loop settings, translation | `todo/config-latex.md` |
| 2 | Transcription rules | `todo/rules.md` |
| 3 | Project layout and scripts | `todo/scripts.md` |
| 4 | Subagents | `todo/subagents.md` |
| 5 | Stages | `todo/stages.md` |
| 6 | Page table | `todo/pages/<part>.md`, one file per part |
| 7 | Page loop procedure | `todo/loop.md` |
| 8 | Open questions for the user | `todo/questions.md` |
| 9 | Session log | `todo/log.md` |

**Splitting.** When this file has grown too large to read at the start of a
session (`next_page.py --check` reports it: more than ~250 lines or ~12k
characters of growth since initialization), suggest to the user to split it.
If they agree:

1. Move each section into the file named in the map, with the heading
   `# §N <heading>` and the line `_Part of the TODO set; the section map and
   the reading order are in TODO.md._` below it.
2. Move the page table into one file per part of `PARTS` in
   `scripts/project_config.py`, `todo/pages/<part name>.md`, each with the
   status legend of §6. Set `PAGE_TABLE = "todo/pages"` in
   `scripts/project_config.py`.
3. `TODO.md` keeps the title, a reading order (this file → kb core files →
   `next_page.py --check` → for the page loop `todo/loop.md`, `todo/rules.md`
   and only the page-table file `next_page.py` names; everything else only
   when the procedure points to it), the section map with its "File" column,
   a status block (the two lines `<!-- STATUS:BEGIN -->` and
   `<!-- STATUS:END -->`, filled by `python3 scripts/next_page.py --update`),
   and §0. In §0, "this file" then means the state files.
4. Keep the § numbers, so references like "§7" in `kb/` and `prompts/` still
   resolve. Commit the split as one commit.

---

## §0 Session protocol

1. Read what the reading order (top of this file) says. `kb/conventions.md`,
   `kb/ocr-artifacts.md` and `kb/failure-modes.md` are short by design: keep
   them that way (patterns only; individual cases go in the page table's
   remarks).
2. **Start-of-session checks:** `python3 scripts/next_page.py --check`. It
   reports uncommitted changes, pages with a page marker whose row isn't
   `done` (a page drafted but not closed), leftover `% TEMP-CLOSE` or
   `% DROPOUT` markers, and an oversized TODO set. Settle each item first:
   inspect uncommitted changes before building on them, and finish a
   half-done page (continue its §7 procedure where it stopped) before new
   work.
3. Find the **first unchecked item** in §5 (Stages) and continue from there.
   Within the page loop, that is the first page not `done`
   (`python3 scripts/next_page.py`).
4. Work in the order given. Pages are processed **strictly sequentially**,
   because each depends on the conventions and context built by the
   previous ones.
5. After every completed unit of work (a checklist item, a page),
   **update the state right away**: tick the item, fill in the page row,
   add what was learned to `kb/`. Never leave state only in the
   conversation.
6. **Batches and commits (page loop).** Work in batches of
   **{{BATCH_SIZE}} pages** (the next `todo` rows, possibly continuing into
   the next part). Within a batch:
   - **commit every {{COMMIT_INTERVAL}} pages**, always at a page boundary,
     after a clean build (§4, `@builder`) and with the page table, `kb/` and
     the state files up to date. Commit message:
     `Pages NNN–MMM (<part>): <short summary>`;
   - at the end of the batch: the notes review with the user (§7 step 8),
     one line in §9, a commit;
   - then **stop and report** to the user (page range, open questions,
     anything surprising), **unless the user has told you in this session to
     work autonomously**. Then go straight on to the next batch, batch after
     batch, until the session's tokens run out or something blocks progress
     that the rules here don't settle (record it in §8, commit, stop). In
     autonomous mode the notes review is postponed: list the batch's open
     notes in §8 instead;
   - always finish the current page (row updated) before a commit or a stop.
   Work outside the page loop (skeleton, bibliography, indexes, consistency
   pass) is committed per checklist item.
7. **Building.** Only `@builder` compiles (§4), and only at commit points and
   when a checklist item needs a build. Never compile while another subagent
   that edits files is running: they share `main.aux`, the log and the PDF.
   While page-loop subagents run, the main session may edit `.tex` files and
   `kb/` (e.g. to apply a user decision) and checks those edits by reading.
8. Durable lessons go into the TODO set or `kb/`, not into agent memory
   outside the project.
9. Ask the user only where these instructions say so, or when something
   blocks progress that the rules here don't settle. Otherwise collect
   questions in §8.
10. **Housekeeping.** §9 gets one line per session (at most ~300
    characters; read only its last ~10 lines). Stage checklist items say
    what remains to be done; progress notes and history go to §9. A
    decision postponed to the end goes to "Last-pass items" in §5,
    Stage 6, as one line.

---

## §1a Document summary

<!-- INIT: every decision made with the user goes into §1a–§1c, with a
one-line reason. Later sessions must not re-ask what is recorded here. -->

- **Document:** {{FULL_BIBLIOGRAPHIC_DESCRIPTION}}
- **Language(s):** {{LANGUAGES}}
- **Kind of source:** {{TYPESET|TYPEWRITTEN|HANDWRITTEN}}, scan quality: {{SCAN_QUALITY_NOTES}}
- **Subject:** {{ONE_PARAGRAPH_SUBJECT}}
- **Outline** (page_idx ranges; provisional until transcribed):
  {{OUTLINE}}
- **Parts** (the units of `PARTS` in `scripts/project_config.py`, each with its
  `.tex` file and, in the split layout, its page-table file):
  {{PARTS_LIST}}
- **Special features:** {{FIGURES_DIAGRAMS_FOOTNOTES_TABLES_INDEXES_ETC}}
- **Existing transcriptions:** {{NONE|TRUSTED_PARTIAL_TRANSCRIPTION_AND_PAGE_RANGE}}
  <!-- INIT: a hand-made or otherwise trusted transcription of part of the
  document (not just another OCR). How it is incorporated, and whether its
  pages still get a scan check, is decided with the user and recorded here;
  once incorporated, the project's own files are authoritative. -->

Subagents read this section for context. Correct it as pages are
transcribed.

---

## §1b Inputs, environment, page geometry

### Inputs

| Role | Path | Notes |
|---|---|---|
| Original scan | `{{SOURCE_PDF}}` | {{PAGES}} pages |
| Primary OCR | `{{OCR_PRIMARY}}` | {{ENGINE}} {{VERSION}}, route: {{ROUTE}}, settings: {{SETTINGS}} |
| OCR exports (secondary reference) | `{{OCR_EXPORTS}}` | Markdown / LaTeX / figure crops |
| Secondary OCR sources | `{{SECONDARY_SOURCES_OR_NONE}}` | consulted by `@checker` for every page |
| Existing trusted transcriptions | `{{EXISTING_TRANSCRIPTIONS_OR_NONE}}` | page range; see §1a |
| Targeted re-runs | `{{RERUN_DIR}}` | bboxes are relative to the crop they were run on |
| Original downloads | `{{ARCHIVES}}` | kept unmodified |

- **How the OCR was produced:** {{OCR_PROVENANCE}}
  <!-- INIT: "by the user before the project" (route if known), or the
  option chosen at initialization: local model (engine, version, tier,
  venv path), web service (engine, API version, settings, date; token
  stored at <path outside the project>, never printed or committed; upload
  confirmed by the user on <date>), the working model's vision
  (OCR_FORMAT = "none"; loop changes in §1c, §4, §7), or the user's own
  tool (pointer to its documentation). Also: whether rescans of pages or
  crops are possible, and with which script. -->

<!-- INIT: if the scan or the OCR arrived in several segments and were
merged, record the segment table (file, page_idx range) and how the merge
was done, and keep the originals unmodified. -->

### Environment

| Purpose | Tool used | Notes |
|---|---|---|
{{ENVIRONMENT_TABLE}}

- **Build command:** `{{BUILD_COMMAND}}`, run only through
  `python3 scripts/build_summary.py` by `@builder` (§4). Also set as
  `BUILD_CMD` in `scripts/project_config.py`.
- **Sandbox notes:** {{SANDBOX_NOTES}}
  <!-- INIT: e.g. "~/.texliveYYYY is allowlisted for writing on purpose
  (LuaLaTeX font cache). Don't remove it." or "TEXMFVAR=.texmf-var is
  set in the build command because the sandbox blocks the user TeX
  cache." -->
- **Git:** {{GIT_SETUP}}
  <!-- INIT: repository yes/no; .gitignore covers regenerable files (page
  images, merged inputs, build artifacts, scratch/). Commit cadence: §0
  item 6. If the directory's owner differs from the agent's user: "call git
  as git -c safe.directory=<path> …" or "safe.directory added globally by
  the user". -->
- **Declined / pending suggestions:** {{DECLINED_OR_PENDING}}

### Page geometry

- PDF page size: {{PAGE_SIZE_PT}} pt; page images: `{{PAGE_IMAGE_DIR}}/pg-NNN.{{EXT}}`, {{IMAGE_SIZE_PX}} px; scale {{SCALE}} px/pt
- Extraction: {{EXTRACTION_METHOD_AND_SPECIAL_CASES}}; verified {{VERIFICATION_RESULT}}
- `page_idx` is 0-based and used everywhere in scripts and markers.
  Printed page numbers appear only in the page table, the page markers and
  notes. Map: {{PRINTED_PAGE_MAP}} (configured in `scripts/project_config.py`).

---

## §1c LaTeX setup, verification level, page-loop settings, translation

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

---

## §2 Transcription rules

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

---

## §3 Project layout and scripts

```
TODO.md                plan, configuration, protocol ({{+ todo/ in the split layout}})
main.tex, refs.bib     the transcription (+ main-{{TGT}}.tex if translated)
chapters/              one file per part, \include'd by main.tex (chapter-file layout only)
figures/               figure files used by the .tex files
kb/                    knowledge base (document-specific)
  conventions.md       notation, terminology, LaTeX representations, label scheme, decisions
  ocr-artifacts.md     recurring OCR misreadings and their resolution
  failure-modes.md     structural OCR failures (dropouts, mis-typed blocks…), seeded from engine notes
  source-errors.md     errors in the original: ID, location, literal text, suggested fix, status
  note-summaries.tsv   one line per note ID: ID <TAB> short summary
  glossary-{{SRC}}-{{TGT}}.md   (translation stage only)
prompts/               subagent prompts (§4)
scripts/               project helper scripts (below)
{{PAGE_IMAGE_DIR}}/    one image per page, pg-NNN.{{EXT}}
{{OCR_DIRS}}           OCR outputs (§1b Inputs)
scratch/               disposable: crops, truncated .tex snapshots, build logs, re-reads
```

### Scripts

<!-- INIT: list every script as adapted and tested, with usage. Drop rows
for scripts not used (e.g. notes_appendix.py if no notes index is wanted). -->

Configuration: `scripts/project_config.py` (paths, OCR format, gap threshold,
suspect block types, parts, printed-page map, page-table location, build
command; OCR service, token path and upload confirmation if the project has
a service). OCR loading: `scripts/ocrlib.py`; running the OCR service:
`scripts/ocrservice.py`. All scripts run from the project root and print
usage with `--help`.

| Script | Usage | Purpose |
|---|---|---|
{{SCRIPTS_TABLE}}

### Markers in the .tex files

- Page marker, one comment line where each scanned page's content begins
  (also mid-paragraph or mid-environment):
  `% === page_idx 007 (printed p. 8) ===`
- Dropout marker, left by `@drafter` where the OCR lost content, resolved
  (filled or removed) by `@checker`:
  `% DROPOUT page_idx 007 y=120-188 (68 pt)`
- Temporary close, at the end of a file when a drafting call stops inside an
  environment; the next `@drafter` deletes both lines and continues the same
  environment:
  ```latex
  % statement continues on the next page (printed p. 9)
  \end{pthm} % TEMP-CLOSE
  ```

---

## §4 Subagents

Subagents start without context. They get their instructions from a file in
`prompts/`, plus a short call-specific message. The page-level ones run one at
a time, as part of the sequential page loop (§7).

Subagents are named here by **role**, never by model. A role is bound to a
concrete model by the assignment table (§4.0). The procedures in §7 use only
the role names. One role per task type: a new role is added to both tables
below in the same edit.

### 4.0 Roles and model assignment

| Role | Task | Prompt file | Sees the scan | Edits |
|---|---|---|---|---|
| `@drafter` | draft the page(s) from the OCR block list | `prompts/page-transcribe.md` | **no** (OCR only) | appends to the `.tex` file |
| `@checker` | verify and fix the draft on the scan (same-page context) | `prompts/page-check.md` | yes | the page in the `.tex` file |
| `@rereader` | independent transcription from the scan (on escalation) | `prompts/page-reread.md` | yes (**no** OCR, no draft) | only `scratch/reread_pNNN.md` |
| `@contexter` | check the page against the document so far and `kb/` | `prompts/context-check.md` | for verification | `.tex` files (this page, and earlier pages when needed) and `kb/` |
| `@builder` | build and summarize | none, message inline (§4.5) | no | nothing |
| `@reviewer` | whole-part consistency review (Stage 6) | `prompts/consistency-review.md` | yes | nothing, reports |
{{OPTIONAL_ROLE_ROWS}}
<!-- INIT: add `@bibber` (bibliography batches, prompts/bib-convert.md) if
that approach was chosen; `@helper` (searches, chores, message inline) if
wanted. -->

**Model assignment** ({{HARNESS_DESCRIPTION}}; user decision {{DATE}}):

| Role | Model | Notes |
|---|---|---|
{{MODEL_TABLE}}
<!-- INIT: default to Anthropic models (reference: drafter, checker,
contexter, rereader → a Sonnet-class model; builder → a Haiku-class model;
reviewer → an Opus-class model; bibber/helper → the session default). If
those aren't available, the skill's subagent reference gives the skill level
each role needs; suggest an assignment from it and confirm it with the user.
Record here how a role is bound to a model in this harness (the exact
model/alias syntax, effort settings). -->

**Harness notes:** {{HARNESS_NOTES_OR_NONE}}
<!-- INIT: anything specific to this harness: concurrency limits, models
known to fail at a task (vision, long outputs, tool use), fallbacks.
Changing an assignment is a user decision; record new findings here, not in
agent memory. -->

### 4.1 Rules for every call

- **Context size:** never hand a subagent the whole document. Page-level
  context is `bash scripts/truncate_tex.sh P <tex file>` (made **fresh,
  right before the call**): the top-level file with the preamble, then the
  part's file cut before page P. Reviews run per part.
- **Always restate in the message** (subagents ignore prompt-file rules that
  aren't repeated): relative paths only; which files it may edit; to read a
  region of the scan, crop it with `python3 scripts/crop_box.py <page_idx>
  <x0> <y0> <x1> <y1> --pad 10` (OCR coordinates in points, page size
  {{PAGE_SIZE_PT}}) or `python3 scripts/crop_page.py <page_idx>`; crops are at
  native resolution, which magnifying can't improve; no ad-hoc image code;
  scratch output only under `scratch/`; no LaTeX compilation.
- Tell a subagent when the main session has changed earlier pages, so it
  re-reads the files.

### 4.2 `@checker`: scan check and same-page fixes (every page)

Inputs: §1a, `kb/*.md`, the fresh `scratch/main_upto_pNNN.tex`, the page's
LaTeX (`bash scripts/page_tex.sh P > scratch/page_pNNN.tex`), the OCR block
list (`python3 scripts/list_boxes.py P`), secondary sources if any, and the
page image, viewed in full first. It **edits the page in the `.tex` file**:

- settles every `% DROPOUT` marker: a real dropout is filled in from the
  scan, a false alarm is removed;
- checks the page's top and bottom lines against the scan (text moved
  across the page boundary, a dropped first or last line), the left margin
  of every display (printed tags), and footnotes;
- fixes OCR misreadings at the level of §1c, decides each `\errnote*`
  (confirmed with a clear intended reading → `\correction` with the
  `\errnote` before it; confirmed, reading still unclear → stays
  `\errnote*` for `@contexter`; misreading → silent fix, note removed;
  reading unsettled → `\ambignote` with the candidates);
- with an OCR service (§1b), may rescan doubtful regions
  (`python3 scripts/ocr_rescan.py`: real dropouts, empty or mistyped
  blocks, math where the OCR and the crop disagree) as a second reading;
  the scan decides;
- reports in at most ~15 lines: changes made, rescans used, open doubts, kb
  suggestions (for `@contexter`), and `ESCALATE` when the page is beyond
  repair from crops.

### 4.3 `@rereader`: independent re-read (on escalation, or at level C)

Inputs: §1a, the fresh `scratch/main_upto_pNNN.tex` (continuity only), the
full page image. **It is never shown the OCR output, the draft or any
rescan.** It writes
a plain structured transcription of the whole page, with uncertain spots
marked, to `scratch/reread_pNNN.md`, and reports one line. `@checker` is then
called again to reconcile the page with that reading.

### 4.4 `@contexter`: context check (every page)

Inputs: §1a, `kb/*.md`, the fresh `scratch/main_upto_pNNN.tex`, the page's
LaTeX, `@checker`'s report (its kb suggestions and open doubts), other parts
via grep, the scan for verification. It **edits** directly:

- the page: notation, terminology and macro consistency with earlier pages
  and `kb/conventions.md`; labels, `\ref`/`\eqref`/`\cite` targets,
  numbering; mathematical and grammatical plausibility (verified on the
  scan before any change); errors in the original that the context
  confirms or settles: `\correction` with its `\errnote`/`\ambignote`
  before it (§2), and every `\errnote` that names a fix the text doesn't
  show yet;
- earlier pages, when this page resolves an earlier `\ambignote` or reveals
  an inconsistency there; every such edit is listed separately in its
  report;
- `kb/`: new conventions, recurring OCR artifacts, failure patterns, rows in
  `kb/source-errors.md`, lines in `kb/note-summaries.tsv`.

Its report to the main session is short (at most ~15 lines): changes to
earlier pages, kb changes, open questions for the user, the page's open
notes.

### 4.5 `@builder`: build (commit points only)

Message: "Run `python3 scripts/build_summary.py --tag <last page_idx>`
{{--expect REGEX for known forward references}} from the project root and
return its output verbatim. Don't run anything else, don't edit files."
The summary (≤ 15 lines) is all that reaches the main session; the full log
is in `scratch/`.

### 4.6 `@reviewer`: whole-part consistency review (Stage 6)

One `@reviewer` per part with `prompts/consistency-review.md`; context from
`bash scripts/truncate_tex.sh 9999 <tex file>` (the whole part), the other
parts available to grep, and `kb/`. It reads fresh, without the bias built up
during the page loop, and reports; the main session evaluates each finding
against the scan before applying it.

---

## §5 Stages

Checklist items say what remains to be done. Progress notes and history go to
§9, decisions to §1 or `kb/`.

### Stage 1 — Onboarding
<!-- INIT: most of these are done during initialization; mark them [x]. -->
- [ ] Original scan and OCR output located, unpacked into the layout of §3, and recorded in §1b Inputs
- [ ] Page images extracted at native resolution and verified (count, duplicates, alignment checked visually)
- [ ] Page geometry and `page_idx → printed page` map recorded (§1b, `scripts/project_config.py`, §6)
- [ ] Scripts adapted and tested (§3)
- [ ] Document survey done, outline and parts written into §1a
- [ ] Secondary sources: {{SECONDARY_SOURCES_TODO_OR_NONE}}
- [ ] Existing trusted transcriptions: {{NONE_OR_WHAT_TO_DO}}

### Stage 2 — LaTeX skeleton
- [ ] Write `main.tex` from the agreed preamble (§1c): note and correction macros, macros for the known notation hot spots, title/author block, the bibliography command at the original's position, `\listoftodos` (optional, at the end). With chapter files: one `\include{chapters/<part>}` per part, and each chapter file holding only an outline comment (sections with their first page_idx), no section stubs: the page loop writes every heading with its label
- [ ] Create an empty `refs.bib` and `kb/note-summaries.tsv`
- [ ] Build cleanly (`@builder`). Fix problems now, not during the loop
- [ ] Record the skeleton's macros and environment names in `kb/conventions.md`

### Stage 3 — Knowledge base
<!-- INIT: kb/ files were created from templates at initialization. -->
- [ ] `kb/failure-modes.md`: check the seeded engine failure modes, and add any already seen during the survey (e.g. pages with empty blocks)
- [ ] `kb/conventions.md`: label scheme, numbering mechanism, statement environments, typographic rules, the notation decisions known so far
- [ ] `kb/ocr-artifacts.md`: any patterns already noticed during the survey

### Stage 4 — Out-of-loop conversions (before the page loop)
- [ ] **Bibliography** (pages {{BIB_PAGES_OR_NONE}}), with the approach agreed in §1c. Done before the page loop, so that citations in the text can be `\cite`d right away. Mark errors in the original as in the text (ID, `kb/source-errors.md`); doubtful readings as `% AMBIG:` comments in `refs.bib` (resolved in Stage 6). Mark these pages `done (out-of-loop)` in §6
- [ ] **Front matter** (title page, abstract(s), table of contents): transcribe if it's separate from the running text. Transcribe a printed table of contents as printed: it is the outline, and it can be compared with a generated one later
- [ ] **Register of numbered objects** (optional, for long documents): from the OCR titles and statement openings, list the expected numbered statements and equations with their pages in `kb/conventions.md` → "Numbered objects"
- [ ] {{OTHER_OUT_OF_LOOP_ITEMS_OR_DELETE}} <!-- INIT: e.g. incorporating an existing trusted transcription, large tables, indexes (if they are to be transcribed early) -->

### Stage 5 — Page loop
- [ ] All pages in §6 `done` (procedure in §7)

### Stage 6 — Consistency pass
- [ ] Remove `\includeonly` (if any) and build the whole document (`@builder`)
- [ ] No undefined references or citations; warnings explained
- [ ] Numbering check: rendered numbers of all sections, statements, and equations match the scan (use the register if one exists)
- [ ] Whole-document review (§4.6), one `@reviewer` per part. Evaluate each finding against the scan and apply the confirmed ones
- [ ] Notation and terminology uniformity across the whole document, compared with `kb/conventions.md`
- [ ] Resolve the remaining `\ambignote`s and `\errnote*`s autonomously where the evidence decides (`bash scripts/list_notes.sh --kind 'ambignote|errnote'`). Then **ask the user** about the rest, all in one list: ID, location, reading, alternatives, recommendation, together with the corrections not yet `approved` in `kb/source-errors*.md` (ask once whether they have the original printed text at hand; reduce approved notes to their final form, §2)
- [ ] Corrections applied consistently (§2): every `\errnote` whose fix is settled has its `\correction`, every `\correction` has its note immediately before it
- [ ] The last-pass items below
- [ ] (optional, ask the user) Index of Transcription Notes: `python3 scripts/notes_appendix.py --check`, then generate it
- [ ] (optional, ask the user; only if there are drawn figures included as crops) Redraw them in TikZ: one or two samples approved first (line weights, gray fills instead of dithering, labels), then the rest with the original crop shown next to each redraw, every label checked against the scan; original images stay in `figures/` (`kb/conventions.md` → Figures)
- [ ] Final build. Update §1a and §9

#### Last-pass items

<!-- One line each: what, where, decided when/by whom. Details go to kb/ or
§1, referenced from the line. Add items as they come up during the project,
including gaps in the author's argument reported by @contexter or @reviewer
(§2): "gap: <place>, <what is missing>"; the user decides whether each gets
an \ambignote. -->

- (none yet)

### Stage 7 — Translation (optional; skip if §1c says no)
- [ ] Confirm source → target languages with the user. Record them in §1c
- [ ] **Ask the user** how errors in the original are handled in the translation (e.g. keep the same `\correction` markup with translated text / translate the corrected reading only / translate literally + note). Record the answer in §1c
- [ ] Build `kb/glossary-{{SRC}}-{{TGT}}.md`: every technical term and fixed phrase (statement names, "proof", connectives) with the chosen translation, consistent with standard usage in the field (research it, e.g. with a subagent or web search). Add a **"Flagged" section** for corner cases: no standard equivalent, dated terms that have since been superseded, author-specific terms, ambiguous terms. Format: thematic sections, each a table `| {{SRC}} term | {{TGT}} rendering | notes (field usage, first page_idx) |`; Flagged entries add the alternatives considered, a recommendation, and the user's decision once given
- [ ] **Show the glossary to the user** and get feedback on the flagged entries. Record the decisions in the glossary. For dated terms, the suggested default is to translate literally and put an `\editnote` naming the modern term at the first use
- [ ] Create `main-{{TGT}}.tex`: same preamble with the language settings switched. Same labels, macros, math, figures, and bibliography. Translate the prose (and note texts) part by part, faithfully, using the glossary. Never alter math
- [ ] Build cleanly. Check against `main.pdf`: same page count (roughly), same numbering, same labels, all references resolved
- [ ] Spot-check by a subagent: a few sections compared side by side for meaning and glossary consistency

### Stage 8 — Packaging (only if requested)
- [ ] `{{STEM}}.zip` containing: built PDF(s), `.tex` sources (with `chapters/`), `refs.bib`, and only the figure files actually referenced (`grep -o '\\includegraphics[^}]*}' main*.tex chapters/*.tex`)
- [ ] Exclude: the original scan, `kb/`, `scratch/`, OCR outputs, build artifacts (`.aux`, `.log`, `.bcf`, `.fdb_latexmk`, …)
- [ ] Check with `unzip -l`. Paths must be relative and the archive must rebuild on its own

---

## §6 Page table

Status: `todo` · `in progress` · `done` · `done (out-of-loop)`. "Notes" =
number of open `\ambignote`/`\errnote*` on the page. "Remarks" = anything the
next page or the consistency pass should know (OCR failures met on this page,
things deferred), in a few words. After changing a row, run
`python3 scripts/next_page.py --update`.

<!-- INIT: rows from `python3 scripts/gen_page_table.py --inject TODO.md`; check the printed-page column against the scan. -->

| page_idx | printed | content | status | notes | remarks |
|---|---|---|---|---|---|
{{PAGE_ROWS}}

---

## §7 Page loop procedure (repeat for the next `todo` page P)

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

---

## §8 Open questions for the user

<!-- Collected here between sessions instead of interrupting the loop,
unless something blocks progress. Remove a question once it is answered and
its decision is recorded where it belongs (§1, kb/). -->

- (none)

---

## §9 Session log

Append-only, newest at the bottom, one line per session (at most ~300
characters). Read only the last ~10 lines.

| date | session summary |
|---|---|
| {{INIT_DATE}} | Initialized with the math-ocr-latex skill: {{INIT_SUMMARY}} |
