# 5 · Processes and signals

> Every process has a parent, a state, and a reason it stopped. "It just died" is never the answer; it is a request for evidence.

## What a process is

A running program plus its state: an address space, open file descriptors, an environment, a working directory, a uid, and a parent.

```bash
ps aux                  # every process, BSD style
ps -eo pid,ppid,user,stat,etime,rss,cmd --sort=-rss | head
pstree -p 1             # the family tree, from init
pgrep -af app           # find by name, with the full command line
pidof nginx
```

`ps aux` columns that matter: `STAT` (`R` running, `S` sleeping, `D` uninterruptible sleep, `Z` zombie, `T` stopped), `RSS` resident memory, `%CPU`, `START`.

A **zombie** (`Z`) has finished but its parent has not reaped it. It uses no memory. A hundred zombies mean a parent is broken, not the children.

A **`D`** state process is waiting on I/O that is not completing. It cannot be killed until the I/O finishes. If you see several `D` processes, look at the disk or the network mount, not at the process.

## Memory: the three numbers

```bash
free -m
```

- `total` is the RAM.
- `used` includes page cache in some tools; `available` is the number that matters. `available` near zero is the problem.
- `buff/cache` is memory used for files. It is reclaimable; large is healthy.

For a single process:

```bash
ps -o rss,vsz -p 4242
cat /proc/4242/status | grep -E 'VmRSS|VmSwap|Threads'
```

RSS is what the process actually holds. A process that grows steadily is leaking. Sample it every minute for ten minutes and plot the numbers; do not guess.

## The out-of-memory killer

When the kernel runs out of memory, the OOM killer picks a victim and kills it. The evidence:

```bash
sudo dmesg -T | grep -i -E 'killed process|oom'
journalctl -k | grep -i oom
```

You will see `Out of memory: Killed process 1234 (node) total-vm:...`. This is one of the most misdiagnosed events in production: the app "randomly restarted", and the reason is in the kernel log, not the app log.

Fix options, in order of preference: reduce the memory the process needs; give the process a real limit and make the app respect it (`NODE_OPTIONS=--max-old-space-size`); add swap; add RAM. Adding RAM without a limit just moves the date of the next incident.

## Signals

A signal is a small integer message delivered to a process.

| Signal | Number | Meaning | Catchable |
|---|---|---|---|
| `SIGTERM` | 15 | please stop, clean up | yes |
| `SIGINT` | 2 | Ctrl-C | yes |
| `SIGHUP` | 1 | terminal gone; often "reload config" by convention | yes |
| `SIGKILL` | 9 | stop now, no cleanup | no |
| `SIGUSR1/2` | 10/12 | application-defined | yes |

Always `kill -TERM` first, then wait, then `-KILL`. A service killed with 9 cannot flush buffers, close database connections politely, or remove its lock file. Its restart then fails because of the lock file. `systemctl stop` already does the polite version with a timeout.

```bash
kill 4242                 # SIGTERM
kill -HUP $(cat /run/app.pid)   # reload, if the app supports it
killall -TERM app
```

## Foreground, background, and the shell's memory

```bash
long-job &                # background, job number printed
jobs -l                   # what this shell is running
fg %1                     # bring it back
disown -h %1              # do not send SIGHUP when the shell exits
nohup ./sync.sh > sync.log 2>&1 &
```

`nohup` plus `&` is the beginner's daemon. It survives the shell closing, but it does not restart on reboot or on crash. That is what a service manager is for, and it is the next chapter.

## The three ways a process dies

1. **It exits.** The exit code says why: `0` success, non-zero failure. `echo $?` shows the last one. A daemon that exits with 1 immediately usually has a config or permission error, visible in its log or in `journalctl -u name`.
2. **It is killed.** A signal arrived: OOM killer, a health check, `systemd`, or a person. Evidence is in kernel or process-manager logs.
3. **It hangs.** Still running, still `R` or `S`, not serving. Look at `ss` for connections, `/proc/PID/stack` or `py-spy`/`gdb` for a stuck stack, and the application's own thread dump.

Telling these three apart is most of support engineering. "The service went down" is four different bugs with four different fixes.

## Watching a process properly

```bash
top -p 4242 -d 2
pidstat -p 4242 2 5           # from sysstat, per-process cpu and io
cat /proc/4242/limits         # what it may use
ls -l /proc/4242/fd | wc -l   # open files: leaks show here
```

File descriptor leaks are a classic: the process runs for nine days and then cannot accept connections, because it hit `ulimit -n`. Check `/proc/PID/fd` count against `Max open files` in `/proc/PID/limits`, and look for `Too many open files` in the log.

## Core dumps, once

If a process crashes with a segmentation fault, the kernel can write a core file.

```bash
ulimit -c unlimited
cat /proc/sys/kernel/core_pattern
```

On a customer host, ask before enabling this: core dumps contain memory, and memory contains customer data. That is a compliance question, not a technical one.

:::resources
WATCH | Linux Processes and Signals Explained | https://www.youtube.com/results?search_query=linux+processes+and+signals+explained | 30 min; ps, kill, states, zombies
WATCH | Linux Out of Memory Killer | https://www.youtube.com/results?search_query=linux+oom+killer+explained | 15 min; why the kernel kills your app
READ | `man 7 signal` | https://man7.org/linux/man-pages/man7/signal.7.html | the authoritative list
:::

:::practice "Kill it three ways"
1. Start `python3 -c "import time; time.sleep(600)"`, note its PID, send `SIGTERM`, confirm it dies, and read `$?`.
2. Start a process that ignores `SIGTERM` (`signal.signal(signal.SIGTERM, signal.SIG_IGN)`), send TERM, watch it survive, then send KILL.
3. Force an OOM kill in a container with a small memory limit and find the evidence in `dmesg`.
:::

:::checklist
- I can read `ps` output and name the state.
- I know what `available` memory means, and where the OOM evidence lives.
- I try TERM before KILL.
- I can tell exit, kill and hang apart.
- I check file descriptor limits before blaming the network.
:::
