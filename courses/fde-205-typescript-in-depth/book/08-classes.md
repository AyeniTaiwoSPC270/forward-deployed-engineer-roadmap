# Classes, interfaces, and the runtime behind them

> A class is two things at once: a type (its instances) and a value (its constructor). TypeScript checks both, and the differences between `private` and `#private` come from that duality.

## The class is a value and a type

```ts
class Invoice {
  readonly id: string;
  private totalCents = 0;

  constructor(id: string) {
    this.id = id;
  }

  add(amountCents: number): void {
    this.totalCents += amountCents;
  }

  get total(): string {
    return (this.totalCents / 100).toFixed(2);
  }
}

const inv = new Invoice("i-1");   // value position
const x: Invoice = inv;           // type position
typeof Invoice;                   // the constructor type
```

`Invoice` in a type position is the instance type; `typeof Invoice` is the constructor. This is why `let C: Invoice` cannot hold the class itself and `typeof Invoice` cannot hold an instance.

## `private` is a type-level claim; `#` is a runtime fact

```ts
class A { private secret = 1; }
class B { #secret = 1; }
```

`private` is erased. Compiled JavaScript still has the property, and code can reach it with `as any`, `obj["secret"]`, or `Object.keys`. `#secret` compiles to a WeakMap-based mechanism (or native private fields) and is genuinely inaccessible at runtime.

Two consequences:

1. **`private` makes a class nominal.** Two classes with the same shape but different private members are not assignable, because a private member is only compatible with one declared in the same class. This is the main way to get nominal typing in TypeScript.
2. **`#` fields are invisible to `JSON.stringify` and to structural checks.** Use `private` for "not part of the public type", `#` for "must not be touched at runtime", and neither for data you intend to serialise.

`protected` is also erased and means "subclasses may access"; it is a design signal, not a security boundary.

## Parameter properties

```ts
class Point {
  constructor(readonly x: number, public y: number, private label = "") {}
}
```

The three modifiers declare and assign in one place. It is idiomatic and concise, but it hides initialisation order, so for classes with validation prefer explicit fields and a constructor body that checks. `strictPropertyInitialization` forces the question: a field without an initialiser must be assigned in the constructor or declared with `!`.

`declare` fields are the escape hatch for "assigned by a framework": `declare readonly el: HTMLElement;` — no runtime assignment, only a type claim. Use it once per framework boundary, not as a habit.

## `implements` checks the shape, not the ancestry

```ts
interface Repository<T> {
  get(id: string): Promise<T | null>;
  save(item: T): Promise<void>;
}

class MemoryRepo<T extends { id: string }> implements Repository<T> {
  #items = new Map<string, T>();
  async get(id: string) { return this.#items.get(id) ?? null; }
  async save(item: T) { this.#items.set(item.id, item); }
}
```

`implements` is a compile-time check that the class has the members with compatible types. It does not create inheritance and does not appear at runtime. Since typing is structural, `implements` is documentation plus a check — but a valuable one, because it fails at the class rather than at every call site.

## `override` and `noImplicitOverride`

```ts
class Base { describe(): string { return "base"; } }
class Child extends Base {
  override describe(): string { return "child"; }
}
```

With `noImplicitOverride`, an overriding method must say `override`. The benefit appears when the base class renames a method: without the keyword, the subclass silently stops overriding and the bug is invisible. `override` makes the dependency explicit.

Prefer composition over inheritance for behaviour; use inheritance for genuine "is a" with a stable base. Deep hierarchies in application code are usually a modelling mistake — the union types of chapter 5 express variation better and without `super` chains.

## Abstract classes and `this` types

```ts
abstract class Shape {
  abstract area(): number;
  describe(): string { return `${this.constructor.name}: ${this.area().toFixed(1)}`; }
}

class Square extends Shape {
  constructor(private readonly side: number) { super(); }
  area() { return this.side ** 2; }
}
```

`abstract` prevents direct instantiation and requires subclasses to implement the member. It is the one thing interfaces cannot do (they have no implementation to share).

The polymorphic `this` type returns the actual subclass:

```ts
class Builder {
  #parts: string[] = [];
  add(p: string): this { this.#parts.push(p); return this; }
  build(): string { return this.#parts.join("+"); }
}
```

`this` keeps the chain typed in a subclass (`new SubBuilder().add("x").subOnly()`). Use it for fluent APIs; do not use it to fake covariant returns elsewhere.

## Static members and the constructor type

```ts
class Id {
  static #next = 1;
  static create(): Id { return new Id(`id-${Id.#next++}`); }
  private constructor(readonly value: string) {}
}
```

A private constructor plus a static factory is the standard way to force creation through validation (chapter 5's parse-don't-validate in class form). The constructor type for a factory is `new (...args: any[]) => T`, which is what `InstanceType<T>` uses.

## Classes at the boundary

Frameworks often need classes: React error boundaries, NestJS providers, ORMs, custom elements. In those cases the class is an interface the framework calls, and the type discipline is about **what the framework expects**, not about modelling your domain. Keep domain logic in functions and plain objects; keep the class as thin as the framework requires.

## Decorators, briefly

TypeScript 5 supports standard decorators (`@logged`, `@bound`) for classes, methods, fields and accessors. They are functions called at class definition time, and their types are `(value, context) => value | void`. Application code rarely needs to write them; framework code uses them heavily. Know that they run **once**, at definition, and that a decorator that mutates a class is invisible to readers — the same objection as declaration merging.

## The class checklist

1. Are fields initialised or explicitly `declare`d? (`strictPropertyInitialization`)
2. Is `private` used for type privacy and `#` for runtime privacy, deliberately?
3. Does the public surface implement an interface that a consumer could use instead?
4. Is a class the right tool, or would a union and functions be simpler?
5. Is the constructor validating, or is `new` a way to get an invalid instance?
6. Are overrides marked `override`?

:::practice "Same shape, different rules"
1. Write two classes with the same fields, one using `private`, one `#`. Try to assign one instance to the other's type and explain the result.
2. Implement `MemoryRepo` above and use it through the `Repository<T>` interface only. Then change the storage and see what breaks.
3. Add a static factory with a private constructor that refuses negative amounts. Try `new` from outside.
4. Convert a three-level inheritance chain into a union plus functions. Compare the call sites.
:::

Classes in TypeScript are ordinary JavaScript plus checked shapes. The discipline is in keeping the runtime and the type in agreement: nothing in `private` enforces anything, and everything in `#` is invisible to the tools that would like to inspect it.

:::resources
WATCH | Classes, interfaces, and the runtime behind them — lecture (search: typescript) | https://www.youtube.com/results?search_query=typescript+classes+interfaces+runtime+behind+them | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
