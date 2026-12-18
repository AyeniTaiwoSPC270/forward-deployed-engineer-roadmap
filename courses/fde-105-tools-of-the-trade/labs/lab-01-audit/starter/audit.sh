#!/usr/bin/env bash
# audit.sh — inventory a directory.
#
# Copy this file to ../submission/audit.sh, keep the executable bit:
#   chmod +x audit.sh
#
# Required output, exactly:
#   stdout: <bytes><TAB><relative path>   sorted by bytes descending, then path
#   stderr: "files: N" then "bytes: M"
#   exit 64 on wrong argument count, 66 on a non-directory, 0 otherwise
#
# Before you write a line: decide how you will exclude .git at any depth,
# and how you will get a path relative to the argument rather than absolute.

set -euo pipefail
IFS=$'\n\t'

# TODO 1: validate $# — usage message on stderr, exit 64

# TODO 2: read the directory into a variable and check it is a directory (exit 66)

# TODO 3: build the inventory with find, excluding */.git/*, printing size and %P

# TODO 4: sort: numeric descending on field 1, ascending on field 2, tab-separated

# TODO 5: print the inventory to stdout (nothing at all if it is empty)

# TODO 6: print "files: N" and "bytes: M" to stderr

exit 0
