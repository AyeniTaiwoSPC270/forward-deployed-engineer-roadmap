# Lab 5 — A runtime parser with field errors

**6 hours · 26 hidden tests · pass 70**

## Goal

Build `parse.py`: the runtime half of every type you have written this month. A JSON Schema-style document describes what a payload must be; the parser either returns the value or **every** field error, with the path that produced it. Types check code; this checks data, and the two must agree.

## Required interface

```
python parse.py <schema.json> <data.json>
```

Success — exit `0`, stdout:

```json
{"ok": true, "value": {...}}
```

Failure — exit `65`, stdout, and a one-line summary on stderr:

```json
{"ok": false, "errors": [{"path": "$.lines[0].qty", "code": "min"}]}
```

All errors are collected, then sorted by path, then by code. Nothing short-circuits: a payload with six problems reports six.

## The schema language

| Schema | Meaning |
|---|---|
| `{"type":"string"}` | a string |
| `{"type":"integer"}` | an integer (booleans are **not** integers) |
| `{"type":"number"}` | an integer or float, not a boolean |
| `{"type":"boolean"}`, `{"type":"null"}` | exactly those |
| `{"type":"array","items":S}` | every item matches `S` |
| `{"type":"object","fields":{...}}` | each field matches its schema |
| `{"type":"union","of":[S,S]}` | at least two alternatives |

Constraints:

| Constraint | Applies to | Error code |
|---|---|---|
| `enum: ["a"]` | string | `enum` |
| `min_length`, `max_length` | string | `min-length`, `max-length` |
| `min`, `max` | integer, number | `min`, `max` |
| `min_items`, `max_items` | array | `min-items`, `max-items` |
| `optional: ["k"]` | object | — |
| `additional: false` | object | `unexpected` per extra key |

`additional` defaults to `true`; `optional` defaults to `[]` and every listed key must be a real field.

## Error codes

`missing`, `unexpected`, `expected-string`, `expected-integer`, `expected-number`, `expected-boolean`, `expected-null`, `expected-array`, `expected-object`, `enum`, `min-length`, `max-length`, `min`, `max`, `min-items`, `max-items`, `union`.

## Paths

`$` at the root, `.key` for a field, `[i]` for an array index: `$.items[1].price`, `$[1]`. A missing field is reported at the path it would have occupied (`$.total`), and an unexpected key at its own path.

## Unions

Try each alternative with a **local** error list. The first alternative that produces no errors wins and its value is returned. If none match, emit exactly one `union` error at that path — never the errors of the failed attempts, which describe requirements the caller did not make.

## Errors (exit 65, empty stdout)

Two arguments required (else 64). Unreadable file, invalid JSON in either file, a schema that is not an object, an unknown `type`, a non-numeric `min`/`max`, a negative or non-integer `min_length`/`max_length`/`min_items`/`max_items`, an `enum` that is not a non-empty list of strings, `enum` on a non-string, a missing `fields`, `optional` not a list or naming an unknown field, a non-boolean `additional`, a union with fewer than two schemas, a missing `items`. The message names the schema location (`schema.lines.items: unknown type 'date'`).

## Acceptance criteria

1. Valid documents round-trip unchanged, including null, booleans and empty objects.
2. Every type error has the right code and path; indexing appears as `[i]`.
3. `integer` rejects `1.5` and `true`; `number` accepts `3`.
4. Missing, optional and unexpected fields behave exactly as specified.
5. Every constraint reports its own code.
6. Nested errors are collected, sorted, and all reported.
7. Unions hide internal failures and emit one `union` error when nothing matches.
8. Invalid schemas exit 65 with empty stdout; exact codes for usage.

## Marking

Types and paths 20 · objects and optionality 20 · constraints 15 · arrays and nesting 20 · unions 15 · schema validation and exit codes 10.

## Hint ladder

1. `parse(value, schema, path, errors) -> value`; append errors, never raise for a data problem.
2. Keep a separate `check_schema` pass. A bad schema is a bug in the caller's code, not a data error, and mixing the two produces nonsense messages.
3. Give unions their own `errors` list and discard it unless every alternative failed.
4. Sort once at the end with a key of `(path, code)`. Sorting during collection will not survive nested arrays.
5. `isinstance(True, int)` is `True` in Python. Every numeric check needs the boolean guard.
6. Run the fixtures, not just the tests: `fixtures/order.json` is valid, `fixtures/broken.json` has six errors you should be able to name before running.

## Fixtures

`schema.json` (an invoice), `order.json` (valid) and `broken.json` (six errors: `min-length`, `enum`, `min`, `unexpected`, and two inside `lines[0]`).

## Professional detail

This is the boundary the whole course has been pointing at: `JSON.parse` gives you `any`, and the only honest thing to do with it is parse it into a type or refuse it with reasons. Every API client, config loader and webhook handler in your career is this lab with different field names.
