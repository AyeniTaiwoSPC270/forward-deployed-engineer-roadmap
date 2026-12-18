#!/usr/bin/env bash
# backup.sh — nightly backup with rotation and a log line.
#
# Copy this to ../submission/backup.sh and keep it executable.
#
# Contract:
#   backup.sh <source-dir> <destination-dir>
#   dest/backups/backup-YYYYmmdd-HHMMSS.tar.gz  containing the source's contents at the root
#   keep the three newest archives, delete older ones
#   append "<timestamp> ok <archive-name>" to dest/backup.log
#   exit 64 usage, 66 source missing, 73 destination unwritable
#
# Decisions to make before coding:
#   1. how do you avoid overwriting an archive when two runs land in the same second?
#   2. what happens to a half-written archive if the run is interrupted?

set -euo pipefail
IFS=$'\n\t'

# TODO 1: validate $# (exit 64)

# TODO 2: resolve src/dest, build the timestamp once, define the log path

# TODO 3: check the source is a directory (exit 66) and create/write-test dest/backups (73)

# TODO 4: build a unique archive name, handling the same-second case

# TODO 5: archive to a temporary path with tar -C "$src" . — never straight to the final name

# TODO 6: move it into place, append the ok line to the log

# TODO 7: rotate — keep the three newest, remove the rest

exit 0
