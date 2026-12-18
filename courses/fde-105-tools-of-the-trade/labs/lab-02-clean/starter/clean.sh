#!/usr/bin/env bash
# clean.sh — normalise a customer CSV.
#
# Copy this file to ../submission/clean.sh and keep it executable:
#   chmod +x clean.sh
#
# Contract:
#   clean.sh <input.csv> <output.csv>
#   output: header lowercased and underscored, values trimmed, LF endings,
#           rows with an empty/non-numeric/zero/negative amount dropped
#   stderr: "kept: N" then "dropped: M"
#   exit:   64 usage, 66 missing input, 73 cannot write output
#
# Two decisions to make before you code:
#   1. which column is the amount, and what makes a value invalid?
#   2. do you write the output file before or after you know the input is good?

set -euo pipefail
IFS=$'\n\t'

# TODO 1: check $# is exactly 2, else usage on stderr and exit 64

# TODO 2: check the input file exists (exit 66) and the output directory is writable (exit 73)

# TODO 3: transform with awk (or sed + awk), sending the result to a temporary file

# TODO 4: only when the transformation succeeded, move the temporary file onto the output path

# TODO 5: print the kept and dropped counts to stderr

exit 0
