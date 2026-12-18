# A component library that does not rot

> Every app past its first year has three button styles. A design system is the decision that there will be one, written down as tokens and components rather than as a Figma file nobody opens.

## Tokens first

A token is a named value: a colour, a space, a radius, a font size. Components reference tokens; pages reference components.

```css
:root {
  --color-bg: #ffffff;
  --color-surface: #f7f8fa;
  --color-text: #14181f;
  --color-muted: #5b6472;
  --color-border: #d7dbe0;
  --color-accent: #1f5fd6;
  --color-danger: #b42318;

  --space-1: 0.25rem;
  --space-2: 0.5rem;
  --space-3: 0.75rem;
  --space-4: 1rem;
  --space-6: 1.5rem;
  --space-8: 2rem;

  --radius-sm: 4px;
  --radius-md: 8px;
  --text-sm: 0.875rem;
  --text-base: 1rem;
  --text-lg: 1.25rem;
}
```

Two rules make this work: **no raw hex values outside the token file**, and **a small, complete scale** — if there is no `--space-5`, developers will write `padding: 1.15rem` and the scale stops meaning anything.

Dark mode is then a second token set, not a second stylesheet:

```css
[data-theme="dark"] {
  --color-bg: #0e1116;
  --color-surface: #161b22;
  --color-text: #e6edf3;
  --color-border: #2a3038;
}
```

Semantic names (`--color-surface`, not `--color-grey-100`) are what make that swap possible.

## The component API

A component is a contract. Three rules keep it stable.

**Variants over booleans.** `variant="primary" | "secondary" | "danger"` does not multiply. `isPrimary isDanger isLarge isSmall` produces 16 states, most of them nonsense.

```tsx
type ButtonProps = {
  variant?: "primary" | "secondary" | "ghost" | "danger";
  size?: "sm" | "md";
  loading?: boolean;
} & React.ButtonHTMLAttributes<HTMLButtonElement>;
```

**Forward the native props.** A button that swallows `onClick`, `disabled`, `aria-*` or `type` is a button that will be wrapped and duplicated.

```tsx
export function Button({ variant = "primary", size = "md", loading, children, ...rest }: ButtonProps) {
  return (
    <button className={cn(styles.base, styles[variant], styles[size])} {...rest}>
      {loading ? <Spinner aria-hidden /> : children}
    </button>
  );
}
```

**Children over props for content**, and slots for the awkward cases (`iconLeft`, `footer`) rather than a growing list of booleans.

## Composition patterns

**Compound components** for related markup that must stay consistent:

```tsx
<Tabs defaultValue="overview">
  <Tabs.List>
    <Tabs.Trigger value="overview">Overview</Tabs.Trigger>
    <Tabs.Trigger value="activity">Activity</Tabs.Trigger>
  </Tabs.List>
  <Tabs.Panel value="overview">...</Tabs.Panel>
</Tabs>
```

The context enforces the wiring; the consumer writes markup that reads like the design.

**`asChild`** (Radix pattern) lets a component render as a different element while keeping its behaviour — a link styled as a button, a heading that is semantically an `h2`.

**A single `cn` helper** for conditional classes, so class merging is consistent:

```ts
export const cn = (...parts: Array<string | false | null | undefined>) =>
  parts.filter(Boolean).join(" ");
```

## Documentation that is used

A component library without examples is a library nobody adopts.

- **A live page per component** with every variant, in the app itself (`/dev/components`) or in Storybook.
- **Props documented** from the TypeScript types, not a separate markdown file.
- **Do and don't** examples, especially for accessibility.
- **A changelog**, because a visual change to a shared button touches every screen.

The strongest adoption tactic: when a review finds a one-off button, the fix is to add the variant to the library, not to leave the one-off. Do that twice and the team stops making one-offs.

## Governance without bureaucracy

Three lightweight rules.

**One owner**, a person or a small group, who reviews changes to shared components. Not a committee.

**A deprecation path**: mark a prop deprecated, log a warning in development, remove it after a release. Never break a shared API silently.

**A visual regression check** (Chromatic, Playwright screenshots) so a padding change does not silently move every layout.

## What belongs in the library

Include: buttons, inputs, selects, dialogs, tables, cards, badges, toasts, layout primitives, form field wrappers.

Exclude: page-specific compositions, anything used once, business logic. A `CheckoutSummary` in the design system is a page pretending to be a component.

The test: would two different screens want this with different content? If yes, it is a component. If it knows about orders or invoices, it is a feature.

## Working with a designer

The handoff that works is not a Figma link; it is a shared vocabulary.

- **Tokens are agreed once**, and both sides use the same names.
- **New patterns are proposed as components**, not as screens, so the next screen reuses them.
- **Spacing and type come from the scale**; a designer who asks for 13 px is asking for a new token or a mistake.
- **States are designed**: hover, focus, disabled, loading, error, empty. A design with only the happy state will be implemented with invented states.

## The migration nobody budgets for

Replacing an existing app's ad-hoc styles with a system is a project. The sequence that works:

1. Add tokens without changing anything visually.
2. Build the components the next feature needs.
3. Use them in new code, and leave old code alone.
4. Replace old usages when touching a screen for another reason.
5. Delete the old styles when the last usage goes.

A big-bang rewrite of every screen is the version that stalls at 40%, leaving both systems forever.

:::practice "Start a small system"
1. Extract five colour tokens and a spacing scale from an existing screen.
2. Build `Button` with variants, forwarding native props.
3. Build `Field` that wires label, hint, and error with ids.
4. Add a `/dev/components` page rendering every variant.
5. Add a visual regression snapshot for the button and the field.
6. Replace three ad-hoc buttons in the app with the component.
:::

:::resources
WATCH | A component library that does not rot — lecture (search: frontend engineering react) | https://www.youtube.com/results?search_query=frontend+engineering+react+component+library+rot | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- Colours and spacing come from tokens; no raw hex in components.
- Components take variants, not boolean combinations, and forward native props.
- Every shared component has a live example page and a deprecation path.
:::
