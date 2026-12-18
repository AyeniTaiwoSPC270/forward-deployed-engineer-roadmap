# FDE-220 · Quizzes & Exam

**Rules:** 20 min each, closed book, no AI, no editor. Key in `quiz-key.md`.

## `Q1` · State and effects · 10 pts · W35

10 questions · 1 pt each.

1. Name three things that cause a component to re-render.
2. You have `firstName` and `lastName` in state and compute `fullName` during render. Why is that better than a third piece of state?
3. What is wrong with this effect?
   ```tsx
   useEffect(() => { setCount(count + 1) })
   ```
4. When does the cleanup function returned by `useEffect` run?
5. Why must list items have a stable `key`, and why is the array index a poor key for a mutable list?
6. What is the difference between a controlled and an uncontrolled input?
7. `useState` setter called twice in a row with the same value: how many re-renders?
8. What does "lifting state up" mean and when do you need it?
9. Why does `onClick={() => handleSave()}` work while `onClick={handleSave()}` is a bug?
10. A component fetches data in an effect and the user navigates away before the response arrives. What two problems can occur, and how do you prevent them?

## `Q2` · TypeScript · 10 pts · W37

8 questions, 1.25 pts each (round to 10).

1. What is the difference between `unknown` and `any`?
2. Given `type Status = "open" | "closed"`, why is `switch` on it safer than `if (status === "open")`?
3. Write a generic `function first<T>(items: T[]): T | undefined`.
4. What does `as const` do to an object literal?
5. Why should API responses be typed as `unknown` and validated rather than cast with `as Ticket`?
6. What is a discriminated union? Give a two-line example.
7. What does the `satisfies` operator add over a type annotation?
8. Why is the non-null assertion `!` a code smell in application code?

## `E1` · Exam · 15 pts · W37 Fri

60 min, docs allowed, no AI. A single component file with three bugs:

1. A list rendered with `key={index}` where rows are editable — typed text appears in the wrong row.
2. An effect with a missing dependency causing an infinite loop.
3. A `setInterval` closure capturing a stale value.

For each: name the bug, explain the mechanism in one sentence, show the fix.
