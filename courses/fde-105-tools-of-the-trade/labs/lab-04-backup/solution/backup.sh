#!/usr/bin/env bash
# backup.sh — archive a folder, keep the three newest archives, log every run.
set -euo pipefail
IFS=$'\n\t'

if [[ $# -ne 2 ]]; then
  echo "usage: backup.sh <source-dir> <destination-dir>" >&2
  exit 64
fi

src=${1%/}
dest=${2%/}
stamp=$(date +%Y%m%d-%H%M%S)
log="$dest/backup.log"
backups="$dest/backups"

if [[ ! -d "$src" ]]; then
  echo "error: not a directory: $src" >&2
  exit 66
fi

if ! mkdir -p "$backups" 2>/dev/null || [[ ! -w "$backups" ]]; then
  echo "error: cannot write to: $dest" >&2
  exit 73
fi

name="backup-$stamp.tar.gz"
n=1
while [[ -e "$backups/$name" ]]; do
  name="backup-$stamp-$n.tar.gz"
  n=$((n + 1))
done

tmp=$(mktemp "$backups/.partial.XXXXXX")
trap 'rm -f "$tmp"' EXIT

if ! tar -czf "$tmp" -C "$src" . 2>/dev/null; then
  printf '%s fail tar\n' "$stamp" >> "$log"
  echo "error: could not archive $src" >&2
  exit 1
fi

mv "$tmp" "$backups/$name"
trap - EXIT

printf '%s ok %s\n' "$stamp" "$name" >> "$log"

# keep the three newest
find "$backups" -maxdepth 1 -name 'backup-*.tar.gz' -printf '%T@ %p\n' \
  | sort -nr \
  | tail -n +4 \
  | cut -d' ' -f2- \
  | while IFS= read -r old; do
      rm -f -- "$old"
    done
