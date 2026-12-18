# Processes, signals, and the kernel boundary

> A program is a file. A process is that file, running, with memory, an identity and a parent. Almost every "it worked on my machine" bug is a disagreement about which process was running and what it could see.

## The three nouns

Beginners blur three things that the operating system keeps carefully separate.

A **program** is bytes on disk: `/usr/bin/python3`, `chrome.exe`, your `hello.py`. It is inert. It costs disk, not CPU.

A **process** is a running instance of a program, with its own virtual memory, its own open file descriptors, an ID, a parent, an owner, and a state. Run `python3` twice and you have two processes from one program. They share code pages; they share nothing else.

A **thread** is an execution path inside a process, sharing that process's memory. Threads are how one process uses several cores; they are also how one process corrupts its own data, which is why the next course spends real time on them.

This matters because permissions, ports, environment variables and logs all attach to the **process**, not to the program. Two processes from the same binary can have different environments, different working directories, different users, and therefore different behaviour.

## What the kernel actually does

The CPU has two modes: one where it can do anything, and one where it can only execute its own instructions and ask for favours. Your code runs in the second mode. The kernel runs in the first. The boundary between them is the **system call**, and it is the only door.

When your Python program opens a file, roughly this happens:

1. `open()` in the standard library prepares arguments and executes a `syscall` instruction.
2. The CPU switches to kernel mode and jumps to a fixed handler.
3. The kernel checks the path, the permissions, the limits, and either returns a file descriptor or an error number.
4. Control returns to your process, which turns the number into an exception or a file object.

Everything interesting is in step 3. The kernel owns the file table, the page tables, the network stack, and the scheduler. Your program owns nothing except what the kernel lent it. This is why "the file exists but I cannot read it" is a permissions question, not a Python question, and why "address already in use" is the kernel refusing to bind a port that another process holds.

You can watch the syscalls a program makes. On Linux, `strace -f -e trace=network python3 app.py` prints every network syscall. On macOS, `dtruss` needs privileges. On Windows, Process Monitor or `strace` in WSL. Ten seconds of `strace` routinely answers questions that an hour of reading source cannot.

## The process table, and the five commands that read it

```bash
$ ps aux | head            # every process, with user, CPU, memory, command
$ top -o %CPU              # live, sorted by CPU; q to quit
$ pgrep -af python         # find by name, with full command line
$ lsof -i :8000            # which process holds port 8000
$ kill -TERM 4321          # ask PID 4321 to stop
```

`lsof -i :8000` is the single most useful command in local development. `OSError: [Errno 98] Address already in use` does not mean the port is cursed; it means a process you forgot about is still listening, usually the previous version of your server. Find it, kill it, move on.

Every process has a parent. `ps -o pid,ppid,command` shows the relationship, and `pstree -p` draws it. Your shell is the parent of the commands you run, which is why closing the terminal can kill a server you started in the foreground. It also explains orphaned processes: when a parent dies, children are re-parented to PID 1, keep running, and keep holding the port.

## Signals: the polite request and the axe

A signal is a small asynchronous message to a process. The ones you will actually meet:

| Signal | Number | Meaning | Catchable? |
|---|---|---|---|
| `SIGTERM` | 15 | please shut down cleanly | yes |
| `SIGINT` | 2 | Ctrl-C; please stop | yes |
| `SIGHUP` | 1 | terminal closed, or "reload config" by convention | yes |
| `SIGKILL` | 9 | die now | no |
| `SIGSEGV` | 11 | you touched memory you do not own | no |

The difference between `SIGTERM` and `SIGKILL` is the difference between asking a shop to close and bulldozing it. A well-behaved server catches `SIGTERM`, stops accepting connections, finishes in-flight requests, closes the database pool, and exits. `SIGKILL` gives it no chance, so a request is cut mid-write and a lock may be left held.

This is why `docker stop` waits ten seconds before `SIGKILL`, and why every service you write should handle termination:

```python
import signal, sys

def shutdown(signum, frame):
    print("draining", flush=True)
    server.stop_accepting()
    server.finish_in_flight(timeout=10)
    sys.exit(0)

signal.signal(signal.SIGTERM, shutdown)
signal.signal(signal.SIGINT, shutdown)
```

Without that handler, every deploy is a small chance of corrupting something. With it, restarts are boring, and boring is the goal.

## Exit codes, again but precisely

A process ends with a status from 0 to 255. Zero means success by convention, and *only* by convention; the meaning of the rest is whatever the program decides. Shell uses it:

```bash
$ grep -q "ERROR" app.log; echo $?    # 0 found, 1 not found, 2 file missing
```

Two consequences. A pipeline reports the status of its last command unless you set `pipefail`, which is why `curl ... | head` can succeed while the download failed. And in Python, `sys.exit(3)` produces status 3, while an uncaught exception produces 1 — so a CI script that distinguishes "tests failed" from "tests crashed" needs the program to be explicit about which it is doing.

## Zombies, orphans, and the one leak you will cause

When a child exits, it stays in the process table as a **zombie** until its parent reads its exit status with `wait()`. Zombies hold no memory and no CPU; they hold a PID. A parent that never waits accumulates them, and eventually cannot fork.

You will create this in year two with a background worker that spawns subprocesses and never calls `.wait()` or uses a context manager. Python's `subprocess.run` waits for you; `Popen` does not, unless you call `wait()` or use `with`. That is the whole rule: if you start a process, you own reaping it.

Orphans are the opposite: a child whose parent died. It is re-parented and keeps running. That is how a stray `node` process survives closing the terminal and eats 90% of a laptop's CPU two days later. `pstree` and `top` find it; `kill` removes it.

## What this buys you

Four diagnostic questions, answerable in a minute:

1. **Is it running?** `pgrep -af name`. If not, why did it exit? Check the exit code and the log.
2. **Which one is running?** `ps -o pid,ppid,lstart,command -p <pid>`. Four copies of a server is a common cause of "my change did nothing".
3. **What is it doing?** `top -p <pid>`, then `strace -p <pid>` or a profiler if it is busy; `lsof -p <pid>` if it is stuck on a file or socket.
4. **Can it stop?** `kill -TERM`, wait, then `kill -KILL`. If it will not die, it is blocked in the kernel, usually on disk or a network mount.

That is the difference between guessing and knowing, and it is the foundation the rest of this course stands on.

:::practice "Watch a process from birth to death"
1. Start a long-running command in the background: `python3 -m http.server 8000 &`.
2. Find it with `pgrep -af http.server`; note the PID and parent PID.
3. Confirm it holds the port with `lsof -i :8000`; then try to start a second one and read the error.
4. Open another terminal and `kill -TERM <pid>`. Confirm the exit status with `wait`.
5. Write a ten-line Python script that catches `SIGTERM`, prints "draining", sleeps two seconds, exits 0. Prove with `kill -TERM` that it drains instead of dying instantly.
6. Cause a zombie deliberately: `Popen(["true"])` and sleep. See it as `Z` in `ps`. Then `wait()` and watch it disappear.
:::

:::resources
WATCH | Processes, signals, and the kernel boundary — lecture (search: computer science systems) | https://www.youtube.com/results?search_query=computer+science+systems+processes+signals+kernel+boundary | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I can explain the difference between a program, a process and a thread in one sentence each.
- `lsof -i :PORT` is my first response to "address already in use".
- I know why `SIGKILL` is a last resort, and my services handle `SIGTERM`.
:::
