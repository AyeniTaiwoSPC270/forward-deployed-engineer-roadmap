# Automation: doing it to a thousand files

> Doing something once is a command. Doing it to every file in a folder, every night, without being watched, is a tool. The distance between those is smaller than it looks.

The script from the last chapter does one job for one input. Real work arrives as four hundred
files, or as "every night at 02:00", or as "whenever something changes". This chapter is the
three ways the shell scales a command: `find -exec`, `xargs`, and scheduling.

## Finding the right files

`find` is the tool every experienced person reaches for and every beginner avoids because the
syntax looks hostile. It is not: it is `find <where> <tests> <action>`.

```bash
$ find . -name "*.log"                       # by name
$ find . -iname "*.LOG"                      # case-insensitive
$ find . -type f                             # files only
$ find . -type d                             # directories only
$ find . -maxdepth 2 -type f                 # do not descend further
$ find . -size +10M                          # bigger than 10 MB
$ find . -mtime -7                           # modified in the last 7 days
$ find . -newer package.json                 # newer than a reference file
$ find . -name "*.py" -not -path "./.venv/*" # exclude a folder
$ find . -empty                              # empty files and folders
```

Two of these earn their keep immediately: `-size +10M` when a repository is mysteriously
huge, and `-mtime -1` when you cannot remember what you changed yesterday.

`find` prints paths one per line. Add `-print0` to separate with NUL bytes instead — and
remember that, because it is the fix for filenames with spaces.

## Running a command on each result

Two ways, one of which you should use.

```bash
# for each file, run a command
$ find . -name "*.tmp" -exec rm {} \;

# the same, but batching many files per command invocation
$ find . -name "*.tmp" -exec rm {} +
```

`{}` is the placeholder for the found path. `\;` ends the command and runs it **once per
file**; `+` ends it and passes **as many files as fit** in one call. The `+` form is much
faster, and for commands like `rm`, `wc` or `chmod` it is what you want. For a command that
takes exactly one file (some converters), use `\;`.

An alternative worth knowing, because it composes:

```bash
$ find . -name "*.md" -print0 | xargs -0 wc -l
$ find . -name "*.png" -print0 | xargs -0 -n1 -P4 convert -resize 50% 
```

- `-print0` + `-0` — NUL-separated, so spaces and newlines in names are safe.
- `-n1` — one argument per invocation.
- `-P4` — four in parallel. On a 4 GB laptop, four is already ambitious.

`xargs` with plain newline separation breaks on filenames containing spaces, which on Windows
is most of them. Always `-print0`/`-0`.

:::box red "The `find -exec` that deleted the wrong thing"
```bash
$ find . -name "*.log" -exec rm -rf {} \;
```
Runs `rm -rf` on every match. If the pattern is wrong, that is every file in the tree. Build
the habit in this order:

1. `find . -name "*.log"` — look at the list.
2. `find . -name "*.log" -exec echo rm {} \;` — look at the commands.
3. Replace `echo rm` with `rm`.

The middle step has saved more data than any backup strategy in this programme.
:::

## Loops versus streams

A `for` loop is fine when each iteration is one command and you want readable output:

```bash
for f in *.csv; do
  echo "== $f"
  python validate.py "$f"
done
```

A pipeline is better when you want one combined result:

```bash
find . -name "*.csv" -print0 | xargs -0 python validate.py | sort | uniq -c
```

And a loop is wrong when the list is enormous: `*.csv` with 100,000 matches overflows the
command line. `find ... -print0 | xargs -0` handles any number, because `xargs` batches.

The rule of thumb: **loops for control flow, streams for data.**

## Scheduling: cron, and the Windows equivalent

A script that runs when you remember is a chore. A script that runs at 02:00 is infrastructure.

On Linux and macOS, `cron`:

```bash
$ crontab -e
```

```cron
# minute hour day-of-month month day-of-week   command
0 2 * * *   /home/feyisayo/bin/backup.sh >> /home/feyisayo/logs/backup.log 2>&1
```

Five fields, then the command. `*/15` means every fifteen minutes, `0 2 * * 1` means 02:00 on
Mondays. The redirection at the end is not optional: cron captures output and mails it to
you, and on a machine with no mail configured, the output is simply lost — including the
error explaining why the job never ran.

On Windows, the equivalent is **Task Scheduler**, and the practical route from this course is
to keep the script in Git Bash and schedule `bash.exe -lc "~/bin/backup.sh"`. The `-lc` matters:
a login shell loads the environment that a plain non-interactive shell lacks, which is why
scheduled scripts cannot find `python` when they work fine at the prompt.

Three rules for anything scheduled:

1. **Absolute paths only.** Cron's working directory is your home folder, not the project.
2. **Redirect both streams to a log.** Otherwise success and failure are equally invisible.
3. **Make it idempotent.** A job that half-completed before the machine slept will run again.

:::box amber "Why the nightly job silently stopped"
The four causes, in order:

1. It needs a variable from `.bashrc` and cron does not read `.bashrc`.
2. It used a relative path, and cron's working directory is different.
3. It overwrote its own output file and crashed when the disk filled.
4. It ran fine, but the log grew to 40 GB and something else broke.

Check `crontab -l` first, then run the exact command by hand with `env -i` to simulate the
empty environment.
:::

## Making it a tool: `~/bin`

You have written `report.sh`. You run it maybe weekly. Put it on your `PATH` once and it
becomes a command:

```bash
$ mkdir -p ~/bin
$ mv report.sh ~/bin/report
$ chmod +x ~/bin/report
$ echo 'export PATH="$HOME/bin:$PATH"' >> ~/.bashrc
$ source ~/.bashrc
$ report ~/fde
```

Now it works from any directory, in any project, and it appears in `which report`. Five
minutes of setup, permanent payoff, and it is exactly what a "personal toolkit" is: scripts you
wrote once and refined for years.

Drop the `.sh`. Command names do not need extensions; the shebang says what runs the file.

## A worked automation: the daily report

Requirements: every morning, summarise yesterday's files in `~/fde`, keep 30 days of reports.

```bash
#!/usr/bin/env bash
# daily-report.sh — write a dated summary of ~/fde
set -euo pipefail
IFS=$'\n\t'

root="$HOME/fde"
out="$HOME/reports"
mkdir -p "$out"
stamp=$(date +%Y-%m-%d)

{
  echo "# Report for $stamp"
  echo
  echo "Files changed in the last 24 hours:"
  find "$root" -type f -mtime -1 -not -path "*/.git/*" | sort
  echo
  echo "Total size: $(du -sh "$root" | cut -f1)"
} > "$out/$stamp.md"

# keep 30 days
find "$out" -name "*.md" -mtime +30 -exec rm {} +
```

Test it by running it twice. Then schedule it. Then, a week later, look at the reports and
notice that the machine has been doing your bookkeeping.

:::practice "Automate one real chore this week"
1. Pick something you do weekly: backing up notes, counting lines of code, cleaning temp files.
2. Write it as a script with the header from chapter 6.
3. Install it in `~/bin`, drop the extension, `chmod +x`.
4. Run it from three different directories to prove the paths are right.
5. Schedule it (Task Scheduler or cron) and redirect output to a log.
6. The next day, check the log. If it is empty, the redirect is wrong.
:::

:::resources
READ | The Linux Command Line, chapter 17 (searching for files) | https://linuxcommand.org/tlcl.php | `find` and `xargs` with exercises

READ | BashFAQ 020: how to process a file list safely | https://mywiki.wooledge.org/BashFAQ/020 | Why `-print0` exists

WATCH | find and xargs in 20 minutes | https://www.youtube.com/results?search_query=find+xargs+tutorial+linux | Batching and parallel execution

READ | crontab.guru | https://crontab.guru | Paste a schedule, get English; the fastest way to stop guessing
:::

Automation without version control is a folder of scripts you are afraid to change. Time to fix
that permanently.
