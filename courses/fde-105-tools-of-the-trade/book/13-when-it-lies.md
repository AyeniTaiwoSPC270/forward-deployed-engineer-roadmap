# When the terminal lies to you

> Most "impossible" bugs on this course are one of six environmental facts. Learn to recognise them and debugging time drops by half.

The code is correct. The command is correct. The file is there. And it still does not work.

This chapter is the catalogue of causes behind that experience, ordered by how often they
happen to beginners on Windows. None of them are exotic. All of them cost people days because
the error message points somewhere else.

## 1. Line endings: CRLF and LF

Windows ends lines with two characters, carriage return and line feed (`\r\n`, written CRLF).
Unix ends them with one (`\n`, LF). Git, Python, Bash and every server expect LF.

Symptoms:

- A shell script runs but every line reports `command not found: ...$'\r'`.
- `git diff` shows an entire file changed when you edited one line.
- A Python script raises `SyntaxError` on a line that looks perfectly fine.
- A CSV has an invisible character at the end of every field, so `"900\r"` is not `900`.

The classic error:

```
bash: ./deploy.sh: /usr/bin/env: bad interpreter: No such file or directory
```

The file starts with `#!/usr/bin/env bash\r` — the `\r` is part of the interpreter path, so the
shell looks for a program called `bash\r`. Nothing is broken except an invisible byte.

Fixes:

```bash
$ git config --global core.autocrlf input    # commit LF, keep working tree as-is
$ file deploy.sh                              # "with CRLF line terminators" = the bug
$ sed -i "s/\r$//" deploy.sh                  # strip CR from every line
$ dos2unix file.txt                           # if installed
```

In VS Code, the bottom-right status bar shows `CRLF` or `LF`; click it and choose LF. Set
`"files.eol": "\n"` so new files are correct by default.

:::box red "Why this matters on a team"
A developer on Windows commits CRLF. Every Linux machine running CI checks out CRLF. The build
fails on a file nobody changed. The fix is one line in `.gitattributes`:

```
* text=auto eol=lf
```

Add it to the first commit of every repository you create.
:::

## 2. Encoding: UTF-8, BOM, and cp1252

Text is bytes plus an encoding. When the two disagree, you get `UnicodeDecodeError`, or
mojibake like `Ã©` where `é` should be.

Windows is the usual source: Notepad used to write UTF-8 with a **BOM** (a three-byte marker at
the start), and some Windows tools write `cp1252` (Western European) by default.

```bash
$ file data.csv                          # says UTF-8 or ISO-8859 or UTF-8 with BOM
$ python -c "print(open('data.csv','rb').read(3))"   # b'\xef\xbb\xbf' means BOM
```

Python 3 assumes UTF-8 for source files but **not** for `open()` on Windows, where it defaults
to the system code page. The fix is to be explicit:

```python
with open(path, encoding="utf-8-sig") as fh:   # utf-8-sig eats the BOM if present
```

`utf-8-sig` is the right choice for files that might come from a Windows user: it reads both
plain UTF-8 and UTF-8-with-BOM.

:::box amber "The console that crashes on `→`"
Running Python in Git Bash or `cmd.exe` and printing a non-ASCII character raises
`UnicodeEncodeError: 'charmap' codec can't encode character`. The program is fine; the console
encoding is cp1252.

Three fixes, in order of preference:
1. Write ASCII output in scripts (`->` instead of `→`).
2. Set `PYTHONIOENCODING=utf-8` in the environment.
3. `sys.stdout.reconfigure(encoding="utf-8")` at the top of the program.

You will hit this exact error generating reports. It is not a Python bug.
:::

## 3. Quoting: spaces, globs, and `$`

The shell splits unquoted text on whitespace and expands `$VAR`, `*` and `~`. That is a feature
until it silently changes your argument.

| Symptom | Cause | Fix |
|---|---|---|
| `No such file or directory` for a file you can see | space in the name, unquoted | `"$file"` |
| A loop runs once with a literal `*.csv` | glob matched nothing | `shopt -s nullglob`, or check first |
| `awk` prints whole lines | `$1` expanded by the shell | single quotes |
| A password with `$` is truncated | `$` starts a variable | single quotes |
| `find` behaves oddly with `!` | history expansion | single quotes, or `set +H` |

The rule: **quote every variable you did not create yourself** (`"${VAR}"`), and single-quote
any program argument that contains `$`, `*`, `!` or backticks.

```bash
$ echo "$HOME"        # expands
$ echo '$HOME'        # literal
$ echo "\$HOME"       # literal
```

## 4. PATH and "command not found"

`command not found` means the shell looked in every folder on `PATH` and did not find it.

```bash
$ which python
$ echo $PATH
$ ls /usr/bin/python*
```

Causes, in order of frequency:

1. The tool is not installed.
2. It is installed but its folder is not on `PATH` (common with Python on Windows, `~/.local/bin`).
3. You are in a different shell: installed for PowerShell but running Git Bash, or a Windows
   installer that only added to the system `PATH` and Git Bash started before it.
4. It is a script without the executable bit: `chmod +x`, then `./script`.

The diagnostic:

```bash
$ command -v jq || echo "jq not found"
$ ls "$(dirname "$(which python)")" | head
```

After changing `PATH`, open a new terminal. Changes to `.bashrc` do not affect the shell you
are already in until you `source` it.

## 5. Permissions and file locks on Windows

Two Windows-specific walls you will meet:

**A file is locked.** `Permission denied` when deleting a folder usually means VS Code, Python,
or an antivirus has a handle open. Close the editor, stop the Python process, try again. If it
still persists, something is running in the background — `ps aux | grep python` in Git Bash.

**A script is not executable.** On Windows, Git Bash simulates the executable bit from the file
mode Git records. `chmod +x` then `git add` commits the mode change, which is what makes it run
on Linux later. A script that runs locally but fails in CI is very often this.

## 6. The environment is not what you think

Half of "it worked five minutes ago" is a changed variable. Print the state instead of
guessing:

```bash
$ pwd
$ echo "$PATH" | tr ":" "\n" | head -5
$ python -c "import sys; print(sys.executable)"
$ git status
$ env | grep -i proxy
```

That last one catches corporate proxies, which break `pip`, `curl` and `git` in ways that look
like network outages.

:::box blue "The five-minute triage"
When something that should work does not, run these in order. Each answers a different
question, and together they eliminate most causes:

1. `pwd` — am I where I think?
2. `ls -la` — is the file actually here, with that exact name?
3. `which <tool>` — am I running the version I think?
4. `file <file>` — is it the encoding and line endings I think?
5. `python -c "import sys; print(sys.version)"` — which Python is this?

Print the state. Do not reason from memory about a machine that may have changed.
:::

## 7. Errors that are not errors

Some output looks like failure and is not:

```bash
$ grep "error" app.log
$ echo $?
1
```

`grep` returns 1 when it finds no matches. That is correct behaviour, and in a script under
`set -e` it will stop execution. Handle it:

```bash
matches=$(grep -c "error" app.log || true)
```

`git push` printing "Everything up-to-date" is success. `pip` printing warnings about a cached
wheel is success. `ssh -T git@github.com` printing "You've successfully authenticated, but
GitHub does not provide shell access" is success — the "does not provide shell access" is
GitHub telling you it is not a login shell.

Reading exit codes instead of judging by message text is the professional habit. `command;
echo $?` after anything whose success you are unsure about.

## A debugging log worth keeping

Every time you lose more than thirty minutes, write three lines in `~/fde/debug-log.md`:

```
Date — symptom — cause
2026-11-24 — bash: bad interpreter — CRLF in shebang, fixed with sed -i 's/\r$//'
```

After three months, that file is a personal index of every trap your machine sets. It is worth
more than any tutorial, because it is about *your* environment.

:::practice "Reproduce three failures and fix them"
1. Create a script with a shebang, convert it to CRLF (`sed -i 's/$/\r/' script.sh`), run it,
   read the error, then fix it.
2. Create a CSV with a UTF-8 BOM and read it in Python without `utf-8-sig`; observe the broken
   first column name.
3. Make a file named `my notes.txt`, write a loop over `$(ls)`, and watch it split. Fix with a
   glob and quotes.
4. For each, add the symptom and cause to `~/fde/debug-log.md`.
:::

:::resources
READ | Git: Dealing with line endings | https://docs.github.com/en/get-started/getting-started-with-git/configuring-git-to-handle-line-endings | The authoritative explanation of `autocrlf`

READ | The Absolute Minimum Every Developer Must Know About Unicode | https://www.joelonsoftware.com/2003/10/08/the-absolute-minimum-every-software-developer-absolutely-positively-must-know-about-unicode-and-character-sets-no-excuses/ | Old, still the best explanation of encoding

READ | BashPitfalls | https://mywiki.wooledge.org/BashPitfalls | A list of every quoting mistake, with the failure each one causes

WATCH | Debugging shell scripts: set -x and bash -x | https://www.youtube.com/results?search_query=bash+debugging+set+-x | 10 min; `bash -x script.sh` prints every command before running it
:::

You now know the tools, the traps, and the recovery paths. The appendix is the cheat sheet: the
commands from this book, in the order you will reach for them.
