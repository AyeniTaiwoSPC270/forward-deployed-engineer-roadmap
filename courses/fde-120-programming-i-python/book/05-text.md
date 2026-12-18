# Text: strings, encodings, and the mess in between

> Most bugs that look like logic bugs are actually text bugs. Encoding, whitespace, and case are where data quietly disagrees with itself.

Every system you touch exchanges text: CSV files, JSON, log lines, query strings, names with accents, addresses with commas. Python 3 made text handling coherent — `str` is Unicode, `bytes` is raw — and most of the pain left is at the boundary where one becomes the other.

This chapter teaches that boundary and the string operations you will use every week.

## `str` and `bytes` are different things

```python
text = "café"                 # str: 4 characters
raw = text.encode("utf-8")    # bytes: b'caf\xc3\xa9', 5 bytes
back = raw.decode("utf-8")    # str again
```

A `str` is a sequence of Unicode code points. A `bytes` is a sequence of numbers 0–255. They are not interchangeable, and the error when you mix them is one you will see:

```
TypeError: a bytes-like object is required, not 'str'
```

Rule: **decode at the boundary, work in `str`, encode at the boundary.** Files, sockets and subprocesses speak bytes; everything inside your program speaks `str`.

## UTF-8, and why "it works on my machine"

UTF-8 is the standard encoding for text on the web and on modern Unix. It represents ASCII in one byte and everything else in two to four. Two facts explain most mojibake:

1. A file has no encoding label. Something must guess. Python defaults to UTF-8 on most platforms, but on Windows the default may be the system code page (cp1252), which cannot represent many characters — hence `UnicodeDecodeError` on files that open fine for a colleague.
2. If you decode UTF-8 bytes as cp1252, or vice versa, you get `cafÃ©` instead of `café`. The bytes are intact; the interpretation is wrong.

Always pass the encoding explicitly:

```python
from pathlib import Path

text = Path("names.csv").read_text(encoding="utf-8")
Path("out.csv").write_text(text, encoding="utf-8", newline="")
```

For CSV, `newline=""` matters: without it, Python translates line endings and `csv` can double them. That single argument is responsible for a large share of "the CSV is broken in Excel" tickets.

Handle failures deliberately:

```python
text = raw.decode("utf-8", errors="replace")   # U+FFFD for bad bytes
```

`errors="replace"` lets you see the rest of the file; `errors="strict"` (the default) stops at the first bad byte. For customer data, replace-and-report is usually better than crash, as long as you count the replacements.

## The operations that do the work

```python
line = "  2026-11-22T09:12:03Z  ERROR  payments  timeout  "

line.strip()                       # trim both ends
line.split()                       # split on any whitespace run
line.split("  ")                   # split on an exact separator
line.split(maxsplit=3)             # at most 3 splits
"a,b,,c".split(",")                # ['a', 'b', '', 'c'] — empty stays
"payments" in line                 # substring test
line.startswith("  2026")          # prefix
line.replace("ERROR", "ERR")       # all occurrences
line.casefold()                    # case-insensitive comparison
```

`str.split()` with no argument collapses runs of whitespace and ignores leading/trailing — which is what you want for log lines and almost never what you want for CSV. Use `csv` for CSV; it handles quoting, and `split(",")` does not.

`casefold()` is stronger than `lower()` for non-English text (`"ß".casefold() == "ss"`). Use it when comparing names.

## Joining, and the missing piece

```python
parts = ["2026-11-22", "09:12", "ERROR"]
"-".join(parts)                     # '2026-11-22-09:12-ERROR'
"".join(str(c) for c in "abc")      # 'abc'
```

`join` requires every element to be a `str`. `",".join([1, 2, 3])` raises `TypeError`, and the fix is a generator with `str(...)`. This trips up everyone once.

Formatting numbers for humans is a separate job:

```python
f"{1234567:,}"        # '1,234,567'
f"{0.375:.1%}"        # '37.5%'
f"{3.14159:.2f}"      # '3.14'
f"{42:05d}"           # '00042'
```

## Parsing structured text

Three formats dominate: CSV, JSON, and lines of log.

**CSV** — use `csv.DictReader`, which gives you a dict per row and handles quoting:

```python
import csv

with open("sales.csv", newline="", encoding="utf-8") as handle:
    for row in csv.DictReader(handle):
        amount = float(row["amount"])
```

What `DictReader` does not do: strip whitespace in headers (`" amount"` becomes a different key), convert types, or validate. Those are yours, and chapter 8 covers them properly.

**JSON** — `json.loads`/`json.dumps`, with `indent=2` for humans and no indent for the wire:

```python
import json

data = json.loads(text)
text = json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False)
```

`ensure_ascii=False` keeps `é` as `é` rather than `\u00e9`, which matters for readability and does not matter for correctness. `sort_keys=True` makes diffs stable, which matters when JSON is committed.

JSON has no dates, no comments, and no trailing commas. If you find yourself writing a parser for "JSON with comments", the answer is a different format.

**Log lines** — split once, then once more:

```python
def parse_line(line: str) -> dict | None:
    parts = line.split(maxsplit=5)
    if len(parts) < 6:
        return None
    ts, level, service, _, _, message = parts
    return {"ts": ts, "level": level, "service": service, "message": message.strip()}
```

Returning `None` for non-matching lines is how you make a parser that survives a file with a banner at the top. The caller counts `None`s and reports them; that count is the quality metric for the parse.

## Regular expressions: borrow, do not build

`re` is powerful and easy to misuse. Learn four patterns and search for the rest:

```python
import re

re.match(r"\d{4}-\d{2}-\d{2}", text)        # date prefix
re.findall(r"\bERROR\b", text)              # whole-word ERROR
re.sub(r"\s+", " ", text)                   # collapse whitespace
re.search(r"user=(\w+)", line).group(1)     # capture a value
```

Always compile a pattern used in a loop (`pattern = re.compile(...)`), use raw strings (`r"..."`) so backslashes are not escapes, and anchor patterns (`^`, `$`) when you mean the whole string. And do not use regex to parse HTML or JSON — that is a category error with a famous Stack Overflow answer.

## Normalising before comparing

The most valuable text skill is not parsing; it is deciding when two strings are the same thing.

```python
def normalise_name(text: str) -> str:
    return " ".join(text.casefold().split())
```

That function makes `"  Ada  LOVELACE "` equal to `"ada lovelace"`. Use it for search, matching, and de-duplication — never for storage: store what the user typed, compare a normalised copy. Stripping punctuation, removing accents (`unicodedata.normalize("NFKD", s)` then dropping combining marks) and collapsing whitespace are all legitimate; doing them silently to a customer's data is not.

:::box amber "The three questions for any text field"
1. Is this text, or is it an identifier (a postcode, a phone number, a product code)? Identifiers keep their leading zeros and are compared exactly.
2. What is the normal form for comparison? Case, spacing, accents, punctuation — decide once and write a function.
3. What is the encoding at every boundary? If you cannot answer, you have not found all the boundaries.
:::

## Unicode, just enough

```python
len("naïve")                 # 5 characters
len("naïve".encode())        # 6 bytes
"naïve".encode()[1:3]        # b'ae'? No: slices bytes, may break a character
```

Slicing bytes can split a multi-byte character and produce invalid UTF-8. Slice `str`, encode later. Grapheme clusters (emoji with skin tones, flags) are sequences of code points, so `len()` counts more than a human would. For truncation with `…`, use a library or accept the risk knowingly; do not assume `text[:20]` is 20 visible characters.

## A worked example: cleaning a customer's name field

```python
import unicodedata

def clean_name(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    text = text.replace("\u00a0", " ")          # non-breaking space
    text = " ".join(text.split())
    return text

def key(text: str) -> str:
    text = unicodedata.normalize("NFKD", clean_name(text))
    text = "".join(c for c in text if not unicodedata.combining(c))
    return text.casefold()
```

`clean_name` is for display and storage; `key` is for matching. Keeping them separate is the difference between a system that finds "José" when the user types "jose" and one that corrupts the name to do it.

:::practice "Parse a messy log"
Create `messy.log` with a valid header block, ten valid lines, two lines with an extra field, and one blank line. Write `parse_line` so that it returns a dict for valid lines and `None` otherwise. Then write a summary that reports: parsed count, skipped count, and the most common service. Run it against your own file and against a file where every line is valid; both must work. Post the two counts.
:::

## What good looks like

Good text handling is explicit at the boundaries: encoding named, `newline=""` for CSV, JSON with stable key order, and a normalisation function with a name. It keeps identifiers exact and human text normalised for comparison only.

The tell of bad text handling is a program that works on the developer's machine and produces `cafÃ©`, `None` counts, or a `UnicodeDecodeError` on the customer's. Every one of those is a boundary that was not named.

:::resources
WATCH | Text: strings, encodings, and the mess in between — lecture (search: python programming) | https://www.youtube.com/results?search_query=python+programming+text+strings+encodings+mess+between | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
