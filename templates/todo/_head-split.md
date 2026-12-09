<!--
TEMPLATE for the project's TODO.md, split layout (math-ocr-latex skill):
this skeleton + todo/*.md + todo/pages/<part>.md.
GENERATED from templates/todo/ by tools/build_todo_templates.py: edit the
pieces there, not templates/TODO-split.md.
At initialization:
- Copy templates/todo/*.md (not the _*.md pieces) to todo/, and
  templates/todo/pages/PART.md to todo/pages/<name>.md for each part in
  PARTS (scripts/project_config.py).
- Replace every {{PLACEHOLDER}} in all of them. Follow and then DELETE every
  "INIT:" comment.
- The structure (§ numbers, files, sub-sections) is a starting point: adapt it
  to the project, and keep the section map below in step with it.
- Later sessions don't have the skill and rely only on these files, kb/,
  prompts/, and scripts/.
-->

# TODO — {{DOCUMENT_SHORT_TITLE}}

This project transcribes `{{SOURCE_PDF}}` into LaTeX. This file is the
**skeleton**: the reading order, the section map, the progress table, and the
session protocol (§0). The details live in `todo/`, in small files that are
read one at a time. **Don't read all of `todo/` at the start of a session.**

## Reading order for a session

1. This file (it is short).
2. `kb/conventions.md`, `kb/ocr-artifacts.md`, `kb/failure-modes.md`.
3. `python3 scripts/next_page.py --check`: start-of-session checks (§0 item 2),
   progress per part, and the next page with the page-table file that holds
   its row.
4. For the page loop: `todo/loop.md` (§7), `todo/rules.md` (§2), and only the
   page-table file named in step 3. Read the other files only when the
   procedure points to them or the task needs them.

## Section map

| § | Heading | File |
|---|---|---|
| 0 | Session protocol | this file |
| 1a | Document summary | `todo/config-document.md` |
| 1b | Inputs, environment, page geometry | `todo/config-environment.md` |
| 1c | LaTeX setup, verification level, page-loop settings, translation | `todo/config-latex.md` |
| 2 | Transcription rules | `todo/rules.md` |
| 3 | Project layout and scripts | `todo/scripts.md` |
| 4 | Subagents | `todo/subagents.md` |
| 5 | Stages | `todo/stages.md` |
| 6 | Page table | `todo/pages/<part>.md`, one file per part (status below) |
| 7 | Page loop procedure | `todo/loop.md` |
| 8 | Open questions for the user | `todo/questions.md` |
| 9 | Session log | `todo/log.md` |

### Progress (§6)

Generated: run `python3 scripts/next_page.py --update` after each page (at
least before each commit). Don't edit it by hand.

<!-- STATUS:BEGIN -->
<!-- STATUS:END -->

**State files** ("this file" in §0): the page-table files, `todo/stages.md`,
`todo/log.md`, `todo/questions.md`. A new decision goes into the matching
`todo/` file or `kb/`. Keep every file small: split one when it passes ~250
lines or ~12k characters (page tables by page range; add the new file to
`PARTS` in `scripts/project_config.py`). `next_page.py --check` reports
files over the limit.

---

