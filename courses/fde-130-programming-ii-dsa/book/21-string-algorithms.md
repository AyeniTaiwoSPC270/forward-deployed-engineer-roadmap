# Strings: matching, hashing, and the cost of concatenation

> Text is the format most data arrives in and the format most bugs hide in. Strings look like arrays and behave like arrays, but the operations people reach for are often the expensive ones.

## The baseline, and why it is wrong

To find a pattern of length m in a text of length n, the naive algorithm compares the pattern at each position:

```python
def naive_search(text, pattern):
    hits = []
    for i in range(len(text) - len(pattern) + 1):
        if text[i:i + len(pattern)] == pattern:
            hits.append(i)
    return hits
```

Worst case O(n·m): text `"aaaaaa...a"` and pattern `"aaaab"` retry the full pattern at every position. On a 10 MB log file and a 200-character pattern that is two billion character comparisons, and it will take minutes.

In practice, most languages implement substring search with a linear-time algorithm, so `pattern in text` is fast. But the reasoning matters, because you will write the inner loop yourself the moment the search is not a plain substring — a case-insensitive match, a token match, a fuzzy match.

## Linear-time matching

Three algorithms, one idea: never re-examine a character you have already matched.

**KMP (Knuth–Morris–Pratt)** precomputes, for each prefix of the pattern, the length of the longest proper prefix that is also a suffix. On a mismatch, it shifts by that amount instead of by one.

```python
def prefix_function(p):
    pi = [0] * len(p)
    k = 0
    for i in range(1, len(p)):
        while k and p[i] != p[k]:
            k = pi[k - 1]
        if p[i] == p[k]:
            k += 1
        pi[i] = k
    return pi
```

`pi[i]` answers: if I have matched up to i and the next character fails, how much of the match can I keep? That single array turns the search into O(n + m).

**Rabin–Karp** hashes the pattern and each window, and compares hashes instead of characters. With a rolling hash, each window costs O(1) to update. Expected O(n + m), and the natural choice for searching many patterns at once, because you can hash all of them and check a set.

**Boyer–Moore** compares from the end of the pattern and uses two heuristics to skip ahead. Fastest in practice for long patterns in large texts; this is what `grep` and many standard libraries use.

You will implement KMP once, to understand `pi`. After that, use the library, and know that the library is linear.

## Concatenation is the trap

```python
result = ""
for row in rows:
    result += row["name"] + ","
```

This is O(n²). Strings are immutable: each `+=` allocates a new string and copies everything so far. For 10,000 rows it is merely slow; for a million it is a hang.

```python
result = ",".join(row["name"] for row in rows)
```

`join` computes the total length once and fills a buffer. O(n). The same applies to building SQL, CSV, JSON fragments and HTML. This is the most common string performance bug in Python, and the fix is always the same shape.

The related trap is repeated slicing. `text[i:]` copies the remainder. A loop that slices one character at a time is O(n²) even though it looks like a simple scan. Use indices, or `re.finditer`, or a generator over characters.

## Encoding is not optional

A Python `str` is a sequence of Unicode code points. Bytes on disk or on the wire are an encoding of those code points. `encode` and `decode` are the boundary, and the boundary is where the bugs live.

```python
text = "café"
raw = text.encode("utf-8")        # b'caf\xc3\xa9', 5 bytes
raw.decode("utf-8")               # 'café'
raw.decode("latin-1")             # 'cafÃ©' — mojibake, silently
```

Three rules that prevent most text bugs.

**Decode at the edge, once.** When you read a file or an HTTP response, decode immediately with an explicit encoding. Keep `str` inside the program; encode only when writing out.

**Never rely on the platform default.** `open(path)` uses the locale encoding, which is UTF-8 on Linux, often cp1252 on Windows. The same file then reads differently on two machines. Always pass `encoding="utf-8"`.

**Handle the undecodable case explicitly.** `errors="replace"` keeps going with a placeholder, which is right for display and wrong for data you will re-process. `errors="surrogateescape"` round-trips bytes that are not valid UTF-8, which is right for a file you must rewrite unchanged. Choosing deliberately is the whole skill.

BOMs are the same problem wearing a hat: a UTF-8 file saved by Windows Notepad may begin with `\ufeff`, which turns your first CSV header into `\ufeffid` and breaks every lookup. `encoding="utf-8-sig"` strips it.

## Normalisation, and why "Sam" is not "Sam"

Unicode allows the same visible text in more than one code-point sequence: `é` can be one code point or `e` plus a combining accent. Comparing them as strings fails.

```python
import unicodedata
unicodedata.normalize("NFC", s1) == unicodedata.normalize("NFC", s2)
```

NFC is the form to store and compare; NFD is sometimes useful for stripping accents. And case folding is not `lower()`: `"ß".lower()` is `"ß"`, while `"ß".casefold()` is `"ss"`. For case-insensitive comparison, use `casefold`.

This matters in identity resolution, search and deduplication, which is to say: in most of the data an FDE touches. A customer named "José" entered two ways is two customers until you normalise.

## Regular expressions, used as a tool rather than a language

Regex is a string algorithm with a syntax. Three habits keep it maintainable.

**Compile once.** `re.compile(pattern)` at module level, reuse it. The cache helps but an explicit compiled pattern documents intent.

**Anchor and bound.** `^` and `$`, and specific character classes, prevent catastrophic backtracking. A pattern like `(a+)+$` against a long string of `a`s can take exponential time; this is a real denial-of-service vector (ReDoS) when the pattern comes from user input.

**Prefer parsing to matching.** If the format has structure — JSON, CSV, URLs — use the parser. Regex for structured data is how you get a parser that handles 95% of cases and corrupts the rest silently.

```python
import re
IPV4 = re.compile(r"^(?:(?:25[0-5]|2[0-4]\d|1?\d?\d)\.){3}(?:25[0-5]|2[0-4]\d|1?\d?\d)$")

def is_ipv4(s):
    return bool(IPV4.match(s))
```

The pattern is long because the problem is precise. That is fine; what is not fine is `\d+\.\d+\.\d+\.\d+`, which accepts `999.999.999.999`.

## A realistic text task

You receive 40 CSV files from a customer, 2 GB total, in mixed encodings, with inconsistent headers and a free-text column containing addresses. The task: normalise names and addresses, deduplicate customers, and report match confidence.

The shape: stream each file line by line (never load it), decode with a fallback chain (`utf-8-sig`, then `cp1252`, then `latin-1` with a warning), normalise with NFC and casefold, tokenise the free text with a compiled regex, block candidates by a cheap key (first three letters of the surname plus postcode) so you never compare all pairs, then union-find the candidate pairs into clusters.

Every idea in this chapter appears in that paragraph, and none of it is exotic. That is what string algorithms look like in the job: not suffix trees, but encoding, normalisation, linear scans and the refusal to write an O(n²) comparison.

:::practice "Make text behave"
1. Implement naive substring search and KMP. Time both on a 1 MB text with a pathological pattern.
2. Build a 100,000-line string with `+=` and with `join`. Time both and explain the ratio.
3. Read a UTF-8 file without specifying the encoding on Windows; then with `encoding="utf-8"`. Find a file that differs.
4. Take "café" in NFC and NFD and compare, then normalise and compare. Show both results.
5. Write a regex for a date in `YYYY-MM-DD` that rejects `2026-02-31`. Explain how you handled the month lengths.
6. Deduplicate 5,000 synthetic names with casefold, accent stripping and a blocking key. Report how many pairs you avoided comparing.
:::

:::resources
WATCH | Strings: matching, hashing, and the cost of concatenation — lecture (search: data structures and algorithms) | https://www.youtube.com/results?search_query=data+structures+and+algorithms+strings+matching+hashing+cost+concatenation | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I never concatenate strings in a loop.
- I pass an explicit encoding at every boundary and normalise before comparing.
- I know when a regex is the wrong tool and a parser is the right one.
:::
