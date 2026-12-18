# Lab 2 — Validation at the boundary

**5 hours · 27 hidden tests · pass 70**

## Goal

Build `validate.py`: take a schema and an untrusted body, and return either a clean typed value or a list of precise, field-addressed errors. Every request body in a real service passes through something like this before a line of business logic runs. Get it wrong and bad data reaches your database; get the errors wrong and your frontend cannot tell the user which field to fix.

## Required interface

```
python validate.py <input.json>
```

```json
{"schema": {"type": "object", "fields": {"title": {"type": "string"}}, "required": ["title"]},
 "body": {"title": "Printer on fire"}}
```

stdout on success:

```json
{"ok": true, "value": {"title": "Printer on fire"}, "errors": []}
```

stdout on failure:

```json
{"ok": false, "value": null,
 "errors": [{"loc": ["title"], "type": "min_length",
             "msg": "String should have at least 3 characters"}]}
```

Exit `0` for both outcomes. `64` for usage, `65` for bad input — a schema that cannot be compiled is bad *input*, not a validation failure.

## Schema language

A node is an object with `"type"` plus constraints.

| Type | Constraints | Notes |
|---|---|---|
| `object` | `fields`, `required`, `extra` (`forbid` default, or `ignore`) | `fields` maps name → node |
| `array` | `items`, `min_items`, `max_items` | `items` optional |
| `string` | `min_length`, `max_length`, `pattern` | `pattern` is a **full** match |
| `integer` | `ge`, `le` | strict: `2.0` and `true` are not integers |
| `number` | `ge`, `le` | accepts int and float, never bool |
| `boolean` | — | |

Any node may have `"enum"` (list of allowed JSON values) and `"nullable": true`.

## The rules

1. **Failure is total.** Any error and `ok` is `false` with `value: null`. You do not return a half-validated body.
2. **Report every error you can**, not just the first. A form with three mistakes should produce three errors in one round trip.
3. **`loc` is a list of path segments**, root first: field names for objects, **string** indexes for arrays (`["labels", "1"]`), and `[]` for the root value.
4. **Order is deterministic:** fields in declaration order, not alphabetical and not input order. Within a field: type, then `enum`, then the constraints in the order this document lists them.
5. **`missing` is its own error type** — `"Field required"` at the field's location. Absent optional fields stay absent; do not invent defaults.
6. **`extra_forbidden`** names the offending field. With `extra: "ignore"`, unknown fields are dropped from `value` silently.
7. **Type mismatch stops that node.** No constraint errors for a value of the wrong type — one `string_type` is enough.
8. **`null` is a type error unless `nullable`**, in which case it short-circuits the node.

Error type names: `missing`, `extra_forbidden`, `<type>_type`, `enum`, `min_length`, `max_length`, `pattern`, `ge`, `le`, `min_items`, `max_items`. Message strings are given exactly in the tests where they matter.

:::box warn "`isinstance(True, int)`"
Python's `bool` subclasses `int`, so `priority: true` will sail through a naive integer check and arrive in your database as `1`. Check bool **before** numeric types — in both `integer` and `number`. The tests fail you for this specifically because it is the classic validation hole.
:::

:::box note "Why full-match patterns?"
`re.search("v\\d+", "version9")` matches, and you would accept it. `re.fullmatch` does not. A schema pattern is a whole-value rule; use `fullmatch`, and compile every pattern once at schema-check time so a typo is a `65` before any request is touched.
:::

## Bad input (`65`)

- file missing or not JSON; missing `schema` or `body` key (a `null` **body** is fine — it is `body`, the key, that must exist);
- a node that is not an object, or has an unknown `type`;
- `fields` not an object, `required` not a list of strings;
- a `pattern` that does not compile.

## Definition of done

- 27 tests green from a clean copy of your solution.
- You can explain why `value` is `null` on failure, why indexes in `loc` are strings, and why the schema is validated before the body.

## Solution notes

The reference implementation recurses and returns the validated value, appending to a shared `errors` list. Two details keep it honest: `enum` membership is compared on canonical JSON (so `true` never equals `1`), and the object branch builds a fresh dict, which is what makes `extra: "ignore"` a one-line consequence rather than a special case.
