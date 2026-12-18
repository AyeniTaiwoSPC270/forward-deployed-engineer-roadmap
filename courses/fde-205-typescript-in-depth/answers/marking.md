# How to mark FDE-205, and what the score tells you

**100 marks · pass 70 · exam 25% of the course mark**

> This paper marks mechanism, not vocabulary. A type must be exact TypeScript, a verdict must be right, and a reason must name the rule. A correct answer with "because TypeScript" earns half; a plausible story with a wrong verdict earns nothing.

## The bands

| Score | Band | What it means | What to do next |
|---|---|---|---|
| 90–100 | Distinction | Assignability, narrowing, inference and mapped types are all mechanical; the boundary in C2 is written without prompting | Move on; labs 4–5 and the capstone are the limit now |
| 80–89 | Strong pass | All sections solid; one slip on `readonly`, `satisfies`, or distribution over a union | Reread chapters 4, 8 and 11 |
| 70–79 | Pass | The rules are there but the corner cases are fuzzy: null in `typeof`, `Record<K, V>` promising every key, `K` inferred as `string` | Redo labs 1–3, then the book's self-check |
| 60–69 | Near miss | Can describe assignability but cannot decide it; writes `as` where a predicate is needed | Repeat chapters 3, 5 and 12 before reassessment |
| below 60 | Not yet | Recalling syntax without the model behind it | Full re-read of parts one and two, then labs 1 and 2 |

Reassessment is the same paper with different snippets. There is an oral defence in the course mark (15%) but not in this paper.

## Section rules

### Section A (20 marks, 2 each)

Each answer is an idea plus its consequence: 1 + 1. The discriminators are A1 (`unknown` must be narrowed), A8 (open object types make `Object.keys` unsound) and A9 (distribution only over a naked parameter).

- A2: "the assertion converts" earns 0. An assertion changes what the checker believes; it never changes the value.
- A3: two verdicts are both yes; a student who says `A → B` is no because `b` is missing has confused optional with required and loses both marks for the pair.
- A4: mention of runtime freezing earns 0 unless the answer also says the modifier is erased.
- A6: writing "it makes it required" earns 0; the flag is about `undefined` as an explicit value.
- A10: answers that say `satisfies` "does nothing at runtime" are true but do not answer the question.

### Section B (30 marks)

- **B1 (8).** 1 for each verdict, 1 for each rule. Do not award a rule mark for "not assignable because the types differ".
- **B2 (8).** Two defects, 4 each, split diagnosis/reason (2) and fix (2). A student who adds a fourth `if` for a new variant instead of `assertNever` earns 0 for the second defect: the point is that the *next* variant must fail to compile.
- **B3 (7).** `K` must be the literal `"total"`; `string` earns 0. In part 2, the expected error is TS2536; naming "K could be a key that does not exist" is worth the second mark even without the number.
- **B4 (7).** The function branch is the one most often missed. A shallow mapped type earns 2; a correct recursive object branch with no array handling earns 3; full marks require `ReadonlyArray<DeepReadonly<U>>` (or an equivalent readonly mapped tuple) and the correct decoded type.

### Section C (25 marks)

- **C1 (9).** 1 line + error, 1 rule, 1 fix. Fixes using `as` or `@ts-ignore` earn the line mark only, and `@ts-ignore` earns 0 overall for that item: it is the behaviour the course exists to remove.
- **C2 (8).** Part 2 must name a concrete body. `JSON.parse` throwing on malformed JSON is a different failure and earns 0. Part 3 must take `unknown`; a function typed `(body: string): Order` that asserts internally earns 1 of 4.
- **C3 (8).** 4 per bug: effect (1), flag (1), fix (1), precision about which flag (1). Naming only `"strict"` costs the precision mark; naming `noImplicitAny` for either snippet earns 0 for the flag, because neither snippet has an implicit-`any` parameter.

### Section D (25 marks)

- **D1 (10).** Signature 2, single pass 2, append-not-replace 2, no `any` and no input mutation 2, result type 2. A `reduce` with a cast on the accumulator is acceptable if the cast is confined and explained. `Partial<Record<K, T[]>>` noted as the honest type earns the final 2.
- **D2 (8).** `assertNever` 2, cases 2, default 2, explanation 2. The explanation must mention that a new variant makes `order.status` non-`never`, otherwise 1 of 2. A `default: return 0` earns 0 for the default and 0 for the explanation.
- **D3 (7).** One mark per check, 2 for the predicate signature. A body that ends in `return value as Order` after checking two fields loses 2: the function must prove the whole type.

### Section E (0 marks)

Not marked. If you are the interviewer, read it anyway; if you are the student, write it and keep it, because it is the answer to "tell me about a time you improved a codebase" in three years.

## What to do with the result

| Weakest section | Diagnosis | Prescription |
|---|---|---|
| A | Vocabulary without consequences | Chapters 1–3, then explain `unknown` and `as` aloud to someone |
| B | Cannot decide assignability by hand | Lab 1, then redo B1 with new pairs |
| C | Cannot read a compiler error | Chapters 5 and 12; reproduce each C error in a scratch file and read the full message |
| D | Writes `as` instead of narrowing | Labs 3 and 5; rewrite D3 without a single assertion |

A pass with 70–79 in section D is the common shape: the rules are known, the boundary is still asserted. That is exactly what the capstone will punish, so fix it now.
