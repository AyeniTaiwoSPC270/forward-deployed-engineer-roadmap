# What a forward deployed engineer actually does

> The job is not writing code. The job is closing the distance between a customer's real problem and software that solves it — and code is only one of the tools you use to close it.

Picture a Monday morning at a logistics company in Lagos. Forty dispatchers take orders on
WhatsApp, retype them into a spreadsheet, and phone drivers. The spreadsheet has 11,000 rows
and three people whose whole job is keeping it from lying. The company has bought software
twice. Both times it was the wrong software, and both times the reason was the same: nobody
sat with a dispatcher for a day before deciding what to build.

A forward deployed engineer sits with the dispatcher.

By Wednesday they know that "the spreadsheet is slow" actually means *the price column is
edited by four people and nobody knows which edit is current*. By Friday there is a small
web form that writes to a database, a nightly script that imports the spreadsheet, and a
printed one-page sheet the dispatchers actually use. It is not beautiful. It is deployed, it
is being used, and it removed one hour of overtime per dispatcher per day.

That is the work. The rest of this chapter is the vocabulary for it.

:::box plain "The one-sentence definition"
A forward deployed engineer is a software engineer who works **inside the customer's
environment**, on the customer's actual problem, with the customer in the room — and who is
measured on whether the problem moved, not on how much code was written.
:::

## The four verbs

Every week of the job is some mixture of four things. They are not phases; you cycle
through them, often in the same day.

**Listen.** Not "gather requirements". Listen to a person describe their Tuesday, and notice
the moment they sigh. The sigh is the requirement. If you ask "what features do you want?"
you get a feature list that solves nothing. If you ask "walk me through yesterday, from when
you logged in", you get the actual workflow, including the three workarounds that exist
because some earlier system failed them.

**Build.** Usually a small thing, fast: a form, a script, an integration, a report. The
first version is deliberately disposable. Its job is to be wrong in public, cheaply, so the
customer can point at it and say "no, not like that" while it costs a day rather than a
quarter.

**Deploy.** Into their world: their network, their accounts, their data, their printer, their
phone. This is the part that separates the role from ordinary product engineering. A feature
that works in a demo and not on a dispatcher's Android phone with 2 GB of RAM has not been
delivered.

**Teach.** Write the two-paragraph README. Record the four-minute video. Sit next to the
person who will own it after you leave and watch them do it badly twice, then well once. If
you leave and the thing stops being used, you did not finish.

:::figure assets/fde-loop.svg "The loop, which runs every two weeks rather than every two quarters"
:::

## What the job is not

It helps to know the neighbouring jobs, because job titles are unreliable and interviewers
will ask you to distinguish them.

| Role | What they optimise for | Where they sit |
|---|---|---|
| **Product software engineer** | A feature that works for many customers | Inside the company, far from any one customer |
| **Solutions architect / sales engineer** | A design that wins the deal | In front of the customer, but rarely writes production code |
| **Support engineer** | Restoring service and answering tickets | After the sale, on incidents |
| **Management consultant** | A recommendation in a slide deck | In the boardroom, accountable for advice |
| **Forward deployed engineer** | A working system in the customer's hands | In the customer's workflow, writing the code yourself |

The FDE role exists because of a specific gap: the distance between what a product team
believes customers need and what a particular customer's messy reality requires. Palantir
built the role because defence and industrial customers could not describe what they wanted
in a specification. The pattern spread to AI companies for the same reason: an LLM demo is
easy, and making one work on a hospital's actual PDFs is a different job.

## Why companies pay for it

Three reasons, and they explain the interview process you will meet later.

1. **The last mile is where value dies.** A data platform that is 90% installed produces
   0% of the benefit. The last 10% — the schema nobody documented, the export nobody owns —
   is the work.
2. **Customers cannot specify what they have never seen.** You have to build a rough thing
   to have a productive conversation. This is why FDEs are hired for judgement about *what
   to build first*, not just for coding speed.
3. **Trust is the product.** You will be in a room with a customer who is angry, or
   confused, or hiding that their data is worse than they admitted. The engineer who can
   say "that's normal, here's what we do about it" is worth more than one who is 20% faster
   at typing.

## The uncomfortable parts

You should know these before week one, not in year two.

- **You will be the only engineer in the room.** No senior colleague to ask. You will make
  calls with incomplete information, write them down, and revisit them.
- **You will be blamed for things you did not cause.** A network outage, a customer's
  expired certificate, a decision made before you arrived.
- **You will have to say no.** To scope, to a deadline, to a feature that would break
  something else. Saying no well is a technical skill, and this programme teaches it in
  Term 3 and Term 6.
- **Your code will be read by people who are not engineers.** Screens, error messages and
  documentation are part of the interface.

:::pullquote The measure of your work is not what you shipped. It is what changed for the person using it.
:::

## What this means for the next three weeks

This course is deliberately short and deliberately not about code. In three weeks you will:

- understand the loop above well enough to describe it in an interview (week 1);
- know how a computer, a network and a program fit together, because every later course
  assumes it (week 2);
- write a small program people can actually run, and put it somewhere public (week 3).

The terminal, Git, editors and the rest of the tooling live in FDE-105, which starts in
week 4. Trying to learn all of it this week is how people quit in week two.

:::practice "Before you turn the page"
1. Write, in five sentences, a job you have done or a task you have watched someone do
   badly. Do not name a solution. Name the moment of friction.
2. For that moment, write which of the four verbs (listen, build, deploy, teach) was
   missing.
3. Keep it. It becomes the opening post of your public log, and in FDE-325 you will turn it
   into a scoped proposal.
:::

:::resources
WATCH | What is a forward deployed engineer? | https://www.youtube.com/results?search_query=forward+deployed+engineer+explained | 12–20 min; watch two different explanations and note where they disagree
WATCH | A day in the life of a solutions engineer | https://www.youtube.com/results?search_query=forward+deployed+engineer+day+in+the+life | 15 min; listen for how much of the day is conversation
READ | Palantir's own description of forward deployed software engineers | https://www.palantir.com/careers/ | Read the responsibilities section, not the marketing
READ | The Twelve-Factor App, introduction only | https://12factor.net/ | Ten minutes; it explains the assumptions behind deploying software to someone else's environment
:::
