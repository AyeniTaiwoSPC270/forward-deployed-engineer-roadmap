# Files, paths, and CSV as data

> A file is the only part of your program that outlives the process. Treat its format as a contract, not an accident.

Sooner or later every program reads or writes a file. The professional difference is not knowing `open()` — it is knowing which directory the relative path is relative to, what happens when the file is half-written, and what a CSV does when a field contains a comma.

This chapter covers paths, reading and writing safely, CSV as a format with rules, and the shape of a data pipeline that can be re-run.

## Paths: `pathlib`, not string concatenation

```python
from pathlib import Path

data = Path("data")
report = data / "report.csv"           # joins with the right separator
report.exists()
report.suffix                          # '.csv'
report.stem                            # 'report'
report.parent                          # Path('data')
report.resolve()                       # absolute, with symlinks resolved
```

`pathlib` handles Windows backslashes, avoids `os.path.join` noise, and gives you the operations you actually want: `mkdir(parents=True, exist_ok=True)`, `glob("*.csv")`, `rglob("**/*.py")`, `iterdir()`, `stat().st_size`.

The classic bug:

```python
open("data.csv")            # relative to the CURRENT DIRECTORY
Path(__file__).parent / "data.csv"   # relative to the SCRIPT
```

Those are different files. A script started from `cron` runs with a different working directory than the same script started from your terminal, so `open("data.csv")` works in testing and fails in production. Anchor paths to something stable: the script's location, an environment variable, or an explicit CLI argument.

```python
HERE = Path(__file__).resolve().parent
DEFAULT_INPUT = HERE / "fixtures" / "sales.csv"
```

## Reading: three ways, with different memory

```python
text = Path("app.log").read_text(encoding="utf-8")      # whole file as str
lines = Path("app.log").read_text().splitlines()        # all lines in memory
for line in open("app.log", encoding="utf-8"):          # one line at a time
    ...
```

For a 4 GB log, the third is the only one that works. `read_text()` is convenient for configuration and small fixtures; streaming is for data.

Use a context manager so the handle closes even when an exception happens:

```python
with open("out.txt", "w", encoding="utf-8", newline="") as handle:
    handle.write("a\n")
```

Without `with`, a crash leaves the file open until the process exits; on Windows that can lock the file and make the next run fail.

## Writing safely

Three levels of care, in increasing order of professionalism:

```python
# 1. overwrite in place — a crash mid-write destroys the old file
Path("out.txt").write_text(text, encoding="utf-8")

# 2. write to a temporary file, then rename (atomic on the same filesystem)
tmp = Path("out.txt.tmp")
tmp.write_text(text, encoding="utf-8")
tmp.replace("out.txt")

# 3. same, plus a backup of the previous version
if Path("out.txt").exists():
    Path("out.txt").replace("out.txt.bak")
tmp.replace("out.txt")
```

The rename trick works because `replace` is atomic within a filesystem: readers see either the old file or the new one, never a half-written one. This is exactly what databases and configuration managers do, and it costs four lines.

Append mode (`"a"`) is for logs: it never truncates, and the OS appends atomically for small writes. Do not use append for data files you also rewrite; you will get duplicated headers.

## CSV is a format, not `split(",")`

```python
import csv

with open("sales.csv", newline="", encoding="utf-8") as handle:
    reader = csv.DictReader(handle)
    print(reader.fieldnames)
    for row in reader:
        print(row["region"], row["amount"])
```

`newline=""` is required: without it, Python's universal newline translation plus `csv`'s own handling produces blank lines on Windows and, worse, can split quoted fields that contain newlines.

What `csv` handles that `split(",")` does not:

- quoted fields containing commas: `"Lovelace, Ada",42`
- escaped quotes: `"She said ""hello"""`
- fields containing newlines
- different dialects: delimiter, quote character, line terminator

What `csv` does **not** handle: type conversion, whitespace in headers, BOMs, encodings, or validation. All yours.

Writing:

```python
with open("out.csv", "w", newline="", encoding="utf-8") as handle:
    writer = csv.DictWriter(handle, fieldnames=["id", "region", "amount"])
    writer.writeheader()
    writer.writerows(rows)
```

Rows must contain exactly the field names; extra keys raise `ValueError`, which is a feature.

## The BOM, and Excel

Excel on Windows writes UTF-8 with a byte-order mark (`\ufeff` at the start), and many other tools do not. The symptom is a first header that looks fine and compares unequal: `'\ufeffid' != 'id'`.

Two responses:

```python
# read files that might have a BOM
with open("sales.csv", encoding="utf-8-sig", newline="") as handle:
    ...

# or clean the key once, at the boundary
fieldnames = [name.lstrip("\ufeff") for name in reader.fieldnames]
```

Write plain UTF-8 unless the file is specifically for Excel, in which case `utf-8-sig` saves the customer a support ticket.

## Validation is part of reading

A pipeline that trusts its input is a pipeline that produces plausible garbage. Every load should answer:

1. Are the required columns present?
2. Does each row have the right number of fields?
3. Are the values the right type?
4. Are the values within range?
5. How many rows did I reject, and why?

```python
REQUIRED = {"id", "region", "amount"}

def load_rows(path: Path):
    with open(path, newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        missing = REQUIRED - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"missing columns: {sorted(missing)}")
        good, bad = [], []
        for line, row in enumerate(reader, start=2):
            try:
                good.append({
                    "id": int(row["id"]),
                    "region": row["region"].strip(),
                    "amount": float(row["amount"]),
                })
            except (TypeError, ValueError) as exc:
                bad.append({"line": line, "error": str(exc)})
        return good, bad
```

Returning both lists is the important design choice: the caller can report `142 rows loaded, 3 rejected` and write the rejects to a file. A loader that raises on the first bad row is fine for configuration and wrong for customer data.

Never silently drop bad rows. Silent drops are how a monthly report becomes 4% short and nobody notices for a year.

## A re-runnable pipeline

The shape that survives:

```
input/  raw files, never modified
work/   intermediate files, safe to delete
output/ the report, overwritten atomically
```

Rules:

- Never write into `input/`. If you must, copy first.
- Make every step idempotent: running the pipeline twice gives the same output.
- Log counts at each step: read 10,000; kept 9,870; rejected 130.
- Fail loudly at the boundary and record what was rejected.

```python
def main(argv):
    src = Path(argv[1])
    rows, rejects = load_rows(src)
    write_rejects(rejects, Path("work/rejects.csv"))
    summary = summarise(rows)
    write_atomic(Path("output/summary.json"), json.dumps(summary, indent=2))
    print(f"rows={len(rows)} rejected={len(rejects)}", file=sys.stderr)
    return 0
```

That last line is the one an operator reads at 03:00 in the job log. Make it a sentence with numbers, not a progress bar.

:::practice "Make a loader you trust"
Create `sales.csv` with: a BOM, a header ` id ,region,amount`, one row with a comma inside a quoted region, one row with `amount` = `"n/a"`, and one blank line.

Write a loader that:
- strips BOM and header whitespace;
- returns valid rows and rejected rows with line numbers;
- prints `rows=N rejected=M` to stderr;
- writes rejects to `work/rejects.csv` with the original line.

Then run it twice and confirm the output is identical.
:::

## What good looks like

Good file code uses `pathlib`, anchors paths, writes atomically, reads with an explicit encoding and `newline=""`, validates columns before rows, and reports counts. It treats the input directory as read-only and the output as disposable.

The professional habit is asking "what happens if this file is half-written, empty, or encoded differently?" before the customer's data answers it for you.

:::resources
WATCH | Files, paths, and CSV as data — lecture (search: python programming) | https://www.youtube.com/results?search_query=python+programming+files+paths+csv+data | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
