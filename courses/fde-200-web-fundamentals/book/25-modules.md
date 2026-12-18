# Modules, and why the browser needs a build

> Before modules, every script shared one global scope. ES modules gave each file its own scope and an explicit dependency graph — and that graph is what a bundler walks.

## A module is a file with a scope

```js
// math.js
export const add = (a, b) => a + b;
export default function multiply(a, b) { return a * b; }

// app.js
import multiply, { add } from "./math.js";
```

- **Each module has its own top-level scope.** No accidental globals.
- **`import` is hoisted** and evaluated before the module body.
- **Modules are strict mode** by default, with no way to opt out.
- **`this` is `undefined`** at the top level.
- **Loaded once**, no matter how many importers.

In the browser, modules are deferred and CORS-restricted:

```html
<script type="module" src="/app.js"></script>
```

The `type="module"` attribute means: fetch with CORS, execute after parsing, and respect the `import` graph. That CORS requirement is why a module loaded from `file://` fails.

## The dependency graph

Modules import modules, forming a graph. The browser fetches in parallel and executes in dependency order.

Two consequences:

**Cycles are legal but dangerous.** If `a.js` imports `b.js` and `b.js` imports `a.js`, one of them sees a partially initialised module. The fix is to extract the shared piece into a third module, or to use a function that is called after both are loaded.

**Deep graphs are slow without a bundler**: a large app can be hundreds of requests. HTTP/2 multiplexing helps, but the round trips for a 500-file graph still cost on a mobile connection.

## Bare specifiers and import maps

```js
import { format } from "date-fns";   // "bare": no ./ or ../
```

The browser cannot resolve a bare specifier without help — historically a bundler's job. Import maps are the platform's answer:

```html
<script type="importmap">
{ "imports": { "date-fns": "/vendor/date-fns/index.js" } }
</script>
```

Now native ESM can use the same specifiers as your source. Support is good in current browsers, but a bundler is still the practical choice for production.

## When you need a bundle

- **Many modules** and a slow connection: fewer requests, one parse.
- **TypeScript or JSX**: needs transformation.
- **npm packages** with Node-specific assumptions.
- **Minification and tree shaking**: unused exports removed.
- **Hashed filenames** for long-term caching.

When you do not: a small site with ten modules and no dependencies can ship native ESM and skip the toolchain entirely. That is a legitimate choice and increasingly common.

## Tree shaking

Bundlers remove exports that are never imported — but only when the code is statically analysable.

```js
// shakes: named import from a static module
import { debounce } from "lodash-es";

// does not shake: whole module, dynamic access
import _ from "lodash";
const fn = _[name];

// does not shake: side effect at import time
import "./register-all-components";
```

`sideEffects: false` in a package's `package.json` tells the bundler it may drop unused modules. That flag is why some libraries shrink dramatically and others do not.

## Dynamic import

```js
const { Chart } = await import("./chart.js");
```

Creates a separate chunk, loaded on demand. Use it for heavy widgets, routes that are not the first screen, and features behind a flag.

It also gives a genuine code boundary: the module is not evaluated until called, so its top-level side effects do not run at startup.

## Module scope and shared state

A module is a singleton: state at the top level is shared by every importer for the life of the page.

```js
// store.js
let listeners = [];
export const subscribe = (fn) => listeners.push(fn);
```

That is useful (a store, a cache) and hazardous (state that should be per component, or per request on a server). On the server, a module-level cache is shared between requests, which is a classic source of cross-user data leaks in SSR.

## Circular imports in practice

The symptom is `undefined is not a function` at import time, or a class extending `undefined`. Diagnose with a dependency graph tool, then break the cycle by moving the shared code down.

```bash
npx madge --circular src/
```

A cycle is not always a bug, but it is always a design smell worth a look.

## Modules and the older world

Before modules, the patterns were:

- **IIFE** for scope: `(function(){ ... })();`
- **Global namespace objects**: `window.App = {}`.
- **Script order** in HTML as the dependency declaration.

You will meet all three in older code. The migration path is to wrap the file as a module, export what was attached to the global, and fix the importers — one file at a time, with the page working after each.

## A checklist

- Files use `export`/`import`, and nothing leaks to `window` on purpose.
- No module has top-level side effects except the entry point.
- Heavy widgets use dynamic `import()`.
- No circular imports, or they are understood and documented.
- Package imports that should tree-shake use named exports from an ESM build.

:::practice "See the graph"
1. Convert a script that attaches to `window` into a module.
2. Draw the import graph for five files.
3. Add a circular import deliberately, observe the failure, then break the cycle.
4. Move a heavy widget behind `import()` and confirm it is a separate request.
5. Compare a bundle with named imports against a whole-module import.
6. Run a circular dependency check on a real project.
:::

:::resources
WATCH | Modules, and why the browser needs a build — lecture (search: web fundamentals http) | https://www.youtube.com/results?search_query=web+fundamentals+http+modules+browser+needs+build | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Every file's dependencies are explicit imports, with no shared globals.
- Top-level side effects exist only at the entry point.
- Heavy code is dynamically imported, and cycles are eliminated or documented.
:::
