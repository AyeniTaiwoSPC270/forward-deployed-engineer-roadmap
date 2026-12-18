# FDE-220 · Assignment Briefs

**100 points total.** Submissions in `work/FDE-220/<ID>/` with a `NOTES.md`.

> `NOTES.md` = 15% of each item. Here it must answer one question: **"what state did you decide *not* to keep, and why?"** If you stored something in state that could have been derived, you will be asked about it.

🧪 Run before submitting:

```bash
npm install && npm run typecheck && npm test
```

---

## `A1` · Assignment — Multi-step form · 20 pts · set W33 · due W34 Sun

**Do this:** a 3-step "create ticket" wizard in React + TypeScript:
1. **Step 1:** title, description, priority.
2. **Step 2:** assignee, tags, due date.
3. **Step 3:** review + submit (simulated API call with a 1.5 s delay).

Requirements:
- One state object for the draft; step index is separate.
- Per-step validation; you cannot advance with errors.
- Back navigation preserves everything.
- Submit failure keeps the data and shows a retry.
- Every field labelled; focus moves to the first invalid field on a failed advance.
- 5 component tests using `getByRole` / `getByLabelText`.

**Submit:** `A1/` + `A1/NOTES.md`.

**Rubric (20):** 8 behaviour and validation · 4 accessibility (labels, focus management) · 5 tests are behaviour-level · 3 `NOTES.md`.

---

## `Q1` · Quiz — 10 pts · due W35

10 questions: when a component re-renders, `useState` vs derived value, effect dependencies, cleanup, controlled vs uncontrolled inputs, keys. In `quiz.md`.

---

## `A2` · Assignment — TypeScript + zod at the boundary · 15 pts · set W35 · due W36 Sun

**Do this:** take `opsboard-lite` and:
1. Convert all components to `.tsx` with explicit prop types.
2. Define a `Ticket` type and a matching `zod` schema; validate every API/localStorage read.
3. Create a typed API layer (`src/api/tickets.ts`) that returns `Result<Ticket[], ApiError>` — no throwing.
4. Type the error union so a `switch` on `error.kind` is exhaustive.
5. Zero `any`. Zero non-null assertions (`!`) in application code.

**Submit:** the converted project, `A2/NOTES.md` with a short "what the types caught" list (min. 3 real bugs).

**Rubric (15):** 6 types are accurate and not `any`-shaped · 5 validation at the boundary, with graceful failure · 4 `NOTES.md` lists real caught bugs.

---

## `Q2` · Quiz — 10 pts · due W37

8 questions: narrowing, discriminated unions, generics, `unknown` vs `any`, `satisfies`, zod inference.

---

## `E1` · Exam — 15 pts · due W37 Fri

60 min, open docs, closed AI: you are given a component with three bugs — a missing key causing input mix-ups, an effect loop, and a stale closure in an interval. Fix all three, and write one sentence per bug naming the cause.

**Rubric (15):** 4 + 4 + 4 for the fixes · 3 for correct cause statements.

---

## `P1` · Project — `opsboard-web` · 30 pts · set W36 · due W38 Sun

**Goal:** portfolio artefact **#5** — the real front end of OpsBoard, which stays your UI for the rest of the programme.

**Do this:**
- Ticket list with filters (status, assignee, priority), search debounced at 250 ms, sortable columns.
- Detail panel with edit + optimistic update and rollback on failure.
- Create flow reusing `A1`.
- Global state only where truly global (auth/user, filters); everything else local.
- Custom hooks: `useTickets`, `useDebounced`, `useOptimisticUpdate`.
- 12+ tests: hooks, filters, optimistic rollback, error and empty states.
- `README.md` with a component tree diagram and a screenshot.

**Data source:** until `FDE-230` exists, use a typed mock API with artificial latency and a 10% failure rate — so you are forced to handle failure everywhere.

**Submit:** the project, `P1/README.md`, `P1/NOTES.md`.

**Rubric (30):** 10 features and state correctness (no derived state in `useState`) · 7 optimistic updates with correct rollback · 6 tests · 4 accessibility · 3 README + `NOTES.md`.

**Anti-pattern watchlist (each costs points):** `useEffect` used to derive state; `any`; index-as-key on a mutable list; fetch-on-every-render; error swallowed in a `catch {}`.
