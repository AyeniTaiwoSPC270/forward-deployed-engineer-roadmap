# Lab 4 — The backup that runs itself

**Time:** 5 hours · **Weight:** 40% of the lab mark · **Due:** Saturday of week 6

## Goal

Write the script that runs every night on a machine you are not sitting at: it archives a
folder, keeps the last three archives, and writes one line of truth to a log whether it worked
or not.

This is the first lab where failure is normal. Disks fill, folders disappear, permissions
change at 03:00, and nobody is watching. The script must be correct when nobody is watching —
which means every failure path needs to be decided in advance.

## Required interface

```bash
./backup.sh <source-dir> <destination-dir>
```

**What it does on success**

1. Creates `<destination>/backups/` if it does not exist.
2. Writes `<destination>/backups/backup-YYYYmmdd-HHMMSS.tar.gz` containing the **contents** of
   the source directory at the archive root (not the directory itself).
3. Keeps only the **three newest** archives; older ones are deleted.
4. Appends one line to `<destination>/backup.log`:

```
2026-11-28-031500 ok backup-20261128-031500.tar.gz
```

5. Prints nothing to stdout.

**Name collisions.** Two runs in the same second must not overwrite each other. If the name
exists, append `-1`, `-2`, … before `.tar.gz`:
`backup-20261128-031500-1.tar.gz`.

**Exit codes**

| Situation | Code | Behaviour |
|---|---|---|
| success | 0 | archive, rotation, log line |
| wrong argument count | 64 | usage on stderr, nothing created |
| source is not a directory | 66 | error on stderr, no archive, no log line |
| destination cannot be created or written | 73 | error on stderr, no archive |

## Log format

One line per run, appended, never rewritten:

```
<timestamp> ok <archive-name>
<timestamp> fail <reason>
```

Success lines are exactly the shape above. On failure the reason is free text, but the line
must begin with the timestamp and `fail`, so a monitoring tool can grep for it. This is the
part most people skip, and it is the part that matters: a backup with no log is a rumour.

## Acceptance criteria

1. Archive contains the source's files at the root — `a.txt`, not `source/a.txt`.
2. Archive is valid gzip and readable by `tar`.
3. Four runs leave exactly three archives, and the three kept are the newest.
4. Log has one line per successful run, in the format above.
5. Same-second runs produce distinct archive names; no data is overwritten.
6. Exit 64 / 66 / 73 as specified; a failed run creates no archive and writes no `ok` line.
7. Destination created if missing, including `backups/`.
8. No temporary files left behind after a successful or failed run.
9. `shellcheck backup.sh` clean.

## How it is marked

| Criterion | Points |
|---|---|
| Archive contents at root, valid gzip | 20 |
| Rotation keeps exactly three newest | 25 |
| Log format and append behaviour | 15 |
| Failure paths: exit codes, no partial output | 20 |
| Same-second collision handling | 10 |
| Temp cleanup (`mktemp` + `trap`) | 10 |

Pass mark 70. Tests: `python -m pytest tests/ -v`.

## Hint ladder

1. **The archive contains `source/file.txt`.** `tar -czf out.tar.gz "$src"` archives the folder.
   You want `tar -czf out.tar.gz -C "$src" .`, which changes into the folder first.
2. **Rotation deletes the new archive.** Sort by modification time descending, then delete
   everything from line 4 onwards: `... | sort -nr | tail -n +4`.
3. **Rotation misses files with spaces.** Do not parse `ls`. Use `find -printf '%T@ %p\n'` and
   cut on the first space only.
4. **The log line has no timestamp.** Build it once at the top into a variable and reuse it, so
   the filename and the log agree even across a second boundary.
5. **A failed run leaves an empty archive.** Write the archive to a temporary name, verify it,
   then `mv` it into place. `trap 'rm -f "$tmp"' EXIT` covers the interruption case.
6. **The three-newest test fails after four fast runs.** You did not handle the same-second
   collision, so a later run overwrote an earlier one and you have three files but four log
   lines.

## The professional detail

A backup script earns trust by being boring: fixed layout, one log line, rotation that cannot
delete the archive it just wrote, and no stdout. When it is scheduled (chapter 7), the log is
the only evidence it ran. Write the log line before you write the rotation, and test the script
by deleting the source folder and reading what it says.
