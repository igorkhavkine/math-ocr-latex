# §6 Page table — {{PART_NAME}} (page_idx {{FIRST}}–{{LAST}}, `{{PART_TEX}}`)

_Part of the TODO set; the section map and the reading order are in `TODO.md`._

Status: `todo` · `in progress` · `done` · `done (out-of-loop)`. "Notes" =
number of open `\ambignote`/`\errnote*` on the page. "Remarks" = anything the
next page or the consistency pass should know (OCR failures met on this page,
things deferred), in a few words. After changing a row, run
`python3 scripts/next_page.py --update`.

<!-- INIT: rows from `python3 scripts/gen_page_table.py --part <name>
--inject <this file>`; check the printed-page column against the scan. -->

| page_idx | printed | content | status | notes | remarks |
|---|---|---|---|---|---|
{{PAGE_ROWS}}
