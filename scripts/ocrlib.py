"""Shared helpers: load the primary OCR output into a uniform page/block
model, locate page images, and map OCR coordinates to pixels.

Uniform model (all bboxes in PDF points, origin top-left):

    Page:  idx, size (w, h), blocks [Block], discarded [Block]
    Block: index, type, bbox (x0, y0, x1, y1), content (str),
           flags (dict of engine-specific hints), sub_types [str]

Supporting another OCR engine means adding a loader here that returns
the same model; the scripts themselves stay unchanged.
"""

import glob
import json
import os
import re
import statistics
import subprocess
import sys
from dataclasses import dataclass, field

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import project_config as cfg  # noqa: E402


@dataclass
class Block:
    index: int
    type: str
    bbox: tuple
    content: str
    flags: dict = field(default_factory=dict)
    sub_types: list = field(default_factory=list)
    line_heights: list = field(default_factory=list)


@dataclass
class Page:
    idx: int
    size: tuple
    blocks: list
    discarded: list


# ---------------------------------------------------------------- loaders


def _join_spans(lines):
    """Join MinerU lines/spans into text with $...$ for inline math.

    Lines are separated by newlines so that dropped or merged lines stay
    visible to the reader."""
    out = []
    for line in lines:
        parts = []
        for span in line.get("spans", []):
            t = span.get("type")
            c = span.get("content") or ""
            if t == "inline_equation":
                parts.append(f"${c}$")
            elif t == "interline_equation":
                parts.append(f"$$ {c} $$")
            elif t in ("image", "table", "chart"):
                ref = os.path.basename(span.get("image_path") or "")
                parts.append(f"[{t}: {ref}]" + (f" {c}" if c else ""))
            else:
                parts.append(c)
        out.append(" ".join(p for p in parts if p))
    return "\n".join(out)


def _line_heights(lines):
    hs = []
    for line in lines:
        b = line.get("bbox")
        if b and len(b) == 4 and b[3] > b[1]:
            hs.append(b[3] - b[1])
    return hs


def _mineru_block(index, raw):
    lines = list(raw.get("lines", []))
    sub_types = []
    texts = []
    heights = _line_heights(lines)
    if lines:
        texts.append(_join_spans(lines))
    for sub in raw.get("blocks", []) or []:
        sub_types.append(sub.get("type", "?"))
        sub_lines = sub.get("lines", [])
        heights += _line_heights(sub_lines)
        t = _join_spans(sub_lines)
        if t:
            texts.append(f"<{sub.get('type')}> {t}")
    flags = {}
    for key in ("merge_prev", "lines_deleted", "sub_type", "level", "guess_lang"):
        if raw.get(key):
            flags[key] = raw[key]
    return Block(
        index=index,
        type=raw.get("type", "?"),
        bbox=tuple(raw.get("bbox", (0, 0, 0, 0))),
        content="\n".join(texts).strip(),
        flags=flags,
        sub_types=sub_types,
        line_heights=heights,
    )


def _load_mineru_middle(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    pages = []
    for i, p in enumerate(data["pdf_info"]):
        pages.append(
            Page(
                idx=p.get("page_idx", i),
                size=tuple(p["page_size"]),
                blocks=[_mineru_block(j, b) for j, b in enumerate(p.get("para_blocks", []))],
                discarded=[_mineru_block(j, b) for j, b in enumerate(p.get("discarded_blocks", []))],
            )
        )
    meta = {k: v for k, v in data.items() if k.startswith("_")}
    return pages, meta


def _load_mineru_content_list(path):
    with open(path, encoding="utf-8") as f:
        items = json.load(f)
    sizes = pdf_page_sizes(cfg.SOURCE_PDF)
    by_page = {}
    for it in items:
        by_page.setdefault(it.get("page_idx", 0), []).append(it)
    pages = []
    for idx in range(len(sizes)):
        w, h = sizes[idx]
        blocks, discarded = [], []
        for it in by_page.get(idx, []):
            b = it.get("bbox") or [0, 0, 0, 0]
            bbox = (b[0] * w / 1000, b[1] * h / 1000, b[2] * w / 1000, b[3] * h / 1000)
            t = it.get("type", "?")
            content = it.get("text") or ""
            flags = {}
            if t == "text" and it.get("text_level"):
                t = "title"  # headings are text items with a level
                flags["level"] = it["text_level"]
            if t == "equation":
                content = it.get("text") or it.get("latex") or ""
            elif t in ("image", "table", "chart"):
                parts = [f"[{t}: {os.path.basename(it.get('img_path') or '')}]"]
                parts += it.get(f"{t}_caption", []) or []
                parts += [it.get("table_body") or "", it.get("content") or ""]
                parts += it.get(f"{t}_footnote", []) or []
                content = "\n".join(p for p in parts if p)
            elif t == "code":
                parts = (it.get("code_caption", []) or []) + [it.get("code_body") or ""]
                content = "\n".join(p for p in parts if p)
            elif t == "list":
                content = "\n".join(it.get("list_items", []) or [])
            if it.get("sub_type"):
                flags["sub_type"] = it["sub_type"]
            target = discarded if t in ("header", "footer", "page_number", "page_footnote", "aside_text") else blocks
            target.append(Block(len(target), t, bbox, content.strip(), flags))
        pages.append(Page(idx, (w, h), blocks, discarded))
    return pages, {"format": "mineru-content-list"}


def _load_none(_path):
    """No OCR (the page loop works from the page images alone): one page
    per PDF page, sizes from the PDF, no blocks."""
    sizes = pdf_page_sizes(cfg.SOURCE_PDF)
    return [Page(i, s, [], []) for i, s in enumerate(sizes)], {"format": "none"}


LOADERS = {
    "mineru-middle": _load_mineru_middle,
    "mineru-content-list": _load_mineru_content_list,
    "none": _load_none,
}


def load_ocr():
    """Return (pages, meta) for the primary OCR output."""
    if cfg.OCR_FORMAT == "none":
        return _load_none(None)
    if not os.path.exists(cfg.OCR_PRIMARY):
        sys.exit(f"Primary OCR file not found: {cfg.OCR_PRIMARY} (see scripts/project_config.py)")
    try:
        loader = LOADERS[cfg.OCR_FORMAT]
    except KeyError:
        sys.exit(f"Unsupported OCR_FORMAT {cfg.OCR_FORMAT!r}; known: {', '.join(LOADERS)}")
    return loader(cfg.OCR_PRIMARY)


def load_rerun(rerun_dir):
    """Blocks of a rescan (ocr_rescan.py), with bboxes mapped back to the
    page's coordinates (PDF points, origin top-left).

    Returns (meta, blocks). meta is the rescan's meta.json: page_idx, box
    (x0, y0, x1, y1) of the crop in page points, service, settings, date.
    The OCR result's own coordinates refer to the crop; they are scaled
    by the ratio of the crop's size in points to the result page's size,
    whatever unit the engine used for an image input."""
    with open(os.path.join(rerun_dir, "meta.json")) as f:
        meta = json.load(f)
    rpages, _ = LOADERS[meta.get("format", "mineru-middle")](os.path.join(rerun_dir, "middle.json"))
    x0, y0, x1, y1 = meta["box"]
    blocks = []
    for rp in rpages:
        kx = (x1 - x0) / rp.size[0]
        ky = (y1 - y0) / rp.size[1]
        for b in rp.blocks + rp.discarded:
            bx0, by0, bx1, by1 = b.bbox
            b.bbox = (x0 + bx0 * kx, y0 + by0 * ky, x0 + bx1 * kx, y0 + by1 * ky)
            b.index = len(blocks)
            blocks.append(b)
    return meta, blocks


def get_page(pages, idx):
    for p in pages:
        if p.idx == idx:
            return p
    sys.exit(f"page_idx {idx} not in OCR output (0..{len(pages) - 1})")


# ---------------------------------------------------------------- PDF / images


def pdf_page_sizes(pdf):
    """Page sizes in points, via pdfinfo (respects /Rotate)."""
    out = subprocess.run(
        ["pdfinfo", "-f", "1", "-l", "100000", pdf], capture_output=True, text=True, check=True
    ).stdout
    sizes = {}
    rot = {}
    for line in out.splitlines():
        m = re.match(r"Page\s+(\d+) size:\s+([\d.]+) x ([\d.]+)", line)
        if m:
            sizes[int(m.group(1)) - 1] = (float(m.group(2)), float(m.group(3)))
        m = re.match(r"Page\s+(\d+) rot:\s+(\d+)", line)
        if m:
            rot[int(m.group(1)) - 1] = int(m.group(2))
    result = []
    for i in sorted(sizes):
        w, h = sizes[i]
        if rot.get(i, 0) % 180 == 90:
            w, h = h, w
        result.append((w, h))
    return result


def page_image_path(idx):
    matches = sorted(glob.glob(os.path.join(cfg.PAGE_IMAGE_DIR, f"pg-{idx:03d}.*")))
    if not matches:
        sys.exit(f"No page image for page_idx {idx} in {cfg.PAGE_IMAGE_DIR}/")
    if len(matches) > 1:
        sys.exit(f"Several page images for page_idx {idx}: {matches}")
    return matches[0]


def scale_for(page, img_size):
    """Pixels per point for a page; warns if x and y scales disagree."""
    sx = img_size[0] / page.size[0]
    sy = img_size[1] / page.size[1]
    if abs(sx - sy) / max(sx, sy) > 0.02:
        print(
            f"WARNING: x/y scale mismatch on page_idx {page.idx}: {sx:.3f} vs {sy:.3f} px/pt "
            f"(wrong image for this page? rotated page?)",
            file=sys.stderr,
        )
    return sx, sy


def median_line_height(pages):
    """Typical height of one text line, in points.

    Newer MinerU backends report one "line" per block, so line boxes alone
    can't be trusted. Pool the heights of items that are usually one line
    (titles, headers, page numbers, line boxes), keep those within 2x of the
    pool's 10th percentile, and take their median."""
    pool = [h for p in pages for b in p.blocks for h in b.line_heights]
    pool += [b.bbox[3] - b.bbox[1] for p in pages for b in p.blocks + p.discarded
             if b.type in ("title", "header", "footer", "page_number")]
    pool = sorted(h for h in pool if h > 0)
    if not pool:
        return 12.0
    low = pool[len(pool) // 10]
    single = [h for h in pool if h <= 2 * low]
    return statistics.median(single)


def scratch(*parts):
    path = os.path.join(cfg.SCRATCH_DIR, *parts)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    return path


# ---------------------------------------------------------------- document parts / page numbers

_ROMAN = [(1000, "m"), (900, "cm"), (500, "d"), (400, "cd"), (100, "c"), (90, "xc"),
          (50, "l"), (40, "xl"), (10, "x"), (9, "ix"), (5, "v"), (4, "iv"), (1, "i")]


def roman(n):
    out = ""
    for v, s in _ROMAN:
        while n >= v:
            out += s
            n -= v
    return out


def printed_page(idx):
    """Printed page label for a page_idx, from the project configuration
    (PRINTED_OVERRIDES, ARABIC_START, ROMAN_START). '' if unnumbered."""
    overrides = getattr(cfg, "PRINTED_OVERRIDES", {})
    if idx in overrides:
        return str(overrides[idx])
    a_idx, a_num = getattr(cfg, "ARABIC_START", (0, 1))
    if idx >= a_idx:
        return str(idx - a_idx + a_num)
    r = getattr(cfg, "ROMAN_START", None)
    if r and idx >= r[0]:
        return roman(idx - r[0] + r[1])
    return ""


def parts():
    """[(name, first, last, tex)] from the configuration."""
    return list(getattr(cfg, "PARTS", []))


def part_of(idx):
    for p in parts():
        if p[1] <= idx <= p[2]:
            return p
    return None


def tex_files():
    """The .tex files holding page content, in document order, without duplicates."""
    seen, out = set(), []
    for _, _, _, tex in parts():
        if tex not in seen:
            seen.add(tex)
            out.append(tex)
    return out
