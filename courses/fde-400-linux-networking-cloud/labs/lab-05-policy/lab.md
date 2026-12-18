# Lab 5 — Reading a policy as a sentence

**3 hours · 27 hidden tests · pass 70**

Build `policy.py`: match wildcards, evaluate an allow-list where deny always wins, explain which statement decided, and flag the statements a security review will reject.

## Interface

```python
def matches(pattern, value) -> bool
def matches_action(pattern, action) -> bool
def validate_statement(statement) -> dict
def evaluate(statements, action, resource) -> str
def explain(statements, action, resource) -> str
def is_public_principal(statement) -> bool
def risk_flags(statements) -> list
```

## Rules

- Wildcards are `*` (any run of characters) and `?` (one character). `matches` is case-sensitive; `matches_action` is case-insensitive.
- A pattern may be a list; any match wins.
- Statements accept both lower-case keys (`effect`, `action`, `resource`) and the cloud form (`Effect`, `Action`, `Resource`).
- `evaluate` returns `deny`, `allow` or `implicit-deny`. A matching deny wins over any allow, whatever the order.
- `validate_statement` raises on a missing or invalid effect, an empty action, an empty resource, or a non-string entry.
- `explain` names the deciding statement by its 1-based position, or says `no statement matched: implicit deny`.
- `risk_flags` reports an allow of every action, an allow of every resource, and a public principal.

## Why this lab exists

`AccessDenied` with a policy that looks correct is usually a deny somewhere else, a resource path mismatch, or a boundary. Writing the evaluation order yourself makes the console readable.

## Tests check

Exact and wildcard matching, the `?` wildcard, list patterns, empty patterns, action case-insensitivity, malformed actions, allow, implicit deny, resource mismatch, deny beating an earlier and a later allow, non-list input, all validation failures, both explain forms, public and named principals, and three risk-flag cases.

:::checklist
- I read a policy as "may do X on Y, except Z".
- I know deny wins regardless of order.
- I check the resource path before I ask for more permission.
:::
