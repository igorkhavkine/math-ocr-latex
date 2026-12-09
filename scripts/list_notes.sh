#!/usr/bin/env bash
# List all margin notes and corrections, with file, line, the scanned page they
# belong to (nearest preceding page marker), kind, and note ID.
#
# Usage:
#   bash scripts/list_notes.sh [--kind K] [--pages A-B] [tex ...]
#
#   tex ...      files to scan, in order (default: main.tex and chapters/*.tex)
#   --kind K     only these kinds, a regex over ambignote|errnote|editnote|correction
#                (e.g. --kind 'ambignote|errnote')
#   --pages A-B  only notes on page_idx A..B (e.g. the current batch)
#
# Output: <file>:<line>  p<page_idx>  <kind>  [<ID>]  <first 140 chars>
# then counts per kind. errnote* (unconfirmed) is listed as its own kind.
# Notes spanning several lines show only their first line. Commented-out
# lines are ignored.
set -euo pipefail

kind='ambignote|errnote|editnote|correction'
lo=0; hi=999999
files=()
while [[ $# -gt 0 ]]; do
  case $1 in
    -h|--help) sed -n '2,17p' "$0" | sed 's/^# \{0,1\}//'; exit 0 ;;
    --kind) kind=$2; shift 2 ;;
    --pages) lo=$((10#${2%-*})); hi=$((10#${2#*-})); shift 2 ;;
    *) files+=("$1"); shift ;;
  esac
done
if [[ ${#files[@]} -eq 0 ]]; then
  for f in main.tex chapters/*.tex; do [[ -f $f ]] && files+=("$f"); done
fi

awk -v kinds="$kind" -v lo="$lo" -v hi="$hi" '
  BEGIN { re = "\\\\(" kinds ")(inline)?\\*?[[{]" }
  FNR == 1 { page = "-" }
  /^% === page_idx [0-9]+ / { page = $4 + 0; next }
  /^[[:space:]]*%/ { next }
  {
    line = $0
    while (match(line, re)) {
      cmd = substr(line, RSTART, RLENGTH)
      rest = substr(line, RSTART + RLENGTH - 1)
      k = cmd; sub(/^\\/, "", k); sub(/[[{]$/, "", k); sub(/inline/, "", k)
      id = ""
      if (substr(rest, 1, 1) == "[") { id = substr(rest, 2); sub(/\].*/, "", id) }
      line = substr(line, RSTART + RLENGTH)
      if (page != "-" && (page < lo || page > hi)) continue
      if (page == "-" && lo > 0) continue
      printf "%s:%d  p%-4s %-10s %-5s %s\n", FILENAME, FNR, page, k, (id == "" ? "-" : "[" id "]"), substr(substr(cmd, 1, length(cmd) - 1) rest, 1, 140)
      count[k]++
    }
  }
  END {
    n = 0
    for (k in count) { printf "%s: %d  ", k, count[k]; n += count[k] }
    if (n == 0) printf "no notes or corrections found"
    printf "\n"
  }
' "${files[@]}"
