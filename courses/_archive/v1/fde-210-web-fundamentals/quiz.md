# FDE-210 · Quiz & Exam

**Rules:** `Q1` 20 min closed book. `E1` 45 min, docs allowed, no AI. Key in `quiz-key.md`.

## `Q1` · HTTP, CSS, DOM · 10 pts · W31

10 questions · 1 pt each.

1. Which method is idempotent: `POST` or `PUT`? Why does it matter for retries?
2. What is the difference between `401` and `403`?
3. What does `304` mean and what saves bandwidth when it happens?
4. In the box model, does `width: 100px` include padding by default? How do you change that?
5. When would you use Grid instead of Flexbox? One sentence.
6. Name three form attributes that give you validation without JavaScript.
7. What does `<label for="email">` do for a screen reader and for mouse users?
8. What is the difference between `localStorage`, `sessionStorage` and a cookie — one line each?
9. Why is `element.innerHTML = userInput` dangerous, and what do you use instead?
10. What happens, step by step, when a `<form>` with no `action` and no JS is submitted?

## `E1` · Exam · 15 pts · W31 Fri

45 minutes. You are given a 60-line page (HTML + CSS + JS) in `work/FDE-210/E1/`.

1. **(6)** Find six bugs: a missing `alt`, an inaccessible button (`div` with `onclick`), a layout that breaks at 360 px, an event listener attached inside a loop that leaks, `innerHTML` with user data, and a form that reloads the page.
2. **(6)** Fix three of them (your choice), showing the before/after.
3. **(3)** Write one sentence per bug naming the user impact — who is affected and how.

Answers in `work/FDE-210/E1/answers.md` with code blocks.
