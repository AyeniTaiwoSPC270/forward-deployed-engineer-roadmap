# 4 · Users, groups and permissions

> Permissions are the cheapest security control in existence. They are also the one most often broken by a `chmod 777` typed at 23:40 by someone who wanted the error to go away.

## An identity, not a name

Every process runs as a user and a set of groups. `id` prints the whole story.

```bash
$ id
uid=1001(app) gid=1001(app) groups=1001(app),27(sudo),998(docker)
```

The kernel does not care about the username. It cares about the numeric uid and gid, and it uses them on every file access. That is why a container can run as `app` inside and appear as an unmapped number on the host: the numbers did not line up.

`/etc/passwd` lists users, `/etc/shadow` holds password hashes (readable only by root), `/etc/group` lists groups. `getent passwd app` queries all of them the way the system does, including LDAP or SSO users that are not in the local files.

## The model in one table

For a file `-rw-r-----`, the check is ordered and stops at the first match.

1. If your uid is the owner, use the **owner** bits.
2. Else if one of your groups is the file's group, use the **group** bits.
3. Else use the **other** bits.

Those three rules explain the case that confuses everyone: a file `----rw----` owned by you is unreadable by you, because the owner bits say no and the check never reaches the group bits.

| Bit | Numeric | On a file | On a directory |
|---|---|---|---|
| `r` | 4 | read contents | list names |
| `w` | 2 | modify contents | create, delete, rename entries |
| `x` | 1 | execute | enter and access entries by name |

Note the directory `w`: deleting a file depends on write permission on the *directory*, not on the file. That is why a read-only file in a writable directory can be deleted without complaint.

## Beyond the nine bits

`ls -l` sometimes shows `s`, `S`, `t` or `T` in place of `x`.

- **setuid** (`s` in owner position): the program runs with the file owner's uid. `passwd` uses it. On a script it is ignored; on a binary it is a privilege-escalation surface.
- **setgid** (`s` in group position): the program runs with the file group; on a directory, new files inherit the directory's group. This is the correct fix for a shared project directory.
- **sticky** (`t` on `/tmp`): only the file's owner may delete it, even though everyone can write to the directory.

`chmod 2775 shared/` gives a shared directory with setgid, so a team writing files there keeps the group. `chmod 1777 /tmp` is the sticky bit.

And Access Control Lists, when nine bits are not enough:

```bash
getfacl /srv/reports
setfacl -m u:auditor:rX /srv/reports
```

`rX` means read, plus execute only on directories. Use it instead of widening the group.

## `umask`, and why new files are not 666

A new file gets `666` masked by your umask; a directory gets `777` masked. With `umask 022`, files are `644` and directories `755`. With `umask 077`, files are `600` — the right setting for a machine handling secrets.

```bash
umask            # what is set now
umask 027        # in a shell session; put it in /etc/profile.d for the daemon user
```

Files created by a service inherit the service's umask, not yours. This is why a config file written by root at boot is `600` and unreadable by the application, and why the application reports "permission denied" on a file it created itself.

## `sudo`, honestly

`sudo` runs a command as another user (root by default) according to `/etc/sudoers`, which you edit only with `visudo` because a syntax error there locks everybody out.

```bash
sudo -l                 # what may I run? read this before asking for more
sudo -u postgres psql   # run as a named user
sudo -i                 # a root shell, logged
```

Rules that keep you employed:

- Never give a service account `NOPASSWD: ALL` because a script was awkward.
- Never edit `sudoers` with a plain editor.
- On a customer machine, `sudo` is a change. It goes in the ticket.

## Ownership in practice

| Situation | Right answer | Wrong answer |
|---|---|---|
| App cannot write its data dir | `chown -R app:app /var/lib/app`, setgid on the dir | `chmod -R 777` |
| Team shares a directory | one group, setgid directory, `umask 027` | everyone in `sudo` |
| Secret file | `600`, owner = service user, in `/etc/app` | `644` "so it works" |
| Third party needs read | ACL for that user, `rX` | add them to the app's group |

`chmod 777` "works" in the sense that the error disappears. It also means any process that can reach the path can write to it, including a compromised web app. On a customer's audit it is a finding, and the finding has your name on it.

## Service accounts and least privilege

A daemon should run as its own user with no shell and no home:

```bash
sudo useradd --system --no-create-home --shell /usr/sbin/nologin app
```

Then own only what it needs, and nothing in `/home`. Give it a group for shared data. Add it to a group for a socket (`docker`, `www-data`) only when it truly needs the socket — membership in `docker` is equivalent to root on that host, because you can mount the host filesystem from a container.

Two checks before you finish any install:

```bash
ps -o user,pid,cmd -C app          # who does the process actually run as
sudo -u app test -w /var/lib/app && echo writable
```

That second line proves the claim instead of assuming it.

## The audit habit

```bash
find / -xdev -perm -4000 -type f 2>/dev/null      # setuid binaries
find / -xdev -perm -002 -type f 2>/dev/null       # world-writable files
sudo awk -F: '$3==0 {print $1}' /etc/passwd        # who else is root
```

Run these on a new host as part of the first-hour map. A world-writable file in `/etc` or an unexpected uid 0 account is the kind of thing you want to raise on day one, politely, in writing.

:::resources
WATCH | Linux File Permissions Explained | https://www.youtube.com/results?search_query=linux+file+permissions+explained | 25 min; the bits, umask, chmod and chown
WATCH | sudo and sudoers Explained | https://www.youtube.com/results?search_query=sudo+sudoers+explained+linux | 20 min; how privilege escalation is configured
READ | `man 7 acl` | https://man7.org/linux/man-pages/man7/acl.7.html | access control lists, from the source
:::

:::practice "Prove the rule"
1. Create a file `----rw----` owned by you and confirm you cannot read it. Explain why in one sentence.
2. Make a shared directory with setgid and `umask 027`; create a file as another user; confirm the group.
3. Find one `777` or one world-writable file on a machine you own. Fix it and write down what broke.
:::

:::checklist
- I can explain the owner → group → other check order.
- I know what the directory `w` and `x` bits really mean.
- I use group plus setgid instead of `777`.
- I check which user a service actually runs as, with evidence.
:::
