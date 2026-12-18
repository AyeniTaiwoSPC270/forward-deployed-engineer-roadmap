# Pipes and redirection: the shell as plumbing

> A Unix command does one small thing and reads text. Everything powerful in this course comes from joining those small things together.

There is a design decision underneath the whole Unix world, made in 1973 and never
successfully replaced: programs should read a stream of text and write a stream of text, and
the shell should be able to connect the output of one to the input of the next. The result is
that a hundred tiny programs compose into an infinite number of tools, and you only have to
learn the tiny ones.

This chapter is about that connection. It is the highest-value hour in the course.

## The three streams, concretely

Every process starts with three open files:

| Number | Name | Default | Purpose |
|---|---|---|---|
| 0 | stdin | your keyboard | what the program reads |
| 1 | stdout | your terminal | normal output |
| 2 | stderr | your terminal | errors and diagnostics |

Both 1 and 2 print to the screen by default, which is why you cannot tell them apart until you
separate them. Redirection is how you separate them.

## Redirection: moving the streams

```bash
$ command > out.txt          # stdout to a file, overwriting
$ command >> out.txt         # stdout appended
$ command 2> err.txt         # stderr to a file
$ command > out.txt 2>&1     # both to the same file
$ command &> out.txt         # Bash shorthand for both
$ command 2>/dev/null        # discard errors
$ command < input.txt        # read from a file instead of the keyboard
```

`2>&1` reads as "send stream 2 to wherever stream 1 currently points". Order matters, and it
is the classic interview question:

```bash
$ command > out.txt 2>&1     # both in out.txt        (correct)
$ command 2>&1 > out.txt     # errors on screen, stdout in out.txt  (probably not what you meant)
```

In the second line, `2>&1` is evaluated first, when stream 1 still points at the terminal, so
stderr copies the terminal; then stdout is redirected. This is not trivia: it is the reason
cron emails you error output when you thought you had captured everything.

:::box blue "Why not just use an editor?"
Redirection exists so that output can be *used*: diffed with yesterday's, committed, grepped,
piped to a mail program. A report you can only read is a report you cannot check. In FDE-105's
labs, half the marks are for producing files that another command can consume.
:::

## Pipes: stdout of one becomes stdin of the next

The vertical bar connects programs:

```bash
$ ls -l | wc -l                  # how many entries?
$ cat access.log | grep 500 | wc -l
```

`|` takes everything the left program writes to stdout and hands it to the right program as
stdin. The programs never know about each other. That is the entire mechanism.

Small pipelines you should be able to write without thinking:

```bash
# the five largest files in this folder tree
find . -type f -printf "%s %p\n" | sort -nr | head -5

# how many files of each extension
ls | sed "s/.*\.//" | sort | uniq -c | sort -nr

# every unique IP in a log, most frequent first
cut -d" " -f1 access.log | sort | uniq -c | sort -nr | head -10

# lines containing "error", case-insensitive, with line numbers
grep -in "error" app.log

# total size of all CSV files
du -ch *.csv | tail -1
```

Note `sort | uniq -c | sort -nr`: the first `sort` groups identical lines so `uniq -c` can
count them, and the second sorts by count. Three commands, one idea. This idiom appears in
every log analysis you will ever do.

:::box amber "When a pipeline produces nothing"
Debug left to right. Run the first command alone and look at its output. Then add `| head`
to the second. A pipeline that outputs nothing usually means the first stage matched nothing —
a wrong path, a pattern with the wrong case, or input that was never there.

The other possibility: the program is waiting for stdin. `grep foo` with no file argument reads
from the keyboard and appears to hang. Press `Ctrl+D`.
:::

## `tee`: watch and save at the same time

```bash
$ python build.py 2>&1 | tee build.log
$ python build.py 2>&1 | tee -a build.log    # append
```

`tee` writes to a file *and* passes the stream on. Use it when a command takes ten minutes and
you want to see progress now and read the full output later. In CI logs this habit saves
hours.

## Exit codes: how the shell knows whether it worked

Every process ends with a number between 0 and 255. Zero means success; anything else means
failure. The shell records it in `$?`.

```bash
$ grep "error" app.log > /dev/null
$ echo $?
1
$ echo $?          # $? is overwritten by every command, including echo
0
```

This is the hinge on which scripting turns. `&&` and `||` read that number:

```bash
$ mkdir build && cd build && cmake ..     # stop at the first failure
$ command || echo "command failed"
$ git diff --quiet || echo "there are changes"
```

`&&` runs the right side only if the left succeeded; `||` runs it only if the left failed.
Keep `$?` out of your scripts except when you need it immediately; it changes with every
command you run.

:::box red "The silent failure that ships the bug"
```bash
python validate.py
echo "validation passed"
```

If `validate.py` crashes, the shell prints a traceback and then cheerfully prints "validation
passed", because `echo` succeeded. The fix is `&&`, or `set -e` in a script (chapter 6). This
pattern is behind an embarrassing fraction of real incidents: a pipeline stage fails, the next
stage reports success on empty input, and the dashboard is green.
:::

## Heredocs and multi-line input

Sometimes you need to feed a block of text to a command:

```bash
$ python - <<'EOF'
print("hello from a heredoc")
EOF
```

`<<'EOF'` means "read until a line that says EOF", with **no** variable expansion because the
delimiter is quoted. Without quotes, `$VAR` inside the block is expanded by the shell first.
Use quoted heredocs for code; the lack of expansion is nearly always what you want.

## A worked example: from question to one line

Question: *which endpoints returned the most 500s in yesterday's log?*

Start with the data. Each line has an IP, a time, a method, a path, a status:

```
10.2.3.4 - - [21/Nov/2026:10:00:01] "GET /api/orders HTTP/1.1" 500 1203
10.2.3.9 - - [21/Nov/2026:10:00:02] "POST /api/login HTTP/1.1" 401 87
```

Build it in stages, checking each:

```bash
$ grep " 500 " access.log | head -3
$ grep " 500 " access.log | awk "{print \$7}" | sort | uniq -c | sort -nr | head
```

`awk '{print $7}'` prints the seventh whitespace-separated field, the path. Then count,
sort, take the top. One line, a ranked answer, no spreadsheet.

The reason this works is that the log is line-oriented text, and every tool in the pipeline
treats it as lines. That is the Unix contract: **text, one record per line, fields separated
by something predictable.** You will design your own tools around it for the rest of the
programme.

:::practice "Five pipelines"
In a folder with some files, write and run each of these, then write down in one sentence what
it does:

1. Count the `.md` files: `ls *.md | wc -l`
2. Find files modified in the last day: `find . -type f -mtime -1`
3. The ten longest lines in a log: `awk "{print length, \$0}" app.log | sort -nr | head`
4. All unique words in a file, lowercased: `tr " " "\n" < notes.txt | tr -s "\n" | sort -u`
5. Save a pipeline's output and see it: `ls -l | tee listing.txt | tail -3`

Then break one on purpose: put `| head -1` in the middle of a pipeline and predict what
happens to the rest.
:::

:::resources
WATCH | MIT Missing Semester, Lecture 2 (pipes and redirection section) | https://www.youtube.com/results?search_query=missing+semester+lecture+2+shell+tools | The clearest 20 minutes on streams that exists

READ | The Linux Command Line, chapters 6–7 (redirection, pipes) | https://linuxcommand.org/tlcl.php | Exercises at the end are worth doing

PRACTISE | Explain Shell: `cmd > out 2>&1` | https://explainshell.com | See the evaluation order drawn out

WATCH | Unix pipelines in practice: log analysis | https://www.youtube.com/results?search_query=awk+log+analysis+command+line | 25 min; watch someone build a pipeline live
:::

Pipes connect programs. The next chapter is about the two programs you will use inside almost
every pipe.
