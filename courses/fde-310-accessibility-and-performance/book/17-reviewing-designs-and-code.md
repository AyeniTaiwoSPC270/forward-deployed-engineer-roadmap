# Reviewing designs and code

> Accessibility and performance are decided in design review and code review, long before an audit finds them. Both reviews need specific questions, or they default to taste.

## The design review

A design that arrives as a Figma file already contains the decisions that will cost the most: colour pairs, motion, layout, interaction model. Reviewing it afterwards is cheaper than building it wrongly, and it is ten minutes of work.

Seven questions, asked of every screen:

1. **What is the reading order?** If the visual order and the DOM order would differ, that is a defect to fix in the design, not a CSS hack later.
2. **What happens at 320px and at 400% zoom?** Ask for a narrow variant; if the design only exists at desktop width, the responsive behaviour is being invented by the developer.
3. **Where is focus, and what does it look like?** Every overlay, every menu, every route change. A design with no focus state has not considered keyboard users.
4. **Which elements are semantic?** A "link" that performs an action is a button; a heading that is styled smaller is still a heading. Naming the element in the design avoids the `div` with `onClick`.
5. **Is colour carrying meaning alone?** Status chips, chart series, error states, required fields.
6. **What are the contrast ratios of these pairs?** Ask for the tokens, not the hex values in the mock.
7. **What motion is specified, and what is the reduced-motion version?** Any animation over 200 ms needs an answer, and any parallax needs a static alternative.

The output of the review is not approval; it is a short list of changes before build. Teams that do this consistently stop having accessibility remediation projects, because the defects never enter the codebase.

## Design system as the enforcement point

The cheapest place to fix a class of defects is the component, once. A design system's job for accessibility:

- **Tokens** with tested contrast pairs, in every theme.
- **Components** with keyboard behaviour, focus styles, ARIA wiring, and error handling built in.
- **Documentation** that says which element it renders and which keyboard interactions it supports.
- **Tests** per component, including axe and interaction tests.
- **A rule** that applications may not build interactive components outside the system without review.

The failure mode is a design system that is accessible in its documentation and not in its implementation. Test the components, not the docs.

## The code review

Five checks, ten minutes, and they catch most of what an audit would:

**Semantics.** Is this a native element? If not, is there a documented reason, and does it have role, name, state, and keyboard handling?

**Names.** Does every control have an accessible name from visible text? Do icon buttons have `aria-label` and `aria-hidden` on the icon?

**Focus.** On open, close, delete, and navigation: where does focus go? Is it visible? Is it restored?

**Announcements.** Does anything change without the user acting? Is there a live region present before the change?

**Cost.** Does this pull in a new dependency? How large? Does it add a request on the critical path? Is the image dimensioned and correctly sized?

In a pull request, a reviewer can ask these five questions in a comment template. Without the template, they will review naming and formatting, which is what people default to.

## Reviewing performance in code review

Bundle and runtime cost are reviewable, concretely:

- **New dependency**: size in the analyser, alternatives considered, whether it is dynamically imported.
- **New image or font**: format, dimensions, `srcset`, priority, budget.
- **New third-party script**: owner, purpose, cost, deferral strategy.
- **New data fetch**: is it on the critical path, does it waterfall, is it cached?
- **New list rendering**: virtualised if long, keys stable, no layout reads in loops.
- **New animation**: duration, reduced-motion handling, whether it animates layout properties.

The pull-request comment "this adds 68 KB to the first-load bundle, can it be dynamically imported?" is a normal engineering review comment. In teams where that sentence is never said, the bundle grows monotonically and nobody knows why.

## The pre-launch review

Before a feature ships to a client, a fifteen-minute pass on the flows it adds:

1. Keyboard-only completion.
2. Screen reader completion of the first three steps.
3. 400% zoom, 320px width.
4. Cold-cache load on a throttled profile; note LCP.
5. Field data check after a day in production.

Five checks, and a rule: **a feature that fails any of them does not ship, or ships behind a flag with a dated fix**. The rule is what turns the review from advice into a control.

## Reviewing the client's existing product

A different task: an audit that is also a commercial conversation. Structure:

- **Quick wins first** — the top five defects that are cheap: contrast tokens, missing labels, `outline: none`, one unoptimised hero, one third-party script. Fix them in the first week and the client sees progress immediately.
- **Structural items second** — the component library, the hydration model, the CDN configuration. These need a plan and a budget.
- **Evidence throughout** — measured before and after, on a real device.

The sequencing matters politically: a report listing 200 problems produces despair; a week of fixes and a measured improvement produces a mandate.

## The culture of "not reviewing it in"

The last mechanism, and the one that outlasts you: the team treats accessibility and performance as part of the definition of done, in the same category as tests. That is achieved by three things, in order — the gates (previous chapter), the review checklist, and someone senior saying no to a merge that fails the checklist.

Engineering culture is mostly what is enforced when it is inconvenient. Everything else is a poster.

:::practice "Review three artefacts"
1. Take a screen design and answer the seven design questions. List the changes needed before build.
2. Take a pull request that adds an interactive component. Apply the five code checks and write the comments you would leave.
3. Take a newly shipped feature and run the pre-launch review: keyboard, screen reader, zoom, throttled load.
4. For each finding, decide: block, flag, or ticket. Write the rule you would apply next time.
:::

:::resources
WATCH | Reviewing designs and PRs for accessibility and performance (search: accessibility design review checklist code review) | https://www.youtube.com/results?search_query=accessibility+design+review+checklist+code+review+frontend | build the five-question checklist
READ | the chapter once more after the video | — | find the PR comment nobody made
:::

:::checklist
- Designs are reviewed for order, zoom, focus, semantics, colour, contrast, and motion.
- The design system enforces tokens and keyboard behaviour in tested components.
- Code review asks five questions, with a template that makes them routine.
- A pre-launch pass covers keyboard, screen reader, zoom, and throttled load.
- Someone senior blocks merges that fail the checklist, consistently.
