# Why the terminal, and why yours will be Git Bash

> Every tool in this programme is reachable from a terminal. Most of them are only reachable from a terminal. Learning it now costs three weeks and saves three years.

There is a moment in the first month of this work when the terminal stops feeling like a
punishment and starts feeling like the shortest path between a question and an answer. The
question is "what is in this file?" and the answer is `head -20 data.csv`, half a second, no
clicking. Until that moment arrives, the terminal is a wall of text that rejects you. After
it, the graphical interface feels like the slow way.

This chapter is about getting to that moment as fast as possible, and about the specific
terminal you will use: Bash, running inside Git Bash on Windows.

## What a terminal actually is

Three things get confused, and the confusion costs beginners weeks:

| Thing | What it is | What you type |
|---|---|---|
| Terminal | The window. It draws text and sends keystrokes. | nothing |
| Shell | The program inside the window that reads commands and runs them. On your machine: Bash. | `ls`, `cd`, `python` |
| Command | A program the shell starts. `ls` is a program. `python` is a program. | arguments after its name |

The window is not the interesting part. The **shell** is: it is a small programming language
whose job is to start other programs and connect their inputs and outputs. Everything you
learn in this course — pipes, redirection, scripts, exit codes — is a feature of the shell,
not of the window.

:::box blue "The prompt is not a question"
When you open a terminal you see something like:

```
feyisayo@LAPTOP:~$
```

That is the shell saying "I am ready". The `~` is your current directory; the `$` means you
are a normal user, not an administrator. A `#` instead of `$` means root, which is a warning
sign, not an achievement. Nothing has gone wrong. Nothing is waiting for an answer. Type a
command and press Enter.
:::

## Why Windows users get Git Bash

Windows ships two shells, `cmd.exe` and PowerShell, and neither speaks the language the rest
of the industry writes down. Every tutorial, every error message on Stack Overflow, every
Docker command, every CI pipeline, and every server you will ever log into uses **POSIX
shell** conventions: forward slashes, `~`, `$HOME`, single quotes around strings, `grep`,
`ssh`. If you learn PowerShell you will spend the next three years translating.

Git for Windows installs Git *and* a minimal Bash with the core Unix tools: `ls`, `grep`,
`sed`, `awk`, `sort`, `ssh`, `curl`. That is the environment this book assumes.

1. Download Git for Windows from `git-scm.com/download/win` and run the installer.
2. At the "Adjusting your PATH" page keep the default, **Git from the command line and also
   from 3rd-party software**.
3. At "Configuring the line ending conversions" choose **Checkout as-is, commit Unix-style
   line endings** (`core.autocrlf=input`). More on why in chapter 13.
4. Finish. Then open the Start menu and launch **Git Bash**, not Command Prompt.

You should see a window with a `$` prompt. Test it:

```bash
$ echo hello
hello
$ bash --version
GNU bash, version 5.2.37(1)-release (x86_64-pc-windows-msys)
$ python --version
Python 3.12.4
```

If `python` is not found, install it from `python.org` and tick **Add python.exe to PATH** on
the first screen. Do not use the Microsoft Store version; its file paths cause pain later.

:::box amber "Windows paths inside Bash"
Git Bash maps your Windows drive to `/c/`. Your Documents folder is
`/c/Users/YourName/Documents`. When a Windows program prints `C:\Users\YourName`, Bash
understands `/c/Users/YourName` and usually understands the backslash form too, but only if
you **quote** it, because `\` is an escape character to the shell:

```bash
$ cd "C:\Users\YourName\Documents"   # works, quoted
$ cd C:\Users\YourName               # the shell eats the backslashes
```

Prefer forward slashes always. They work in Bash, in Python, in Git, in Docker and in URLs.
Backslashes only work on Windows, and only sometimes.
:::

## The five habits this course installs

By the end of three weeks you should do these without thinking. They are not tricks; they are
the difference between a session that produces something and one that produces frustration.

1. **Know where you are.** `pwd` before you act. Half of "command not found" is "wrong
   folder". The prompt shows it, but beginners stop reading the prompt under stress.
2. **Tab completes, arrow-up repeats.** Type `cd Doc<Tab>` and the shell finishes the word.
   Press Up to get the last command back, `Ctrl+R` to search history. Never retype a long
   command; retyping is how typos become debugging sessions.
3. **Quote anything with a space.** `cd my project` is two arguments. `cd "my project"` is
   one. File names with spaces are legal and will find you.
4. **Read the error, don't re-run the command.** Errors in the shell are one line and usually
   literal: `bash: sl: command not found` is a typo, `No such file or directory` is a wrong
   path, `Permission denied` is a permission or an open file. Re-running produces the same
   line.
5. **One command, one purpose, small steps.** Do not compose a five-stage pipeline before you
   know each stage works. Run `grep` alone, look at the output, then add `| sort`.

## What you will be able to do in three weeks

Not "use the terminal". Specific things, each of which appears in the labs:

- Find every file over 10 MB under a folder, and print the ten largest, sorted.
- Take a 400 MB log file, extract the failing requests, count them by endpoint, and print a
  ranked table — without opening the file in an editor.
- Explain what a commit contains, and recover a file you deleted and committed over.
- Fix a merge conflict by reading it rather than by deleting the markers and hoping.
- Write a script that stops on the first error instead of continuing and corrupting data.
- Authenticate to GitHub with an SSH key instead of a password, once, forever.

That list is the course. The book explains each item; the labs make you do it until it is
boring. Boring is the goal: a professional's terminal use is mostly unremarkable, and that is
exactly why it is fast.

## The one thing to practise today

Open Git Bash in your home folder and run these five commands in order. Read each output
before running the next. If one fails, read the error and fix it rather than continuing.

```bash
pwd                      # where am I?
ls -la                   # what is here, including hidden files?
mkdir -p ~/fde/practice  # make a folder, and its parents, if missing
cd ~/fde/practice        # go there
pwd                      # confirm you moved
```

Then create a file without an editor, which is a trick worth knowing:

```bash
echo "first line" > notes.txt
echo "second line" >> notes.txt
cat notes.txt
```

`>` writes, creating or **overwriting**. `>>` appends. Confusing the two has destroyed more
work than any virus. You will meet them again in chapter 4, where they stop being trivia and
become the mechanism that makes pipelines useful.

:::practice "Fifteen minutes of navigation"
Without using a mouse, in a single Git Bash window:

1. Go to your home folder using `cd` with no arguments. Confirm with `pwd`.
2. Enter the `fde` folder, then `practice`, then back out twice with `cd ..`.
3. Create a folder `~/fde/practice/a/b/c` in one command.
4. Go straight there from the home folder in one command.
5. Print the contents of `notes.txt` without changing directory.
6. Use `Ctrl+R`, type `notes`, and re-run the earlier command from history.
:::

:::resources
WATCH | MIT Missing Semester, Lecture 1: The Shell | https://www.youtube.com/results?search_query=missing+semester+lecture+1+the+shell | 45 min; the canonical lecture, assumes nothing

READ | The Bash Reference Manual, "Invoking Bash" | https://www.gnu.org/software/bash/manual/bash.html | Reference, not a tutorial; use it to check syntax

PRACTISE | Explain Shell | https://explainshell.com | Paste any command and get every flag explained; use it when this book moves too fast

WATCH | Git for Windows: what Git Bash is | https://www.youtube.com/results?search_query=git+bash+windows+tutorial+for+beginners | 15 min; skip to the part about line endings if you already installed
:::

The terminal rewards a particular kind of curiosity: the willingness to run a command and
look at what came back, rather than to read about the command and hope. You have three weeks
of that ahead. Start with `pwd`.
