# 2 · Specifying the task

> A prompt is not a wish. It is a work order: goal, context, interface, constraints, and the test that decides whether the job is done.

## The five parts

Every request that produces usable code has the same five parts. Leave one out and the model fills the gap with a guess — always a reasonable guess, usually not yours.

**Goal.** One sentence, in the language of the business, not the language of code. "Customers can retry a failed payment without creating a duplicate charge." If you cannot write that sentence, you do not yet know what you are building, and no model can help.

**Context.** The files, the schema, the conventions, the error type, the version. Not the whole repository: the two files that matter, the interface you must match, one example of the pattern you want followed.

**Interface.** Exact names, signatures, types, return values, exceptions. This is the single highest-value part of the request, because it converts "write something" into "fill in this shape", and shape is what models are best at.

**Constraints.** What must not change: no new dependencies, stdlib only, no `match` statements, keep the existing public API, do not touch the migrations.

**Definition of done.** The command that must pass, the tests that must exist, the behaviour at the edges. This is the part beginners omit and professionals write first.

A request missing the interface produces a plausible function with the wrong name. A request missing the definition of done produces code that "looks right" and has never been run. A request missing the constraints produces a refactor you did not ask for.

## Bad, better, good

Here is the same task at three levels.

**Bad.**

> Add pagination to the users endpoint.

What happens: the model invents a `page`/`page_size` scheme, adds a `total_pages` field, changes the response envelope, writes no tests, and possibly breaks three clients. Every decision was made by the model, silently.

**Better.**

> Add cursor pagination to `GET /users` in `api/users.py`. Use `limit` (default 50, max 200) and `cursor` (opaque string, base64 of the last id). Return `{"items": [...], "next_cursor": "..."}`. Keep the existing response model. No new dependencies.

Now the shape is fixed. What is still missing: what happens with an invalid cursor, whether the cursor is stable under inserts, and the test that proves it.

**Good.**

> In `api/users.py`, change `list_users` to cursor pagination.
>
> Goal: a client can page through 100k users without duplicates or gaps while new users are being inserted.
>
> Interface:
> `async def list_users(limit: int = 50, cursor: str | None = None) -> UserPage`
> `limit` is clamped to 1..200; values outside are clamped, not rejected.
> `cursor` is base64 of `"<created_at_iso>|<id>"`. An unparseable cursor raises `InvalidCursor` (already defined in `api/errors.py`).
> `UserPage` already exists in `api/schemas.py` with `items` and `next_cursor`.
>
> Constraints: keyset pagination on `(created_at, id)`, descending. No `OFFSET`. No new dependencies. Do not change the schema or the route decorator.
>
> Done when: `pytest tests/test_users_pagination.py -q` passes, including: empty table returns `next_cursor=None`; a full page returns a cursor; paging twice returns disjoint sets when a row is inserted between calls; `limit=0` clamps to 1; garbage cursor raises `InvalidCursor`.
>
> Show me the test file first, then the implementation.

The last line matters. Asking for tests first forces the model to commit to behaviour before it commits to code, and gives you something cheap to review.

## Interface first, implementation second

A model writing an implementation makes a hundred small interface decisions implicitly: argument order, error type, whether it mutates, whether it is async, what it returns on empty. Reviewing those decisions after the fact is expensive. Declaring them before is nearly free.

Write the signature, the docstring, and one call site. Then ask for the body. In Python:

```python
def apply_discount(total_cents: int, code: str | None, now: datetime) -> int:
    """Return the discounted total in cents.

    Rules: no code -> total unchanged. Unknown code -> raise UnknownCode.
    Expired code -> raise ExpiredCode. Percentage codes round half up.
    Never return a negative total; clamp at zero.
    """
```

Five sentences of specification eliminate maybe forty lines of guessing, and every one of those sentences becomes a test. The docstring is not documentation written after the fact; it is the contract the model is asked to satisfy.

## Show, don't describe

Models imitate. If you describe a convention in prose, you get an approximation; if you show one example, you get the convention. Compare:

> "Use our repository pattern."

against

> "Follow the pattern in `repositories/orders.py`: a class with `__init__(self, session: AsyncSession)`, async methods, no business logic, returns domain models, raises `NotFound` from `app/errors.py`."

The second is shorter and produces code that fits. Keep a "golden file" per layer — one repository, one route, one test — and paste it. It is the cheapest context you will ever spend.

The same applies to tests. One existing test file showing your fixture style, your naming, and your assertion library is worth a page of instructions about "our testing philosophy".

## Constraints are the specification of what not to do

Constraints are not decoration; they are the failure modes you have already paid for. A good constraint list is short, absolute, and testable:

- No new dependencies. (Testable: `git diff requirements.txt` is empty.)
- Python 3.11, stdlib plus the packages already imported in this module.
- Do not modify files outside `api/`.
- Keep the public function names; other modules import them.
- No `except Exception`; catch the specific errors in `api/errors.py`.
- No logging of request bodies (they contain PII).

Each line maps to a review check. A constraint you cannot check is a preference, and preferences get ignored under pressure.

## Definition of done

"Done" is a command, not a feeling. Three levels, in increasing cost:

1. **Runs**: `python -m app` starts and the route responds.
2. **Passes**: `pytest tests/test_users_pagination.py -q` is green, and the new tests failed before the change.
3. **Behaves**: the four edge cases in the specification are covered by named tests.

Write level 3 into the prompt as a list. The model will generate exactly those tests, which is useful twice: you get the tests, and you discover whether the model understood the specification. If it writes a test asserting the opposite of what you meant, the specification was ambiguous — fix it before the code exists.

## Size the work

A request that produces 400 lines cannot be reviewed carefully, and unreviewed code is a liability no matter who wrote it. Keep requests to one behaviour, one file, one test. If the task is bigger, split it:

1. Write the failing test yourself (you, not the model).
2. Ask for the minimal implementation that passes.
3. Ask for the refactor separately, with the suite green as the guard.

Small requests also fail cheaply. A wrong 20-line function costs a minute; a wrong 400-line module costs an afternoon and a lesson about scope.

## The specification is the artefact

In a client engagement, the specification you write is a deliverable. It is what you hand over when you leave, what the next engineer reads, and what protects you when someone asks why the system behaves this way. The fact that a model typed the implementation is incidental; the specification is the engineering.

This is why the labs in this course grade your prompts, not just your code. A prompt that produced working code by luck is not reproducible. A prompt that states the interface, the constraints and the tests is a procedure someone else can run — including you, in six months, on a different model.

:::resources
WATCH | ArjanCodes — How to write better prompts for code | https://www.youtube.com/results?search_query=arjancodes+prompt+engineering+for+code | 20 min; interface-first requests in practice
WATCH | OpenAI — Prompt engineering guide walkthrough | https://www.youtube.com/results?search_query=openai+prompt+engineering+guide+walkthrough | 25 min; structure, examples, and delimiters
READ | Anthropic — "Be clear and direct" | https://docs.anthropic.com/en/docs/build-with-claude/prompt-engineering/be-clear-and-direct | the same advice from a vendor, with examples
:::

:::practice "Three specifications"
Write full five-part specifications for: (a) a function that splits a full name into first and last, (b) a route that soft-deletes a project, (c) a script that reports stale branches. For each, write the definition of done as a list of named tests before writing any prompt. Then generate (a) and compare the model's tests with yours.
:::

:::checklist
- Goal in business language, one sentence.
- Interface declared exactly, including errors.
- Constraints are absolute and checkable.
- Definition of done is a command plus named edge cases.
- The request is small enough to review line by line.
:::
