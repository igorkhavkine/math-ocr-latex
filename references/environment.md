# Step 1 — Environment survey

Goal: know which tools the project can rely on, suggest installs and
settings changes to the user, and record the outcome in `TODO.md` →
"Project configuration → Environment". The reference scripts (see
`scripts.md`) assume the tools below. Whatever is missing changes how
they get adapted.

## What to check

Run these checks (put them in a throwaway script if they need any
logic) and gather the results into one table for the user.

| Purpose | Tool(s) | Check | Fallbacks if missing |
|---|---|---|---|
| PDF metadata | `pdfinfo` (poppler-utils) | `pdfinfo -v` | PyMuPDF (`fitz`), `qpdf --show-npages` |
| Lossless page-image extraction (also decodes CCITT/JBIG2 with `-png`) | `pdfimages` (poppler-utils) | `pdfimages -v` | PyMuPDF `extract_image`, `mutool extract` |
| Rasterize pages (born-digital PDFs, or no embedded scan image) | `pdftoppm` | `pdftoppm -v` | PyMuPDF `get_pixmap`, `mutool draw`, `gs` |
| Cropping / scaling | Python 3 + Pillow | `python3 -c "import PIL; print(PIL.__version__)"` | ImageMagick `-crop`, PyMuPDF clip rendering |
| JSON inspection | Python 3 (`json`), optionally `jq` | `jq --version` | Python only |
| Archives | `unzip` | `unzip -v` | Python `zipfile` |
| Hashing (duplicate page check) | `md5sum`/`sha1sum` | — | Python `hashlib` |
| LaTeX engine | `lualatex`, `pdflatex` | `lualatex --version` | see `latex-setup.md` |
| Build driver | `latexmk` | `latexmk -v` | manual engine + biber runs (list the exact sequence in `TODO.md`) |
| Bibliography | `biber` (biblatex), `bibtex` | `biber --version` | BibTeX + natbib, or a `thebibliography` environment |
| Fonts (LuaLaTeX) | Latin Modern OpenType | `kpsewhich lmroman10-regular.otf latinmodern-math.otf` | TeX Gyre fonts, or pdfLaTeX |
| Language support | polyglossia / babel + hyphenation patterns | compile smoke test (below) | — |

Also note the OS and package manager (`/etc/os-release`, `uname`), and
the Python version. Some OCR tools need a specific Python version range.

**If the OCR may still have to be produced** (no OCR output yet, or the
user wants rescans later; `initial-ocr.md`), also check what decides
between running an OCR model locally and using a web service:

| Purpose | Check | Notes |
|---|---|---|
| GPU | `nvidia-smi` (NVIDIA), `rocm-smi` (AMD), `system_profiler SPDisplaysDataType` (macOS) | VRAM matters; CPU-only works for small documents but is slow |
| RAM, disk | `free -g`, `df -h ~` | models take a few GB, plus a virtual environment |
| Python for the OCR tool | `python3 --version`, `uv --version` | the engine file gives the supported range; a separate venv is usual |
| Already installed? | e.g. `mineru-kit --version` | |
| Network from the sandbox | a request to the service's host (no credentials) | if blocked, allowlisting is the user's decision |

## LaTeX smoke test

Once the engine and packages are tentatively chosen (step 5), compile a
minimal document using the planned preamble in a scratch subdirectory
of the project (e.g. `scratch/smoke/`). The checks so far only show that
tools exist. This test shows whether they actually work here, inside
the sandbox. Typical failures:

- **`luaotfload` / font cache cannot be written**: LuaLaTeX writes its
  font-name database and other caches into `TEXMFVAR`
  (`kpsewhich -var-value TEXMFVAR`, e.g. `~/.texliveYYYY` or
  `~/.texliveYYYY/texmf-var` for TeX Live YYYY). A sandbox that blocks writes there causes
  "Font … not loadable: metric data not found" floods or
  on-the-fly package/format generation failures. **Suggest** adding that
  directory to the sandbox write allowlist (see below). Don't work
  around it in the preamble.
- Missing packages (e.g. `todonotes`, `tikz-cd`, `biblatex`): suggest
  `tlmgr install <pkg>` or the distribution package (Debian:
  `texlive-latex-extra`, `texlive-science`, `texlive-bibtex-extra`,
  `biber`, `texlive-luatex`, `texlive-lang-<language>`).

Delete the scratch directory afterwards, or keep it listed in
`TODO.md` as disposable.

## Settings suggestions (Claude Code)

Make these as **suggestions** with the exact JSON snippet. Edit
`.claude/settings.local.json` only if the user asks you to, and only
if the sandbox lets you (it often protects that file; the user can then
apply it themselves or through `/config` / the `update-config` skill).

- **TeX cache write access** (the most common need):

  ```json
  {
    "sandbox": {
      "enabled": true,
      "filesystem": { "allowWrite": ["~/.texliveYYYY"] }
    }
  }
  ```

  Use the actual `TEXMFVAR` root found above. Record in `TODO.md` that
  this exception is intentional, so a later session doesn't "tighten"
  it back.
- **Fewer permission prompts** for the routine commands of the page
  loop: `latexmk`, `python3 scripts/*`, `bash scripts/*`, `pdfimages`,
  `pdfinfo`. Suggest the `fewer-permission-prompts` skill or explicit
  `permissions.allow` entries.
- **Network access**, only if an OCR web service is used from the
  project (`initial-ocr.md`, option 2; also for rescans): the service's
  API host and its upload/download storage hosts (listed in the engine
  file) need allowing for the OCR scripts. The alternative is a manual
  upload and download by the user.
- **Project-local memory** (optional): if the user wants agent memory
  to stay with the project, say in `TODO.md` that durable lessons go
  into `TODO.md` and the knowledge base (`kb/`), not into
  external memory. This is the default design: `TODO.md` + `kb/` are the
  project's memory.

## Install suggestions

For each missing tool, give one install command for the detected
platform, e.g.:

- Debian/Ubuntu: `sudo apt install poppler-utils python3-pil latexmk biber texlive-luatex texlive-latex-extra texlive-science texlive-bibtex-extra`
- Fedora: `sudo dnf install poppler-utils python3-pillow latexmk biber texlive-scheme-medium`
- macOS (Homebrew): `brew install poppler` + `pip install pillow` + MacTeX
- Python only (no root): `pip install --user pillow pymupdf`

Commands needing root must be run by the user. Suggest the `! <command>`
prefix so the output shows up in the session.

## Git

The page loop commits at fixed intervals (the TODO set's §0), so the
project should be a git repository. If it isn't, offer `git init`. Suggest
a `.gitignore` for regenerable files: page images, merged or derived
inputs, `scratch/`, LaTeX build artifacts (`*.aux`, `*.log`, `*.bcf`,
`*.run.xml`, `*.fdb_latexmk`, `*.fls`, `*.out`, `*.toc`, `*.xdv`, `*.idx`,
`*.ind`, `*.ilg`, the built PDF if the user prefers). Record the result
in §1b.

**Ownership.** If `git status` fails with "detected dubious ownership" (the
directory belongs to another user than the one running the agent, common
with sandboxes and shared directories), offer two fixes:

- per command: `git -c safe.directory=<absolute project path> …`. Changes
  nothing outside the project; record in §1b that git is called this way
  in this project (the helper scripts already do it);
- once, globally: `git config --global --add safe.directory <path>`. It
  changes the user's global git configuration, so only on their say-so
  (they may prefer to run it themselves).

## Record the outcome

In `TODO.md` → "Environment", list for each purpose: the tool used, its
version, and any substitute chosen (e.g. "page extraction: PyMuPDF,
because poppler not installed and user declined"). Scripts adapted in
step 6 must match this table.
