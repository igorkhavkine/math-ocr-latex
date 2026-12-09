"""Build the document and print a short summary (at most ~15 lines).

Usage:
    python3 scripts/build_summary.py [--tag TAG] [--log-only] [--expect REGEX]

Runs BUILD_CMD from project_config.py, writes its full output to
scratch/build_<TAG>.txt (TAG defaults to "last"), then reads MAIN_LOG and
prints: exit code, errors (with file:line and the page marker before that line
when the build uses -file-line-error), undefined references and citations
(count plus the first few), and the number of overfull boxes.

This is the whole job of the @builder subagent: run it, return its output.
Nothing else in the project compiles LaTeX.

  --log-only      don't build; summarize the existing MAIN_LOG
  --expect REGEX  undefined labels matching REGEX are expected (forward
                  references to pages not yet done) and only counted
"""

import argparse
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ocrlib  # noqa: E402
import project_config as cfg  # noqa: E402

FLE = re.compile(r"^(\.?/?[^:\s]+\.tex):(\d+): (.*)")
MARK = re.compile(r"^% === page_idx (\d+) ")


def page_before(tex, line):
    try:
        lines = open(tex, encoding="utf-8").read().splitlines()[:line]
    except OSError:
        return None
    for l in reversed(lines):
        m = MARK.match(l)
        if m:
            return int(m.group(1))
    return None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tag", default="last")
    ap.add_argument("--log-only", action="store_true")
    ap.add_argument("--expect")
    a = ap.parse_args()

    code = None
    if not a.log_only:
        out = ocrlib.scratch(f"build_{a.tag}.txt")
        with open(out, "w", encoding="utf-8") as fh:
            code = subprocess.run(cfg.BUILD_CMD, stdout=fh, stderr=subprocess.STDOUT).returncode
        print(f"build: exit {code}  (full output: {out})")
    if not os.path.exists(cfg.MAIN_LOG):
        print(f"no {cfg.MAIN_LOG}")
        return 1
    log = open(cfg.MAIN_LOG, encoding="utf-8", errors="replace").read().splitlines()

    errors = []
    for i, l in enumerate(log):
        m = FLE.match(l)
        if m:
            tex, line, msg = m.group(1).lstrip("./"), int(m.group(2)), m.group(3)
            pg = page_before(tex, line)
            errors.append(f"{tex}:{line} (page_idx {pg if pg is not None else '?'}): {msg}")
        elif l.startswith("! "):
            ctx = next((x for x in log[i + 1:i + 8] if re.match(r"^l\.\d+", x)), "")
            errors.append(f"{l[2:]}  {ctx.strip()}")
    undef_ref = sorted(set(re.findall(r"Reference `([^']+)' on page \d+ undefined", "\n".join(log))))
    undef_cite = sorted(set(re.findall(r"Citation `([^']+)' on page \d+ undefined", "\n".join(log))))
    overfull = sum(1 for l in log if l.startswith("Overfull \\hbox"))

    expected = []
    if a.expect:
        rx = re.compile(a.expect)
        expected = [r for r in undef_ref if rx.search(r)]
        undef_ref = [r for r in undef_ref if not rx.search(r)]

    print(f"errors: {len(errors)}")
    for e in errors[:6]:
        print("  " + e[:200])
    if len(errors) > 6:
        print(f"  … {len(errors) - 6} more (see the log)")
    print(f"undefined references: {len(undef_ref)}" + (f" (+{len(expected)} expected)" if expected else "")
          + (": " + ", ".join(undef_ref[:8]) + (" …" if len(undef_ref) > 8 else "") if undef_ref else ""))
    print(f"undefined citations: {len(undef_cite)}"
          + (": " + ", ".join(undef_cite[:8]) + (" …" if len(undef_cite) > 8 else "") if undef_cite else ""))
    print(f"overfull hboxes: {overfull}")
    return 1 if (errors or (code not in (None, 0))) else 0


if __name__ == "__main__":
    sys.exit(main())
