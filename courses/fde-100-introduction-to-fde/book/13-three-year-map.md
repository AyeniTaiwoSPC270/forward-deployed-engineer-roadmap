# Where this goes: the three-year map

> You are on day one of 854. Knowing the shape of the whole thing is the difference between following instructions and understanding why the instructions exist.

## Three years, in one table

| Term | Weeks | Theme | Ends with | Certificate |
|---|---|---|---|---|
| 1 | 1–20 | Foundations | A Python tool a stranger can install | freeCodeCamp Python, CS50x |
| 2 | 21–42 | Software craft | A full-stack app with tests and a URL | fCC Web, JS, Back End |
| 3 | 43–62 | Product and platform | A product with a mobile client | fCC Front End, Microsoft Applied Skills |
| 4 | 63–84 | Infrastructure | The app, deployed and operated | LFS101, Cisco, AWS badges |
| 5 | 85–104 | Data and AI | A RAG assistant with an eval suite | Kaggle, Microsoft AI, AI-900 |
| 6 | 105–122 | Client delivery | A real engagement, and an offer | CS50 SQL |

Forty-two courses, 114 credits, about 1,830 hours. Fifteen hours a week, every week, with one
consolidation week at the end of each term.

## Why this order

The order is not arbitrary, and every term answers a question the previous one raised.

**Term 1 exists because you cannot debug what you cannot picture.** Before writing useful
code, you need a model of the machine and the network. That is why this course spends three
weeks on the job and the machine rather than rushing to syntax.

**Term 2 exists because code that is not tested is not engineering.** React, FastAPI and SQL
are the tools of the work; testing is the discipline that makes them trustworthy. FDE-225 sits
in the middle of the term, not at the end, because you should be testing while you learn to
build.

**Term 3 exists because the customer is not in Term 2.** Everything in Term 2 works on your
laptop. Term 3 makes you ship to someone else's constraints: a phone, an integration, an
accessibility audit, a design document defended aloud.

**Term 4 exists because deployment is where beginners stop.** Anyone can run a program; the
job is keeping it running at 3 a.m. on a machine you do not own.

**Term 5 exists because "AI engineer" is now most of the FDE market.** But it comes after
Term 4 for a reason: an LLM application is a distributed system with a probabilistic
component, and people who cannot operate the system cannot evaluate the component.

**Term 6 exists because the job is sold before it is done.** Scoping, pricing and proposing
are technical skills in this role, and they are learned last because they need something real
to propose.

## The two spines

Two things run underneath the terms and never appear as a separate "subject".

**Mathematics (FDE-140 and FDE-240, 2 h/week).** Discrete maths, complexity, probability and
linear algebra — applied, no proofs. It is deliberately not a gate: you can be a good FDE
without deriving a proof, and you cannot reason about an algorithm, a query plan or a model
without the vocabulary. If maths is your weakest area, this is the place to fix it slowly
rather than the place to fail fast.

**Interview practice (from week 20, 30 min/week).** One problem, solved aloud, recorded. It
starts after your first term because it needs something to talk about, and it never stops
because interview skill decays faster than engineering skill.

## What each course gives you

Four things, every time, and the same four in every term:

1. **A book** — the teaching, the worked examples, the traps.
2. **A lab manual** — three to eight labs with hidden tests, so "I did it" means something.
3. **An exam** — timed, closed book, marked against a key you cannot see first.
4. **A deck** — one slide per session, for revision and for the talks you will give.

Maths is measured differently: a notebook and six labs, no timed exam, because the point is
fluency rather than recall.

## The public record

Each term produces at least one thing a stranger can use. By week 122 that is a dozen
deployed artefacts, 600 posts and twelve recorded interviews. This is not vanity: it is the
only evidence that survives the CV screen, and it is what makes a self-taught candidate
comparable to one with a degree and an internship.

The rule is simple and unforgiving: **if it is not deployed and linked, it did not happen.**

## What can go wrong, and what to do

| Risk | Early warning | Response |
|---|---|---|
| Burnout | Two weeks of skipped Saturday blocks | Take the consolidation week; cut the videos, keep the labs |
| Isolation | No one has looked at your work in a month | Post the artefact and ask one specific question |
| Tutorial loop | You can follow but not start | Stop all video for a week; only labs |
| Money | You cannot afford the next exam | Do the free credential; the paid one can wait a year |
| Hardware | The laptop cannot run a lab | Use the cloud workspace; every heavy lab has one |
| Life | A month disappears | Restart at the next lab, not at week one |

## What you are not doing

You are not becoming a specialist in three years. You are becoming someone who can be dropped
into an unfamiliar business, understand its workflow, and ship something that works — with
enough depth in one or two areas to be credible. The programme's depth is deliberately uneven:
heavy on web, infrastructure and AI applied work; lighter on mobile, games, embedded and
research. That unevenness matches the job market you are aiming at.

## The one thing to remember from this chapter

Every course is a small part of a long plan, and the plan is designed so that missing a week
does not break it. What breaks it is stopping and not coming back — so build the return
procedure now, write it in your notes, and make the plan's shape familiar enough that
returning feels like resuming rather than starting over.

:::resources
READ | This programme's own map, `PROGRAMME.md` | https://github.com/ | Regenerate it with `python tools/make_programme.py` so it always matches the plan
READ | The FDE job market, six months of postings | https://www.linkedin.com/jobs/ | Collect ten descriptions; highlight every skill that appears more than three times
:::

:::resources
WATCH | Where this goes: the three-year map — lecture (search: forward deployed engineer) | https://www.youtube.com/results?search_query=forward+deployed+engineer+where+goes+three+year+map | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
