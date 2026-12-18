# Regular expressions, and text that fights back

> Every customer system contains a field that was designed by nobody, filled in by everybody, and is now load-bearing.

Sooner or later you get a column of "phone numbers" like this:

```
+1 (415) 555-0142
415.555.0142
4155550142 ext. 12
(415) 555 0142
```

and a request to "make them consistent". Regular expressions are the tool for that job — and the tool that ruins a codebase when applied to the wrong job.

## The three jobs

Be clear about which one you are doing.

1. **Find whether a pattern occurs.** `re.search` — "does this look like a phone number?"
2. **Pull pieces out.** `re.findall` / `re.finditer` — "give me every number in the file."
3. **Rewrite.** `re.sub` — "normalise every number in the column."

If the job is "split on commas" or "does it start with `http`", use `str.split` and `str.startswith`. Regexes are for shape, not for simple string operations, and a regex is harder to read than either.

## The vocabulary

Learn these twenty things and you have 95% of real use:

| Pattern | Matches |
|---|---|
| `.` | any character except newline |
| `\d` `\w` `\s` | digit, word character, whitespace |
| `\D` `\W` `\S` | the negations |
| `[abc]` | one of a, b, c |
| `[^abc]` | anything but |
| `[0-9]`, `[a-z]` | ranges |
| `*` | zero or more |
| `+` | one or more |
| `?` | zero or one (also: make the previous thing lazy) |
| `{3}`, `{2,4}` | exact / between counts |
| `^` `$` | start and end of string (with `re.MULTILINE`, of line) |
| `\b` | word boundary |
| `(...)` | group: capture |
| `(?:...)` | group: do not capture |
| `(?P<name>...)` | named group |
| `a\|b` | either |
| `(?i)` or `re.I` | case-insensitive |
| `(?x)` or `re.X` | verbose, whitespace ignored, comments allowed |

## Start with the verbose form

```python
import re

PHONE = re.compile(
    r"""
    (?:\+1[\s.-]?)?          # optional country code
    \(? (?P<area>\d{3}) \)?  # area code, brackets optional
    [\s.-]?                  # separator
    (?P<prefix>\d{3})
    [\s.-]?
    (?P<line>\d{4})
    """,
    re.VERBOSE,
)
```

Verbose mode lets you name the parts. Six months later, `r"\(?(\d{3})\)?[\s.-]?(\d{3})[\s.-]?(\d{4})"` is a puzzle; this is a paragraph.

```python
>>> m = PHONE.search("+1 (415) 555-0142")
>>> m.group("area"), m.group("prefix"), m.group("line")
('415', '555', '0142')
```

`search` finds the first match anywhere. `match` only anchors at the start; `fullmatch` requires the whole string. Most "my regex is broken" bugs are a `match` where `fullmatch` was meant — `"415abc"` matches `\d+` with `match`.

## Anchoring is not optional

```python
>>> re.match(r"\d{3}", "415abc").group()
'415'
>>> re.fullmatch(r"\d{3}", "415abc")
None
```

If your job is *validate*, use `fullmatch` and return a boolean:

```python
def is_phone(text: str) -> bool:
    return PHONE.fullmatch(text.strip()) is not None
```

Validation with `search` accepts `"call me on 415..."` as a phone number. That is how bad data gets into a "validated" column.

## Rewriting

```python
def normalise(text: str) -> str | None:
    m = PHONE.search(text)
    if not m:
        return None
    return f"+1{m['area']}{m['prefix']}{m['line']}"
```

```python
>>> normalise("415.555.0142")
'+14155550142'
```

`re.sub` with a function is the general rewriting machine:

```python
def mask(m: re.Match) -> str:
    return f"+1{m['area']}****{m['line']}"

re.sub(PHONE, mask, row)
```

Only rewrite what you matched, and never rewrite text you have not recognised — silently dropping an unparsed row is data loss.

## Greedy, lazy, catastrophic

`.*` is greedy: it takes as much as it can and backtracks. That is why `r"<b>(.*)</b>"` on `"<b>a</b> and <b>b</b>"` returns `a</b> and <b>b`.

Fix it with `.*?` (lazy) or, better, with `[^<]*` — a character class that cannot cross the delimiter. Lazy matching is not free: it still backtracks, only less.

The real danger is nested quantifiers:

```python
BAD = re.compile(r"(a+)+$")     # never write this
BAD.match("a" * 30 + "b")       # takes geological time
```

`(a+)+` has an exponential number of ways to split the string. Thirty characters is enough to hang a process; a server that accepts user regexes this way is a denial-of-service waiting to happen. If you need to accept user patterns, put a timeout around the match, or use a linear-time engine.

Practical rules:

- never let `.*` be adjacent to another `.*`;
- prefer classes (`[^,]*`) over lazy dots;
- test the failure case, not just the success case.

## Escaping, and the bug you will hit

The pattern is a string, so backslashes get processed twice.

```python
re.match(r"\d", "5")     # right: raw string
re.match("\\d", "5")     # right, but ugly
re.match("\d", "5")      # DeprecationWarning, wrong meaning
```

Always use `r"..."` for patterns. For literal text use `re.escape`:

```python
re.escape("1.5+")   # '1\\.5\\+'
```

That matters when the pattern is built from user input: `re.compile(user_search)` with a `+` in it is a crash or a wrong result.

## When not to use a regex

- **Structured formats.** JSON, CSV, YAML, HTML, dates: use the parser. Regex-parsing HTML is the canonical bad idea, and it stays bad.
- **Multiline state.** If the pattern needs to track "we are inside a block", you need a small state machine or a parser, not `re`.
- **One-off splitting.** `str.split`, `str.strip`, `str.removeprefix`.
- **Anything a reviewer cannot read in ten seconds.** A 200-character regex in a codebase is a bug report waiting for an author.

The honest summary: regexes are excellent for token-shaped fields (phone, postcode, ID, log prefix, version) and bad for documents.

## Parsing a real log line

```python
import re
from datetime import datetime

LINE = re.compile(
    r"""
    ^(?P<ts>\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z)\s+
     (?P<level>DEBUG|INFO|WARN|ERROR)\s+
     \[(?P<service>[^\]]+)\]\s+
     (?P<msg>.*)$
    """,
    re.VERBOSE,
)

def parse(line: str) -> dict | None:
    m = LINE.match(line)
    if not m:
        return None
    return {
        "at": datetime.fromisoformat(m["ts"].replace("Z", "+00:00")),
        "level": m["level"],
        "service": m["service"],
        "message": m["msg"],
        "raw": line.strip(),
    }
```

Two habits in that function worth copying:

1. `[^\]]+` for the service: bounded by the delimiter, cannot run away.
2. Returning `None` for unparsed lines and keeping `raw`, so nothing is lost and the caller can report "17 lines did not parse".

## Test the shapes, not the strings

```python
import pytest

@pytest.mark.parametrize("text,expected", [
    ("+1 (415) 555-0142", True),
    ("415.555.0142", True),
    ("4155550142", True),
    ("415-555-014", False),
    ("call 415 555 0142", False),
    ("", False),
])
def test_is_phone(text, expected):
    assert is_phone(text) == expected
```

Parametrised tests are how you build confidence in a pattern: one list, all the shapes you know about, the failures included. Add every production line that broke the pattern to that list.

:::practice "Normalise a hostile column"
Download or invent a `contacts.csv` with 40 rows of names, emails and phone numbers, at least a third of them malformed in different ways.

Write `contacts.py` with:

1. `normalise_phone(text) -> str | None` using a verbose compiled pattern;
2. `normalise_email(text) -> str | None` that lowercases, strips, and requires one `@` and a dot in the domain;
3. a `main` that reads the CSV and writes `contacts_clean.csv` plus a `rejects.csv` with the reason for each rejection;
4. parametrised pytest tests including at least eight failing cases.

Then run it on your 40 rows and check the reject reasons make sense. Commit both output files — the rejects are the interesting artefact.
:::

## What good looks like

Good regex code compiles named, verbose patterns at module level; uses `fullmatch` for validation; bounds every repetition with a character class; returns `None` rather than raising for expected non-matches; and carries a parametrised test list that includes failures.

The test of a pattern is not that it matches your sample. It is that it rejects the near-misses.

:::resources
WATCH | Regular expressions, and text that fights back — lecture (search: python programming) | https://www.youtube.com/results?search_query=python+programming+regular+expressions+text+fights+back | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
