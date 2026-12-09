#!/usr/bin/env bash
# Print the LaTeX of one scanned page: from its marker up to the next page
# marker (or \end{document}, or the end of the file), preceded by a few lines
# of context before the marker.
#
# Usage:
#   bash scripts/page_tex.sh <page_idx> [--context N] [tex ...] > scratch/page_pNNN.tex
#
# The tex files are searched in order for the page's marker; default:
# main.tex and chapters/*.tex. --context N prints the N lines before the
# marker (default 15; 0 for none) between "% --- context ---" lines, because
# a page often starts in the middle of a paragraph, statement or display.
# The context is not part of the page.
#
# Markers look like:   % === page_idx 007 (printed p. 8) ===
# File name and line numbers go to stderr, so a redirected file stays clean.
set -euo pipefail

usage() { sed -n '2,16p' "$0" | sed 's/^# \{0,1\}//'; }
if [[ $# -lt 1 || $1 == -h || $1 == --help ]]; then usage; exit 1; fi

page=$((10#$1)); shift
ctx=15
files=()
while [[ $# -gt 0 ]]; do
  case $1 in
    --context) ctx=$2; shift 2 ;;
    *) files+=("$1"); shift ;;
  esac
done
if [[ ${#files[@]} -eq 0 ]]; then
  for f in main.tex chapters/*.tex; do [[ -f $f ]] && files+=("$f"); done
fi
marker=$(printf '%% === page_idx %03d ' "$page")

tex=""
for f in "${files[@]}"; do
  if grep -q -F -- "$marker" "$f"; then tex=$f; break; fi
done
if [[ -z $tex ]]; then
  echo "no marker \"$marker\" in: ${files[*]}" >&2
  exit 1
fi

awk -v m="$marker" -v tex="$tex" -v ctx="$ctx" '
  { buf[NR] = $0 }
  index($0, m) == 1 && !start {
    start = NR
    from = NR - ctx; if (from < 1) from = 1
    if (ctx > 0 && from < NR) {
      print "% --- context (" tex " lines " from "-" NR - 1 ", before the page) ---"
      for (i = from; i < NR; i++) print buf[i]
      print "% --- end of context ---"
    }
    print; next
  }
  start && !end && (/^% === page_idx [0-9]+ / || /\\end\{document\}/) { end = NR - 1; exit }
  start && !end { print }
  END {
    if (!end) end = NR
    print "(" tex " lines " start "-" end ")" > "/dev/stderr"
  }
' "$tex"
