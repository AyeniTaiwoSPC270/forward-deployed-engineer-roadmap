# FDE-215 Marking Guide

**100 marks · pass 70 · two hours · closed book**

## Before you start

Mark question by question, not script by script. Keep the model answers open and mark all candidates' A1 together: it makes the half-mark decisions consistent, and it is much faster.

Award half marks where the reasoning is right and the vocabulary is wrong. Award nothing where the vocabulary is right and the reasoning is wrong — this paper is full of sentences that sound correct and are not ("the most specific route wins", "the catch-all handler catches the 404").

## Section weights

| Section | Marks | What it discriminates |
|---|---|---|
| A | 25 | Whether the candidate has a model of the framework or a memory of its syntax |
| B | 25 | Whether they can run the model by hand, including ties and converters |
| C | 25 | Whether they can read broken code and name the defect, not just rewrite it |
| D | 25 | Whether they can write the boring, correct version under time pressure |

## Section A — common answers and where the marks go

| Q | Full marks | Half marks | Nothing |
|---|---|---|---|
| A1 | identifies untyped param accepting `me`, and order | says "route 3, it is first" without saying why it matches | "the specific route wins" |
| A2 | 422 = semantically invalid; structured errors | says 422 without the `loc` benefit | "422 is for JSON errors" |
| A3 | per-request, per-callable+params; not across requests | per-request only | "it is a singleton" |
| A4 | `HTTPException` handler, dispatches by type | says the 404 handler wins, no reason | "the last registered wins" |
| A5 | all three headers, and why each exists | two of three | header names confused with statuses |
| A6 | position vs value | "offset is slower" | no mechanism |
| A7 | declared schema filters and documents | "response_model is for docs" | "they are the same" |
| A8 | two distinct failure modes and two fixes | one mode, one fix | "use async" alone |

For A8, `async def` is not a fix: an awaited third-party call still occupies the request. Do not award the mark for concurrency alone unless the candidate moves the work off the request path.

## Section B — trace marking

Mark the table cell by cell; a wrong status with a right route still earns the route mark only if the two are consistent (for example `404` and route `—`).

- **B1 (a)** is the discriminator. `200 / 4` is correct. `422 / 3` means the candidate believes a path parameter validates before routing — deduct all three marks for the row, not one.
- **B1 (e)** accept `307` or `308` only; `301` and `302` change the method and are not what Starlette does. Accept `200 / 1` **only** if the candidate explicitly notes the redirect is followed by the client.
- **B1 (c), (f)** require `Allow`. Unsorted `Allow` loses one mark total, not per row.
- **B2** `string_too_short` and `less_than_equal` are Pydantic v2 names. Accept v1 names (`value_error`, `type_error.integer`) only if the rest of the answer is coherent — deduct one mark.
- **B3** the order must show `get_repo` **once**. `get_settings → get_pool → get_repo → get_current_user → get_repo → me` with a note that the second is cached is full marks; without the note, −1.
- **B4** page 3 must be empty and `next` must be `null`. A candidate who returns page 3 as `[6]` has misread the limit boundary; that is −3.

## Section C — diagnosis

The mark is for naming the defect, not for the rewrite. A candidate who produces perfect corrected code but writes "the code is wrong" for the diagnosis gets at most half.

| Q | Defect to name | Marks for the fix |
|---|---|---|
| C1 | static path shadowed by parameterised path | reorder; do not add a converter and call it fixed |
| C2 | engine/pool created per request, never disposed | engine once at startup, session per request via `yield` |
| C3 | 200 for failure; message and traceback leaked | 500, generic body, log with id |
| C4 | no response model; 200 not 201; no refresh | all three, `from_attributes` on the out model |

C2 deduction: building the engine at module scope but never disposing it is worth 4/6, not 6/6 — say so in the feedback.

C3: a candidate who keeps `error_id` in the response body is correct, not over-engineering. A candidate who returns the traceback "for debugging" fails the leak marks regardless of status.

## Section D — code marking

### D1

| Element | Marks |
|---|---|
| `limit: int = Query(20, ge=1, le=100)` | 2 |
| `cursor: str \| None = None` | 1 |
| repo injected with `Depends` | 2 |
| response model with `items` / `next` / `has_more` | 3 |
| `has_more` derived from `next`, not from page length | 1 |
| decorator declares `response_model` | 1 |

Syntax errors that a linter would catch (missing `Depends`, `response_model` in the return annotation instead of the decorator) cost the element, not the question.

### D2

| Element | Marks |
|---|---|
| `NotFound` → 404 with the message | 1 |
| `Conflict` → 409 with the message | 1 |
| `RateLimited` → 429 | 1 |
| `Retry-After: 1` | 2 |
| `Exception` → 500 | 1 |
| generic body, no exception text | 2 |
| registration shown (`@app.exception_handler`) | 1 |

### D3

| Element | Marks |
|---|---|
| `POST` asserts `201` and reads `id` | 2 |
| `GET` unknown id asserts `404` and a string `detail` | 2 |
| fixture creates a client and applies an override | 1 |
| isolation explained (rollback, fresh database, or `clear()`) | 1 |

A test that asserts `response.status_code == 404` but never touches the body gets 1 of the 2 for that assertion: the contract includes the body.

## Applying the bands

| Score | Band | Action |
|---|---|---|
| 85–100 | Distinction | Move on; the project work is the next constraint |
| 70–84 | Merit | Re-read the weak section's chapters before the next course |
| 55–69 | Refer | Rewrite the failed labs, then resit after 48 hours |
| 0–54 | Fail | Re-do the course book and labs; do not resit immediately |

A Refer on Section C specifically means the candidate can write code but cannot read it, which is the single most expensive gap in a forward-deployed engineer. Prescribe the lab-04 error work and a code review of any real open-source FastAPI service before resitting.

## Feedback that is worth writing

Two sentences per section, maximum: the one thing that lost the most marks, and the one thing that was better than expected. "You handled every error path except the 405 `Allow` header" is useful. "Good effort, revise chapter 6" is not.
