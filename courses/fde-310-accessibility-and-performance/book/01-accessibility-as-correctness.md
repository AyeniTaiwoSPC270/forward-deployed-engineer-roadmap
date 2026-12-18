# Accessibility is correctness

> A button that a keyboard cannot reach is a button that does not work. Accessibility is not a feature added for a minority; it is the set of conditions under which an interface is operable at all.

## The framing that changes the work

Most teams treat accessibility as a compliance task: a checklist at the end, a scan before launch, a remediation sprint when a client's procurement team asks about WCAG. That framing guarantees three outcomes: the work happens late, it is minimised, and it is done badly.

The framing that produces good interfaces is simpler. **An interface is a contract between a user and a system.** Accessibility asks whether that contract holds when the user's input device, output channel, or attention differs from the default. A form that requires a mouse is broken for anyone without one. A status message that appears in colour only is broken for anyone who cannot distinguish the colour. A modal that traps focus is broken for anyone using a screen reader.

None of those are edge cases. They are defects, and they have the same status as a crash.

## Who the users actually are

The population is much larger than the stereotype, and it changes over a lifetime:

- **Permanent**: blindness, low vision, deafness, motor impairment, cognitive differences, chronic pain.
- **Temporary**: a broken wrist, an eye infection, a migraine, a noisy train, a phone in bright sunlight.
- **Situational**: one hand holding a child, driving, a slow connection, an old laptop, a screen at 200% zoom on a 13-inch display.

Design that works for the permanent case works for all three. Curb cuts were built for wheelchairs and are used by prams, suitcases, and delivery trolleys. The same pattern holds for captions, keyboard support, and readable contrast.

There is also a commercial fact: accessibility failures are a procurement blocker for public-sector clients and a growing number of enterprises. A forward deployed engineer who can produce a credible conformance report is worth more than one who cannot.

## WCAG in one page

The Web Content Accessibility Guidelines organise requirements under four principles, remembered as POUR:

**Perceivable.** Information must be available to the senses the user has. Text alternatives for images, captions for video, sufficient contrast, content that survives zoom and reflow.

**Operable.** Every function available from a keyboard; no traps; enough time; no content that flashes; navigation that can be skipped.

**Understandable.** Predictable behaviour, consistent navigation, labelled inputs, errors that say what went wrong and how to fix it.

**Robust.** Works with assistive technology, including when the markup is parsed by tools that are not browsers.

Three conformance levels: A (minimum), AA (the practical target, and what almost every policy references), AAA (specialised, not a general target). The working rule for client work: **AA, on the pages that matter, verified by hand and by tool.**

The individual success criteria are numbered (1.4.3 Contrast, 2.1.1 Keyboard). Learn to cite them; a defect report that says "1.4.3: contrast 3.1:1 on the muted label, needs 4.5:1" is actionable in a way that "the grey text is hard to read" is not.

## The five failures that account for most of the damage

From audits of real products, in order of frequency:

1. **Unlabelled form controls.** A placeholder is not a label. An input with no accessible name is announced as "edit text" and the user has no idea what to type.
2. **Non-semantic interactive elements.** A `div` with an `onClick` is invisible to the keyboard and to the accessibility tree. Use `button`.
3. **Missing or misleading focus indication.** `outline: none` with no replacement makes keyboard use impossible.
4. **Contrast below 4.5:1** on body text, and below 3:1 on large text, icons, and boundaries — including placeholder text and disabled states.
5. **Errors communicated only by colour**, with no text, no icon, and no programmatic association between the message and the field.

Each is cheap to prevent at build time and expensive to fix after a client's audit. The whole discipline is mostly about preventing these five systematically rather than inspecting for them at the end.

## What "accessible" feels like to build

Once the framing is right, the daily practice is unremarkable:

- Start from semantic HTML and only reach for ARIA when HTML has no element for the job.
- Build every interactive component with keyboard behaviour first: Tab to reach, Enter or Space to activate, Escape to dismiss, arrows where the pattern requires them.
- Name every control, in the markup, from visible text where possible.
- Test with the keyboard only, once per feature, for two minutes.
- Test with a screen reader for five minutes per release, on the flow that matters most.
- Run an automated scan in CI so the mechanical failures never reach review.

None of these require a specialist. They require the same discipline as writing tests: done continuously, they are cheap; done at the end, they are a project.

## The cost argument, honestly

The claim "accessibility is free if you do it from the start" is mostly true and slightly overstated. Doing it from the start costs perhaps 5–10% additional effort on a component, and it is effort you would spend anyway on keyboard support, error handling, and semantic markup if you cared about quality.

The real cost curves:

| When addressed | Relative cost |
|---|---|
| During component design | 1× |
| During feature build | 2–3× |
| After QA, before launch | 5–10× |
| After a client audit | 10–20×, plus credibility |

The last row is the one that matters commercially. A failed accessibility audit during procurement delays a launch by weeks and is remembered.

## Accessibility and performance are the same argument

Both are about the conditions under which the product works: a slow connection, an old device, an assistive technology, a distracting environment. Both are routinely deferred as polish and both are structural. Both are cheap when designed in and expensive when retrofitted. Both are measurable, and both can be enforced in CI.

That is why they share a book. The engineer who can say "this page loads in 1.8 seconds on a mid-range Android phone and is operable by keyboard and screen reader" has described the product's actual quality, not two compliance items.

## The standard this book holds you to

By the end, you should be able to:

- Audit a page and produce a defect list with WCAG criteria, severity, and evidence.
- Fix the five common failures without a framework, from semantic markup up.
- Set a performance budget, measure against it on a throttled device, and enforce it in CI.
- Explain, to a client's procurement team, what you have verified and what you have not.
- Leave behind a team that keeps the standard after you go.

That last item is the real deliverable, and it is the reason this book ends with handover rather than with a checklist.

:::practice "Audit one page by hand"
1. Open any page you have built. Unplug your mouse.
2. Complete the page's primary task using only Tab, Enter, Space, Escape, and arrows. Note every point where you get stuck.
3. Turn on your OS screen reader (VoiceOver, NVDA, or Orca) and repeat the first three steps. Note what is announced for each control.
4. Zoom to 200% and note what breaks.
5. Write five defects, each with the WCAG criterion, the evidence, and a severity.
:::

:::resources
WATCH | Accessibility as correctness — WCAG, POUR, and the five common failures (search: web accessibility WCAG POUR principles introduction) | https://www.youtube.com/results?search_query=web+accessibility+WCAG+POUR+principles+introduction | list the four principles and three levels from memory
READ | the chapter once more after the video | — | find the unlabelled input in your own code
:::

:::checklist
- Accessibility is treated as correctness, not compliance, and scheduled with the build.
- WCAG AA is the target, verified by hand and by tool, on the paths that matter.
- Defects are reported with criterion numbers, evidence, and severity.
- The five common failures are prevented systematically, not audited for at the end.
- You can state the cost curve for fixing at design, build, QA, and post-audit.
