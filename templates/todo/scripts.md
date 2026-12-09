# §3 Project layout and scripts

_Part of the TODO set; the section map and the reading order are in `TODO.md`._

```
TODO.md                plan, configuration, protocol ({{+ todo/ in the split layout}})
main.tex, refs.bib     the transcription (+ main-{{TGT}}.tex if translated)
chapters/              one file per part, \include'd by main.tex (chapter-file layout only)
figures/               figure files used by the .tex files
kb/                    knowledge base (document-specific)
  conventions.md       notation, terminology, LaTeX representations, label scheme, decisions
  ocr-artifacts.md     recurring OCR misreadings and their resolution
  failure-modes.md     structural OCR failures (dropouts, mis-typed blocks…), seeded from engine notes
  source-errors.md     errors in the original: ID, location, literal text, suggested fix, status
  note-summaries.tsv   one line per note ID: ID <TAB> short summary
  glossary-{{SRC}}-{{TGT}}.md   (translation stage only)
prompts/               subagent prompts (§4)
scripts/               project helper scripts (below)
{{PAGE_IMAGE_DIR}}/    one image per page, pg-NNN.{{EXT}}
{{OCR_DIRS}}           OCR outputs (§1b Inputs)
scratch/               disposable: crops, truncated .tex snapshots, build logs, re-reads
```

### Scripts

<!-- INIT: list every script as adapted and tested, with usage. Drop rows
for scripts not used (e.g. notes_appendix.py if no notes index is wanted). -->

Configuration: `scripts/project_config.py` (paths, OCR format, gap threshold,
suspect block types, parts, printed-page map, page-table location, build
command; OCR service, token path and upload confirmation if the project has
a service). OCR loading: `scripts/ocrlib.py`; running the OCR service:
`scripts/ocrservice.py`. All scripts run from the project root and print
usage with `--help`.

| Script | Usage | Purpose |
|---|---|---|
{{SCRIPTS_TABLE}}

### Markers in the .tex files

- Page marker, one comment line where each scanned page's content begins
  (also mid-paragraph or mid-environment):
  `% === page_idx 007 (printed p. 8) ===`
- Dropout marker, left by `@drafter` where the OCR lost content, resolved
  (filled or removed) by `@checker`:
  `% DROPOUT page_idx 007 y=120-188 (68 pt)`
- Temporary close, at the end of a file when a drafting call stops inside an
  environment; the next `@drafter` deletes both lines and continues the same
  environment:
  ```latex
  % statement continues on the next page (printed p. 9)
  \end{pthm} % TEMP-CLOSE
  ```
