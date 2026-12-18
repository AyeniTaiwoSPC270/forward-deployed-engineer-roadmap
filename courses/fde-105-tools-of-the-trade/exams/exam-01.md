# Examination paper

> **Two hours. Closed book. 100 marks. Pass mark 70.** Answer every question. One sentence means one sentence: padding costs marks in Section A.

Name: ______________________  Date: ____________  Score: ______ / 100

## Section A — Ten short answers (20 marks, 2 each)

**A1.** Explain why `cd reports` and `cd /reports` are different commands, and which one breaks when the folder is one level down.

**A2.** What does `chmod 644 report.txt` allow, and for whom? Name the two people it shuts out.

**A3.** A process is "running" but the terminal is silent. Name two things the process might be doing and the command you would run to tell which.

**A4.** `sort` and `uniq` are almost always used together in that order. Why does `uniq` alone fail to remove duplicate lines that are not adjacent?

**A5.** What is the difference between `>` and `>>` when the file already exists?

**A6.** Give the exit-code convention for success, a general error, and a usage error, and say who reads those numbers.

**A7.** Why does a script that works when you paste it line by line sometimes fail when you run it as a file?

**A8.** In Git, what is the difference between the working tree, the index and a commit? One line each.

**A9.** `git reset --hard` and `git restore` can both discard your edits. State the difference in what they touch, and which is recoverable.

**A10.** Your script prints nothing and exits 0, but the log shows it ran. Give two explanations and the command that distinguishes them.

## Section B — Concepts (24 marks)

**B1. (8 marks)** Explain the permission model on a file: what the three triads mean, why the execute bit exists separately, and what happens when a directory is `r--` for you. Include the command you would use to check.

**B2. (6 marks)** "Text streams are the universal interface." Explain what that claim means in practice, using a pipeline of at least three commands, and name one thing that breaks it (and why).

**B3. (5 marks)** A colleague keeps a `backup.sh` that copies files with `cp -r source/* dest/`. Give three ways it loses data or produces a wrong result, and one line of the fix for each.

**B4. (5 marks)** Why does the book insist that `set -euo pipefail` is not the same as error handling? Give a case where each of the three parts fails to save you.

## Section C — Read the command (20 marks, 5 each)

For each snippet: say what it does, and name one thing that will go wrong on a real folder.

**C1.**

```bash
find . -name '*.csv' -mtime +7 -print0 | xargs -0 rm -v
```

**C2.**

```bash
awk -F, 'NR>1 { total += $3 } END { printf "%.2f\n", total }' orders.csv
```

**C3.**

```bash
tar -czf "backup-$(date +%F).tar.gz" -C "$HOME/projects" .
```

**C4.**

```bash
git log --oneline --graph --all | head -20
```

## Section D — Write the script (20 marks)

Write `sweep.sh`:

```bash
./sweep.sh <directory>
```

It prints, to stdout, one line per regular file under the directory, in this TSV format:

```
<bytes>\t<relative path>
```

sorted by size descending. It must:

1. skip hidden directories (names beginning with `.`) but include hidden files at the top level;
2. exclude anything matched by a file called `.sweepignore` in the directory, one glob per line;
3. print a summary to **stderr**: `files: <n> bytes: <total>`;
4. exit 64 on wrong usage, 66 if the directory does not exist.

Write the whole script. Marks are for behaviour, not for cleverness: a plain loop that is correct beats a one-liner that is not.

**D1. (14 marks)** The script.

**D2. (3 marks)** One line of `.sweepignore` you would commit to a project, and why.

**D3. (3 marks)** How would you test the ignore rule without creating a thousand files?

## Section E — The incident (16 marks)

A nightly job on a customer's Linux server has been "working" for months. This morning the customer says last night's report is empty.

You have SSH access. The job is in the user's crontab, and its script writes to `~/reports/` and logs to `~/logs/report.log`.

**E1. (6 marks)** List, in order, the first four things you check, with the exact command for each. No credit for "check the logs" without a command.

**E2. (4 marks)** The log's last line reads `report generated: 0 rows`. Give two plausible causes on the data side and one on the environment side.

**E3. (3 marks)** You find the crontab line uses `python report.py` while the script has a shebang for `python3`, and `python` on this server is Python 2. Explain what would actually happen, and why the job "worked" before.

**E4. (3 marks)** Write the one-paragraph message you send the customer at 09:00, before you have the fix. It must say what is broken, what is not, and when they will hear from you again.

---

*End of paper. Total 100 marks. Pass 70.*
