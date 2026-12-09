"""Project configuration shared by the helper scripts.

Filled in at project initialization (math-ocr-latex skill). All paths are
relative to the project root; run every script from the project root.
"""

# ---------------------------------------------------------------- inputs

# Original scan.
SOURCE_PDF = "source/document.pdf"

# Primary OCR output and its format. Supported formats (see ocrlib.py):
#   "mineru-middle"        MinerU middle JSON (pdf_info / para_blocks), bboxes in PDF points
#   "mineru-content-list"  MinerU *_content_list.json, bboxes normalized to 0-1000
#   "none"                 no OCR: pages from SOURCE_PDF, no blocks (OCR_PRIMARY unused)
OCR_FORMAT = "mineru-middle"
OCR_PRIMARY = "ocr/mineru/document_middle.json"

# Figure crops exported by the OCR engine (may be None).
OCR_IMAGE_DIR = "ocr/mineru/images"

# One image per page: <PAGE_IMAGE_DIR>/pg-NNN.<ext>, NNN = 0-based page_idx.
PAGE_IMAGE_DIR = "page_images"

# Disposable output (crops, truncated .tex snapshots, build logs).
SCRATCH_DIR = "scratch"

# ---------------------------------------------------------------- OCR service

# Service the project can run itself, for the first pass (ocr_submit.py)
# and for rescans of pages or crops (ocr_rescan.py); see ocrservice.py.
#   None            no service: rescans are done by reading crops (vision)
#   "mineru-api"    mineru.net API v4 (remote: needs UPLOAD_CONFIRMED)
#   "mineru-local"  a local MinerU 4.x install
OCR_SERVICE = None
# Token file for a web service: OUTSIDE the project, readable only by the
# user (e.g. "../.mineru-token"). Never printed or committed.
OCR_TOKEN_FILE = None
OCR_SETTINGS = {
    "model_version": "vlm",     # mineru-api: "vlm" or "pipeline"
    "language": "en",           # the document's main language
    "enable_formula": True,
    "enable_table": True,
    "is_ocr": True,             # scans: always OCR, never the PDF's text layer
    "tier": "standard",         # mineru-local: flash | basic | standard | advanced
    "mineru_kit": "mineru-kit", # mineru-local: path to the CLI (e.g. in its venv)
}
# Date on which the user agreed that this document may be sent to the
# remote OCR_SERVICE. Remote services refuse to run while it is None.
UPLOAD_CONFIRMED = None
# Where results go: <OCR_RUN_DIR>/<run>/ for whole-document runs,
# <OCR_RUN_DIR>/reruns/pNNN<tag>/ for rescans.
OCR_RUN_DIR = "ocr/mineru"
# Rescans allowed per page (ocr_rescan.py refuses more without --force).
RESCAN_CAP_PER_PAGE = 3

# ---------------------------------------------------------------- OCR checks

# list_boxes.py flags a vertical gap between consecutive blocks when it
# exceeds GAP_LINES times the document's median text-line height.
GAP_LINES = 2.5

# Block types that are suspicious in this document (e.g. "code" in a
# document without code: MinerU uses it for dropped prose).
SUSPECT_TYPES = {"code", "table", "chart"}

# ---------------------------------------------------------------- document parts

# Parts of the document, in order: (name, first page_idx, last page_idx, tex file).
# One part per chapter-sized unit (front matter, chapters, references, indexes);
# a single part for a short document. Several parts may share one tex file.
# In the split TODO layout, part NAME has its page table in todo/pages/NAME.md.
PARTS = [
    ("main", 0, 0, "main.tex"),
]

# Pages with nothing to transcribe (blank versos etc.). They count as done.
BLANK_PAGES = set()

# Printed page numbers (used for the page table and the page markers).
# Arabic numbering: printed = page_idx - ARABIC_START[0] + ARABIC_START[1]
# for page_idx >= ARABIC_START[0]; pages before that are unnumbered unless
# ROMAN_START = (first page_idx, its roman number as int) covers them.
ARABIC_START = (0, 1)
ROMAN_START = None
# Exceptions: page_idx -> printed label (plates, unnumbered pages, misprints).
PRINTED_OVERRIDES = {}

# ---------------------------------------------------------------- TODO set

# Where the page table lives: "TODO.md" (single-file layout) or
# "todo/pages" (split layout: one file per part, todo/pages/<name>.md).
PAGE_TABLE = "TODO.md"

# Size of TODO.md right after initialization (lines, characters), recorded at
# init. next_page.py --check suggests splitting a single-file TODO.md once it
# has grown by more than SPLIT_LIMIT beyond this size; in the split layout it
# flags any file larger than SPLIT_LIMIT.
TODO_INIT_SIZE = (0, 0)
SPLIT_LIMIT = (250, 12000)

# ---------------------------------------------------------------- build

# Build command (run by build_summary.py, i.e. by @builder). -file-line-error
# lets the summary map errors to files, lines, and page markers.
BUILD_CMD = ["latexmk", "-lualatex", "-interaction=nonstopmode", "-file-line-error", "main.tex"]
MAIN_LOG = "main.log"

# ---------------------------------------------------------------- notes

# One line per note ID: "<ID><TAB><short summary, LaTeX>".
NOTE_SUMMARIES = "kb/note-summaries.tsv"
# Generated Index of Transcription Notes (optional, notes_appendix.py).
NOTES_APPENDIX = "notes-index.tex"
