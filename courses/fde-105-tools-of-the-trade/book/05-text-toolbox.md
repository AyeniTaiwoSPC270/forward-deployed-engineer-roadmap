# grep, sed, awk: the text toolbox

> Three programs, fifty years old, still the fastest way to answer questions about text. You do not need to master them. You need six patterns each.

Almost every data problem you meet in the first year is a text problem: a log, a CSV, a
config file, an HTML fragment, a JSON line. `grep` finds lines, `sed` edits them, `awk`
computes with them. Between them they cover the work you would otherwise do by opening a file
and scrolling.

## grep: find lines that match

```bash
$ grep "error" app.log                 # lines containing error
$ grep -i "error" app.log              # ignore case
$ grep -n "error" app.log              # with line numbers
$ grep -c "error" app.log              # count matching lines
$ grep -v "DEBUG" app.log              # lines NOT matching
$ grep -r "TODO" src/                  # recursive through a folder
$ grep -rn "def main" .                # recursive, with line numbers
$ grep -l "password" *.py              # only file names
$ grep -w "cat" words.txt              # whole word, not "category"
$ grep -A 3 "Traceback" app.log        # three lines after each match
$ grep -B 2 "ERROR" app.log            # two lines before
```

`-i`, `-n`, `-v`, `-r`, `-c` are the five you will use weekly. `-A` and `-B` are how you read
an error with its context, which is usually the difference between a useful search and a
useless one.

### Regular expressions, the useful subset

`grep` patterns are regular expressions. You need these:

| Pattern | Matches |
|---|---|
| `.` | any single character |
| `*` | zero or more of the previous |
| `+` | one or more (with `-E`) |
| `?` | zero or one (with `-E`) |
| `^` | start of line |
| `$` | end of line |
| `[abc]` | one of these characters |
| `[0-9]` | one digit |
| `\b` | word boundary |
| `\|` or `\|` with `-E` | either side |

```bash
$ grep -E "^[0-9]{4}-[0-9]{2}-[0-9]{2}" dates.txt   # lines starting with a date
$ grep -E "ERROR|FATAL" app.log                     # either word
$ grep -E "^$" file.txt                             # blank lines
$ grep -E "[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+" file     # something IP-shaped
```

Use `-E` and write `+`, `?`, `|` normally. Without `-E` (basic regex), those characters are
literal and you have to escape them, which is a needless way to lose an afternoon.

:::box amber "The pattern that matches everything"
`grep "" file` matches every line because every line contains the empty string. `grep "." file`
does the same, since every line has at least one character. If a filter seems to do nothing,
check whether the pattern is effectively empty — including the case where a shell variable was
unset and the pattern became `""`.
:::

## sed: edit a stream

`sed` reads lines, applies a command, prints the result. The command you need is `s`, for
substitute:

```bash
$ sed "s/old/new/" file.txt            # first occurrence per line
$ sed "s/old/new/g" file.txt           # every occurrence
$ sed "s/old/new/gi" file.txt          # case-insensitive, every occurrence
$ sed -i "s/old/new/g" file.txt        # edit in place (Linux)
$ sed -i.bak "s/old/new/g" file.txt    # edit in place, keep a backup
$ sed -n "5,10p" file.txt              # print lines 5 to 10
$ sed "3d" file.txt                    # delete line 3
$ sed "/^#/d" config.conf              # delete comment lines
$ sed "s/[[:space:]]\+$//" file.txt    # strip trailing whitespace
```

Two facts about `sed` on Windows: GNU sed in Git Bash supports `-i`, and it will happily
rewrite the file with no undo. Run without `-i` first, look at the output, then add `-i`.

### Substitution with capture groups

```bash
$ echo "2026-11-22" | sed -E "s/([0-9]{4})-([0-9]{2})-([0-9]{2})/\3\/\2\/\1/"
22/11/2026
```

`([0-9]{4})` captures; `\1`, `\2`, `\3` put the captures back. With `-E`, parentheses are
groups, not literals. This one pattern — reorder a date — is worth remembering, because date
formats are the most common data-cleaning task in existence.

## awk: compute with fields

`awk` splits each line into fields and lets you print or calculate with them. `$1` is the first
field, `$0` the whole line, `NF` the number of fields.

```bash
$ awk "{print \$1}" access.log                  # first column
$ awk "{print \$1, \$7}" access.log             # two columns
$ awk -F, "{print \$2}" data.csv                # comma-separated
$ awk "{sum += \$5} END {print sum}" sales.txt  # total of column 5
$ awk "\$9 == 500" access.log                   # filter by a numeric field
$ awk "NR > 1" data.csv                         # skip the header
$ awk "{count[\$1]++} END {for (k in count) print count[k], k}" log
```

The last one is a counter keyed by field: an entire `sort | uniq -c` in one program. You do
not need to prefer it; you need to recognise it when you read someone else's pipeline.

Note the quoting. In Bash, `$1` inside double quotes expands to your shell's first argument —
usually nothing — so `awk "{print $1}"` prints the entire line. Single-quote awk programs:

```bash
$ awk '{print $1}' access.log       # correct
$ awk "{print \$1}" access.log      # also correct, escaped
```

On Windows, single quotes work in Git Bash. Use them. This is the single most common awk
mistake and it produces plausible-looking wrong output, which is worse than an error.

:::box red "awk that looks right and is not"
```bash
$ awk "{print $1}" access.log       # prints whole lines
```
Every line prints, complete. It looks like a broken `awk`. It is not: the shell expanded `$1`,
which in an interactive shell is empty, so awk ran `{print }`, which prints `$0`. If you find
yourself thinking "awk ignores me", check your quotes before anything else.
:::

## When to use which

| You want | Tool |
|---|---|
| lines containing a pattern | `grep` |
| replace text | `sed` |
| a column, a sum, a filter on a field | `awk` |
| sort, count, unique | `sort`, `uniq` |
| parse JSON properly | `jq`, not `grep` |
| edit a file interactively | your editor |
| more than about ten lines of logic | a script, or Python |

That last row is the professional judgement this chapter is really teaching. Shell pipelines
are excellent at one-liners and terrible at fifty-liners. When the pipeline needs a variable, a
loop, and error handling, it should become a Python script; when it needs a CSV with quoted
commas, `awk -F,` is already wrong and `csv` module is right.

## Cleaning a real file, end to end

`messy.csv` from a customer:

```
Date,Amount ,Customer
2026-11-01, 1200 ,Acme Ltd
2026-11-02,900, Beta Corp
2026-11-03,,Gamma
2026-11-04,1500 ,Acme Ltd
```

Goal: remove spaces around headers and values, drop the empty amount, total by customer.

```bash
$ sed "s/ *, */,/g; s/^ *//; s/ *$//" messy.csv > clean.csv
$ awk -F, "NR > 1 && \$2 != \"\" {sum[\$3] += \$2} END {for (c in sum) print sum[c], c}" clean.csv \
    | sort -nr
1500 Beta Corp
1200 Acme Ltd
```

Every step is checkable, and if the total looks wrong you can run the stages separately. That
is the discipline: **small transformations you can inspect**, rather than one clever line you
cannot debug.

:::practice "The thirty-minute text drill"
Using `messy.csv` above or any log you have:

1. Print only the header line with `head -1`.
2. Print lines where the amount is empty, using `awk -F, '$2 == ""'`.
3. Replace every space in the header with an underscore, in place, keeping a backup.
4. Count how many rows each customer has.
5. Sum the amounts by customer and sort descending.
6. Run the whole thing as a single pipeline and save the result to `summary.txt`.
:::

:::resources
WATCH | MIT Missing Semester, Lecture 2 (regex and grep section) | https://www.youtube.com/results?search_query=missing+semester+regex+grep+sed+awk | 30 min; the regex subset this chapter uses

READ | The GNU sed manual, "sed scripts" | https://www.gnu.org/software/sed/manual/sed.html | Skim the examples; do not read cover to cover

PRACTISE | RegexOne | https://regexone.com | 15 interactive exercises; enough regex to be dangerous

WATCH | awk in 20 minutes | https://www.youtube.com/results?search_query=awk+tutorial+20+minutes | Column arithmetic and the END block

READ | The AWK Programming Language, chapter 1 (free) | https://ia802309.us.archive.org/25/items/pdfy-MgN0H1joIoDVoIC7/The_AWK_Programming_Language.pdf | Chapter 1 alone is a complete introduction
:::

You can now answer questions about text. Next: turning a pipeline into something you can run
again tomorrow without remembering it.
