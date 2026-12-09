# Errors in the original — {{DOCUMENT_SHORT_TITLE}}

Typos, wrong references, sign errors, misspelled names, and other
mistakes **in the original document itself**, confirmed on the scan and
not OCR misreadings (those are fixed silently and, if recurring, logged in
`ocr-artifacts.md`). Each gets a row here. During the page loop the text
carries `\correction{<printed>}{<fixed>}` with its `\errnote[ID]` once the
error is confirmed and the intended reading is clear; until then the printed
text with `\errnote*[ID]`, or with an `\ambignote[ID]` if the intended
reading is unsettled (see `conventions.md`).

Status: `unconfirmed` (`\errnote*`, printed text kept) · `corrected`
(`\correction{…}{…}` applied, with its working note) · `approved` (the user
approved the correction; its note reduced to the final form) · `ambignote` (intended reading
unsettled, printed text kept) · `kept` (deliberately left as printed on the
user's instruction) · `withdrawn` (turned out not to be an error; note
removed). **A row with a suggested correction that is still `unconfirmed`
after its page is checked is a defect**: confirm it and apply the
correction, or make it an `ambignote`.

| ID | page_idx (printed) | Location | Literal text | Suggested correction | Evidence | Status |
|---|---|---|---|---|---|---|

<!-- Example row:
| qkt | 12 (p. 13) | proof of Satz 1.9, line 3 | "folgt aus 1.8.(ii)" | `\ref{thm:1.9}.\eqref{thm:1.9(ii)}` | (ii) of 1.8 doesn't exist; content matches 1.9(ii); same in dots.ocr and the scan | corrected |
-->
