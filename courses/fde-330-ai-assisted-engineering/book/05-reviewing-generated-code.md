# 5 · Reviewing generated code

> The diff is the unit of review. Generated code fails in recognisable ways; learn the shapes and the review gets fast.

## Read the diff, not the summary

Models produce a confident summary of what they changed, and the summary is often wrong in the details that matter. "Added validation and improved error handling" can mean "added a check that rejects valid inputs and swallowed every exception". Read the diff, line by line, and treat the summary as an advertisement.

A practical review has three passes, each with a different question:

**Pass 1 — Shape (30 seconds).** Which files changed? Is the diff the size I expected? Are there changes outside the task? A generated change that touches 11 files when you asked for one is a stop sign, regardless of quality.

**Pass 2 — Semantics (2–5 minutes).** For each hunk: what does this line do, and what would break if it were wrong? Look for behaviour changes, new dependencies, changed defaults, removed checks.

**Pass 3 — Evidence (1 minute).** Does the test actually test this? Would it fail without the change? Is there a manual check I can run?

If the diff is too large for pass 2 in five minutes, the diff is too large. Split the task, not your attention.

## The seven smells

These account for most defects in generated code. Learn to see them in seconds.

**1. The invented API.** A method, parameter or module that does not exist. Verify by searching the codebase and the installed package, not by reading. Common in HTTP clients, ORM query builders, and cloud SDKs, because their public interfaces are highly regular and therefore easy to confabulate.

**2. The duplicate helper.** A new `get_user_or_404` beside the existing `get_user`. Models do not see your whole codebase and will happily recreate what exists. Search for the function name and the concept before accepting a new utility; duplicates drift and then disagree.

**3. The over-general abstraction.** A base class, a strategy pattern, a plugin registry, for a task that needed one function. Generated code loves generality because it is a common shape in public repositories. Generality you did not ask for is complexity you now maintain.

**4. The silent catch.** `except Exception: pass`, `except Exception: return None`, `catch (e) {}`. It converts a loud failure into a quiet wrong answer. Every catch must name the error it expects and do something meaningful: log with context, translate, retry, or re-raise.

**5. The defensive check for an impossible state.** `if user is None` after a query that raises when missing; `if not isinstance(x, int)` on a value the type system guarantees. Harmless individually, corrosive in aggregate: they hide the real invariant and add branches nobody tests.

**6. The comment that restates the code.** `# increment the counter` above `counter += 1`. Worse, the comment that lies: `# returns None on error` above a function that raises. Comments should explain *why*, and generated comments mostly explain *what*, which the code already says.

**7. The test that asserts nothing.** `assert result is not None`, `expect(response.status).toBeDefined()`, a snapshot test accepted without reading the snapshot. The test suite grows, confidence rises, coverage of behaviour does not.

Two more that are specific to edits: **reformatting churn** (the diff includes whitespace changes across the file, hiding the real change) and **deleted guards** (an authorisation check, a rate limit, a `try` that was protecting something).

## A worked diff

```diff
+import requests
+
 def fetch_profile(user_id):
-    resp = httpx.get(f"{BASE}/users/{user_id}", timeout=5)
+    try:
+        resp = requests.get(f"{BASE}/users/{user_id}")
+        return resp.json()
+    except Exception:
+        return None
```

Four findings in eight lines:

1. **New dependency** (`requests`) in a codebase that uses `httpx`. Violates the constraint, adds a second HTTP stack, and drops the timeout — a hang is now possible.
2. **Silent catch**: any error, including a 500, becomes `None`, indistinguishable from "user not found". The caller cannot react correctly.
3. **No status check**: `resp.json()` on a 404 body raises in `requests` only if the body is not JSON; otherwise it returns the error payload as if it were a profile.
4. **No test** in the diff, and the existing tests still pass because they mock `httpx`.

The corrected version:

```python
def fetch_profile(user_id: str) -> Profile | None:
    resp = httpx.get(f"{BASE}/users/{user_id}", timeout=5)
    if resp.status_code == 404:
        return None
    resp.raise_for_status()
    return Profile.model_validate(resp.json())
```

Same behaviour, explicit errors, one HTTP stack, the timeout preserved. The review took ninety seconds because the smells are known.

## Reviewing tests

Generated tests deserve more suspicion than generated code, because a weak test is worse than no test: it buys confidence without evidence.

Check four things:

- **Would it fail?** Mentally mutate the implementation; if the test still passes, it is not testing.
- **Does it assert the contract?** Status, body fields, error type — not just "no exception".
- **Is it deterministic?** No `sleep`, no real clock, no network, no ordering assumptions. Generated tests love `time.sleep(1)`.
- **Does it test one thing?** A test with five assertions and a name like `test_user_flow` tells you nothing when it fails.

A useful trick: ask the model to write the test, then ask it to "make this test fail by changing the implementation in the smallest way possible". The answer shows you what the test actually constrains.

## Reviewing for security

Generated code is optimistic. Look specifically for:

- Authorisation: does the new route check that this user may access this object, or only that they are logged in? Object-level checks are the most commonly missing.
- Input handling: is the query parameterised, is the path joined safely, is the HTML escaped?
- Secrets: any key, token or connection string in code or logs.
- Data exposure: does the response include fields the client should not see (internal ids, emails, `is_admin`)?
- Dependency: is the new package real, maintained, and the intended one? (Chapter 7.)

None of this is exotic. It is the ordinary review you would do for a human's code, applied consistently — which is the entire point. The author being a model changes the *frequency* of these defects, not the checklist.

## When to reject outright

Reject the whole change, rather than fixing it in review, when:

- The diff is much larger than the task.
- It changes files outside the stated scope.
- It deletes or weakens a test without explanation.
- You cannot explain a line after reading it twice.
- It introduces a dependency or a pattern the team has decided against.

Rejection is cheap and fast. Reviewing a 400-line diff hoping to catch every problem is neither. Ask for the smaller change, with the interface and the test, and review that.

## The review record

Keep a short record per significant generated change: the task, the prompt (or a link), the model and version, what you changed after generation, and what you verified. Three lines in the PR description is enough:

> Generated with model X. Changed: replaced invented `paginate_all` with `paginate`, added 404 handling, removed broad except. Verified: new pagination tests fail without the change; full suite green; manual check of empty and last page.

This record is what makes the work defensible in an audit, an interview, or an incident review. It also makes you honest: writing "verified" when you did not is harder than skipping the line.

:::resources
WATCH | Fireship — Code review in 100 seconds | https://www.youtube.com/results?search_query=fireship+code+review+100+seconds | 2 min; the vocabulary
WATCH | GitHub — Reviewing pull requests | https://www.youtube.com/results?search_query=github+reviewing+pull+requests+tutorial | 15 min; the mechanics you will use daily
READ | Google — Code review developer guide | https://google.github.io/eng-practices/review/ | the standard, written for humans
:::

:::practice "Review three diffs"
Find three merged PRs in an open-source project you use. Review each in five minutes with the seven smells as a checklist. Then read the actual review comments. Note which findings the maintainers caught that you missed, and add those patterns to your list.
:::

:::checklist
- The diff is the size I asked for.
- No invented APIs (searched, not assumed).
- No duplicate helpers.
- Every catch names an error and does something.
- Tests would fail if the code were wrong.
- Authorisation, input handling and secrets checked.
- The review record names the model and what I changed.
:::
