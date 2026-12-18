# Diagrams and visual explainers

> A diagram earns its place when a reader understands something in five seconds that a paragraph would take a minute to convey. Most engineering diagrams do the opposite.

## The four diagrams worth drawing

Most architecture diagrams are decoration: boxes with names, arrows with no labels, and a title like "System overview". Four diagram types do real work:

**The data-flow diagram.** Where data comes from, what transforms it, where it lands. Arrows labelled with the payload and the trigger. Answers "what happens to an order".

**The sequence diagram.** One scenario, over time, across components. Answers "what happens when a customer cancels".

**The state diagram.** The states an object can be in and the events that move it. Answers "can a cancelled order be refunded".

**The dependency diagram.** What breaks if this service fails. Answers "what is the blast radius".

Each answers a question that prose answers badly, which is the test: if you cannot name the question, do not draw the diagram.

## Arrows must carry meaning

The single most common defect: an arrow with no label. An unlabelled arrow means "calls", "reads from", "publishes to", "replicates to", or "is deployed alongside" depending on who drew it, and the reader cannot recover which.

Label every arrow with a verb and, where it matters, the payload and the protocol:

```
[web] --POST /orders (JSON)--> [api] --INSERT--> [postgres]
                                   |
                                   +--publish order.created--> [queue] --> [worker] --HTTPS--> [provider]
```

Now the diagram is falsifiable — a reader can check the arrow against the code — which is the minimum for it to be information rather than illustration.

## Levels, and not mixing them

Diagrams confuse when they mix abstraction levels: containers, classes, and network zones in one picture. Pick a level and stay on it:

- **Context**: the system, its users, and its neighbours. Five boxes maximum.
- **Container**: the deployable units and how they talk.
- **Component**: inside one container.
- **Sequence**: one scenario across containers.

Draw the context diagram once, at the start, and keep it. Everything else is per-question.

## Colour, shape, and the discipline of constraints

Constraints make diagrams readable:

- **One colour for one meaning**, declared in a legend, and no more than three colours.
- **Shape encodes type** (box for service, cylinder for store, dashed for external).
- **Consistent direction**: data flows left to right or top to bottom, never both.
- **Text horizontal**, always. Rotated labels are unreadable on a phone and impossible to search.

If the diagram needs more than eight elements to make its point, it is two diagrams.

## Diagram source, not screenshots

Store diagrams as text: Mermaid, PlantUML, D2, or Graphviz. Text sources are diffable, reviewable in pull requests, and regenerable. A screenshot becomes wrong silently and cannot be edited by the next maintainer, who will therefore not edit it at all.

```mermaid
sequenceDiagram
  Customer->>API: POST /orders/{id}/cancel
  API->>OrderDB: set state=cancelled
  API->>Queue: publish order.cancelled
  Queue->>Provider: cancel shipment
  Provider-->>Queue: 409 already cancelled
  Queue->>OrderDB: mark reconciled
```

That sequence answers a question no paragraph answers as quickly, and it lives in the repository like any other code.

## Diagrams that age

A diagram that is not regenerated rots faster than prose, because a single changed arrow makes the whole picture wrong. Three defences:

1. **Generate from code** where possible: dependency graphs from imports, database diagrams from schema, deployment from infrastructure definitions.
2. **Annotate with a date and a scope**: "as of March 2027, production only".
3. **Keep diagrams next to the document they support**, not in a separate gallery, so they are updated with it.

## When prose beats a diagram

Diagrams fail when the information is a list, a rule, or a trade-off. A table of error codes is better as a table. A decision rule ("if the queue is over 5,000, scale before restarting") is better as a sentence.

The rule of thumb: **spatial and causal relationships** — who talks to whom, in what order, with what consequence — belong in a diagram. Everything else belongs in words or tables.

## The five-second test

Show the diagram to someone who knows the system, for five seconds, then hide it and ask: what did you learn? If the answer is "there is a queue" and the diagram's point was "the queue is where duplicates are introduced", the diagram failed.

Then show it to someone who does not know the system and ask what they would need explained. Every answer is either a missing label or a missing level.

## Explaining a complex change visually

For a design proposal, three pictures do most of the persuasion:

1. **Today**, with the pain highlighted.
2. **Proposed**, with the change emphasised.
3. **Sequence of the critical path**, showing where the new step fits.

The pair of before/after diagrams is often more persuasive than the whole prose argument, because it makes the size of the change obvious. Draw them first; the prose becomes easier to write afterwards.

## Diagrams in the incident review

The postmortem is the moment a diagram is worth more than at any other time, because the audience is mixed and the question is causal. Three pictures carry the whole review:

**The timeline.** A horizontal line with timestamps: alert fires, on-call sees it, first hypothesis, provider disabled, backlog drains, resolved. Mark the detection gap (incident starts to alert) and the response gap (alert to first action). Those two numbers are the only ones that reliably produce better outcomes next time, and they are invisible in prose.

**The blast radius.** Which customers, which regions, which flows, with numbers on the boxes. "40% of checkout attempts" is a claim; a diagram with the affected path highlighted in a flow of six components is an explanation, and it is what the client's sponsor will look at.

**The causal chain**, not the single cause. Failures are chains: a configuration change, a validation that did not catch it, a rollout that did not stage, a monitor that measured the wrong thing. Drawn in sequence, each link suggests a different action; flattened into one sentence, only the last link gets fixed.

Two rules for review diagrams. First, label the unknown: a box marked "cause not established" is honest and prompts further work, whereas an omitted box lets everyone assume a complete story. Second, distinguish what you measured from what you inferred — a dashed outline for inference is enough, and it prevents a plausible narrative from becoming the official record.

Keep the diagrams with the review document, stored as text, so the next incident can be compared against this one. Two timelines side by side, a quarter apart, is the most persuasive evidence a delivery team can present about its own reliability.

:::practice "Draw three diagrams for one system"
1. Draw the context diagram: users, system, neighbours, five boxes maximum.
2. Draw a sequence diagram for one scenario, with every arrow labelled by verb and payload.
3. Draw the dependency diagram for one failure: what breaks when the database is unreachable.
4. Store all three as text, render them, and have someone run the five-second test on each.
5. Fix the labels they could not read.
:::

:::resources
WATCH | Architecture diagrams that communicate — C4 model and sequence diagrams (search: C4 model architecture diagrams communication) | https://www.youtube.com/results?search_query=C4+model+architecture+diagrams+sequence+diagram+best+practices | sketch the four levels
READ | the chapter once more after the video | — | find a diagram with unlabelled arrows
:::

:::checklist
- Every diagram answers one named question, at one level.
- Every arrow is labelled with a verb, and payloads where relevant.
- Diagrams are stored as text and reviewed like code.
- Colour and shape meanings are declared and used consistently.
- Incident reviews contain a timeline with detection and response gaps, and a causal chain.
- The five-second test was run with a reader who is not the author.
