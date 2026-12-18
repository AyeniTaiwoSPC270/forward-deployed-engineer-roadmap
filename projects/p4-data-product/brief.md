# Project 4 — The data product

**Term 5 · larger · 5 weeks · a pipeline someone trusts**

## The job

Build a pipeline that turns raw data into a small set of numbers a real person uses to make a
decision, with a check that catches the pipeline going wrong before they do.

The data can be anything you can legally obtain: a public dataset, an export from a small
business, sensor readings from your own machine. What matters is that someone makes a decision
from the result.

## The parts that make it a product

1. **Ingestion**: a source, a schedule, and a re-run that does not duplicate rows.
2. **Transformation**: a model with tests on the column that matters (uniqueness, not-null,
   accepted values, a freshness bound).
3. **A quality gate**: a check that fails loudly when the data is wrong — a row count outside a
   band, a null rate above a threshold, a freshness breach.
4. **A dashboard** with three to five numbers and the definition of each, in words a
   non-technical user understands.
5. **Lineage**: for any number on the dashboard, the path back to the source table.
6. **An LLM or ML component, if it is justified** — with an eval set of at least 20 cases, an
   accuracy figure, and a gate that blocks a bad release. If the component is not justified,
   say so in `decisions.md` and build without it.
7. **A cost line**: cost per thousand rows processed, and per month.

## Deliverables

`README.md`, `decisions.md`, `known-issues.md`, the pipeline repository, the dashboard URL,
the eval report (if there is a model), and a public write-up with one number you were wrong
about at first.

## Success test

A stranger opens the dashboard, reads the definition of one number, and can tell you where that
number comes from. Then you break the input on purpose; the quality gate fires; the dashboard
says the data is stale instead of showing a wrong number.

## Rubric notes

- **Works (30).** The pipeline runs on a schedule for a week without you. A re-run is safe.
- **Usable (20).** The dashboard has a definition per number. An empty or stale state is
  visible, not silent.
- **Durable (15).** Data tests, a quality gate, and a restore of the warehouse you have tried.
- **Legible (15).** `decisions.md` explains why a model is or is not present, with the cost.
- **Honest (10).** Known issues name the source's weaknesses, not only yours.
- **Shared (10).** The write-up shows a wrong number you published and how you found it.

## Anti-patterns

- A "data platform" with one table and no user.
- A dashboard of numbers nobody defined, which two people read differently.
- An LLM feature with no eval, described as "working well in testing".
- A pipeline that silently produces zero rows on failure and reports success.
- Cost per query you never measured.

## The five weeks

| Week | Work |
|---|---|
| 1 | the decision, the user, the source, the three numbers |
| 2 | ingestion and the first transformation, scheduled |
| 3 | the quality gate, the tests, the dashboard |
| 4 | the model or the justification for none; the eval set |
| 5 | lineage, cost, docs, handover, write-up |
