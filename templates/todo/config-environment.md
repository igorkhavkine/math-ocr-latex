# §1b Inputs, environment, page geometry

_Part of the TODO set; the section map and the reading order are in `TODO.md`._

### Inputs

| Role | Path | Notes |
|---|---|---|
| Original scan | `{{SOURCE_PDF}}` | {{PAGES}} pages |
| Primary OCR | `{{OCR_PRIMARY}}` | {{ENGINE}} {{VERSION}}, route: {{ROUTE}}, settings: {{SETTINGS}} |
| OCR exports (secondary reference) | `{{OCR_EXPORTS}}` | Markdown / LaTeX / figure crops |
| Secondary OCR sources | `{{SECONDARY_SOURCES_OR_NONE}}` | consulted by `@checker` for every page |
| Existing trusted transcriptions | `{{EXISTING_TRANSCRIPTIONS_OR_NONE}}` | page range; see §1a |
| Targeted re-runs | `{{RERUN_DIR}}` | bboxes are relative to the crop they were run on |
| Original downloads | `{{ARCHIVES}}` | kept unmodified |

- **How the OCR was produced:** {{OCR_PROVENANCE}}
  <!-- INIT: "by the user before the project" (route if known), or the
  option chosen at initialization: local model (engine, version, tier,
  venv path), web service (engine, API version, settings, date; token
  stored at <path outside the project>, never printed or committed; upload
  confirmed by the user on <date>), the working model's vision
  (OCR_FORMAT = "none"; loop changes in §1c, §4, §7), or the user's own
  tool (pointer to its documentation). Also: whether rescans of pages or
  crops are possible, and with which script. -->

<!-- INIT: if the scan or the OCR arrived in several segments and were
merged, record the segment table (file, page_idx range) and how the merge
was done, and keep the originals unmodified. -->

### Environment

| Purpose | Tool used | Notes |
|---|---|---|
{{ENVIRONMENT_TABLE}}

- **Build command:** `{{BUILD_COMMAND}}`, run only through
  `python3 scripts/build_summary.py` by `@builder` (§4). Also set as
  `BUILD_CMD` in `scripts/project_config.py`.
- **Sandbox notes:** {{SANDBOX_NOTES}}
  <!-- INIT: e.g. "~/.texliveYYYY is allowlisted for writing on purpose
  (LuaLaTeX font cache). Don't remove it." or "TEXMFVAR=.texmf-var is
  set in the build command because the sandbox blocks the user TeX
  cache." -->
- **Git:** {{GIT_SETUP}}
  <!-- INIT: repository yes/no; .gitignore covers regenerable files (page
  images, merged inputs, build artifacts, scratch/). Commit cadence: §0
  item 6. If the directory's owner differs from the agent's user: "call git
  as git -c safe.directory=<path> …" or "safe.directory added globally by
  the user". -->
- **Declined / pending suggestions:** {{DECLINED_OR_PENDING}}

### Page geometry

- PDF page size: {{PAGE_SIZE_PT}} pt; page images: `{{PAGE_IMAGE_DIR}}/pg-NNN.{{EXT}}`, {{IMAGE_SIZE_PX}} px; scale {{SCALE}} px/pt
- Extraction: {{EXTRACTION_METHOD_AND_SPECIAL_CASES}}; verified {{VERIFICATION_RESULT}}
- `page_idx` is 0-based and used everywhere in scripts and markers.
  Printed page numbers appear only in the page table, the page markers and
  notes. Map: {{PRINTED_PAGE_MAP}} (configured in `scripts/project_config.py`).
