# Plain style, and the editing that produces it

> Plain writing is not simple-minded writing. It is writing where the reader spends their effort on the idea instead of on the sentence.

## The rules that do most of the work

Six rules cover most of the improvement available to any technical writer:

1. **Active voice, named actor.** "The worker drops the message" not "the message is dropped". If the actor is unknown, say so: "something is dropping messages; we do not know what yet".
2. **Subject-verb-object, early.** Put the actor and the verb near the start. Long introductory clauses delay the point and lose readers.
3. **One idea per sentence.** If a sentence needs a semicolon and an "and also", it is two sentences.
4. **Concrete nouns.** "The 400 ms timeout" not "the timeout configuration". "Three coordinators" not "stakeholders".
5. **Cut nominalisations.** "We implemented" not "we performed an implementation of". "Decide" not "make a decision".
6. **Numbers with units and baselines.** "2.4 s at p95" not "slow". "31 calls last month" not "a lot of calls".

These are not style preferences. Each one reduces the chance of a misreading, which is the only metric that matters.

## Hedging, and when it is honest

Engineering writing is full of hedges because engineers are trained to avoid being wrong. "It may be beneficial to consider caching" is a sentence that commits to nothing and helps nobody.

Three distinctions:

- **Honest uncertainty**: "we expect 20% of routes to lack an ETA field; the sample was nine records, so this could be as high as 40%". Named, bounded, sourced.
- **Dishonest hedging**: "there may potentially be some performance considerations". Says nothing, implies caution.
- **Decision avoidance**: "it is recommended that further analysis be undertaken". This is a request disguised as a conclusion, and it will be ignored.

Replace all three with a claim and its confidence: "25% of routes will have no ETA; if that rises above 40% the feature is not viable".

## Jargon, and the two-question test

Jargon is fine when the reader shares the vocabulary; it is exclusion when they do not. Two questions:

1. Would the reader use this word themselves in conversation?
2. Does the precise word save more time than the explanation costs?

If yes to both, use it and move on. If the word is precise but unknown to the reader, define it once, in the sentence, and then use it freely. If the word is imprecise and fashionable ("synergy", "seamless", "robust", "leverage"), delete it.

## Sentences that fail in practice

Collected from real documents, with repairs:

| Failing | Why | Repair |
|---|---|---|
| "It should be noted that the system may experience issues." | Passive, vague, no action | "The system fails when the queue exceeds 10,000." |
| "We have implemented a solution to address the aforementioned problem." | Nominalisation, "aforementioned" | "We added a retry." |
| "The API is designed to be highly available." | Unfalsifiable | "The API is up 99.5% of the month; the last outage was 12 minutes." |
| "Users are able to utilise the dashboard." | Padding | "Coordinators use the dashboard." |
| "This is because of the fact that…" | Six words for one | "Because…" |

Read a document aloud. Any sentence you would not say to a colleague is a sentence that needs rewriting — unless it is a legal or contractual statement, where the awkwardness is doing work.

## The editing checklist

Run it in this order, and do not mix the passes:

**Structure**

- Does the first line contain the claim or the action?
- Does every section advance it?
- Is anything in the wrong document entirely?

**Paragraphs**

- One idea each?
- First sentence states the idea?
- Under six sentences?

**Sentences**

- Active, actor named?
- Under twenty-five words mostly?
- Nominalisations removed?
- Hedges replaced with numbers or deleted?

**Words**

- Jargon either shared or defined?
- Adverbs gone ("very", "quite", "really", "actually")?
- Consistent terminology? (Do not call it a "job" in section one and a "task" in section four.)

**Facts**

- Numbers agree between sections?
- Commands and paths correct?
- Names spelled correctly?
- Dates absolute ("14 March 2027") not relative ("next month")?

## Editing other people's writing

Three principles that keep the relationship:

**Edit the document, not the person.** Comment on the effect: "I stopped here because I could not tell what the recommendation was" rather than "this is unclear".

**Separate must-fix from would-prefer.** Mark blockers explicitly, and label the rest as suggestions. A reviewer who marks twelve style preferences as critical trains the author to ignore reviews.

**Suggest, do not just reject.** "Could this say 'the nightly job fails when the archive is over 2 GB'?" is a fix. "Vague" is not.

For the author receiving review: assume every comment is about the document's effect on a reader, which is data you do not have. Disagree when you have a reason, and say what you are optimising for.

## Writing under time pressure

The version that survives a bad week:

1. **Write the claim first**, one sentence, in the message or the doc.
2. **Three bullets of evidence.** Numbers if you have them.
3. **The ask**, with a date.

Six lines. Sent. It is 80% of the value of a two-page document and it takes four minutes. The document can follow for the record; the six lines are what moves the decision.

## Style guides, and why not to argue about them

A style guide's job is consistency, not correctness. Pick one (the client's, or a public one), follow it, and stop debating. Consistency lets a reader's eye skip the surface and land on the content.

Three conventions worth enforcing in technical writing regardless of guide: one term per concept, second person for instructions ("you run"), and present tense for system behaviour ("the service returns 404").

## The 30% rule

Every draft can lose 30% of its words without losing a fact. That is not a stylistic flourish; it is a measurement, and you can verify it: count the words, cut, count again, check no fact disappeared.

The cut almost always comes from: introductory throat-clearing, restatement of the previous section, hedges, adjectives, and explanations of things the reader already knows. Which is to say: from the parts written for the writer.

:::practice "Cut a draft by 30%"
1. Take 500 words of your own technical writing.
2. Count the words. Mark every sentence that does not change what the reader does.
3. Delete those, then rewrite the remaining sentences into active voice.
4. Count again. Check that no number, command, or caveat disappeared.
5. Send it to someone and ask them to state your main point in one sentence.
:::

:::resources
WATCH | Plain English for technical writing — cutting nominalisations and hedging (search: plain English technical writing editing) | https://www.youtube.com/results?search_query=plain+english+technical+writing+editing+active+voice | edit one of your own paragraphs while watching
READ | the chapter once more after the video | — | find three hedges in your last document
:::

:::checklist
- Active voice with a named actor throughout.
- Every number has a unit and a baseline.
- Nominalisations and hedges are gone, replaced by claims with confidence.
- Jargon is shared with the reader or defined once.
- The draft was cut by 30% and no fact was lost.
