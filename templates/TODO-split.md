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
