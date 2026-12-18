# Writing a shell script that doesn't lie

> A script is a promise that the same steps will work next time. Most scripts break that promise quietly. Six lines at the top prevent most of it.

At some point the pipeline gets long enough that you stop retyping it and save it as a file.
That file is a shell script, and the moment it exists, other people — including future you at
midnight — will run it without reading it. The script's job is to either do the work or fail
loudly. It must never do half the work and report success.

This chapter is about the difference.

## The six-line header

```bash
#!/usr/bin/env bash
set -euo pipefail
IFS=$'\n\t'
```

Line by line:

- **`#!/usr/bin/env bash`** — the shebang. It tells the system which interpreter runs the file
  when it is executed directly (`./deploy.sh`). `env bash` finds whatever `bash` is on `PATH`
  instead of hard-coding `/bin/bash`, which is the difference between working on a Mac and
  working on this laptop.
- **`set -e`** — exit immediately if any command fails. Without it, a script continues after a
  failed `cd` and deletes files in the wrong directory.
- **`set -u`** — treat an unset variable as an error. Without it, `$PROJECT_DIR` typo'd as
  `$PROJCT_DIR` expands to an empty string, and `rm -rf "$PROJCT_DIR/"` becomes `rm -rf /`.
- **`set -o pipefail`** — a pipeline fails if *any* stage fails, not just the last. Without it,
  `grep missing file | sort` returns success because `sort` succeeded on empty input.
- **`IFS=$'\n\t'`** — word splitting on newline and tab only, not spaces. Protects filenames
  with spaces from being split into two arguments.

That is most of the safety available in the shell, in four lines. Every script in the
programme starts with them, and so should yours.

:::box red "What `set -e` does not catch"
`set -e` does not fire for a failing command on the left of `||`, inside an `if` condition, or
in a `while` condition — that is deliberate, since those constructs exist to test failure. It
also does not fire for a failure inside a command substitution in some older shells, or for a
process started with `&`. And it cannot catch a command that succeeds while doing the wrong
thing, which is why the next section exists.
:::

## Arguments, and refusing bad ones

```bash
#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -ne 2 ]; then
  echo "usage: $0 <input-dir> <output-dir>" >&2
  exit 64
fi

input=$1
output=$2

if [ ! -d "$input" ]; then
  echo "error: not a directory: $input" >&2
  exit 66
fi
```

Four things are happening:

1. `$#` is the number of arguments. Check it before using them.
2. `$0` is the script's own name, so the usage message is correct even after a rename.
3. The error goes to **stderr** (`>&2`), not stdout. This matters: a script whose output is
   piped into another program must not pollute that stream with error text.
4. Exit codes are specific: 64 for usage, 66 for a missing input. Any non-zero would "work",
   but distinct codes let a caller distinguish "you called it wrong" from "the data was
   wrong".

The conventional set, from `sysexits.h`:

| Code | Meaning |
|---|---|
| 0 | success |
| 1 | generic failure |
| 2 | misuse of shell builtin |
| 64 | usage error |
| 65 | bad input data |
| 66 | input file missing |
| 73 | cannot create output |
| 77 | permission denied |

You do not need all of them. You need to stop returning 0 for everything.

## `[ ]` versus `[[ ]]`, and the tests you need

Bash has two test syntaxes. Use `[[ ]]`.

```bash
[[ -f file ]]        # file exists and is a regular file
[[ -d dir ]]         # directory exists
[[ -s file ]]        # file exists and is not empty
[[ -z "$var" ]]      # string is empty
[[ -n "$var" ]]      # string is non-empty
[[ "$a" == "$b" ]]   # string equality (pattern matching with ==)
[[ "$a" != "$b" ]]
[[ "$n" -gt 5 ]]     # numeric comparison: -eq -ne -lt -le -gt -ge
[[ -r file ]]        # readable
[[ -x file ]]        # executable
```

`[[ ]]` handles unset variables and spaces safely; `[ ]` requires quotes everywhere and will
bite you. The only reason to use `[` is portability to `sh`, which is a problem you do not
have.

```bash
if [[ -z "${API_KEY:-}" ]]; then
  echo "error: API_KEY is not set" >&2
  exit 78
fi
```

`${API_KEY:-}` means "the value, or empty if unset" — the safe way to test under `set -u`.

## Loops, and the three ways to get them wrong

```bash
for file in *.csv; do
  echo "processing $file"
  wc -l "$file"
done
```

Three failure modes, all common:

**1. The empty glob.** If no file matches, `*.csv` stays literal and the loop runs once with
`file` equal to the string `*.csv`. Guard it:

```bash
shopt -s nullglob
for file in *.csv; do ...; done
```

**2. Spaces in names.** `for f in $(ls)` splits on spaces. Never parse `ls`. Let the glob
expand, and quote `"$f"` everywhere.

**3. Reading a file line by line with `for`.** `for line in $(cat file)` splits on whitespace
and mangles lines. The correct form:

```bash
while IFS= read -r line; do
  echo "$line"
done < file.txt
```

`IFS=` prevents trimming leading whitespace, `-r` prevents backslash interpretation. This
exact incantation is worth memorising; it is the only correct way to read lines.

## Functions, `local`, and returning values

```bash
count_errors() {
  local log=$1
  grep -c "ERROR" "$log" || true
}

errors=$(count_errors app.log)
echo "found $errors errors"
```

- `local` keeps the variable out of the global scope. Without it, every function shares one
  namespace and debugging becomes archaeology.
- `|| true` because `grep -c` returns exit 1 when it finds nothing, and `set -e` would kill the
  script for a perfectly normal outcome.
- Command substitution `$(...)` captures stdout. It strips trailing newlines, which is usually
  what you want and occasionally is not.

## `trap`: clean up when interrupted

```bash
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

cp data.csv "$tmp/"
python process.py "$tmp/data.csv"
```

`trap ... EXIT` runs on success, failure, or `Ctrl+C`. Without it, a failed run leaves temp
folders behind until the disk fills, which on a shared machine is someone else's problem too.

## Idempotency: run it twice, get the same result

The single most valuable property of a setup script is that running it twice is harmless.

```bash
mkdir -p "$HOME/fde/practice"                 # not mkdir
[[ -f .env ]] || cp .env.example .env        # only create if missing
grep -q "export PROJECT" ~/.bashrc || echo "export PROJECT=~/fde" >> ~/.bashrc
```

Every line asks "has this already happened?" before acting. Compare with the version that
appends to `.bashrc` unconditionally: run it five times, get five copies of the same line, and
a shell that slows down and eventually breaks.

:::box amber "The script that works only on your machine"
Symptoms: it runs for you, fails for a colleague, and the error is `command not found` or a
path like `/c/Users/feyisayo/...`. Causes, in order of frequency:

1. Hard-coded home paths. Use `$HOME`, `$PWD`, or arguments.
2. Relying on tools that are not installed. Check with `command -v jq >/dev/null || { echo
   "jq required" >&2; exit 69; }`.
3. Relying on the caller's current directory. Resolve it: `cd "$(dirname "$0")"`.
4. Relying on shell configuration (aliases, `PATH` additions) that only exists in your
   `.bashrc`. Scripts run with a minimal environment.

That third one is worth a line of its own, because it is the fix for half of all "works here,
not there":

```bash
cd "$(dirname "$0")" || exit 1
```
:::

## shellcheck: let a machine find the bugs

`shellcheck` is a linter for shell scripts. It catches unquoted variables, `for` loops over
`ls`, useless `cat`, and dozens of other patterns that produce wrong behaviour rather than
errors.

```bash
$ shellcheck deploy.sh
```

Install it with `winget install koalaman.shellcheck` on Windows, `apt install shellcheck` on
Debian/Ubuntu, `brew install shellcheck` on macOS. It is also a website:
`shellcheck.net`. Paste a script, read the warnings, fix them. This is the cheapest code
review you will ever get, and it is available from day one.

## A complete small script

```bash
#!/usr/bin/env bash
# report.sh — summarise a directory: file count, total size, five largest files
set -euo pipefail
IFS=$'\n\t'

usage() { echo "usage: $0 <directory>" >&2; exit 64; }

[[ $# -eq 1 ]] || usage
dir=$1
[[ -d "$dir" ]] || { echo "error: not a directory: $dir" >&2; exit 66; }

count=$(find "$dir" -type f | wc -l)
size=$(du -sh "$dir" | cut -f1)

echo "files: $count"
echo "size:  $size"
echo "largest:"
find "$dir" -type f -printf "%s\t%p\n" | sort -nr | head -5 | awk -F'\t' '{printf "  %8.1f KB  %s\n", $1/1024, $2}'
```

Run it on a folder you know. Then run it on a folder that does not exist and check that it
prints one line and exits non-zero. Then run it with no arguments. Those three runs are the
acceptance criteria for every script in this programme.

:::practice "Harden a script you already wrote"
Take any command you have run more than three times this week and turn it into a script:

1. Header with `set -euo pipefail` and the shebang.
2. One argument, validated, with a usage message on stderr.
3. At least one `trap` if it creates temporary files.
4. Run it twice in a row and confirm the second run is harmless.
5. Run `shellcheck` and fix every warning you understand; for the ones you do not, look up the
   code on the shellcheck wiki.
:::

:::resources
WATCH | MIT Missing Semester, Lecture 2 (scripting section) | https://www.youtube.com/results?search_query=missing+semester+lecture+2+shell+tools | `set -euo pipefail` explained in context

READ | Bash FAQ 105: why `for f in $(ls)` is wrong | https://mywiki.wooledge.org/BashFAQ/105 | The canonical answer; read the related FAQs 001 and 020 too

READ | Google Shell Style Guide | https://google.github.io/styleguide/shellguide.html | What "professional shell" looks like as a set of rules

PRACTISE | ShellCheck | https://www.shellcheck.net | Paste every script you write here for the next three weeks
:::

The script is written and defensible. Now the thing every professional does before trusting
it: put it in version control.
