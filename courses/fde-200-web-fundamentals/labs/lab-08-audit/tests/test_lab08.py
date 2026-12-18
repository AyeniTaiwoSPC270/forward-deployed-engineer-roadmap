"""Hidden tests for FDE-200 Lab 8 — audit.py.

Run from the lab directory:  python -m pytest tests/ -q
"""

import json
import os
import subprocess
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent.parent
SCRIPT = LAB / "submission" / "audit.py"
FIX = LAB / "fixtures"

GOOD = """<!doctype html>
<html lang="en">
<head><title>Invoices — Acme</title></head>
<body>
  <main id="main">
    <h1>Invoices</h1>
    <h2>Waiting</h2>
    <img src="/logo.png" alt="Acme">
    <img src="/line.png" alt="">
    <form action="/x" method="post">
      <label for="amount">Amount</label>
      <input id="amount" name="amount" type="number">
      <label for="note">Note</label>
      <textarea id="note" name="note"></textarea>
    </form>
    <a href="/m/1">Order #1042</a>
  </main>
</body>
</html>
"""


def run(*args):
    assert SCRIPT.is_file(), "expected submission/audit.py"
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run(
        [sys.executable, str(SCRIPT), *map(str, args)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        cwd=str(LAB),
        env=env,
    )


def audit(html, tmp_path, name="page.html"):
    path = tmp_path / name
    path.write_text(html, encoding="utf-8")
    proc = run(path)
    assert proc.returncode == 0, proc.stderr
    return json.loads(proc.stdout)


def rules(report):
    return [issue["rule"] for issue in report["issues"]]


def test_clean_page_has_no_issues(tmp_path):
    report = audit(GOOD, tmp_path)
    assert report["issues"] == []
    assert report["count"] == 0


def test_missing_lang(tmp_path):
    report = audit(GOOD.replace('<html lang="en">', "<html>"), tmp_path)
    assert "html-lang-missing" in rules(report)


def test_missing_title(tmp_path):
    report = audit(GOOD.replace("<title>Invoices — Acme</title>", ""), tmp_path)
    assert "title-missing" in rules(report)


def test_missing_main(tmp_path):
    report = audit(GOOD.replace("<main id=\"main\">", "<div>").replace("</main>", "</div>"), tmp_path)
    assert "main-missing" in rules(report)


def test_two_mains(tmp_path):
    report = audit(GOOD.replace("</main>", "</main><main></main>"), tmp_path)
    assert "main-multiple" in rules(report)


def test_two_h1s(tmp_path):
    report = audit(GOOD.replace("<h2>Waiting</h2>", "<h1>Again</h1>"), tmp_path)
    assert "h1-count" in rules(report)


def test_heading_skip(tmp_path):
    report = audit(GOOD.replace("<h2>Waiting</h2>", "<h3>Waiting</h3>"), tmp_path)
    details = [i["detail"] for i in report["issues"] if i["rule"] == "heading-skip"]
    assert "h1 -> h3" in details


def test_image_without_alt(tmp_path):
    report = audit(GOOD.replace('alt="Acme"', ""), tmp_path)
    issue = next(i for i in report["issues"] if i["rule"] == "img-missing-alt")
    assert issue["detail"] == "/logo.png"


def test_empty_alt_is_fine(tmp_path):
    report = audit(GOOD, tmp_path)
    assert "img-missing-alt" not in rules(report)


def test_input_without_label(tmp_path):
    html = GOOD.replace('<label for="amount">Amount</label>', "")
    report = audit(html, tmp_path)
    assert any(i["rule"] == "control-missing-label" and i["detail"] == "amount"
               for i in report["issues"])


def test_aria_label_satisfies_the_rule(tmp_path):
    html = GOOD.replace('<label for="amount">Amount</label>', "").replace(
        'id="amount" name="amount"', 'id="amount" name="amount" aria-label="Amount"')
    report = audit(html, tmp_path)
    assert "control-missing-label" not in rules(report)


def test_hidden_input_needs_no_label(tmp_path):
    html = GOOD.replace("</form>", '<input type="hidden" name="token"></form>')
    report = audit(html, tmp_path)
    assert "control-missing-label" not in rules(report)


def test_generic_link_text(tmp_path):
    report = audit(GOOD.replace("Order #1042", "Click here"), tmp_path)
    assert any(i["rule"] == "link-generic-text" for i in report["issues"])


def test_empty_link(tmp_path):
    report = audit(GOOD.replace("Order #1042", ""), tmp_path)
    assert any(i["rule"] == "link-empty" for i in report["issues"])


def test_issues_are_sorted(tmp_path):
    html = GOOD.replace('<html lang="en">', "<html>").replace("<title>Invoices — Acme</title>", "")
    report = audit(html, tmp_path)
    assert rules(report) == sorted(rules(report))


def test_contrast_pass(tmp_path):
    proc = run("contrast", "#767676", "#ffffff")
    assert proc.returncode == 0
    out = json.loads(proc.stdout)
    assert out["ratio"] == 4.54
    assert out["passes_normal"] is True


def test_contrast_fail(tmp_path):
    out = json.loads(run("contrast", "#777777", "#ffffff").stdout)
    assert out["passes_normal"] is False
    assert out["passes_large"] is True


def test_contrast_black_on_white(tmp_path):
    out = json.loads(run("contrast", "#000000", "#ffffff").stdout)
    assert out["ratio"] == 21.0


def test_bad_colour_is_65(tmp_path):
    assert run("contrast", "red", "#fff").returncode == 65


def test_contrast_missing_argument_is_64(tmp_path):
    assert run("contrast", "#000000").returncode == 64


def test_missing_file_is_65(tmp_path):
    assert run(tmp_path / "absent.html").returncode == 65


def test_usage_is_64():
    assert run().returncode == 64
