# Lab 4 — The pipeline planner

**5 hours · 25 hidden tests · pass 70**

## Goal

Build `plan.py`, the tool you use when a client says "CI takes 40 minutes". It validates a job graph, orders it into parallel stages, finds the critical path, and tells you whether the pipeline fits its budget — with an exit code CI can act on.

## Required interface

```
python plan.py pipeline.json
```

```json
{
  "budget_minutes": 10,
  "jobs": [
    {"name": "lint", "minutes": 1, "needs": []},
    {"name": "unit", "minutes": 2, "needs": ["lint"]},
    {"name": "integration", "minutes": 2, "needs": ["lint"]},
    {"name": "e2e", "minutes": 3, "needs": ["unit", "integration"]}
  ]
}
```

```json
{
  "order": ["lint", "integration", "unit", "e2e"],
  "stages": [["lint"], ["integration", "unit"], ["e2e"]],
  "critical_path": ["lint", "unit", "e2e"],
  "minutes": 6,
  "budget_minutes": 10,
  "within_budget": true,
  "status": "ok",
  "exit": 0
}
```

Also exposes `plan(payload: dict) -> dict` and `InputError`.

## Rules

- `needs` is optional and defaults to `[]`. `minutes` and `budget_minutes` are non-negative integers; booleans are not integers here.
- `order` is a topological order. At each step, all ready jobs are taken in alphabetical order; a job is ready when every dependency is already in `order`.
- `stages` groups jobs by their **longest distance from a root**: a job with no dependencies is stage 0; otherwise stage = 1 + max(stage of its dependencies). Each stage is alphabetically sorted.
- `critical_path` is the chain of jobs with the greatest total `minutes`, computed as: each job's finish = its minutes + the greatest finish among its dependencies (0 if none); ties between dependencies are broken by the lexicographically smaller path. The reported path is the one with the greatest finish, ties broken lexicographically.
- `minutes` is the finish time of the critical path — the wall-clock time when stages run in parallel.
- `within_budget` is `minutes <= budget_minutes`; `status` is `"ok"` or `"over_budget"`; `exit` is 0 or 1 accordingly.
- An empty job list gives empty `order` and `stages`, `minutes` 0, and a pass.

## Invalid input

Exit 2, stdout `null`, stderr beginning `invalid input:` for:

- wrong argument count (stderr also shows `usage: plan.py <pipeline.json>`), unreadable file, invalid JSON;
- payload not an object, missing/negative/non-integer `budget_minutes`, missing `jobs` list;
- a job that is not an object, missing or empty `name`, duplicate `name`;
- `needs` that is not a list of strings, an unknown dependency, or a self-dependency;
- `minutes` missing, negative, or not an integer.

Cycles are reported with stderr containing `cycle:` and the names involved.

## What the hidden tests check

- Linear and parallel pipelines: `order`, `stages`, `minutes`.
- Longest-path timing, a fast branch losing to a slow one, and the lexical tie-breaks.
- Exact budget passes; one minute over fails with exit 1.
- Empty pipeline, zero-minute jobs, diamonds.
- Every invalid-input path, including duplicates, unknown needs, cycles, and booleans.

:::terminal
$ python plan.py pipeline.json; echo "exit=$?"
$ python -m pytest tests/ -q
:::

:::checklist
- I can explain why wall-clock is the critical path, not the sum.
- I know why the stage of a job is the longest distance, not the shortest.
- I tested a graph with a cycle and read the message.
- I would put this in CI with `exit` as the gate.
:::
