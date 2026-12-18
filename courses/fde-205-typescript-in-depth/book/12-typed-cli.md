# A typed CLI, end to end

> Everything in this book converges on one artefact: a small tool with a typed boundary, parsed input, honest exit codes and a build you can publish. Build it once properly and the pattern repeats for every script in your career.

## The contract first

```
fde-audit <file.md>
fde-audit --format json <file.md>

exit 0  ok
exit 64 usage (bad arguments)
exit 65 input (file missing, unreadable, malformed)
```

The contract is the specification: the tool is testable because its behaviour is described without reference to its implementation. Write this block before the first line of code.

## `argv` is `string[]` and nothing more

```ts
type Options =
  | { kind: "help" }
  | { kind: "run"; file: string; format: "text" | "json" };

function parseArgs(argv: string[]): Options {
  let format: "text" | "json" = "text";
  const rest: string[] = [];
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === "--help" || a === "-h") return { kind: "help" };
    else if (a === "--format") {
      const v = argv[++i];
      if (v !== "text" && v !== "json") throw new UsageError("--format expects text|json");
      format = v;
    } else if (a.startsWith("-")) throw new UsageError(`unknown option: ${a}`);
    else rest.push(a);
  }
  if (rest.length !== 1) throw new UsageError("expected exactly one file");
  return { kind: "run", file: rest[0], format };
}
```

Three type-level points:

1. The result is a **union**, so `main` cannot read `file` without handling `help`. That is chapter 3 applied to argument parsing.
2. `argv[++i]` is `string | undefined` under `noUncheckedIndexedAccess`. Check it; do not `!` it.
3. `UsageError` is a class so `main` can map it to exit 64 without string matching.

A parser library (commander, yargs) is fine for a big CLI; hand-rolling for one flag keeps the dependency count at zero and the types exact.

## Reading input: `unknown`, then parse

```ts
async function readInput(path: string): Promise<string> {
  try {
    return await readFile(path, "utf8");
  } catch (err) {
    throw new InputError(`cannot read ${path}: ${messageOf(err)}`);
  }
}
```

Only two error kinds cross the boundary: usage and input. Everything else is a bug and should crash with a stack.

For structured input:

```ts
const raw: unknown = JSON.parse(text);       // may throw SyntaxError
const report = parseReport(raw);             // field-specific errors
```

`JSON.parse` returning `any` is the single most common hole in a typed Node script. Annotate it `unknown` immediately; the annotation is where the checking starts.

## `main` returns a number

```ts
async function main(argv: string[]): Promise<number> {
  let opts: Options;
  try {
    opts = parseArgs(argv);
  } catch (err) {
    if (err instanceof UsageError) {
      process.stderr.write(`${err.message}\n\n${USAGE}\n`);
      return 64;
    }
    throw err;
  }

  if (opts.kind === "help") {
    process.stdout.write(USAGE + "\n");
    return 0;
  }

  try {
    const text = await readInput(opts.file);
    const findings = audit(text);
    process.stdout.write(opts.format === "json" ? JSON.stringify(findings) + "\n" : renderText(findings));
    return 0;
  } catch (err) {
    if (err instanceof InputError) {
      process.stderr.write(`error: ${err.message}\n`);
      return 65;
    }
    throw err;
  }
}

main(process.argv.slice(2)).then(
  code => { process.exitCode = code; },
  err => { process.stderr.write(`fatal: ${messageOf(err)}\n`); process.exitCode = 70; },
);
```

`process.exitCode` instead of `process.exit()`: the latter can truncate buffered stdout on Windows and in pipes. Setting the code and letting Node exit naturally is the correct default.

`audit(text)` is pure: string in, findings out. That is what the tests call — no temp files, no process spawning, no spying on `console.log`.

## Type-stripping and the build

Node 22.6+ can run TypeScript directly by stripping types; Node 23.6+ does it by default for `.ts` files. It only works for **erasable** syntax — no `enum`, no `namespace` with values, no parameter properties, no `import =`. The compiler flag `erasableSyntaxOnly` enforces this, and it is worth turning on for any Node-targeted project:

```json
{ "compilerOptions": { "erasableSyntaxOnly": true } }
```

Two build shapes:

**Ship JavaScript** (maximally compatible):

```json
{
  "compilerOptions": {
    "outDir": "dist",
    "rootDir": "src",
    "module": "NodeNext",
    "moduleResolution": "NodeNext",
    "declaration": true,
    "sourceMap": true
  }
}
```

With `NodeNext`, relative imports must be written `./audit.js` even though the file is `audit.ts` — the emitted import is what runs.

**Ship TypeScript** (internal tools, Node 24): no build step, `bin` points at `src/main.ts`, and `engines.node >= 23.6`. Faster to iterate, riskier for consumers.

## `package.json` for a CLI

```json
{
  "name": "@you/fde-audit",
  "version": "0.1.0",
  "type": "module",
  "bin": { "fde-audit": "./dist/main.js" },
  "files": ["dist"],
  "engines": { "node": ">=22" },
  "scripts": {
    "build": "tsc -p tsconfig.build.json",
    "typecheck": "tsc --noEmit",
    "test": "node --test"
  }
}
```

The entry file needs `#!/usr/bin/env node` as its first line and must be executable in the published tarball (`npm` sets the mode from `bin`). One `bin` per command; names with a scope (`@you/...`) need `publishConfig.access: "public"` to publish.

## Tests without a framework

```ts
import test from "node:test";
import assert from "node:assert/strict";

test("rejects a missing file with 65", async () => {
  const code = await main(["does-not-exist.md"]);
  assert.equal(code, 65);
});

test("json output has one finding per line", () => {
  const out = audit("# Title\n\ntext\n");
  assert.equal(out.length, 1);
});
```

`node --test` discovers `*.test.ts` in Node 24 without a runner. Test `main` for exit codes and pure functions for logic: two layers, no mocks of `process`.

## The checklist before you publish

1. Usage text on `--help` and on exit 64.
2. stdout is only the result; diagnostics go to stderr.
3. Exit codes exactly as documented, including the bug case (70).
4. `unknown` at every external boundary, parsed once.
5. `main` returns a number; no `process.exit()` in library code.
6. One JSON object (or one JSON array) on stdout in `--format json`, and nothing else.
7. `tsc --noEmit` and `node --test` in CI, both required.
8. README with the contract table and one example of each exit code.

:::practice "Ship the tool"
1. Implement `fde-audit` with the contract above: heading structure, TODO count, trailing whitespace.
2. Add `--format json`, `--help`, and exit codes 0/64/65/70 with tests for each.
3. Add `erasableSyntaxOnly` and run the source directly with `node src/main.ts`.
4. Build to `dist`, `npm pack`, install the tarball globally, and run the command from another directory.
:::

A CLI is the smallest complete product: a contract, an input boundary, a pure core, an output format, and a build. Every larger system in this programme is the same shape with more parts.

:::resources
WATCH | A typed CLI, end to end — lecture (search: typescript) | https://www.youtube.com/results?search_query=typescript+typed+cli+end+end | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
