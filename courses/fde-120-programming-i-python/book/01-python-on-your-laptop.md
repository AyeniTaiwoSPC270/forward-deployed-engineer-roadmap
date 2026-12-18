# Python on the laptop you have

> You do not need a fast machine to learn to program. You need a text editor, a terminal, and the patience to read error messages.

Python is the language this programme uses to think. Not because it is the best language — that argument is unwinnable and pointless — but because it lets you express an idea in a few lines, run it immediately, and see what happened. That loop, write-run-read, is the whole of learning to program. Everything else is vocabulary.

This chapter gets the loop running on the machine you already own, including a 4 GB one, and shows you what to do when it does not.

## What to install, and what not to

You need exactly one thing: Python 3.10 or newer. Check what you have:

:::terminal
$ python --version
Python 3.12.4
:::

On Windows, the command may be `py` or `python`. On macOS and Linux it is `python3`. If the version is below 3.10, install a newer one from python.org. On Windows, tick **"Add python.exe to PATH"** during installation — the single most common first-day problem is a Python that installed correctly and cannot be found.

Do not install an IDE yet. Use the editor you have (VS Code is fine, so is Notepad++ or even Notepad) and run files from the terminal. The terminal is the thing you will use on a customer's server, and learning to run a file by typing its name is worth more than any autocomplete.

Do not install Anaconda, Poetry, pipenv, or a dozen libraries. Every one is a thing that can break before you have written a line. `pip` comes with Python; that is enough for now.

## The two ways to run Python

**The REPL** reads a line, evaluates it, prints the result, loops:

:::terminal
$ python
Python 3.12.4 (main, Jun  7 2024, 12:00:00) [GCC 13.2.0] on linux
Type "help", "copyright", "credits" or "license" for more information.
>>> 2 + 2
4
>>> name = "Ada"
>>> f"Hello, {name}"
'Hello, Ada'
>>> exit()
:::

The REPL is for questions with short answers: what does this function return, what does this type do, is this string what I think it is. Use it constantly. It is faster than a search engine and it cannot be out of date.

**A file** is for anything you want to keep:

```python
# hello.py
name = input("Your name: ")
print(f"Hello, {name}. You are running Python.")
```

:::terminal
$ python hello.py
Your name: Ada
Hello, Ada. You are running Python.
:::

That is a program: it reads input, computes, writes output. The rest of this book is variations on those three steps.

## The error message is the instruction

New programmers treat a traceback as an accusation. It is a map. Read it from the bottom up:

```
Traceback (most recent call last):
  File "hello.py", line 3, in <module>
    print(f"Hello, {nmae}.")
NameError: name 'nmae' is not defined
```

- The last line is **what** went wrong: `NameError`, a name that does not exist.
- The line above it is **where**: `hello.py`, line 3.
- The caret, when present, points at the exact token.

Nine out of ten beginner errors are one of five kinds, and each has a fixed response:

| Error | Means | Do |
|---|---|---|
| `SyntaxError` | the file is not valid Python | look at the caret; usually a missing `:` or bracket |
| `NameError` | you used a name that was never assigned | check spelling; check the variable is defined before use |
| `TypeError` | right idea, wrong type | print `type(x)` at the line above |
| `IndentationError` | mixed tabs and spaces, or a stray indent | use four spaces everywhere, never tabs |
| `FileNotFoundError` | the path is wrong | print the path; check the working directory |

A traceback is not a verdict on you. It is the interpreter telling you precisely which line it could not continue past. The skill you are building is: read the last line first, find the line number, change one thing.

## The run loop

Here is the loop that this whole course trains:

1. **Write** the smallest next step. Not the whole program — the next line that can be wrong.
2. **Run** it. If it works, you learned something. If it fails, you learned something.
3. **Read** the output or the traceback. Say out loud what it means.
4. **Change one thing.** Two changes at once and you cannot tell which one fixed it.
5. **Repeat.**

The temptation, especially with an AI assistant available, is to skip steps 2 to 4: paste a large block, run it, and when it fails, paste another. That produces working code you cannot explain and cannot fix. This programme's rule is blunt: **code you did not run line by line is code you do not own.** The assistant is allowed; the skipping is not.

:::box amber "The 30-second rule"
When something fails, spend thirty seconds forming a sentence: "It failed because ___." If you cannot fill the blank, you do not yet have a hypothesis, and changing code is guessing. Guessing sometimes works and never teaches.
:::

## Working directory, and why paths break

When you run `python hello.py`, Python looks for `hello.py` in the **current working directory** — the directory your terminal is in, not the directory the file is in. This distinction causes a specific, common failure:

```
FileNotFoundError: [Errno 2] No such file or directory: 'data.csv'
```

The file exists. It is next to the script. The script is looking in the terminal's directory, which is somewhere else. Fix it in the terminal (`cd` to the right place) or in the code (`Path(__file__).parent / "data.csv"`). Chapter 8 covers this properly; remember for now that "it exists" and "it can be found" are different claims.

## Keeping the machine usable

A 4 GB laptop runs Python comfortably. What makes it slow is everything else: a browser with forty tabs, an IDE indexing a node_modules folder, Docker Desktop. The discipline is simple:

- One editor, one terminal, no browser during exercises (use the PDF you printed).
- Do not install a database or a container runtime for this course. Files and `sqlite3` are enough.
- Close the REPL when you are done. It holds memory and it holds state, and stale state causes confusing results.

If the machine struggles, run Python with `-X tracemalloc=5` later to see memory, but for now: fewer programs open.

## Your first real program

Not "hello world" — something you will actually use. A script that tells you what the next exercise is, from a text file:

```python
from pathlib import Path

plan = Path("plan.txt")
if not plan.exists():
    print("No plan.txt yet. Write your next three tasks, one per line.")
else:
    lines = [line.strip() for line in plan.read_text().splitlines() if line.strip()]
    print(f"{len(lines)} tasks. Next: {lines[0]}")
```

Run it with no `plan.txt`, then create the file, then run it again. That second run is the moment the loop closes: you changed the world, and the program noticed. Everything in this book is that, with more vocabulary.

:::practice "Set up, then break it"
1. Install Python 3.10+ and confirm `python --version`.
2. Create `hello.py` that asks for a name and prints a greeting.
3. Deliberately introduce a `NameError`, run it, and write down the three parts of the traceback: what, where, which line.
4. Fix it. Then run the script from a different directory and explain the `FileNotFoundError` you get from the `plan.txt` example.
5. Post the traceback and your one-sentence explanation. That post is the first entry in your learning log.
:::

## What good looks like

A good beginner's machine has: one Python version, one editor, one terminal, a folder called `code/` with a subfolder per exercise, and a habit of running every file they write. A messy machine has three Python versions, no idea which one is running, and code in Downloads.

You will spend the next nine weeks in this loop. The loop is the skill; Python is the vocabulary. Set it up once, properly, and the rest of the course is about ideas rather than installation.

:::resources
WATCH | Python on the laptop you have — lecture (search: python programming) | https://www.youtube.com/results?search_query=python+programming+python+laptop+have | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
