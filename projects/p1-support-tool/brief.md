# Project 1 — The support tool

**Term 2 · small · 3 weeks · one real user**

## The job

Find one person who does something repetitive on a computer, and build the smallest tool that
does it for them. Not a platform. Not a "system". One job, one user, finished.

Examples that have worked: a script that turns a supplier's CSV into the spreadsheet a shop
owner needs; a form that emails a formatted booking; a page that shows today's rota from a
spreadsheet; a bot that answers "is the server up" for a small team.

Examples that fail: anything with the word "platform" in it. Anything with a login you invented.
Anything whose user is "people who need X".

## The constraint that makes it real

The user must be someone other than you, and they must use it at least three times. A tool
nobody uses is a tutorial with extra steps.

## Deliverables

1. **The tool**, deployed somewhere the user can reach: a small VM, a free host, or a script
   plus a scheduled job. A local-only tool is acceptable only if the user runs it on their
   own machine, and then you must install it there with them.
2. **README.md** — what it does, who it is for, how to run it, what to do when it breaks.
3. **decisions.md** — three decisions, each with the alternative you rejected and why.
4. **known-issues.md** — what is broken, and the risk you accepted. This file is where most
   candidates lose marks by writing "none".
5. **The handover** — 15 minutes with the user, recorded, where they do the typing.
6. **A public write-up** — 300 to 600 words: the job, the tool, what broke, what you learned.

## Success test

A stranger, given only the README and the URL, completes the user's job in under ten minutes,
and can say what the tool does in one sentence.

## Rubric notes

- **Works (30).** Does the job three times in a row without you touching it. Errors are visible,
  not silent.
- **Usable (20).** The README's first paragraph says what it is for. The first command works
  on a clean machine.
- **Durable (15).** At least three tests, or a check script that fails loudly. The data is
  backed up if it would hurt to lose.
- **Legible (15).** `decisions.md` names a real alternative. "I used Python because I know it"
  is not a decision; "I used a script instead of a web app because the user has no server and
  runs it on Windows" is.
- **Honest (10).** Known issues are specific: "fails on files larger than 50 MB" not "may have
  edge cases".
- **Shared (10).** The write-up names the error message you spent longest on.

## Anti-patterns that will cost you marks

- Adding a feature the user did not ask for because it was interesting.
- A login system you invented. If the tool needs access control, use the host's.
- Secrets in the repository. Ever.
- "It works on my machine" as a deployment story.
- A README that describes the code instead of the job.

## The three weeks

| Week | Work |
|---|---|
| 1 | find the user, watch them do the job, write the one-sentence problem |
| 2 | build the smallest version that does the job; give it to them |
| 3 | fix what they complain about, write the docs, do the handover, publish |

If it is not done in three weeks, the scope was wrong. Cut a feature, not a week.
