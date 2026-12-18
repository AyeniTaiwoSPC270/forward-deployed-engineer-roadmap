# Chapter 3 — Props, children, and composition

Props are function arguments with a nicer calling convention. That framing settles most design questions: if a component needs data, it takes it as an argument; if it needs to *do* something, it takes a function; if it needs to decide *where* something goes, it takes children.

```tsx
type CardProps = {
  title: string;
  children: React.ReactNode;
  footer?: React.ReactNode;
};

function Card({ title, children, footer }: CardProps) {
  return (
    <section className="card">
      <h2>{title}</h2>
      <div className="card-body">{children}</div>
      {footer && <footer>{footer}</footer>}
    </section>
  );
}
```

`children` is not special at runtime. It is a prop named `children` that JSX fills from the element's body. Once you see that, the slot patterns fall out: pass a header element, pass a render function, pass a component itself.

## Composition over configuration

A component with eleven boolean props is a component that has learned too much about its callers. Compare:

```tsx
<Table striped bordered dense sortable paginated pageSize={20} />
```

with

```tsx
<Table
  header={<InvoiceHeader />}
  row={(invoice) => <InvoiceRow invoice={invoice} />}
  footer={<Totals />}
/>
```

The second does not know what an invoice is. It knows how to lay out a header, rows and a footer — one job, testable without a single invoice. When a new screen needs the same layout with different content, nothing changes.

The cost is indirection: the reader must follow three props to see the screen. That cost is worth paying at the *third* reuse, not the first. Abstracting after one use is how codebases acquire `BaseModal`.

## One-way data flow, and where state lives

Props flow down. Events flow up as function props. There is no two-way binding, which means the question "who owns this value?" always has an answer: the component that holds it in state.

- If two components need the same value, lift it to their closest common parent.
- If a component needs to change a value it does not own, it calls a function it was given.
- If a component needs to change a value it *does* own, it sets state.

```tsx
function InvoiceList({ invoices, onSelect }: { invoices: Invoice[]; onSelect: (id: string) => void }) {
  return (
    <ul>
      {invoices.map((invoice) => (
        <li key={invoice.id}>
          <button onClick={() => onSelect(invoice.id)}>{invoice.id}</button>
        </li>
      ))}
    </ul>
  );
}
```

The list does not know what selection means. `onSelect` is the boundary between "display" and "policy", and that boundary is why the component is reusable and testable.

## Prop types are a contract, not documentation

If `onSelect` is typed `(id: string) => void`, a caller cannot pass a function that expects an invoice object, and cannot forget the argument. Types catch the call-site mistakes; they do not catch a parent that passes the wrong *policy*. That is what tests and review are for.

Two rules that keep prop APIs honest:

1. **Do not pass a setter down when you can pass an intent.** `onRemove(id)` beats `setInvoices`, because the child cannot invent a new way to mutate the list.
2. **Do not pass derived data and its source.** A component that receives `invoices` and `total` can disagree with itself. Pass `invoices` and let it compute the total — chapter 5 makes this a rule.

:::resources
WATCH | Chapter 3 — Props, children, and composition — lecture (search: frontend engineering react) | https://www.youtube.com/results?search_query=frontend+engineering+react+3+props+children+composition | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Can this component be rendered with no application context at all?
- Is every prop either data, an intent callback, or a slot?
- Would a new caller need a new boolean prop? If so, the API is configuration, not composition.
:::
