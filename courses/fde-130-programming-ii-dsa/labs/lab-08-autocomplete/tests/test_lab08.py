"""Hidden tests for FDE-130 Lab 8 — autocomplete.py.

Run from the lab directory:  python -m pytest tests/ -q
"""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "autocomplete.py"
FIX = LAB / "fixtures"


def run(*args):
    assert SCRIPT.is_file(), "expected submission/autocomplete.py"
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


def words_file(tmp_path, *lines):
    path = tmp_path / "words.txt"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def matches(out):
    return [m["word"] for m in out["matches"]]


# --- suggest ----------------------------------------------------------------

def test_suggest_filters_by_prefix():
    out = result("suggest", "rou", FIX / "words.txt")
    assert matches(out) == ["route", "router", "routing"]


def test_suggest_ranks_by_count_then_word(tmp_path):
    path = words_file(tmp_path, "beta 5", "boon 5", "bet 9", "b 1")
    assert matches(result("suggest", "b", path)) == ["bet", "beta", "boon", "b"]


def test_suggest_respects_limit():
    assert matches(result("suggest", "c", FIX / "words.txt", "--limit", "1")) == ["cache"]
    assert len(result("suggest", "c", FIX / "words.txt", "--limit", "2")["matches"]) == 2


def test_suggest_empty_prefix_returns_top_words():
    out = result("suggest", "", FIX / "words.txt", "--limit", "3")
    assert matches(out) == ["route", "router", "cache"]


def test_suggest_no_match_is_empty_list():
    out = result("suggest", "zzz", FIX / "words.txt")
    assert out["matches"] == []
    assert out["query"] == "zzz"


def test_suggest_is_case_insensitive():
    assert matches(result("suggest", "ROU", FIX / "words.txt")) == [
        "route", "router", "routing"]


def test_suggest_word_can_be_a_prefix_of_another():
    assert "route" in matches(result("suggest", "route", FIX / "words.txt"))
    assert "router" in matches(result("suggest", "route", FIX / "words.txt"))


def test_duplicate_lines_are_summed():
    out = result("suggest", "router", FIX / "words.txt")
    assert out["matches"] == [{"word": "router", "count": 45}]


# --- correct ----------------------------------------------------------------

def test_correct_exact_word_has_distance_zero():
    out = result("correct", "route", FIX / "words.txt")
    assert out["matches"][0] == {"word": "route", "count": 55, "distance": 0}


def test_correct_ranks_by_distance_then_count():
    out = result("correct", "routr", FIX / "words.txt")
    assert [(m["word"], m["distance"]) for m in out["matches"]] == [
        ("route", 1), ("router", 1)]


def test_correct_alphabetical_tie_break(tmp_path):
    path = words_file(tmp_path, "abd 5", "abc 5", "abf 5")
    out = result("correct", "abx", path, "--max-distance", "1")
    assert [m["word"] for m in out["matches"]] == ["abc", "abd", "abf"]


def test_correct_max_distance_zero_only_exact(tmp_path):
    path = words_file(tmp_path, "cache 3", "cach 1")
    out = result("correct", "cach", path, "--max-distance", "0")
    assert [m["word"] for m in out["matches"]] == ["cach"]


def test_correct_max_distance_one():
    out = result("correct", "gatewy", FIX / "words.txt", "--max-distance", "1")
    assert [m["word"] for m in out["matches"]] == ["gateway"]


def test_correct_three_edits_needs_the_wider_bound():
    assert result("correct", "ctah", FIX / "words.txt", "--max-distance", "2")["matches"] == []
    out = result("correct", "ctah", FIX / "words.txt", "--max-distance", "3")
    assert [(m["word"], m["distance"]) for m in out["matches"]] == [("cache", 3)]


def test_correct_respects_limit():
    out = result("correct", "cach", FIX / "words.txt", "--limit", "1")
    assert len(out["matches"]) == 1


def test_correct_reports_query_and_bounds():
    out = result("correct", "routr", FIX / "words.txt", "--limit", "3",
                 "--max-distance", "1")
    assert out["query"] == "routr"
    assert out["limit"] == 3
    assert out["max_distance"] == 1
    assert all(m["distance"] <= 1 for m in out["matches"])


def test_correct_no_candidates():
    out = result("correct", "qqqqqqqq", FIX / "words.txt", "--max-distance", "0")
    assert out["matches"] == []


# --- bench ------------------------------------------------------------------

def test_bench_small_counts():
    assert result("bench", FIX / "small.txt") == {
        "words": 2, "nodes": 3, "max_depth": 3, "prefixes_indexed": 3}


def test_bench_empty_file(tmp_path):
    path = tmp_path / "empty.txt"
    path.write_text("# nothing\n", encoding="utf-8")
    assert result("bench", path) == {
        "words": 0, "nodes": 0, "max_depth": 0, "prefixes_indexed": 0}


def test_bench_counts_shared_prefixes_once(tmp_path):
    path = words_file(tmp_path, "car 1", "cart 1", "carbon 1")
    out = result("bench", path)
    assert out["words"] == 3
    assert out["nodes"] == 7          # c, a, r, t, b, o, n
    assert out["max_depth"] == 6


# --- errors -----------------------------------------------------------------

@pytest.mark.parametrize("line", ["word 0", "word -2", "word abc", "a b c"])
def test_malformed_line_exits_71(tmp_path, line):
    path = tmp_path / "words.txt"
    path.write_text(f"ok 1\n{line}\n", encoding="utf-8")
    proc = run("suggest", "o", path)
    assert proc.returncode == 71
    assert proc.stdout == ""
    assert "line 2" in proc.stderr


def test_missing_file_exits_65(tmp_path):
    for args in (("suggest", "a", tmp_path / "nope.txt"),
                 ("correct", "a", tmp_path / "nope.txt"),
                 ("bench", tmp_path / "nope.txt")):
        proc = run(*args)
        assert proc.returncode == 65
        assert proc.stdout == ""


@pytest.mark.parametrize("flag,value", [("--limit", "0"), ("--limit", "-1"),
                                        ("--limit", "five"), ("--max-distance", "-1"),
                                        ("--max-distance", "two")])
def test_bad_options_exit_65(flag, value):
    command = "suggest" if flag == "--limit" else "correct"
    proc = run(command, "x", FIX / "words.txt", flag, value)
    assert proc.returncode == 65
    assert proc.stdout == ""


def test_missing_arguments_exit_2():
    assert run().returncode == 2
    assert run("suggest").returncode == 2
    assert run("correct", "x").returncode == 2


# --- scale ------------------------------------------------------------------

def test_large_catalogue_suggest():
    prefix = (FIX / "large.txt").read_text(encoding="utf-8").splitlines()[0].split()[0][:4]
    out = result("suggest", prefix, FIX / "large.txt", "--limit", "10")
    assert len(out["matches"]) == 10
    counts = [m["count"] for m in out["matches"]]
    assert counts == sorted(counts, reverse=True)


def test_large_catalogue_corrects_a_real_typo():
    first = (FIX / "large.txt").read_text(encoding="utf-8").splitlines()[0].split()[0]
    typo = first[:2] + "x" + first[3:] if len(first) > 4 else first + "x"
    out = result("correct", typo, FIX / "large.txt", "--limit", "5")
    assert any(m["distance"] <= 1 for m in out["matches"])


def test_large_catalogue_bench():
    out = result("bench", FIX / "large.txt")
    assert out["words"] == 50_000
    assert out["max_depth"] >= 6
    assert out["nodes"] >= out["words"]
