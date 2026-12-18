# The documentation system

> A documentation system is not a folder. It is a set of decisions about where knowledge lives, who can change it, and how a reader finds it in under a minute.

## The failure it prevents

Without a system, documentation accumulates in five places: the wiki, the repository, the ticket tracker, a shared drive, and three people's heads. Each is authoritative for something different and nobody knows which. The result is a team that re-answers the same questions weekly and cannot onboard anyone without a babysitter.

The system's job is to answer, for every kind of knowledge, "where does this go, and who finds it there". Once that is answered, most documentation problems become small.

## The four stores, and what belongs in each

**The repository** — anything that must stay in sync with code: README, ADRs, API reference, runbooks, architecture notes. Versioned with the change that made it true; reviewed in pull requests.

**The ticket tracker** — history of a specific change or incident, and the conversation that produced it. Searchable, but never the canonical answer: a ticket is a record of a moment, not a maintained page.

**The client's space** (wiki, drive, their own tooling) — anything the client's staff must read and maintain after you leave. If it lives only in your repository, they cannot keep it true.

**The shared knowledge base** — the answers to recurring questions: how to get access, how to run the local environment, who owns what. Optimised for search, with short entries.

The rule that makes the split work: **each fact has exactly one home**, and every other place links to it. Duplicated facts diverge within a month, and then nobody trusts any copy.

## The docs-as-code arrangement

Treat documentation like source:

```
docs/
  README.md            index of everything, with owners
  adr/                 numbered decisions
  runbooks/            one file per procedure
  reference/           generated API and config reference
  guides/              task-shaped how-tos
  diagrams/            source files, not screenshots
```

Changes go through pull requests, with the same review and CI: a link checker, a spell check, a linter for broken anchors, and — most valuable — a step that executes the commands in the runbooks against a staging environment.

The benefit is not aesthetic. It is that documentation inherits the properties of code: history, review, tests, and a single canonical version. That is why the repository is the right home for anything that must stay true.

## Search, and why structure beats prose

Readers find things by searching, and search fails when titles are topics. The structural rules that make a collection findable:

- Every document's title names the task or the symptom: "Rotate the API certificate", "Export produces a blank page".
- Every document's first line repeats the title's promise in a full sentence, so the search snippet is useful.
- Anchors are stable and meaningful (`#rotate-certificate`, not `#section-3`), because other systems link to them.
- A single index page lists everything, with owners and one-line descriptions.

An index is unfashionable and pays for itself the first time an engineer arrives at a new client with two hundred pages of inherited material.

## The decision table that settles arguments

Most documentation disputes are about where something goes. Settle it once, in public, with a table:

| Knowledge | Home | Owner | Lifespan |
|---|---|---|---|
| How to restart a service | `docs/runbooks/` | on-call lead | until architecture changes |
| Why we chose a provider | `docs/adr/` | the deciding engineer | permanent, superseded not deleted |
| Endpoint behaviour | generated reference | API owner | continuous |
| Client's monthly numbers | client's space | delivery lead | until engagement ends |
| Why the 3 March incident happened | ticket + ADR if structural | incident lead | permanent |
| How to get VPN access | shared knowledge base | IT liaison | reviewed quarterly |

With the table agreed, "where should I write this?" becomes a lookup, and the energy goes into the writing.

## Tooling, chosen by constraint

The common failure is choosing tooling before knowing the constraint. Four constraints decide almost everything:

- **The client's IT policy**, which may forbid external wikis or require their own SSO.
- **Who must edit it after you leave**, which often decides the tool more than anything technical.
- **Whether it must be reviewed**, which favours anything that supports pull requests.
- **The reader's device**, which for operators is a phone and for integrators is a terminal.

A static site generated from Markdown in the repository is sufficient for most engagements, is portable, and satisfies the client's auditors because it is versioned. Anything heavier needs a reason tied to a constraint above.

## Handover: making the system survivable

The system is complete when the client's team can add a page without asking you. That requires four things:

1. **A style and structure guide**, three pages, with two examples.
2. **Templates** for the four artefacts, ready to copy.
3. **A named owner per area**, in the index.
4. **One training session** where they write a page while you watch.

Handing over a folder without the fourth item hands over a museum. The system continues only if somebody has done the act once, in their own environment, with their own words.

## Measuring whether it works

Four numbers, all cheap:

- **Time to first successful task** for a newcomer — target under one day, from access to merged change.
- **Repeat questions** in the support channel per week — should decline as the base grows.
- **Documents with an owner** — target 100%.
- **Documents read in the last quarter** — the ones that are not read are candidates for pruning.

Numbers turn documentation from an argument about taste into a maintenance schedule with evidence.

## The two-week documentation sprint

When a project inherits a documentation mess — a new client, or a system whose author left — the repair is a timeboxed sprint, not a standing commitment. Two weeks, one person, in this order:

- **Days 1–2: inventory and index.** List every existing page, its owner (often unknown), and its last edit. Build the index page. Half the value of the sprint is already delivered here, because a reader now has one entry point.
- **Days 3–6: the four critical artefacts.** A runbook for the top alert, a reference for the main integration, the three most important ADRs reconstructed from the people who remember, and the README. These are the documents that pay for themselves in the first month.
- **Days 7–8: the access and onboarding path.** The team's real blocker. Write it as a runbook and test it with a newcomer.
- **Days 9–10: prune and mark.** Merge duplicates, deprecate what describes dead systems, and add owners and review dates.

What the sprint deliberately does not do: write comprehensive architecture documentation, document every endpoint, or produce a style guide. Those are valuable and they are all cheap to add later once the system exists; the four critical artefacts are not, because their absence causes incidents.

The sprint's output is measured, not asserted: time to first task before and after, number of documents with owners, and the count of broken links. Two numbers moving is enough to justify the next sprint.

:::practice "Design a documentation system"
1. Take a project you have. Inventory where knowledge currently lives, including in people's heads.
2. Fill in the decision table for your six most important kinds of knowledge.
3. Choose one home per fact and mark every duplicate for merging.
4. Create the index with owners, and the four templates.
5. Measure time-to-first-task with someone who has not joined yet, and record it.
:::

:::resources
WATCH | Building a documentation system with docs-as-code (search: docs as code documentation system structure) | https://www.youtube.com/results?search_query=docs+as+code+documentation+system+structure+diataxis | draw the decision table from memory
READ | the chapter once more after the video | — | list where your project's knowledge currently lives
:::

:::checklist
- Each fact has exactly one home, and duplicates are merged.
- The repository holds everything that must stay true with the code.
- Titles name tasks or symptoms; the index lists owners and descriptions.
- A decision table settles "where does this go" without debate.
- A repair is timeboxed as a sprint with measured outputs, not a standing intention.
- The client's team has written one page themselves before you left.
