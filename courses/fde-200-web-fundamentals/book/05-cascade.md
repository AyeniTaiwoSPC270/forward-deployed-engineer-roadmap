# The cascade, specificity, and inheritance

> Two rules want to set `color`. The browser has a written procedure for deciding, and it is not "the one lower down". Learn the procedure and CSS stops being a guessing game.

Every element ends up with one **computed value** per property. That value is the result of four stages: collect the declarations that apply, sort them by origin and importance, break ties by specificity, then by source order. Inheritance and initial values fill the gaps.

## Stage 1: which declarations apply

A declaration applies if its selector matches the element **and** the declaration is not overridden by a more specific one. Matching is the DOM walk from chapter 2: the element must be the subject of the selector, and each combinator must find the required relative.

Inline styles (`style="…"`) apply without a selector. User-agent styles (the browser's default) apply to everything. Author styles are yours.

## Stage 2: origin and importance

Order, from weakest to strongest:

1. user-agent normal
2. user normal
3. author normal
4. animations
5. author `!important`
6. user `!important`
7. user-agent `!important`
8. transitions

Two consequences worth remembering: `!important` in a user stylesheet beats yours (that is how accessibility overrides work), and inline styles lose to author `!important`. The rest of the ordering rarely matters in application code.

## Stage 3: specificity

Specificity is a triple, compared lexicographically: `(ids, classes, types)`.

| Selector part | Counts as |
|---|---|
| `#id` | id |
| `.class`, `[attr]`, `:hover`, `:nth-child()` | class |
| `div`, `p`, `::before` | type |
| `*`, `>`, `+`, `~`, `:not()` itself | nothing (its argument counts) |
| `:where(…)` | nothing (its argument does not count) |
| `:is(…)`, `:has(…)` | the most specific argument |

`#nav .item a` is `(1,1,1)`. `.item a:hover` is `(0,2,1)`. `a` is `(0,0,1)`. The tuple compares left to right, so **one id beats any number of classes**: a thousand classes still lose to one id.

```css
#nav a        { color: red;  }   /* (1,0,1) wins */
.nav .link    { color: blue; }   /* (0,2,0) loses */
```

That is why `!important` appears: someone needed to beat an id and did not want to restructure. The better answer is usually to remove the id from the selector.

## Stage 4: source order

If origin, importance and specificity all tie, the later declaration wins. Concatenating stylesheets is therefore order-sensitive: a reset loaded after your components will win ties.

## Inheritance

Some properties inherit from the parent by default: `color`, `font-family`, `font-size`, `line-height`, `visibility`, `cursor`, `text-align`, `list-style`. Others do not: `margin`, `padding`, `border`, `background`, `width`, `display`.

```css
body { color: #1b1a17; font: 16px/1.5 system-ui, sans-serif; }
```

Everything inherits the colour and font unless something overrides it — which is why setting typography on `body` is the cheapest global style. `font-size` inheritance interacts with `em`: `1.2em` is relative to the parent's computed size, so nested `em` values compound. `rem` is relative to the root, which is why design systems prefer it.

Explicit control: `inherit`, `initial`, `unset`, `revert`.

## Custom properties

`--name: value` declares a custom property, and `var(--name)` reads it. They inherit, which makes them the correct way to theme.

```css
:root {
  --ink: #1b1a17;
  --paper: #fffdf9;
  --space: 8px;
}
.card {
  color: var(--ink);
  background: var(--paper);
  padding: calc(var(--space) * 2);
}
```

A custom property with no value is invalid at computed-value time; the fallback `var(--space, 8px)` handles the missing case. This is also how components expose a narrow theming API without letting callers set arbitrary properties.

## Putting it together

```html
<p class="note" id="intro" style="color: green">Hello</p>
```

```css
p          { color: black; }          /* (0,0,1) */
.note      { color: blue; }           /* (0,1,0) */
#intro     { color: red; }            /* (1,0,0) */
p.note     { color: purple; }         /* (0,1,1) */
```

Computed colour: **green** — but not because of specificity. Inline styles occupy a tier above every author rule, so they are compared after importance and before specificity, and `green` wins outright. Remove the inline style and the answer is **red**, because `(1,0,0)` beats `(0,1,1)` and `(0,1,0)`. Add `!important` to the id rule and red wins again, because author `!important` sits above inline.

That worked example is the whole cascade in one element, and it is the shape of every "why is this not applying" question.

:::practice "Predict, then check"
1. For `#a .b div` and `.b .c .d #x`, write the specificity tuples and say which wins.
2. Build the example above and confirm the computed colour in DevTools. Add `!important` to the id rule and check again.
3. Change `body { font-size: 16px }` and a child `font-size: 1.2em`, nested twice. Compute the final size, then verify with a `rem` version.
4. Replace a `!important` in a project with a lower-specificity selector and see what breaks.
:::

The cascade is deterministic. If a style is not applying, there is a reason, and the reason is in one of these four stages — usually specificity, occasionally source order, rarely `!important` from a third-party sheet.

:::resources
WATCH | The cascade, specificity, and inheritance — lecture (search: web fundamentals http) | https://www.youtube.com/results?search_query=web+fundamentals+http+cascade+specificity+inheritance | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
