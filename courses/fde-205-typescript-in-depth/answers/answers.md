# FDE-205 Examination — model answers

**Marker's copy. 100 marks. Pass 70.**

> A type must be exact and valid. A reason must name the rule: "not assignable" earns nothing, "optional in the target but required in the source" earns the mark. Values and reasoning are marked separately.

## Section A — Short answers (20 marks, 2 each)

**A1 (2).** `any` switches the checker off for that value: every operation is allowed and the result is `any`, so errors travel silently. `unknown` accepts any value but allows no operation until it is narrowed, so the checker stays in charge. A trust boundary should accept `unknown` and narrow. One mark each; saying "any is bad" without the propagation of unsafety earns 0 for the first.

**A2 (2).** The assertion tells the compiler to treat the expression as `number`; it performs no conversion, so the value at runtime is still the string `"1"`. The annotation in A2's first line declares a type and the initialiser is checked against it. One mark for "no runtime conversion", one for "checker is told, not convinced". A claim that `as` converts earns 0.

**A3 (2).** `B → A`: yes — `B` has every property `A` requires, and extra properties do not affect assignability of values. `A → B`: yes — `b` is optional in the target, so a value without it satisfies the target. (If `b` were required, the answer would be no.) Full marks need both directions with the optionality rule; two bare "yes" answers earn 1.

**A4 (2).** `readonly` prevents assignment through that reference after initialisation, in the type system only. At runtime the modifier is erased: `Object.assign`, a cast, or plain JavaScript mutates the object freely. One mark each.

**A5 (2).** An `interface` can be reopened and merged by a later declaration (module augmentation), and can extend multiple interfaces with `extends`. A `type` can be a union, an intersection, a conditional or a mapped type, and can alias a tuple with labels. One mark each, one example per direction.

**A6 (2).** Without the flag, `note?: string` is read as `string | undefined`, and `{ note: undefined }` is assignable. With the flag, the property is either absent or a `string`: explicitly assigning `undefined` is an error, while reading a missing property still yields `string | undefined`. One mark for the write side, one for the read side; missing the read side caps at 1.

**A7 (2).** It tells you a union member is not handled: `x` did not narrow to `never`, so `assertNever` cannot accept it. In practice, a new variant was added to the union and the switch was not updated. One mark for "not exhaustive", one for "a member is unhandled / the union grew".

**A8 (2).** Object types are open: a value of type `Order` may carry properties the type does not list (it can come from JavaScript, a spread, or a wider type), so `Object.keys` cannot promise that every returned key is a declared one. Returning `(keyof Order)[]` would be unsound and would let `order[key]` produce a lie. One mark for openness, one for unsoundness. "Because TypeScript is conservative" alone earns 0.

**A9 (2).** `R<string | number>` is `"s" | "n"`: a naked type parameter in the `extends` position distributes over the union, and each member is tested separately. `R<[string | number]>` is `"n"`: the argument is a tuple, not a union, and `[string | number]` is not assignable to `string`. One mark each.

**A10 (2).** The annotation rejects excess properties at the point of assignment and widens the value to `Config`, so `x` loses literal information (for example a literal `mode: "fast"` becomes `string`). `satisfies` checks the value against `Config` and keeps the inferred type, so literal keys and values survive while still being verified. One mark each.

## Section B — Read the code (30 marks)

**B1 (8 marks, 2 each).**

1. `T2 → T1`: **yes**. The target requires `a`; the source has it. Extra properties (`b`) are irrelevant to assignability.
2. `T1 → T2`: **yes**. `b` is optional in the target, so its absence is fine. If the question had made `b` required, this would be no — and the reason, not the answer, is what is being tested.
3. `T3 → { a: string }`: **yes**; `{ a: string } → T3`: **yes**. `readonly` is not part of assignability: it is checked only when a write happens through the reference.
4. `T4 → T5`: **no**. A union is assignable only if every member is; `number` is not assignable to `string`.

Award 1 mark for the verdict and 1 for the rule in each pair. Pair 3 needs both directions to earn its verdict marks; the rule mark is for "readonly is not checked in assignability".

**B2 (8 marks).**

*Defect 1 (4).* `typeof e === "object"` is true for `null`, so inside the branch `e` is still `Event | null` and `e.kind` is an error: "Object is possibly 'null'". The guard must exclude null explicitly: `if (e !== null && typeof e === "object")`, or `if (e && typeof e === "object")`. 2 marks for the diagnosis naming `typeof null`, 2 for a fix that actually narrows.

*Defect 2 (4).* There is no exhaustiveness check: if `"refunded"` is added to `Event`, the function compiles and reports it as `created ${e.id}`, a silent lie. The fix is a `switch (e.kind)` with all three cases and `default: return assertNever(e)`. 2 marks for "no exhaustiveness / new variants pass silently", 2 for the `assertNever` default.

A student who replaces the `typeof` guard with `if (e)` and stops there earns 4 of 8: the null crash is fixed, the unsound default remains.

**B3 (7 marks).**

1. (3) `T` is `{ id: string; total: number }`, `K` is the literal `"total"`, and the return type is `number[]`. One mark per item; `K` as `string` earns 0.
2. (2) `item[key]` needs `K` to be a key of `T`. Without the constraint the call itself is allowed but the body fails with TS2536, "Type 'K' cannot be used to index type 'T'": `K` could be `"anything"`, so the property is not known to exist. One mark for the error, one for why it is a real unsoundness rather than a compiler limitation.
3. (2) `T[K][]` keeps the correlation between the key asked for and the element type returned: `"total"` gives `number[]`, `"id"` gives `string[]`. `(T[keyof T])[]` widens to `(string | number)[]` and the caller loses the information the generic was for.

**B4 (7 marks).**

```ts
type DeepReadonly<T> =
  T extends (...args: never[]) => unknown ? T
  : T extends readonly (infer U)[] ? ReadonlyArray<DeepReadonly<U>>
  : T extends object ? { readonly [K in keyof T]: DeepReadonly<T[K]> }
  : T;
```

Marks: function branch 1, array/tuple branch 2, object branch 2, primitive fallthrough 1, correct decoded type 1. The decoded type is

```ts
{ readonly id: string; readonly lines: readonly { readonly sku: string }[] }
```

A solution that only maps objects (`{ readonly [K in keyof T]: T[K] }`) earns 2 of 7: it is shallow, leaves the array mutable, and does not handle the conditional at all. A solution using `-readonly` or `any[]` loses the function/array marks.

## Section C — Diagnose (25 marks)

**C1 (9 marks, 3 each).**

1. `status: "pending"` — the literal is not a member of `Status`; the declared type of the property is the union and the initialiser is checked against it. Fix: use `"open"` (or widen `Status`, which is a product decision, not a fix).
2. `const noteLength: number = order.note?.length` — `order.note` is `string | undefined`, so `?.length` is `number | undefined`, which is not assignable to `number`. Fix: `order.note?.length ?? 0`, or type the variable `number | undefined` and handle it at use.
3. `Object.keys(order)` is `string[]`; `string` is not assignable to `"id" | "total"`. Fix: do not annotate; derive with a helper that returns `(keyof Order)[]` after an explicit check, or iterate a literal list of keys.

Each: 1 for the line and the error, 1 for the rule, 1 for a fix that compiles without a cast. A fix using `as` earns the line mark only.

**C2 (8 marks).**

1. (2) `JSON.parse` returns `any`, so the assertion is not checked at all: `any` is assignable to `Order` and also to anything else. An assertion narrows the compiler's belief without adding a runtime check.
2. (2) Any payload without a numeric `total` — `{}`, `{"total": null}`, `{"total": "12"}` — reaches `order.total.toFixed` and throws. A correct answer names one concrete body; "malformed JSON" earns 0 because `JSON.parse` would throw first, which is a different failure.
3. (4) A boundary function:

```ts
function parseOrder(value: unknown): Order | null {
  if (typeof value !== "object" || value === null) return null;
  const o = value as Record<string, unknown>;
  if (typeof o.id !== "string") return null;
  if (typeof o.total !== "number" || !Number.isFinite(o.total)) return null;
  return { id: o.id, total: o.total };
}
```

and the handler returns `400` with a field error when it yields `null`. 2 marks for the signature taking `unknown` and returning a checked result, 2 for the checks plus the handler refusing bad input. Returning `Order` and throwing inside the boundary is acceptable if the handler catches; returning `Order` after `as` is not.

**C3 (8 marks).**

*Bug 1 (4).* `name.trim()` on an optional parameter: `name` may be `undefined`, so this throws `TypeError` at runtime. The flag is `strictNullChecks` (part of `strict`). Fix: `return name?.trim() ?? "";` — 1 mark for the flag, 1 for the crash, 1 for the fix, 1 for naming `strictNullChecks` rather than only "strict".

*Bug 2 (4).* `items` is declared but never initialised; `new Cart().add("x")` throws on `undefined.push`. The flag is `strictPropertyInitialization` (requires `strictNullChecks`). Fix: initialise at the declaration — `items: string[] = [];` — or in the constructor. Same 2 + 1 + 1 split.

Note that `"strict": false` also permits implicit `any` in parameters and `this`; students who name that instead of either bug above may earn at most 2 of 4 for that bug, because neither snippet exhibits it.

## Section D — Write code (25 marks)

**D1 (10 marks).**

```ts
function groupBy<T, K extends PropertyKey>(
  items: T[],
  key: (item: T) => K,
): Record<K, T[]> {
  const out = {} as Record<K, T[]>;
  for (const item of items) {
    const k = key(item);
    (out[k] ??= []).push(item);
  }
  return out;
}
```

Marking: signature exactly as specified (2); one pass, no quadratic lookup (2); `??=` or an equivalent guard so an existing bucket is appended rather than replaced (2); no `any` and no mutation of `items` (2); correct stated result type `Record<Status, Order[]>` (2). Note the honest caveat: `Record<K, T[]>` promises every key, which is not true at runtime; `Partial<Record<K, T[]>>` is the accurate signature. A student who says so earns the last 2 marks even with `Record`, if the code is otherwise right.

**D2 (8 marks).**

```ts
function assertNever(x: never): never {
  throw new Error(`unhandled variant: ${JSON.stringify(x)}`);
}

function totalOf(order: Order): number {
  switch (order.status) {
    case "paid":
      return order.total;
    case "void":
      return 0;
    case "open":
      throw new Error("open order has no total yet");
    default:
      return assertNever(order.status);
  }
}
```

Marks: `assertNever` typed `never` in and out (2); every case handled (2); default calls `assertNever` rather than `return 0` (2); explanation (2): with all members handled, `order.status` narrows to `never` in the default, so the call typechecks today — and when a fourth status is added, the narrowed type is that status, the call fails, and the compiler names the missing case. Saying "the default is unreachable at runtime" without the future-variant point earns 1 of 2.

**D3 (7 marks).**

```ts
function isOrder(value: unknown): value is Order {
  if (typeof value !== "object" || value === null) return false;
  const o = value as Record<string, unknown>;
  const statusOk =
    o.status === "open" || o.status === "paid" || o.status === "void";
  return (
    typeof o.id === "string" &&
    statusOk &&
    typeof o.total === "number" &&
    Number.isFinite(o.total) &&
    (o.note === undefined || typeof o.note === "string")
  );
}
```

Marks: `unknown` in and a type predicate out (2); object and null guard (1); `id` checked as a string (1); `status` checked against all three literals (1); `total` checked as a finite number (1); `note` optional but a string when present (1). Deduct 2 for a body that asserts the result (`return value as Order` after a partial check), and 1 for using `any`. A single `Record<string, unknown>` view of the value is acceptable; the point of the question is that the *result* is proven, not asserted.

## Section E — Judgement (0 marks)

Look for: type the money path first (orders, totals, statuses) and leave the edges as `unknown`; refuse `any` and refuse a big-bang rewrite; add the boundary parsers before the types, because types without a validated boundary are decoration; and measure by whether a change to `Status` produces a compile error in every place that must handle it, plus how long the next FDE takes to ship a change. Five sentences, no marks, but this is the answer that gets the job.
