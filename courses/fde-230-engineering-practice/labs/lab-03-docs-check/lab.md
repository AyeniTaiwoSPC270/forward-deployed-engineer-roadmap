# Lab 3 — The documentation checker

**4 hours · 27 hidden tests · pass 70**

## Goal

Build `doccheck.py`, the check you add to CI so documentation does not rot silently: a README with the four sections a stranger needs, links that resolve, ADRs that are named and shaped correctly. It is deliberately narrow — it checks what breaks handover, not prose style.

## Required interface

```
python doccheck.py <repo>
```

- stdout: JSON report; exit 0 clean, 1 blocked, 2 unusable input.
- On exit 2, stdout is `null`, stderr begins `invalid input:`; a wrong argument count also prints `usage: doccheck.py <repo>`.
- Exposes `check(root: Path) -> dict`, raising `ValueError` for a path that is not a directory.

```json
{
  "summary": {"files": 3, "checked_links": 4, "blocking": 0},
  "findings": [
    {"code": "missing_section", "severity": "warning", "file": "README.md",
     "line": 0, "message": "README has no 'Deploy' section"}
  ],
  "status": "clean",
  "exit": 0
}
```

`files` counts every `.md` file under the root (recursively). `checked_links` counts relative links actually examined (see below). Findings sorted by `(file, line, code)`. `status` is `"blocked"` when any finding is blocking, and `exit` matches the process code.

## Checks

| code | severity | condition |
|---|---|---|
| `missing_readme` | blocking | no `README.md` at the root; reported at `README.md`, line 0 |
| `missing_section` | warning | README has no heading containing `quick start`, `tests`, `deploy`, or `configuration` (case-insensitive); one finding per missing section, line 0 |
| `broken_link` | blocking | a relative Markdown link target that does not exist |
| `bad_adr_name` | warning | a file in `docs/adr/` whose name is not `NNNN-kebab-title.md` |
| `adr_missing_heading` | warning | an ADR named correctly but missing a heading containing `Context`, `Decision`, or `Consequences`; one finding per missing heading |

Messages, exactly:

- `no README.md at repository root`
- `README has no '<Section>' section` — section title-cased, e.g. `Deploy`
- `link target does not exist: <target>` — target as written, without the anchor
- `ADR names must look like 0007-short-title.md`
- `ADR has no '<Heading>' section`

A heading is a line starting with 1–6 `#` followed by a space. Headings and links inside fenced code blocks (```) are ignored.

## Links

Only relative links are checked: targets beginning `http://`, `https://`, `mailto:`, `#`, or `/` are skipped and do not count toward `checked_links`. The anchor (`#fragment`) is stripped before resolving; a target that is only an anchor is skipped. Paths resolve relative to the directory of the file containing the link, and must exist (file or directory).

## ADRs

Only files directly in `docs/adr/` are examined. If the directory does not exist, no ADR checks run. A badly named file produces `bad_adr_name` and is not checked for headings.

## Invalid input

Exit 2 when the argument count is wrong, when the path does not exist, or when it is not a directory.

## What the hidden tests check

- A clean repository and the exact report shape.
- Missing README, each missing section, case-insensitivity, headings in fences.
- Broken links, line numbers, anchors, `https` links, links in fences, directory targets.
- ADR naming and each missing heading, and that badly named ADRs skip heading checks.
- Summary counts, sorting, multiple findings, and all three exit codes.

:::terminal
$ python doccheck.py .
$ python doccheck.py . > docs-report.json; echo "exit=$?"
$ python -m pytest tests/ -q
:::

:::checklist
- I ran it on a real repository, not a fixture.
- I fixed a broken link it found.
- I know why `missing_section` is a warning and `broken_link` is blocking.
- Every ADR in my project has Context, Decision, and Consequences.
:::
