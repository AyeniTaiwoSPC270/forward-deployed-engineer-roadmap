# 8 · Disk, CPU and pressure

> Capacity problems do not announce themselves. They accumulate quietly until a write fails, and then everything fails at once.

## Four resources, four symptoms

| Resource | Symptom when short | First command |
|---|---|---|
| Disk space | writes fail, database refuses, logs stop | `df -h` |
| Inodes | "no space left on device" with space free | `df -i` |
| CPU | latency rises, queues build, health checks time out | `top`, `vmstat 1` |
| Memory | OOM kills, swapping, latency spikes | `free -m`, `vmstat` |

And a fifth that is not a resource but behaves like one: **I/O wait**. A disk can be 90% idle in capacity and 100% saturated in throughput. The symptom is latency, the cause is a queue.

## Reading `vmstat`

```bash
vmstat 1 5
```

```
procs -----------memory---------- ---swap-- -----io---- -system-- ------cpu-----
 r  b   swpd   free   buff  cache   si   so    bi    bo   in   cs us sy id wa st
 2  0      0 812340  20144 903112    0    0    12    88  410 1200 12  4 83  1  0
```

- `r` runnable processes. Persistently above the CPU count means CPU saturation.
- `b` blocked on I/O.
- `si`/`so` swap in and out. Non-zero, sustained, means memory pressure.
- `wa` I/O wait percentage. High `wa` with low `us` points at storage.
- `cs` context switches. Very high with low CPU hints at a spin or too many threads.

One reading is a snapshot; a series is a diagnosis. Record ten samples and compare with an hour ago.

## Reading `top` without panic

`top` sorts by CPU by default. Press `M` for memory, `P` for CPU, `1` for per-core, `c` for full command lines.

Look at three numbers before you look at any process: `load average` (1, 5, 15 minutes), `%Cpu(s)` including `wa`, and `MiB Mem` available. Load average above the number of cores, sustained, is a queue. On a 2-core box, load 4 means two things are always waiting.

`uptime` gives load in one line. On a container, load is the host's, not yours — a trap when you are inside a shared node and the numbers do not match your workload.

## Finding what is eating the disk

```bash
du -xh --max-depth=1 /var | sort -h | tail
du -xh /var/log --max-depth=1 | sort -h | tail
find / -xdev -type f -size +500M -printf '%s %p\n' 2>/dev/null | sort -n | tail
```

Then check the three usual suspects: logs without rotation, a database's WAL or binlog, and a backup directory on the same filesystem as the thing it backs up.

Also check the deleted-but-open case from chapter 3 with `lsof +L1`. It is the single most common "I freed nothing" situation.

## Growth is the real question

Disk at 60% is fine today. Disk at 60% growing 4% a week is a two-week deadline. Write the number down when you arrive and again a week later; the difference is the only forecast you have.

If the growth is not explained by traffic, look for: retry storms writing errors in a loop, debug logging left on, a temp directory nobody cleans, a container writing to its writable layer instead of a volume, or a backup job that runs twice.

## CPU: usage, steal, and the shape of the graph

- High `us` (user): your code is busy. Profile it.
- High `sy` (system): syscalls or network. Look at connection counts; `ss -s` is quick.
- High `wa`: storage, not CPU. Go back to `vmstat` and `iostat`.
- Non-zero `st` (steal): the hypervisor is short of CPU and another guest is taking yours. You cannot fix it from inside; the cloud provider can, or a bigger instance can.

`iostat -xz 1` shows per-disk `%util` and `await`. High `await` with low `%util` often means the storage is slow rather than saturated; high `%util` means saturation.

## Setting limits so it fails small

Two tools, both worth knowing, both dangerous without care.

**`ulimit`** per process (file descriptors, core size). Set it in the unit file (`LimitNOFILE=65535`), not in a shell, so it survives restarts.

**cgroups** per group of processes, which is what containers and `systemd` use:

```ini
[Service]
MemoryMax=1G
CPUQuota=150%
```

`MemoryMax` makes a runaway process get killed cleanly instead of dragging the host into swap. `systemctl show app -p MemoryMax` proves it is set.

The apparent paradox: a limit causes an OOM kill, which looks worse than the alternative. It is not. Without a limit, one bad process degrades every other tenant on the machine, and the incident becomes "everything is slow" instead of "the report job was killed and restarted".

## A capacity review, in ten minutes

For each service, write one line: CPU average and peak, memory average and peak, disk used and growth per week, and the headroom to the limit. Then answer a single question — what happens at 2× traffic? If the answer is "the database dies", you have found the next piece of work.

:::resources
WATCH | Linux Performance Tools (Brendan Gregg) | https://www.youtube.com/results?search_query=brendan+gregg+linux+performance+tools | 60 min; the map of tools and what each answers
WATCH | vmstat and iostat Explained | https://www.youtube.com/results?search_query=vmstat+iostat+explained+linux | 25 min; reading the numbers
READ | Linux Performance (Brendan Gregg) | https://www.brendangregg.com/linuxperf.html | the one-page diagram to keep open
:::

:::practice "Make it full, then find it"
1. Fill a filesystem to 95% with a single large file, find it with `du`, and remove it.
2. Create 200,000 tiny files and show the difference between `df -h` and `df -i`.
3. Run `vmstat 1 10` during a `dd` write and during a CPU loop. Identify the two different bottleneck signatures.
4. Set `MemoryMax=256M` on a service that needs 512M and read the OOM evidence in the journal.
:::

:::checklist
- I can read `vmstat` and name the bottleneck.
- I check inodes as well as bytes.
- I know which four things fill a disk and how to find each.
- I measure growth instead of a single percentage.
- Every service I run has a memory limit and a restart policy.
:::
