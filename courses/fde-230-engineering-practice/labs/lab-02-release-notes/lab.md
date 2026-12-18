# Lab 2 — Release notes from commits

**4 hours · 28 hidden tests · pass 70**

## Goal

Build `notes.py`, the release tool you would actually keep: it reads a list of conventional commits, decides the semantic version bump, and writes a changelog a client can read. It also refuses to pretend: commits it cannot parse are reported, not silently dropped.

## Required interface

```
python notes.py commits.json
```

Input:

```json
{
  "previous_version": "1.4.2",
  "commits": [
    {"hash": "a1b2c3d", "subject": "feat(checkout): saved cards", "body": ""},
    {"hash": "e4f5g6h", "subject": "fix: guard empty cart"}
  ]
}
```

Output: one JSON object on stdout, exit 0. The module also exposes `build(payload: dict) -> dict` and `InputError`.

```json
{
  "version": {"previous": "1.4.2", "next": "1.5.0", "bump": "minor"},
  "sections": {
    "breaking": [], "feat": [{"hash": "a1b2c3d", "scope": "checkout",
      "description": "saved cards", "breaking": false}],
    "fix": [], "perf": [], "refactor": [], "docs": [], "test": [],
    "build": [], "ci": [], "chore": [], "revert": []
  },
  "changelog": "## 1.5.0\n\n### Features\n\n- **checkout**: saved cards (`a1b2c3d`)\n",
  "skipped": []
}
```

## Parsing

A conventional header is `type(scope)!: description`:

- `type` is lowercase letters; `scope` is optional and may contain any character except `)`;
- `!` is optional and marks a breaking change;
- the description is everything after `: `, kept whole (including further colons) and stripped.

Known types: `feat`, `fix`, `perf`, `refactor`, `docs`, `test`, `build`, `ci`, `chore`, `revert`.

A commit is also breaking when its `body` contains a line starting `BREAKING CHANGE:` or `BREAKING-CHANGE:`.

Unparsable headers go to `skipped` with `reason` `"not a conventional commit"`. A well-formed header with an unknown type goes to `skipped` with `reason` `"unknown type: <type>"` and does not affect the bump.

## Version

`previous_version` must match `X.Y.Z` (integers, no prefix, no pre-release).

| Condition | Bump |
|---|---|
| any breaking commit | major, minor and patch reset to 0 |
| else any `feat` | minor, patch reset to 0 |
| otherwise | patch |

## Sections and changelog

The `sections` object always has all eleven keys, in this order: `breaking`, `feat`, `fix`, `perf`, `refactor`, `docs`, `test`, `build`, `ci`, `chore`, `revert`.

A breaking commit appears **only** in `breaking`, never also in its type section. All other commits appear in their type section. Entries preserve input order.

The changelog is Markdown:

- first line `## <next version>`, followed by a blank line;
- for each non-empty section, `### <Title>` then a blank line, then one bullet per commit;
- a bullet is `- **scope**: description (\`hash\`)`, or `- description (\`hash\`)` when there is no scope;
- one blank line after each section's bullets, no trailing spaces; the document ends with a single `\n`;
- an empty commit list produces exactly `## 1.4.3\n` from `1.4.2`.

Titles: Breaking, Features, Bug fixes, Performance, Refactoring, Documentation, Tests, Build, CI, Chores, Reverts.

## Invalid input

Exit 2, stdout `null`, stderr `invalid input: …` for: argument count wrong (stderr also shows `usage: notes.py <commits.json>`), unreadable file, invalid JSON, payload not an object, missing or non-string `previous_version`, bad version format, missing `commits` list, a commit that is not an object, a commit missing a non-empty string `hash`, a commit missing a string `subject`, or a non-string `body`.

## What the hidden tests check

- Each bump level, the precedence, and carry across 9 → 10.
- Empty commit list and the exact changelog string.
- Section keys, order, and omission of empty sections.
- Scope formatting, descriptions containing colons, input ordering.
- Breaking via `!` and via footer, and that a breaking commit is not duplicated.
- Skipped commits: reasons, exclusion from the changelog, no effect on the bump.
- Every invalid-input path and its exit code.

:::terminal
$ git log --format='%H %s' v1.4.2..HEAD
$ python notes.py commits.json > release.json
$ python -c "import json;print(json.load(open('release.json'))['changelog'])"
:::

:::checklist
- My changelog reads like it was written for a user.
- A breaking change bumps major and is not listed twice.
- Unknown commit types are reported, not guessed.
- I understand why the version arithmetic is in one function.
:::
