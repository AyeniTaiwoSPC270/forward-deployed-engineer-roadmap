# Examination paper

> **Two hours. Closed book. 100 marks. Pass mark 70.** Answer every question. Where a question asks for a sentence, one sentence is enough and two may cost you the mark for padding.

Name: ______________________  Date: ____________  Score: ______ / 100

## Section A — Ten short answers (20 marks, 2 each)

One or two sentences each. No marks for restating the question.

**A1.** Name the four verbs of forward deployed engineering and give one reason each one cannot be skipped.

**A2.** A customer says "the spreadsheet is slow". Give the question you would ask before opening a code editor, and say why.

**A3.** What is the difference between a process and a program?

**A4.** Explain, in one sentence, why a laptop with 4 GB of memory struggles to run Docker Desktop, a database and a browser at once.

**A5.** What does DNS do, and what does the user see when it fails?

**A6.** Port 443 is closed by a firewall. Describe the symptom, and distinguish it from the symptom of a wrong password.

**A7.** What does `401` mean, and how does it differ from `403`?

**A8.** Name the three kinds of program error and say which one has no error message.

**A9.** What is the difference between stdout and stderr, and why does a log file that mixes them cause problems?

**A10.** Why is floating point a bad choice for storing money? Give the smallest example you know.

## Section B — Concepts (25 marks)

**B1. (8 marks)** Describe the five moves of a web request, in order, naming what each one does and one failure that belongs to it.

**B2. (6 marks)** A colleague says "the certificate is fine, the site loads". Explain two different situations in which a certificate is *not* fine while the page still loads, and who would notice.

**B3. (6 marks)** Explain the difference between a syntax error, a runtime error and a logic error, using one example of each from your own week-2 lab. For each, say how you found it.

**B4. (5 marks)** Why does the book insist that a report which "looks plausible" is more dangerous than one that crashes? Answer in terms of who reads the output and what they do next.

## Section C — Trace the failure (20 marks, 5 each)

For each symptom, name the stage of the request where the failure most likely sits, and the first command or browser action you would take. One line each; no essays.

**C1.** The browser shows "This site can't be reached" after a long pause, and the same URL works on your phone's mobile data.

**C2.** The page loads instantly but shows a template placeholder instead of the customer's name.

**C3.** `curl` returns `502 Bad Gateway`.

**C4.** A Python script that calls the company's API fails with `SSLCertVerificationError` while the browser shows the site normally.

## Section D — Reading code (20 marks)

Read this program.

```python
import csv
from collections import defaultdict

def load(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))

def totals(rows):
    result = defaultdict(float)
    for row in rows:
        result[row["date"]] += int(row["qty"]) * float(row["unit_price"])
    return result

if __name__ == "__main__":
    rows = load("orders.csv")
    for day, total in totals(rows):
        print(day, total)
```

**D1. (4 marks)** This program does not do what the author intended. Explain what actually happens on the `for` loop line, and why.

**D2. (4 marks)** It crashes on a file containing a row with a blank `unit_price`. Name the exception and the line.

**D3. (6 marks)** Fix the loop so the report prints correctly, sorted by date. Write only the corrected lines.

**D4. (6 marks)** A customer's file has 400,000 rows and 12 GB of free disk but only 2 GB of free memory. Which line in `load` is the problem, and what would you change? Two sentences.

## Section E — Write code (15 marks)

Write a function and a test. No partial credit for pseudocode; it must run.

```python
def daily_summary(rows: list[dict]) -> list[tuple[str, int, float]]:
    """rows: dicts with 'date', 'qty' (str), 'unit_price' (str).
    Return [(date, order_count, revenue)] sorted by date.
    Skip rows whose qty or unit_price cannot be converted to a positive number.
    """
```

**E1. (10 marks)** Implement `daily_summary`.

**E2. (5 marks)** Write one pytest test that proves a row with `qty="0"` is skipped and that the revenue for a valid day is correct.

---

**End of paper.** Check that you have answered all 20 questions. Marks are awarded for
precision, not length: a correct one-sentence answer to a five-mark question earns five.
