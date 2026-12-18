# Statements, conformance reports, and procurement

> A conformance claim is a promise with a legal edge. The document that supports it must be specific enough to be useful and honest enough to survive a challenge.

## The four documents

**The accessibility statement** — public, short, in the product's footer: what standard was targeted, what was tested, known limitations, and how to report a problem.

**The conformance report (VPAT / ACR)** — the formal document procurement teams ask for: every WCAG criterion, each marked Supports / Partially Supports / Does Not Support / Not Applicable, with remarks and evidence.

**The audit report** — the technical evidence behind the other two: scope, method, findings, remediation plan.

**The remediation plan** — dates, owners, and what is not going to be fixed.

Most teams produce only the second, badly, when a contract requires it. The first is the one users actually read, and the third is the one that makes the second defensible.

## The accessibility statement

A working template:

```
Accessibility statement for [product]
Last reviewed: 14 March 2027

We aim to meet WCAG 2.2 level AA. This statement covers
[the customer-facing web app at app.example.com], tested on
14 March 2027 by [team] using [tooling] and manual testing with
[VoiceOver/Safari, NVDA/Firefox, TalkBack/Chrome].

What works: all core tasks — sign in, search orders, create and
export a report — are operable by keyboard and screen reader.

Known limitations:
- The delivery map requires a pointer to pan and zoom; a list view
  with the same information is available on the same page.
- The PDF export is not tagged; an HTML version is provided.
- Two contrast issues remain in the legacy billing screens
  (scheduled for 30 April 2027).

How to tell us about a problem: accessibility@example.com, or the
contact form. We aim to respond within five working days.
```

Four properties make a statement credible: a date, a scope, named tools and assistive technologies, and specific limitations with dates. A statement that says "we are committed to accessibility" and nothing else is worse than none, because it signals nobody checked.

## The VPAT / ACR, honestly filled

The report is a table of criteria with conformance levels. The failure mode is blanket "Supports" across the board, which is contradicted by the first screen reader user who tries it. Procurement teams increasingly know this, and a report with honest "Partially Supports" entries is more credible, not less.

Rules for filling it:

- **One criterion per row**, with a remark that describes the actual behaviour.
- **Evidence** for each claim: a test, a date, a page.
- **"Partially Supports"** is the honest answer for most real products, with the gap named.
- **"Not Applicable"** only when the criterion genuinely does not apply, with a reason.
- **Date and version** the report, and say what changed since the last one.

A report that takes a day to fill in and is wrong costs more than one that takes a week and is right, because the wrong one is discovered during a procurement negotiation with a deadline attached.

## What procurement actually asks

In public sector and large enterprise, the questions recur:

1. Do you have a current VPAT/ACR? Which standard, which version, which date?
2. What was the testing method — automated only, or manual with assistive technology?
3. Who performed the testing, and are they independent?
4. What are the known issues, and what is the remediation timeline?
5. What is your process for accessibility bugs reported by users?
6. Does the contract include accessibility requirements, and what happens if they are missed?

Volunteering the answers before they are asked is the commercial advantage. A forward deployed engineer who can hand over a dated audit, a filled report, and a two-sprint remediation plan moves a procurement forward by weeks.

## Legal context, briefly

Three regimes you will meet, without legal advice:

- **EU**: the European Accessibility Act applies to a wide range of consumer products and services from June 2025, with EN 301 549 as the technical standard (which incorporates WCAG 2.1 AA for web).
- **US**: Section 508 for federal agencies and their vendors; the ADA has been applied to public-facing websites in case law; state laws vary.
- **UK**: the Public Sector Bodies Accessibility Regulations require a published statement and AA conformance for public sector sites.

The practical takeaway for a delivery engineer: **the client's procurement team will tell you which one applies, and they will want a statement and evidence.** Ask early, in discovery, and price the work.

## When you cannot claim AA

Three honest options, in order of preference:

1. **Fix it.** Most of the gap is the five common failures, and they are weeks, not quarters.
2. **Scope it.** "AA for the customer-facing app; the internal admin tool is excluded and documented as such" — with the rationale, and the risk accepted by the client in writing.
3. **Publish the gap.** A statement listing limitations with dates is legal in most regimes and far better than a false claim.

What you must not do is claim conformance you have not tested. The downside is not a fine; it is a client discovering, mid-contract, that the report they submitted to a regulator was wrong.

## The statement as a maintenance item

A statement with a two-year-old date is a liability. Three mechanisms:

- **A review date in the statement**, in the past tense if missed — honesty about staleness is better than silence.
- **A quarterly re-test** of the five critical flows, updating the date and the limitations list.
- **A bug intake path** that feeds real user reports into the remediation list, with a response time stated and kept.

The last is the most valuable and the most neglected. Users who report an accessibility problem and receive a real answer within a week are the best evidence a client has that the commitment is genuine.

## The forward deployed angle

Accessibility documentation is one of the few places where a delivery engineer's writing is read by lawyers, procurement officers, and users with disabilities at the same time. That demands a specific discipline: claims that are precise, evidence that is dated, and limitations that are named rather than omitted.

Write it as if the person reading it is the user who cannot use the feature you did not mention. That test produces documents that survive scrutiny, and it is the same test as the rest of this book.

:::practice "Draft the two documents"
1. Write a one-page accessibility statement for a product you know, with date, scope, method, tools, limitations, and contact.
2. Take five WCAG criteria (1.1.1, 1.4.3, 2.1.1, 3.3.1, 4.1.2) and write the VPAT rows honestly, with remarks.
3. List what you have not tested and can therefore not claim.
4. Write the remediation plan: three issues, owner, date, and verification method.
:::

:::resources
WATCH | Writing accessibility statements and VPATs that hold up (search: accessibility statement VPAT ACR conformance report) | https://www.youtube.com/results?search_query=accessibility+statement+VPAT+ACR+conformance+report+WCAG | draft one VPAT row per criterion
READ | the chapter once more after the video | — | find a statement that claims nothing
:::

:::checklist
- A dated accessibility statement exists, with scope, method, and named limitations.
- Conformance claims are specific, evidenced, and scoped; "Partially Supports" is used honestly.
- The testing method names the assistive technologies and browsers used.
- There is a public intake path for accessibility bugs, with a stated response time.
- The statement is re-tested quarterly and its date updated.
