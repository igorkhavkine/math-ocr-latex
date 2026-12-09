# §4 Subagents

_Part of the TODO set; the section map and the reading order are in `TODO.md`._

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
