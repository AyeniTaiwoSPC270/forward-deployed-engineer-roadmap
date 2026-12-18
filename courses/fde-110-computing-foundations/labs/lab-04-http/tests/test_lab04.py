"""Hidden tests for FDE-110 Lab 4 — httpinspect.py.

Run from the lab directory:  python -m pytest tests/ -q
"""

import json
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "httpinspect.py"
FIXTURES = LAB / "fixtures"


def run(path, *args):
    return subprocess.run(
        [sys.executable, str(SCRIPT), str(path), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=str(LAB),
    )


def report(path):
    proc = run(path)
    assert proc.returncode in (0, 1), proc.stderr
    return proc, json.loads(proc.stdout)


def kinds(got):
    return [i["kind"] for i in got["issues"]]


def test_plain_response_is_clean():
    proc, got = report(FIXTURES / "plain.txt")
    assert got["version"] == "HTTP/1.1"
    assert got["status"] == 200
    assert got["reason"] == "OK"
    assert got["chunked"] is False
    assert got["content_length"] == 13
    assert got["body_bytes"] == 13
    assert got["issues"] == []
    assert proc.returncode == 0


def test_headers_are_lowercased_and_trimmed():
    _, got = report(FIXTURES / "plain.txt")
    assert got["headers"]["content-type"] == "text/html; charset=utf-8"
    assert got["headers"]["content-length"] == "13"


def test_chunked_body_is_decoded_and_trailers_ignored():
    _, got = report(FIXTURES / "chunked.txt")
    assert got["chunked"] is True
    assert got["body_bytes"] == 12
    assert got["issues"] == []


def test_chunked_with_content_length_is_flagged():
    proc, got = report(FIXTURES / "dirty.txt")
    assert "chunked_with_length" in kinds(got)
    assert got["body_bytes"] == 3
    assert proc.returncode == 1


def test_redirect_without_location_is_flagged():
    _, got = report(FIXTURES / "dirty.txt")
    assert "redirect_without_location" in kinds(got)


def test_duplicate_headers_are_joined_in_order():
    _, got = report(FIXTURES / "dirty.txt")
    assert got["headers"]["content-type"] == "text/plain, text/html, text/plain"


def test_binary_body_does_not_crash():
    proc, got = report(FIXTURES / "binary.txt")
    assert proc.returncode == 0, proc.stderr
    assert got["body_bytes"] == 4


def test_length_mismatch_detected(tmp_path):
    path = tmp_path / "short.txt"
    path.write_bytes(b"HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\nContent-Length: 10\r\n\r\nshort")
    _, got = report(path)
    assert "length_mismatch" in kinds(got)
    assert got["content_length"] == 10
    assert got["body_bytes"] == 5


def test_folded_header_is_reported(tmp_path):
    _, got = report(FIXTURES / "folded.txt")
    assert "obsolete_line_folding" in kinds(got)


def test_missing_content_type_and_no_headers(tmp_path):
    path = tmp_path / "bare.txt"
    path.write_bytes(b"HTTP/1.1 204 No Content\r\n\r\n")
    _, got = report(path)
    assert "missing_content_type" in kinds(got)
    assert "no_headers" in kinds(got)
    assert got["status"] == 204


def test_bad_chunk_size(tmp_path):
    path = tmp_path / "badchunk.txt"
    path.write_bytes(
        b"HTTP/1.1 200 OK\r\nTransfer-Encoding: chunked\r\nContent-Type: text/plain\r\n\r\nzz\r\nnope\r\n"
    )
    proc, got = report(path)
    assert "bad_chunk" in kinds(got)
    assert proc.returncode == 1


def test_issues_are_sorted_by_kind():
    _, got = report(FIXTURES / "dirty.txt")
    assert kinds(got) == sorted(kinds(got))


def test_lf_only_response_is_accepted(tmp_path):
    path = tmp_path / "lf.txt"
    path.write_bytes(b"HTTP/1.1 200 OK\nContent-Type: text/plain\nContent-Length: 2\n\nhi")
    proc, got = report(path)
    assert proc.returncode == 0
    assert got["body_bytes"] == 2


def test_bad_status_line_exits_65(tmp_path):
    path = tmp_path / "nothttp.txt"
    path.write_bytes(b"HELLO 200 OK\r\n\r\n")
    proc = run(path)
    assert proc.returncode == 65
    assert proc.stdout == ""


def test_missing_file_and_argument_exit_codes(tmp_path):
    assert run(tmp_path / "absent.txt").returncode == 66
    proc = subprocess.run(
        [sys.executable, str(SCRIPT)], capture_output=True, text=True, encoding="utf-8"
    )
    assert proc.returncode == 64
    assert proc.stdout == ""
