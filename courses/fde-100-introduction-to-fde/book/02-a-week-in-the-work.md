# One week in the work, hour by hour

> Job descriptions describe skills. This chapter describes a Tuesday. If the Tuesday looks like something you want to do for years, the rest of the programme makes sense.

The customer is a mid-sized pharmacy chain: fourteen branches, one warehouse, an owner who
built the business from a single shop. They have a point-of-sale system that produces a
nightly CSV, an accountant who reconciles by hand, and a suspicion that stock is walking out
of the back door. You are the second engineer on the account; the first one left in June.

## Monday: the first hour is not code

**09:00.** You read the handover document. It is four pages and three of them are out of
date. You note the two things that matter: the nightly import runs at 02:00, and there is a
cron job nobody understands.

**09:40.** Video call with the operations manager. You do not ask what she wants built. You
ask her to share her screen and do her Monday morning routine while narrating it. She opens
a spreadsheet, filters by branch, and copies numbers into a WhatsApp message to the owner.
The routine takes nineteen minutes. She does it every day. That is 80 hours a year of a
manager's time spent retyping numbers.

**10:30.** You write down the workflow in eight steps, in her words, and send it to her:
"Here is what I understood. What did I get wrong?" She corrects two steps. This document is
the most valuable artefact of the week, and it took forty minutes.

:::box watch "The mistake almost everyone makes here"
The temptation is to start building the dashboard on Monday afternoon. A dashboard is the
obvious answer to "she retypes numbers". But the numbers come from an import that nobody
trusts, so a faster dashboard would just display the wrong thing faster. The actual first
task is a data check: does last night's import match the till totals? It doesn't — off by
₦14,300 in two branches. You found that on Monday because you asked to see the data before
designing for it.
:::

## Tuesday: build the smallest thing that answers a question

**09:15.** You write a 40-line script that compares the import against the till totals per
branch and prints the mismatches. No database, no web page. It runs in eleven seconds.

**11:00.** You show it to the accountant over a screen share. She says: "Oh. That's the
returns." Returns are recorded in a separate table that the import ignores. Nobody told you
because nobody knew you needed to know. This is normal. This is the job.

**14:00.** You fix the script and add a check that fails loudly if the returns table is
missing. You commit. You write three lines in the account log: what you changed, why, what
would break it.

**16:30.** The owner joins for fifteen minutes, which in practice means he talks for twelve.
You learn that his real fear is not stock loss, it is that the bank will ask for an audit
and he cannot explain his own numbers. That changes the priority of everything. A
reconciliation report for the bank is now more valuable than a stock dashboard.

## Wednesday: deploy into their world

**10:00.** The script runs on a machine in the warehouse office, behind a firewall, on a
Windows PC with 4 GB of RAM and a UPS that beeps. You cannot install Docker. You cannot
open a port. You put the script in a folder, schedule it with Task Scheduler, and have it
write a report to a shared drive. Ugly, and it works.

**13:00.** The report is wrong: dates are off by one day. The server is in a different time
zone from the branches. You spend ninety minutes on this. Every experienced engineer has
spent a day of their life on time zones, and this is yours.

**15:30.** You sit with the accountant and watch her use the report. She prints it. She
writes on it. She asks whether the columns can be in a different order. You change the
order. This is not glamorous; it is the difference between a report that gets used and one
that gets ignored.

## Thursday: something breaks

**08:40.** The 02:00 import did not run. The warehouse PC restarted after a power cut and
the scheduled task did not fire. You find out because the accountant messages you before you
have opened your laptop. You add a heartbeat: the script writes a timestamp to a file, and a
second script emails if the timestamp is older than 26 hours. Twenty lines. This is the seed
of everything you will learn in Term 4 about observability.

**11:00.** You write the incident note: what happened, what the customer saw, what you
changed, what you still don't know. Four paragraphs. You send it to the operations manager
without being asked. Nobody thanks you, and that is fine — the note is why she trusts you in
month three.

## Friday: prove it, then teach it

**09:00.** You measure. Before: nineteen minutes a day, two known data errors a week.
After: one report, opened twice a day, zero manual retyping. You put the numbers in one
slide, with the caveat that a week is not enough to be sure.

**11:00.** You record a six-minute video: how to read the report, what the red line means,
who to call. You send it with a one-page PDF. The accountant watches it twice and asks a
question you did not anticipate, which becomes the first line of the FAQ.

**15:00.** You update the handover document. You write down the cron job nobody understands
— you still don't understand it, but now it is written down that nobody does.

:::figure assets/fde-loop.svg "The same loop: discover, prototype, deploy, operate, measure, teach"
:::

## What the week actually consisted of

| Activity | Hours |
|---|---|
| Talking to people, watching them work | 6 |
| Writing code | 9 |
| Debugging environment, time zones, scheduling | 5 |
| Deploying and testing in the customer's environment | 4 |
| Writing documents, notes and the video | 4 |
| Measuring and presenting | 2 |
| Being interrupted | the rest |

Roughly a third of the week was not code. If that ratio sounds wrong to you, the role will
feel wrong. If it sounds like relief — that the job is about understanding, not only typing
— you are in the right place.

:::box amber "The three questions that save a project"
1. **Who does this today, and how long does it take them?** If nobody does it, you may be
   inventing a problem.
2. **What happens if this is wrong?** A wrong stock figure is annoying; a wrong dosage
   figure is a lawsuit. The answer decides how much testing the thing needs.
3. **Who owns it when I leave?** If the answer is "nobody", you are building a liability.
:::

:::practice "Turn last week into data"
1. Pick one repetitive task you or someone near you does weekly.
2. Time it. Write the number down.
3. Write the eight-step workflow, in the words of the person who does it.
4. Mark the step where the most time is lost, and the step where errors happen.
5. Do not build anything yet. Bring the numbers to chapter 9.
:::

:::resources
WATCH | How to run a customer discovery interview | https://www.youtube.com/results?search_query=customer+discovery+interview+questions+startup | 20 min; ignore the startup framing, keep the question patterns
READ | Basecamp's "Shape Up", chapter on appetite | https://basecamp.com/shapeup | Read the first two chapters; it is the best short text on scoping work to a fixed time
WATCH | Time zones, UTC and why your dates are wrong | https://www.youtube.com/results?search_query=time+zones+utc+explained+programming | 10 min; you will hit this bug in week 3
:::
