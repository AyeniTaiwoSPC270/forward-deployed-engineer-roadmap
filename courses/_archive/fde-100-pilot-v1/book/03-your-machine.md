# Your machine, set up properly

> Half of learning to program is having a workshop you trust. This week you build one, and you write down how you built it, because you will need to rebuild it.

## What you actually need

You do not need a new laptop. You need a machine that can run a text editor, a browser, a terminal and Python at the same time without swapping to disk. If it boots in under two minutes and has 8 GB of RAM, you are fine.

| Thing | Minimum | What to get (free) |
|---|---|---|
| Operating system | Anything from the last 5 years | Windows 11, macOS, or Ubuntu 22.04+ |
| RAM | 8 GB | — |
| Disk free | 20 GB | — |
| Editor | — | VS Code (code.visualstudio.com) |
| Browser | — | Chrome or Firefox **with devtools** (both ship them) |
| Terminal | — | Windows Terminal + Git Bash · macOS Terminal · Linux whatever ships |
| Python | 3.11+ | python.org or `winget install Python.Python.3.12` |
| Version control | — | Git (git-scm.com) |
| Account | — | GitHub (github.com) — free tier is enough |

:::box warn "The one thing people skip"
**Turn on file extensions and show hidden files.** On Windows: Explorer → View → Show → File name extensions *and* Hidden items. On macOS: `Cmd+Shift+.` in Finder. Without this you will spend an evening wondering why `script.py.txt` will not run. It is the single most common first-week failure.
:::

## Install, then prove it

Installing is not the goal. The goal is a **green check you can repeat**, because in six months you will be on a different machine and you will not remember what you did.

:::terminal
$ python --version
Python 3.12.4

$ git --version
git version 2.45.1

$ code --version
1.96.0

$ echo $SHELL
/bin/bash
:::

If any of those prints "command not found", the install worked but the `PATH` did not. `PATH` is the list of folders your shell searches when you type a name. It is the concept behind a hundred future bugs ("works in my terminal, not in cron"), so learn it now rather than later.

```bash
# see what your shell searches, in order
echo $PATH | tr ':' '\n'

# find where a command actually lives
which python
type -a git
```

## The four windows you will live in

An FDE's day is four surfaces, not one. Get them arranged so you are not alt-tabbing to find things.

:::figure assets/workspace.svg "The four surfaces. Editor on the left, terminal below it, the running thing in a browser on the right, and notes somewhere always visible. This exact layout is what every later course assumes."

1. **Editor** — one folder open at a time, never the whole home directory. VS Code: `File → Open Folder`.
2. **Terminal** — the folder you are *in* matters. `pwd` tells you where you are; most confusion is being in the wrong place.
3. **Browser with devtools** — `F12` opens the most useful panel in your career. You will use it in FDE-101 and never stop.
4. **Notes** — plain markdown, in the same repo as your work, not in a chat app.

## Accounts, keys and the boring security part

You will create accounts this week. Three rules, once, so you never have to think about it again:

- **One password manager.** Bitwarden or 1Password. Every account gets a generated password.
- **Two-factor on GitHub and your email.** Not SMS if you can avoid it — use an authenticator app. Losing your GitHub account in week 80 costs you your portfolio.
- **Never paste a secret into a chat, a commit, or a screenshot.** If you do, rotate the key immediately; deleting the message is not enough, because git remembers.

:::box plain "Why an FDE cares about this more than most"
You will be handed customers' credentials. The first thing a security reviewer checks is whether *you* are careful. A dotfiles repo with a `.env` file committed in it is an instant no in an interview, and a real incident on a customer site.
:::

## Write it down: the setup note

The deliverable for this week is not a working machine. It is a **`SETUP.md`** that would let you rebuild the machine from a fresh install in under an hour, without thinking.

:::practice "A2, part one"
1. Create `work/FDE-100/A2/SETUP.md`.
2. For each tool: what it is, the exact command you ran, and the version string it printed.
3. Add a "what broke" section. Every problem you hit and how you fixed it.
4. Push it to GitHub (you will learn how in week 5 — until then, keep it locally).

In two years, when a customer's laptop has to be configured for a deployment, this file is the template. You are not doing busywork; you are writing your first runbook.
:::

:::resources
WATCH | VS Code — "Getting started" official docs and videos | https://code.visualstudio.com/docs/getstarted/introvideos | 15 minutes, then close the tab and use it
READ | MIT Missing Semester — Lecture 1: Course overview + the shell | https://missing-semester.mit.edu/2020/lecture1/ | the single best hour on this topic, free
READ | GitHub Docs — "Set up Git" | https://docs.github.com/en/get-started/getting-started-with-git/set-up-git | do the four commands, do not read the rest yet
WATCH | NetworkChuck — "you need to learn Linux RIGHT NOW" | https://www.youtube.com/results?search_query=networkchuck+linux+right+now | energy over depth; watch it for momentum
:::
