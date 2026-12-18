# `as const`, `satisfies`, and keeping the literal

> An annotation widens a value to its type. `satisfies` checks the value against a type while keeping its precise type. `as const` keeps the literals. Together they removed the last reason to duplicate configuration types.

## The problem: annotation loses precision

```ts
type Theme = Record<string, string>;

const theme: Theme = { primary: "#1f5fd6", danger: "#b42318" };

theme.primary;          // string, not "#1f5fd6"
theme.primray;          // error: no such property? No — index signature allows it
```

With `Record<string, string>` you get a known value type and lose the keys. With no annotation you keep the keys and get no checking against the intended shape.

## `satisfies` gives both

```ts
const theme = {
  primary: "#1f5fd6",
  danger: "#b42318",
} satisfies Record<string, string>;

theme.primary;         // "#1f5fd6"
theme.danger;          // "#b42318"
theme.primray;         // error: property does not exist
```

The value keeps its literal type; the check confirms it matches the shape. That is the whole feature, and it changes how configuration is written.

```ts
const config = {
  retries: 3,
  timeout: 5000,
} satisfies Config;

config.retries * 2;    // still 3 * 2, typed as number from the literal
```

## Where it earns its keep

**Route maps**, so paths stay literal for typed routers:

```ts
const routes = {
  home: "/",
  orders: "/orders",
  order: (id: string) => `/orders/${id}`,
} satisfies Record<string, string | ((...a: any[]) => string)>;

routes.home;      // "/" not string
```

**Exhaustive dictionaries**, so a missing key fails:

```ts
type Status = "pending" | "paid" | "refunded";

const labels = {
  pending: "Awaiting payment",
  paid: "Paid",
  refunded: "Refunded",
} satisfies Record<Status, string>;   // missing one -> error

const label = labels[status];          // exact string per case
```

**Config objects with a known shape but heterogeneous values**, where an interface would need `unknown`.

**Arrays of literals that must stay narrow**:

```ts
const levels = ["debug", "info", "warn", "error"] satisfies readonly string[];
type Level = (typeof levels)[number];   // union, derived
```

Deriving the union from the array keeps one source of truth: add a level and the union grows.

## `as const`

`as const` is different: it makes the value deeply readonly and preserves literals.

```ts
const statuses = ["pending", "paid"] as const;
type Status = (typeof statuses)[number];   // "pending" | "paid"

const config = { retries: 3 } as const;
config.retries = 4;   // error: readonly
```

Use `as const` for:

- **Enums you do not want** (`as const` object plus a derived type).
- **Tuple types** you need to preserve positionally.
- **Literal unions** derived from an array.

Do not use it on values you need to mutate; the readonly is deep and viral through `readonly` parameter types.

## `as const satisfies` together

```ts
const routes = {
  home: "/",
  orders: "/orders",
} as const satisfies Record<string, `/${string}`>;
```

That combination is the modern idiom for a config map: literals preserved, shape checked, path format enforced.

## Replacing enums

```ts
// enum (avoid in application code)
enum Role { Admin = "admin", Member = "member" }

// const object + union
const Role = { Admin: "admin", Member: "member" } as const;
type Role = (typeof Role)[keyof typeof Role];   // "admin" | "member"

function canEdit(role: Role) { return role === Role.Admin; }
```

Benefits: no runtime emit beyond the object, values are plain strings at the boundary, and JSON round-trips cleanly. Costs: no reverse mapping (which enums give and almost nobody needs).

## Type assertions, and when they are acceptable

`as` tells the checker to trust you. It is a claim, not a conversion.

```ts
const el = document.querySelector(".chart") as HTMLCanvasElement;   // unchecked
```

Safer patterns:

- **Narrow instead**: `if (el instanceof HTMLCanvasElement)`.
- **Validate instead**: parse with a schema at the boundary.
- **Confine the cast** to one factory function, documented.

Two casts worth knowing:

- **`as unknown as X`**: a double assertion that defeats most checks. Treat it as a code smell: if you need it, the types are wrong somewhere else.
- **`as any`**: turns off checking downstream. Prefer `as unknown` and a parse.

Non-null assertions (`value!`) are assertions too: use them only where a preceding check proves the value, and prefer an explicit `if (!value) throw`.

## Type assertion versus type annotation

```ts
const a: string = get();      // checked: get() must return string
const b = get() as string;    // unchecked: get() may return anything
```

The first is a contract, the second is a bypass. Prefer annotation or `satisfies`; reserve `as` for narrowing a value the checker cannot see (a DOM query, a JSON parse that another layer validated).

## `declare` and ambient values

```ts
declare const __BUILD_TIME__: string;
declare global { interface Window { analytics?: Analytics } }
```

`declare` says "this exists at runtime, trust me". Useful for build-time replacement and for augmenting globals; both need care, since nothing verifies them.

## A checklist

- Configuration uses `satisfies` so keys stay checked and values stay precise.
- Literal unions are derived from `as const` arrays, not maintained twice.
- `as` is confined to boundaries with a runtime check nearby.
- Enums are replaced with `as const` objects in application code.

:::practice "Keep the precision"
1. Convert a `Record<string, string>` to `satisfies` and show a typo now errors.
2. Build an exhaustive `Status` label map and prove a missing key fails.
3. Derive a union from an `as const` array and use it in a function.
4. Replace an enum with a const object and a derived type.
5. Find an `as` cast and replace it with a narrowing check.
6. Add `satisfies` to a route map used by a typed router.
:::

:::resources
WATCH | `as const`, `satisfies`, and keeping the literal — lecture (search: typescript) | https://www.youtube.com/results?search_query=typescript+const+satisfies+keeping+literal | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Config is checked with `satisfies`, so keys and value types are both enforced.
- Literal unions have one source: an `as const` array or object.
- Assertions are replaced by narrowing wherever the value can be checked.
:::
