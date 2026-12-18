# What the machine is actually doing

> Two weeks is not enough time to learn computing. It is enough time to build the mental model that stops you from being mystified for the next two years.

Most people who abandon programming abandon it here, and not because the material is
hard. They abandon it because they are taught syntax before they are taught what syntax
is *for*. They memorise that `x = 5` makes a variable and never learn that a variable is
a labelled address in a block of memory that the operating system lent their program.
Then a container cannot reach a database, and there is nothing in their head for the
error to attach to.

## The four things inside the box

Every computer you will ever deploy on has the same four parts, and every performance
complaint a customer has ever made is about one of them.

| Part | What it does | The failure you will meet |
|---|---|---|
| **CPU** | Executes instructions, a few billion per second | "It's slow" — usually waiting, not computing |
| **Memory (RAM)** | Holds what is being worked on right now; lost on power off | "It ran out of memory" — a process asked for more than exists |
| **Disk** | Holds what survives power off; thousands of times slower than RAM | "It's slow after a restart" — reading from disk |
| **Operating system** | Shares all three between programs, and stops them corrupting each other | "Permission denied" |

A program does not touch any of this directly. It asks the operating system, through
**system calls**, and the OS decides. When you run `ls`, the shell asks the OS for a
list of names in a directory. The OS checks your permissions, reads the disk, hands back
bytes. That is the whole transaction.

:::box key "The sentence to memorise"
A running program is a **process**: its own memory, its own file handles, its own ID,
started by the OS and killed by the OS. Two copies of the same program are two
processes that cannot see each other's variables.
:::

## Why a program "hangs"

This is `A2`, and it is the question a customer will ask you in your first month. A
program hangs when it is waiting and nobody told it how long to wait. Waiting on what?
Almost always one of four things:

1. **the network** — a server that never answers, because there is no timeout;
2. **the disk** — a file on a network drive that has gone away;
3. **another process** — a lock somebody else holds forever;
4. **the user** — a prompt nobody is there to answer.

Notice what is missing: the CPU. Almost no "hang" is the computer thinking hard.

## Binary, and why it is not trivia

A byte is eight bits. One bit is one question with two answers, because a wire is
either carrying current or it is not. Everything else — text, images, video, your
salary — is a convention layered on top of that.

| Decimal | Binary | Hex | Where you meet it |
|---|---|---|---|
| 10 | `1010` | `A` | |
| 65 | `1000001` | `41` | the letter `A` in ASCII |
| 255 | `11111111` | `FF` | the largest value in one byte |
| 1,024 | `10000000000` | `400` | 1 KiB, and why a "1 TB" disk is smaller than you think |

Hex exists because four bits map to exactly one hex digit, so one byte is always two
characters. That is why colours are `#14362A`, permissions are `755`, and memory
addresses look like `0x7ffe`. When you read a stack trace and see `0x00007f`, you are
reading address space, not magic.

Text is the interesting case. `A` is 65 because in 1963 a committee said so (ASCII).
Anything outside English needed more room, so UTF-8 was invented: it stores the common
characters in one byte and the rest in two to four. This is why a name with an accent
can be five bytes where it looks like four characters, and why a customer's `csv`
opens with `Ã©` instead of `é`. `A3` territory, and a genuine source of production
bugs.

:::practice "Twenty minutes, no computer"
1. Convert `42` to binary and to hex without a calculator.
2. Explain, in two sentences, why a 1 TB drive shows as 931 GB.
3. Name the four things a program can be waiting on, and which one causes "the page
   spins forever" in a browser.
:::

## The one habit worth keeping

Draw. Every one of these ideas is a picture: a box for memory with addresses down the
side, a queue for waiting processes, a pipe between two machines. You will draw the
same pictures on a whiteboard in front of a customer who is paying for your hour, and
a drawing that is wrong is worth more than a sentence that is vague.
