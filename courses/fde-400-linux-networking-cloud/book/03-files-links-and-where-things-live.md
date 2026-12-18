# 3 · Files, links and where things live

> A file has a name, an inode and a set of permissions, and those three facts are independent. Knowing which one a problem lived in saves an afternoon.

## The single tree

Linux has one directory tree. Disks are attached into it, not named beside it. `/` is the root; everything else hangs below.

| Path | What lives there | Why you care |
|---|---|---|
| `/etc` | configuration | the file you will change |
| `/var/log`, `/var/lib` | logs, state | the evidence and the data |
| `/var/www`, `/srv`, `/opt` | applications | where the app was installed |
| `/home` | user files | where your scripts should not go |
| `/tmp` | scratch, cleared on reboot | where temp files disappear mysteriously |
| `/usr/bin`, `/usr/local/bin` | programs | what `PATH` can find |
| `/proc`, `/sys` | kernel view, virtual | live truth about processes and memory |
| `/dev` | devices | disks, terminals, `/dev/null` |

`/proc` deserves ten seconds of awe. `/proc/1234/cmdline` is the command line of process 1234. `/proc/meminfo` is memory. Nothing is stored; the kernel synthesises it when you read. That is why it is always current.

## Mounts

```bash
df -h                 # free space by filesystem, in human units
df -i                 # inodes — a disk can be full of files, not bytes
findmnt               # the mount tree
lsblk                 # block devices and where they are mounted
mount | column -t
```

Two outages come from this section and both are common. **Disk full** shows `df -h` at 100%. **Inodes full** shows `df -h` fine and `df -i` at 100%, usually after something wrote a million small files into `/var/spool`. A process that cannot create a temp file fails in a way that looks like a permissions bug.

Find the big things:

```bash
du -xh --max-depth=1 / 2>/dev/null | sort -h | tail -12
```

`-x` stays on one filesystem, so you do not crawl into a mounted network share. Without `-x`, a broken NFS mount makes `du` hang for ever.

Find the deleted-but-open files that are still eating space:

```bash
lsof +L1 2>/dev/null | head
```

A log file deleted while a process holds it keeps the space until the process restarts. This is the classic "I deleted 8 GB and `df` still says full".

## Hard links and symbolic links

```bash
ln file hardlink        # another name for the same inode
ln -s /real/path link   # a small file containing a path
ls -li                  # show inode numbers
```

- A **hard link** shares the inode, so the data survives until the last name is removed. You cannot hard-link a directory, and you cannot cross a filesystem.
- A **symbolic link** is a pointer. `ls -l` shows `link -> /real/path`. If the target moves, the link dangles, and the error is `No such file or directory` for a file that "is right there".

When a deploy uses `current -> releases/2028-01-31`, the atomic switch is a single `ln -sfn` and the rollback is the same command pointing backwards. That is why so many deploy scripts use symlinks.

## Permissions, briefly, because chapter 4 is the full version

`ls -l` gives `-rw-r--r-- 1 app app 4096 Jan 31 09:14 config.yml`. The first block is type plus three triples: owner, group, other. `r` is 4, `w` is 2, `x` is 1; sum them. `644` is a normal file, `755` a normal directory or program, `600` a secret.

For a directory, `x` means "you may enter and stat names inside" and `r` means "you may list them". A directory with `r` but no `x` lets you see names and nothing else — a confusing state you will meet once, on a customer's shared folder.

## Ownership you will break

`chown -R app:app /var/www/app` is a common fix and a common accident. Run it on `/` by mistake, or on a directory containing a mount point, and you have changed ownership on a system path. Prefer the narrowest path, and test with `-c` (report changes) first:

```bash
chown -Rc app:app /var/www/app   # prints what it changes
```

`install -o app -g app -m 640 src.conf /etc/app/conf.d/app.conf` sets owner, group and mode in one auditable step. Use it in scripts.

## Finding things

```bash
find /var/log -name '*.log' -mtime +14 -ls
find /etc -newermt '2028-01-30' -type f        # what changed since
locate nginx.conf                              # needs updatedb
grep -rl 'DB_HOST' /etc /opt 2>/dev/null       # which file sets this
```

`find -newermt` is the single best audit tool you have. After an incident: what files changed in the last two hours? The answer is usually short and always interesting.

## Copying between machines

```bash
scp report.csv app@web1:/var/tmp/
rsync -avz --progress ./dist/ app@web1:/var/www/app/dist/
rsync -avz --dry-run --delete ./dist/ app@web1:/var/www/app/dist/
```

`--dry-run` first, always, when `--delete` is present. `rsync` with a trailing slash on the source copies the *contents*; without it, the directory itself. One character, two very different deploys.

## Temp files and the trap in `/tmp`

`mktemp` creates a safely named file or directory with mode 600:

```bash
work=$(mktemp -d) || exit 1
trap 'rm -rf "$work"' EXIT
```

The `trap` runs on any exit, including an error. Scripts that leave 400 files in `/tmp` fill the disk in a week and nobody knows why.

:::resources
WATCH | Linux Directory Structure Explained | https://www.youtube.com/results?search_query=linux+directory+structure+explained | 20 min; the filesystem hierarchy, path by path
WATCH | Hard Links and Soft Links | https://www.youtube.com/results?search_query=hard+links+and+soft+links+linux | 15 min; demonstrations of both, including dangling links
READ | Filesystem Hierarchy Standard 3.0 | https://refspecs.linuxfoundation.org/FHS_3.0/fhs-3.0.html | the rule behind the layout
:::

:::practice "Find the space"
1. On a machine you can break, fill `/tmp` with a large file until `df -h` reports 95%.
2. Delete it while a process holds it open (`sleep 300 > /tmp/x` in background, then `rm`). Confirm `df` still shows the space, find it with `lsof +L1`, and free it.
3. Create a symlink deploy: `releases/a`, `releases/b`, `current -> releases/a`. Switch it and roll back in one command each.
:::

:::checklist
- I can say where configuration, logs and state live.
- I know how to tell disk-full from inode-full.
- I can explain hard link versus symbolic link.
- I use `--dry-run` before any `--delete`.
- My scripts clean up with `trap`.
:::
