# Lab 4 — Match selectors against a DOM

**5 hours · 19 hidden tests · pass 70**

## Goal

Build `selectors.py`: a matcher for compounds, descendants (` `) and children (`>`), reporting matching nodes in document order. It is the matching half of the cascade.

## Required interface

```
python selectors.py <dom.json> "<selector>"
```

```json
{"key": "card", "tag": "article", "classes": ["card"],
 "children": [{"key": "title", "tag": "h2", "children": []}]}
```

Output: `{"selector": "article h2", "matches": ["title"]}` in pre-order.

Grammar: `compound (combinator compound)*`; a compound is an optional tag or `*`, any number of `.class`, at most one `#id`.

## Rules

- Match right-to-left: rightmost compound on the node, ancestors for the rest.
- `div > p` and `div>p` are equivalent.
- Nodes without a `key` report their pre-order index as a string.
- Exit `0` ok, `64` usage, `65` bad DOM, `70` bad selector.
- Reject `[`, `:`, `,`, `+`, `~`, leading/trailing/double combinators with exit 70.

## Errors

Missing args → 64. Invalid JSON, root without `tag`, non-list `children` → 65. Unsupported selector characters or empty selector → 70. stdout empty on failure.

## Acceptance criteria

1. Tag, class, id and compound matching; a compound requires all classes.
2. Descendant matches any depth; child matches direct children only.
3. Mixed combinators resolve: `div > main article > h2`.
4. Results in document order; no match is `[]`.
5. A missing ancestor yields no match, not an error.
6. Exit codes exact.

## Marking

Compound matching 25 · descendant vs child 30 · mixed and ordering 20 · universal and edge cases 10 · errors 15.

## Hint ladder

1. Validate characters before tokenising.
2. Walk with `(node, ancestors)` and yield before recursing.
3. `matches()`: check the last compound, then the nearest ancestor for `>` or any ancestor for a space.
4. Document order falls out of the traversal.
5. Default keys to `str(index)`.
6. Validate the selector before matching at all.

## Fixtures

`fixtures/dom.json` — a page tree with two `p.note` elements, a nested article and a nav link.

## Professional detail

Browsers match right-to-left and index by id and class because a naive matcher is `O(nodes × selector)`. The same cost appears in a loop over 10,000 rows that calls `querySelector` each time.
