# 2 · The shell as a language

> You will not remember the flags. You will remember that a pipe is a sentence and that everything on a Linux box is a file, a stream, or a process.

## Three ideas, then fluency

Bash looks like a pile of trivia. It is not. It is built from three ideas, and once you hold them the trivia becomes guessable.

**Idea one: everything is a stream.** A process reads bytes from file descriptor 0, writes results to 1, writes errors to 2. That is all. `ls`, `grep`, `curl` and your own Python script obey the same contract, which is why they compose.

**Idea two: a pipe connects streams.** `a | b` means "run `a`, feed its output to `b`". Two small programs beat one large program because you can test each half.

**Idea three: the shell expands text before anything runs.** Globs, variables, command substitution, quoting. Most confusing shell behaviour is an expansion happening earlier than you expected.

Everything else — `for`, `if`, redirection, `xargs` — is a variation on these three.

## Redirection you must know cold

```bash
cmd > out.txt        # stdout to file, truncating
cmd >> out.txt       # stdout appended
cmd 2> err.txt       # stderr only
cmd > out.txt 2>&1   # both, in that order — order matters
cmd &> out.txt       # both, bash shorthand
cmd < input.txt      # stdin from a file
cmd 2>/dev/null      # throw away errors (use with a reason)
```

`> out.txt 2>&1` and `2>&1 > out.txt` are different. The first sends both to the file. The second sends stderr to the *old* stdout (your terminal) and stdout to the file. This single ordering rule explains a great many "my log file is empty but the error showed on screen" moments.

`tee` splits a stream:

```bash
./deploy.sh 2>&1 | tee -a deploy-$(date +%F).log
```

You see the output and keep it. When a change goes wrong, the log is the evidence.

## Quoting: the three kinds

| Form | What happens inside |
|---|---|
| `'single'` | nothing is expanded; literal bytes |
| `"double"` | `$var`, `$(cmd)`, and backslash escapes expand; globs do not |
| `bare` | word splitting and globbing both apply |

The rule that prevents most bugs: **quote every variable you did not create yourself.** A filename with a space, a password with a `*`, an empty variable that vanishes into two adjacent spaces — all of these are quoting bugs, and all of them surface in production, not in the tutorial.

```bash
rm -rf "$DIR"/        # catastrophic if DIR is empty and unquoted
```

`set -u` makes an unset variable an error instead of an empty string. Put it at the top of every script you write for someone else's machine.

## A safe script header

```bash
#!/usr/bin/env bash
set -euo pipefail
IFS=$'\n\t'
```

- `-e` stop on the first failing command.
- `-u` stop on an unset variable.
- `-o pipefail` a pipeline fails if any stage fails, not just the last.
- `IFS` stops word splitting on spaces.

`set -e` has exceptions (a command in a condition, a command in `&&`), so it is a seatbelt, not a guarantee. It still catches the majority of half-finished scripts.

## Text surgery: the five verbs

Most server work is reading and reshaping text.

```bash
grep -rn "Timeout" /var/log/app/          # find with line numbers
awk '{print $1, $7}' access.log           # pick columns
sed -n '100,140p' app.log                 # a range of lines
sort | uniq -c | sort -rn                 # count and rank
cut -d, -f3 report.csv                    # a field by delimiter
```

Combine them: the ten most frequent client errors in a log.

```bash
grep -o ' 5[0-9][0-9] ' access.log | sort | uniq -c | sort -rn | head
```

Then reach for `jq` when the file is JSON, because `awk` on JSON is a slow way to make a mistake:

```bash
jq -r 'select(.level=="error") | .msg' app.jsonl | sort | uniq -c | sort -rn | head
```

## Loops, over files, safely

```bash
find /var/log/app -name '*.log' -mtime +7 -print0 \
  | xargs -0 gzip
```

`-print0` and `-0` handle spaces and newlines in names. Without them, one badly named file breaks the run halfway.

For a loop over a list you control:

```bash
for host in web1 web2 web3; do
  printf '%s: ' "$host"
  curl -s -o /dev/null -w '%{http_code}\n' "http://$host/healthz"
done
```

That eight-line loop is a monitoring tool, a test, and a demonstration in one.

Note the difference between `-f` and `-r` in `grep`: `-r` follows nothing but reads directories. `find ... -exec` avoids the `xargs` quoting problem entirely and is sometimes clearer:

```bash
find . -name '*.py' -exec grep -l 'TODO' {} +
```

## History, aliases, and the keyboard

- `Ctrl-R` searches history. Use it before you retype anything long.
- `!!` is the previous command; `sudo !!` re-runs it as root. Read it before you press enter.
- `cd -` returns to the previous directory.
- `Ctrl-A` / `Ctrl-E` start and end of line; `Ctrl-U` clears to the start.
- `alias ll='ls -alF'` — but do not put aliases in scripts; scripts need real commands.

In a customer environment, connect with `tmux` or `screen`. A dropped VPN should not kill a 40-minute migration. This has saved more engagements than any clever one-liner.

## Reading a script you did not write

Three passes, in this order.

1. **What does it touch?** `grep -nE 'rm|mv|cp|>|sudo|curl|dd|chmod|chown' script.sh`. Destructive operations first.
2. **What can go wrong silently?** Look for `set -e` (absent?), bare `cd` (did it check?), unquoted variables, `|| true`.
3. **What does it assume?** A path, a user, a version, a network. Those assumptions are the runbook gaps.

Never run a script from a vendor or a colleague straight against production. Read it, then run it on a copy, then run it with `bash -x` (trace) once against something harmless.

:::resources
WATCH | Bash Scripting Full Course | https://www.youtube.com/results?search_query=bash+scripting+full+course | 3 h; variables, loops, conditionals, functions
WATCH | Linux Command Line for Beginners | https://www.youtube.com/results?search_query=linux+command+line+for+beginners | 60 min; the core utilities, demonstrated
READ | Bash Pitfalls | https://mywiki.wooledge.org/BashPitfalls | the list of mistakes you will make once
:::

:::practice "One loop, three questions"
1. Write a loop that checks `/healthz` on five hosts and prints code plus response time.
2. Add `set -euo pipefail` and a quoted variable for the host list read from a file. Break it on purpose with a hostname containing a space.
3. Take any script in the repo. Do the three-pass read and list its assumptions.
:::

:::checklist
- I can explain `> f 2>&1` versus `2>&1 > f` without notes.
- I quote variables I did not create.
- My scripts start with `set -euo pipefail`.
- I read a script before I run it on a real machine.
:::
