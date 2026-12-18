#!/usr/bin/env bash
# audit.sh — inventory a directory as TSV on stdout and a summary on stderr.
set -euo pipefail
IFS=$'\n\t'

if [[ $# -ne 1 ]]; then
  echo "usage: audit.sh <directory>" >&2
  exit 64
fi

dir=$1

if [[ ! -d "$dir" ]]; then
  echo "error: not a directory: $dir" >&2
  exit 66
fi

inventory=$(
  find "$dir" -type f -not -path "*/.git/*" -printf "%s\t%P\n" \
    | LC_ALL=C sort -t$'\t' -k1,1nr -k2,2
)

if [[ -n "$inventory" ]]; then
  printf "%s\n" "$inventory"
fi

files=$(printf "%s" "$inventory" | grep -c . || true)
bytes=$(printf "%s\n" "$inventory" | awk -F'\t' 'NF { total += $1 } END { printf "%d", total + 0 }')

printf "files: %s\n" "$files" >&2
printf "bytes: %s\n" "$bytes" >&2
