# Flags, utility types, and the checklist

> The pages you will come back to: the flags that change how the checker behaves, the utility types worth knowing by name, the guard table, and the error-message decoder.

## Compiler flags that change behaviour

| Flag | Effect | When to turn on |
|---|---|---|
| `strict` | enables the bundle below | new projects, immediately |
| `noImplicitAny` | errors on inferred `any` | first step of a migration |
| `strictNullChecks` | `null`/`undefined` leave every type | the big one; budget time |
| `strictFunctionTypes` | contravariant parameters for function types | with `strict` |
| `strictPropertyInitialization` | class fields must be assigned | with `strict` |
| `strictBindCallApply` | types `bind`/`call`/`apply` | with `strict` |
| `noImplicitThis` | errors on untyped `this` | with `strict` |
| `useUnknownInCatchVariables` | `catch (e)` is `unknown` | with `strict` |
| `noUncheckedIndexedAccess` | `arr[i]` includes `undefined` | after null checks |
| `exactOptionalPropertyTypes` | absent ≠ `undefined` | when serialising matters |
| `noImplicitOverride` | `override` required | any class hierarchy |
| `noFallthroughCasesInSwitch` | errors on fallthrough | always |
| `noPropertyAccessFromIndexSignature` | `obj.key` disallowed on index signatures | stricter codebases |
| `verbatimModuleSyntax` | type imports must say `type` | bundler projects |
| `isolatedModules` | each file must compile alone | bundler projects |
| `erasableSyntaxOnly` | no `enum`/`namespace`/parameter properties | Node type-stripping |
| `resolveJsonModule` | import `.json` with inferred type | static config only |
| `skipLibCheck` | skip dependency `.d.ts` checking | day to day (on) |
| `incremental` | cache the check | anything over 500 files |

## The utility types

| Type | Meaning |
|---|---|
| `Partial<T>` | every property optional |
| `Required<T>` | every property required |
| `Readonly<T>` | every property readonly (shallow) |
| `Pick<T, K>` | only the keys `K` |
| `Omit<T, K>` | every key except `K` (not exact on unions) |
| `Record<K, V>` | object with keys `K` and values `V` |
| `Exclude<T, U>` | union members of `T` not in `U` |
| `Extract<T, U>` | union members of `T` assignable to `U` |
| `NonNullable<T>` | `T` without `null` and `undefined` |
| `ReturnType<F>` | return type of a function type |
| `Parameters<F>` | parameter tuple of a function type |
| `Awaited<T>` | unwrap nested promises |
| `InstanceType<C>` | instance type of a constructor type |
| `ConstructorParameters<C>` | constructor parameter tuple |
| `ThisParameterType<F>` | the `this` parameter |
| `OmitThisParameter<F>` | function type without `this` |

## Guards and what they narrow

| Guard | Narrows to |
|---|---|
| `typeof x === "string"` | `string` |
| `typeof x === "function"` | callable |
| `x === null` / `x !== undefined` | removes that member |
| `x == null` | removes both `null` and `undefined` |
| `x === "literal"` | that literal |
| `"key" in x` | members with `key` |
| `Array.isArray(x)` | `unknown[]` (or the array type) |
| `x instanceof C` | `C` |
| `if (x)` | removes falsy — careful with `0` and `""` |
| `fn` returning `x is T` | `T` inside the branch |
| `asserts x is T` | `T` after the call |
| `switch (x.kind)` | one member per case |

## Reading an error message

| Message | Usual cause | Usual fix |
|---|---|---|
| `Type 'X' is not assignable to type 'Y'` | structural mismatch | read the property that differs, not the whole type |
| `Property 'p' does not exist on type 'T'` | union without narrowing, or wrong `T` | narrow, or widen the interface |
| `Object is possibly 'undefined'` | index access or optional property | guard, default, or early return |
| `Argument of type 'X' is not assignable to parameter of type 'Y'` | call site | check the parameter, not the argument |
| `Type instantiation is excessively deep` | type-level recursion | simplify the type; do not raise limits |
| `Expression of type 'X' can't be used to index type 'Y'` | `K` not constrained to `keyof` | add the constraint |
| `This expression is not callable` | union of functions, or narrowed away | narrow, or intersect signatures |
| `Conversion of type 'X' to type 'Y' may be a mistake` | `as` between unrelated types | `as unknown as` is a smell; parse instead |
| `Property 'p' is missing ... but required in type` | object literal incomplete | add it, or make it optional deliberately |
| `Cannot find module 'x'` | resolution, not types | fix `moduleResolution`, paths, or install `@types` |
| `Type 'X' is not assignable to type 'never'` | non-exhaustive switch | add the missing case |

## The checklist

**Types**

- [ ] `strict` on; `noUncheckedIndexedAccess` where affordable.
- [ ] No `any` outside a declared boundary, each with a comment.
- [ ] No `as` without a documented reason; `unknown` at every external input.
- [ ] Unions for states; `never` default in every switch over a union.
- [ ] Brands for ids and money where two values could be swapped.
- [ ] Parsers, not validators, at every boundary.

**Code**

- [ ] Public functions annotate parameters and return types.
- [ ] `import type` for type-only imports.
- [ ] `readonly` on data that is not mutated; `as const` for literal tables.
- [ ] Classes: `#` for runtime privacy, `override` on overrides.
- [ ] Promises awaited or explicitly `void`ed with a catch.

**Process**

- [ ] `tsc --noEmit` required in CI.
- [ ] Type tests for public generics and parsers.
- [ ] `@ts-expect-error` with a reason, never `@ts-ignore`.
- [ ] Migration ratchet: an error baseline that only goes down.
- [ ] New files are `.ts`; a new `.js` file needs a reason.

:::resources
WATCH | TypeScript: the whole course, Matt Pocock (YouTube) | https://www.youtube.com/results?search_query=matt+pocock+typescript+course | the best-paced modern coverage; watch the generics and narrowing sections twice
WATCH | TypeScript's type system, explained from scratch | https://www.youtube.com/results?search_query=typescript+type+system+explained+from+scratch | 1 h; good for the assignability model in chapters 2–3
WATCH | "Type-level TypeScript" talks by Gabriel Vergnaud | https://www.youtube.com/results?search_query=type-level+typescript+gabriel+vergnaud | only after chapter 7; it will make sense then
READ | TypeScript Handbook, "Everyday Types" and "Narrowing" | https://www.typescriptlang.org/docs/handbook/2/narrowing.html | the two chapters worth reading end to end
READ | TypeScript Handbook, "Type Manipulation" | https://www.typescriptlang.org/docs/handbook/2/types-from-types.html | the reference for chapter 7
READ | Total TypeScript, free tutorials on generics and `satisfies` | https://www.totaltypescript.com/tutorials | short, example-first, no fluff
READ | `tsconfig` reference | https://www.typescriptlang.org/tsconfig | bookmark it; the flag tables here are the summary
PRACTICE | Type Challenges (easy and medium only) | https://github.com/type-challenges/type-challenges | do 15 easy ones after chapter 7, then stop
:::

## Glossary

**Assignability** — the relation "every value of `S` is a value of `T`". The subject of nearly every error.

**Brand** — an intersection with a phantom property that makes two structurally identical types incompatible.

**Discriminant** — a literal-typed property used to distinguish union members.

**Erasure** — the compiler removes all type syntax; nothing is checked at runtime.

**Homomorphic mapped type** — a `[K in keyof T]` mapping, which preserves modifiers and optionality.

**Narrowing** — control-flow-driven reduction of a value's type.

**Nominal typing** — compatibility by name/identity, not shape. TypeScript is structural except for `private`/`#` members and brands.

**Soundness** — the guarantee that a well-typed program cannot go wrong at runtime. TypeScript is deliberately unsound (`any`, `as`, index signatures, method bivariance).

**Type predicate** — a return type `x is T` that narrows the argument.

**Widening** — inference turning a literal into its base type (`"a"` → `string`).

**`unknown`** — the top type: accepts everything, permits nothing without a check.

**`never`** — the bottom type: no values; used for exhaustiveness and impossible branches.

## Where this goes next

FDE-210 (React) uses these types for component props, hooks and context. FDE-215 (Node and APIs) uses the boundary discipline at the server. FDE-300 (product engineering) is where the modelling pays off: a typed domain, parsed at the edges, is what makes a fast-changing product safe to change.
