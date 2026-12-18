# Lab 4 — Reading a log file like an engineer

**Time:** 4 hours · **Weight:** 13% of the lab mark · **Due:** Saturday of week 10

## Goal

You are handed a 4,000-line log from a service that "sometimes feels slow". Nobody has time to
scroll. Build `parselog.py`: it parses the lines it understands, counts what matters, groups the
warnings and errors, and tells you which service is doing the talking.

This is your first lab where the input is *hostile*: half-structured text that a previous
engineer wrote with `print()`. Handling that without crashing is the point.

## Required interface

```bash
python parselog.py <file.log> [--top N] [--strict]
```

### Line format

```text
2026-03-04T09:13:02Z ERROR payment: gateway timeout
└────── timestamp ───┘ level  service  message
```

- Timestamp: exactly `YYYY-MM-DDTHH:MM:SSZ`.
- Level: one of `DEBUG`, `INFO`, `WARN`, `ERROR`, **uppercase only**.
- Service: letters, digits, `_`, `.`, `-`.
- Then `:` and one or more spaces, then the message (anything, at least one character).
- Fields are separated by one or more spaces or tabs.
- Lines are trimmed before matching, so trailing spaces are allowed.

Anything else is a **malformed line**. Blank lines are skipped and do not count as malformed.

### Output

```text
Log report for service.log
lines: 9  parsed: 8  malformed: 1
DEBUG 1
INFO  3
WARN  1
ERROR 3

Error count: 3

Top messages (3):
    2  gateway timeout
    1  connection refused
    1  queue depth 120

Services:
  api: 3
  payment: 2
  cache: 1
  db: 1
  worker: 1
```

- `lines` is parsed plus malformed; blank lines are excluded from all three numbers.
- The four level lines always appear, in the order `DEBUG`, `INFO`, `WARN`, `ERROR`, left-padded
  to six characters (`f"{level:<6}{count}"`), so `DEBUG` has no extra space and `INFO` has one.
- **Top messages** counts `WARN` and `ERROR` lines by exact message text, highest first, ties
  broken alphabetically, truncated to `N` (default 3). Messages with different numbers in them
  are different messages — do not template `after 3s` and `after 9s` together.
- If there are no warnings or errors, print `  (none)` under the header.
- **Services** counts every parsed line per service, highest first, ties alphabetical.

## Errors and exit codes

| Situation | Exit | stderr |
|---|---|---|
| success | 0 | — |
| missing file | 66 | `parselog: no such file: <path>` |
| no parseable lines and no malformed lines (empty file) | 65 | `parselog: no log lines` |
| `--strict` and at least one malformed line | 65 | `parselog: N malformed line(s)` |
| `--top` less than 1 | 2 | usage |

Without `--strict`, malformed lines are counted and reported but exit stays 0 — real logs are
messy and you still want the summary. With `--strict`, a malformed line is a data-quality bug and
the run fails; stdout stays empty.

## Acceptance criteria

1. The default report on `fixtures/service.log` matches the example above exactly.
2. Level counts are always printed, in the fixed order, even when zero.
3. `--top 1` shows one message; `--top 5` shows at most five.
4. A message containing a number is not merged with a similar one.
5. Lowercase `info` is malformed, not `INFO`.
6. Blank lines never count as malformed.
7. Missing file exits 66; empty file exits 65; `--top 0` exits 2.
8. No third-party imports; `main(argv)` returns an int.

## How it is marked

| Criterion | Points |
|---|---|
| Regex correctness: timestamp, level, service, spacing, trimming | 25 |
| Malformed accounting and blank-line handling | 15 |
| Level counts, order, padding | 15 |
| Top messages: grouping, ranking, tie-break, limit | 20 |
| Services summary and ordering | 10 |
| Exit codes, `--strict`, empty stdout on failure | 15 |

Pass mark 70. Tests: `python -m pytest tests/ -v`.

## Hint ladder

1. **Name your groups.** `(?P<level>DEBUG|INFO|WARN|ERROR)` plus `match.groupdict()` gives you a
   dict with no index arithmetic and makes the parser read like the spec.
2. **`re.match` anchors at the start; add `$` yourself.** Without it, `ERROR x: y` with junk after
   the message is accepted. `\s+` between fields, not a single space.
3. **Count with `Counter`, then sort deliberately.** `most_common()` does not break ties
   alphabetically in a way you can rely on; sort on `(-count, text)`.
4. **`f"{level:<6}"` is the padding.** Hardcoding spaces works until someone adds `TRACE`.
5. **Separate parsing from rendering.** `read()` returns `(entries, malformed)`; `render()` returns
   a list of lines. Then `--json` or colour is a twenty-minute change later, not a rewrite.
6. **`parser.error(...)`** is how you reject `--top 0` and still get exit 2 plus a usage message.

## The professional detail

Half the value of this lab is the malformed count. A parser that silently drops 12% of lines
produces a confident, wrong summary — the worst kind. Always report what you could not read, and
make it possible to fail on it in CI with a flag like `--strict`.
