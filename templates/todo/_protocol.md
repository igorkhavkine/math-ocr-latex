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

