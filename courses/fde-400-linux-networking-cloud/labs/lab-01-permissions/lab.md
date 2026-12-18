# Lab 1 — Permissions, umask and path containment

**3 hours · 27 hidden tests · pass 70**

Build `permissions.py`: read an `ls -l` mode string, convert it back, apply a umask, decide whether an identity may read, write or execute, and prove that a path stays inside a directory.

## Interface

```python
def mode_from_string(text) -> int
def mode_to_octal(mode) -> str
def apply_umask(base_mode, umask) -> int
def can_access(mode, need, uid, gid, groups, file_uid, file_gid) -> bool
def why_denied(mode, need, uid, gid, groups, file_uid, file_gid) -> str
def path_within(path, root) -> bool
```

## Rules

- `mode_from_string` accepts `rw-r--r--` and `-rw-r--r--`; a leading type character is skipped. It supports `s`, `S`, `t` and `T`. Anything else raises `ValueError`.
- `mode_to_octal` prints three digits below `0o1000` and four digits above it.
- `apply_umask` returns `base_mode & ~umask`.
- `can_access` uses the kernel order: if the uid owns the file, only the owner bits count; else if the gid matches or the file's group is in `groups`, only the group bits count; else only the other bits.
- `need` is `"r"`, `"w"` or `"x"`; anything else raises.
- `path_within` normalises `..` and rejects a sibling with the same prefix: `/srv/application` is not inside `/srv/app`.

## Why this lab exists

The rule that a file owned by you with empty owner bits is unreadable by you — even if the group bits allow it — is the single most misunderstood part of Linux permissions. Writing it as code removes the doubt for ever.

## Tests check

Both mode string forms, the setgid directory, the sticky bit, bad length and bad characters, octal formatting, umask application, the owner-versus-group trap, group membership including supplementary groups, the other fallback, bad `need`, the reason string, and four path containment cases.

:::checklist
- My code follows the owner → group → other order exactly.
- I convert between the string and the number in both directions.
- I fixed a permission problem without `777`.
:::
