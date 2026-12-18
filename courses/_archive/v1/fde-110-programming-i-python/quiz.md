# FDE-110 · Quizzes & Exam

**Rules:** 20 minutes each, closed book, no AI, no interpreter. Write code answers by hand in `work/FDE-110/<ID>/answers.md`. Key in `quiz-key.md` — open only after submitting.

---

## `Q1` · Types, containers, control flow · 10 pts · W6

10 questions · 1 pt each.

1. What does `"3" + "4"` evaluate to, and what does `3 + 4` evaluate to?
2. What is the difference between a list and a tuple? Give one reason to choose each.
3. Predict the output:
   ```python
   a = [1, 2, 3]
   b = a
   b.append(4)
   print(a)
   ```
4. Why does the above happen, and what would you write instead to copy the list?
5. What does `print(bool("False"))` output, and why?
6. What is the result of `[1,2,3][1:]` and `[1,2,3][::-1]`?
7. When is a `dict` the right structure over a list of tuples?
8. What is wrong with this loop?
   ```python
   for i in range(len(items)):
       if items[i] == target:
           items.remove(items[i])
   ```
9. What does `x is None` test that `x == None` does not?
10. Write a one-line expression that returns the keys of `d` whose value is greater than 10.

---

## `Q2` · Errors, files, CLI · 10 pts · W9

10 questions · 1 pt each.

1. Name three exceptions you have actually hit, and what causes each.
2. What is the difference between `except Exception` and `except (ValueError, KeyError)` — and why does the second matter?
3. When does the `finally` block run? Give a case where it matters.
4. What is the difference between `open("f.txt", "w")` and `open("f.txt", "a")`?
5. Why prefer `with open(...) as f:` over `f = open(...)`?
6. What does a program's exit code communicate, and what should a CLI return on success?
7. What does `argparse` give you that `sys.argv` does not?
8. Why is `except: pass` dangerous? Give a concrete failure it would hide.
9. What is the difference between `raise` and `raise ValueError("bad input") from e`?
10. Your script reads a 4 GB file and gets killed. Name two fixes.

---

## `E1` · Exam · 10 pts · W11

45 minutes · closed book. Three parts.

**Part A — Find the bugs (6 pts).** This program should sum positive numbers from a file and print the total. It has three bugs.

```python
def total_from_file(path):
    total = 0
    f = open(path)
    for line in f.readlines():
        value = int(line)
        if value > 0
            total += value
    return total

print(total_from_file("numbers.txt"))
```

For each bug: the line, what goes wrong, and the fix.

**Part B — Predict output (2 pts).**
```python
def add(item, bucket=[]):
    bucket.append(item)
    return bucket

print(add(1))
print(add(2))
print(add(3, []))
```

**Part C — Write it (2 pts).** Write a function `count_words(text)` that returns a dict of word → count, lowercased, punctuation stripped. Six lines or fewer.

---

## Marking

Self-mark `Q1`/`Q2` with the key; `E1` has a rubric in `quiz-key.md`. Log both in `LEARNER-DASHBOARD.md`.
