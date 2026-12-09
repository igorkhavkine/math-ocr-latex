# §5 Stages

_Part of the TODO set; the section map and the reading order are in `TODO.md`._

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
