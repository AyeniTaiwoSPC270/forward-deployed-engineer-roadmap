import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import readme  # noqa: E402

GOOD = """# Widget Service

Run the service locally.

## Install

```bash
$ pip install -r requirements.txt
```

## Run

```bash
$ make run
```

## Test

```bash
$ pytest
```
"""


def test_headings_levels_and_text():
    md = "# Title\n\n## Install\n"
    assert readme.headings(md) == [(1, "Title"), (2, "Install")]


def test_headings_ignores_hash_inside_fence():
    md = "```\n# not a heading\n```\n## Real\n"
    assert readme.headings(md) == [(2, "Real")]


def test_sections_bodies():
    md = "## Install\nDo this.\n## Run\nDo that.\n"
    found = readme.sections(md)
    assert found["install"] == "Do this."
    assert found["run"] == "Do that."


def test_sections_last_runs_to_end():
    assert readme.sections("## A\nbody")["a"] == "body"


def test_code_blocks_language_and_content():
    blocks = readme.code_blocks(GOOD)
    assert blocks[0]["lang"] == "bash"
    assert "pip install" in blocks[0]["code"]
    assert all(block["closed"] for block in blocks)


def test_unclosed_code_block_detected():
    blocks = readme.code_blocks("```bash\nmake run\n")
    assert blocks[0]["closed"] is False


def test_links():
    md = "See [the docs](docs/guide.md) and [site](https://example.com)."
    assert readme.links(md) == [("the docs", "docs/guide.md"), ("site", "https://example.com")]


def test_has_section_case_insensitive():
    assert readme.has_section(GOOD, "install") is True
    assert readme.has_section(GOOD, "INSTALL") is True


def test_has_section_missing():
    assert readme.has_section(GOOD, "deploy") is False


def test_has_section_rejects_empty_name():
    with pytest.raises(ValueError):
        readme.has_section(GOOD, "")


def test_todo_markers():
    assert readme.todo_markers("Ship it. TODO: add auth. FIXME later.") == ["TODO", "FIXME"]


def test_bare_commands():
    md = "```bash\npip install x\n# comment\n$ make run\n```"
    assert readme.commands_without_prompt(md) == ["pip install x"]


def test_bare_commands_ignores_non_shell_blocks():
    md = "```python\nimport os\n```"
    assert readme.commands_without_prompt(md) == []


def test_audit_good_readme():
    result = readme.audit(GOOD)
    assert result["ok"] is True
    assert result["missing_sections"] == []
    assert result["bare_commands"] == []


def test_audit_missing_sections():
    result = readme.audit("# Thing\n\nSome words.\n")
    assert result["missing_sections"] == ["install", "run", "test"]
    assert result["ok"] is False


def test_audit_counts_unclosed_blocks():
    result = readme.audit("## Install\n```bash\nmake\n")
    assert result["unclosed_code_blocks"] == 1


def test_audit_relative_links():
    result = readme.audit(GOOD + "\n[runbook](docs/run.md)\n")
    assert result["relative_links"] == ["docs/run.md"]


def test_audit_rejects_non_string():
    with pytest.raises(ValueError):
        readme.audit(None)
