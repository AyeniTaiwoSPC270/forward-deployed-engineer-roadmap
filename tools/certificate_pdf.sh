#!/usr/bin/env bash
# Print every certificate HTML in build/certificates/ to a PDF beside it.
# Usage: bash tools/certificate_pdf.sh
set -euo pipefail

CHROME=""
for candidate in \
  "/c/Program Files/Google/Chrome/Application/chrome.exe" \
  "/c/Program Files (x86)/Google/Chrome/Application/chrome.exe" \
  "$(command -v google-chrome || true)" \
  "$(command -v chromium || true)"; do
  if [ -n "$candidate" ] && [ -x "$candidate" ]; then CHROME="$candidate"; break; fi
done
if [ -z "$CHROME" ]; then
  echo "no Chrome found; open the HTML files and print to PDF by hand" >&2
  exit 1
fi

cd "$(dirname "$0")/.."
for file in build/certificates/*.html; do
  out="${file%.html}.pdf"
  # Chrome on Windows needs a native path (D:/...), not an MSYS path (/d/...).
  win_out=$(cygpath -m "$(pwd)/$out")
  win_src=$(cygpath -m "$(pwd)/$file")
  "$CHROME" --headless --disable-gpu --no-pdf-header-footer \
    --print-to-pdf="$win_out" "file:///$win_src" >/dev/null 2>&1
  echo "-> $out"
done
