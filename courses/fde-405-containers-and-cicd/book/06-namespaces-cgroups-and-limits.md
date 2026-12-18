# 6 · Namespaces, cgroups and what a limit really does

> A memory limit is not a suggestion, and the kernel does not ask nicely. Understanding the difference between pressure and a kill is the difference between a tuned service and a mystery.

## Namespaces: what is isolated

| Namespace | Isolates | Visible symptom when wrong |
|---|---|---|
| PID | process list | a container sees the host's processes (privileged) |
| mount | filesystem tree | host paths visible, `pivot_root` skipped |
| network | interfaces, routes, ports | two services cannot find each other, or can when they should not |
| UTS | hostname | logs from three services look identical |
| IPC | shared memory, semaphores | two containers share memory unexpectedly |
| user | uid/gid mapping | root inside is root outside |
| cgroup | resource view | a container sees the whole machine's CPU |

You will debug the network one and the PID one most often. `nsenter` and `lsns` are the tools:

```bash
lsns -t net -o NS,PID,COMMAND | head
nsenter -t <pid> -n ip addr          # look at the container's network, from the host
nsenter -t <pid> -m -p -- /bin/sh    # a shell in its namespaces, without docker exec
```

`nsenter` matters in customer environments where you have a host but no working container runtime: the process is still there, and its namespaces are still inspectable.

## cgroups: what is limited

cgroups v2 is one hierarchy with controllers attached to directories. The ones that matter:

- **cpu.max** — quota per period. `100000 100000` means one CPU's worth.
- **memory.max** — the hard limit. Exceed it and the kernel OOM-kills a process in the group.
- **memory.high** — a soft limit that throttles reclaim before the hard limit.
- **pids.max** — a fork-bomb guard.
- **io.max** — bandwidth and IOPS per device.

Read them directly; it is faster than guessing:

```bash
cat /sys/fs/cgroup/system.slice/docker-<id>.scope/memory.max
cat /sys/fs/cgroup/system.slice/docker-<id>.scope/memory.current
cat /sys/fs/cgroup/system.slice/docker-<id>.scope/memory.events   # oom, oom_kill, high
```

`memory.events` is the file that settles arguments. If `oom_kill` is 3, the container was killed three times, and "it restarts randomly" is not a mystery any more.

## The two failures everyone mixes up

**Memory limit exceeded** → the kernel kills a process, usually your application → exit code 137 → the platform restarts it → a gap in service, and the log ends mid-line. The fix is either a higher limit or less memory: measure `memory.current` under real load, then set the limit with headroom for the garbage collector or the page cache.

**Memory limit not exceeded, but the node is short** → pods get evicted, or the kernel's global OOM killer picks a victim, possibly a neighbour. This one looks random because it is: the biggest process on the node usually loses, whether or not it misbehaved.

The distinction matters in a client conversation. "Your container was killed because it used 512 MB against a 256 MB limit" is a conversation about a number. "The node ran out of memory and evicted you" is a conversation about capacity planning.

## CPU limits and why the same code gets slower

A CPU limit is a quota, enforced per 100 ms period. A service limited to half a CPU that bursts gets throttled mid-burst. The throttling is invisible to the application: no error, no log, just latency.

```bash
cat /sys/fs/cgroup/.../cpu.stat
# nr_periods 1000, nr_throttled 412, throttled_usec 38000000
```

If `nr_throttled` is a large fraction of `nr_periods`, your service is being starved and no amount of application optimisation will fix it. This is the most common cause of "it is slow in production but fast on my laptop", and the evidence is a file, not an opinion.

The usual repair: raise the limit, or remove the CPU limit and keep a request (reservation) so the scheduler places pods sensibly. Removing a limit is a legitimate choice when latency matters more than fairness, and it must be a written decision with the consequence stated.

## Requests, limits, and what the scheduler sees

- **Request**: what the scheduler reserves on a node. It decides placement.
- **Limit**: the ceiling. It decides behaviour under contention.

A pod with no requests is scheduled anywhere and competes; a pod with a request equal to its limit is guaranteed. In a client cluster with a mix of services, requests are the thing that decides whether a noisy neighbour ruins an important API.

Write both, and make the request reflect measured usage (`p95`), not a hope.

## The resource review you can run in ten minutes

```bash
kubectl top pods -n client
kubectl describe pod api-abc -n client | grep -A3 -E "Limits|Requests"
kubectl get pod api-abc -n client -o jsonpath='{.status.containerStatuses[0].restartCount}'
kubectl exec -it api-abc -n client -- cat /sys/fs/cgroup/cpu.stat
```

Then answer three questions: is any pod restarting with 137, is any pod throttled, and is any pod's usage over 80% of its limit? Three yes/no answers, and a short list of changes with numbers.

## What to put in a handover note

> API: request 250m, limit 1000m, memory request 384Mi, limit 768Mi. Measured p95 usage: 180m CPU,
> 410Mi. The CPU limit is intentionally absent for the latency-critical service; the request keeps
> placement honest. Memory limit is 768Mi because the runtime's heap grows to ~600Mi under a
> sustained 40 rps, and 768 leaves room for the burst.

That paragraph tells the next engineer what will happen if they change a number, which is the whole point of a handover.

:::resources
WATCH | Linux cgroups explained | https://www.youtube.com/results?search_query=linux+cgroups+v2+explained+containers | 25 min; cpu.max, memory.max, and events
WATCH | Kubernetes resource requests and limits | https://www.youtube.com/results?search_query=kubernetes+requests+limits+cpu+throttling+explained | 30 min; throttling, and what to set
READ | Resource management for pods | https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/ | the semantics, precisely
:::

:::practice "Read the kernel, not the graph"
1. Run a container with `--memory 128m` that allocates 300 MB. Record the exit code and the `memory.events` file.
2. Run a CPU-bound container with `--cpus 0.2` and read `cpu.stat` after a minute. Compute the throttled fraction.
3. Write two sentences a client would understand, one for each result.
:::

:::checklist
- I can name all seven namespaces and what each hides.
- I read `memory.events` before I change any memory limit.
- I know CPU throttling leaves no error, only latency.
- I set requests from measured p95, not from hope.
:::
