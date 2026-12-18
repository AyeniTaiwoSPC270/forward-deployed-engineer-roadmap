# The job search plan

A job search is a pipeline with a bad conversion rate. Run it like one: measure, fix the stage
that leaks, and start earlier than feels necessary.

## The timeline

| Weeks | What | Why then |
|---|---|---|
| 40–84 | keep a list of 20 target companies; 1 warm contact a month | referrals take months to mature |
| 85–100 | publish one project write-up per term; CV updated; 2 mock interviews | the evidence must exist before you ask |
| 101–118 | 120 applications, 10 a week; 2 conversations a week | the volume phase |
| 115–122 | 2 mock loops with a stranger; final rounds; negotiate | the interview phase |

Applications before week 100 are mostly wasted: you have no shipped evidence yet. Warm contacts
before week 100 are never wasted.

## The channels, by reply rate

| Channel | Reply rate | How many |
|---|---|---|
| referral from someone who works there | 1 in 5 | 30 of the 120 |
| a person who saw your project write-up | 1 in 10 | as many as write back |
| recruiter who found you | 1 in 4 | let them come |
| cold application on a job board | 1 in 25 | 60 of the 120 |
| "easy apply" with no cover note | 1 in 100 | zero |

The maths is not subtle. Thirty referrals are worth more than three hundred cold applications,
so the work that produces referrals — writing in public, helping in communities, asking past
colleagues — is the job search, not a nice extra.

## The targets

Forward deployed, solutions, deployment, implementation, and Field Engineer roles at companies
that sell software into other companies' environments. Also: platform teams inside companies that
run client systems, and consultancies that do delivery.

Look for these words in the advert: "client-facing", "on-site with customers", "own the
deployment", "solutions engineer", "technical account". Avoid roles that are only support tickets
or only sales demos unless you want that path.

## The weekly rhythm in the volume phase

| Day | Work | Time |
|---|---|---|
| Mon | 3 applications, tailored to one advert each | 2 h |
| Tue | 5 warm contacts: a message, not a CV | 1 h |
| Wed | 1 mock interview, recorded | 1 h |
| Thu | 2 applications, 1 follow-up | 1.5 h |
| Fri | 1 public post from this week's work | 45 min |
| Sat | fix the weakest stage: CV, a project page, a story | 1 h |

Ten applications a week is the target. Thirty tailored beats a hundred sprayed, and it takes less
time.

## Tracking

`progress/interviews.csv` has one row per stage. Company, role, stage, date, outcome. Add a row
the day it happens, not at the end of the week.

Stages: `applied`, `screen`, `tech`, `takehome`, `onsite`, `final`, `offer`, `rejected`, `withdrawn`.

Run `python tools/progress.py` each Sunday: the counts are in `progress/STATUS.md`. If replies are
below 1 in 10, the CV or the targeting is wrong, not the market. If interviews are happening and
offers are not, the interview practice is wrong.

## When it goes quiet

Two weeks with no replies is normal and means nothing. Four weeks with no replies means the
pipeline is broken at the top: check the CV tail, the targeting, and whether the referral channel
is running at all. Do not respond by sending more cold applications.

## Questions to ask them

Ask these in the first conversation. They tell you whether the role is what you trained for:

1. What fraction of the week is with clients, and what fraction is code?
2. What happens when a deployment goes wrong at a client — who is on call?
3. Who writes the handover documentation, and does the client read it?
4. What did the last person in this role struggle with?
5. How is success measured in the first six months?

If the answers are vague, the role is vague, and you will be the one who finds out how vague.

## The offer

Never accept in the room. Ask for 48 hours, ask for the range in writing, and ask what the
review cycle is. If the number is low, ask for a date for a review rather than a fight. Get the
start date and the first 30-day plan in writing before you resign anything.

## The honest risk

The first role is the hardest one you will ever get. It may be smaller than you want: a
solutions team, a support engineering role with a clear path, a two-person consultancy. Take it,
ship for a year, and the second role is normal. The programme is built for that path, not for
walking into a senior title at the end.
