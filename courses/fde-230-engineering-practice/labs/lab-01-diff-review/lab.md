# Lab 1 — The diff reviewer

**5 hours · 26 hidden tests · pass 70**

## Goal

Build `review.py`, the scanner you would run before requesting review: it reads a unified diff and reports the six things a human reviewer reliably misses — secrets, debug output, unresolved markers, broad exception handlers, source changes without test changes, and diffs too large to review properly.

It is a CLI because it must work on a diff produced by `git diff`, in CI, with no editor.

## Required interface

```
python review.py change.diff
```

- stdout: one JSON object, indented, UTF-8.
- exit 0 when nothing blocks, 1 when a blocking finding exists, 2 when the input is unusable.
- On exit 2, stdout is exactly `null` and stderr begins `invalid diff:` or `invalid input:`.
- The module must also expose `review(diff: str) -> dict`, importable, raising `ValueError` when the text has no `diff --git ` header.

## The report

```json
{
  "summary": {"files": 2, "added": 7, "removed": 1, "blocking": 0},
  "findings": [
    {"code": "todo", "severity": "nit", "file": "src/app.py", "line": 12,
     "message": "unresolved marker in added line"}
  ],
  "status": "clean",
  "exit": 0
}
```

- `files` counts distinct paths from `+++ b/...` headers.
- `added` and `removed` count `+` and `-` lines inside hunks (not headers).
- `blocking` counts findings with severity `blocking`.
- `status` is `"blocked"` if `blocking > 0`, otherwise `"clean"`.
- `exit` matches the process exit code.
- `findings` is sorted by `(file, line, code)`.

## What to flag

Only **added** lines are scanned; a secret you deleted is not a finding. Line numbers are new-file line numbers: the hunk header's `+start`, incremented by context and added lines, not by deleted lines.

| code | severity | condition |
|---|---|---|
| `secret` | blocking | an assignment to `password`, `secret`, `token`, or `api_key` with a quoted value of 8+ characters; an `AKIA` + 16 uppercase alphanumerics; or a `-----BEGIN … PRIVATE KEY-----` header |
| `debug_output` | blocking | `print(`, `console.log(`, `pdb.set_trace(`, or `breakpoint(` |
| `broad_except` | warning | a line that is exactly `except:` or `except Exception:` (leading whitespace allowed) |
| `todo` | nit | `TODO`, `FIXME`, or `XXX` as a whole word |
| `missing_tests` | warning | at least one non-test `.py` file changed and no test file changed |
| `large_change` | warning | added + removed > 400 |

Messages, exactly:

- `possible secret in added line`
- `debug output left in added line`
- `broad exception handler swallows errors`
- `unresolved marker in added line`
- `source changed without test changes (N files)` — N is the number of non-test `.py` files
- `diff is large (N changed lines)` — N is added + removed

File-level findings (`missing_tests`, `large_change`) use `"file": "-"` and `"line": 0`.

A test file is any path containing `/tests/`, starting `tests/`, whose basename starts `test_`, ends `_test.py`, or is `conftest.py`.

Multiple findings on one line are all reported. `except Exception as exc:` is not broad by this definition.

## Invalid input

Exit 2 with stdout `null` and stderr `invalid diff: …` when the text contains no `diff --git ` header or a hunk header cannot be parsed. Exit 2 with `invalid input: …` when the file cannot be read or the argument count is wrong (`usage: review.py <diff>` on stderr).

## What the hidden tests check

- A clean diff, and the exact report shape.
- Each finding code, its severity, message, file, and line.
- Deleted secrets ignored; specific `except` not flagged.
- Line numbers across context lines and deletions.
- Multiple findings per line, sorted output, distinct file count.
- The 400-line threshold and the missing-tests rule for Python only.
- Exit codes 0, 1, 2 and the `null` stdout contract.

:::terminal
$ git diff main...HEAD > change.diff
$ python review.py change.diff; echo "exit=$?"
$ python -m pytest tests/ -q
:::

:::checklist
- I ran it on my own last diff and read every finding.
- I know why `missing_tests` is a warning and `secret` is blocking.
- I tested a diff with two files and a deletion.
- The exit code is usable in a shell conditional.
:::
