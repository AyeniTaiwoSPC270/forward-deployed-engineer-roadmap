# Changelogs and release notes

> A changelog is a promise that the next deploy will not surprise anyone. Release notes are the same facts told to a different reader, and conflating the two is why nobody reads either.

## Three documents, one release

Every release produces three artefacts for three audiences:

**The changelog** — for the team, exhaustive and boring, one line per change, categorised. Lives in the repository, written by whoever made the change.

**The release notes** — for users and the client's staff, selective and explanatory: what changed that they will notice, what they must do, what broke. Ten lines at most.

**The deployment record** — for operations and audit: version, commit, who deployed, when, what migrations ran. Written once, referenced later during an incident.

Most teams write one of the three badly and skip the other two, which is how a client discovers a behaviour change from a support ticket three days after it shipped.

## The changelog format

Keep a header and append to the top, unreleased first:

```
## Unreleased
### Added
- `GET /v1/orders/{id}/timeline` returns status history
### Changed
- Cancel endpoint now returns 409 for already-cancelled orders (was 200)
### Fixed
- Export no longer truncates customer names containing commas
### Security
- Upgrade `cryptography` 42.0.2 (CVE-2027-1234)

## 2.4.1 — 2027-03-04
...
```

Rules that make it useful: **one line per change**, written from the reader's side ("the export no longer truncates names", not "fixed bug in `csv_writer.py`"); **the breaking changes in their own section**; **linked to the pull request or ADR**; and **dates absolute**.

The categories do real work. "Changed" is where behaviour surprises live, and separating it forces the author to ask whether the change is visible to a user. That question, asked at merge time, is the entire preventive value of the document.

## What counts as a breaking change

Under-labeled in almost every project. A change is breaking if a caller could act differently afterwards, including:

- a field that stops being returned, or changes type;
- a status code that changes for an existing condition;
- validation that becomes stricter (requests that used to succeed now fail);
- a default that changes;
- ordering that is no longer guaranteed;
- a permission that becomes required;
- removal of an endpoint, parameter, or feature flag.

The reverse — additions, new optional parameters, relaxed validation — is usually safe, with one exception: adding a required field to a response that a client serialises strictly will break their parser. Say so.

## Release notes that a client reads

The release-note reader is the client's operations lead, their support team, or their own developers. Structure:

```
What is changing      one paragraph, in their vocabulary
Why                   one sentence, linked to the request or the incident
Who is affected       all tenants / those using feature X / nobody yet
What you must do      migration, config, retraining — or "no action"
When                  date and window, with the rollback plan
```

The "what you must do" line is the one that prevents the Thursday afternoon call. If the answer is "nothing", say it explicitly, because silence is read as "they have not thought about it".

## Writing a change nobody is happy about

Sometimes the release removes something a client uses. The note then needs more care than the feature note:

1. **State the removal and the date** in the first line.
2. **State the replacement**, with a link to how to migrate.
3. **State the deprecation period** and what happens at the end of it.
4. **Name a contact** for anyone who cannot migrate.

The pattern that fails: a removal announced in the middle of a list of improvements, six weeks before the deadline, with no migration path. It saves an awkward conversation and costs the relationship.

## Changelog discipline in the pull request

The only mechanism that produces a maintained changelog is a merge-time obligation, not a release-time scramble. Two cheap versions:

- **A required line in the PR template**: "Changelog: added / changed / fixed / none (reason)". Reviewers can see "none" and object.
- **A file-per-change convention**: `changelog.d/4821.fixed.md`, merged into the main file at release. Removes merge conflicts, which are the reason people abandon changelogs.

The second is worth the ten lines of tooling. Conflicting changelog edits are the most common cause of an abandoned changelog in a team with more than three developers.

## Versioning, and the promise attached

Semantic versioning is a promise about compatibility, and clients depend on it whether or not the team honours it:

- **Major** — breaking; requires the migration note.
- **Minor** — additive; safe to upgrade.
- **Patch** — fixes only.

The failure is a "patch" that changes behaviour, because it teaches clients that upgrades are risky and they then freeze versions, which eventually produces a client three versions behind on a security fix. Honouring the number is cheaper than the alternative.

For internal services consumed by other teams, the same applies with less ceremony: a version and a changelog entry that says who is affected.

## The deployment record

One structured line per deploy, in a file or the ticket system:

```
2027-03-14 09:12  v2.4.2  commit 9f3ac1  deployed by A. Rahman
migrations: 0412_add_order_timeline (forward only, 40 s lock)
flags changed: reports_cache=true
rollback: previous image v2.4.1, no migration reversal needed
```

This is the document you reach for during an incident at 09:20, when the first question is "what changed?". Without it, the answer costs twenty minutes of archaeology and the incident runs long. It also settles the audit question — who changed what, when — without a spreadsheet.

## Automating the mechanical part

Generate what can be generated: commit subjects grouped into categories, version from tags, deployment record from CI metadata, links to pull requests. Then a human writes the release notes' prose.

The division of labour is the point. Machines are good at completeness and bad at judgement, and a release note is precisely a judgement about which twenty changes out of eighty matter to a reader who is not an engineer.

## A worked example

**Changelog entry:**

```
### Changed
- `POST /v1/orders/{id}/cancel` returns 409 `already_cancelled` instead
  of 200 when the order is already cancelled (#4821, ADR-0019)
```

**Release note:**

> **Cancelling an order twice now returns an error instead of success.** From 21 March, a second cancellation of the same order returns HTTP 409 with `already_cancelled`, rather than 200. This makes duplicate cancellations visible instead of silent. If your integration treats 200 as "cancelled", check for 409 and treat it as success — the order is in the same state. No other change is required. Previous behaviour is available until 4 April via the `legacy_cancel_response` flag if you need more time; contact us by 1 April.

Same change, two documents, two readers. The changelog line serves a developer scanning for what moved; the release note serves an integrator who must edit their error handling. Neither could replace the other.

:::practice "Write the three artefacts for one release"
1. Take three changes from a real or plausible release: one addition, one behaviour change, one removal.
2. Write the changelog entries, one line each, with the issue link.
3. Write the release notes: what, why, who, must-do, when.
4. Write the deployment record for the release, including migration and rollback.
5. Give the release notes to someone who is not on the team and ask what they would do. Fix what they miss.
:::

:::resources
WATCH | Writing changelogs and release notes developers and clients read (search: keep a changelog release notes best practices) | https://www.youtube.com/results?search_query=keep+a+changelog+release+notes+best+practices | write one entry while watching
READ | the chapter once more after the video | — | find the release note that broke something quietly
:::

:::checklist
- Changelog, release notes, and deployment record are separate artefacts.
- Breaking changes are labelled as such and get a migration note.
- Release notes state who is affected and what the reader must do.
- Changelog entries are written at merge time, not release time.
- The deployment record answers "what changed?" in one line.
