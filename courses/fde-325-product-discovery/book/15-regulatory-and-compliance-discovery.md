# Regulatory and compliance discovery

> Compliance is not a review at the end. It is a set of constraints that decides which designs are legal, and the cheapest moment to discover a constraint is before the schema exists.

## The constraints that change designs

Four, and they bite in different places:

**Lawful basis and consent.** Personal data needs a lawful basis for processing: consent, contract, legal obligation, vital interest, public task, or legitimate interest. Consent is the weakest and the most frequently chosen. If the system will process data belonging to people who did not choose the client, legitimate interest with a documented balancing test is usually the honest basis — and documenting it is the work.

**Data minimisation.** Collect what the task needs. The forward deployed temptation is "we'll need it later", and every extra field is a liability with a retention cost. If a field has no requirement pointing at it, drop it from the design and the form.

**Retention and erasure.** How long is each record kept, who decides, and what does "delete" mean when the record appears in a warehouse, a backup, and an audit log? Erasure requests against an append-only event log require designing deletion as an event, not as a `DELETE` statement.

**Residency and transfer.** Where may the data live, and may it leave the jurisdiction? This decides your cloud region, your vendor list, and sometimes whether a US-hosted LLM API is usable at all.

Two more that decide architecture: **special category data** (health, biometric, union membership) which raises the bar sharply, and **sector rules** — financial conduct, clinical safety, education records — which usually come with a named regulator and an evidence pack you must produce.

## Ask these questions in week one

1. What personal data will this system hold, and whose?
2. What is the lawful basis for each category, and who is the data protection officer?
3. Is any of it special category, or about children?
4. Where may it be stored and processed? Any contractual restriction on sub-processors?
5. How long must it be kept, and what is the deletion process today?
6. Who must be notified of a breach, within what time?
7. Does a data protection impact assessment exist for the current process, or must one be written?
8. Is there an existing audit requirement — who reads the log, and for what?

You are not the lawyer. Your job is to surface the questions, get answers in writing from the person accountable, and put the answers where the design can see them.

## Turning compliance into requirements

A compliance constraint is only real when it is a test in the suite. Examples:

- `Given a customer record flagged for erasure, When the nightly job runs, Then no personally identifying fields remain in the operational store, and the audit log contains only the subject id and the date.`
- `Given an operator without the `finance` role, When they request a pricing report, Then the response is 403 and the attempt is logged with the user id and timestamp.`
- `Given a record older than the retention window, When the archive job runs, Then the record is removed from the primary store and the export is written to cold storage with a checksum.`

Each of those is testable, and each of them is the sort of thing that gets discovered in an audit six months after launch if you did not write it down.

## The DPIA in one page

A data protection impact assessment does not need to be a consultancy deliverable. One page: what data, why, lawful basis, where it flows, who can see it, how long, what could go wrong, what mitigations are in place, and who signed it. The last field is the one that matters, because it names a person who has accepted the risk.

If the client's legal team wants their template, use theirs and keep your one-page version as the engineering summary.

## Audit logs, designed properly

An audit log is a product with users (auditors, support, the client's compliance officer). Decide:

- **What is logged**: actor, action, object, before/after for material changes, timestamp in UTC, source ip or service, correlation id.
- **What is not**: full personal data, secrets, free-text notes that may contain anything.
- **Where**: append-only store, separate from the operational database, with its own retention.
- **Who reads it**: named roles, with their own access logged.
- **Immutability**: no update or delete path in the application; retention enforced by lifecycle policy.

Write the log schema before the first endpoint. Retrofitting audit trails into a system that already writes directly to tables is one of the most expensive changes an FDE can be asked to make.

## AI and models specifically

If the system uses a model, add:

- **Data flow**: what leaves the boundary, to which provider, under which terms, with what retention.
- **Human review**: which decisions may not be automated, and who signs them off.
- **Explainability**: what the user sees about why an output was produced.
- **Record of the model version** used for any decision that is later disputed.
- **Evaluation evidence**: the test set, the metric, and the known failure modes, kept current.

Regulation in this area moves faster than a three-year programme, so learn the shape of the requirement (documented basis, human oversight, evidence of testing) rather than a specific article number.

## When compliance is the reason to stop

Some designs cannot be made compliant at a price the client will accept: a model trained on data they had no right to use, an offshore process with no transfer mechanism, a scoring system that makes decisions about individuals without review. Say it early, in writing, with the specific constraint and the two alternatives.

Saying "this cannot be built as described" in week one is a professional service. Saying it in week twelve, after the build, is a lawsuit with a project attached.

## The compliance checklist you hand over

Because after you leave, someone else must keep the system compliant:

- Data map: fields, categories, lawful basis, retention.
- The DPIA, signed, with its review date.
- The audit log schema and how to read it.
- The erasure procedure, tested, with the test output.
- The breach notification path, with names and numbers.
- The sub-processor list, with contracts referenced.
- The model register, if applicable.

Six pages. It is also the document that gets you invited back, because it is the one the client's auditor asks for and nobody else has.

:::practice "Compliance pass on your own design"
1. List every personal field in your last project (or a system you use) and why it exists.
2. Name a lawful basis for each category, or mark it unclear.
3. Write two compliance requirements as Given/When/Then tests.
4. Sketch the audit log schema for the main state change.
5. Write the one-page DPIA with the accountable person named.
:::

:::resources
WATCH | Privacy by design — data minimisation, retention, and DPIAs for engineers (search: GDPR privacy by design engineering DPIA) | https://www.youtube.com/results?search_query=GDPR+privacy+by+design+engineering+DPIA+data+minimisation | list the fields you could delete from your design
READ | the chapter once more after the video | — | find one retention period nobody in your project has decided
:::

:::checklist
- Every personal field has a purpose and a lawful basis, or is marked unresolved.
- Retention periods are decided and enforced by a named mechanism.
- Compliance constraints exist as automated tests, not prose.
- The audit log is append-only, separate, and has an owner who reads it.
- The handover pack includes the data map, DPIA, erasure test, and breach path.
