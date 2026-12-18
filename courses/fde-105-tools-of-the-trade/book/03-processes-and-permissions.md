# Processes, permissions, and what is actually running

> When a command hangs, something is waiting. When it says permission denied, something is guarded. Both are messages about the same three ideas: processes, users, permissions.

A terminal at rest is one process: the shell, waiting for input. Everything else you do starts
another process, and most of the confusing behaviour in the shell — a frozen window, a command
that will not die, a file you cannot edit, a port already in use — is explained by
understanding those two things.

## A process is a running program

A program on disk is a file. A **process** is that file loaded into memory and executing,
with its own number (the PID), its own memory, its own current directory, its own environment
variables, and its own set of open files.

```bash
$ ps                 # processes owned by you in this terminal session
$ ps aux             # every process on the machine, with CPU and memory
$ top                # live view; q to quit (or htop if installed)
```

`ps aux` columns that matter: `PID` (the number you kill), `%CPU`, `%MEM`, `TIME`, `COMMAND`.
A process at 100% CPU is busy; a process at 0% CPU that you expected to finish is **blocked**,
usually waiting on a network reply, a lock, or input.

### Foreground and background

By default a command runs in the **foreground**: the shell waits and you cannot type until it
finishes. Add `&` and it runs in the **background**, returning the prompt immediately:

```bash
$ python -m http.server 8000 &
[1] 4821
```

`[1]` is the job number, `4821` the PID. The shell will tell you when it finishes. Bring it
forward with `fg`, list jobs with `jobs`, and stop a foreground job with `Ctrl+Z` (which
suspends rather than kills).

### Stopping things

```bash
$ Ctrl+C            # interrupt the foreground process: polite, usually works
$ Ctrl+D            # end of input; exits many interactive programs
$ kill 4821         # ask process 4821 to terminate (SIGTERM)
$ kill -9 4821      # force it (SIGKILL); no cleanup, last resort
$ pkill -f "http.server"   # kill by matching the command line
```

The order matters. `kill` sends a signal the program can handle and clean up after; `kill -9`
does not, and can leave lock files and half-written data. Reach for `-9` only after `kill` has
failed twice.

:::box amber "Why is my terminal frozen?"
Ninety percent of the time: a program is waiting for input. The cursor sits there and nothing
echoes. Press `Ctrl+C`. If that does nothing, the program may be ignoring interrupts — close
the window, or open a second terminal and `ps aux` to find it.

The other ten percent: you are inside `less`, `vim`, or a `git log` pager, all of which wait
for `q`. Beginners reboot laptops for this. Press `q`.
:::

### Environment variables

Every process carries a small dictionary of strings: `PATH`, `HOME`, `USER`, and whatever else
was exported. `PATH` is the important one — it is the list of folders the shell searches when
you type a command name.

```bash
$ echo $PATH
/c/Users/feyisayo/bin:/usr/local/bin:/usr/bin:/bin
$ which python
/usr/bin/python
$ export PROJECT=~/fde/practice
$ echo $PROJECT
/c/Users/feyisayo/fde/practice
```

`which` answers "which file will run when I type this?" It is the first command to run when
versions disagree, which they will once you have Python twice, Node twice, and two versions of
`pip`.

`export` makes a variable visible to child processes. Without `export`, `FOO=bar` exists only
in your shell and any program you start will not see it. This is the single most common cause
of "the API key is set but the program says the API key is missing".

## Users and permissions

Unix is multi-user at the core, and it enforces that with permissions on every file. In Git
Bash on Windows the model is simulated: files show `-rw-r--r--` and `chmod` mostly does not
change anything meaningful. On a server — where you will spend Term 4 — it is real, and
getting it wrong is a security incident.

Every file has an owner, a group, and three sets of permissions:

```
-rwxr-xr--  1 feyisayo devs  4096 Nov 20 09:12 deploy.sh
 │└┬┘└┬┘└┬┘
 │ │  │  └── others: read only
 │ │  └───── group: read and execute
 │ └──────── owner: read, write, execute
 └────────── file type
```

| Letter | On a file | On a directory |
|---|---|---|
| `r` | read contents | list names |
| `w` | modify contents | create/delete files inside |
| `x` | execute it | enter it (`cd`) |

`chmod` changes these, in symbolic or numeric form:

```bash
$ chmod +x deploy.sh        # make a script executable
$ chmod 644 notes.txt       # owner rw, group r, others r
$ chmod 600 secrets.env     # only you can read it — the right mode for keys
$ chmod 755 bin/tool        # everyone can run it, only you can change it
```

The numeric form is three digits, each a sum: read 4, write 2, execute 1. So `7` is `rwx`,
`6` is `rw-`, `5` is `r-x`, `4` is `r--`. `644` is the normal mode for a document; `600` is
the normal mode for a private key.

:::box red "The 400-line permission bug"
You write a shell script, run it, and get `Permission denied`. You then run it with `bash
script.sh` and it works. You conclude the file is fine and move on. It is not fine: the
executable bit is missing, so the file cannot be run directly, which also means cron, CI and
every colleague will hit the same wall.

Fix: `chmod +x script.sh`, then run it as `./script.sh`. The `./` is required because `.` is
not on your `PATH` — deliberately, so that typing `script.sh` cannot run a malicious file
that happens to be in the current folder.
:::

### sudo, and why you should not need it

`sudo` runs a command as the administrator. On a laptop it is how you install system software.
On a server it is how incidents happen.

The rule for this programme: **never `sudo` a command you do not understand, and never `sudo
pip install`.** Installing Python packages as root writes files into system folders that your
normal user then cannot update or remove, and it is how a broken environment becomes a
reinstall. Use a virtual environment (FDE-120) or `pip install --user`.

## Signals, ports, and the two errors that mean "something else is running"

Two errors you will meet in the first month:

```
OSError: [Errno 98] Address already in use
```

Something is listening on the port you want. Find it and either stop it or use another port:

```bash
$ netstat -ano | grep 8000          # Windows, from Git Bash: last column is the PID
$ kill 4821
```

```
fatal: destination path 'project' already exists and is not an empty directory
```

`git clone` refuses to merge into a folder with files. Either clone into a new name or delete
the folder — do not "fix" it by deleting `.git`, which turns a broken clone into a folder that
looks like a project but has no history.

## What to remember from this chapter

- A process is a program with a PID, memory, a working directory and open files. `ps`, `top`,
  `kill` are the controls.
- `Ctrl+C` interrupts, `Ctrl+Z` suspends, `q` quits a pager, `Ctrl+D` ends input.
- `PATH` is where the shell looks for command names; `which` tells you what it found.
- `export` is how a variable reaches a program; forgetting it causes most "missing key" bugs.
- Permissions are `rwx` for owner, group and others; `chmod +x` is the one you will use most.
- Port and path conflicts are normal: something else got there first, and the error says so.

:::practice "Find and kill a process you started"
1. Start a web server in the background: `python -m http.server 8000 &`
2. Confirm it is listening: open `http://localhost:8000` in a browser.
3. Find its PID with `ps aux | grep http.server` and again with `netstat -ano | grep 8000`.
4. Kill it by PID. Confirm the browser now shows a connection error.
5. Start it again, this time in the foreground, and stop it with `Ctrl+C`.
6. Explain to yourself the difference between what `Ctrl+C` did and what `kill` did.
:::

:::resources
WATCH | MIT Missing Semester, Lecture 5: Command-line Environment | https://www.youtube.com/results?search_query=missing+semester+lecture+5+command+line+environment | 45 min; job control, environment variables, dotfiles

READ | The Linux Command Line, chapters 9–10 (permissions, processes) | https://linuxcommand.org/tlcl.php | Exactly the detail this chapter compresses

PRACTISE | Explain Shell: `ps aux`, `chmod 600`, `kill -9` | https://explainshell.com | Read the flag breakdowns until they stop surprising you

WATCH | Linux permissions explained | https://www.youtube.com/results?search_query=linux+file+permissions+chmod+explained | 20 min; the numeric form, drawn out
:::

Next: the shell's real superpower. Not running commands, but connecting them.
