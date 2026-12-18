# Memory is the bottleneck

> When a machine feels slow, the answer is memory far more often than CPU. This chapter explains what the operating system does when RAM runs out, why the process that dies leaves no error message, and how to prove which one it is in about thirty seconds.

There is a specific kind of support ticket that every engineer learns to recognise: "the whole laptop is frozen, then the browser crashed, and now nothing works until I reboot". The user thinks it is a virus. It is almost always memory exhaustion, and once you know the mechanism the symptoms stop being mysterious — including the frustrating detail that the program which died is usually not the one that caused it.

## Two kinds of memory

Physical RAM is the chips. **Virtual memory** is the illusion each program gets: a private, contiguous address space, larger than physical RAM, in which its own data lives. The operating system and the CPU's memory-management unit translate virtual addresses to physical ones through **page tables**, in blocks of typically 4 KB called **pages**.

The illusion buys three things:

- **Isolation.** Your program cannot read another program's memory just by knowing an address.
- **Simplicity.** Every process thinks it owns memory from zero upwards; the compiler does not need to know where things physically are.
- **Overcommit.** The system can promise more memory than it has, because most programs do not use most of what they reserve.

That third one is where the trouble starts. The promise is cheap; keeping it is not.

## What happens when RAM fills

When a page is needed and no free physical page exists, the kernel must free one. It picks a page that has not been used recently, writes it to disk if it is dirty — this is **swap** on Linux, the **page file** on Windows — and reuses the physical page. The operation is called a **page fault**, and a fault that requires disk I/O is a *major* fault.

Now the arithmetic that explains everything. A page fault served from SSD costs roughly 100 microseconds; from an HDD, 5–10 milliseconds. Say a program touches 100,000 pages that are not resident: on SSD that is 10 seconds of pure waiting, on HDD it is eight minutes. During that time the CPU is idle, the disk is at 100%, and the machine is technically working as designed.

This state has a name — **thrashing** — and its signature is unmistakable:

| Signal | Thrashing | CPU-bound |
|---|---|---|
| CPU usage | low (20–40%), spikes | 95–100% |
| Disk usage | 100%, long queue | low |
| Response to input | seconds, then a burst | uniformly sluggish |
| Memory | at or near 100%, "committed" above physical | comfortable |

If you remember one diagnostic table from this book, make it this one. It separates two problems that feel identical to a user and need opposite fixes.

## The process that dies is rarely the culprit

Two different mechanisms end a program when memory is scarce, and they behave differently.

**The OOM killer (Linux).** The kernel scores processes by how much memory they use and how much would be reclaimed by killing them, then kills the highest scorer. It usually picks the biggest consumer — which is often a database or a browser, not the small script that asked for one more gigabyte. The victim gets `SIGKILL` and writes nothing: no traceback, no log line, no chance to clean up. On Windows the equivalent is the "out of memory" dialog, and on a container platform the same kill arrives as exit code 137.

**The allocation failure (most languages).** If the program is the one whose `malloc` fails, it raises an exception — `MemoryError`, `OutOfMemoryError`, `std::bad_alloc`. This one does log, and its message tells you the request size.

So when a service disappears from `ps` with no error in its log, look for exit 137 before you look for a bug in the code:

```bash
$ tail -5 /var/log/syslog | grep -i -e oom -e killed
Nov 22 03:14:07 srv kernel: Out of memory: Killed process 4821 (postgres) total-vm:2148732kB
$ dmesg -T | grep -i 'killed process' | tail -3
```

On a laptop, Task Manager's Performance → Memory panel shows **In use**, **Available** and **Committed**. Committed above physical RAM means the page file is doing real work, and everything will feel slow even when nothing is "using" much.

:::box red "The trap: measuring the wrong number"
In Task Manager, "In use" is not the whole story: cached file data counts as memory in use on Linux (`free` shows it as `buff/cache`) and is reclaimed instantly when needed. A Linux box reporting 95% used with 4 GB of cache is healthy. A box reporting 60% used with a 12 GB page file is not. Look at **available**, and at swap activity, not at a single percentage.
:::

## Why 4 GB is a design constraint, not a tragedy

This programme runs on 4 GB machines, and that is deliberate. On 4 GB you cannot pretend dependencies are free. Some practical numbers, measured on a machine like yours:

| Thing | Rough resident memory |
|---|---|
| Git Bash + a shell | 20–40 MB |
| VS Code, empty window | 250–400 MB |
| Chrome, 5 tabs | 500–900 MB |
| Chrome, 30 tabs | 3–5 GB |
| Python 3 + standard library script | 30–60 MB |
| PostgreSQL, idle | 100–200 MB |
| Docker Desktop (the VM behind it) | 1.5–3 GB |
| `python -m http.server` | 15 MB |

The last row is the important one for chapter 13: you can serve a website from a 4 GB laptop with a 15 MB process. What you cannot do is run Docker Desktop, a browser with thirty tabs, and VS Code's full language server at the same time. Choosing the cheap tool is not a compromise; it is the skill.

:::practice "Make the machine thrash, safely"
In a Git Bash window, run a small Python script that allocates 200 MB every second and prints the total. Watch Task Manager. Within a minute or two on a 4 GB machine you will see Committed climb past physical memory and disk usage pin at 100%. Kill it with Ctrl+C and notice how long the keystroke takes to arrive. That delay is the whole chapter in one experience.
:::

## The three fixes, in order of cost

When memory is the bottleneck, there are exactly three fixes and they differ in price:

1. **Reduce the working set.** Close what you are not using; run one heavy thing at a time; use a lighter editor; replace Docker Desktop with a native runtime. Cost: discipline. Effect: immediate.
2. **Add RAM.** On a laptop with a free SO-DIMM slot, 8 → 16 GB costs less than a new machine and changes everything. Cost: money. Effect: permanent.
3. **Move the workload elsewhere.** Run the database on a free cloud tier, or on a small VPS, and connect to it over the network. Cost: latency and a dependency. Effect: large, and it teaches you the next four chapters.

What does *not* work: increasing the page file (it makes thrashing slower and more comfortable), "cleaning" memory with utility apps (they free caches that were helping), or rebooting more often (it hides the cause).

## The FDE version of this chapter

In the job, memory is where "it works on my machine" lives. A service that runs on your 16 GB laptop with a 4 GB database buffer will be killed every night on the customer's 8 GB VM with a 512 MB container limit. Two habits prevent the entire class of problem:

- **Know the budget before you build.** Ask for the target machine's RAM, not its CPU. Write the number at the top of the design. If the sum of your dependencies exceeds it, the design is wrong, not the machine.
- **Measure the working set, not the idle state.** An idle service uses nothing; the useful number is peak RSS under realistic load. `ps -o rss= -p <pid>` gives kilobytes. Multiply by the number of workers and compare with the budget.

The next chapter zooms out: memory is one resource the operating system manages, and the way it manages memory — pages, processes, permissions — is the same machinery you will meet on every server for the rest of your career.

:::resources
WATCH | Memory is the bottleneck — lecture (search: computer science systems) | https://www.youtube.com/results?search_query=cpu+cache+memory+hierarchy+explained | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
