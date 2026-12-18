# 7 · Volumes, bind mounts and where state is allowed to live

> A container's own filesystem is a scratchpad that gets thrown away. Everything you would be upset to lose must live somewhere else, and there are only four places.

## The four places state can live

1. **A named volume** — managed by the container runtime, on the host, with a copy-up of the image's directory on first use. Good for a single-node database, a cache, a file store you control.
2. **A bind mount** — a host path mapped into the container. Good for development, for reading configuration, for a socket. Dangerous in production because the path must exist and permissions must match.
3. **External managed storage** — a database, an object store, a queue. Correct for anything with more than one instance, and for anything the platform might move.
4. **Nowhere** — the container writes to its own layer, which is lost on restart and grows the container. Correct only for temporary files, and only if they are cleaned up.

The rule that prevents 90% of the incidents: **state on a single container's writable layer is a bug**. If losing it would be an incident, it belongs in 1, 2 or 3 — and in a multi-node platform, only 3.

## Volumes, precisely

```bash
docker volume create app-data
docker run -d --name db -v app-data:/var/lib/postgresql/data postgres:16
docker volume inspect app-data --format '{{.Mountpoint}}'
```

Facts worth knowing:

- A named volume is initialised from the image's content at that path on first use. Later image changes to that path do not appear — a classic "my new config file is not there" bug.
- `docker volume ls -f dangling=true` lists volumes no container uses. On a busy host they accumulate quietly, one per removed container if you used `VOLUME`.
- `docker volume prune` deletes them. It does not ask twice. Check the list first.
- A volume is local to one host. In a cluster it is meaningless, which is why the platform has its own volume abstraction.

## Bind mounts and the permission trap

```bash
docker run --rm -v "$PWD/data:/data" alpine sh -c 'touch /data/x && ls -l /data'
```

On Linux, the container's user must have permission on the host path. A container running as uid 10001 writing to a host directory owned by uid 1000 fails with `permission denied`, and the error names `/data`, not the host path. New engineers lose hours here.

The three repairs, in order of safety: change the host directory's ownership to the container's uid; run the container with your uid in development (`--user $(id -u):$(id -g)`); or use a named volume and copy data in. Never `chmod 777` a host directory to make a container work — that is the same mistake as `chmod 777` anywhere else, with a bigger blast radius.

On Docker Desktop for Windows and macOS, bind mounts are emulated and slow. For a database, this is the difference between usable and unusable. Named volumes stay inside the VM and are fast; use them for anything with real IO.

## The read-only habit

Mount configuration read-only and the application cannot damage it:

```bash
docker run -v "$PWD/config:/etc/app:ro" app:1.0
```

For the root filesystem, `--read-only` with explicit `tmpfs` mounts where writes are needed is a strong, cheap hardening step:

```bash
docker run --read-only --tmpfs /tmp:rw,size=64m --tmpfs /run app:1.0
```

If the application fails under `--read-only`, you have found the hidden writes: a log file, a cache directory, a PID file. Each one is better as stdout, a tmpfs, or a volume. This is a five-minute test that turns into a security requirement in regulated environments.

## Backups that mean something

A volume is not a backup. The pipeline for a volume-backed service has five steps:

1. A consistent snapshot: `pg_dump`, `sqlite3 .backup`, or a filesystem snapshot taken with the write paused.
2. A copy off the host — object storage, another machine. A backup on the same disk is not a backup.
3. A retention policy, with a stated cost.
4. A **restore drill**: restore into a fresh container, run a query, record the time.
5. A written RPO and RTO, agreed with the client.

```bash
docker run --rm -v app-data:/data -v "$PWD/backups:/backup" alpine \
  tar -czf /backup/app-$(date +%F).tar.gz -C /data .
```

Then restore it, today, not during an incident:

```bash
docker volume create app-data-restored
docker run --rm -v app-data-restored:/data -v "$PWD/backups:/backup" alpine \
  tar -xzf /backup/app-2028-02-01.tar.gz -C /data
```

The number you quote to a client is the restore time you measured, not the backup time you hoped for.

## Compose and state, in development

```yaml
services:
  db:
    image: postgres:16
    volumes:
      - db-data:/var/lib/postgresql/data
volumes:
  db-data:
```

Named volume, not a bind mount, for the database. Two developers with `./data` bind mounts will eventually commit a database file, or hit a permission error on one laptop and not the other. The volume is disposable and identical; seed data goes through a script.

## The review questions

When you look at a client's compose file or manifests, ask:

- Which paths are volumes, and which are the container's own layers? Anything important in the second list is a risk.
- Where is the data backed up, and when was a restore last proven?
- Is any bind mount of a host path in production, and why?
- Does any service write to its own layer under normal use? A growing container is a slow disk leak.
- Is the root filesystem read-only where it could be?

Five answers, and you know more about the deployment's durability than the last three people who read the same file.

:::resources
WATCH | Docker volumes and bind mounts | https://www.youtube.com/results?search_query=docker+volumes+vs+bind+mounts+explained | 20 min; the difference, shown
WATCH | Docker backup and restore volumes | https://www.youtube.com/results?search_query=docker+volume+backup+restore+postgres | 20 min; tar out, tar in, and a restore
READ | Volumes | https://docs.docker.com/engine/storage/volumes/ | the reference, with the copy-up behaviour
:::

:::practice "Restore, or it is not a backup"
1. Start Postgres with a named volume. Insert 100 rows.
2. Back the volume up with `tar` to a file outside the volume. Delete the container and the volume.
3. Restore into a fresh volume, start the container, and count the rows. Record the wall-clock time it took.
:::

:::checklist
- I can name the four places state can live and which one a cluster allows.
- Every important path in my deployment is a named volume or external storage.
- My root filesystem can run read-only.
- I have restored a backup on purpose and timed it.
:::
