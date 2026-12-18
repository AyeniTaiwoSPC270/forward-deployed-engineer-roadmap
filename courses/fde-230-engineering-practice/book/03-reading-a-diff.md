# Reading a diff

> Most bugs are visible in the diff. That is the point of reading it before the tests.

Tests check the behaviour you thought to describe. A diff shows the behaviour you actually wrote. The two are rarely identical, and the gap is where defects live: the extra branch nobody tested, the broad `except`, the config default that changed, the file that was added but never imported.

This chapter is a method for reading a unified diff quickly and suspiciously.

## The anatomy

```
diff --git a/src/pricing.py b/src/pricing.py
index 3f2a1c1..9b7e2d4 100644
--- a/src/pricing.py
+++ b/src/pricing.py
@@ -12,7 +12,9 @@ def total(items):
     subtotal = 0
     for item in items:
         subtotal += item["qty"] * item["unit_cents"]
+    if subtotal < 0:
+        raise ValueError("negative total")
     return subtotal
```

Read the header first: file names, then `@@ -12,7 +12,9 @@` — seven lines of old context, nine of new, starting at line 12. The hunk header also carries the enclosing function, which tells you where you are without scrolling.

Then read only the `+` and `-` lines, in order. Context lines are there to locate the change, not to be re-read. A practised reader can review 200 lines of diff in ten minutes precisely because they ignore most of it.

## Seven things to look for

**1. Deleted lines you did not expect.** A refactor that quietly removes a validation, a timeout, a log line, or a `raise` is the most common production regression. Ask of every `-`: was this deliberate, and is it tested?

**2. New branches without new tests.** Count `if`/`elif`/`else`/`except` added and compare with added tests. Not one-to-one, but a new error branch with no test is a claim nobody checks.

**3. Changed defaults.** `timeout=5` becoming `timeout=None`, `verify=True` becoming `verify=False`, an environment variable falling back to a production URL. These lines are two characters wide and change behaviour globally.

**4. Broad exception handling.** `except Exception:` around a new block swallows the error you most need. Look at what is inside the `try`, and whether the handler logs and re-raises or silently continues.

**5. Data and migrations.** Any change that alters existing rows, drops a column, or adds a `NOT NULL` without a default is irreversible in a way code is not. Read these four times.

**6. Secrets and debug leftovers.** `print(`, `console.log(`, `TODO`, `FIXME`, `XXX`, hard-coded tokens, `.env` files, keys in test fixtures. A secret in a commit is a rotation, not a revert.

**7. The blast radius.** Imports of the changed module, callers of the changed function, consumers of the changed event. If the diff touches a shared utility, the review is not 40 lines; it is the 40 lines plus everyone who depends on them.

:::box note "Two questions that find most bugs"

*What happens on the second call?* Idempotency, duplicate requests, retries, double submits.

*What happens when it fails halfway?* Partial writes, orphaned rows, a charge without an order. A diff that answers both has usually thought about production.

:::

## Size is a smell with a number

Review effectiveness falls off a cliff somewhere between 200 and 400 changed lines. Above that, reviewers skim, and skimmed reviews approve bugs with confidence. This is not a moral failing; it is attention.

Practical rules that follow:

- One logical change per pull request. A rename plus a behaviour change is two pull requests.
- Refactors separate from features. A pure move is reviewable at a glance; mixed with logic, nothing is.
- If a change must be large (a dependency upgrade, a framework migration), say so and add a reading guide: "files 1–6 are mechanical, review `client.py` carefully".
- Generated files, lockfiles, and vendored code get excluded from review with a note, not silently included to inflate the diff.

## The self-review pass

Before requesting review, open your own diff and read it as a stranger. You are looking for three things:

1. **Files you did not mean to change** — the editor config, the lockfile, a stray `.pyc`.
2. **Lines you meant to delete** — the debug print, the commented block, the old implementation left below the new one.
3. **The description's claims.** Does the diff actually do what the description says? If not, fix one of them.

This pass takes five minutes and catches something roughly every time. It is the highest-return ritual in this book.

:::terminal
$ git diff --check          # whitespace errors
$ git diff --stat           # size and files
$ git diff --name-only | grep -E '\.(env|pem|key)$'   # nothing should print
$ git status --short        # untracked files you forgot
:::

## Reading a diff you did not write

When you inherit a change — a contractor's pull request, a colleague's hotfix at 18:00 — read it in this order: description, tests, interfaces, then the body. Ask one question in the thread even if you approve; the answer is the knowledge transfer.

And when you read a diff in an incident, read the *last* merged diff first. The cause is usually in the most recent change, and the fastest path to a diagnosis is often the fastest path to a revert.

:::practice
Find an open-source pull request of 100–300 lines. Read it as a stranger using the seven checks. Write five comments: two `nit:`, one `question:`, one `blocking:`, and one that praises a specific good decision. Compare your findings with the actual review thread.
:::

:::resources
WATCH | Reading a diff — lecture (search: software engineering practice) | https://www.youtube.com/results?search_query=software+engineering+practice+reading+diff | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I read the header, then only `+` and `-` lines.
- I checked deleted lines and changed defaults.
- I counted new branches against new tests.
- I sized the diff before reading it.
- I did a self-review pass before requesting review.
:::
