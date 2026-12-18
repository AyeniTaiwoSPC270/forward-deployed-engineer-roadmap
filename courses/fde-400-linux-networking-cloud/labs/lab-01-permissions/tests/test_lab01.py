import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import permissions  # noqa: E402


def test_mode_from_string_file():
    assert permissions.mode_from_string("rw-r--r--") == 0o644


def test_mode_from_string_with_type_char():
    assert permissions.mode_from_string("-rw-r--r--") == 0o644


def test_mode_from_string_directory():
    assert permissions.mode_from_string("drwxr-xr-x") == 0o755


def test_mode_from_string_secret():
    assert permissions.mode_from_string("-rw-------") == 0o600


def test_mode_from_string_setgid_directory():
    assert permissions.mode_from_string("drwxrwsr-x") == 0o2775


def test_mode_from_string_sticky():
    assert permissions.mode_from_string("drwxrwxrwt") == 0o1777


def test_mode_from_string_rejects_bad_length():
    with pytest.raises(ValueError):
        permissions.mode_from_string("rw-r--r")


def test_mode_from_string_rejects_nonsense():
    with pytest.raises(ValueError):
        permissions.mode_from_string("rwqrwqrwq")


def test_mode_to_octal_three_digits():
    assert permissions.mode_to_octal(0o644) == "644"


def test_mode_to_octal_four_digits_for_special():
    assert permissions.mode_to_octal(0o2775) == "2775"


def test_mode_to_octal_rejects_negative():
    with pytest.raises(ValueError):
        permissions.mode_to_octal(-1)


def test_apply_umask():
    assert permissions.apply_umask(0o666, 0o022) == 0o644


def test_apply_umask_private():
    assert permissions.apply_umask(0o777, 0o077) == 0o700


def test_owner_can_read():
    assert permissions.can_access(0o644, "r", 1001, 1001, [], 1001, 1001) is True


def test_owner_bits_decide_even_when_group_would_allow():
    # file owned by us but owner bits are empty: the group bits are never consulted
    assert permissions.can_access(0o070, "r", 1001, 1001, [1001], 1001, 1001) is False


def test_group_member_uses_group_bits():
    assert permissions.can_access(0o640, "r", 1002, 1002, [1002, 2000], 1001, 2000) is True


def test_group_member_denied_write():
    assert permissions.can_access(0o640, "w", 1002, 1002, [2000], 1001, 2000) is False


def test_other_fallback():
    assert permissions.can_access(0o604, "r", 1003, 1003, [], 1001, 1001) is True


def test_other_fallback_denied():
    assert permissions.can_access(0o600, "r", 1003, 1003, [], 1001, 1001) is False


def test_can_access_rejects_bad_need():
    with pytest.raises(ValueError):
        permissions.can_access(0o644, "z", 1001, 1001, [], 1001, 1001)


def test_why_denied_names_the_bits():
    assert "owner" in permissions.why_denied(0o000, "r", 1001, 1001, [], 1001, 1001)


def test_why_denied_allowed():
    assert "allowed" in permissions.why_denied(0o644, "r", 1001, 1001, [], 1001, 1001)


def test_path_within_true():
    assert permissions.path_within("/srv/app/data/db", "/srv/app") is True


def test_path_within_handles_dotdot():
    assert permissions.path_within("/srv/app/../etc/passwd", "/srv/app") is False


def test_path_within_sibling_prefix_is_not_inside():
    assert permissions.path_within("/srv/application", "/srv/app") is False


def test_path_within_root_allows_everything():
    assert permissions.path_within("/etc/hosts", "/") is True


def test_path_within_rejects_empty():
    with pytest.raises(ValueError):
        permissions.path_within("", "/srv")
