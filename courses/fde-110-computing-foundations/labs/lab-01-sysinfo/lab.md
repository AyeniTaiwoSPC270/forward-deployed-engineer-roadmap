# Lab 1 — Measure the machine

**Time:** 3 hours · **Weight:** 20% of the lab mark · **Due:** Saturday of week 4

## Goal

Write `sysinfo.sh`, a script that reports what a machine is made of: hostname, operating system,
core count, memory, and free disk space. It must work when pointed at a *fake* root directory,
because that is how you test anything that reads `/proc` without owning a Linux box.

This lab is about two things: reading the kernel's own files instead of guessing from a
screenshot, and writing a script that can be tested.

## Required interface

```bash
./sysinfo.sh [root]
```

`root` defaults to `/`. The script reads:

| File under root | Contains |
|---|---|
| `proc/cpuinfo` | one `processor` line per logical core; a `model name` line |
| `proc/meminfo` | a `MemTotal:  <n> kB` line |
| `etc/os-release` | a `PRETTY_NAME="..."` line |
| `df.txt` | the output of `df -P` (one header line, then one line per filesystem) |

It prints exactly five lines to **stdout**, tab-separated, in this order:

```
host	<hostname>
os	<PRETTY_NAME with surrounding quotes removed>
cores	<number of processor lines>
mem_mb	<MemTotal in kB ÷ 1024, integer, rounded down>
disk_free_mb	<Available column of the first data line in df.txt ÷ 1024, integer, rounded down>
```

Then one line to **stderr**: `checks: 5`.

**Exit codes**

| Situation | Code |
|---|---|
| success | 0 |
| more than one argument | 64 |
| root is not a directory | 66 |
| any of the four input files is missing | 66 |

If a file is missing, print nothing to stdout: a half-report is worse than no report.

## Example

```bash
$ ./sysinfo.sh fixtures/laptop
host	thinkpad
os	Ubuntu 24.04.1 LTS
cores	8
mem_mb	7680
disk_free_mb	39062
checks: 5
```

## Acceptance criteria

1. Exactly five lines on stdout, tab-separated, in the order above.
2. No trailing whitespace, no quotes around the OS name.
3. Memory and disk converted to MB by integer division by 1024.
4. `checks: 5` on stderr only.
5. Exit 64 on two arguments, 66 on a missing file or a non-directory root.
6. Nothing on stdout when the run fails.
7. `shellcheck sysinfo.sh` clean, and `set -euo pipefail` at the top.

## How it is marked

| Criterion | Points |
|---|---|
| Five correct lines, exact format | 35 |
| Integer conversion and rounding down | 15 |
| Failure paths and exit codes | 25 |
| Silence on stdout for failed runs | 15 |
| Strict header, shellcheck clean | 10 |

Pass mark 70. Tests: `python -m pytest tests/ -v`.

## Hint ladder

1. **`grep -c processor` gives the wrong number.** `model name` also contains the word... no,
   it does not. But `processor` appears in other lines on some systems. Count with
   `grep -c '^processor'`.
2. **`awk` prints `MemTotal:  8058984 kB` whole.** `awk '/^MemTotal:/ {print int($2/1024)}'`.
3. **`df.txt` has wrapped lines.** `df -P` does not wrap; that is why the fixture is `-P` output.
   Take the second line (`NR==2`) and field 4.
4. **The quote removal fails when the value has spaces.** Use
   `sed -n 's/^PRETTY_NAME="\(.*\)"$/\1/p'` rather than `cut`.
5. **The script prints a partial report then exits 66.** Check all four files before printing
   anything: validate first, report second.
6. **Tests cannot run on Windows.** That is why the root is a parameter. Everything the script
   reads is a text file, and text files can be fabricated.

## The professional detail

Reading `/proc` is how monitoring agents work. Parameterising the root is how they are tested.
If you ever write a tool that reports on a machine, this shape — read, validate, then print —
is the one that survives contact with a machine where one file is missing.
