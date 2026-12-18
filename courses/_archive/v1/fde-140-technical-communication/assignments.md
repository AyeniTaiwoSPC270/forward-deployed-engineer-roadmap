# FDE-140 · Assignment Briefs

**100 points total.** Submissions in `work/FDE-140/<ID>/` with a `NOTES.md`.

> `NOTES.md` = 15% of each item. Here it must include the **audience you were writing for** and the **one thing you wanted them to do after reading**. If you can't state both, the piece isn't finished.

---

## `A1` · Assignment — The documentation pack · 25 pts · set W24 · due W24 Sun

**Goal:** the four documents every project needs, written for real readers.

**Do this:** for your `datapeek` project (`FDE-110`), write:

| Doc | Audience | Length |
|---|---|---|
| `README.md` | a developer who found the repo | ≤1 screen |
| `docs/usage.md` | someone who wants to use it, not read it | with copy-pasteable examples |
| `docs/troubleshooting.md` | someone whose run failed | 6 real failure modes |
| `CONTRIBUTING.md` | a future you | how to run tests, style, PR expectations |

**Requirements checklist:**
- [ ] README opens with what it is and one command to try it — no "introduction" paragraph
- [ ] Every command in the docs has been run and its output pasted (verified, not imagined)
- [ ] No sentence over 25 words unless it earns it
- [ ] Troubleshooting entries follow: symptom → cause → fix
- [ ] Links are relative and work on GitHub

**Submit:** the four files in `A1/`, plus `A1/VERIFIED.md` listing each command you ran with its actual output.

**Rubric (25):** 8 README usefulness (can a stranger start in 60 seconds?) · 6 usage accuracy · 5 troubleshooting realism and structure · 3 contributing clarity · 3 `NOTES.md` with audience + desired action.

**Automatic deduction:** any command in the docs that does not work as written.

---

## `A2` · Assignment — Explain it three ways · 25 pts · set W24 · due W25 Sun

**Goal:** the FDE's core communication skill — the same truth at three altitudes.

**Pick one concept** you have already learned (a hash map, DNS, a database index, or an HTTP status code). Write it for three readers:

1. **A non-technical stakeholder** — 150 words, no jargon, one analogy, ends with why it matters to them.
2. **A peer engineer** — 250 words, technical, precise, includes a trade-off.
3. **A future maintainer** — 200 words + a code snippet or diagram, focused on "what will bite you".

Then write `COMPARE.md` (200 words): what you had to drop at each level, and what you refused to simplify.

**Submit:** `A2/01-stakeholder.md`, `02-peer.md`, `03-maintainer.md`, `COMPARE.md`, `NOTES.md`.

**Rubric (25):** 8 clarity at each altitude (the analogy must not be wrong) · 7 accuracy is preserved across all three · 5 `COMPARE.md` shows real editorial judgement · 5 `NOTES.md`.

**The trap:** the beginner version is usually where people get the facts subtly wrong. Check it.

---

## `Q1` · Quiz — 20 pts · due W25

12 questions, 25 min: audience and purpose, active voice, sentence length, structure of a bug report and a runbook, what belongs in a changelog, when to use a table vs a list. In `quiz.md`.

---

## `P1` · Project — Support-writing pack · 30 pts · set W24 · due W26 Sun

**Goal:** portfolio artefact **#3** — proof you can write like someone who has supported a product.

**Do this:** a complete customer-facing pack for a fictional small SaaS (provide your own, 2-sentence premise):

1. **`onboarding.md`** — first-run guide, ≤600 words, task-oriented.
2. **`faq.md`** — 8 questions actually asked in the first week, answered in ≤80 words each.
3. **`runbook.md`** — on-call "the app is down": what to check, in what order, with commands.
4. **`incident-template.md`** — a blank postmortem template with prompts, not headings.
5. **`style-guide.md`** — 10 rules your pack follows, each with a good/bad example from your own writing.

**Requirements:** consistent voice across all five; every doc has a stated audience at the top; one shared glossary for terms you can't avoid.

**Submit:** the pack in `P1/`, plus `P1/NOTES.md`.

**Rubric (30):** 8 consistency of voice and terminology · 7 runbook is usable under pressure · 6 FAQ answers are genuinely answers, not restatements · 6 style guide is honest and specific · 3 `NOTES.md`.

**This artefact is reused:** the incident template becomes the `FDE-360` postmortem format, and the runbook structure becomes the handover pack format in `FDE-350`.
