# FDE-210 Examination — Frontend Engineering: React

**2 hours · closed book · 100 marks · pass 70**

Answer all questions. Write valid TypeScript. When asked what renders, give the exact output and the reason.

## Section A — Short answers (20 marks, 2 each)

**A1.** In one sentence each: what is an element, and how does it differ from a DOM node?

**A2.** Why must a component be pure during render? Give one concrete failure caused by a side effect in render.

**A3.** `setCount(count + 1)` called three times in one handler increments by one. Explain why in terms of the render.

**A4.** What does a `key` tell React, and why is the array index a poor key for a reorderable list?

**A5.** A form has `<input value={email} />` with no `onChange`. What happens, and what does React warn about?

**A6.** Give the two conditions under which `React.memo` actually prevents a re-render.

**A7.** Why does `useEffect(() => {...}, [options])` re-run on every render when `options` is an object literal created in the component?

**A8.** `fetch("/api/x")` resolves for a 404. What must a client check, and what does that mean for error handling?

**A9.** When is `useReducer` the better choice than `useState`? Give the criterion, not "when state is complex".

**A10.** What does `useCallback` preserve, and what is it almost always paired with?

## Section B — Read the code (30 marks)

**B1 (8 marks).** For each, say what is rendered and why.

```tsx
{count && <Badge count={count} />}          // count = 0
{items.map((i) => <Row item={i} />)}        // items = [{id:"a"},{id:"b"}]
```

1. State the output of each when `count` is `0` and `items` has two entries. (4)
2. Give the corrected version of each. (4)

**B2 (8 marks).** This component has two stale-state bugs.

```tsx
function Search({ invoices }: { invoices: Invoice[] }) {
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<Invoice[]>([]);

  useEffect(() => {
    setResults(invoices.filter((i) => i.id.includes(query)));
  }, []);

  function clear() {
    setQuery("");
    setResults(invoices);
  }

  return <input value={query} onChange={(e) => setQuery(e.target.value)} />;
}
```

Name each bug, the line, and the fix.

**B3 (7 marks).** A detail view fetches by id:

```tsx
useEffect(() => {
  fetch(`/api/invoices/${id}`).then((r) => r.json()).then(setInvoice);
}, [id]);
```

Describe the exact sequence that shows the wrong invoice, and give the two guards that prevent it.

**B4 (7 marks).** Given:

```tsx
const [items, setItems] = useState<Item[]>([]);
const visible = useMemo(() => items.filter((i) => i.active), [items]);
```

1. When does `visible` recompute? (3)
2. The parent re-creates `items` on every render. What happens to the memo, and where should the fix go? (4)

## Section C — Diagnose (25 marks)

**C1 (8 marks).** The list below loses input text when an item is prepended. Explain the mechanism, and give the one-line fix.

```tsx
{invoices.map((invoice, index) => (
  <InvoiceRow key={index} invoice={invoice} />
))}
```

**C2 (9 marks).** Three defects in this effect. For each: the line, the consequence, the fix.

```tsx
useEffect(() => {
  const id = setInterval(() => setCount((c) => c + 1), 1000);
  document.title = `${count} items`;
}, []);
```

**C3 (8 marks).** After a successful `POST /invoices`, the new invoice does not appear until refresh. The mutation lives in a `save()` function used by the form. Give two honest fixes and say which one you would ship first, with a reason.

## Section D — Write code (25 marks)

**D1 (9 marks).** Write `useDebounced<T>(value: T, ms: number): T` — returns the latest value only after it has been stable for `ms`, with correct cleanup. No `any`.

**D2 (8 marks).** Write `useInvoiceSearch(invoices: Invoice[])` returning `{ query, setQuery, results }`, where `results` is derived (no state for results) and filters by id, case-insensitively.

**D3 (8 marks).** Write the render for a `StatusFilter` with three options plus "all", controlled by a `status: Status | "all"` value and an `onChange` callback. Make it accessible: a labelled group, and the current option exposed.

## Section E — Judgement (0 marks)

One paragraph: a colleague proposes wrapping every component in `memo` and every callback in `useCallback` "to make the app fast". What do you ask them to produce first, and what do you expect to change in the code afterwards?
