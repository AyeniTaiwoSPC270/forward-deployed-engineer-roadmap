# Lab 5 — Digging through an API response

**Time:** 4 hours · **Weight:** 13% of the lab mark · **Due:** Saturday of week 11

## Goal

An API returns nested JSON. Before you write any dashboard, agent or integration, you need to
answer questions like "what is the paid tier limit?" without scrolling a 900-line file. Build
`dig.py`, a tiny `jq`: give it a dotted path, get a value.

The interesting part is not the happy path — it is what happens for `regions.7` when there are
two regions, and for `limits.rps.extra` when `rps` is a number.

## Required interface

```bash
python dig.py <file.json> [<path>] [--default VALUE] [--list]
```

- `path` is a dotted path, e.g. `limits.tiers.paid` or `regions.1`. Empty segments are ignored,
  so `a..b` means `a.b`. An empty or missing path returns the whole document.
- **Dicts**: the segment is a key. Missing key is an error.
- **Lists**: the segment must be all digits and in range (`0 <= i < len`).
- **Scalars**: any further segment is an error — you cannot descend into an `int`.
- `--default VALUE`: if the path fails, print `VALUE` and exit 0 instead of failing. It never
  applies to an unreadable file or invalid JSON.
- `--list`: when the resolved value is a dict, print its keys one per line; when it is a list,
  print its elements one per line (strings raw, everything else compact JSON). On a scalar, fail.

Output for a resolved value: strings are printed raw (no quotes); everything else is printed as
indented JSON with `indent=2` and `ensure_ascii=False`.

```bash
$ python dig.py fixtures/response.json limits.rps
50
$ python dig.py fixtures/response.json regions.1
us-east-1
$ python dig.py fixtures/response.json owner
{
  "name": "Zoë Ångström",
  "email": "zoe@example.com"
}
```

## Errors and exit codes

| Situation | Exit | stderr |
|---|---|---|
| success | 0 | — |
| missing file | 66 | `dig: no such file: <path>` |
| invalid JSON | 65 | `dig: invalid json: <msg> at line L column C` |
| missing key | 65 | `dig: no such key: <segment> (at <full>.path)` |
| list index not a number | 65 | `dig: expected an index at <path>, got '<segment>'` |
| index out of range | 65 | `dig: index out of range: <i> (at <path>, length <n>)` |
| descending into a scalar | 65 | `dig: cannot descend into <type> at <path>` |
| `--list` on a scalar | 65 | `dig: cannot list a <type>` |
| `argparse` misuse | 2 | usage |

Errors must name the path **as far as it got**, not just the bad segment. `no such key: nope (at
limits.nope)` tells the reader where to look; `no such key: nope` does not.

## Acceptance criteria

1. All four scalar types print correctly: `Zoë Ångström`, `50`, `true`, `null`.
2. Objects and arrays print as valid JSON you could pipe into `python -m json.tool`.
3. `regions.1` returns the second region; `regions.9` exits 65 with the length in the message.
4. `regions.first` exits 65 with `expected an index`.
5. `limits.rps.extra` exits 65 naming `int`.
6. `--default` rescues path errors only, never a broken file.
7. Invalid JSON reports line and column from `json.JSONDecodeError`.
8. `--list` works for dicts and arrays and fails for scalars.
9. No third-party imports; lookup is a plain function over parsed data, not a `while True` loop
   over `sys.argv`.

## How it is marked

| Criterion | Points |
|---|---|
| Path parsing and traversal for dicts, lists, scalars | 30 |
| Output formatting: raw strings, indented JSON, `--list` | 20 |
| Error messages: path context, type names, positions | 20 |
| Exit codes and empty stdout on failure | 15 |
| `--default` semantics | 10 |
| Structure: `lookup()` separate from `main()`, typed errors | 5 |

Pass mark 70. Tests: `python -m pytest tests/ -v`.

## Hint ladder

1. **Walk the path one segment at a time.** At each step you need the segment, the current value
   and the path so far. Build `here = ".".join(parts[:i + 1])` inside the loop and every error
   message gets context for free.
2. **`isinstance(x, dict)` before `x[key]`.** A `KeyError` from somewhere deep loses the path; an
   explicit `if part not in current` keeps it.
3. **`str.isdigit()` is not quite enough** (`"²".isdigit()` is true), but for ASCII digit strings
   from a path it is fine — or use `part.isdecimal()`.
4. **`json.JSONDecodeError` carries `msg`, `lineno`, `colno`.** Re-raise your own error type with
   those three in the message; never let a raw traceback reach the user.
5. **One exception type, caught once.** `PathError` for every lookup/syntax failure, caught in
   `main`, keeps the `--default` behaviour to a single `if`.
6. **Printing a string vs JSON.** `json.dumps("x")` adds quotes; check `isinstance(value, str)`
   first.

## The professional detail

Every integration eventually hits `{"items": []}` and a loop that assumes `items[0]` exists, or a
field that was a string last month and is an object now. A tool that says
`index out of range: 0 (at items.0, length 0)` costs ten seconds to read; a traceback costs ten
minutes and a rollback. Build the habit here, on a fixture, where nobody is on call.
