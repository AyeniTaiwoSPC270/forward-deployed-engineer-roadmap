"""Hidden tests for FDE-140 Lab 5 — modular.py.

Run from the lab directory:  python -m pytest tests/ -q
"""

import json
import math
import os
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "modular.py"
FIX = LAB / "fixtures"


def run(*args):
    assert SCRIPT.is_file(), "expected submission/modular.py"
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=str(LAB),
        env=env,
    )


def result(*args):
    proc = run(*args)
    assert proc.returncode == 0, proc.stderr
    return json.loads(proc.stdout)


def write(tmp_path, payload, name="input.json"):
    path = tmp_path / name
    path.write_text(json.dumps(payload), encoding="utf-8")
    return path


# --- powers -----------------------------------------------------------------

def test_mod_pow_rsa_example():
    assert result("pow", FIX / "rsa_pow.json")["value"] == 2790


def test_mod_pow_zero_exponent(tmp_path):
    path = write(tmp_path, {"base": 7, "exponent": 0, "modulus": 13})
    assert result("pow", path)["value"] == 1


def test_mod_pow_huge_exponent(tmp_path):
    path = write(tmp_path, {"base": 2, "exponent": 10 ** 18, "modulus": 1000000007})
    assert result("pow", path)["value"] == pow(2, 10 ** 18, 10 ** 9 + 7)


def test_mod_pow_negative_base_is_normalised(tmp_path):
    path = write(tmp_path, {"base": -3, "exponent": 3, "modulus": 7})
    out = result("pow", path)
    assert out["value"] == pow(-3, 3, 7)
    assert out["base"] == 4


def test_mod_pow_modulus_one_is_zero(tmp_path):
    path = write(tmp_path, {"base": 5, "exponent": 9, "modulus": 1})
    assert result("pow", path)["value"] == 0


def test_negative_exponent_is_65(tmp_path):
    path = write(tmp_path, {"base": 2, "exponent": -1, "modulus": 7})
    assert run("pow", path).returncode == 65


# --- inverses ---------------------------------------------------------------

def test_inverse_17_mod_101():
    out = result("inverse", FIX / "inverse.json")
    assert out["value"] == 6
    assert (17 * out["value"]) % 101 == 1


def test_inverse_of_1(tmp_path):
    path = write(tmp_path, {"a": 1, "m": 97})
    assert result("inverse", path)["value"] == 1


def test_no_inverse_is_71(tmp_path):
    path = write(tmp_path, {"a": 6, "m": 12})
    proc = run("inverse", path)
    assert proc.returncode == 71
    assert "no inverse" in proc.stderr


def test_inverse_handles_large_values(tmp_path):
    path = write(tmp_path, {"a": 123456789, "m": 1000000007})
    out = result("inverse", path)
    assert (123456789 * out["value"]) % 1000000007 == 1


def test_modulus_one_is_65(tmp_path):
    path = write(tmp_path, {"a": 3, "m": 1})
    assert run("inverse", path).returncode == 65


# --- gcd and egcd -----------------------------------------------------------

def test_gcd_and_lcm():
    out = result("gcd", FIX / "gcd.json")
    assert out["gcd"] == 12
    assert out["lcm"] == 180


def test_gcd_with_zero(tmp_path):
    path = write(tmp_path, {"a": 0, "b": 9})
    out = result("gcd", path)
    assert out["gcd"] == 9
    assert out["lcm"] == 0


def test_gcd_with_negatives(tmp_path):
    path = write(tmp_path, {"a": -18, "b": 12})
    assert result("gcd", path)["gcd"] == 6


def test_egcd_identity():
    out = result("egcd", FIX / "egcd.json")
    assert out["gcd"] == 2
    assert 240 * out["x"] + 46 * out["y"] == 2


def test_egcd_reports_its_check():
    out = result("egcd", FIX / "egcd.json")
    assert out["check"] == out["gcd"] == 2


def test_egcd_of_zero_and_zero(tmp_path):
    path = write(tmp_path, {"a": 0, "b": 0})
    out = result("egcd", path)
    assert out["gcd"] == 0


# --- CRT --------------------------------------------------------------------

def test_crt_textbook_system():
    out = result("crt", FIX / "crt.json")
    assert out["solution"] == 23
    assert out["modulus"] == 105


def test_crt_single_congruence(tmp_path):
    path = write(tmp_path, {"congruences": [[4, 7]]})
    out = result("crt", path)
    assert out["solution"] == 4
    assert out["modulus"] == 7


def test_crt_non_coprime_consistent(tmp_path):
    path = write(tmp_path, {"congruences": [[1, 4], [3, 6]]})
    out = result("crt", path)
    assert out["solution"] % 4 == 1
    assert out["solution"] % 6 == 3
    assert out["modulus"] == 12


def test_crt_inconsistent_is_71(tmp_path):
    path = write(tmp_path, {"congruences": [[1, 4], [2, 6]]})
    proc = run("crt", path)
    assert proc.returncode == 71
    assert "inconsistent" in proc.stderr


def test_crt_negative_remainder_is_normalised(tmp_path):
    path = write(tmp_path, {"congruences": [[-1, 5], [2, 7]]})
    out = result("crt", path)
    assert out["solution"] == 9
    assert out["modulus"] == 35


# --- RSA --------------------------------------------------------------------

def test_rsa_round_trip():
    out = result("rsa", FIX / "rsa.json")
    assert out["n"] == 3233
    assert out["phi"] == 3120
    assert out["d"] == 2753
    assert out["ciphertext"] == 2790
    assert out["decrypted"] == 65
    assert out["valid"] is True


def test_rsa_other_message(tmp_path):
    path = write(tmp_path, {"p": 61, "q": 53, "e": 17, "message": 123})
    out = result("rsa", path)
    assert out["decrypted"] == 123


def test_rsa_message_zero_and_one(tmp_path):
    for message in (0, 1):
        path = write(tmp_path, {"p": 61, "q": 53, "e": 17, "message": message},
                     f"m{message}.json")
        assert result("rsa", path)["decrypted"] == message


def test_rsa_non_prime_is_65(tmp_path):
    path = write(tmp_path, {"p": 60, "q": 53, "e": 17, "message": 5})
    assert run("rsa", path).returncode == 65


def test_rsa_equal_primes_is_65(tmp_path):
    path = write(tmp_path, {"p": 61, "q": 61, "e": 17, "message": 5})
    assert run("rsa", path).returncode == 65


def test_rsa_bad_exponent_is_65(tmp_path):
    path = write(tmp_path, {"p": 61, "q": 53, "e": 20, "message": 5})
    assert run("rsa", path).returncode == 65


def test_rsa_message_out_of_range_is_65(tmp_path):
    path = write(tmp_path, {"p": 61, "q": 53, "e": 17, "message": 3233})
    assert run("rsa", path).returncode == 65


# --- errors -----------------------------------------------------------------

def test_unknown_operation_is_70():
    assert run("encrypt", FIX / "rsa.json").returncode == 70


def test_usage_is_64():
    assert run().returncode == 64


def test_non_integer_is_65(tmp_path):
    path = write(tmp_path, {"base": "2", "exponent": 3, "modulus": 7})
    assert run("pow", path).returncode == 65


def test_error_keeps_stdout_clean(tmp_path):
    path = write(tmp_path, {"a": 6, "m": 12})
    proc = run("inverse", path)
    assert proc.returncode == 71
    assert proc.stdout.strip() == ""
    assert proc.stderr.startswith("error:")
