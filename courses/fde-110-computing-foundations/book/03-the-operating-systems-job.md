# The operating system's job

> The operating system is a referee with a stopwatch. It decides who runs, for how long, with access to what — and it does this thousands of times a second without asking anyone.

A user double-clicks a program. What actually happens is a sequence of requests from an unprivileged program to a privileged one, each of which could be refused. Understanding that sequence is what lets you answer "why is this blocked?" without guessing, and it is the mental model behind every permissions error, every "access denied", and every container in the rest of this programme.

## Kernel and user space

The CPU has (at least) two modes. In **kernel mode**, code can touch hardware, page tables, and any memory. In **user mode**, code can only touch its own memory and ask the kernel for favours. That boundary is enforced by the hardware, not by politeness, and it is the foundation of every security model in computing.

```
+-------------------------------------------------------+
|  user space: your programs, the shell, the browser     |
|    python  |  chrome  |  postgres  |  bash            |
+---------------------------|---------------------------+
                            | system calls
+---------------------------v---------------------------+
|  kernel: scheduler, memory manager, filesystems,       |
|          network stack, drivers, permission checks     |
+-------------------------------------------------------+
|  hardware: CPU, RAM, disk, network card                |
+-------------------------------------------------------+
```

The crossing is a **system call** (syscall). `open`, `read`, `write`, `fork`, `execve`, `mmap`, `socket`, `connect` — these are the only doors. A program that wants to print to your terminal does not touch the terminal; it calls `write(1, ...)`.

You can watch the doors being used:

```bash
$ strace -f -e trace=openat,write python3 -c "print('hi')" 2>&1 | head -8
openat(AT_FDCWD, "/usr/lib/python3.12/encodings/__init__.py", O_RDONLY) = 4
write(1, "hi\n", 3)                    = 3
+++ exited with 0 +++
```

That output is the entire mystery of "what is this program doing" removed. `strace` is the most underused tool in a beginner's box; on Windows, Process Monitor plays the same role. Chapter 14 uses it when a program hangs and there is no error message.

## Processes and threads

A **process** is a running program with its own address space, file descriptors, environment, and a PID. A **thread** is a unit of execution inside a process, sharing that address space.

| | Process | Thread |
|---|---|---|
| Memory | own address space | shares the process's |
| Crash | isolated; others survive | can corrupt everything |
| Creation cost | milliseconds | microseconds |
| Communication | pipes, sockets, files | shared variables (plus locks) |

Two shell facts follow, and both surprise beginners:

- Every command you run is a new process. `ls` is a process that lives for a few milliseconds.
- A process's children are not killed when the parent dies, unless someone arranges it. That is why a background job survives the shell that started it — and why orphaned processes accumulate on servers.

```bash
$ ps -o pid,ppid,stat,etime,rss,cmd -p $$
  PID  PPID STAT     ELAPSED    RSS CMD
 4821  4820 Ssl     02:14:33  12288 bash
$ ps --ppid $$ -o pid,cmd
  PID CMD
 5033 ps --ppid 4821 -o pid,cmd
```

`STAT` is worth reading: `S` sleeping (normal — most processes are waiting), `R` running, `D` uninterruptible sleep (usually disk I/O; cannot be killed), `Z` zombie (finished, waiting for the parent to collect it).

## Scheduling: the stopwatch

The scheduler gives each runnable thread a slice of CPU, typically a few milliseconds, then switches. The switch — saving registers, swapping page tables — is a **context switch**, and it is not free: a few microseconds each. Thousands per second is normal; hundreds of thousands means something is thrashing, often on locks or memory.

Two consequences for real work:

**A single-threaded server uses one core.** If a process pegs one core at 100% while seven cores sit idle, the fix is concurrency (more workers) or a faster algorithm — not a faster machine.

**"Load average" counts runnable and waiting threads.** On Linux, `uptime` shows 1-, 5- and 15-minute averages. A load of 8 on 8 cores is saturated but coping; a load of 40 on 8 cores means a queue, and the queue is the user's waiting time.

```bash
$ uptime
 09:14:02 up 3 days,  2:11,  1 user,  load average: 7.82, 7.40, 6.91
$ nproc
8
```

That machine is at capacity and has been for hours. This is the number to put in the incident report, because it is the difference between "slow" and "overloaded".

## Files, permissions, and users

The kernel presents almost everything as a file: regular files, directories, devices (`/dev/sda`), sockets, and kernel state (`/proc/4821/status`). One set of verbs — `open`, `read`, `write`, `close` — works for all of them. That uniformity is why the shell is so powerful: if it is a file, the same tools apply.

Access is decided by three numbers and three identities:

```
-rw-r--r--  1 feyi feyi  1204 Nov 22 09:02 report.csv
```

Owner `feyi` can read and write; the group can read; everyone else can read. The kernel checks these on every `open`, and the check is why "permission denied" is never a mystery: either the mode does not allow the operation, the identity is not what you think, or the filesystem is mounted read-only.

Three identities matter on a server: **root** (uid 0, no checks), **your user**, and **service users** (`www-data`, `postgres`) that exist so a compromise of one service is not a compromise of the machine. Running an application as root is the single most common security mistake in small deployments, and it is always done for the same reason: root did not get a permission error.

:::box amber "sudo is not a fix"
`sudo` re-runs a command as root. When a command fails with permission denied, `sudo` makes the error go away and the problem worse: now a file is owned by root, and your normal user cannot write it tomorrow. The correct move is to understand which identity needs which access, and grant that — a group membership, a directory mode, an ACL.
:::

## Drivers, and the parts you never see

A **driver** is kernel code that knows how to talk to a specific piece of hardware. It is why the same Linux kernel runs on a laptop, a server and a phone. When hardware misbehaves, the evidence is in the kernel log (`dmesg`), not in the application log — a distinction that saves hours when a disk starts returning I/O errors and the application reports only "database connection lost".

## What the OS does for you, in one list

1. **Multiplexes the CPU** — many programs, few cores, the illusion of simultaneity.
2. **Virtualises memory** — isolation, overcommit, swap.
3. **Abstracts storage** — files and directories over blocks and sectors.
4. **Mediates the network** — sockets, ports, routing tables, firewall rules.
5. **Enforces identity** — users, permissions, and the syscall boundary.
6. **Cleans up** — closes file descriptors, reclaims pages, reaps zombies.

Every one of those is a place where things can be refused, and refusal is where beginners get stuck. The rest of the programme is mostly about reading refusals correctly.

:::practice "Watch a process be born"
Run `bash -c 'echo $$; sleep 30' &` and then `ps -o pid,ppid,stat,cmd -p <the pid>`. In a second window, `kill -TERM <pid>` and watch the process disappear. Repeat with `kill -9` and notice that neither one prints anything — the shell reports the death, not the program. That distinction (SIGTERM asks, SIGKILL does not) is the difference between a graceful shutdown and a corrupted file.
:::

## The connection to containers

A container is not a small virtual machine. It is a normal process on the host kernel, with three illusions applied: its own view of the filesystem (**namespaces**), its own limits on CPU and memory (**cgroups**), and usually a reduced set of privileges. That is why containers start in milliseconds while VMs take seconds, and why a container that exceeds its memory limit is killed by the *host* kernel with exit 137 — the same OOM killer from chapter 2, wearing a different hat.

Chapter 5 makes that concrete. First, chapter 4 finishes the picture of the machine with the part that survives reboots: storage and filesystems.

:::resources
WATCH | The operating system's job — lecture (search: computer science systems) | https://www.youtube.com/results?search_query=operating+system+kernel+explained | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
