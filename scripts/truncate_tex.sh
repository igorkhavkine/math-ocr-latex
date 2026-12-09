#!/usr/bin/env bash
# Snapshot of the transcription BEFORE the marker of a given page, as
# context for subagents (notation and terminology continuity). The result
# need not be well-formed LaTeX.
#
# Usage:
#   bash scripts/truncate_tex.sh <page_idx> [tex=main.tex] [top=main.tex]
#
# If tex is the top-level file (the default), the output is that file cut at
# the page's marker. If tex is a chapter file (the usual case in a chapter-file
# layout) the output is:
#   the FULL top-level file (preamble + \include lines)
#   + a marker line  % ##### TRUNCATED <tex> before page_idx NNN #####
#   + the chapter file cut at the page's marker.
#
# Markers look like:   % === page_idx 007 (printed p. 8) ===
# Writes scratch/main_upto_pNNN.tex and prints its path. If the page has no
# marker yet (the usual case: the page is about to be transcribed), the
# whole chapter file is used. Run it right before each subagent call, never
# ahead of time: the .tex files change between pages.
set -euo pipefail

if [[ $# -lt 1 || $1 == -h || $1 == --help ]]; then
  sed -n '2,19p' "$0" | sed 's/^# \{0,1\}//'
  exit 1
fi

page=$((10#$1))
tex=${2:-main.tex}
top=${3:-main.tex}
scratch=${SCRATCH_DIR:-scratch}
mkdir -p "$scratch"
out=$(printf '%s/main_upto_p%03d.tex' "$scratch" "$page")
marker=$(printf '%% === page_idx %03d ' "$page")

line=$(grep -n -F -- "$marker" "$tex" | head -1 | cut -d: -f1 || true)
if [[ -z $line ]]; then
  info="no marker for page_idx $page: whole $tex"
  last=$(wc -l < "$tex")
else
  last=$((line - 1)); info="lines 1-$last of $tex"
fi

if [[ $tex == "$top" ]]; then
  if [[ -z $line ]]; then cp "$tex" "$out"; else head -n "$last" "$tex" > "$out"; fi
else
  {
    cat "$top"
    printf '\n%% ##### TRUNCATED %s before page_idx %03d #####\n' "$tex" "$page"
    head -n "$last" "$tex"
  } > "$out"
  info="$top (full) + $info"
fi
echo "$out  ($info; $(wc -l < "$out") lines)"
