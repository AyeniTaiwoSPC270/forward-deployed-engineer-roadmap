# Lab 2 — Text that survives contact with users

**Time:** 4 hours · **Weight:** 13% of the lab mark · **Due:** Saturday of week 8

## Goal

Build `textkit.py`, a four-command text tool. Names arrive from a customer's CRM with accents,
curly quotes, padding and inconsistent case. Your tool has to fold them into ASCII for URLs,
report word statistics, and reflow paragraphs — and it has to refuse bad input politely.

This lab is where strings stop being a chapter and become a tool. It also teaches the two things
about text that bite in production: encoding, and normalisation.

## Required interface

```bash
python textkit.py slug <text>
python textkit.py fold <file>
python textkit.py stats <file>
python textkit.py wrap <width> <file>
```

Every command reads its input from the argument or the named file, writes to **stdout**, and
uses the exit codes below. Nothing may be written to stdout on failure.

### `slug <text>`

Prints one line: the ASCII slug.

Rules, in order:

1. `unicode.normalize("NFKD", text)` and drop combining marks, so `é` becomes `e`, `å` becomes
   `a`, `ü` becomes `u`.
2. Lowercase.
3. Replace every run of characters outside `a-z0-9` with a single `-`.
4. Strip leading and trailing `-`.

```bash
$ python textkit.py slug "  Café Münster  "
cafe-munster
$ python textkit.py slug "Ångström 2.0"
angstrom-2-0
$ python textkit.py slug "Hello, World!"
hello-world
```

A string starting with `-` is an option to `argparse`; use the terminator:

```bash
$ python textkit.py slug -- "---"
                       # empty line
```

Non-decomposable characters (`ß`, `’`) do not become ASCII letters; they become separators or
disappear under rule 3. That is the intended behaviour.

### `fold <file>`

Reads the file as UTF-8 with `errors="replace"`, skips blank lines, and prints one JSON object:

```json
{
  "count": 2,
  "lines": [
    {"line": 1, "original": "Café Münster", "folded": "Cafe Munster"},
    {"line": 3, "original": "Ångström 2.0", "folded": "Angstrom 2.0"}
  ]
}
```

- `line` is the 1-based line number in the original file, so skipped blanks leave gaps.
- `original` is the line exactly as read, including leading spaces.
- `folded` is NFKD plus removal of combining marks. Case and punctuation are preserved.
- `count` equals `len(lines)`.

### `stats <file>`

Prints one JSON object with exactly these keys:

| Key | Definition |
|---|---|
| `chars` | `len(text)` including newlines |
| `lines` | `len(text.splitlines())` |
| `words` | `len(text.split())` |
| `unique_words` | distinct tokens after lowercasing and stripping `.,!?;:"'()` from both ends |
| `longest_word` | the longest token by `len`; ties go to the first in the file; `""` if empty |
| `mean_word_length` | `round(sum(len(w) for w in words) / len(words), 2)`, `0.0` if empty |
| `replacement_chars` | number of `U+FFFD` characters in the decoded text |

`unique_words` never counts the empty string.

### `wrap <width> <file>`

Collapses all whitespace to single spaces, reflows the text with `textwrap.fill(text, width)`,
prints it, and ends with a newline. No line may exceed `width` characters. Empty input prints
nothing and exits 0.

## Errors and exit codes

| Situation | Exit | Output |
|---|---|---|
| success | 0 | result on stdout |
| file missing or not a file | 66 | `textkit: no such file: <path>` on stderr |
| `wrap` width below 10 | 64 | one line on stderr, nothing on stdout |
| unknown command, missing argument | 2 | `argparse` usage on stderr |

`argparse` gives you the 2 for free. Return 64 and 66 from your own code — do not call
`sys.exit` deep inside helper functions; return an int from `main`.

## Acceptance criteria

1. All four commands match the examples exactly, including the empty slug for `"---"`.
2. `fold` preserves original lines and reports real line numbers across blank lines.
3. `stats` on an empty file returns zeros and `""`, never a `ZeroDivisionError`.
4. A file with invalid UTF-8 bytes decodes with replacements and counts them.
5. Missing files exit 66 with empty stdout; narrow widths exit 64.
6. Standard library only; no `requests`, `pandas` or `numpy`.
7. The code is split into small functions; `main(argv)` returns an int.

## How it is marked

| Criterion | Points |
|---|---|
| `slug` folding, lowercasing, collapsing, trimming | 25 |
| `fold` JSON shape, line numbers, originals | 20 |
| `stats` numbers, including empty and replacement chars | 25 |
| `wrap` width respected and whitespace collapsed | 10 |
| Exit codes and stderr discipline | 15 |
| Structure: functions, `main(argv)`, no global state | 5 |

Pass mark 70. Tests: `python -m pytest tests/ -v`.

## Hint ladder

1. **`unicodedata.combining(ch)` is the test for an accent.** NFKD splits `é` into `e` plus a
   combining acute; filtering on `combining` keeps the `e`.
2. **Collapse with a regex, not a loop.** `re.sub(r"[^a-z0-9]+", "-", folded.lower())` handles
   runs of punctuation and spaces in one step; `strip("-")` cleans the ends.
3. **`splitlines()` is not `split("\n")`.** It handles `\r\n` and does not produce a trailing
   empty element for a file that ends with a newline.
4. **`errors="replace"` produces `U+FFFD`.** Counting `text.count("\ufffd")` is the whole
   implementation of `replacement_chars` — but only works if you decoded with that option.
5. **`argparse` and leading dashes.** For a positional argument that begins with `-`, users must
   write `--` first. Document it; do not try to outsmart the parser.
6. **Return codes, not exits.** `main` returns an int and the `__main__` block does
   `sys.exit(main())`; that is what makes the CLI testable.

## Fixtures

`fixtures/names.txt` holds six lines including one blank, two accented names and a curly quote.
Use it to check `fold` line numbering before you trust it.

## The professional detail

Encoding bugs are reported as "the names look wrong in the export", and they are almost always
a missing `encoding="utf-8"` or a silent fallback. Normalisation bugs are reported as "duplicate
customer records" — `José` and `Jose` creating two rows. This lab is the smallest version of
both, and the fix you write here is the fix you will write for the rest of your career.
