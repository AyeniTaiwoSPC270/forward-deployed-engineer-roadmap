# Review, and keeping documents true

> Documentation does not decay slowly. It fails at the moment someone relies on it, which is usually the moment they cannot check. Maintenance is therefore an engineering control, not housekeeping.

## The stale-document problem

A wrong document is worse than a missing one. Missing documentation makes a reader ask; wrong documentation makes a reader act, confidently, on a false premise. The failure profile is asymmetrical and it argues for one rule: **a document must carry evidence of its freshness, or a mechanism that refreshes it.**

Three ways to provide that evidence, in descending order of strength:

1. **Executable.** The steps are run by a script or in CI, so being wrong breaks the build. A `make verify-docs` that runs every command in the runbook.
2. **Triggers.** The document is opened by an event that exposes staleness: the alert links to the runbook, so the runbook is read whenever it matters.
3. **Dated review.** A review date and an owner, with a quarterly sweep. The weakest option, and still far better than nothing.

## The review that improves writing

Peer review of documents should improve the document for its reader, not enforce the reviewer's taste. Separate two kinds of comment:

**Blocking** — the document would mislead, or cannot be followed: wrong command, missing step, undefined term, claim without evidence, unstated assumption.

**Non-blocking** — preference: phrasing, ordering, style. Accumulate them; do not turn them into work.

Ask three questions rather than writing twenty comments:

1. What did you think I was asking for, after the first paragraph?
2. Where did you stop reading, and why?
3. What would you have done next, from this document alone?

The answers tell you what the document does to a reader, which the author structurally cannot see.

## Reviewing your own work

A day's distance is worth an hour's editing. Failing that, three mechanical tricks:

- **Read it backwards, paragraph by paragraph.** Forces attention on sentences instead of flow.
- **Read it aloud.** Every place you stumble is a place a reader will re-read.
- **Search for the words that signal weakness**: "should", "may", "various", "some", "etc", "TODO", "TBD", "possibly". Each is a decision that has not been made.

## Ownership as a mechanism

Every document needs a person, not a team. "Owned by the data team" means nobody opens it. The owner's job is not to write everything; it is to notice when it stops being true.

A simple register works: a table of documents, owner, last reviewed, next review, and how staleness would be detected. Ten rows, reviewed quarterly in twenty minutes, is enough for a project's real documentation. It also makes visible the documents with no owner, which are the ones that will mislead someone.

## Deprecation, done properly

Documents die. When a system is retired, its documentation should be marked, not deleted, for the same reason ADRs are kept:

> **Deprecated 4 June 2027.** The notification service was replaced by the event gateway (see *Event gateway operations*). This page is kept for historical reference only and is not maintained.

Deleting is worse than marking, because links from tickets, code comments, and client documents then 404, and a reader who finds nothing will assume the information was never captured. A marked page redirects attention in one line.

## Pruning: the other half of maintenance

Most documentation collections fail by accretion: twenty pages, five of which are true, and no way to tell which. Once a quarter, do a deliberate prune:

- Which pages were read in the last quarter? (Check analytics, or ask.)
- Which pages are duplicates of another page?
- Which pages describe systems that no longer exist?
- Which pages have no owner?

Delete or merge the losers. A smaller, truer set is read; a large, half-true set teaches readers to distrust all of it.

## Reviewing documentation in pull requests

The cheapest mechanism available: a change to a system that changes behaviour must touch documentation in the same pull request. Enforced by convention, or by a checklist in the PR template:

- [ ] The README still describes how to run this.
- [ ] The runbook steps still work.
- [ ] The ADR is added or superseded.
- [ ] The API reference is regenerated.
- [ ] The client-facing change is noted in the changelog.

Five checkboxes, and it converts documentation from an afterthought into part of the definition of done. The cost is thirty seconds per pull request.

## What "done" means for a document

A published document is a claim that:

1. It names its reader and its trigger.
2. A stranger completed the task from it.
3. It has an owner and a freshness mechanism.
4. Its unhappy paths are described.
5. Its facts were checked, not remembered.

Nothing in that list requires length or polish. All of it requires someone to have tested the document against a reader, which is the same standard we apply to code, and which we inexplicably drop for prose.

## The documentation debt review

Documentation debt accumulates like technical debt and has the same property: it is invisible until it is expensive. A quarterly review, forty minutes, in this order:

1. **List what broke.** Every incident in the quarter in which the response was slowed by documentation — a missing runbook, a wrong command, an undocumented access requirement. Each is a debt item with a date.
2. **Price the workaround.** How long did the re-diagnosis take? A single missing runbook page that costs two engineers forty minutes per incident, four times a quarter, is five hours and a bad night.
3. **Fix the highest-cost three.** Not the easiest, not the most interesting: the ones with the largest measured cost.
4. **Add the mechanism, not just the page.** If the runbook was missing, ask why nobody wrote one, and fix that: the incident template gains a documentation line, or the alert links to a page that must exist.

The trap here is the same as in code: fixing the instance without fixing the process guarantees the next instance. Documentation debt reviews are therefore mostly about the mechanism — which is why they belong with the postmortem actions rather than with the writing backlog.

A second, cheaper signal: the questions people ask in the team channel. Sample fifty messages, classify them, and count the repeats. The top three recurring questions are the three documents you are missing, and the count is the size of the opportunity. Twenty minutes of classification produces a better backlog than any documentation strategy document.

:::practice "Audit and repair three documents"
1. Pick three documents in a project you have: a README, a runbook, and a reference page.
2. For each, write the owner, the trigger, and the freshness mechanism. Note any that do not exist.
3. Test each against one reader, and log what they had to ask.
4. Repair the two worst defects, then add the freshness mechanism: a dated review, a CI check, or a link from the alert.
5. Mark one obsolete document as deprecated rather than deleting it.
:::

:::resources
WATCH | Documentation review, ownership, and docs that stay accurate (search: documentation maintenance review process ownership) | https://www.youtube.com/results?search_query=documentation+maintenance+review+process+ownership+stale+docs | list the docs with no owner
READ | the chapter once more after the video | — | find the document you have most recently been misled by
:::

:::checklist
- Every document has a named owner and a freshness mechanism.
- Documentation debt is reviewed quarterly, with costs measured, and mechanisms fixed as well as pages.
- Review comments are labelled blocking or non-blocking.
- Deprecated documents are marked with a date and a replacement link.
- The collection is pruned quarterly, not only added to.
- Pull requests that change behaviour touch the documentation that describes it.
