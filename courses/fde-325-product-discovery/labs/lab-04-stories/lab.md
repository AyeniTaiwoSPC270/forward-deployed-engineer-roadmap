# Lab 4 — Stories and edges

**3 hours · 15 hidden tests · pass 70**

Build `stories.py`: parse the user-story spine, validate Given/When/Then criteria, check edge coverage, and report whether a story is ready.

## Interface

```python
EDGES = ("empty", "offline", "permission_denied", "duplicate", "concurrent_edit", "large_input")
def parse_story(text) -> dict          # role, capability, outcome
def validate_criteria(criteria) -> list[str]
def edge_coverage(edges, required=EDGES) -> list[str]
def story_ready(story) -> dict         # {ready, missing}
```

## Rules

- The spine is `As a/an <role>, I want <capability>, so that <outcome>`; any missing part raises.
- Criteria are dicts with non-empty `given`, `when`, `then`; return every error, do not stop at the first.
- `edge_coverage` returns the required edges not covered, in the required order.
- `story_ready` lists which of story, criteria, edges is incomplete; ready only when none is.

## Tests check

Parsing with "a" and "an", a missing outcome, empty and non-string input, valid and invalid criteria, multiple errors at once, complete and partial edge coverage, a ready story, a story missing all three parts, and a non-dict argument.

:::checklist
- Someone who did not write the story can test every criterion.
- The offline and permission-denied edges have designed behaviour.
- The story has no solution words in the outcome.
:::
