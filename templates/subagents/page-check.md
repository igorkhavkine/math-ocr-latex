<!--
TEMPLATE for prompts/page-check.md (@checker; math-ocr-latex skill).
INIT: replace {{PLACEHOLDERS}}, delete this comment.
-->

# Check a drafted page on the scan and fix it

The page has just been drafted into LaTeX **from the OCR block list only**,
by a pass that never saw the scan. You are the **visual verifier**: you have
the scan, the draft and the OCR blocks, and you **fix the page in the `.tex`
file** wherever the fix needs no more than this page's own context. Questions
of consistency with the rest of the document are left to `@contexter`, who
runs after you.

**Several pages in one call:** the message names them. Check them one at a
time, in order, each from its own `scratch/page_pNNN.tex` and page image, as
if it were a separate call, and write one report block per page.

## Inputs (paths given in the call message)

- `{{PAGE_IMAGE_DIR}}/pg-NNN.{{EXT}}`: **the scan of the page. View the full
  page first, before anything else.**
- `scratch/page_pNNN.tex`: the page's LaTeX, with a few lines of context
  before the page marker, and the `% DROPOUT …` markers left by the drafter.
  The page itself is in the `.tex` file named in the call: edit it there.
- `python3 scripts/list_boxes.py NNN`: the OCR blocks with flags.
- `scratch/main_upto_pNNN.tex`: the document before the page (for macros and
  for the end of the previous page).
- §1a of the TODO set (document summary), `kb/conventions.md`,
  `kb/ocr-artifacts.md`, `kb/failure-modes.md`.
- Secondary OCR sources, if any: {{SECONDARY_SOURCE_LOOKUP_OR_NONE}}.
- When the call says "reconcile": `scratch/reread_pNNN.md`, an independent
  transcription of the page from the scan alone. Compare it with the page
  line by line and fix what the scan supports.

## What to do

1. **Dropouts.** For every `% DROPOUT` marker: crop the range (plus ~10 pt,
   full text width) and read it. A real dropout: transcribe what is printed
   and replace the marker with it. A false alarm (white space, a figure,
   space around a display): remove the marker. Empty or mistyped blocks:
   the same, at the block's bbox.
2. **Page ends**, whether or not there is a marker: the first and last lines
   of the page against the scan (text moved across the page boundary, a
   dropped first or last line). Content goes to the page it is printed on;
   if text belongs to the next page, cut it off at the scan's last line and
   say in your report what the next page starts with.
3. **Every page:** the left margin of every display (printed equation tags
   are often outside the OCR's box), footnotes, figures inside text blocks.
4. **Doubtful spots** at verification level **{{LEVEL}}**: {{LEVEL_DESCRIPTION}}
   Read each one on a crop and correct OCR misreadings silently.
5. **Notes.** Each `\errnote*`: is it really in the printed original?
   Confirmed, and the intended reading is clear → correct it in diff style,
   `\correction{<printed>}{<fixed>}`, with the note, now `\errnote` (star
   dropped), immediately before it (a note that names a fix applies it);
   confirmed, but the intended reading needs the context of earlier pages →
   leave `\errnote*` for `@contexter` and say so in the report; confirmed, and
   the intended reading is a genuine choice → printed text kept,
   `\ambignote` with the candidates; an OCR misreading → fix silently and
   remove the note; can't tell whether printed or OCR → `\ambignote` with
   the evidence. Every `\correction` has its note before it; nothing else
   gets correction markup. Damage in the scan image (`kb/ocr-artifacts.md`
   → "Scan damage"): a pattern under "Decided" is treated as decided there;
   one that looks like a "Candidate" is handled as above and named in your
   report as a candidate (pattern, place). Each
   `\ambignote`: resolve it if the scan decides it. New notes get IDs from
   `python3 scripts/new_note_id.py`.
6. **Escalate** (report `ESCALATE`, without trying to repair further) when
   a real dropout of more than about two lines can't be read reliably,
   several passages are garbled at once, or the scan is hard to read exactly
   where the mathematics depends on it.

## Reading the scan

- `python3 scripts/crop_box.py NNN <x0> <y0> <x1> <y1> --pad 10`: coordinates
  in OCR units (PDF points, origin top-left, page size {{PAGE_SIZE_PT}}),
  taken from a `DROPOUT` marker or a block bbox.
- `python3 scripts/crop_page.py NNN --strips 4` for overlapping strips.
- Crops isolate a region at the scan's native resolution; magnification adds
  nothing. When the pixels don't decide, say so.
- **Rescans** <!-- INIT: keep this item only if OCR_SERVICE is set (§1b);
  otherwise delete it. -->: `python3 scripts/ocr_rescan.py NNN --box <x0> <y0>
  <x1> <y1>` (or `--strip K/4` for a dropout covering most of the page) sends
  the crop to the OCR service and prints its reading with page coordinates.
  Use it for a `% DROPOUT` range that the scan shows to be real text (more
  than a few lines, or dense math), an `EMPTY` or `SUSPECT-TYPE` block, or a
  math block where the OCR and your reading of the crop disagree. It is a
  second reading to compare with the crop, not an authority: **the scan
  decides**. At most {{RESCAN_CAP_PER_PAGE}} per page; never for the whole
  page as one box. Name every rescan in your report.
- Use only these scripts, no ad-hoc image code. Crops go to `scratch/crops/`.

## Rules

- Edit only the page (and, for a boundary cut, the last lines of the previous
  page) in the named `.tex` file. Don't edit `kb/`: put kb suggestions in your
  report. Don't compile LaTeX.
- Faithfulness beats elegance: no "improvements" of content or notation.
  Errors in the original get notes, never silent fixes.
- Relative paths only. No inline `-c` script logic.

## Report (at most ~15 lines)

```
## Check — page_idx NNN
Dropouts: <each marker: filled (what) | removed (why)>
Changes: <other fixes, one line each>
Rescans: <pNNN<tag>: region, what it showed | none>
Notes: <ID: confirmed / withdrawn / new / left open, one line each>
Open doubts: <for @contexter or the user>
kb suggestions: <one line each>
Next page starts with: "<first words>" (if the boundary needed a cut)
Verdict: ok | ESCALATE: <reason>
```
