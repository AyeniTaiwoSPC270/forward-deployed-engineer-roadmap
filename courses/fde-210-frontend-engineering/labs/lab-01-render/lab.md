# Lab 1 — Render an element tree

**5 hours · 21 hidden tests · pass 70**

## Goal

Build `render.py`: turn a JSON element tree into HTML exactly as a server renderer would. Components are functions of props; children are data; text is escaped. This is React's render phase with the React taken out.

## Required interface

```
python render.py <input.json>
```

```json
{"components": {"Card": <element>}, "element": <element>}
```

stdout: `{"html": "..."}`. Exit `0` ok, `64` usage, `65` bad input.

## Elements

```json
{"type": "div", "props": {"className": "card"}, "children": ["hi", {"type": "br"}]}
```

- `type` is a host tag string, or `{"component": "Card"}`.
- `props` is a flat object; `children` is a separate list and a `children` prop is invalid.
- Children may be strings, numbers, elements, `null` or `false` (both skipped). `true` is an error.
- Nested child lists are flattened.

## Rendering rules

| Rule | Detail |
|---|---|
| Text | Escape `&` `<` `>` |
| Attributes | Escape `"` as well; `className` → `class`, `htmlFor` → `for`, `tabIndex` → `tabindex` |
| Booleans | `true` renders the bare attribute; `false` and `null` omit it |
| Void tags | `br img input hr meta link …` never get a closing tag and never have children |
| Components | Expand the template, merge `props` and `children`, substitute `{"$ref": "name"}` |
| Missing ref | Input error naming the ref |
| Unknown component | Input error naming the component |

A component template may be a single element, an element with `{"$ref":"children"}` placed where the children go, or a bare `{"$ref":"children"}` list.

## Acceptance criteria

1. Empty, nested and void elements render exactly.
2. Text and attribute values are escaped; booleans and nulls follow the table.
3. Components expand with props, children and nested components.
4. Unknown components and refs are input errors with the offending name.
5. Exit codes are exact and stdout is empty on failure.

## Marking

Tags and nesting 20 · escaping 15 · attributes 15 · components 30 · validation and exit codes 20.

## Hint ladder

1. Write `render_element` and `render_children` separately; recursion is the whole design.
2. `isinstance(True, int)` is true in Python — check `bool` before numbers.
3. Build the attribute string once; do not special-case `className` at the call site.
4. Substitute refs recursively over the template, then render the result. Refs inside props and children are the same operation.
5. Flatten child lists before rendering; a `$ref` to `children` naturally produces one.
6. Validate the tree before rendering, so a bad component never half-prints HTML.

## Professional detail

This is what `react-dom/server` does for your components, including the escaping, which is the part that prevents XSS. Writing it once makes `dangerouslySetInnerHTML` look like what it is: a decision to skip this lab's escaping.
