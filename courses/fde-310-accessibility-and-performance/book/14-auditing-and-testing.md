# Auditing and testing accessibility

> Automated tools find roughly a third of accessibility defects. They find the third that is mechanical, and they find it reliably. Knowing which third you have not checked is the skill.

## What automation can and cannot see

**Automation is good at:** contrast ratios, missing `alt`, missing labels, duplicate ids, invalid ARIA, heading order, page language, link text ambiguity, table header association, form field naming.

**Automation cannot judge:** whether the alt text is meaningful, whether focus order makes sense, whether a custom widget's keyboard behaviour is complete, whether an error message is understandable, whether the reading order matches the visual order, whether a screen reader experience is coherent.

The common mistake is treating a clean scan as a pass. A page can score 100 on Lighthouse and be unusable: an unlabelled `div` with an `onClick`, an alt text of "image", a modal that traps focus forever.

## The audit sequence

An audit that produces a useful report, in this order:

1. **Scope.** Which pages, which flows, which states (empty, loading, error, long content). List them; audits that sample a homepage are worthless.
2. **Automated scan.** axe-core or similar, on every page in scope. Export the violations with element selectors.
3. **Keyboard-only pass.** Every flow, no mouse. Record the tab order problems, the traps, the invisible focus.
4. **Screen reader pass.** Every flow, one browser and one screen reader, both documented. Record what is announced versus what is shown.
5. **Zoom, reflow, spacing.** 400% at 1280px, 200% text-only, text-spacing overrides, forced colours.
6. **Content review.** Alt text quality, heading semantics, link text, error message clarity, reading level.
7. **WCAG mapping.** Assign each finding its success criterion, and a severity.

The report is the deliverable: criterion, severity, evidence (screenshot or recording), affected pages, and a suggested fix. Without criterion and evidence, findings are argued about; with them, they are accepted.

## Severity that means something

A four-level scale that clients understand:

**Critical** — a user cannot complete the task at all (keyboard trap, no accessible name on a required field, a form that cannot be submitted).

**Serious** — a user can complete the task with significant difficulty (poor contrast, missing error association, focus lost after an action).

**Moderate** — friction or confusion (ambiguous link text, missing landmark, heading level skipped).

**Minor** — cosmetic or technical (redundant ARIA, `lang` on a foreign phrase missing).

Sort the report by severity, not by page. A client who reads the top five critical items understands the risk; a client who reads 180 unsorted violations does nothing.

## Testing with a screen reader, practically

Two hours to basic competence, and it changes how you build:

1. **Choose the pair you will test with**: VoiceOver + Safari on macOS, or NVDA + Firefox/Chrome on Windows. Document the pair in your test plan; results differ across combinations.
2. **Learn six commands**: next item, next heading, next landmark, next form field, next link, activate.
3. **Turn the screen off**, literally or by looking away, and complete the flow.
4. **Note the announcements verbatim.** "Button, button, button" on a toolbar is a defect: three controls with no names.
5. **Check the three states**: initial announcement, state change (expanded, invalid, checked), and error.

The discoveries that recur: a form that never announces its error summary, a modal that reads the page behind it, a table read as a stream of numbers, a custom dropdown that announces "combo box" and nothing else.

## Automated testing in CI

Three levels, all worth having:

**Static linting** — `eslint-plugin-jsx-a11y` (React) or equivalent. Catches missing alt, invalid ARIA, click handlers without keyboard handlers, at author time.

**Component tests** — render each component in each state and assert with `jest-axe` or `vitest-axe`: no violations, and the accessible name is the expected string.

```js
it('announces the error', async () => {
  render(<Field label="Email" error="Enter an email" />);
  expect(screen.getByLabelText('Email')).toHaveAccessibleDescription('Enter an email');
  expect(await axe(container)).toHaveNoViolations();
});
```

**Page-level scan** — Playwright with `@axe-core/playwright` on the critical flows, failing the build on serious or critical violations.

The important discipline: baseline the existing violations, then fail only on new ones. A build that fails on 400 historical violations is a build that gets disabled within a week.

## Regression testing that catches the real thing

Automated scans catch mechanical regressions. The non-mechanical ones need scripted, human checks. A quarterly manual script, twenty items, is enough:

- Keyboard: tab to the primary action on five key pages; no traps; focus visible.
- Screen reader: complete one critical flow; error states announced.
- Zoom: 400% reflow on the checkout or equivalent.
- Contrast: any new colour tokens since last quarter.
- Motion: reduced-motion on the animated components.
- Documents: any PDF delivered since last quarter is tagged.

Twenty items, ninety minutes, once a quarter. It is the difference between an accessible product and an accessible launch.

## Producing the client-facing report

Structure that procurement teams accept:

1. **Scope and method** — pages, tools, browsers, assistive technologies, and what was not tested.
2. **Summary** — counts by severity, the three biggest risks in plain language.
3. **Findings** — criterion, severity, evidence, affected pages, recommended fix, effort estimate.
4. **Remediation plan** — ordered by severity and dependency, with dates.
5. **Statement of partial conformance**, if applicable, and what remains.

Never claim full conformance. "Tested against WCAG 2.2 AA on these 24 pages with these tools and these assistive technologies; known gaps are listed" is credible and defensible. "Fully accessible" invites a counter-example and destroys trust.

## The audit you do for yourself

Before any client audit, run a self-audit on the five flows that matter. It takes a day and it converts a likely failure into a list of known issues with dates. Clients respond well to "we found these twelve issues; eight are fixed, four are scheduled" — much better than to a surprise.

:::practice "Run a real audit"
1. Choose three pages and three flows, including one error state.
2. Run axe-core; export violations.
3. Do a keyboard-only pass and a screen-reader pass; record announcements verbatim.
4. Test 400% zoom, forced colours, and reduced motion.
5. Write the report: severity-sorted findings with criterion and evidence, plus a remediation plan with dates.
:::

:::resources
WATCH | Auditing accessibility with axe and screen readers (search: accessibility audit axe-core screen reader testing manual) | https://www.youtube.com/results?search_query=accessibility+audit+axe-core+screen+reader+manual+testing | run axe on one page today
READ | the chapter once more after the video | — | find the scan that looked clean and was not
:::

:::checklist
- The audit covers pages, flows, and states, with method documented.
- Findings carry WCAG criterion, severity, evidence, and a fix.
- Automated scans are in CI with a baseline, failing only on new serious issues.
- A quarterly manual script covers keyboard, screen reader, zoom, motion.
- Reports claim tested scope, never full conformance.
