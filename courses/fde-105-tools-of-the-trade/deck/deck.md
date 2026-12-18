# Tools of the Trade
!!! title

---

# Three weeks, one machine
!!! section
> note: Set the frame. Not a "Linux course": the point is that every later course assumes you can find, change and prove things on a machine you did not set up.

---

# Why the terminal
- The customer's server has no desktop
- Six commands replace a hundred clicks, and can be repeated
- A command is a document: reviewable, testable, pasteable into a ticket
- The GUI hides the thing that broke
> note: Ask: what did you last do in a GUI that you could not explain to someone else afterwards?

---

# Your terminal is Git Bash
- POSIX shell on Windows: `bash`, `grep`, `sed`, `awk`, `ssh`, `git`
- Paths look like `/c/Users/you`, not `C:\Users\you`
- Line endings: CRLF from Windows tools, LF from scripts — a real bug source
- Everything in this course works on Linux unchanged
> note: Mention WSL2 as the next step, and that this course deliberately does not require it.

---

# Paths and the six commands
- `pwd`, `ls`, `cd`, `mkdir`, `cp`, `mv` — then `rm`, carefully
- Absolute starts at `/`; relative starts where you are
- `..` is a real directory entry, not a metaphor
- Tab completion is a correctness tool, not a convenience
> note: Live demo: create, move, and delete a folder with a space in its name.

---

# Permissions in one slide
- `rwx` for owner, group, others: 4 + 2 + 1
- `644` file, `755` directory, `600` secret
- Execute on a directory means *traverse*
- `ls -l` and `stat` are how you check instead of guessing
> note: The classic failure: a script that is readable but not executable.

---

# Processes are the machine
- A program is a file; a process is that file running, with a PID
- `ps`, `top`, `kill`, and the difference between TERM and KILL
- `&`, `jobs`, `fg` — background is not detached
- `nohup` and `tmux` are how work survives your laptop closing
> note: Point out that a closed SSH session kills the foreground job, which is the origin of half of all "it stopped" tickets.

---

# Pipes are the design
- Small tools, text in, text out
- `cmd | cmd | cmd` — each stage does one thing
- `>` truncates, `>>` appends, `2>` splits errors
- `set -o pipefail` or a failure in the middle disappears
> note: Build `grep ERROR app.log | cut -d' ' -f1 | sort | uniq -c | sort -nr` live.

---

# grep, sed, awk
- `grep` finds; `-r`, `-n`, `-i`, `-v` cover most days
- `sed` substitutes: `s/old/new/g`, and `-i` rewrites the file
- `awk -F,` sums columns — until the CSV has quoted commas
- Every one of them is a regex dialect with edges
> note: Show the CSV-with-quotes failure. That single example motivates Python in FDE-110.

---

# Scripts that don't lie
- Shebang, `set -euo pipefail`, usage block, exit codes
- Quote every variable: `"$file"`, never `$file`
- `local` in functions; `trap` for cleanup
- Test with a filename containing a space and a `*`
> note: The three-line header is a habit, not a style preference.

---

# Automation, honestly
- A loop over 10,000 files is a loop you cannot watch
- Dry run first: print what you would do
- Log one line per item, summary at the end
- Idempotent: running twice must be safe
> note: This is the whole of lab 4 in four bullets.

---

# Git is a filing cabinet
- Working tree → index → commit; three places, not one
- A commit is a snapshot plus a parent, not a diff
- Branches are labels on commits; they are cheap
- History is the only record of why
> note: Draw the three areas on the board before showing a single command.

---

# The daily loop
- `git status` before and after everything
- `git add -p` to stage what you mean
- Commit messages: what changed, and why now
- `git push` is publishing, not saving
> note: Ask for the worst commit message they have written. There is always one.

---

# Branches, conflicts, reflog
- `switch -c`, work, `merge --no-ff`, delete the branch
- A conflict is a question, not a failure
- `git reflog` finds commits you think you lost
- `reset --hard` moves the branch; `restore` only rewrites files
> note: Demo the reflog recovery. It converts fear into procedure.

---

# A machine that is yours
- SSH keys: `ssh-keygen`, then the public half goes on the server
- `~/.ssh/config` for hosts you type every day
- Dotfiles in a repo; a new laptop in twenty minutes
- Never commit a private key, an `.env`, or a token
> note: Mention `ssh -v` as the first debugging step for any connection problem.

---

# When the terminal lies
- "Command not found": `PATH`, not the program
- "Permission denied": mode, ownership, or a mounted filesystem
- "No such file": a CRLF in the shebang, or a path with a space
- Exit 0 with no output is a claim, not proof
> note: Every one of these is a bug the learner will hit in the labs.

---

# The four labs
- Audit: inventory a folder, handle spaces, trust the total
- Clean: normalise a CSV, count what you reject
- History: a repository a reviewer can read
- Backup: rotation, a log line, and a failure path
> note: Emphasise that labs 1 and 2 are the two halves of every data job.

---

# What is graded
- Tests pass: the floor, not the ceiling
- Error paths and exit codes: most of the marks
- The log line: the only evidence the job ran
- Commit history: part of the submission
> note: Read the rubric aloud once; it prevents most appeals.

---

# The exam, and after
- 2 hours, 100 marks, 70 to pass
- Section C: predict the damage in commands you did not write
- Section E: the 08:55 message to a waiting customer
- Post the result, including what you got wrong
> note: Close on the LinkedIn habit: evidence beats certificates, and a resit story is evidence.

---
