# 16 · Compute choices

> Almost every compute choice is a trade between control, cost, and the number of things you must operate at 03:00.

## The ladder

| Option | You manage | You get | Good for |
|---|---|---|---|
| Bare metal / VM | everything | full control | legacy, licensing, big databases |
| Managed VM (EC2, GCE, Droplet) | OS and above | control, standard tooling | most FDE work |
| Container on a managed runtime (ECS, Cloud Run) | image, config | no servers to patch | stateless services |
| Kubernetes | everything above the node | scheduling, ecosystem | many services, existing clusters |
| Serverless function | the function | scales to zero | spiky, small, event-driven |
| Managed platform (App Engine, Beanstalk, Heroku) | code | push to deploy | simple apps, fast start |

The right answer for an FDE is usually the one the customer already operates. Adding a second runtime to a customer's estate means teaching their team two things, and their team will be there after you leave.

## Sizing a VM

```bash
nproc; free -m; df -h /
cat /proc/cpuinfo | grep 'model name' | head -1
```

Pick by measured need, not by habit. The rule of thumb: 2 vCPU for a small API, 4 for one with a database, and scale by measuring the bottleneck from chapter 8. Memory is usually the limit before CPU for Python and Node; CPU before memory for compiled services.

Two facts about cloud VMs:

- **vCPU is a hyperthread, not a core.** Half the "2 vCPU" machines have one physical core. Benchmark, do not assume.
- **Network and disk scale with instance size.** A small instance is often limited to a slow disk and a few hundred Mbit/s, which shows up as a database that is mysteriously slow in production and fast on a laptop.

## Startup: user data and images

Two ways to make a VM ready.

**Cloud-init / user data.** A script that runs at first boot. Good for a quick, disposable host; bad for anything that must be reproducible in six months, because it drifts and it is invisible.

```yaml
#cloud-config
packages: [nginx, python3-venv]
write_files:
  - path: /etc/app/env
    permissions: '0600'
    content: |
      DB_HOST=10.60.4.8
runcmd:
  - systemctl enable --now app
```

**A golden image.** Build once, snapshot, launch many. Reproducible, auditable, slower to change. Best practice: build the image with a tool (Packer or a container image), keep the build script in version control, and treat the image as an artefact with a version.

The failure mode with user data: it runs once. Someone edits the script, relaunches nothing, and the running hosts are a mixture of two versions of the truth.

## Immutable versus pet servers

A **pet** is a server with a name that you nurse: you patch it, log in, fix it in place. A **cattle** instance is replaced when broken: the image is rebuilt, the old one is terminated.

If you can answer "how do I rebuild this host from nothing in under 20 minutes", you have cattle. If the answer involves "I would have to remember what I changed", you have a pet, and it is a risk you should write in the handover document.

Practical test: terminate a staging instance on purpose. If the platform recreates it correctly, you have learned something good. If nobody can recreate it, you have found the most valuable task of the engagement.

## Auto-scaling, honestly

```yaml
min: 2
max: 6
target_cpu: 60%
```

Scaling helps for stateless services with variable load. It does not help when the bottleneck is a single database, and it makes incidents worse when every new instance retries harder against a dying dependency.

Three rules:

1. **Minimum of two** in production, in different availability zones, or a zone failure takes you down.
2. **Scale on the right signal.** CPU is often wrong; queue depth or request concurrency is better.
3. **Drain before termination.** An instance killed mid-request produces a `502` for someone; a connection-draining setting prevents it.

## Serverless, in one paragraph

Functions are excellent for small, event-driven, spiky work: resize an image, notify on a webhook, run a nightly job. Their limits are real: cold starts (a few hundred ms to seconds), a maximum execution time, no local disk state between invocations, and connections to a database that must be pooled carefully or they exhaust it. A function that opens a new database connection per invocation will take production down under load. That sentence has been learned expensively by many teams.

## Choosing when it is not your choice

On an engagement, the customer's platform team owns this decision. What you own is the *fit*: does the chosen runtime meet the requirement, and what will it cost to operate? Write one page:

- the requirement (throughput, latency, data locality, compliance);
- the options considered;
- the choice and why;
- what it costs to run and to operate;
- what would make you revisit it.

That page is what a technical reviewer reads, and it is what protects you in month six when someone asks why the app is on Kubernetes for one service.

:::resources
WATCH | Virtual Machines vs Containers vs Serverless | https://www.youtube.com/results?search_query=virtual+machines+vs+containers+vs+serverless | 30 min; the trade-offs, clearly
WATCH | AWS Compute Services Overview | https://www.youtube.com/results?search_query=aws+compute+services+overview+ec2+lambda+ecs | 30 min; what each service is for
READ | AWS Well-Architected — Reliability pillar | https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/welcome.html | the questions reviewers ask
:::

:::practice "Sizing with numbers"
1. Measure an API's CPU and memory on a laptop, then estimate instance size and justify it with the numbers.
2. Write a `cloud-config` that installs and starts a service. Boot a VM (free tier) and prove it ran.
3. Terminate a staging instance and time how long the platform takes to replace it. Write down what broke.
4. Argue both sides of one service: VM versus container, in ten lines each.
:::

:::checklist
- I can place a workload on the ladder and justify it.
- I size with measurements, not habit.
- I know what a golden image buys and costs.
- I can tell a pet from cattle by the rebuild test.
- I have written a one-page platform decision.
:::
