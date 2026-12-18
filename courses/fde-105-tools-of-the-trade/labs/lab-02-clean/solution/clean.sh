#!/usr/bin/env bash
# clean.sh — normalise a customer CSV into a strict, LF-terminated file.
set -euo pipefail
IFS=$'\n\t'

if [[ $# -ne 2 ]]; then
  echo "usage: clean.sh <input.csv> <output.csv>" >&2
  exit 64
fi

input=$1
output=$2

if [[ ! -f "$input" ]]; then
  echo "error: no such file: $input" >&2
  exit 66
fi

outdir=$(dirname "$output")
if [[ ! -d "$outdir" || ! -w "$outdir" ]]; then
  echo "error: cannot write to: $output" >&2
  exit 73
fi

# Validate first, write second: a failed run must not leave a half-written file.
tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT

awk -F',' -v OFS=',' '
function trim(s) { gsub(/^[[:space:]]+|[[:space:]]+$/, "", s); return s }
NR == 1 {
  for (i = 1; i <= NF; i++) {
    field = trim($i)
    gsub(/[[:space:]]+/, "_", field)
    $i = tolower(field)
  }
  print
  next
}
{
  for (i = 1; i <= NF; i++) $i = trim($i)
  amount = $2
  if (amount !~ /^[0-9]+(\.[0-9]+)?$/ || amount + 0 <= 0) {
    dropped++
    next
  }
  print
  kept++
}
END { printf "kept: %d\ndropped: %d\n", kept + 0, dropped + 0 > "/dev/stderr" }
' "$input" > "$tmp"

mv "$tmp" "$output"
