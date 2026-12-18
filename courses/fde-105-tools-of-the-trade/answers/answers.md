# Model answers

> Mark in whole marks only. Where an answer is defensible but differs from this book, award the marks and note the difference. The exam tests understanding of the machine, not recall of flags.

## Section A (20 marks, 2 each)

**A1.** `cd reports` is relative to where you are; `cd /reports` is absolute, from the filesystem root. The absolute form fails (or lands somewhere unintended) when the folder is actually a subdirectory of the current one. *2 for relative/absolute plus the failure; 1 for "one is absolute" only.*

**A2.** Owner may read and write; group and everyone else may only read. The execute bit is off, so nobody can run it as a program, and nobody outside owner/group can write to it. *2 for read/write for owner and read for the rest, including the missing execute; 1 for `rw-r--r--` with no interpretation.*

**A3.** Two of: waiting on input, waiting on a lock or network, sleeping, or stuck in a loop. `ps -o pid,stat,etime,cmd -p <pid>` shows state (`S` sleeping, `R` running, `D` uninterruptible); `strace -p <pid>` or `top` shows what it is doing. *2 for a plausible pair with a matching command; 1 for the commands without a cause.*

**A4.** `uniq` compares only adjacent lines, so separated duplicates survive. `sort` brings equal lines together first, which is why the pair is always `sort | uniq` (or `sort -u`). *2 for adjacency; 1 for "sort groups them" without saying why it matters.*

**A5.** `>` truncates the file before writing; `>>` appends. `>` on a file you are also reading (e.g. `grep x file > file`) empties it first and you lose the data. *2 for truncate versus append plus the self-truncation hazard; 1 for the bare difference.*

**A6.** 0 success, 1 general error, 64 usage error (sysexits). Shells, `&&`/`||` chains, cron, CI and any wrapper script read them; a person rarely does. *2 for 0/1/64 and the "programs read them" point; 1 for 0 and non-zero only.*

**A7.** Because the file is run by a different shell, from a different working directory, with a different environment: relative paths break, aliases and functions from your interactive session are absent, and an unset variable behaves differently. Pasted lines also inherit your current directory. *2 for two of those; 1 for "environment" alone.*

**A8.** Working tree: the files on disk you edit. Index: the staged snapshot the next commit will contain. Commit: an immutable snapshot with a parent, a message and an author. *2 for all three; 1 for two.*

**A9.** `git restore` rewrites files from the index or a commit — it discards uncommitted edits, and they are gone unless they were staged (then the index copy survives). `git reset --hard` moves the branch pointer **and** rewrites the working tree and index, so committed work can be orphaned — recoverable via `git reflog` for a while, not by `git restore`. *2 for "restore touches files, reset moves the branch too" plus reflog; 1 for one of them.*

**A10.** Two of: it wrote to a file instead of stdout (check the redirect in the script and `ls -l` the target); stdout was swallowed by a pipeline or `cron` mail (run it by hand, add `2>&1`, or `strace`/`bash -x`); it exited early on an empty match (add `echo` markers or run `bash -x`). The distinguishing command: `bash -x ./script.sh` and compare, or `./script.sh > out.txt 2> err.txt` and read both. *2 for two causes with a command that separates them; 1 for causes only.*

## Section B (24 marks)

**B1. 8 marks.** Three triads: owner, group, others; each has read (`r`, 4), write (`w`, 2), execute (`x`, 1). Execute is separate because reading a file and running it are different permissions — a script can be readable and still not executable, which is the usual "permission denied" on a fresh clone. A directory with `r--` can be listed but not entered (`cd` fails: execute on a directory means traverse), so you see names you cannot open. Check with `ls -l` and `stat file`. *2 for triads/values, 2 for execute, 2 for directory traverse, 2 for the command.*

**B2. 6 marks.** Every tool reads text on stdin and writes text on stdout, so unrelated programs compose: `grep ERROR app.log | cut -d' ' -f1 | sort | uniq -c | sort -nr` counts errors per day. It breaks with binary data (images, archives), with records containing the delimiter (CSV fields with commas or newlines), and with very large records where line-orientation is wrong. `awk -F,` on quoted CSV is the classic failure: it splits inside a quoted field. *3 for a correct three-stage pipeline with the claim explained, 3 for one real break with its reason.*

**B3. 5 marks.** Any three: (a) `*` skips dotfiles, so `.env` and `.git` are silently lost — use `cp -a source/. dest/`. (b) A file deleted at the source is never deleted at the destination, so the "backup" grows stale — use `rsync -a --delete`. (c) It copies onto the previous backup in place, so a failed copy leaves a half-updated destination — copy to a temporary directory and rename. (d) Globs break on spaces and on too many files (`argument list too long`) — use `find -exec` or `rsync`. (e) No log and no exit-status check: failure is invisible. *5 for three distinct failures with fixes; 3 for two; 1 for one.*

**B4. 5 marks.** `-e` exits on an unchecked simple command, but not inside `if`, `while`, `&&` chains, or command substitutions in an assignment — and a failing command in a pipeline is ignored without `pipefail`. `-u` catches unset variables but not empty ones (`${x:-}`) and not `$@` misuse. `-o pipefail` fixes the pipeline status, but the script still does nothing with it unless it exits or logs; and `set -e` is disabled in any function called in a condition. So the header makes failure *visible earlier*; it does not decide what to do. *5 for a specific failure per part; 3 for "they don't catch everything"; 1 for restating the flags.*

## Section C (20 marks, 5 each)

**C1.** Deletes every `.csv` under the current directory older than seven days, printing each name. Problems: it is irreversible and unlogged; `find` includes files inside `.git` or vendor folders; a CSV whose name begins with `-` is read as an option by `rm` (fix: `rm -v --`); and `-mtime +7` is coarse (anything from 7 to 8 days). *5 for delete-old-CSV plus two real hazards; 3 for the behaviour with one hazard; 1 for "deletes files".*

**C2.** Sums the third comma-separated field of every row after the header and prints it with two decimals. Problems: quoted fields containing commas shift the columns; non-numeric values are coerced to 0 silently, so a corrupt row vanishes from the total; CRLF line endings leave `\r` on the last field; a missing field counts as 0. *5 for sum plus two failure modes; 3 for sum plus one.*

**C3.** Archives the contents of `~/projects` into `backup-YYYY-MM-DD.tar.gz` in the current directory. Problems: it archives everything (`.git`, `node_modules`, virtualenvs) and can be huge; a second run the same day silently overwrites the first; there is no verification that the archive is readable; the archive is written where the shell happens to be, not to a defined destination. *5 for the behaviour plus two; 3 for behaviour plus one; 1 for "makes a tarball".*

**C4.** Shows a one-line graph of every branch and tag, newest 20 commits, decorated. Problems: `--all` mixes branches so the graph is not the history of `main`; `head -20` truncates and can close the pipe early (`git` may report a broken pipe); decorations differ by Git version, so the output is not stable for a screenshot in a report. *5 for graph plus two; 3 for graph plus one.*

## Section D (20 marks)

**D1. 14 marks.** A correct script, e.g.:

```bash
#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 1 ]]; then
  echo "usage: sweep.sh <directory>" >&2
  exit 64
fi

dir=$1
if [[ ! -d "$dir" ]]; then
  echo "error: not a directory: $dir" >&2
  exit 66
fi

ignore_file="$dir/.sweepignore"
ignored=()
if [[ -f "$ignore_file" ]]; then
  while IFS= read -r pattern; do
    [[ -n "$pattern" ]] && ignored+=("$pattern")
  done < "$ignore_file"
fi

matches_ignore() {
  local rel=$1
  local p
  for p in "${ignored[@]}"; do
    # shellcheck disable=SC2053
    [[ $rel == $p ]] && return 0
  done
  return 1
}

count=0
total=0
tmp=$(mktemp)
trap 'rm -f "$tmp"' EXIT

while IFS= read -r -d '' path; do
  rel=${path#"$dir"/}
  matches_ignore "$rel" && continue
  size=$(wc -c < "$path")
  printf '%s\t%s\n' "$size" "$rel" >> "$tmp"
  count=$((count + 1))
  total=$((total + size))
done < <(find "$dir" -path "$dir/.*" -prune -o -type f -print0)

sort -t$'\t' -k1,1nr "$tmp"
printf 'files: %s bytes: %s\n' "$count" "$total" >&2
```

Marking: usage 64 and directory 66 (3), hidden-directory pruning with hidden files still counted (3), ignore file applied to relative paths (3), exact TSV with real tabs and numeric descending sort (3), summary on stderr with correct count and total (2). *Total 14.*

**D2. 3 marks.** E.g. `*.log`, `node_modules/*`, `*.pyc`, `.venv/*`. Reason: generated files are not source, they are large, and they churn, so they drown the signal. *3 for a sensible pattern with a reason; 1 for the pattern alone.*

**D3. 3 marks.** Create a temporary directory with two files and one matching pattern, run the script against it, and assert the output lines. Use `mktemp -d` and delete it after; no need for the real project. *3 for a small fixture plus an assertion; 2 for "make a test folder" without an assertion.*

## Section E (16 marks)

**E1. 6 marks.** Four of, in a sensible order: did it run — `grep report ~/logs/report.log | tail` and `grep CRON /var/log/syslog | tail`; did it exit cleanly — add `; echo "rc=$?"` to a manual run or check `journalctl`; what did it see — `ls -l ~/reports`, `wc -l` the source file; run it by hand as the same user with the same environment — `bash -x ~/report.sh`, and compare `env` under cron (cron has a minimal `PATH`). *6 for four commands that answer four different questions; 4 for three; 2 for "check the log".*

**E2. 4 marks.** Data side: the upstream export ran late or empty (check the source file's mtime and row count); the query filters on a date that moved (a month boundary, a timezone offset); the file arrived with a different name or encoding. Environment side: cron's `PATH` or working directory differs, so the relative input path resolved elsewhere; a credential expired. *4 for two data causes plus one environment cause; 2 for two plausible causes only.*

**E3. 3 marks.** `python` is Python 2, so Python-3 syntax (f-strings, `print(..., file=...)` in some forms, type hints) is a `SyntaxError`, the script never runs, and the job fails — but cron mails the error and nobody reads the mail, so the failure is silent. Why it "worked" before: either the script was recently changed to Python-3-only syntax, or the server's `python` symlink was changed by an upgrade. *3 for "SyntaxError, silent because cron output is unread" plus a coherent reason for the change; 2 for the SyntaxError without the silence; 1 for "wrong Python".*

**E4. 3 marks.** Something like: "Last night's report is empty. The scheduled job ran but produced no rows; nothing else is affected and no data was lost. I am checking the source export and the job's environment, and I will send you an update by 11:00 today, with the corrected report attached if the source data is intact." Must state the symptom, the scope ("nothing else affected"), and a time. *3 for all three; 2 for symptom and time; 1 for an apology with no facts.*
