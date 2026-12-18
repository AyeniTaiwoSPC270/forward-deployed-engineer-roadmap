# FDE-205 Examination — TypeScript in Depth

**2 hours · closed book · 100 marks · pass 70**

Answer all questions. Where a question asks for a type, write valid TypeScript and state the inferred type exactly. "It compiles" is not a reason; name the rule.

## Section A — Short answers (20 marks, 2 each)

**A1.** State the difference between `any` and `unknown` in one sentence each, and say which one a function should accept at a trust boundary.

**A2.** `const x: number = "1";` fails. `const y = "1" as number;` compiles. Explain what the assertion changed and what it did not.

**A3.** Are these assignable? Answer yes or no for each direction and give the rule.

```ts
type A = { id: string };
type B = { id: string; total: number };
```

**A4.** What does `readonly` on a property prevent, and what does it not prevent at runtime?

**A5.** Give one thing an `interface` can do that a `type` alias cannot, and one thing a `type` can do that an `interface` cannot.

**A6.** What does `exactOptionalPropertyTypes: true` change about `{ note?: string }`?

**A7.** In a `switch` over a union with a `default: return assertNever(x)`, what does a compile error at that line tell you?

**A8.** Why does `Object.keys(order)` have the type `string[]` rather than `(keyof Order)[]`?

**A9.** `type R<T> = T extends string ? "s" : "n";` — give `R<string | number>` and `R<[string | number]>`, and explain the difference.

**A10.** Give one thing `const x: Config = value` catches that `const x = value satisfies Config` does not, and one thing `satisfies` preserves that the annotation loses.

## Section B — Read the code (30 marks)

**B1 (8 marks).** For each pair, answer assignable or not, and give the single reason. (2 each)

```ts
type T1 = { a: string };
type T2 = { a: string; b?: number };
type T3 = { readonly a: string };
type T4 = string | number;
type T5 = string;

// 1. T2 -> T1
// 2. T1 -> T2
// 3. T3 -> { a: string }   and   { a: string } -> T3
// 4. T4 -> T5
```

**B2 (8 marks).** This reducer has two defects. For each, name the defect, give the line, and give the narrowing that fixes it.

```ts
type Event =
  | { kind: "created"; id: string }
  | { kind: "paid"; id: string; amount: number }
  | { kind: "voided"; id: string; reason: string };

function describe(e: Event | null): string {
  if (typeof e === "object") {
    if (e.kind === "paid") return `paid ${e.amount}`;
    if (e.kind === "voided") return `voided: ${e.reason}`;
    return `created ${e.id}`;
  }
  return "none";
}
```

**B3 (7 marks).** Given:

```ts
function pluck<T, K extends keyof T>(items: T[], key: K): T[K][] {
  return items.map((item) => item[key]);
}
```

1. Give the inferred `T`, `K` and return type for `pluck([{ id: "a", total: 3 }], "total")`. (3)
2. Explain what goes wrong without `K extends keyof T`, and what the error says. (2)
3. Why is the return type `T[K][]` rather than `(T[keyof T])[]`? (2)

**B4 (7 marks).** Write `type DeepReadonly<T>` so that objects, arrays and tuples become deeply readonly, primitives are unchanged, and functions are unchanged. Then give the result type of `DeepReadonly<{ id: string; lines: { sku: string }[] }>` in words.

## Section C — Diagnose (25 marks)

**C1 (9 marks).** Three errors. For each: the line, the rule broken, and the smallest fix.

```ts
type Status = "open" | "paid" | "void";

interface Order {
  id: string;
  status: Status;
  total: number;
  note?: string;
}

const order: Order = { id: "o-1", status: "pending", total: 100 };
const noteLength: number = order.note?.length;
const status: Status = order.status.toUpperCase();
const keys: ("id" | "total")[] = Object.keys(order);
```

**C2 (8 marks).** This handler compiles and crashes in production.

```ts
type Order = { id: string; total: number };

app.post("/orders", (req, res) => {
  const order = JSON.parse(req.body) as Order;
  res.json({ id: order.id, total: order.total.toFixed(2) });
});
```

1. Why did the compiler accept the assertion? (2)
2. Name the runtime input that produces `TypeError: Cannot read properties of undefined`. (2)
3. Write the boundary function that makes the handler honest, and say what it returns on bad input. (4)

**C3 (8 marks).** A `tsconfig.json` has `"strict": false`. For the code below, name two real bugs the setting hides, the flag that catches each, and the one-line change that fixes the second.

```ts
function label(name?: string) {
  return name.trim();
}

class Cart {
  items: string[];
  add(item: string) { this.items.push(item); }
}
```

## Section D — Write code (25 marks)

**D1 (10 marks).** Write

```ts
function groupBy<T, K extends PropertyKey>(items: T[], key: (item: T) => K): Record<K, T[]>
```

No `any`, no casts, and no mutation of the input array. Then state the type of `groupBy(orders, (o) => o.status)` given `Order[]` from C1.

**D2 (8 marks).** Write `assertNever` and a function `totalOf(order: Order): number` that switches on `status` and returns `0` for `"void"`, the total for `"paid"`, and throws for `"open"` — with the throw unreachable at compile time. Explain why the compiler accepts the `throw` as the last branch.

**D3 (7 marks).** Write `isOrder(value: unknown): value is Order` for the `Order` type in C1, checking every field including the optional `note`, with no `any` and no assertion of the whole object.

## Section E — Judgement (0 marks, but the interview asks)

You have one week to make a 40,000-line JavaScript service type-safe enough that a new FDE can change a payment path without reading all of it. Write five sentences: what you type first, what you leave as `unknown`, what you refuse to do, and how you would know in three months that it worked.
