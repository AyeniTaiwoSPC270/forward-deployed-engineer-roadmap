# How to mark FDE-210, and what the score tells you

**100 marks · pass 70 · exam 25% of the course mark**

> Mechanism over vocabulary. "Because React re-renders" is not a mechanism; "the effect closed over the first render's `query`" is.

## The bands

| Score | Band | What it means | What to do next |
|---|---|---|---|
| 90–100 | Distinction | Element/commit model, snapshot semantics, identity and effect ordering are all reliable; the fixes are minimal | Move on; the Next.js course is the limit now |
| 80–89 | Strong pass | Solid everywhere; one memoisation or effect-splitting slip | Reread chapters 5, 8 and 12 |
| 70–79 | Pass | Rules known, corner cases fuzzy: index keys, `&&` with `0`, stale effect closures | Redo labs 2 and 3, then the book self-check |
| 60–69 | Near miss | Can describe hooks but cannot predict the render | Repeat chapters 4, 6 and 8 before reassessment |
| below 60 | Not yet | Hook syntax without the model | Full re-read of parts one and two |

## Section rules

### Section A (20 marks, 2 each)

- A1: "element is an object" needs the "plain, cheap, not in the DOM" half.
- A3: must mention the same snapshot value; "React batches" alone earns 1.
- A5: the behaviour mark requires "read-only" or "typing does nothing"; "it warns" alone earns 1.
- A7: reference equality, not "deep comparison is slow".
- A9: the criterion is testability/domain transitions. "Complex state" earns 0.
- A10: "paired with memo or a dependency array" is required; "it caches the function" alone earns 1.

### Section B (30 marks)

- **B1 (8).** 2 per output, 2 per fix. The `0` output must be the *number* rendered, not a falsy blank.
- **B2 (8).** Both bugs are duplicate or stale state. The best fix deletes `results` state entirely; an effect with `[invoices, query]` earns 3 of 4 on the first bug (one frame of stale results).
- **B3 (7).** The sequence must be specific: A slow, B fast, A overwrites. Two guards required; `AbortError` handling is 1 mark.
- **B4 (7).** Part 2 must place the fix at the source. "Add `useMemo` around `items` here" is wrong: the parent owns the identity.

### Section C (25 marks)

- **C1 (8).** The mechanism mark needs "same key at the same position, so the instance is reused"; the fix must use `invoice.id`.
- **C2 (9).** Three separate defects, 3 each. A single rewritten effect that does all three correctly still earns full marks if each fix is identifiable. Adding `[count]` to the interval effect costs the third mark.
- **C3 (8).** Either fix is acceptable; the reasoning mark is about consistency and rollback. "Refetch everything" is not one of the two honest fixes.

### Section D (25 marks)

- **D1 (9).** Cleanup is worth 3 because it is the point. A debounce that never clears the previous timer loses them and produces one run per keystroke.
- **D2 (8).** Storing `results` in state loses 3 even if it works: the question asks for derived.
- **D3 (8).** A `div` with buttons instead of radio inputs loses the group marks; a `<select>` is acceptable only if it is labelled and controlled.

### Section E (0 marks)

If you are the interviewer, this is the answer that predicts seniority: measurement first, deletion second, memoisation last.

## What to do with the result

| Weakest section | Prescription |
|---|---|
| A | Chapters 2–4; explain out loud what a render closes over |
| B | Chapter 6 and lab 2; redo B2 by deleting state, not adding effects |
| C | Chapters 8–9; reproduce both bugs in a scratch app |
| D | Chapters 5, 10 and 13; rewrite D2 without `useState` for results |
