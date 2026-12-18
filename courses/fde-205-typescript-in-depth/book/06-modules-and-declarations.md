# Modules, declaration files, and the edges

> Most TypeScript problems in a real project happen at the border: a package with no types, a global from a `<script>` tag, a JSON import, a path alias the compiler cannot resolve. The type system is only as strong as its weakest import.

## Modules are the unit of checking

A file with an `import` or `export` is a module; its top-level names are private unless exported. A file without either is a **script**, and its declarations are global — which is why an old helper file can silently collide with another one.

```ts
export type Order = { id: string; total: Cents };
export function totalOf(orders: Order[]): Cents { /* ... */ }
```

`import type { Order } from "./orders"` imports only the type and is erased; use it for anything used only in annotations, so the bundler cannot create a runtime cycle.

`verbatimModuleSyntax` enforces this: type-only imports must say `type`, value imports stay values. It removes a whole class of "worked in the test, failed in the bundle" bugs caused by import elision.

## `tsconfig`, the flags that matter

A strict configuration is short:

```json
{
  "compilerOptions": {
    "target": "ES2022",
    "module": "ESNext",
    "moduleResolution": "Bundler",
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "noImplicitOverride": true,
    "exactOptionalPropertyTypes": true,
    "verbatimModuleSyntax": true,
    "isolatedModules": true,
    "skipLibCheck": true,
    "noEmit": true
  },
  "include": ["src"]
}
```

`strict` is a bundle: `noImplicitAny`, `strictNullChecks`, `strictFunctionTypes`, `strictPropertyInitialization`, `useUnknownInCatchVariables` and others. Two flags outside the bundle are worth adding deliberately:

- `noUncheckedIndexedAccess` makes `arr[i]` and `record[key]` include `undefined`, which is true and forces handling. It is noisy in code that indexes in loops; the noise is real bugs.
- `exactOptionalPropertyTypes` distinguishes "absent" from "present with `undefined`", which matters for serialisation and for `Object.keys` logic.

`skipLibCheck` skips checking `.d.ts` files from dependencies. It is standard practice; it does not weaken your own code.

`isolatedModules` requires that every file can be compiled alone (no `const enum` tricks, no re-export of types without `type`). Bundlers compile per file, so this catches mismatches early.

## Resolution: where `import "x"` points

`moduleResolution` decides how a bare specifier becomes a file. For a bundler (Vite, esbuild, webpack), `"Bundler"` matches bundler behaviour: `exports` in `package.json`, extensionless imports, `index` files. For Node ESM output, `"NodeNext"` requires explicit `.js` extensions in relative imports even when the source is `.ts` — the emitted file is what runs, and Node will not guess.

Path aliases (`"@/*": ["./src/*"]`) must be declared in `tsconfig` **and** in the bundler or the test runner. A mismatch produces "cannot find module" in one tool and not the other; the fix is one source of truth, usually `tsconfig` plus a `vite-tsconfig-paths` plugin.

## Declaration files

A `.d.ts` describes JavaScript that exists elsewhere. Three cases:

**1. A package ships its own types** (`"types": "./dist/index.d.ts"`). Nothing to do; read them when a signature confuses you.

**2. A package has no types.** Install `@types/foo` if DefinitelyTyped has it, or write a local declaration:

```ts
// src/types/legacy-widget.d.ts
declare module "legacy-widget" {
  export interface WidgetOptions { el: HTMLElement; theme?: "light" | "dark" }
  export function mount(opts: WidgetOptions): { destroy(): void };
}
```

This is a claim about a library you have not read. Keep it in one file, make it as narrow as the code uses, and add a runtime test that proves at least one call works.

**3. A global from a script tag.**

```ts
// src/types/globals.d.ts
declare const __BUILD_SHA__: string;
interface Window { dataLayer?: unknown[] }
```

Prefer passing values through modules over globals; declare only what you cannot import.

A useful pattern for "this module exists but the package has no types at all":

```ts
declare module "untyped-lib" {
  const lib: unknown;
  export default lib;
}
```

`unknown` forces a parse at the boundary (chapter 5) instead of pretending the library's shapes are trustworthy.

## Augmentation, and its danger

```ts
// src/types/express.d.ts
declare global {
  namespace Express { interface Request { userId?: string } }
}
export {};
```

Declaration merging adds to an existing type. It is how middleware attaches `req.user`. It is also global, invisible at the use site, and impossible to remove. Rules: augment in one file, name the source in a comment, and never augment a third-party type to fix a local inconvenience.

## JSON and `resolveJsonModule`

```ts
import config from "./config.json" with { type: "json" };
```

With `resolveJsonModule`, the compiler infers the literal shape of the file at build time. That is convenient for static config and dangerous for data that changes at runtime: the import is a **value**, not a schema. Parse externally-sourced JSON with a parser; import only files you control.

## Package boundaries you own

For a monorepo, the strongest pattern is **project references**: each package has its own `tsconfig` and its own `outDir`, and the app depends on the built declarations. This makes the boundary real — a package cannot reach into another's `src` — and makes incremental builds correct.

At minimum, in a single package, keep an `src/index.ts` that re-exports the public surface, and import from the package root elsewhere. Deep imports (`src/internal/thing`) make refactoring expensive.

## The border checklist

Before adding a dependency:

1. Does it ship types? (`types`/`exports` in `package.json`)
2. If not, is there a `@types` package? Check the version matches.
3. If neither, is the API area small enough to declare locally?
4. Does it compile under `strict` without `skipLibCheck` off? (Turn it on temporarily to see.)
5. What is the runtime behaviour if the declared type is wrong? Add a test at the boundary.

:::practice "Break the border on purpose"
1. Write a `.d.ts` for an untyped module you use, then call it wrongly and fix the declaration so the compiler catches the mistake.
2. Turn on `noUncheckedIndexedAccess` in a small project and count the errors. Classify each as a real bug or noise.
3. Add a path alias to `tsconfig` only, run the tests, and read the failure. Fix it in the runner.
4. Import a type without `type` and set `verbatimModuleSyntax`; observe the error and the fix.
:::

Erasure means the types are only as good as the declarations they rest on. A single `declare module "x"` with `any` inside silently weakens everything downstream, so the border deserves the same care as the code behind it.

:::resources
WATCH | Modules, declaration files, and the edges — lecture (search: typescript) | https://www.youtube.com/results?search_query=typescript+modules+declaration+files+edges | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
