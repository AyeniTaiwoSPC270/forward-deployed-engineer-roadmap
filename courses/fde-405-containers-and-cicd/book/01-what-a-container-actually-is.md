# 1 · What a container actually is

> A container is not a small server. It is a process with a lie about its surroundings, and every operational surprise comes from how good that lie is.

## The sentence to keep

A container is **one process, given a private view of the machine, with a limit on what it can use, and an image on disk that described how it started.**

That is the whole of it. Everything else — Docker, containerd, Kubernetes, the registry, the compose file — is machinery around those four things: a process, a view, a limit, an image.

If you can hold that sentence while a customer's deployment is on fire, you will debug faster than the person who thinks containers are "lightweight virtual machines".

## The lie, layer by layer

A normal process sees one filesystem, one hostname, one network stack shared with everyone, one list of processes, and the whole CPU. A container process is given:

| Illusion | Kernel mechanism | What it means when it leaks |
|---|---|---|
| its own filesystem root | mount namespace + pivot_root | you see the host's files, or write to them |
| its own hostname and process list | UTS and PID namespaces | a process inside can signal one outside |
| its own network stack | network namespace | two "isolated" services can reach each other |
| a limited share of CPU and memory | cgroups v2 | one container starves the whole node |
| a user identity mapping | user namespace | a root process inside is root outside |

None of these is a security boundary on its own. Together, as configured by a careful runtime, they are a decent one. Configured carelessly they are a wall of curtains, and the first chapter of any incident review is which curtain was open.

## What a container is not

**Not a virtual machine.** There is no second kernel. A kernel bug is not contained by namespaces, and a container escape is an ordinary privilege-escalation problem, not a hypervisor miracle. When a customer's compliance team asks "is this isolated like a VM", the honest answer is "not in the same way, and here is what we do about it".

**Not a security boundary by default.** The defaults matter enormously: no `--privileged`, no Docker socket mounted into a container, a non-root user, a read-only root filesystem where possible. Each of those is one line, and each removes a class of headline.

**Not persistent.** The filesystem is thrown away when the process stops. State lives in a volume, a database, or an object store — never in the container. "It worked until we redeployed" is always this.

**Not a deployment.** An image on a registry is a fact; a running service is a set of decisions about identity, network, health checks, and who gets paged. The rest of this course is about those decisions.

## The path from a Dockerfile to a running process

Follow one request through the machinery, because every stage is a place a deployment fails.

1. **Build.** The Dockerfile is executed by a builder, layer by layer. Each instruction makes a new layer. The output is an image: a manifest plus a set of content-addressed blobs.
2. **Push.** The image goes to a registry, addressed by repository and tag. A tag is a mutable pointer; a digest is not.
3. **Pull.** The runtime on the target machine fetches blobs it does not already have. A slow pull is a deployment outage that has nothing to do with your code.
4. **Create.** The runtime makes namespaces, mounts the image's layers read-only, adds a writable layer on top, sets cgroup limits, assigns an IP in a network, and starts the entrypoint as PID 1.
5. **Run.** The process writes logs to stdout, which the runtime collects. It answers health checks. It gets a signal on shutdown.
6. **Stop.** The runtime sends SIGTERM, waits (the grace period), then SIGKILL. A process that ignores SIGTERM loses in-flight requests and its last writes.

Six stages, and a beginner only ever thinks about stage one. A forward deployed engineer is paid for stages three to six.

## The three questions to ask in any new environment

When you arrive at a customer with a container platform you have not seen, ask these three before you read any YAML.

**Where does the image come from?** A registry you can pull from, with an immutable digest you can pin. If the answer is "someone builds it on their laptop", you have found your first task.

**What happens to a request during a deploy?** If the answer involves a guess, you will be the one who finds out. The answer should name the signal, the grace period, and the readiness check.

**Where do the logs and the limits live?** Limits without logs make a mystery; logs without limits make a neighbour complaint. You need both, and a place to read them at 03:00.

## A demonstration worth doing once

Run this on any machine with Docker, and watch what actually changes:

```bash
docker run --rm -it --name look alpine sh
# inside:
ps aux          # you see two processes, not the host's hundred
hostname        # not the host's name
ip addr         # one interface, a private address
mount | head    # an overlay, and the host's kernel version
cat /proc/1/cgroup   # the limits that apply, as the kernel sees them
```

Then, from the host, in another terminal:

```bash
docker inspect look --format '{{.State.Pid}}'
ls -l /proc/<that-pid>/root    # the same files, from outside
```

Two views of one process. Nothing was virtualised; the process was given a story about where it is. That is the entire idea, and it is worth ten minutes of your own eyes on it.

:::resources
WATCH | Containers from scratch | https://www.youtube.com/results?search_query=containers+from+scratch+linux+namespaces | 45 min; build a container with chroot and namespaces
WATCH | What is a container really | https://www.youtube.com/results?search_query=what+is+a+container+really+docker+explained | 20 min; the image, the process, the runtime
READ | Docker overview | https://docs.docker.com/get-started/docker-overview/ | the official model, in ten minutes
:::

:::practice "One process, two views"
1. Run the alpine shell above. Record the PID of PID 1 inside, and the host PID from `docker inspect`.
2. Create a file inside the container, then exit. Re-run the image and prove the file is gone.
3. In one sentence each, explain to a non-technical person why the file disappeared and where a real file should have gone.
:::

:::checklist
- I can say what a container is without using the word "virtual".
- I know that the writable layer is thrown away.
- I can name the six stages from Dockerfile to a stopped process.
- I know which kernel features make each illusion, and that none is a security boundary alone.
:::
