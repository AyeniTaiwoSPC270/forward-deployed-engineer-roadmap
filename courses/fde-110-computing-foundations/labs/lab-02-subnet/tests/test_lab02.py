"""Hidden tests for FDE-110 Lab 2 — subnet.py.

Run from the lab directory:  python -m pytest tests/ -q
"""

import json
import subprocess
import sys
from pathlib import Path

import pytest

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "subnet.py"


def run(*args):
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=str(LAB),
    )


def out(*args):
    proc = run(*args)
    assert proc.returncode == 0, proc.stderr
    return json.loads(proc.stdout)


def test_no_ipaddress_module():
    assert SCRIPT.is_file(), "expected submission/subnet.py"
    text = SCRIPT.read_text(encoding="utf-8")
    assert "import ipaddress" not in text
    assert "from ipaddress" not in text


def test_slash_26_full_arithmetic():
    got = out("10.20.30.45/26")
    assert got["cidr"] == "10.20.30.45/26"
    assert got["prefix"] == 26
    assert got["network"] == "10.20.30.0"
    assert got["broadcast"] == "10.20.30.63"
    assert got["netmask"] == "255.255.255.192"
    assert got["total_addresses"] == 64
    assert got["usable_hosts"] == 62
    assert got["first_host"] == "10.20.30.1"
    assert got["last_host"] == "10.20.30.62"


def test_slash_24_boundaries_are_the_classic_question():
    got = out("192.168.1.77/24")
    assert got["network"] == "192.168.1.0"
    assert got["broadcast"] == "192.168.1.255"
    assert got["first_host"] == "192.168.1.1"
    assert got["last_host"] == "192.168.1.254"
    assert got["usable_hosts"] == 254


def test_membership_ignores_host_bits():
    got = out("192.168.10.130/26", "192.168.10.200", "192.168.10.191", "192.168.10.192")
    assert got["network"] == "192.168.10.128"
    assert got["contains"] == {
        "192.168.10.191": True,
        "192.168.10.192": False,
        "192.168.10.200": False,
    }
    assert list(got["contains"]) == sorted(got["contains"])


def test_contains_absent_without_ips():
    got = out("10.0.0.0/8")
    assert "contains" not in got


def test_slash_31_is_point_to_point():
    got = out("10.0.0.4/31")
    assert got["network"] == "10.0.0.4"
    assert got["broadcast"] == "10.0.0.5"
    assert got["total_addresses"] == 2
    assert got["usable_hosts"] == 2
    assert got["first_host"] == "10.0.0.4"
    assert got["last_host"] == "10.0.0.5"


def test_slash_32_is_a_single_host():
    got = out("203.0.113.7/32")
    assert got["network"] == "203.0.113.7"
    assert got["broadcast"] == "203.0.113.7"
    assert got["total_addresses"] == 1
    assert got["usable_hosts"] == 1
    assert got["first_host"] == "203.0.113.7"


def test_slash_0_does_not_overflow():
    got = out("0.0.0.0/0")
    assert got["netmask"] == "0.0.0.0"
    assert got["broadcast"] == "255.255.255.255"
    assert got["total_addresses"] == 4294967296
    assert got["usable_hosts"] == 4294967294


def test_padded_prefix_is_accepted():
    got = out("10.0.0.1/032")
    assert got["cidr"] == "10.0.0.1/032"
    assert got["prefix"] == 32
    assert got["network"] == "10.0.0.1"


@pytest.mark.parametrize(
    "bad",
    [
        "10.0.0.1",
        "10.0.0.1/33",
        "10.0.0.1/x",
        "10.0.0.1.2/24",
        "10.0.0.256/24",
        "10.0.0/24",
        "::1/128",
        "10.0.0.1/-1",
        "10.0.0.1/24/8",
    ],
)
def test_bad_cidr_exits_65(bad):
    proc = run(bad)
    assert proc.returncode == 65, f"{bad!r} should be rejected"
    assert proc.stdout == ""
    assert proc.stderr.strip()


def test_bad_membership_ip_exits_65():
    proc = run("10.0.0.0/8", "10.0.0.300")
    assert proc.returncode == 65
    assert proc.stdout == ""


def test_missing_argument_exits_65():
    proc = run()
    assert proc.returncode == 65
    assert proc.stdout == ""


def test_output_is_one_line_of_json():
    proc = run("172.16.0.0/12", "172.16.5.4")
    assert proc.stdout.count("\n") == 1
    assert proc.stdout.startswith("{") and proc.stdout.strip().endswith("}")
