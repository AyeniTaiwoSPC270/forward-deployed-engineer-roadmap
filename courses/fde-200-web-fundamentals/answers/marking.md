# How to mark FDE-200, and what the score tells you

**100 marks · pass 70 · exam 25% of the course mark**

> This paper marks mechanism, not vocabulary. Values must be exact; the reason must name the browser rule. A correct number with a vague reason earns half, and a plausible story with a wrong number earns nothing.

## The bands

| Score | Band | What it means | What to do next |
|---|---|---|---|
| 90–100 | Distinction | Specificity, box arithmetic and the cache decision are automatic; diagnoses name the rule, not the symptom | Move on; labs 5–8 are the limit now |
| 80–89 | Strong pass | All sections solid; one arithmetic slip or a fix without its mechanism | Reread the chapter behind the lost marks |
| 70–79 | Pass | Mechanism mostly there; `content-box` versus `border-box`, or `min-width: auto`, is fuzzy | Redo labs 2 and 5, then the self-check |
| 60–69 | Near miss | Can describe the pipeline but cannot compute with it | Repeat chapters 5, 6 and 7 before reassessment |
| below 60 | Not yet | Recalling rules without being able to apply them | Full re-read of parts one and two |

Reassessment is the same paper with different markup; there is no oral component for this course.

## Section rules

### Section A (20 marks, 2 each)

Each question is one idea plus one value or reason: 1 + 1. The discriminators are A2 (`372`, not `352`), A5 (`no-cache` revalidates; it does not skip the cache) and A10 (401 versus 403).

- A1: both tuples must be right; `(1,2,0)` is wrong because an element selector counts.
- A3: 24 px **and** "they collapse" — two separate marks.
- A6: all three in order, or nothing. Partial order proves the phase model is not held.
- A9: "LCP measures loading speed" earns 1; the two causes earn the second.

### Section B (25 marks)

B1 gives 3 for five tuples; half credit for four correct. B1.3 must say **purple** and name `(0,1,1)`; "the more specific one" earns 1 of 3.

B2: one mark per defect (max 3), one per explanation, one per corrected markup. A learner who wraps the input in a `<label>` has done it correctly. A learner who adds `aria-label` to the email input also has it — accept it, but note that this is the case where a visible label is the better answer.

B3.1: the problem is per-row listeners (2), the delegation code must test `closest` **and** use one listener on the container (2). A handler on `document` that filters by tag is acceptable. B3.2: injection (2), and the lost-node consequence (1).

### Section C (25 marks)

Marks are for diagnosis, not repair.

- C1: 4 for "`width: 100%` is the content box; padding is added outside it". A learner who says "padding overflows" without naming the box model earns 2. Each fix 2; the second fix must be a different mechanism (`width: auto` or `max-width`), not a second spelling of `border-box`.
- C2: 5 for `min-width: auto` resolving to min-content; 2 for the fix; 2 for saying why the floor exists (it protects content from being clipped). "Add `overflow: hidden`" alone earns 2 for the fix and 0 for the cause.
- C3: 3 for the duplicate listener, 3 for the delegated handler also firing; the corrected approach must **remove** one of the two, not add `stopPropagation` (which earns 0 for the last 2 and a note about event hygiene).

### Section D (20 marks)

D1 is marked by running it: 4 linearisation (threshold `0.03928`, the two branches), 3 luminance (coefficients and 0–1 inputs), 3 ratio (max/min order, `+0.05`), 2 return shape and thresholds. `#767676` on white must give 4.54 and pass normal; `#777777` must give 4.48 and fail normal but pass large.

D2: 3 delegation on the container, 2 `closest` on `event.target`, 2 the guard for clicks elsewhere, 1 works for later rows and no `stopPropagation`. A handler bound per row earns 0 for delegation even if it works today.

### Section E (10 marks)

E1: 3 for three ordered changes, 1 for a measurement per step, 1 for justifying the order. "Compress the image first" is a defensible order only if the learner argues from the waterfall — accept it then.

E2: 2 for the consequence (sighted keyboard users lose their place; WCAG 2.4.7), 2 for the two changes (`:focus-visible`, a visible high-contrast indicator), 1 for the tab-through check. "Add `outline: none` with a `box-shadow`" is acceptable only if the contrast is mentioned.

## What to say in the feedback

One sentence on the mechanism that failed, one on the lab that practices it, one on what to do this week. Do not list every lost mark; the section profile is the useful signal. A learner at 70–79 who lost nearly all of C should redo labs 6 and 7 before the next course, because those labs are the same reasoning with a compiler.
