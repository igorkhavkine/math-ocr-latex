"""Run the configured OCR service on a PDF or an image (used by
ocr_submit.py and ocr_rescan.py; not called directly).

    result = ocrservice.run(input_path, out_dir, data_id, page_range=None)

Writes into out_dir: the raw result archive (kept unmodified), middle.json
(the primary middle JSON), result.md (Markdown, if any), images/ (figure
crops, if any), and returns a dict with those paths plus "backend" and
"version" as reported by the engine.

Services (OCR_SERVICE in project_config.py):
  "mineru-api"    mineru.net API v4 (needs OCR_TOKEN_FILE; network)
  "mineru-local"  a local MinerU 4.x install (OCR_SETTINGS["mineru_kit"])
Adding a service: one function _run_<name>(input_path, out_dir, data_id,
page_range) that leaves the raw archive or output in out_dir, then
_unpack() does the rest.

Safety: a remote service is used only if UPLOAD_CONFIRMED is set in
project_config.py (the user agreed to send this document to it). The token
is read from OCR_TOKEN_FILE and never printed, logged or passed on a command
line.
"""

import http.client
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import project_config as cfg  # noqa: E402

REMOTE = {"mineru-api"}
MINERU_API = "https://mineru.net/api/v4"


def _settings():
    return getattr(cfg, "OCR_SETTINGS", {}) or {}


def check_allowed():
    """Exit with a message unless the configured service may be used."""
    service = getattr(cfg, "OCR_SERVICE", None)
    if not service:
        sys.exit("No OCR service configured (OCR_SERVICE in scripts/project_config.py).")
    if service not in RUNNERS:
        sys.exit(f"Unknown OCR_SERVICE {service!r}; known: {', '.join(RUNNERS)}")
    if service in REMOTE and not getattr(cfg, "UPLOAD_CONFIRMED", None):
        sys.exit(
            f"OCR_SERVICE {service!r} sends page images to a third party, and UPLOAD_CONFIRMED is not set "
            "in scripts/project_config.py. Ask the user whether uploading this document is acceptable; "
            "record the date there only if they agree."
        )
    return service


# ---------------------------------------------------------------- mineru.net API


def _token():
    path = getattr(cfg, "OCR_TOKEN_FILE", None)
    if not path or not os.path.exists(path):
        sys.exit("OCR_TOKEN_FILE is not set or does not exist (scripts/project_config.py).")
    with open(path) as f:
        token = f.read().strip()
    if not token:
        sys.exit(f"OCR_TOKEN_FILE {path} is empty.")
    return token


def _api(path, token, body=None):
    req = urllib.request.Request(
        MINERU_API + path,
        data=None if body is None else json.dumps(body).encode(),
        headers={"Authorization": "Bearer " + token, "Content-Type": "application/json", "Accept": "*/*"},
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            result = json.load(resp)
    except urllib.error.HTTPError as e:
        sys.exit(f"MinerU API: HTTP {e.code} on {path}")
    if result.get("code") != 0:
        sys.exit(f"MinerU API error {result.get('code')} on {path}: {result.get('msg')}")
    return result["data"]


def _put(url, data):
    """PUT to a signed upload URL, without Authorization or Content-Type."""
    parts = urllib.parse.urlsplit(url)
    conn = http.client.HTTPSConnection(parts.netloc, timeout=300)
    try:
        conn.putrequest("PUT", parts.path + ("?" + parts.query if parts.query else ""), skip_accept_encoding=True)
        conn.putheader("Content-Length", str(len(data)))
        conn.endheaders()
        conn.send(data)
        resp = conn.getresponse()
        resp.read()
    finally:
        conn.close()
    if resp.status not in (200, 201):
        sys.exit(f"Upload to {parts.netloc} failed: HTTP {resp.status}")


def _run_mineru_api(input_path, out_dir, data_id, page_range):
    s = _settings()
    token = _token()
    item = {"name": os.path.basename(input_path), "data_id": data_id, "is_ocr": bool(s.get("is_ocr", True))}
    if page_range:
        item["page_ranges"] = page_range
    body = {
        "files": [item],
        "model_version": s.get("model_version", "vlm"),
        "language": s.get("language", "en"),
        "enable_formula": bool(s.get("enable_formula", True)),
        "enable_table": bool(s.get("enable_table", True)),
    }
    job = _api("/file-urls/batch", token, body)
    with open(input_path, "rb") as f:
        _put(job["file_urls"][0], f.read())
    print(f"uploaded {input_path}; batch {job['batch_id']}; waiting", file=sys.stderr)

    deadline = time.time() + float(s.get("timeout_s", 1800))
    while True:
        time.sleep(float(s.get("poll_s", 10)))
        rows = _api(f"/extract-results/batch/{job['batch_id']}", token)["extract_result"]
        row = rows[0] if rows else {}
        state = row.get("state")
        if state == "done":
            break
        if state == "failed":
            sys.exit(f"MinerU extraction failed: {row.get('err_msg')}")
        if time.time() > deadline:
            sys.exit(f"MinerU extraction not finished in time (state {state!r}, batch {job['batch_id']})")
    with urllib.request.urlopen(row["full_zip_url"], timeout=300) as resp:
        data = resp.read()
    with open(os.path.join(out_dir, "result.zip"), "wb") as f:
        f.write(data)


# ---------------------------------------------------------------- local MinerU 4.x


def _run_mineru_local(input_path, out_dir, data_id, page_range):
    # Untested here: follows the MinerU 4.x CLI docs (mineru-kit parse). Check
    # the output layout on the first run and adapt _unpack() if needed.
    s = _settings()
    raw = os.path.join(out_dir, "raw")
    os.makedirs(raw, exist_ok=True)
    cmd = [s.get("mineru_kit", "mineru-kit"), "parse", input_path, "-o", raw,
           "--format", "zip", "--tier", s.get("tier", "standard")]
    if page_range:
        cmd += ["--pages", page_range]
    subprocess.run(cmd, check=True)
    zips = [os.path.join(dp, f) for dp, _, fs in os.walk(raw) for f in fs if f.endswith(".zip")]
    if zips:
        shutil.move(zips[0], os.path.join(out_dir, "result.zip"))


RUNNERS = {"mineru-api": _run_mineru_api, "mineru-local": _run_mineru_local}


# ---------------------------------------------------------------- unpacking

MIDDLE_NAMES = ("layout.json", "middle_json.json")
MD_NAMES = ("full.md", "markdown.md")


def _unpack(out_dir):
    """Pick the middle JSON, the Markdown and the images out of the result
    (archive or directory), under fixed names."""
    found = {}
    archive = os.path.join(out_dir, "result.zip")
    if os.path.exists(archive):
        with zipfile.ZipFile(archive) as zf:
            for member in zf.namelist():
                base = os.path.basename(member)
                if not base:
                    continue
                if base in MIDDLE_NAMES or base.endswith("_middle.json"):
                    target = "middle.json"
                elif base in MD_NAMES or (base.endswith(".md") and "result.md" not in found):
                    target = "result.md"
                elif "/images/" in "/" + member and base.lower().endswith((".jpg", ".jpeg", ".png")):
                    target = os.path.join("images", base)
                else:
                    continue
                dest = os.path.join(out_dir, target)
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                with open(dest, "wb") as f:
                    f.write(zf.read(member))
                found.setdefault(target.split(os.sep)[0], dest)
    else:  # a plain output directory (local runs without an archive)
        for dp, _, fs in os.walk(os.path.join(out_dir, "raw")):
            for f in fs:
                if f in MIDDLE_NAMES or f.endswith("_middle.json"):
                    shutil.copy(os.path.join(dp, f), os.path.join(out_dir, "middle.json"))
                    found["middle.json"] = os.path.join(out_dir, "middle.json")
                elif f in MD_NAMES:
                    shutil.copy(os.path.join(dp, f), os.path.join(out_dir, "result.md"))
                    found["result.md"] = os.path.join(out_dir, "result.md")
    if "middle.json" not in found:
        sys.exit(f"No middle JSON found in the result under {out_dir}; inspect it by hand.")
    result = {"dir": out_dir, "middle": found["middle.json"], "md": found.get("result.md"),
              "archive": archive if os.path.exists(archive) else None}
    with open(result["middle"]) as f:
        mj = json.load(f)
    result["backend"] = mj.get("_backend")
    result["version"] = mj.get("_version_name")
    return result


def run(input_path, out_dir, data_id, page_range=None):
    """Run the configured service on input_path; results go to out_dir."""
    service = check_allowed()
    os.makedirs(out_dir, exist_ok=True)
    RUNNERS[service](input_path, out_dir, data_id, page_range)
    result = _unpack(out_dir)
    result["service"] = service
    return result
