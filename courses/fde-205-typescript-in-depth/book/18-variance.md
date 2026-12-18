# Variance: why this function type does not fit

> Most "Type X is not assignable to type Y" errors involving functions are variance errors. Understanding the rule once removes a whole class of confusing messages.

## The question variance answers

If `Dog` is a subtype of `Animal`, is `Box<Dog>` a subtype of `Box<Animal>`?

- **Covariant**: yes, the direction is preserved.
- **Contravariant**: no, the direction reverses.
- **Invariant**: neither; only `Box<Animal>` fits `Box<Animal>`.
- **Bivariant**: both directions (TypeScript's default for method parameters).

## Arrays and objects are covariant

```ts
interface Animal { name: string }
interface Dog extends Animal { bark(): void }

const dogs: Dog[] = [];
const animals: Animal[] = dogs;   // allowed
animals.push({ name: "cat" });    // compiles!
dogs[1].bark();                   // runtime error: not a function
```

TypeScript allows this for ergonomics — the alternative breaks almost every real codebase. The `readonly` modifier makes it safe:

```ts
const dogs: readonly Dog[] = [];
const animals: readonly Animal[] = dogs;   // safe: no push
```

Default to `readonly T[]` in function parameters you do not mutate, and the unsoundness disappears where it matters.

## Functions are contravariant in parameters

```ts
type Handler<T> = (value: T) => void;

let animalHandler: Handler<Animal> = (a) => console.log(a.name);
let dogHandler: Handler<Dog> = animalHandler;   // allowed: a handler for all animals handles dogs

let specific: Handler<Dog> = (d) => d.bark();
let general: Handler<Animal> = specific;        // error under strictFunctionTypes
```

The intuition: a function that accepts *more* can be used where one accepting *less* is expected. Accepting less is unsafe — the caller may pass a `Cat`.

`strictFunctionTypes` enforces this for function-type properties. Method declarations keep bivariance (for historical compatibility), so this compiles:

```ts
interface A { handle(a: Animal): void }
interface B { handle(d: Dog): void }
const b: B = { handle(d) { d.bark(); } };
const a: A = b;   // allowed: methods are bivariant
```

That is a hole. Write `handle: (a: Animal) => void` as a property type when you mean it.

## Return types are covariant

```ts
type Producer<T> = () => T;

let makeDog: Producer<Dog> = () => ({ name: "Rex", bark() {} });
let makeAnimal: Producer<Animal> = makeDog;   // allowed: a Dog is an Animal
```

This direction is intuitive and always safe.

## `strictFunctionTypes` in practice

Turning it on (part of `strict`) surfaces real bugs where a callback typed for a narrower value was passed where a wider one arrives:

```ts
// error after strictFunctionTypes: the array may contain cats
const onAnimal = (a: Animal) => a.name;
items.forEach(onAnimal);   // actually fine
```

The false positives come from callbacks that only read common fields; annotate the callback with the wider type and it resolves.

## Invariance and `keyof`

Object types are covariant in their properties, which means:

```ts
interface Box<T> { value: T }
const dogBox: Box<Dog> = { value: { name: "Rex", bark() {} } };
const animalBox: Box<Animal> = dogBox;   // allowed
animalBox.value = { name: "cat" };       // compiles, breaks dogBox
```

Mutable properties are unsound under covariance. The fixes: `readonly value: T` (safe covariance), or a setter function (which brings contravariance back).

## `in` and `out` annotations (4.7+)

For generic classes and interfaces, TypeScript can check variance explicitly:

```ts
interface Producer<out T> { get(): T }        // covariant: T only produced
interface Consumer<in T> { accept(v: T): void } // contravariant: T only consumed
interface Store<in out T> { get(): T; set(v: T): void }  // invariant
```

An explicit annotation is checked: if `out T` appears in a parameter position, that is an error. The benefit is faster type-checking (the checker skips structural comparison) and clearer intent.

Use them on hot generic types in a library; in application code they are optional but instructive.

## Method bivariance, deliberately

Callback-heavy APIs frequently rely on bivariance:

```ts
interface Events {
  on(event: "click", cb: (e: MouseEvent) => void): void;
  on(event: "key", cb: (e: KeyboardEvent) => void): void;
}
```

With overloads, the checker picks the matching one; with a single signature and a union callback, strictness bites. The workaround is a generic parameter, not a cast:

```ts
on<E extends Event>(event: E["type"], cb: (e: E) => void): void;
```

## Covariance in practice: returning derived types

A function returning a subtype satisfies a function returning the supertype. That is why a repository returning `User` can be used where an `Entity` is expected, and why you should return the most specific type you have.

```ts
function getUser(): AdminUser { /* ... */ }
const f: () => User = getUser;   // fine
```

## Where variance errors come from in React

```tsx
const onClick: (e: React.MouseEvent<HTMLButtonElement>) => void = handler;
<Button onClick={onClick} />   // ok if Button declares the same type

// the classic: a handler typed for a more specific event
const specific = (e: React.MouseEvent<HTMLButtonElement>) => e.currentTarget.disabled;
const generic: (e: React.MouseEvent<HTMLElement>) => void = specific;   // error
```

The fix is to widen the parameter and narrow inside:

```ts
const handler = (e: React.MouseEvent<HTMLElement>) => {
  if (e.currentTarget instanceof HTMLButtonElement) e.currentTarget.disabled = true;
};
```

That is also more honest: React cannot guarantee which element fired.

## A checklist

- `strict` is on, including `strictFunctionTypes`.
- Function-type properties are written as properties, not methods, where variance matters.
- Read-only arrays are used in parameters that do not mutate.
- Library generics use `in`/`out` annotations where the direction is known.

:::practice "Break variance on purpose"
1. Assign `Dog[]` to `Animal[]`, push a cat, and observe the runtime failure.
2. Fix it with `readonly Dog[]`.
3. Write a handler accepting `Animal` and one accepting `Dog`; assign both ways with `strictFunctionTypes` on.
4. Convert a method to a function property and watch the error appear.
5. Annotate a generic with `out` and trigger the violation.
6. Fix a React handler variance error by widening and narrowing inside.
:::

:::resources
WATCH | Variance: why this function type does not fit — lecture (search: typescript) | https://www.youtube.com/results?search_query=typescript+variance+function+type+fit | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- `strictFunctionTypes` is enabled and its errors are fixed, not suppressed.
- Mutable generic containers are not passed across subtype boundaries.
- Callback parameters are widened; specific element checks happen inside.
:::
