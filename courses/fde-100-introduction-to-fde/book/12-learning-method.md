# How to learn this without tutorial hell

> Watching a tutorial feels like learning and is not. This chapter is the method that makes 15 hours a week compound instead of evaporate.

## What tutorial hell actually is

It is the loop of watching, following along, feeling capable, and being unable to start
anything alone. It happens because following a tutorial is a different skill from building:
the tutorial holds the plan, and you supply the typing. When the plan disappears, so does the
ability.

The exit is not "stop watching videos". It is to make every video end in something you could
not have copied.

## The four-part loop

For every new idea, in this order:

1. **Watch once without typing.** Just watch, at 1.25×, and note the three words you did not
   understand. Do not pause to copy code; that is transcription, not learning.
2. **Close the video and rebuild the smallest version from memory.** It will be wrong. The
   errors are the learning. If you cannot start, the video was too advanced and you should
   find a shorter one, not a longer one.
3. **Change one thing the tutorial did not cover.** Different data, an extra rule, a bug you
   introduce deliberately. This is the moment the knowledge becomes yours, because you are
   now predicting rather than following.
4. **Explain it in five sentences, in writing.** If you cannot, you do not have it yet. The
   explanation becomes a LinkedIn post, so the work is not wasted.

Step 2 is the one people skip. It is also the only step that produces the ability to build
alone.

## Video habits that respect your data plan

You have about 1–2 hours a day of video and a limited budget. Treat it as a scarce resource.

- **480p.** At programming-video scale, code is legible at 480p on a laptop. Save 720p for
  diagrams.
- **Download when you can.** Watch once, offline, without buffering, then close the tab.
- **Transcripts are faster than playback.** Most videos have a transcript; skim it to find the
  section you need, then watch thirty seconds of it.
- **1.25–1.5× is the right speed for talking.** It is the wrong speed for code you are
  typing along with.
- **One long course per term, many short videos per week.** Long courses give structure;
  short videos answer immediate questions.
- **Never watch a video twice.** If you need it twice, take notes the first time and read the
  notes.

## The weekly log, which is the real engine

Five lines every Sunday. Not an essay.

```
week 01
built: machine audit + lab 1 report
broke: nslookup returned nothing until I changed DNS server
learned: TLS expiry is visible in the browser, not just curl
next: lab 2, error lab, install pytest
link: https://...
```

Why five lines matter more than a journal:

- It is the raw material for five posts a week, so you never face a blank page.
- It is the data your dashboard reads.
- In an interview, "tell me about a bug" is answered from the log rather than from memory.
- It shows you, in month four, that you have learned something — which is hard to feel day to
  day.

## Spaced repetition, applied to code

You will forget syntax. That is normal and it is not a character flaw. What you should not
forget is *concepts* and *where to look*.

Use a flashcard deck with three kinds of card, no more than ten new cards a week:

1. **Concept:** "What is the difference between 401 and 403?" (answer in one line)
2. **Command:** "How do I see response headers with curl?" (`curl -I`)
3. **Where:** "Where do I look when a page loads but shows a placeholder?" (Network tab, the
   data request)

Do not make cards for syntax you can look up in ten seconds. Make cards for the things you
would waste an hour not knowing.

## Deliberate practice, not repetition

Repetition is doing the same thing again. Deliberate practice is doing the thing at the edge
of your ability, with immediate feedback, and failing about 20% of the time.

For this programme, that means:

- Labs slightly harder than feels comfortable, with hidden tests as feedback.
- Exams you can fail, marked honestly.
- Oral defences recorded, watched back, and cringed at.
- One project per term that a stranger uses, because strangers give unfiltered feedback.

If everything is comfortable, you are practising what you already know.

## The three failure modes and their fixes

| Failure | What it looks like | Fix |
|---|---|---|
| **Tutorial loop** | Six courses started, none finished | One lab, finished, before the next video |
| **Perfectionism** | The project is never public | Publish at 70%; improve in public |
| **Motivation collapse** | Three weeks missed, then guilt | Restart at the next lab, not at week one |

The third is the most common reason people fail at a three-year plan, and it has nothing to do
with ability. Build the recovery procedure now: know which lab you will start with after a
gap, and know that the log records a gap without judging it.

:::box amber "The 20-minute rule"
When you are stuck: twenty minutes of your own effort, then ask. Not two hours of silent
frustration, and not two minutes of helplessness. Twenty minutes is long enough to try three
things and short enough to remember what you tried.
:::

## The Sunday review, twenty minutes that compound

There is one habit that separates people who finish three years of this from people who finish
three weeks, and it is not talent or time. It is a fixed twenty-minute review at the end of each
week, done whether the week went well or badly.

Four questions, written down, in the same file every week.

**What did I actually build?** Not watched, not read, not "worked on". Built, and preferably
something a stranger could open: a commit, a script that runs, a page that loads. If the answer is
nothing for two weeks running, the plan is wrong, not you. Reduce the size of the thing until it
is finishable in one sitting.

**What did I have to look up twice?** That is the shortest list of what you do not yet know. Copy
the answers onto flashcards. A concept you look up three weeks in a row is a concept you have
never practised, only recognised.

**What broke, and how did I find out?** The error message, the command that revealed it, the fix.
This becomes your personal debugging index, and by year two it is worth more than any textbook:
it is the list of mistakes you have already paid for once.

**What is the one thing next week?** One. A single deliverable, chosen before the week starts,
because Monday morning is a terrible time to decide what matters.

Keep the reviews in one Markdown file, newest entry at the top. Fifty-two entries is a page or
two of dense evidence: when an interviewer asks what you have built, you are not remembering, you
are reading. When you feel like you have learned nothing for a month, the file disagrees with
you, and it is usually right.

The review is deliberately short. A weekly retrospective that takes an hour is a retrospective
you will skip in week six. Twenty minutes, four questions, and the discipline of writing it down
while the week is still fresh.

## What this means for your week

Your 15 hours, honestly spent:

| Hours | Activity | Why |
|---|---|---|
| 5 | Video, watched actively, at 480p | Structure and demonstration |
| 5 | Typing, without the video playing | The only part that builds skill |
| 4 | The Saturday build block | Deep work, one thing, finished |
| 1 | Self-marking, log, planning | Turns activity into progress |

Notice that video is a third of the time, not the majority. It feels like the learning, and it
is the scaffolding; the building is the learning.

:::practice "Set up the machinery this week"
1. Create the five-line log template and write week 1's entry tonight.
2. Make ten flashcards: three concepts, three commands, four "where do I look" questions.
3. Choose your one long course for Term 1 (CS50P is the default) and schedule it across the
   term rather than the week.
4. Decide now what you will do after a two-week gap. Write it down. You will need it.
:::

:::resources
WATCH | How to learn anything faster (any credible version) | https://www.youtube.com/results?search_query=how+to+learn+programming+faster+deliberate+practice | 15 min; ignore productivity theatre, keep the feedback loop
READ | "Teach Yourself Programming in Ten Years", Peter Norvig | https://norvig.com/21-days.html | Ten minutes; the antidote to every "learn X in 24 hours" video
READ | Barbara Oakley, "A Mind for Numbers", chapters 1–3 | https://www.youtube.com/results?search_query=barbara+oakley+learning+how+to+learn | The chunking idea is the useful part
:::
