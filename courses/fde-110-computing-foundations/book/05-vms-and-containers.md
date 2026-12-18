# Virtual machines and containers on 8 GB

> A virtual machine pretends to be a computer. A container pretends to be alone. Both are tricks played by the same kernel, and the difference decides whether your 8 GB laptop can run the thing you need.

Every tutorial you will follow for the next three years begins with `docker run`. On a 4 GB laptop, that sentence can end the session: Docker Desktop alone wants 1.5–3 GB before your database starts. This chapter explains what is actually happening, so you can choose a cheaper equivalent instead of giving up.

## Virtual machines: the expensive illusion

A **hypervisor** runs a complete operating system — its own kernel, drivers, services — as a process on your machine. Inside it, nothing knows it is virtual.

| Type | What it is | Examples |
|---|---|---|
| Type 1 (bare metal) | Hypervisor is the OS | VMware ESXi, Hyper-V Server, KVM on a server |
| Type 2 (hosted) | Hypervisor is an app on your OS | VirtualBox, VMware Workstation, Hyper-V on Windows |

The cost structure is simple: **you pay for a whole second operating system.** An idle Ubuntu VM is 300–600 MB of RAM, several gigabytes of disk, and a boot time of tens of seconds. In exchange you get total isolation: a different kernel, different packages, a snapshot you can roll back.

That trade is right when the environment is genuinely different: testing an installer on a clean Windows, running software that requires kernel modules, reproducing a customer's exact server.

## Containers: the cheap illusion

A container is not a machine. It is a normal process on the host kernel, wearing three disguises:

- **Namespaces** — it sees its own process list, its own network interfaces, its own mount tree. `ps` inside a container shows two processes, not the host's four hundred.
- **cgroups** — the host limits how much CPU and memory it can use. This is why a container exceeding its limit is killed with exit code 137.
- **A layered filesystem** — its root directory is a stack of read-only image layers plus one writable layer on top.

```
container  = process + namespaces + cgroups + layered rootfs
VM         = entire guest kernel + virtual hardware + disk image
```

Startup is milliseconds because nothing boots. Density is high because there is no second kernel. And the isolation is weaker: a kernel vulnerability is shared by every container on the host, which is why "containers are not a security boundary" is a sentence you will hear from anyone who has run them in production.

## Docker Desktop on Windows, specifically

On Windows, `docker` needs a Linux kernel, and Windows does not have one. Docker Desktop solves this by running a small Linux VM (via WSL2 or Hyper-V), starting the Docker daemon inside it, and forwarding the CLI. That VM is the 1.5–3 GB.

Two consequences that matter on a small machine:

1. **The memory is committed even when no containers run**, because the VM is running.
2. **Bind mounts across the boundary are slow.** Reading 20,000 files from `C:\` inside a container is measurably slower than reading them from inside the VM's filesystem.

If your machine has 8 GB or less, that cost is most of your budget. The rest of this chapter is what to do instead.

## The cheaper stack, in order

**1. Use the native runtime for each service.** PostgreSQL installs natively on Windows in 100–200 MB. Redis has a Windows port (Memurai, or Redis via WSL). Python and Node run natively. You lose reproducibility, you gain your afternoon.

**2. Use WSL2 directly, without Docker Desktop.** WSL2 is a real Linux kernel in a lightweight VM, and it is much cheaper than Docker Desktop because there is no daemon, no GUI, and memory is reclaimed dynamically. Inside it, `apt install postgresql` gives you a real Linux database on 4 GB:

```bash
$ wsl --install -d Ubuntu
# inside Ubuntu
$ sudo apt update && sudo apt install -y postgresql
$ sudo service postgresql start
```

**3. Use a remote database on a free tier.** Neon, Supabase and similar give you a Postgres instance over the network. Your laptop runs only the client. The cost is latency (a few milliseconds per query) and a dependency on the network — both of which are exactly the conditions this programme wants you to learn to work in.

**4. Run Docker on a remote host.** A $5 VPS or a free-tier container host runs the daemon; you run the CLI against it with `DOCKER_HOST`. You get the real thing and none of the RAM cost.

**5. Use Codespaces or a cloud dev box for the heavy weeks.** A browser tab is cheaper than a VM, and the free tier is enough for coursework if you are disciplined about stopping the machine.

:::box amber "The one rule"
Never let a tool decide whether you can learn. If a tutorial says Docker and Docker does not fit, the tutorial is describing *a* way, not *the* way. Understand what the container provides — an isolated Postgres on port 5432 — and provide that another way. The skill is the substitution, not the command.
:::

## When containers are genuinely worth it

Containers earn their cost in four situations, and it is worth knowing them so you do not avoid the tool out of superstition:

- **Reproducibility across a team.** "It runs on my machine" disappears when the image is the machine.
- **Deployment.** The same image that passed tests is the image that runs in production.
- **Many services with conflicting dependencies.** Two Python versions, three databases, one host.
- **CI.** A clean container per test run, thrown away afterwards.

Notice that three of the four are about *other machines*. On your own laptop, for learning, a native install is almost always the better trade. In Term 3, when you deploy, containers become the default.

## Images, layers, and why `latest` is a trap

An image is a stack of layers, each a diff. `python:3.12-slim` is a base layer of about 120 MB; `pip install` adds a layer; your code adds another. Layers are cached, which is why rebuilds are fast when nothing changed, and why `COPY requirements.txt` before `COPY .` is the standard ordering trick.

`latest` is a tag, not a version. It moves. A build that worked in November can break in December because the base image changed underneath you. Pin the version (`python:3.12.4-slim`) and upgrade deliberately. This is the container version of the pinning discipline you will meet again with dependencies.

## Ports, volumes, and the two things beginners get wrong

```bash
docker run -d --name db -p 5432:5432 -v pgdata:/var/lib/postgresql/data postgres:16
```

- **`-p 5432:5432`** maps host port to container port. Without it, the database is reachable only from inside the container network. With it, `localhost:5432` on your laptop reaches the container.
- **`-v pgdata:/...`** mounts a named volume at the data directory. Without it, deleting the container deletes the database, because the writable layer dies with it.

Both mistakes are made once, loudly, and then remembered.

## The budget table

| Setup | Idle RAM | Notes |
|---|---|---|
| Native Postgres + Redis | 250–350 MB | fastest, least reproducible |
| WSL2 Ubuntu, no daemon | 200–400 MB | real Linux, cheap |
| Docker Desktop + 1 container | 1.8–3.2 GB | convenient, expensive |
| Docker on a $5 VPS | ~40 MB locally | real containers, needs network |
| Managed Postgres free tier | ~20 MB locally | zero ops, network latency |

On 4 GB, rows 1, 2 and 5 are the whole menu. On 8 GB, Docker Desktop with one container is possible if you close the browser tabs. On 16 GB, none of this matters and you can stop optimising.

:::practice "Price your own stack"
List every service your next project needs. For each, write the native install and the container install, with the RAM cost. Add them up against your machine's RAM. If the container column does not fit, choose the native column and write one sentence about what you gave up. That sentence is the design note a senior engineer would ask for.
:::

## The FDE lesson hiding in this chapter

Customers run on machines you do not control, with limits you did not set. The engineer who says "it needs 8 GB" and the engineer who says "it needs 512 MB, here is how" are not equally employable. Learning to substitute a native install for a container is the same skill as substituting a smaller queue for a bigger server — and it starts here, on your own laptop, because you have no choice.

Part Two leaves the machine and follows a packet out of the network card. The next four chapters are the path a request takes, in the order it takes it: IP, DNS, TCP and TLS, then HTTP.

:::resources
WATCH | Virtual machines and containers on 8 GB — lecture (search: computer science systems) | https://www.youtube.com/results?search_query=computer+science+systems+virtual+machines+containers+8+gb | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
