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

