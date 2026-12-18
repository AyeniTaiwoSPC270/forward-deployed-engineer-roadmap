"""permissions.py — read a mode string, apply a umask, decide access."""

from __future__ import annotations

import posixpath

_RWX = {"r": 4, "w": 2, "x": 1}
_SLOTS = (6, 6, 6, 3, 3, 3, 0, 0, 0)


def mode_from_string(text: str) -> int:
    """Convert 'rw-r--r--' or '-rw-r--r--' to 0o644."""
    if not isinstance(text, str):
        raise ValueError("text must be a string")
    body = text[1:] if len(text) == 10 else text
    if len(body) != 9:
        raise ValueError("mode string must be 9 characters, or 10 with a type character")
    mode = 0
    for index, char in enumerate(body):
        slot = _SLOTS[index]
        position = index % 3
        if char == "r" and position == 0:
            mode |= _RWX[char] << slot
        elif char == "w" and position == 1:
            mode |= _RWX[char] << slot
        elif char == "x" and position == 2:
            mode |= _RWX[char] << slot
        elif char == "-":
            continue
        elif char in "sS" and index in (2, 5):
            mode |= 0o4000 if index == 2 else 0o2000
            if char == "s":
                mode |= 1 << slot
        elif char in "tT" and index == 8:
            mode |= 0o1000
            if char == "t":
                mode |= 1
        else:
            raise ValueError(f"invalid permission character {char!r} at position {index}")
    return mode


def mode_to_octal(mode: int) -> str:
    if isinstance(mode, bool) or not isinstance(mode, int) or mode < 0:
        raise ValueError("mode must be a non-negative integer")
    if mode > 0o7777:
        raise ValueError("mode must be at most 0o7777")
    return f"{mode:04o}" if mode > 0o777 else f"{mode:03o}"


def apply_umask(base_mode: int, umask: int) -> int:
    for value, name in ((base_mode, "base_mode"), (umask, "umask")):
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError(f"{name} must be a non-negative integer")
    return base_mode & ~umask


def _slot(uid: int, gid: int, groups, file_uid: int, file_gid: int) -> tuple[int, str]:
    if uid == file_uid:
        return 6, "owner"
    if gid == file_gid or file_gid in groups:
        return 3, "group"
    return 0, "other"


def can_access(mode: int, need: str, uid: int, gid: int, groups, file_uid: int, file_gid: int) -> bool:
    if need not in ("r", "w", "x"):
        raise ValueError("need must be 'r', 'w' or 'x'")
    if isinstance(mode, bool) or not isinstance(mode, int) or mode < 0:
        raise ValueError("mode must be a non-negative integer")
    if isinstance(uid, bool) or not isinstance(uid, int):
        raise ValueError("uid must be an integer")
    if isinstance(gid, bool) or not isinstance(gid, int):
        raise ValueError("gid must be an integer")
    if isinstance(file_uid, bool) or not isinstance(file_uid, int):
        raise ValueError("file_uid must be an integer")
    if isinstance(file_gid, bool) or not isinstance(file_gid, int):
        raise ValueError("file_gid must be an integer")
    if groups is None:
        raise ValueError("groups must be a list of integers")
    shift, _ = _slot(uid, gid, list(groups), file_uid, file_gid)
    return bool((mode >> shift) & _RWX[need])


def why_denied(mode: int, need: str, uid: int, gid: int, groups, file_uid: int, file_gid: int) -> str:
    shift, which = _slot(uid, gid, list(groups), file_uid, file_gid)
    if (mode >> shift) & _RWX[need]:
        return f"allowed by {which} bits"
    return f"{which} bits lack {need}"


def path_within(path: str, root: str) -> bool:
    if not isinstance(path, str) or not isinstance(root, str):
        raise ValueError("path and root must be strings")
    if not path or not root:
        raise ValueError("path and root must be non-empty")
    norm_root = posixpath.normpath(root)
    norm_path = posixpath.normpath(path)
    if norm_root == "/":
        return norm_path.startswith("/")
    return norm_path == norm_root or norm_path.startswith(norm_root + "/")
