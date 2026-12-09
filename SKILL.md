---
name: math-ocr-latex
description: Initialize a project that turns a scanned mathematical document (handwritten notes, typewritten or typeset article/book) into a faithful, corrected LaTeX transcription, starting from an initial OCR pass (e.g. MinerU), or producing one with a local or web OCR service or the model's own vision. Interactively surveys the environment, locates and unpacks the scan and OCR output, agrees on LaTeX setup and the subagent model assignment with the user, and writes a detailed, self-driving TODO set (TODO.md, optionally split into todo/ files) plus a project-local scripts/ directory that later sessions follow autonomously. Use when starting OCR-to-LaTeX work on a new scanned math document.
---

# Math OCR → LaTeX: project initialization

## What this skill produces

This skill runs **once per OCR project**, in the directory where the
project will live (the *project directory*). Its output is:

1. **The TODO set**: a structured, detailed, self-contained work plan.
   Later sessions do **not** load this skill. They read the TODO set,
   which says how to work, records every decision made here, and holds
   checklists for all remaining stages. Anything a later session needs
   must be written into the TODO set or a project file. Don't point to
   this skill's directory. Two layouts, with the same § numbering:
   - **single file** `TODO.md` (the default), from `templates/TODO.md`;
   - **split**: a short skeleton `TODO.md` (reading order, section map,
     progress table, session protocol) plus `todo/*.md` and one page
     table per part in `todo/pages/`, from `templates/TODO-split.md` and
     `templates/todo/`. Suggest it to the user for documents of several
     hundred pages. A project that starts with a single file gets the
     suggestion later, when the file has grown too large (the protocol
     and `next_page.py --check` say when and how).
2. **`scripts/`**: project-local helper scripts, copied from this skill's
   `scripts/` and adapted (or reimplemented) for the tools available in
   this environment, then tested against this project's actual files.

Because later sessions can't read this skill's `templates/`, initialization
also copies the rest of what they need into the project:

3. **`kb/`**: the knowledge-base files, from `templates/knowledge-base/`,
   seeded with the OCR engine's known failure modes, plus an empty
   `kb/note-summaries.tsv`.
4. **`prompts/`**: the subagent prompts, from `templates/subagents/`.

Content work (the LaTeX skeleton, bibliography, pages) is done in the
stages listed in the TODO set, not by this skill. The exception is any step
whose result is needed to make a decision with the user (e.g. unpacking
the OCR output to look at the document's structure). Do those steps
during initialization and record them in the TODO set as already done.

## Ground rules for initialization

- **Handle every contingency interactively.** Ask the user whenever
  something can't be settled from the files themselves: which file is
  the scan, where the OCR output is, which of several candidates to use,
  whether to install a tool, which document class to use. Propose a
  default and say why. Don't guess file locations, and don't silently
  pick between real alternatives.
- **Record every decision** (with a one-line reason) in the TODO set's
  configuration sections (§1a–§1c) as you go, so nothing depends on this
  conversation.
- Use **relative paths** in everything written to the project, so the
  project can be moved.
- Don't run non-trivial logic as inline `python3 -c` / `bash -c`
  one-liners. Put it in a file under `scripts/` and run that.
- Focus: scanned documents whose OCR is expected to be imperfect.

## Procedure

Work through these steps in order. Each one names the reference file
with the details. Load a reference only when you reach its step.

### 1. Survey the environment → `references/environment.md`

- Check which tools are available: PDF/image tools (poppler-utils,
  Python + Pillow, optionally PyMuPDF), TeX tooling (`lualatex`,
  `pdflatex`, `latexmk`, `biber`, `bibtex`), helpers (`unzip`, `jq`),
  and git.
- Detect whether a sandbox is active and what it blocks. Common example:
  LuaLaTeX needs write access to the TeX user cache
  (`kpsewhich -var-value TEXMFVAR`, e.g. `~/.texliveYYYY` for TeX Live YYYY).
- **Suggest** fixes to the user: tools to install (with the command for
  their platform) and `.claude/settings.local.json` changes (e.g. adding
  the TeX cache to `sandbox.filesystem.allowWrite`). Don't change
  settings or install anything yourself unless the user asks. Record
  what's available, what was declined, and what replaces it.
- If the project directory isn't a git repository, offer `git init`, and
  suggest a `.gitignore` for regenerable files.

### 2. Onboarding: locate and unpack inputs → `references/ocr-engines/`, `references/initial-ocr.md`

- Locate the original scan (PDF) and the initial OCR output. Ask the
  user if it's ambiguous or missing.
- **No OCR output yet** → `references/initial-ocr.md`: explain the options
  (a specialized OCR model run locally, a specialized OCR web service, the
  working model's own vision, or a tool the user suggests, for which ask
  for its documentation), let the user choose, and run the first pass with
  a project script. Nothing is uploaded without the user's explicit
  confirmation. Identify the OCR engine and follow
  its reference file (`references/ocr-engines/mineru.md`). For an engine
  without a reference file, ask the user what it produces, inspect the
  output format, and write equivalent onboarding notes into the TODO set.
- Unpack archives into a predictable layout (subdirectories as needed),
  and identify the primary machine-readable output (e.g. MinerU's
  `para_blocks` JSON) and any secondary ones (Markdown, LaTeX export,
  figure crops, targeted re-runs, other OCR engines' output).
- If the scan and OCR come in several segments, merge them
  (`references/ocr-engines/README.md` → "Inputs in several segments").
- Ask whether any part of the document already exists as a **trusted
  transcription** (hand-made, not just another OCR). Record it with its
  page range; how to incorporate it is decided with the user.

### 3. Extract and verify page images → `references/page-images.md`

- Extract one image per page at native resolution with
  `scripts/extract_pages.py` and check them with
  `scripts/verify_pages.py`. These need the step 6 config filled in
  early: copy `scripts/` and edit `project_config.py` here already.
  Handle known pitfalls: raw CCITT output, duplicated or misaligned
  images. Verify there is exactly one image per page and that images
  line up with the OCR's page indices.
- Record page count, page size in PDF points, image size in pixels, the
  resulting scale factor, and the `page_idx → printed page` map (in
  `project_config.py`).

### 4. Quick look at the document → `references/document-survey.md`

From the OCR output plus a few page images, determine:

- language(s), kind of source (handwritten / typewritten / typeset), and
  scan quality. Use these to choose the **verification level** for the
  page loop (how closely `@checker` reads the scan; level C adds an
  independent re-read of every page);
- structure: title/front matter, table of contents, section numbering,
  theorem-like environments and their numbering, equation numbering,
  figures and diagrams, large tables, code, bibliography, indexes;
- the document's **parts** (chapter-sized units with page_idx ranges):
  they become `PARTS` in `project_config.py`, the chapter files, and in
  the split layout the page-table files;
- anything that will need special handling, such as typewriter
  conventions (underlining used for emphasis) or hand-drawn symbols.

### 5. Agree on the LaTeX setup and the page loop with the user → `references/latex-setup.md`, `references/subagents.md`

Propose initial choices based on step 4 and confirm them with the user:

- engine: **LuaLaTeX** preferred (native Unicode, `fontspec`); pdfLaTeX if
  that's all that's available or the user prefers it;
- files: **chapter files** (`\include`d by `main.tex`) whenever the
  document has chapters of several tens of pages, otherwise one
  `main.tex`. When builds get slow, `\includeonly` restricts them; never
  commenting out `\include` lines. Explain why to the user when it comes
  up (`latex-setup.md`);
- document class and main packages (language support, math, theorem
  environments, graphics, diagrams, hyperref, note macros with IDs);
- **bibliography**: discuss the best approach for this document (size,
  label style, grouping; direct transcription or subagent batches;
  rendering; key scheme). **biblatex + biber** recommended (BibTeX as a
  fallback), keys closely matching the printed labels. It is converted
  before the page loop;
- label scheme: LaTeX labels and numbering reproduce the printed
  section, theorem, and equation numbers; every numbered statement is
  labelled;
- notation for marking (a) unresolved ambiguities and (b) errors in the
  original: the note macros of `references/conventions.md` (`\ambignote`,
  `\errnote`/`\errnote*`, with IDs from `scripts/new_note_id.py`), and
  `\correction` for corrections. These are fixed rules, not questions for
  the user: a confirmed error with a clear intended reading is corrected
  in diff style during the page loop, always with its note immediately
  before it; only corrections get markup. Tell the user the rule; change
  it only on their instruction;
- **indexes**, only if the document has any: ask whether to transcribe,
  generate, or combine both (`references/back-matter.md`), and copy the
  relevant know-how into `kb/conventions.md`;
- **page-loop settings**: propose them from the survey and ask the user
  to confirm or change them:
  - *pages per call* of `@drafter`, `@checker` and `@contexter`
    (`@rereader` always works on one page): 3 for a clean typeset scan with
    largely correct OCR (level A), 2 for dense math or a poorer scan
    (level B), 1 for typewritten or handwritten sources (level C);
  - *commit interval* (also the build interval): the smallest multiple of
    the pages per call that is at least 10 (10, 10, 12 for 1, 2, 3 pages
    per call);
  - *batch size*, after which the session stops and reports unless told to
    work autonomously: three commit intervals (30, 30, 36);
- **subagent models** (`references/subagents.md`): default to Anthropic
  models. If they aren't available, suggest an assignment from the
  reference assignments and general information about the available
  models, and get it confirmed. Offer a calibration test; don't run one
  unprompted;
- whether a translation will be wanted, and from/to which languages. It
  can be left undecided; the TODO set then keeps the translation stage as
  optional;
- the TODO layout: single file, or split for documents of several
  hundred pages (suggest the split then).

The "LaTeX know-how" section of `latex-setup.md` holds solutions to
problems met in earlier projects; offer them when the problem comes up,
don't impose them.

### 6. Prepare `scripts/` → `references/scripts.md`

- Copy the reference scripts from this skill's `scripts/` into the
  project's `scripts/`, and fill in `scripts/project_config.py` (paths,
  OCR format, suspect block types, parts, printed-page map, blank pages,
  page-table location, build command). OCR-format support lives in
  `scripts/ocrlib.py`, so add a loader there for an unsupported engine.
- If a script's tool is missing and the user won't install it, or
  prefers something else, **rewrite the script** for the available tools
  with the same interface.
- Test each script against this project's real files, and list each one
  with its usage in the TODO set's §3.

### 7. Write the TODO set, `kb/`, `prompts/` → `templates/`

- **Single layout:** copy `templates/TODO.md` to `TODO.md`. **Split
  layout:** copy `templates/TODO-split.md` to `TODO.md`,
  `templates/todo/*.md` (not the `_*.md` pieces) to `todo/`, and
  `templates/todo/pages/PART.md` to `todo/pages/<name>.md` for each part;
  set `PAGE_TABLE = "todo/pages"` in `project_config.py`.
- Fill in everything found and decided above. Replace every
  `{{PLACEHOLDER}}`, follow and then delete every `INIT:` comment, and
  mark steps already done during initialization as done. The structure
  (§ numbers, sub-sections, files) is a starting point: adapt it to the
  project and keep the section map in step.
- Fill the page table(s) with `scripts/gen_page_table.py --inject …`
  (once for `TODO.md`, or once per part file with `--part`), check the
  printed-page column, then run `python3 scripts/next_page.py --update`.
- Single layout: record the size of the finished `TODO.md` (lines,
  characters) as `TODO_INIT_SIZE` in `project_config.py`.
- Copy `templates/knowledge-base/*` to `kb/`, and create an empty
  `kb/note-summaries.tsv`. Fill `kb/conventions.md` with the conventions
  from `references/conventions.md` in their agreed form (macros, label
  scheme, language, references, indexes if any). Paste the engine's
  failure modes and the engine-independent ones into
  `kb/failure-modes.md`.
- Copy `templates/subagents/*` to `prompts/` (`bib-convert.md` only if
  the bibliography is converted by `@bibber`), adapted to this project's
  paths, scripts, conventions, and verification level.
- Create `scratch/` (disposable files) and `figures/` (and `chapters/`
  for chapter files).
- Read the TODO set once as a fresh session would, following its reading
  order. Everything needed to continue must be in the project, with no
  reference back to this skill.

### 8. Hand over

- Offer to create a minimal `AGENTS.md`/`CLAUDE.md` in the project
  directory telling future sessions to "read `TODO.md` first and follow
  its reading order and session protocol".
- Offer an initial commit.
- Summarize for the user: what was set up, what they declined or have
  yet to do (installs, settings), and how to continue (start a session
  in the project directory and say "continue with TODO.md"; say "work
  autonomously" to skip the stop after each batch).

## Stages that the TODO set drives (after initialization)

The detailed procedures go in the template. In summary:

1. **Onboarding**: finish anything not done during initialization.
2. **LaTeX skeleton**: a preamble, and either section stubs (single
   file) or `\include`d chapter files with an outline comment. Check that
   it compiles.
3. **Knowledge base**: per-document files for OCR artifacts and failure
   patterns, notation and terminology conventions, errors in the
   original, and note summaries, so the output stays consistent.
4. **Out-of-loop conversions** before the main loop. Bibliography first,
   with keys matching the printed citation labels. Also the front matter,
   existing trusted transcriptions, and anything else that later pages
   cite.
5. **Main page loop**, one scanned page at a time and strictly in order:
   - `@drafter` drafts the page from the OCR block list alone and marks
     what the OCR lost (`% DROPOUT`);
   - `@checker` verifies and fixes it on the scan with same-page context,
     escalating to an independent re-read by `@rereader` when needed;
   - `@contexter` checks it against the document so far and the
     knowledge base, fixes, and updates `kb/`;
   - the main session closes the page; `@builder` builds at each commit
     point; at the end of each batch the open notes are reviewed with the
     user.

   The goal is pages that won't need revising as later pages are added.
6. **Consistency pass**: full build, numbering check, a whole-document
   review per part, remaining notes settled with the user, the collected
   last-pass items, optionally an Index of Transcription Notes.
7. **Translation** (optional): record the language pair and build a
   terminology glossary. Review its corner cases with the user, and ask
   how errors in the original should be handled. Then translate,
   keeping the LaTeX structure.
8. **Packaging** (optional).

## Bundled resources

- `references/`: details for each initialization step (loaded as needed);
  `references/initial-ocr.md` covers producing the OCR when there is none
  yet (local model, web service, the model's own vision, a tool of the
  user's choice); `references/ocr-engines/` has one file per supported OCR
  engine (with "Running it" where the project can run it) plus
  engine-independent failure modes and the segment-merging procedure.
- `references/conventions.md`: the transcription rules (fidelity, notes,
  corrections, cross-references), pasted into the project's
  `kb/conventions.md`.
- `references/latex-setup.md`: LaTeX choices, tested macros, and the
  "LaTeX know-how" collection.
- `references/subagents.md`: roles, reference model assignments, how to
  choose models.
- `references/back-matter.md`: contents and indexes know-how.
- `templates/TODO.md` (single layout) and `templates/TODO-split.md` +
  `templates/todo/` (split layout). `templates/TODO.md` and
  `templates/TODO-split.md` are generated from the pieces in
  `templates/todo/` by `tools/build_todo_templates.py` (a maintainer tool,
  not copied into projects): edit the pieces, then rerun it.
- `templates/knowledge-base/`: `conventions.md`, `ocr-artifacts.md`,
  `failure-modes.md`, `source-errors.md` starter files.
- `templates/subagents/`: `page-transcribe.md` (`@drafter`),
  `page-check.md` (`@checker`), `page-reread.md` (`@rereader`),
  `context-check.md` (`@contexter`), `consistency-review.md`
  (`@reviewer`), `bib-convert.md` (`@bibber`, optional).
- `scripts/`: reference implementations of the project helper scripts.
