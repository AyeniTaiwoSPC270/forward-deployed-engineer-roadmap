# The machine, in one chapter

> You do not need to know how a processor works to write Python. You do need a mental model that tells you why a program is slow, why your laptop freezes, and why the server costs money.

Every computer you will touch for the next three years — your laptop, the phone in your
pocket, the machine in a warehouse office, the server that hosts your first website — is the
same three parts arranged differently.

:::figure assets/machine.svg "Processor, memory, disk. Everything else is arrangement."
:::

## Three parts and one rule

**The processor** does the work. It executes instructions, billions of them per second. A
modern laptop core handles roughly 3 billion instructions a second; a cheap cloud server is
comparable. Speed is measured in gigahertz, but what matters is that the processor is almost
never the thing making your program slow.

**Memory (RAM)** holds what is currently live: your code, your data, the browser tab you left
open. It is fast and small, and it forgets everything when power goes. When people say "the
machine froze", they usually mean memory ran out and the operating system started shuffling
things to disk.

**Disk** remembers. It is thousands of times slower than memory and thousands of times
bigger. A file on disk is just bytes with a name. That is the whole definition.

The rule that ties them together: **every operation you write moves bytes between these
three places.** Reading a 2 GB CSV into memory moves 2 GB from disk to RAM. Sending it over
a network moves it from RAM to a network card. When your program is "slow", one of those
movements is the bottleneck, and it is almost never the processor.

## Bits, bytes, and why 8 GB matters

A bit is a 0 or a 1. Eight bits make a byte, which is enough to store one character of
English text in the most common encoding. A kilobyte is roughly a thousand bytes, a megabyte
a million, a gigabyte a billion.

| Amount | Roughly | Perspective |
|---|---|---|
| 1 byte | one character | "A" |
| 1 KB | a short email | 1,000 characters |
| 1 MB | a photo, a large spreadsheet | 1,000 KB |
| 1 GB | 15 minutes of video, or 10 million characters | 1,000 MB |
| 1 TB | a laptop disk | 1,000 GB |

Your laptop has 4–8 GB of memory. That is the constraint this programme is designed around.
Docker Desktop, a local Kubernetes cluster and three databases want 12 GB before you have
written a line. So from Term 4 onward, the heavy labs run on free cloud machines, and your
laptop does what it is good at: editing text, running tests, and talking to a browser.

:::box amber "A disk is not a memory"
A common beginner bug: writing a script that reads a 500 MB file into a list, then wondering
why the laptop swaps. The fix is to process the file one line at a time. The same script,
reading line by line, needs a few megabytes. You will do this deliberately in FDE-500; for
now, know that "load it all into memory" is a decision with a cost.
:::

## Files, names and paths

A file has a name, a location and contents. The location is a **path**, and on every system
you will use it is a sequence of folders from a root:

```
/home/feyisayo/projects/fde-100/notes.txt      # Linux, macOS
C:\Users\Feyisayo\projects\fde-100\notes.txt   # Windows
```

The extension (`.txt`, `.py`, `.csv`) is a convention, not a law. Your operating system uses
it to decide which program opens the file. Python uses it to decide nothing at all: a Python
file with the wrong extension still runs if you pass it to the interpreter.

Three path ideas you will use constantly:

- **Absolute** paths start at the root and work from anywhere.
- **Relative** paths start where you currently are. `.` means here, `..` means one folder up.
- **`~`** means your home folder, which is why `~/projects` works from anywhere.

## The operating system

The operating system is the program that manages the other programs. It decides which
process gets the processor and when, which process may read which file, and what happens when
one crashes. Linux, macOS and Windows are the three you will meet. Servers run Linux almost
always, which is why FDE-400 exists and why the terminal is not optional.

Every running program is a **process** with a number (the PID), a chunk of memory, a current
folder, and three standard streams:

| Stream | Number | What it is |
|---|---|---|
| stdin | 0 | Input the program reads |
| stdout | 1 | Normal output |
| stderr | 2 | Error output |

This separation matters more than it looks. A program can print progress to stdout and
errors to stderr, and a script can send them to different places. When you see a log file
with errors mixed into normal output, someone ignored this distinction.

## Why this chapter is short

Because the details belong in later courses and the mental model belongs here. When you meet
a slow query in FDE-220, you will know to ask whether it is reading from disk or memory. When
you meet a container in FDE-405, you will understand that a container is a process with a
restricted view of the filesystem, not a small virtual machine. When a customer says "the
server is down", you will know the difference between the network, the process and the disk.

That is the whole purpose of this chapter: to give you somewhere to put the details.

:::practice "Measure your own machine"
1. Find how much memory your laptop has. On Windows: Task Manager, Performance tab. On
   Linux: `free -h`. On macOS: About This Mac.
2. Find how much disk is free.
3. Open your file manager and navigate to your home folder using the path bar rather than
   clicking. Note the absolute path.
4. Create a text file with ten lines. Note its size in bytes. Divide by the number of
   characters. The answer should be close to 1 byte per character; if it is 2, you are
   writing in an encoding that uses two bytes per character.
:::

:::resources
WATCH | Crash Course Computer Science, episodes 1–4 | https://www.youtube.com/results?search_query=crash+course+computer+science+episode+1 | 40 min total; the best short explanation of processor, memory and files
WATCH | How does a computer work? (any strong explainer) | https://www.youtube.com/results?search_query=how+does+a+computer+work+explained | 15 min; pick one with diagrams rather than animations of sparks
READ | Julia Evans, "How computers work" zines preview | https://jvns.ca/ | Her diagrams are the clearest on the internet
:::
