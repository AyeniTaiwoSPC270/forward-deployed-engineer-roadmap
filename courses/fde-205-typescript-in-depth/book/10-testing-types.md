# Testing types, and the type-check in CI

> A type is a claim that a program compiles. Claims can be wrong, and the only way to know is to try to break them — in a test that runs on every commit and fails when someone "fixes" the types by widening them.

## Runtime tests cannot see types

```ts
function parseId(raw: string): OrderId {
  if (!/^o-[0-9a-f]{8}$/.test(raw)) throw new Error("bad id");
  return raw as OrderId;
}
```

A runtime test can prove `parseId("o-12345678")` works and `parseId("x")` throws. It cannot prove that `parseId` returns `OrderId` rather than `string` — that claim exists only at compile time. Type tests close that gap.

## `expect-type`

```ts
import { expectTypeOf } from "expect-type";

expectTypeOf(parseId).returns.toEqualTypeOf<OrderId>();
expectTypeOf(first([1, 2])).toEqualTypeOf<number | undefined>();
// @ts-expect-error — an OrderId is not a string
const bad: string = parseId("o-12345678");
```

`toMatchTypeOf` checks assignability; `toEqualTypeOf` checks exact equality (and catches widening, which `toMatchTypeOf` would allow). Use `toEqualTypeOf` when the exact type matters, `toMatchTypeOf` when "at least this" is the contract.

`tsd` is the older tool with the same idea: `expectType<T>(value)` and `expectError(...)`, run as a separate command. Pick one; both work with `vitest` or as a standalone `tsc` pass.

## `@ts-expect-error` is a test

```ts
// @ts-expect-error — total must be a Cents, not a number
invoice.add(100);
```

The directive fails the build if the line **stops** erroring. That is precisely the property a type test needs: if someone widens `add` to accept `number`, the test fails. Use it instead of `@ts-ignore` everywhere, and never leave a bare `@ts-expect-error` without a reason comment — otherwise a future reader cannot tell whether the error is the one you expected.

The same trick tests that a public API rejects bad input:

```ts
// @ts-expect-error — missing required `email`
createUser({ id: "u1" });
```

## What to type-test

Not everything. The cases where a test earns its cost:

1. **Public generic functions.** `groupBy`, `pick`, `Result` helpers — the relationship between input and output is the product.
2. **Schema/parser output.** `parseUser` must return exactly `User`, not `User & Record<string, unknown>`.
3. **Discriminated unions used as APIs.** Adding a member should break the function; test the function's exhaustiveness by asserting it accepts the union.
4. **Branded constructors.** `parseOrderId` must return `OrderId` so it can be passed where required, and a raw string must not be.
5. **Declaration files.** A `.d.ts` you wrote is a claim; one type test per export proves the shape.

Not worth it: internal helpers whose types are obvious, React component prop types (the compiler checks them at use sites in the app), anything where a runtime test already fails loudly.

## The type-check as a CI gate

```json
{
  "scripts": {
    "typecheck": "tsc --noEmit",
    "test": "vitest run",
    "test:types": "vitest run --typecheck"
  }
}
```

Three rules make this trustworthy:

- **`--noEmit` in CI**, so the check is the same one your editor runs. Emitting in CI hides errors behind a successful build.
- **`skipLibCheck: false` occasionally**, to catch broken dependency declarations; leave it `true` day to day for speed.
- **Fail on `any` growth.** A lint rule (`@typescript-eslint/no-explicit-any`) with a baseline count, or a ratchet on `tsc` errors per directory (chapter 11), stops the slow drift back to untyped.

`vitest --typecheck` runs `*.test-d.ts` files through the same runner, so a type regression fails the same pipeline as a unit test. That is the point: types are part of the test suite, not a separate ceremony.

## Mutation testing for types

A cheap, high-value habit: after a type test passes, **break the type** and confirm the test fails.

- Widen `Cents` to `number`: does `expectTypeOf` fail?
- Remove `readonly` from a field: does any test notice?
- Add a union member: does the `never` check fail?

If the answer is no, the test was asserting something weaker than you thought — usually assignability where you wanted equality.

## Performance

`tsc` on a large project is slow because it checks every file. Keep it usable:

- `incremental: true` with `tsBuildInfoFile`, and project references for packages;
- `skipLibCheck: true`;
- avoid type-level recursion in hot paths (chapter 7's depth limit is a performance limit too);
- measure with `tsc --extendedDiagnostics`; "check time" is the number to reduce.

A type-check that takes four minutes gets skipped. Under a minute, it stays in the loop.

## The boundary between tests and types

| Question | Tool |
|---|---|
| Does this parse produce the right value? | runtime test |
| Does this function return `OrderId`? | type test |
| Does this predicate narrow correctly? | type test + one runtime test |
| Does this switch handle every member? | `never` check (compile) |
| Does this validation reject bad input? | runtime test with table cases |
| Does this API reject bad calls? | `@ts-expect-error` |
| Is the app's state machine reachable in a bad state? | runtime test, or make it unrepresentable |

:::practice "Break your own types"
1. Add `expect-type` and write three assertions for `pick`, `groupBy` and `parseUser`.
2. Write a `@ts-expect-error` test for a function that must reject a wrong brand. Then widen the parameter and watch the test fail.
3. Add `tsc --noEmit` to a CI workflow (or a `pre-commit` hook) and make it required.
4. Run `tsc --extendedDiagnostics` and record check time. Remove one expensive mapped type and measure again.
:::

Types that are never tested are documentation with a build step. Types with tests are a contract: they fail when someone changes the promise, and they fail at the cheapest possible moment.

:::resources
WATCH | Testing types, and the type-check in CI — lecture (search: typescript) | https://www.youtube.com/results?search_query=typescript+testing+types+type+check+ci | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
