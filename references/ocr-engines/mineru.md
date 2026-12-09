# MinerU

MinerU (OpenDataLab) runs a layout model followed by text/formula
recognition per block. Its output is good on clean typeset pages and
uneven on typewritten or handwritten scans. Its typical failures are
whole blocks dropped silently, not just wrong characters.

## 1. Obtaining output

Ask the user which route they used (or will use). Don't assume.

- **mineru.net web app**: downloads look like
  `MinerU_<name>__<timestamp>.json` (the "middle" JSON, see §4) plus
  optional exports such as `MinerU_latex_<name>_<id>.zip` (a `.tex` +
  `images/`) and `MinerU_markdown_…`. Image paths inside the JSON may be
  CDN URLs, so use the images from the LaTeX/Markdown export zip instead.
- **Gradio demo** (Hugging Face `opendatalab-mineru.hf.space`, ModelScope
  `opendatalab-mineru.ms.show`, or the iframe at
  `opendatalab.github.io/MinerU/demo/`): returns one zip containing
  `<name>.md`, `<name>_middle.json`, `<name>_content_list.json`,
  `<name>_content_list_v2.json`, `<name>_model.json`,
  `<name>_layout.pdf`, `<name>_origin.pdf`, `images/`. The demo can be
  driven through a browser-automation MCP server (upload → convert → wait
  for the `.zip` link → download), but element IDs change with app
  versions. Treat this as a fragile, user-supervised procedure. Disable
  "table recognition" for math text: it tends to turn formula-dense
  regions into empty tables.
- **Local CLI**: MinerU 3.x (`mineru -p <pdf> -o <outdir>`) wrote the same
  file set as the demo under `<outdir>/<name>/<backend>/`; MinerU 4.x has a
  new CLI and new file names (see "Running it" below).
- **API** (mineru.net, with a token): see "Running it" below.

Record in `TODO.md`: route, backend and version (`_backend`,
`_version_name` keys of the middle JSON, e.g. `hybrid` / `3.4.4`), and
any non-default settings used (table recognition off, OCR language).

### Running it (initial pass, rescans)

Checked against the MinerU docs in December 2026 (MinerU 4.x); check the
current docs before the first run, since commands and limits change
between major versions.

**Locally** (`initial-ocr.md`, option 1):

- Python `>=3.11,<3.15` (3.12 recommended), in its own virtual
  environment: `uv venv --python 3.12 .venv-mineru` and
  `uv pip install -U "mineru>=4.0,<5"` (or `python -m pip install …`).
  Optional extras (`torch`, `full`) only for heavier tiers or
  high-throughput serving; don't use 3.x extras such as `[all]`.
- Linux, macOS, Windows; uses an NVIDIA, AMD, Intel or Apple GPU when
  present, otherwise the CPU (fine for an article, slow for a book).
- Models (~2–3 GB) download on the first run, or ahead of time:
  `mineru-kit models download --tier standard` (`--source huggingface` or
  `modelscope`; env `MINERU_MODEL_SOURCE`; stored under `~/.mineru`).
- Parse: `mineru-kit parse <input.pdf> -o <outdir> --format zip --tier standard`
  (tiers `flash`, `basic`, `standard`, `advanced`; pages with
  `--pages "1-5,8"`). Images (png, jpg, …) are accepted as input, which is
  what rescans of crops use.
- Output: `markdown.md`, `middle_json.json` (the middle JSON, primary),
  `structured_content.json`, `images/`. Check the middle JSON's structure
  against §4 with `inspect_ocr.py` before relying on it (the 4.x names
  differ from 3.x; adapt the loader in `ocrlib.py` if fields moved).
- A local HTTP server exists too (`mineru-kit api-server --host 127.0.0.1
  --port 8000`, OpenAPI at `/docs`), as does a web UI (`mineru-kit webui`).

**Web API** (`initial-ocr.md`, option 2), API v4 at `https://mineru.net/api/v4`:

- The user creates the token on mineru.net's API management page and
  stores it outside the project (`initial-ocr.md` → Credentials). Header:
  `Authorization: Bearer <token>`.
- Local files: `POST /file-urls/batch` with JSON
  `{"files": [{"name": "<file>", "data_id": "<id>", "is_ocr": true,
  "page_ranges": "…"}], "model_version": "vlm", "language": "en",
  "enable_formula": true, "enable_table": true}` → `data.batch_id`,
  `data.file_urls` (signed upload URLs, valid 24 h). PUT the file bytes to
  its URL **without** an Authorization or Content-Type header; the upload
  starts the extraction (no submit call).
- Poll `GET /extract-results/batch/{batch_id}` (every ~10 s) until the
  item's `state` is `done` or `failed` (others: `waiting-file`, `pending`,
  `running`, `converting`); on `failed` record `err_msg`. On `done`
  download `full_zip_url`.
- Parameters: `model_version` `pipeline` (default) or `vlm`
  (recommended); `is_ocr` (default false: set it true for scans and
  images); `enable_formula`, `enable_table` (default true); `language`
  (default `ch`: set it); `page_ranges` (`"2,4-6"`); `extra_formats`
  (`docx`, `html`, `latex`); `data_id` (≤ 128 chars of letters, digits,
  `_-.`).
- Result zip: `layout.json` (the middle JSON, primary), `full.md`,
  `*_content_list.json`, `*_model.json`, `images/`. A December 2026 run
  reported backend `hybrid`, version 3.4.4 inside `layout.json`.
- Limits (the Chinese and English docs disagree; check before a long
  document): 200 MB per file, 200 or 600 pages per file, a daily
  priority quota of 1000–2000 pages; rate limits far above what a project
  needs. Accepted: PDF and images (png, jpg, jp2, webp, gif, bmp), office
  formats.
- Hosts to allowlist: `mineru.net` plus the storage hosts in the signed
  upload URL and in `full_zip_url` (take them from the first responses).
- A token-free "agent" API exists (`/api/v1/agent/parse/…`) but returns
  Markdown only, without the middle JSON: not suitable as primary OCR.

## 2. Recognizing it

- Middle JSON: top-level keys `pdf_info`, `_backend`, `_version_name`
  (+ `_ocr_enable`, …). Either `*_middle.json` or `MinerU_*__*.json`.
- `*_content_list.json`: a flat list of `{type, text|img_path|…, bbox,
  page_idx}`; **bbox normalized to 0–1000** of the page.
- `*_content_list_v2.json`: per-block typed structure, bbox normalized.
- `*_model.json`: raw layout detections, bbox normalized to 0–1, no
  content. Not useful for transcription.
- `*.md` / `MinerU_latex_*.tex`: whole-document renderings without page
  boundaries. Use them as a secondary reference and as the source of
  `images/`.
- Supplementary targeted re-runs: additional middle JSONs for a single
  page or region (see §7).

## 3. Unpacking layout

Propose this layout and confirm it with the user (adapt if they want
files left where they are):

```
source/<stem>.pdf                 original scan (or leave in place and record its path)
ocr/mineru/<stem>_middle.json     primary: whole-document middle JSON (renamed only if user agrees)
ocr/mineru/<stem>.md              Markdown export (secondary reference)
ocr/mineru/<stem>.tex             LaTeX export, if any (secondary reference)
ocr/mineru/images/                figure crops from the export
ocr/mineru/reruns/pNNN[a-z].json  targeted re-runs (+ the PNG they were run on)
ocr/<other-engine>/…              secondary engines (e.g. ocr/dotsocr/<stem>.md)
```

Keep the downloaded archives (move them into `ocr/mineru/` if the user
agrees), so the raw download can always be recovered.

**Primary source for the page loop: the middle JSON.** It has per-page
structure, PDF-point bboxes, and reading order. Fall back to
`content_list.json` only if no middle JSON exists. The Markdown/LaTeX
exports have no page boundaries.

## 4. Data model (middle JSON)

```
pdf_info[i]
  page_idx          0-based page index (matches page images pg-NNN)
  page_size         [width, height] in PDF points
  para_blocks[]     main content, in reading order
  discarded_blocks[]  headers, footers, page numbers, page footnotes (!)
  preproc_blocks[]  pre-merge blocks (rarely needed)
block
  type   title | text | interline_equation | image | table | code | list |
         ref_text (bibliography entry) | chart | index | …
  bbox   [x0, y0, x1, y1] in PDF points, origin top-left
  lines[].spans[]  {type: text | inline_equation | interline_equation |
                    image | table, content, bbox}
  blocks[]  sub-blocks for composite types (image_body/image_caption,
            code_body, table_body, list items…); content lives in these
  level  (title blocks) heading level guess; unreliable, use the printed numbering
  merge_prev  block continues the previous one (possibly across pages)
  lines_deleted  some lines were removed by post-processing
```

Notes:

- Inline math spans come as LaTeX without delimiters. Join spans as
  text + `\(…\)` (or `$…$`) when assembling block content.
- **`discarded_blocks` contains page footnotes** (`page_footnote`), as
  well as running headers and page numbers. A script that only reads
  `para_blocks` will silently lose footnotes. `list_boxes.py` must
  print discarded blocks too (marked as such). Headers and page numbers
  are useful for mapping `page_idx` to printed page numbers.
- `ref_text` blocks are bibliography entries, convenient for the
  out-of-loop bibliography conversion.
- Figure crops: `images/<hash>.jpg` in the export. The JSON's
  `image_path` gives the hash (possibly as a URL).

## 5. Coordinate mapping

Middle-JSON bboxes are in PDF points relative to `page_size`. The pixel
scale for page image `pg-NNN` is `image_width_px / page_size[0]` (check
it agrees with the height ratio within ~1%). `crop_box.py` must compute
this per page from the JSON and the image. Don't hard-code it: page sizes
vary between documents (A4 595×842, letter 612×792, journal formats like
403×648), and sometimes within one document.

`content_list.json` bboxes: multiply by `page_size / 1000`.

## 6. Known failure modes

Copy this list into the project's `kb/failure-modes.md` at the
knowledge-base stage. Each entry: symptom → how to detect → what to do.

1. **Silent block dropout.** Whole paragraphs, theorems, or derivation
   steps missing from `para_blocks`, with no garbled placeholder.
   Sometimes nearly a whole page. *Detect:* vertical gaps between
   consecutive block bboxes (`list_boxes.py` reports them as uncovered
   ranges; `@drafter` marks each with `% DROPOUT`); `@checker` reads those
   ranges on the scan; comparison with a secondary source. A
   suspicious-looking JSON is **not** required: a page can lose most of its
   content with no visible sign. *Do:* transcribe the missing part from the
   image; with an OCR service, a rescan of the range (`ocr_rescan.py`;
   strips for most of a page) gives a second reading to compare with the
   crop; a gap inside a statement or proof that can't be read reliably
   escalates to `@rereader`.
2. **Dropped leading line of a block.** The block text reads as a
   complete sentence but starts abruptly (no lead-in clause). Both
   MinerU and a secondary engine may miss it. *Detect:* crop the block
   from its top edge (`y0`) with some margin. *Do:* restore from the image.
3. **Single intermediate step dropped** inside an otherwise good block
   (e.g. one line of a multi-line computation). *Detect:* a derivation
   that jumps; the context check. *Do:* compare line by line with a crop.
4. **Prose mis-typed as `code` or `table` with empty content.** Up to a
   single empty `code` block covering the whole page. *Detect:*
   `list_boxes.py` flags empty `code`/`table` blocks; a math document
   with no code. *Do:* treat as a dropout. Recover from a secondary
   source if it has the text; otherwise read the page from the image in
   overlapping strips (`crop_page.py`). A targeted re-run rarely rescues a
   whole-page dropout.
5. **Text moved across a page boundary** (can be frequent: on some documents
   on a large fraction of the pages). The last block of page P (`BOTTOM`)
   carries the opening lines of page P+1, and the first block of P+1 is
   `EMPTY`; also the reverse, and chains over several pages. *Detect:*
   `list_boxes.py` flags the pair `BOUNDARY?` with an estimate of the moved
   lines (EMPTY block height / line height); `@checker` compares the page's
   first and last lines with the scan on every page. *Do:* cut the text at
   the scan's last line and put the rest after the next page's marker
   (this matters for the page markers); the cut is often mid-sentence or
   mid-word (`con-%` / `dition`).
6. **Hallucinated or substituted formula.** A formula that doesn't occur
   on the page (sometimes plausible-looking). *Detect:* the full-page
   check; the context check (the formula doesn't fit the argument).
   *Do:* transcribe from the image.
7. **Figures not boxed as `image`.** Small sketches inside a `text`
   block's bbox. *Detect:* the full-page look. Don't rely on
   `list_image_blocks.py` alone. *Do:* crop the figure from the page image.
8. **Symbol-level misreadings** that recur within a document, e.g.
   calligraphic letters (𝒩, 𝒜, ℋ, ℒ) read as plain ones; small
   over-arrow labels (ι) read as `\downarrow` or dropped; cursive
   n/m, u/v confusions; primes and bars dropped; ⊗/⊕/⊙ confusion.
   *Do:* log each recurring pattern in `kb/ocr-artifacts.md` with the
   resolution, and apply it consistently.
9. **Garbled diacritics** (combining marks split off: `rˇ` for `ř`,
   `e´` for `é`). Typical when MinerU uses the PDF's own text layer.
   *Do:* restore the composed characters. The fix is mechanical, but
   check uncertain cases against the image.
10. **Symbol soup on dense handwritten proofs.** OCR text is unusable.
    *Do:* transcribe directly from the image. Don't patch the noise.
11. **Footnotes only in `discarded_blocks`** (see §4), and often not
    detected at all (a small block below the text). *Do:* always look at
    the discarded blocks per page, and at the page foot on the scan.
12. **Unreliable heading levels.** `level` and Markdown `#` depth don't
    match the document's numbering. *Do:* derive the sectioning level from
    the printed number (`2.1.3` → subsubsection).
13. **Duplicated text in overlapping blocks.** Two consecutive blocks
    repeat a sentence, with different endings. *Detect:* two blocks that
    start or end alike. *Do:* read the passage on the scan and keep one
    copy.
14. **Tables returned empty or as an image reference.** Real tables come
    back as a `table` block with no usable text. *Detect:* `SUSPECT-TYPE`
    on a page that really has a table. *Do:* transcribe the table from the
    image (and drop `table` from `SUSPECT_TYPES` for documents with many
    tables).
15. **Multi-line displays as `array`.** A display of several lines
    (relation chains, a broken formula, a commutative diagram) comes as
    one `\begin{array}{…}` block. *Do:* rewrite it with the environment that
    matches the printed structure (`align*`, `multline*`, `gather*`;
    `tikz-cd` for diagrams); keep `array` only for genuine arrays.

## 7. Targeted re-runs

If a page or region came out badly, MinerU can be re-run on just that
page or a crop:

- with an OCR service configured (local or API, "Running it"), the page
  loop does this itself: `scripts/ocr_rescan.py` crops, submits, and files
  input, `meta.json` and result under `ocr/mineru/reruns/pNNN<tag>/`, and
  prints the blocks in page coordinates;
- otherwise the user re-runs it by hand: produce the input with
  `crop_box.py` / `crop_page.py` (or extract a single PDF page), and save
  the result in `ocr/mineru/reruns/pNNN<tag>/` next to the PNG/PDF it was
  run on, with a `meta.json` giving the page and the crop's box in points
  (the format `ocrlib.load_rerun` reads);
- **bboxes in a re-run refer to the crop, not the full page**: the box in
  `meta.json` maps them back;
- treat a re-run as extra evidence for that page, not as a replacement
  for the primary JSON. Scripts that look for "the" primary JSON must
  ignore `reruns/`.

## 8. Script adaptation notes

Both MinerU formats are supported by `scripts/ocrlib.py`:
`OCR_FORMAT = "mineru-middle"` (preferred) or `"mineru-content-list"`.
Tested on MinerU 3.4 (hybrid backend) middle JSON and on the
`content_list.json` from the Gradio demo.

- Middle JSON: content is joined from `lines[].spans[]` and sub-`blocks`
  (sub-block types are shown as `<image_body>`, `<code_body>`…), with
  inline math as `$…$`. Recent backends report **one "line" per block**,
  so line boxes don't give the line height (`ocrlib` estimates it from
  single-line items instead).
- Content list: headings are `text` items with `text_level`, loaded as
  `title`. Code is in `code_body`, figure/chart text in `content` and
  `*_caption`/`*_footnote`. Page sizes come from the PDF (`pdfinfo`),
  because the list has none.
- MinerU's reading order is sometimes wrong (a mis-typed block listed
  first). `list_boxes.py` flags `ORDER?` and finds gaps by coverage, not by
  order.
- `BOUNDARY?` (failure mode 5) is computed from neighbouring pages: an
  EMPTY topmost block on page P+1 flags the BOTTOM block of page P, and the
  reverse.
- For a new MinerU version, run `inspect_ocr.py --pages` and
  `list_boxes.py` on a few pages, and compare with the page images. If
  fields moved, adapt the loader, not the scripts.
