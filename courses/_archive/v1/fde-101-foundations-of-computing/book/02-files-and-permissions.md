# Files, permissions, and the shell's model

> When you ask a customer's IT team why your deployment cannot start, the answer is nearly always one of four words: path, permission, port, or proxy. This chapter covers the first two.

## A file is three things

A file is not a document. To the operating system a file is:

1. **a name**, which lives in a directory (itself a file that lists names);
2. **a set of bytes**, stored somewhere on a disk, in blocks, not necessarily
   contiguously;
3. **metadata** — who owns it, who may read it, when it changed, how big it is.

Directories are the reason paths exist. `/home/you/work/sales.csv` is not a place; it is
a sequence of lookups: start at the root `/`, find `home` in it, find `you` in that,
find `work` in that, find `sales.csv` in that. Every one of those lookups needs a
permission check. This is why a missing `x` bit on a directory produces "permission
denied" for a file you can plainly read.

:::box note "`.` and `..` are real entries"
Every directory contains an entry for itself (`.`) and one for its parent (`..`). That
is the entire mechanism behind relative paths — no magic, just two shortcuts that are
always there.
:::

## The permission model in one table

Three questions (who) × three actions (what), each action worth a bit.

| Value | Meaning | For a file | For a directory |
|---|---|---|---|
| `4` | read | open and read contents | list the names inside |
| `2` | write | change contents | create, rename, delete inside |
| `1` | execute | run it as a program | enter it or pass through it |

`755` = owner `rwx`, group `r-x`, others `r-x`. That is the standard for a directory you
can enter but others cannot write to. `644` = owner writes, everyone reads — the standard
for a document. If you remember two numbers for the rest of your career, remember those
two.

:::terminal
$ ls -l deploy.sh
-rw-r--r-- 1 you you 412 Nov 22 09:14 deploy.sh
$ ./deploy.sh
bash: ./deploy.sh: Permission denied
$ chmod +x deploy.sh
$ ./deploy.sh
Deploying to staging...
:::

Note what `chmod +x` did **not** do: it did not change the file's contents, and it did
not make the script correct. It made the kernel willing to hand the file to the shell
as a program. That distinction is the one that separates people who debug permissions
from people who paste `chmod -R 777` into a production server and hope.

:::box warning "The two commands that end careers"
`chmod -R 777` and `rm -rf`. The first destroys the security boundary the OS exists to
provide and will be flagged in any audit. The second has no bin and no undo. Type the
path, read it back, then press enter — and never put a variable you have not printed
immediately in front of `-rf`.
:::

## Where things live

Linux filesystems follow a convention, and knowing it means you can find a log file on
a machine you have never seen.

| Path | Holds | You will touch it for |
|---|---|---|
| `/etc` | configuration | service settings, proxy config |
| `/var/log` | logs | "why did it die at 02:00" |
| `/home` | people's files | your code, your keys |
| `/tmp` | throwaway, cleared on reboot | scratch space, never for anything you need |
| `/usr/bin` | installed programs | discovering what is available |
| `/proc` | a live view of running processes | memory and CPU per process |

That last row surprises people. `/proc` is not a disk at all — it is the kernel
pretending to be a filesystem. `cat /proc/meminfo` reads memory. It is the cleanest
example of the idea this course is built on: an interface can be a good abstraction
even when it is lying about what it is.

## Installing software without breaking the machine

Three ways, in order of preference:

1. **the language's package manager** — `pip install`, `npm install`. Contained,
   reversible, per project.
2. **the system package manager** — `apt install`, `brew install`. Changes the machine,
   needs privileges, may upgrade things you did not ask about.
3. **downloading a binary and running it** — last resort; record where you put it,
   because in six months you will not remember.

For this programme, prefer the first. A virtual environment is how you keep project
dependencies from fighting: `python -m venv .venv` gives you a private copy of Python's
package directory, and activating it changes which `python` your shell finds.

:::practice "The 45-minute lab"
On your own machine, without looking anything up unless you are stuck:
1. Create `~/fde/lab2`, put three files in it, and set permissions so only you can
   read one of them. Prove it with `ls -l` and by trying to read it as another user.
2. Find the largest five files under your home directory without using a GUI.
3. Create a shell script that prints the current date and its own path, make it
   executable, and run it from a different directory using an absolute path.
4. Break it deliberately: remove the `x` bit and record the exact error.
:::
