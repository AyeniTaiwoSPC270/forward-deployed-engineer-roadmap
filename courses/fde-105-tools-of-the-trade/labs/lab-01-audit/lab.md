# Lab 1 — The inventory audit

**Time:** 4 hours · **Weight:** 40% of the lab mark · **Due:** Saturday of week 4

## Goal

A customer sends you a folder: 40 GB, they think, and they want it migrated. Before you copy
anything you need the truth: how many files, how many bytes, and what the ten largest things
are. You will write a shell script that produces a machine-readable inventory, because the next
step is comparing two inventories and that comparison cannot read prose.

This is the first lab where the output is a **contract**: another program will consume it, so
the format is not negotiable.

## Required interface

```bash
./audit.sh <directory>
```

**stdout** — one line per regular file, recursively:

```
<bytes><TAB><path>
```

- `<path>` is relative to the directory given, using forward slashes.
- Lines are sorted by bytes **descending**; ties broken by path **ascending**.
- Paths containing a `.git` directory component are excluded.
- The script must handle filenames with spaces and with tabs in the name.

**stderr** — exactly two lines, after the stdout lines:

```
files: <count>
bytes: <total>
```

**Exit codes**

| Situation | Code | Where the message goes |
|---|---|---|
| success, including an empty directory | 0 | summary on stderr |
| wrong number of arguments | 64 | `usage: audit.sh <directory>` on stderr |
| argument is not a directory | 66 | one error line on stderr |

## Why stdout and stderr are split

The inventory is data. The summary is a message for a human. If you print the summary to
stdout, then `audit.sh data/ > inventory.tsv` writes the summary into the data file and every
downstream tool has to know to skip the last two lines. This separation is the point of the
exercise as much as the sorting is.

## Example

For a folder containing `a.txt` (10 bytes), `big/report.pdf` (2048 bytes) and `.git/objects/x`
(999999 bytes):

```bash
$ ./audit.sh sample
2048	big/report.pdf
10	a.txt
```
and on stderr:

```
files: 2
bytes: 2058
```

With streams separated, exactly:

```bash
$ ./audit.sh sample 2>/dev/null
2048	big/report.pdf
10	a.txt
$ ./audit.sh sample >/dev/null
files: 2
bytes: 2058
```

## Acceptance criteria

1. Recursive: files in subdirectories are included.
2. Sorted by size descending, ties by path ascending.
3. Relative paths, forward slashes, no leading `./`.
4. `.git` excluded at any depth, including `.git/objects/...`.
5. Summary on stderr, exactly `files: N` then `bytes: M`.
6. Exit 64 for zero or two arguments; 66 for a non-directory; 0 otherwise.
7. Works with spaces in filenames and in the directory argument.
8. Passes `shellcheck` with no errors (`shellcheck audit.sh`).

## How it is marked

| Criterion | Points |
|---|---|
| Correct lines and ordering on a mixed tree | 25 |
| Byte totals and file counts exact | 15 |
| `.git` exclusion at depth | 10 |
| stdout/stderr separation, exact summary lines | 15 |
| Exit codes and usage message | 15 |
| Spaces and tabs in paths | 10 |
| `shellcheck` clean | 10 |

Pass mark 70. Run the hidden tests with `python -m pytest tests/ -v` from this folder.

## Hint ladder

1. **Everything prints but the sorting is wrong.** Your `sort` is sorting text. Use
   `sort -t$'\t' -k1,1nr -k2,2` — numeric, descending, then the path.
2. **Paths come out absolute.** `find "$dir" -printf "%P\n"` prints the path relative to the
   search root; `%p` prints the full path. Use `%P`.
3. **The tab is missing.** `-printf "%s\t%P\n"` is a single quoted argument; the `\t` is
   interpreted by `find`, not by the shell.
4. **Filenames with tabs break parsing.** They do — a tab in a filename is genuinely ambiguous
   in a TSV format. Your script should still not crash; the hidden tests only require spaces to
   survive intact.
5. **The empty directory fails.** `wc -l` on empty input prints `0`; `awk` with no input prints
   `0` from the `END` block. Check both paths explicitly.
6. **`shellcheck` complains about `ls`.** Correct: never parse `ls`. Use `find`.

## What good looks like

The script is ten lines of real logic, and it is boring. It has a usage message, it quotes
everything, it uses `set -euo pipefail`, and running it twice gives the same output. That
combination — small, strict, repeatable — is the whole standard for shell work in this
programme.
