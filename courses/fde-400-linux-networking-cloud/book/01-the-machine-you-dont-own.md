# 1 · The machine you don't own

> Until now every computer you programmed was yours. From here on the computer belongs to a customer, it runs a workload you did not install, and you reach it through a keyboard that is not attached to it.

## The change of ownership

An FDE spends most of the working week inside somebody else's infrastructure. The server is in their cloud account. The network belongs to their security team. The database has their data in it and their backup policy behind it. You have a login, a time window, and a change process.

That fact changes what "correct" means. A correct command is one you can explain, reverse, and show in an audit. A correct change is one that has a rollback and a named approver. A correct diagnosis is one supported by evidence somebody else can check after you have gone home.

This course is not a cloud certification. It is the minimum body of knowledge that lets you say "the request is timing out because the security group on the database does not allow the application subnet" without guessing, and then prove it.

## Three layers, one machine

Almost every problem you will meet sits in one of three layers, and the fastest way to look lost is to debug the wrong one.

| Layer | The question it answers | Typical tools |
|---|---|---|
| **The machine** | Is the process running, does it own the resources it needs, did it write anything down? | `ps`, `systemctl`, `journalctl`, `df`, `ss` |
| **The wire** | Can a packet get from A to B, and does the far end answer? | `dig`, `curl`, `traceroute`, `mtr`, `openssl s_client` |
| **The platform** | Does the cloud account permit this at all? | IAM policies, security groups, route tables, quotas, billing |

Beginners jump to the platform because it has a console with colours. Professionals start at the machine, because it is free and fast, and because a fact from the machine ("the process died at 03:14 with an out-of-memory kill") removes half the platform hypotheses immediately.

The order that works: **machine, then wire, then platform.** Each layer can only be blamed when the layer beneath it is proven healthy.

## What you are actually given

When you join an engagement you receive a bundle of access. It is worth writing down exactly what is in it, because the gaps explain most of your early delays.

- An identity: a user, a role, or a service account, with a set of permissions you did not choose.
- A network path: a VPN, a bastion host, or a private link. Sometimes a jump box with no internet access at all.
- A change process: a ticket, a window, a reviewer, an approval.
- A set of named owners: who owns the database, who owns the network, who can restart the thing at 02:00.
- A definition of "production": which environment is real, which is a copy, and how they differ.

Two of these cause more trouble than the rest. The **network path** is where "it works on my laptop" comes from: your laptop can reach the API, the customer's VPN route cannot. The **definition of production** is where data damage comes from: a script run against a copy that turns out to be the real one.

## The discipline of read-only first

The first hour inside a new environment should change nothing. You are building a map.

1. `hostname`, `whoami`, `id`, `uname -a`, `cat /etc/os-release` — what am I on, as whom, running what.
2. `ip addr`, `ip route`, `cat /etc/resolv.conf` — what addresses, what default route, what resolver.
3. `ss -tulpn` — what is listening, on which address, as which process.
4. `systemctl list-units --state=failed` and `systemctl --failed` — what is broken already, before you touched it.
5. `df -h`, `free -m`, `uptime` — capacity and load as found.
6. `ls -la` in the application directory and the log directory — where things live.
7. `crontab -l`, `systemctl list-timers` — what runs on a schedule and might surprise you at midnight.

Those seven commands take four minutes and produce a page of notes that will answer half of next week's questions. Write them into the engagement log with the timestamp. When something breaks later you will want the baseline.

## The map you write

Keep a running document with five headings. It is not documentation for the customer; it is your own model of their system, and it is wrong for a while, which is the point.

- **Topology:** what talks to what, over which port, through which proxy.
- **Identities:** which credential does which job, and where it is stored.
- **Data:** where the real data lives, how it is backed up, how it is restored.
- **Deploys:** how code gets from a laptop to production, and who can approve it.
- **Unknowns:** the questions you have asked and not yet had answered.

The unknowns list is the most valuable page. Every unknown is a future outage or a future hour of confusion. An FDE who arrives with ten written questions looks competent; one who arrives with confidence and no questions looks dangerous.

## Why this is a course and not a chapter

The rest of the book goes layer by layer. Part One is the Linux machine: the shell, files, users, processes, services, logs, disk. Part Two is the wire: addresses, DNS, TCP and TLS, HTTP, firewalls, and how to read a packet capture. Part Three is the cloud: accounts and identity, compute, storage, the virtual network, managed services, and cost.

Part Four is running it: configuration and secrets, backups that actually restore, the small set of signals worth alerting on, and runbooks. Part Five is diagnosis: a method for narrowing, and five classic outages worked end to end. Part Six is the engagement: working inside a customer's cloud, and the handover.

By the end you should be able to be dropped into a Linux host in an unfamiliar cloud account, map it in an hour, prove where a failure is, fix it with a change you can reverse, and explain all of it to someone who was not there.

:::resources
WATCH | Linux File System Explained | https://www.youtube.com/results?search_query=linux+file+system+explained | 30 min; the layout you will meet on every server
WATCH | What is a Forward Deployed Engineer | https://www.youtube.com/results?search_query=what+is+a+forward+deployed+engineer | 20 min; the role, in other people's words
READ | The Linux Command Line (William Shotts), chapters 1–3 | https://linuxcommand.org/tlcl.php | free book; how a shell actually works
:::

:::practice "Four minutes, seven commands"
1. On any Linux machine you can reach (a container, WSL, a free VM), run the seven read-only commands above and write the output into a note.
2. Draw the topology you found: what listens, on which address, reachable from where.
3. Write three questions the output raised that you cannot answer from the machine alone.
:::

:::checklist
- I can name the three layers and the order to check them in.
- I know the seven read-only commands and what each proves.
- I have written a baseline note for a real machine.
- I can say what access I was given and what was missing.
:::
