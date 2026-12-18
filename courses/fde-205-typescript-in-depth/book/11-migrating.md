# Migrating JavaScript to strict TypeScript

> Nobody gets to start greenfield. The real skill is taking a JavaScript codebase with a deadline and making it stricter every week without stopping the team — and without a six-month branch that merges into a rewrite.

## The arithmetic of a big-bang migration

A 150,000-line JavaScript application, converted in one branch, produces thousands of errors under `strict`. Each is either a real bug or a missing annotation, and telling them apart requires understanding code nobody has read in years. The branch lives for months, conflicts grow, and the team learns that TypeScript is the thing that stopped the roadmap.

The alternative is a **ratchet**: every week the error count goes down, the build is green the whole time, and no feature work waits.

## Step 0: make it run

```bash
npm i -D typescript @types/node
npx tsc --init --allowJs --checkJs false --noEmit
```

```json
{
  "compilerOptions": {
    "target": "ES2022",
    "module": "ESNext",
    "moduleResolution": "Bundler",
    "allowJs": true,
    "checkJs": false,
    "strict": false,
    "noEmit": true,
    "skipLibCheck": true,
    "esModuleInterop": true,
    "forceConsistentCasingInFileNames": true
  },
  "include": ["src"]
}
```

At this point `tsc --noEmit` should pass. If it does not, the errors are configuration: module resolution, a global, a `.d.ts` you need. Fix those first. **A migration whose first step is a red build never gets a second step.**

Add `"typecheck": "tsc --noEmit"` to `package.json` and run it in CI now, so the baseline is enforced before any strictness arrives.

## Step 1: choose the boundary

Two viable orders:

- **Leaves first**: pure utility modules with few imports. They are small, easy to type, and become typed foundations for the rest.
- **Edges first**: API clients, parsers, and domain models. They carry the highest bug density, and typing them gives every caller better inference immediately.

Most teams do both: edges first for value, leaves for momentum.

Do not start with a dependency-heavy UI directory: React and third-party generics produce errors that look like type-system failures to someone still learning.

## Step 2: rename a file, then fix it

```bash
git mv src/lib/money.js src/lib/money.ts
npx tsc --noEmit
```

Under `strict: false`, most files compile immediately. Fix what remains with annotations at the boundary, not `any` inside:

```ts
export function formatCents(cents: number): string {
  return (cents / 100).toFixed(2);
}
```

The rule for the migration: **annotate parameters and return types; let locals be inferred.** Annotating everything produces noise; annotating nothing produces `any` chains.

If a file is too large to fix today, `// @ts-nocheck` at the top **plus an entry in a tracked list**. The list is the point: an untracked suppression is how migrations die.

## Step 3: turn on flags in order of value

`strict` is a bundle; enable its members individually, in this order:

| Order | Flag | Why here |
|---|---|---|
| 1 | `noImplicitAny` | Stops silent `any`; errors are local and fixable |
| 2 | `strictNullChecks` | Biggest bug catch, biggest diff; do it with time |
| 3 | `strictFunctionTypes` | Callback variance; few errors in practice |
| 4 | `strictPropertyInitialization` | Class fields; trivial once null checks are on |
| 5 | `noImplicitThis`, `alwaysStrict` | Nearly free |
| 6 | `useUnknownInCatchVariables` | Forces error narrowing in handlers |
| 7 | `noUncheckedIndexedAccess` | Noisy; do it last, directory by directory |
| 8 | `exactOptionalPropertyTypes` | Serialisation-sensitive; do it with a review |

`strictNullChecks` is the one that changes how the code is written. Budget real time for it, and expect the null checks to reveal genuine unhandled cases — that is the payoff, not the cost.

## Step 4: per-directory strictness

A single `tsconfig` cannot be half-strict, but a project can. Two patterns:

**Nested configs** (simplest):

```json
// src/domain/tsconfig.json
{
  "extends": "../../tsconfig.json",
  "compilerOptions": { "strict": true },
  "include": ["."]
}
```

**A strict config that lists migrated paths**:

```json
// tsconfig.strict.json
{
  "extends": "./tsconfig.json",
  "compilerOptions": { "strict": true, "noEmit": true },
  "include": ["src/domain/**/*", "src/lib/money.ts"]
}
```

CI runs both: the loose config over everything, the strict config over the migrated list. **Migrating a directory is adding it to that list** — one line in a diff, reviewable, reversible.

## Step 5: the ratchet, measured

A budget that fails the build when it grows:

```json
{
  "scripts": {
    "typecheck": "tsc --noEmit",
    "typecheck:count": "tsc --noEmit --pretty false | grep -c 'error TS' || true"
  }
}
```

Keep the number in a file (`typecheck-baseline.txt`) and fail if the count exceeds it. Lowering the baseline is a normal PR. This is the same ratchet used for lint warnings, and it works for the same reason: it makes improvement the default and regression visible.

Track three numbers weekly:

- total `tsc` errors (should fall);
- count of `any` and `as` (should fall in migrated areas);
- directories on the strict list (should rise).

## Step 6: common fixes, and their correct form

| Error | Bad fix | Better fix |
|---|---|---|
| `Object is possibly 'null'` | `!` | narrow with a guard; return early |
| `Property does not exist on type '{}'` | `as any` | type the parameter as the interface |
| `Object.keys` returns `string[]` | cast the result everywhere | one `keysOf<T>` helper (chapter 4) |
| `JSON.parse` returns `any` | `as User` | a `parseUser` function (chapter 5) |
| implicit `any` in a callback | annotate with `any` | let the contextual type flow, or type the array |
| `Event` has no `target.value` | `as any` | `e.currentTarget as HTMLInputElement`, once, at the handler |
| third-party module has no types | `declare module "x": any` | a narrow local `.d.ts` (chapter 6) |

The pattern: **one documented place per problem**, not a cast at every use.

## Step 7: keep it done

- `tsc --noEmit` required in CI (branch protection, not convention).
- New files are `.ts`; a new `.js` file needs a reason in review.
- The strict list only grows. Removing a path requires an explicit decision.
- `@ts-ignore` is banned by lint; `@ts-expect-error` with a comment is allowed.
- `any` is allowed at a declared boundary, with a comment naming the boundary — and a `// TODO(types):` that someone will see.

## The JSDoc alternative

If the team cannot switch file extensions (a build tool, a legacy loader), `checkJs: true` with JSDoc gives most of the checking:

```js
/**
 * @param {number} cents
 * @returns {string}
 */
export function formatCents(cents) { /* ... */ }
```

It is genuinely useful and genuinely worse: annotations live in comments, unions are verbose, and the types are not importable as cleanly. Use it when you must, and treat `.ts` as the destination.

## What good looks like at the end

A codebase where `strict` is on everywhere, `any` appears only at declared boundaries, every external payload is parsed, and the type-check runs in under a minute. The migration took months, and no week of it was blocked. That is the whole technique: **make the next step small, make the baseline enforced, and never let the build stay red.**

:::practice "Run a migration on 500 lines"
1. Take a small JavaScript project (yours, or 500 lines you write). Add `allowJs` and a green `tsc --noEmit`.
2. Convert three leaf modules to `.ts` with annotations only at the boundaries.
3. Turn on `noImplicitAny`, then `strictNullChecks`, and record the error counts after each.
4. Add a strict `tsconfig` covering the converted files and run both configs in one command.
:::

Migration is the job. New code is a small part of a real codebase; making old code checkable, one reviewable step at a time, is the skill this course is really teaching.

:::resources
WATCH | Migrating JavaScript to strict TypeScript — lecture (search: typescript) | https://www.youtube.com/results?search_query=typescript+migrating+javascript+strict+typescript | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
