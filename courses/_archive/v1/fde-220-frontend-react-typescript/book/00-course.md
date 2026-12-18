# Frontend Engineering: React + TypeScript

:::figure ../../_shared/fde-loop.svg "The six-stage loop every course in this programme serves: discover, prototype, deploy, operate, prove, tell."
:::

| Field | Detail |
|---|---|
| **Credits** | 3 (72 hours) |
| **Weeks** | 33–38 · 5 Jul – 15 Aug 2027 |
| **Prerequisites** | FDE-210 |
| **Assessment** | 100 points — the assessment section |
| **Pass mark** | 70/100 |
| **Auto-graded** |  `tests/` |

## Why this course exists

Customer-facing internal tools are overwhelmingly React. An FDE who can take a Figma-less sketch from a customer's ops manager and turn it into a typed, tested screen in two days is worth a great deal — and is expected to do it while the customer watches. TypeScript matters because customer data is always messier than your assumptions, and types are how you catch that before they see it.

## Learning outcomes

1. Build components with props, state, and derived values; know when *not* to use state.
2. Manage server state properly: loading, error, empty, success — all four rendered.
3. Type API responses with TypeScript and validate them at the boundary instead of trusting them.
4. Write custom hooks to share data-fetching logic.
5. Test components with accessible queries (`getByRole`), not CSS selectors.
6. Split a screen into a component tree before writing any JSX.

## Weekly plan

| Week | Focus | Watch / read (free) | Deliverable |
|---|---|---|---|
| **33** | Components, JSX, props, lists, keys | react.dev **Learn** §Describing the UI | — |
| **34** | State, events, forms, lifting state | react.dev **Learn** §Adding Interactivity | `A1` |
| **35** | Effects, fetching, cleanup, race conditions | react.dev **Learn** §Escape Hatches · "You Might Not Need an Effect" | `Q1` |
| **36** | TypeScript: types, generics, narrowing, zod | TS Handbook **Everyday Types**, **Narrowing**, **Generics** | `A2` |
| **37** | Hooks, context, testing components | react.dev **Learn** §Reusing Logic · Testing Library docs | `Q2`, `E1` |
| **38** | Build week — typed dashboard | Full Stack Open **Part 1–2** (fullstackopen.com) | `P1` |

**Deload week:** week 36 (6 hours).

## Method

- **Component tree on paper first.** 10 minutes of boxes before any code saves an hour of refactoring.
- **Type the boundary, not the inside.** Validate the API response with zod; let inference handle the rest.
- **Test through the DOM the user sees.** If a test needs an implementation detail to pass, the component is wrong.

## Assessment

| ID | Type | Points | Set | Due | What it is |
|---|---|---|---|---|---|
| `A1` | Assignment | 20 | W34 | W34 Sun | Multi-step form with validation and keyboard support |
| `Q1` | Quiz | 10 | W35 | W35 Fri | 10 questions: state, effects, re-render causes |
| `A2` | Assignment | 15 | W36 | W36 Sun | Convert `opsboard-lite` to TypeScript with a zod-validated API layer |
| `Q2` | Quiz | 10 | W37 | W37 Fri | 8 questions: narrowing, generics, `unknown` vs `any` |
| `E1` | Exam | 15 | W37 | W37 Fri | 60 min: given a broken component, fix 3 bugs (keys, effect loop, stale closure) |
| `P1` | Project | 30 | W36 | W38 Sun | **`opsboard-web`** — typed, tested ticket dashboard with filters, optimistic updates, and a components README |
| | | **100** | | | |

## Auto-graded tests

```bash
npm install && npm run typecheck && npm test
```

`L`/`A` code is graded by the suite; the `P1` rubric adds design consistency and accessibility rows.

## Passing criteria

- ≥70/100, **and**
- `npm run typecheck` clean with **no `any`** in application code, **and**
- ≥6 component tests that use accessible queries.

## Portfolio artefact

**`opsboard-web`** — the browser half of OpsBoard. By FDE-230 it talks to a real API and a real database; by the capstone it is the UI on your AI feature.

## Next

`FDE-230 Backend Engineering: FastAPI + REST` — week 39.
