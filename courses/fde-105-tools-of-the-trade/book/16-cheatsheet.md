# Appendix A — The cheat sheet

> Everything in this book that you will forget, on six pages. Photocopy it, or keep it open in a second window for the first month.

None of this is meant to be memorised in one pass. Use it while working; the commands you use
weekly will stick, and the rest you will find here when you need them.

## Navigation and files

```bash
pwd                     # where am I
cd ~/fde/practice       # go somewhere
cd ..                   # up one
cd -                    # previous directory
ls -lah                 # all files, long form, human sizes
ls -lt                  # newest first
mkdir -p a/b/c          # make a chain of folders
cp -r src/ dst/         # copy a folder
mv old new              # move or rename
rm file                 # delete a file (no undo)
rm -r folder/           # delete a folder and contents
rmdir empty/            # delete only if empty
touch file              # create empty, or update timestamp
du -sh folder           # total size
df -h                   # free space on disks
```

## Reading files

```bash
cat file                # whole file
head -20 file           # first 20 lines
tail -20 file           # last 20 lines
tail -f app.log         # follow as it grows (Ctrl+C to stop)
less file               # scroll, /search, q to quit
wc -l file              # count lines
wc -l *.md              # per file and total
file name               # encoding and line endings
```

## Finding

```bash
find . -name "*.py"                     # by name
find . -type f -size +10M               # large files
find . -mtime -1                        # changed in last day
find . -name "*.log" -exec rm {} +      # delete matches, batched
find . -name "*.tmp" -print0 | xargs -0 rm
grep -rn "TODO" src/                    # recursive, with line numbers
grep -in "error" app.log                # case-insensitive, numbered
grep -c "500" access.log                # count
grep -v DEBUG app.log                   # exclude
grep -A 3 -B 3 "Traceback" app.log      # context
```

## Text processing

```bash
sed "s/old/new/g" file                  # replace, print to screen
sed -i.bak "s/old/new/g" file           # replace in place, keep backup
sed -n "10,20p" file                    # print a range
sed "/^#/d" config.conf                 # drop comments
awk '{print $1}' file                   # first field
awk -F, '{print $2}' data.csv           # second field, comma-separated
awk '{sum += $3} END {print sum}' f     # sum a column
awk 'NR > 1' data.csv                   # skip header
sort file | uniq -c | sort -nr          # count occurrences, ranked
cut -d, -f1,3 data.csv                  # columns 1 and 3
tr '[:upper:]' '[:lower:]' < f          # lowercase everything
```

## Streams

```bash
cmd > out 2>&1          # both streams to a file
cmd >> log              # append
cmd 2>/dev/null         # discard errors
cmd | tee out.log       # see and save
cmd < input             # read from file
cmd1 && cmd2            # run second only on success
cmd1 || cmd2            # run second only on failure
echo $?                 # exit code of the last command
```

## Processes

```bash
ps aux | grep python    # find a process
top                     # live view (q to quit)
kill 4821               # ask to stop
kill -9 4821            # force
python -m http.server 8000 &
jobs                    # list background jobs
fg                      # bring to foreground
Ctrl+C / Ctrl+Z / Ctrl+D   # interrupt / suspend / end input
which python            # what will run
echo $PATH              # where the shell looks
netstat -ano | grep 8000   # what holds a port (Windows)
```

## Permissions

```bash
chmod +x script.sh      # make executable
chmod 644 file          # rw-r--r--
chmod 600 key           # private to you
chmod 755 bin/tool      # executable by all
ls -l                   # read the mode
```

`rwx` = 4+2+1: owner, group, others.

## Shell scripts

```bash
#!/usr/bin/env bash
set -euo pipefail
IFS=$'\n\t'

[[ $# -eq 1 ]] || { echo "usage: $0 <dir>" >&2; exit 64; }
[[ -d "$1" ]] || { echo "not a directory: $1" >&2; exit 66; }

for f in *.csv; do echo "$f"; done
while IFS= read -r line; do echo "$line"; done < file

tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT

shellcheck script.sh
```

Tests: `-f` file, `-d` dir, `-s` non-empty, `-z` empty string, `-n` non-empty string,
`-eq -ne -lt -gt` numbers, `==` strings.

## Git

```bash
git init / git clone URL
git status --short
git diff                        # unstaged
git diff --staged               # what will be committed
git add file / git add -p
git commit -m "Imperative summary"
git log --oneline --graph --all
git switch -c feature/name
git switch main
git merge branch / git merge --squash branch / git rebase main
git restore file                # discard changes
git restore --staged file       # unstage
git stash push -m "msg" / git stash pop
git push -u origin branch
git fetch / git pull
git reflog                      # everything HEAD has done
git switch -c rescue HEAD@{2}   # recover
```

Conflict markers: `<<<<<<< HEAD` yours, `=======` divider, `>>>>>>> theirs`. Edit, `git add`,
`git commit`. Or `git merge --abort`.

## SSH

```bash
ssh-keygen -t ed25519 -C "you@laptop"
cat ~/.ssh/id_ed25519.pub        # paste this to GitHub
ssh -T git@github.com            # test
ssh -v host                      # debug which key is offered
chmod 600 ~/.ssh/id_ed25519
```

## The six-line script header

```bash
#!/usr/bin/env bash
set -euo pipefail
IFS=$'\n\t'
```

## Exit codes worth using

| Code | Meaning |
|---|---|
| 0 | success |
| 1 | generic failure |
| 64 | usage error |
| 65 | bad input data |
| 66 | input missing |
| 73 | cannot write output |
| 77 | permission denied |

## The five-minute triage

1. `pwd`
2. `ls -la`
3. `which <tool>`
4. `file <file>`
5. `python -c "import sys; print(sys.version)"`

## The six environment traps

| Symptom | Cause | Fix |
|---|---|---|
| `bad interpreter` | CRLF in script | `sed -i "s/\r$//"` |
| `UnicodeDecodeError` | cp1252 or BOM | `encoding="utf-8-sig"` |
| `No such file` for a visible file | space, unquoted | quote the variable |
| whole file changed in diff | CRLF vs LF | `core.autocrlf input`, `.gitattributes` |
| `command not found` | not on PATH | `which`, then fix PATH |
| `Permission denied` on a folder | file locked | close the program holding it |

:::resources
WATCH | The cheat sheet — lecture (search: linux command line git) | https://www.youtube.com/results?search_query=linux+command+line+git+cheat+sheet | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
