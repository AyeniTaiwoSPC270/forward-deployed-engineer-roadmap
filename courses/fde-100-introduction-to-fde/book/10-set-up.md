# Set up your machine properly, once

> Most beginners lose their first month to a broken setup and conclude they are bad at this. The setup is not the skill, but a bad one will convince you that you have none.

You need four things and nothing else: Python, an editor, a browser with developer tools, and a
folder structure that tells you where things are. Everything else — Docker, databases, cloud
accounts — arrives when a course needs it.

## Python

Install **Python 3.12 or newer** from python.org. On Windows, tick "Add python.exe to PATH" on
the first screen; if you miss it, reinstall rather than fighting the PATH for a day.

Verify from a terminal:

```bash
python --version
python -c "print('hello from', __import__('sys').version.split()[0])"
```

If `python` opens the Microsoft Store, you have the Windows alias problem. Turn off the
`python.exe` and `python3.exe` app execution aliases in Settings, then reopen the terminal.

Do **not** install Anaconda for this programme. It is a large distribution with its own package
manager, and mixing it with `pip` is how people spend a weekend on import errors. Plain Python
plus `pip` is enough until FDE-500, and even there a virtual environment is the answer.

### Virtual environments, in one paragraph

Every project gets its own folder full of packages, so that project A's version of a library
cannot break project B:

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS / Linux:
source .venv/bin/activate

pip install pytest
```

Your prompt shows `(.venv)` when it is active. If it does not, the install went to the global
Python and the project will break on another machine. This one habit prevents a whole genre of
confusion.

## The editor

Use **VS Code** unless you already have a strong reason not to. It is free, it works on 4 GB of
RAM, and every tutorial assumes it. Install three extensions and stop: Python, Ruff, and GitLens.

Learn exactly five shortcuts this week. Not twenty; five, until they are automatic:

| Action | Windows/Linux | macOS |
|---|---|---|
| Command palette | `Ctrl+Shift+P` | `Cmd+Shift+P` |
| Find in file | `Ctrl+F` | `Cmd+F` |
| Find in project | `Ctrl+Shift+F` | `Cmd+Shift+F` |
| Go to line | `Ctrl+G` | `Ctrl+G` |
| Toggle terminal | `` Ctrl+` `` | `` Ctrl+` `` |

The command palette is the answer to "where is that setting": type what you want in plain
English and it appears. People who do not know this menu spend years hunting through menus.

## The folder structure

Create one folder for the whole programme, and inside it a folder per course. Not one folder
called `code` with forty files in it.

```
~/fde/
  fde-100/
    notes/
      week-01.md
      week-02.md
    labs/
      lab-01/
      lab-02/
      lab-03/
    orders-report/          <- your public project, a git repository
  fde-105/
  progress/                 <- the CSVs from the programme template
```

Three rules that keep this usable:

1. **One repository per public project**, not one giant repository. Recruiters look at the
   repository that matches the project they care about.
2. **Notes live with the course**, in Markdown, not in a notebook app you will stop opening.
3. **Nothing important lives only in the cloud.** Push to GitHub at least weekly.

## The browser

Chrome or Firefox, with developer tools. Learn four things in the DevTools this week: the
Network tab (requests, status, timing), the Console (JavaScript errors), the Elements tab
(what the page is actually made of), and the device toolbar (what it looks like on a small
screen). You will use all four in FDE-200 and every day after.

## Git and GitHub, minimum viable

You do not need to understand Git this week; FDE-105 spends three weeks on it. You need enough
to publish Lab 3:

```bash
git init
git add .
git commit -m "orders report: read, validate, summarise"
git branch -M main
git remote add origin https://github.com/<you>/orders-report.git
git push -u origin main
```

Create the empty repository on GitHub **before** the `git remote add` line, or the push
fails. If you are asked for a password, use a personal access token, not your account
password; GitHub removed password authentication for Git operations in 2021.

:::box amber "The three setup failures that cost people weeks"
1. **Two Pythons.** One from the Store, one from python.org. `pip install` goes to one, `python`
   runs the other. Check with `where python` (Windows) or `which -a python3`.
2. **A space in the path.** `C:\Users\My Name\...` breaks older tools and some shell scripts.
   Keep the programme folder in a path without spaces.
3. **Working in the wrong folder.** `FileNotFoundError: orders.csv` almost always means the
   terminal is in a different directory from the code. Run `pwd` or `cd` and look.
:::

## What you are deliberately not installing

| Tool | When | Why not now |
|---|---|---|
| Docker | FDE-405 | It will not fit comfortably in 4–8 GB, and you do not need it yet |
| A local database server | FDE-220 | SQLite ships with Python and is enough for six months |
| Node.js | FDE-200 | Nothing in Term 1 needs it |
| An IDE suite (PyCharm, Visual Studio) | never, necessarily | VS Code plus a terminal is lighter and teaches more |
| A "Python for data science" bundle | FDE-500 | 3 GB of packages you cannot yet use |

The pattern: install a tool when a lab requires it, not before. Every tool you install early is
another thing that can break during week one.

:::practice "Prove the setup in twenty minutes"
1. Create `~/fde/fde-100/notes/week-01.md` and write the exact versions you installed.
2. Make a virtual environment in `~/fde/fde-100/orders-report`, activate it, install pytest.
3. Run `python -m pytest --version` and paste the output into the notes file.
4. Deactivate, reactivate, and confirm pytest is still there.
5. Push a repository containing only a README. If that works, everything else will.
:::

:::resources
WATCH | Python installation on Windows, done properly | https://www.youtube.com/results?search_query=install+python+windows+add+to+path | 8 min; ignore any video that tells you to disable security settings
WATCH | VS Code in 20 minutes | https://www.youtube.com/results?search_query=vs+code+tutorial+beginners+2024 | 20 min; stop after the terminal section
READ | The Hitchhiker's Guide to Python, "Properly installing Python" | https://docs.python-guide.org/starting/installation/ | Skip the OS-specific packaging debates; keep the virtualenv section
:::
