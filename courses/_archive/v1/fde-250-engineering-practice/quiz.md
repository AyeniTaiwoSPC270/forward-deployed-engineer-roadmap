# FDE-250 · Quiz & Exam

**Rules:** `Q1` 20 min closed book; `E1` 60 min, diff and CI log provided. Key in `quiz-key.md`.

## `Q1` · Git, testing, CI · 10 pts · W51 Fri

10 questions · 1 pt each.

1. You committed to `main` by mistake and pushed. What are the two safe options, and which do you choose on a shared branch?
2. What does `git reflog` let you recover that `git log` cannot?
3. What makes a commit message good? Name the three parts.
4. Why is `rebase` dangerous on a shared branch?
5. Name the three levels of the test pyramid and what each is good at catching.
6. When is a mock the wrong choice?
7. What makes a test flaky, and why is a flaky test worse than no test?
8. Your CI is red but it passes locally. Name three likely causes.
9. What should a PR description contain, in order?
10. Why gate a deploy on tests rather than trusting the author?

## `E1` · Exam · 20 pts · W52 Fri

60 minutes. You are given a pull request: a diff (about 120 lines), a description, and a CI log showing a failed job.

1. **(10)** Write 5 review comments. Each must reference a specific line and say what is wrong *and* why it matters.
2. **(4)** Say which single comment is blocking, and why that one.
3. **(3)** Give a verdict: approve or request changes, in one sentence.
4. **(3)** From the CI log: state the failing step, the actual error line, and the most likely cause.

**Seeded issues** (find what you can): an unhandled `None`, a test asserting on a mock rather than behaviour, `except: pass`, a missing migration, an unrelated reformat hiding the real change, and a hardcoded value that should be a config entry.
