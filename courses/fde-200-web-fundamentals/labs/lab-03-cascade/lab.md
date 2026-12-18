# Lab 3 — Resolve the cascade

**4 hours · 17 hidden tests · pass 70**

## Goal

Build `cascade.py`: given simple CSS rules and one element, report the winning declaration per property and the specificity that won. It is the algorithm from chapter 5, written down.

## Required interface

```
python cascade.py <input.json>
```

```json
{"rules": [{"selector": "p.note", "declarations": {"color": "purple"}, "important": false}],
 "element": {"tag": "p", "id": "intro", "classes": ["note"], "inline": {"color": "green"}}}
```

Output: `{"computed": {"color": {"value": "green", "source": "inline", "specificity": [0,0,0], "important": false}}, "matched": 1}`.

Selectors are a single compound: optional tag, any `.class`, at most one `#id`. Combinators, pseudo-classes and attribute selectors are exit 65, not a silent mismatch.

## Rules

- Specificity `[ids, classes, tags]`, compared lexicographically.
- Rank `(tier, specificity, source_index)`: tier 1 normal author, 2 inline, 3 author `!important`.
- Later rule wins ties; inline beats author normal but not `!important`.
- `matched` counts matching rules, not winners.
- Exit `0` ok, `64` usage, `65` bad input.

## Errors

Missing args → 64. Bad JSON, missing `rules`/`element`/`element.tag`, non-object declarations, non-boolean `important`, unsupported selector syntax → 65.

## Acceptance criteria

1. `#intro` beats `.note` beats `p`, regardless of order.
2. `#intro.note` beats `p.note`.
3. Equal specificity: the later rule wins.
4. Inline beats normal author; `!important` beats inline.
5. Properties resolve independently; custom properties pass through.
6. `matched` is a match count.
7. Exit codes exact.

## Marking

Specificity and ordering 35 · inline and important 25 · matching and pass-through 25 · validation 15.

## Hint ladder

1. Parse a compound into three sets; reject anything else.
2. Match first, then rank the matched rules.
3. Compare `(tier, tuple(spec), index)` directly.
4. Give inline styles tier 2 and an index beyond every rule.
5. Keep `prop -> (best_rank, payload)`; do not share state across properties.
6. Report the winner's specificity.

## Fixtures

`fixtures/simple.json` — `p`, `.note` and `p.note` competing for `color`, with `font-size` decided by the tag rule.

## Professional detail

"Why is this not applying?" has four answers: not matching, importance, specificity, order. This tool prints which one.
