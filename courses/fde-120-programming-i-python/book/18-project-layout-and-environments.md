# Project layout, virtual environments, and dependencies

> A program that only runs on your laptop is not finished. Half of "it works on my machine" is layout, and the other half is dependencies.

This chapter is the one that makes the rest of your work portable. It is short, and it prevents the most exhausting class of bug: the environment.

## The layout that scales from one script to forty

```
logreport/
├── pyproject.toml
├── README.md
├── .gitignore
├── src/
│   └── logreport/
│       ├── __init__.py
│       ├── cli.py
│       ├── parser.py
│       ├── report.py
│       └── store.py
├── tests/
│   ├── test_parser.py
│   ├── test_report.py
│   └── fixtures/
│       └── sample.log
└── data/
    └── .gitkeep
```

Why each part exists:

- **`pyproject.toml`** — one file that names the project, its dependencies, its Python version and its tools. Modern Python uses it instead of `setup.py`.
- **`src/`** — prevents the worst import bug: importing the working directory's copy of your package instead of the installed one. It also makes "what ships" obvious.
- **`tests/` beside `src/`, not inside it** — tests are not part of the package. Keeping them outside means no test module can be imported by accident in production.
- **`data/` with `.gitkeep`** — the directory exists in the repo, the data does not.
- **`.gitignore`** — `.venv/`, `__pycache__/`, `*.pyc`, `.pytest_cache/`, `build/`, `dist/`, `*.egg-info/`, and `.env`.

For a single-file script, the layout collapses to `script.py`, `README.md`, `tests/`. The point is not the tree; it is that there is exactly one obvious place for each kind of thing.

## Virtual environments, properly

A virtual environment is a directory holding a Python interpreter and a private `site-packages`. It exists so that project A's `requests 2.28` cannot break project B's `requests 2.32`.

```bash
cd ~/code/logreport
python -m venv .venv
```

Activate it:

```bash
# macOS and Linux
source .venv/bin/activate
# Windows, Git Bash
source .venv/Scripts/activate
# Windows, cmd
.venv\Scripts\activate.bat
```

Your prompt changes. `which python` should now point inside `.venv`. If it does not, you are installing into the system interpreter and the isolation is a fiction — check before you debug anything else.

```bash
python -m pip install --upgrade pip
python -m pip install pytest
python -m pip freeze > requirements.txt    # only if you are not using pyproject
```

Deactivate with `deactivate`. Never commit `.venv`; it is machine-specific and can be gigabytes.

Rules that save hours:

1. One environment per project, created inside the project.
2. Always `python -m pip`, never bare `pip` — it guarantees the pip belonging to *that* interpreter.
3. If imports fail immediately after activating, run `python -c "import sys; print(sys.executable)"` before changing code.
4. Jupyter or an IDE may be using a different interpreter than your terminal. That mismatch is the usual cause of "it works in the terminal".

## `pyproject.toml` in twenty lines

```toml
[project]
name = "logreport"
version = "0.1.0"
description = "Summarise a log file into a report"
requires-python = ">=3.11"
dependencies = [
  "pytest>=8",
]

[project.scripts]
logreport = "logreport.cli:main"

[build-system]
requires = ["setuptools>=68"]
build-backend = "setuptools.build_meta"

[tool.pytest.ini_options]
testpaths = ["tests"]
```

Install your own project in editable mode while developing:

```bash
python -m pip install -e .
```

Now `import logreport` works from anywhere in the environment, `logreport` is a real command on your PATH, and changes to the source take effect without reinstalling. Editable installs are how you test a CLI the way a user will run it.

`[project.scripts]` is worth ten minutes of study: it turns `python src/logreport/cli.py` into `logreport`, which means the README can say `logreport --help` and the tests can invoke the real entry point.

## Dependencies: pin, isolate, minimise

- **Pin what you depend on.** `pytest>=8,<9` is honest; `pytest` alone means a future release can break a finished project. For applications, pin exactly (`==`). For libraries, use compatible ranges.
- **Minimise.** Every dependency is code you did not read, running with your permissions. This programme's Python work uses the standard library plus pytest for exactly this reason.
- **Separate dev from runtime.** pytest is not needed by a user running your CLI. In `pyproject.toml`: `[project.optional-dependencies] dev = ["pytest>=8"]`, installed with `python -m pip install -e ".[dev]"`.
- **Never install with `sudo`.** If pip wants root, your environment is wrong.

```bash
python -m pip list                      # what is actually installed
python -m pip show pytest               # version, location
python -m pip check                     # inconsistent requirements
```

Those three commands answer 90% of "why is this importing".

## Paths: the bug that only appears on the customer's machine

```python
# fragile: depends on the current working directory
rows = open("data/sales.csv").read()

# fragile: breaks on Windows backslashes and on any other OS
rows = open("C:\\Users\\me\\project\\data\\sales.csv").read()

# portable: relative to the module, not the caller
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data" / "sales.csv"
```

Three rules:

1. Build paths with `pathlib`, not string concatenation. `/` works on every platform.
2. Resolve fixture and data paths relative to `__file__`, or pass them in as arguments. A tool that must be run from one directory is a tool that breaks in cron.
3. Accept paths from the command line, and let the caller decide. Tests then pass `tmp_path` and never touch your repository.

```python
def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("logfile", type=Path)
    parser.add_argument("--out", type=Path, default=Path("report.md"))
    args = parser.parse_args(argv)
    ...
```

`argparse` with `type=Path` gives you a `Path` object, a `--help` line, and usage errors for free. It is the standard-library answer and it is enough for almost every tool you will write in this programme.

## Reading files without surprises

```python
from pathlib import Path

text = Path("sample.log").read_text(encoding="utf-8", errors="replace")
Path("out.md").write_text(report, encoding="utf-8")
```

`errors="replace"` keeps you going on a file with one bad byte, at the cost of a `�` in the output. For a log, that is usually right; for a data file you intend to re-import, it is not — fail loudly there instead. Decide per file, and write the decision in a comment.

Always write with `encoding="utf-8"` explicitly. The default is platform-dependent, and "works on Linux, mojibake on Windows" is a classic.

## Making it runnable anywhere

```python
# src/logreport/cli.py
import sys

def main(argv: list[str] | None = None) -> int:
    ...
    return 0

if __name__ == "__main__":
    sys.exit(main())
```

- Returning an `int` instead of calling `sys.exit` inside the logic makes the CLI testable: `assert main(["--help"]) == 0`.
- `argv=None` means "read `sys.argv`", but lets tests pass a list.
- `sys.exit(main())` is the only place the process exits.

## The README a stranger needs

Six headings, in this order:

1. **What it does** — one sentence, with the input and the output.
2. **Install** — the exact commands, including `python -m venv`.
3. **Use** — one copy-pasteable example with real-looking data.
4. **Example output** — the first ten lines of a real run.
5. **Tests** — `python -m pytest`.
6. **Limitations** — what it does not handle. This section is what makes people trust the rest.

If a stranger on a different OS can follow those six sections without asking a question, the project is portable. That is the standard, and it is achievable in an afternoon.

:::practice "Make logreport installable"
Take the capstone from the last chapter and restructure it:

1. move the package to `src/logreport/` with `cli.py`, `parser.py`, `report.py`;
2. add a `pyproject.toml` with `[project.scripts]` and a `dev` extra for pytest;
3. create a fresh `.venv`, `pip install -e ".[dev]"`, and run `logreport --help` from a directory that is *not* the project;
4. make the tests pass paths via `tmp_path` so no test writes into the repo;
5. write the six-section README and confirm each command works from a clean shell.

Record the two commands a stranger needs. Then delete `.venv` and do it once more from scratch: the second time is the real test.
:::

## What good looks like

Good Python projects have a `src/` layout, a `pyproject.toml` that declares the Python version and dependencies, a virtual environment that is never committed, paths built with `pathlib` relative to `__file__` or passed in, an entry point that returns an exit code, and a README a stranger can follow on a machine that is not yours.

:::resources
WATCH | Project layout, virtual environments, and dependencies — lecture (search: python programming) | https://www.youtube.com/results?search_query=python+programming+project+layout+virtual+environments+dependencies | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
