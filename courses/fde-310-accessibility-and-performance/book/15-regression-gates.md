# Regression gates

> Quality that is checked once is a project. Quality that is checked on every commit is a property. The difference between the two is a pipeline configuration.

## What a gate is

A gate is an automated check that blocks a merge. Three properties define a good one:

1. **It fails for a real defect** — not for style, not for a flaky environment.
2. **It names the fix** — file, line, and what to do.
3. **It is fast** — under two minutes for the whole set, because slower gates get bypassed.

Everything else is a report. Reports are useful; gates are what change behaviour.

## The accessibility gate

Three layers, cheapest first:

**Lint** — `eslint-plugin-jsx-a11y` for React, `vue-a11y` for Vue, `svelte-a11y`. Catches missing alt text, missing labels, click handlers without keyboard handlers, invalid ARIA, at author time. Zero runtime cost.

**Component tests** — `jest-axe` assertions on every component in every state. Cheap, deterministic, and catches the defects that lint cannot: missing accessible description, duplicate ids, invalid contrast tokens in a theme.

**Page scan** — Playwright with axe on the five flows that matter, run on the preview deployment. Slower, more realistic, and it catches integration defects: a form assembled from accessible components that is still unusable.

Baseline policy: on adoption, snapshot existing violations in a file (`axe-baseline.json`) and fail only on violations not in the baseline. Reduce the baseline deliberately over time; never let it grow.

## The performance gate

Performance is harder to gate because it is noisy. Three approaches that work:

**Bundle size limits.** Deterministic and fast. A config with a limit per entry point; the build fails when exceeded. This single gate prevents most JS regressions.

```json
{ "files": [
  { "path": "dist/assets/index-*.js", "maxSize": "180 kB" },
  { "path": "dist/assets/vendor-*.js", "maxSize": "140 kB" }
]}
```

**Lighthouse CI with assertions.** Run against a preview build, assert LCP/CLS/TBT thresholds, and use a median of three runs. Noisy on shared CI runners; set thresholds with a margin and watch for flakiness.

**Asset budgets.** A build step that lists every image, font, and video over a size threshold and fails. Catches the 8 MB PNG that nobody reviewed.

What not to gate: the Lighthouse performance score. It is a composite that moves for reasons unrelated to your change, and teams learn to ignore it or to game it.

## Test gates for the non-mechanical checks

Some properties cannot be asserted, and they can still be made visible in the pull request:

- **A checklist in the PR template**: keyboard tested, screen reader tested, zoom tested, captions added. Five checkboxes that a reviewer can challenge.
- **A screenshot diff** at 400% zoom and at 320px width, attached automatically.
- **A required manual test note** for changes touching forms, modals, or navigation: which flows were tested with the keyboard.

These are social gates, not technical ones, and they work when a reviewer treats an unchecked box as a blocker. That requires the team lead to enforce it twice before it becomes habit.

## The pipeline shape

```
lint (20 s) → typecheck (30 s) → unit + a11y component tests (40 s)
   → build (40 s) → bundle size budget (5 s) → asset budget (5 s)
   → preview deploy → axe page scan (60 s) → lighthouse (90 s, async)
```

Total under four minutes if parallelised. The gates that block are lint, tests, bundle size, and axe on critical flows. Lighthouse runs as a non-blocking report on pull requests and a blocking check on the main branch, where noise matters less.

## Handling flakiness honestly

A flaky gate trains the team to re-run, and re-running trains them to ignore. Three defences:

- **Median of runs** for timing-based checks.
- **Fixed environment** for anything measuring performance: same runner class, same throttle profile.
- **Quarantine** rather than deletion: a flaky test moves to a non-blocking job with an owner and a ticket, and it either gets fixed or removed within a month.

The worst outcome is a permanently red build with fifty known failures. It has negative value at that point: it teaches everyone that red is normal.

## Rolling it out to a client's team

Gates introduced as a fait accompli get disabled. The rollout that works:

1. **Measure first.** Show the current state: 340 violations, 620 KB bundle, 4.1 s LCP.
2. **Gate on new only.** Baseline the existing state, so no one has to fix history to merge.
3. **Fix in batches.** One sprint of accessibility remediation (the top ten critical), one of bundle reduction (routes and dependencies).
4. **Tighten the budget** as you improve: each sprint, lower the baseline by the number fixed.
5. **Name an owner** for the pipeline, with the authority to fix it, not just to report it.

The narrative matters: gates are not surveillance, they are the mechanism that stops the team re-doing the same remediation every eighteen months.

## What to measure about the gates themselves

- **Bypass rate** — how often merges skip the checks. Should be near zero, with every bypass recorded.
- **Time to green** — median minutes from push to passing. Under ten.
- **False positive rate** — failing checks that were not real defects. Under 5%, or the gate loses credibility.
- **Baseline trend** — the number of known violations, which should fall quarter on quarter.

## The case for two gates only

If a team can maintain only two, choose:

1. **axe on the critical flows with a baseline.**
2. **Bundle size limits per entry point.**

Together they prevent most accessibility regressions at the component level and most performance regressions at the asset level, they are fast and deterministic, and they need almost no maintenance. Add the rest when these are stable.

:::practice "Wire two gates and prove they work"
1. Add axe to the component tests, snapshot a baseline, and fail on new serious violations.
2. Add a bundle size limit for the entry point.
3. Prove both: introduce a keyboard-inaccessible button and a heavy dependency, and confirm the build fails.
4. Record time-to-green for a trivial pull request.
5. Write the rollout note for the team: what is gated, what is reported, who fixes it.
:::

:::resources
WATCH | Accessibility and performance CI gates that survive (search: axe CI bundle size budget lighthouse CI gates) | https://www.youtube.com/results?search_query=axe+CI+bundle+size+budget+lighthouse+CI+accessibility+gates | add one gate today
READ | the chapter once more after the video | — | find the failing check everyone re-runs
:::

:::checklist
- Gates fail only on real defects, name the fix, and run in under two minutes.
- axe runs on components and critical flows, with a baseline that only shrinks.
- Bundle size and asset budgets are enforced in the build.
- Bypass rate is recorded, and flaky checks are quarantined with an owner.
- The rollout baselines existing debt and tightens each sprint.
