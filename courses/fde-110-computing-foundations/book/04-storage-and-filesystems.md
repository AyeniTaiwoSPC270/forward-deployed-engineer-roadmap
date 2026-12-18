# Storage, filesystems, and where the bytes live

> A path is not a location. It is a name that the operating system resolves, step by step, through a tree of directories — and every step can fail for a different reason.

Two machines can hold the same bytes and behave completely differently. One file is `Report.CSV`, the other `report.csv`; on one filesystem that is one file, on the other it is two. One project folder has 40,000 files and opens instantly; another has 40,000 files and takes a minute, because it is on a network drive. This chapter is about the layer where those differences live, and why half of the "it works on my machine" bugs start here.

## Blocks, not bytes

Disks do not store files; they store fixed-size **blocks**, typically 4 KB. A filesystem is a data structure that maps names to lists of blocks. That indirection explains three everyday facts:

- A 1-byte file still occupies a whole block (4 KB), because blocks are the unit of allocation.
- A 10 GB file is a list of millions of block numbers, stored in a tree — the **inode** on Linux, the Master File Table record on NTFS.
- "Delete" usually removes the name and marks the blocks free, without overwriting anything. That is why file recovery is possible, and why "deleted" secrets are still on the disk until the blocks are reused.

The inode (or its equivalent) holds metadata: size, owner, mode, timestamps, and the block list. It does **not** hold the name. Names live in directories, which are themselves files mapping names to inode numbers. This is why a file can have two names (a **hard link**) and why renaming a file is instant: only the directory entry changes.

## Paths, resolved step by step

When you type `cat reports/2026/nov.csv`, the kernel starts at the current directory (or `/` for an absolute path), looks up `reports`, then `2026`, then `nov.csv`, checking permission on every directory it traverses. Three consequences follow directly:

1. **You need execute permission on every directory in the path**, not just read on the final file. This is the most common cause of "permission denied" on a file whose mode looks fine.
2. **A symlink is followed at resolution time**, so a link can point outside the tree, into a mount, or at nothing (a dangling link). `ls -l` shows it with an arrow.
3. **Each step can be slow.** On a network filesystem, every component is a round trip; deep paths hurt.

```bash
$ ls -l data
lrwxrwxrwx 1 feyi feyi 14 Nov 22 09:02 data -> /mnt/d/exports
$ readlink -f data
/mnt/d/exports
```

:::box blue "Windows paths in Git Bash"
Git Bash translates `C:\Users\feyi` to `/c/Users/feyi` and back. Both work in the shell; scripts should use the POSIX form, because backslashes are escapes. The classic bug: `cd C:\Users\feyi` becomes `cd C:Usersfeyi`, and the error is "No such file or directory" for a path that plainly exists.
:::

## Case sensitivity, and the bug it causes

Linux filesystems are case-sensitive: `Report.csv` and `report.csv` are different files. Windows and macOS (by default) are case-insensitive: they are the same file. This produces the most infuriating class of "works locally, breaks in production" bug:

```python
# works on the developer's Windows laptop, fails on the Linux server
import pandas as pd
df = pd.read_csv("Data/Orders.csv")   # the folder is actually "data"
```

The fix is a habit, not a tool: write paths exactly as they are on disk, and prefer lowercase, hyphenated names. If you must be certain, run `git ls-files` and compare — Git records the exact case.

## Mounts: the tree can grow

A **mount** attaches another filesystem at a directory, making one tree out of several devices. On Linux, `/mnt/d` might be a Windows partition; in Git Bash, `/c` is your system drive. On a server, `/var/lib/postgresql` is often a separate disk so that a full log directory cannot fill the database's device.

```bash
$ df -h
Filesystem      Size  Used Avail Use% Mounted on
/dev/sda2       234G  198G   24G  90% /
/dev/sdb1       1.8T  1.2T  600G  67% /var/lib/postgresql
tmpfs           3.9G   12M  3.9G   1% /dev/shm
```

`tmpfs` is memory pretending to be a disk: fast, and gone on reboot. It is a useful place for scratch files and a terrible place for anything you want to keep.

## Line endings: CRLF, LF, and the invisible character

Windows ends lines with two bytes, `\r\n`; Unix with one, `\n`. A file with `\r` characters looks fine in an editor and breaks everything downstream:

- A shell script with CRLF fails with `bad interpreter: /usr/bin/env bash^M`.
- A CSV parsed with `\r\n` leaves a trailing `\r` on the last column, so `"100"` becomes `"100\r"` and `int()` fails.
- A JSON config with CRLF is usually fine, but a YAML or `.env` file with a trailing `\r` in a value is not.

Detect and fix:

```bash
$ file report.csv
report.csv: ASCII text, with CRLF line terminators
$ sed -i 's/\r$//' report.csv
```

Git can normalise on commit: `git config --global core.autocrlf input` stores LF and checks out as-is, which is the sane choice for a programme that deploys to Linux. Chapter 13 of FDE-105 covers the configuration in full.

## Filenames are not text

A filename is a byte string with a few forbidden characters. It can contain spaces, quotes, newlines, leading dashes, and Unicode that looks like other Unicode. Every one of those is a real bug source:

- **Spaces** break anything that splits on whitespace. Quote everything: `"$file"`.
- **Leading dash** makes a filename look like a flag: `rm -- "-report.csv"`.
- **Newlines** in filenames break line-oriented tools. This is why `find -print0 | xargs -0` exists.
- **Unicode** normalisation: `é` can be one code point or two; two files that look identical can be different.

The professional habit is not to memorise the list; it is to handle filenames as opaque strings, quoted, and to use NUL-delimited tools when iterating.

## Writing safely: fsync, rename, and the crash

Write to a file is not one operation. The data goes to the page cache, then to the disk, then the disk's own cache, then the platter. A crash between any two steps leaves a partially written file — and this is exactly why the labs in FDE-105 insist on writing to a temporary file and renaming it into place:

```bash
tmp=$(mktemp)
generate > "$tmp"
mv "$tmp" final.csv     # atomic within one filesystem
```

`rename` is atomic: readers see either the old file or the new one, never half. This pattern — **write, flush, rename** — is used by every database, every package manager, and every backup tool you will meet. It is also why a 0-byte file after a crash is a signature of a program that wrote in place.

## Disk full, and what actually breaks

"Disk full" is not one failure, it is five:

1. **The application cannot write its log**, so the error it was trying to report disappears.
2. **The database refuses writes** and may enter read-only mode (PostgreSQL does this deliberately).
3. **Temporary files fail**, so uploads, exports and builds break with unrelated errors.
4. **Updates fail**, on Windows sometimes leaving the system in a half-updated state.
5. **Swap cannot grow**, turning a memory problem into a crash.

The response is always the same shape: find what grew, delete what is safe, and add monitoring so you learn before the disk is full.

```bash
$ du -xh --max-depth=1 /var 2>/dev/null | sort -h | tail -5
1.2G    /var/lib
3.4G    /var/log
```

`du` on `/var/log` finding 3.4 GB is almost always one log file that nobody rotated. Chapter 7 of FDE-105 builds the rotation; here the point is that the fix is a policy, not a deletion.

:::practice "Find the biggest thing"
Run `du -sh * 2>/dev/null | sort -h | tail -10` in your home directory. Then `find . -type f -size +100M -printf '%s\t%p\n' | sort -nr | head`. Write down the largest file and whether you would miss it. Most people find a 4 GB VM image or a forgotten download; that number is your headroom.
:::

## Backups are a filesystem property, not a habit

The last idea in this chapter is the one that matters in the job: a filesystem is not a backup. RAID is not a backup. A sync folder is not a backup, because deletion propagates. A backup has three properties: it is **separate** (different device or account), it is **versioned** (you can go back), and it is **tested** (you have restored from it once).

The 3-2-1 rule is still the standard: three copies, two media, one off-site. For this programme, the minimum is a Git remote plus a weekly archive of anything not in Git. That is enough, and it is more than most beginners have.

The next chapter puts several machines on one laptop: virtual machines and containers, and the honest cost of each on 4–8 GB.

:::resources
WATCH | Storage, filesystems, and where the bytes live — lecture (search: computer science systems) | https://www.youtube.com/results?search_query=computer+science+systems+storage+filesystems+where+bytes+live | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
