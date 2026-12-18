# What is inside the box

> Five components, one bus, and a rule that explains almost every performance problem you will ever be asked about: the fast thing is small, and the big thing is slow.

An FDE is not a hardware engineer, and nobody will ask you to replace a capacitor. But the moment a customer says "the dashboard takes forty seconds to load", you are being asked a hardware question in disguise: which component is saturated, and what does that mean for the fix? Someone who does not know the machine guesses. Someone who does knows that forty seconds is not a CSS problem.

This chapter builds the map. Five components, what each one is good at, and how to read the numbers on the laptop you already own — including the 4 GB one.

## The five components

| Component | Measured in | Good at | Fails by |
|---|---|---|---|
| CPU | cores × GHz | arithmetic, decisions | being busy, or waiting on something else |
| RAM | gigabytes | holding what is *in use right now* | filling up, forcing the system to swap |
| Disk (SSD/HDD) | gigabytes, MB/s | holding what must *survive* a reboot | filling up, or being slow (HDD, network drive) |
| Network | megabits/s, ms | moving bytes between machines | latency, packet loss, DNS |
| GPU | cores, VRAM | many small parallel operations | rarely relevant to a data dashboard |

Every one of these has a **capacity** (how much it holds) and a **throughput** (how fast it moves work) and a **latency** (how long one operation takes). Most beginner performance reasoning confuses throughput with latency: a disk that can stream 500 MB/s still takes 0.1 ms to answer "does this file exist?", and one thousand of those small questions takes a tenth of a second — which is fine, until you ask one hundred thousand of them.

:::box blue "The one sentence to remember"
The CPU is fast and small. RAM is slower and bigger. The disk is much slower and much bigger. The network can be slower still, because it is a wire shared with everyone else. Fast memory is small; big memory is slow. Every design decision in computing is a negotiation with that sentence.
:::

## The CPU: cores and clock

A modern laptop CPU has between 4 and 16 **cores**. Each core executes one instruction stream at a time, several billion instructions per second. "3.2 GHz" means 3.2 billion clock ticks per second; a simple instruction takes a few ticks.

Two numbers matter, and they are not interchangeable:

- **Clock speed** is how fast one core works. It has barely moved in fifteen years (3 GHz then, 4–5 GHz now) because of heat.
- **Core count** is how many things can happen at once. It has grown steadily.

The practical consequence: a program that does one long calculation gets little benefit from twelve cores; a program that handles a thousand independent requests gets a lot. That is why web servers scale across cores and a single giant spreadsheet recalculation does not.

Here is the CPU on this author's machine, read from inside Git Bash:

```bash
$ nproc
8
$ grep -m1 'model name' /proc/cpuinfo
model name      : Intel(R) Core(TM) i5-10210U CPU @ 1.60GHz
```

`/proc` is a Linux idea that Git Bash partly emulates; on Windows the same facts live in Task Manager → Performance → CPU. Either way, you are looking for two things: how many logical processors, and whether the CPU is sitting near 100% while the machine is slow. If it is not, the bottleneck is somewhere else, and the rest of this chapter is how you find it.

## RAM: the working set

RAM holds every program and every file the system is currently using. It is volatile: switch the power off and it is gone. It is also roughly a hundred times slower than the CPU's own cache and a hundred thousand times faster than a hard disk, which is why "add more RAM" fixes so many complaints.

The quantity that matters is not "how much RAM do I have" but "how much do my running programs need at the same time". That is the **working set**. A browser with thirty tabs, a code editor with a language server, Docker Desktop, and a database is a working set of perhaps 6–8 GB. On a 4 GB machine, that working set does not fit, and the operating system starts moving pages to disk. Chapter 2 is entirely about what happens next, because it is the single most common cause of "my laptop is unusable" and it looks like a hundred different problems.

## Disk: persistence, and the difference between SSD and HDD

A disk keeps bytes when the power is off. Two technologies, wildly different:

- **HDD** — spinning platters, a moving head. 100–200 MB/s sequential, but *milliseconds* to seek. Fine for archives, painful for a database or a code checkout.
- **SSD** — flash memory, no moving parts. 500–3,500 MB/s sequential, tens of microseconds to answer. This is the single upgrade that makes an old laptop usable.

Check what you have before you blame the software:

```bash
$ df -h .
Filesystem      Size  Used Avail Use% Mounted on
C:              237G  198G   39G  84% /c
```

Eighty-four percent full is worth noting. SSDs slow down when they are nearly full because the controller needs free cells to write efficiently, and on Windows a full system drive also blocks updates. A useful rule: keep 15% free, and treat "disk full" as a bug report, not an inconvenience.

:::practice "Measure your own machine"
Open Task Manager → Performance, and leave it visible while you do the next three things: open ten browser tabs, start your editor, run `python -m http.server` in a folder. Write down the peak for CPU, memory and disk. You now have a baseline; when something feels slow later, you can say which number changed, instead of "it feels slow".
:::

## The bus, and why "the components" is a simplification

The components talk over a **bus**: PCIe for disks and graphics, a memory bus for RAM, USB for peripherals. Every transfer costs time, and the further the data has to travel, the more it costs. This is why the same file read from RAM takes nanoseconds, from an SSD microseconds, from a network share milliseconds, and from an API across an ocean hundreds of milliseconds.

That ordering is so useful that it has a name — the **memory hierarchy** — and it is the reason caching works at every layer of computing:

| Where the data is | Rough latency | Human scale (×1,000,000,000) |
|---|---|---|
| CPU register | 0.3 ns | a second |
| CPU cache | 1–10 ns | a few seconds |
| RAM | 100 ns | 2 minutes |
| SSD | 50–150 µs | a day and a half |
| Same-city network | 1 ms | three weeks |
| Cross-continent | 100–200 ms | six years |

The human-scale column is the point. A "slow" page is usually one that makes a round trip to another continent several times, and no amount of CSS will fix it. Move the data closer, or make fewer trips.

## Reading a spec sheet without being fooled

When you buy or inherit a machine, four numbers matter, in this order:

1. **RAM, and whether it is upgradeable.** 8 GB soldered is worse than 8 GB with a free slot.
2. **SSD, not HDD.** 256 GB SSD beats 1 TB HDD for everything except bulk storage.
3. **Cores, then generation.** An 8th-gen i5 with 4 cores is fine; a 12th-gen i3 may be faster per core.
4. **Screen and keyboard.** You will look at it for three years; benchmarks will not.

Everything else — dedicated GPU, RGB, 4K panel — is irrelevant to this programme and usually costs battery life. A used business laptop (ThinkPad T480, Latitude 5490) with 16 GB and an SSD outperforms a new budget machine with 8 GB soldered, for less money. That is the practical advice this course gives its own students.

:::box amber "The 4 GB machine"
This programme is designed to be completable on 4 GB of RAM. That is not a marketing claim; it is a constraint that forces good habits. It means: one heavy application at a time, a browser with a tab budget rather than forty tabs, no Docker Desktop until chapter 5's cheaper alternatives, and a lightweight editor. You will learn more about how computers work from a machine that complains than from one that does not.
:::

## Where the FDE meets the hardware

Three situations recur in the job, and all of them are hardware questions:

**"The dashboard is slow for the customer, fast for me."** Their laptop is older, or their network is worse, or their browser has 40 extensions. You will need to know which of the five components is the difference — and the answer is often RAM or network, rarely CPU.

**"The server is out of memory."** A container with a 512 MB limit is being killed by the kernel, and the application logs show nothing because the process never got to write a log line. Chapter 2 explains why the log is silent.

**"We need to run this on the customer's machine, which is a 4 GB VM in their basement."** Now the budget is the design. Every dependency is a decision, and "just add Redis" is not available.

The rest of this book answers those three questions in order: memory (chapter 2), the operating system that enforces the limits (chapters 3–4), the network (6–9), the web (10–12), and then you ship something (13) and learn to diagnose it (14).

## What to do this week

1. Open Task Manager and record CPU, memory and disk at idle, then while a video plays.
2. Run `nproc`, `df -h .`, and `free -h` in Git Bash (the last may print nothing on MSYS; that is expected, and Task Manager is the Windows truth).
3. Write down your machine's four numbers: cores, RAM, disk type, disk free.
4. Post the number that surprised you. "I have 8 GB but Chrome uses 3" is a real finding, and it is the kind of post that starts conversations with other engineers.

The next chapter takes the second of those numbers and shows why it is the one that decides whether a machine feels fast.

:::resources
WATCH | What is inside the box — lecture (search: computer science systems) | https://www.youtube.com/results?search_query=computer+science+systems+inside+box | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
