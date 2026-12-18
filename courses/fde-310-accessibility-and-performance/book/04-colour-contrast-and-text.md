# Colour, contrast, and text

> Contrast is not a matter of taste. It is a ratio you can compute, a threshold you must meet, and the most common accessibility defect in production interfaces.

## The numbers

WCAG AA contrast requirements:

| Content | Minimum ratio |
|---|---|
| Body text under 18.66px regular, or under 24px bold | 4.5:1 |
| Large text (24px+, or 18.66px+ bold) | 3:1 |
| Icons and graphical objects needed to understand content | 3:1 |
| Input borders, focus indicators, chart lines | 3:1 |
| Disabled controls | exempt, but still should be legible |

AAA raises body text to 7:1. It is not the target, but it is worth knowing that 4.5:1 is a floor designed for typical vision, not a comfortable reading experience.

The ratio is computed from relative luminance: `(L1 + 0.05) / (L2 + 0.05)`, where L1 is the lighter of the two. It is not the difference in hex values, and it is not intuitive: `#767676` on white passes at 4.54:1, and `#777777` on white fails at 4.48:1. That is why the ratio must be measured, not eyeballed.

## The failures that recur

**Grey placeholder text** at 2.6:1, used as the only label. Placeholders should meet 4.5:1 anyway, and should never be the label.

**Muted secondary text** chosen for visual hierarchy and landing at 3.8:1. Fix the palette, not the individual instance: define a "muted text" token that passes, and forbid ad-hoc greys.

**Light text on brand colour.** Brand orange with white text is often 2.4:1. The design must change: dark text on the orange, or a darker orange for text backgrounds.

**Text over images.** A photograph's contrast varies pixel by pixel; a gradient overlay is the reliable fix, with the measured worst-case ratio.

**Disabled states** at 1.8:1 greys. Exempt from the criterion, useless in practice. Set 3:1 as a house rule.

**Chart series distinguished only by hue.** Two blues and a green are indistinguishable to a deuteranope. Add shape, pattern, direct labels, or ordered position.

The systemic fix is a **contrast-tested palette**: every foreground/background pair in the design system is checked once, at token definition, and the check runs in CI. After that, individual developers cannot introduce a failing pair without the build complaining.

## Colour is never the only channel

WCAG 1.4.1: colour must not be the only means of conveying information. In practice:

- **Errors** need text and an icon, not just a red border.
- **Required fields** need "(required)" or an asterisk with a legend, not just a red asterisk alone.
- **Status** needs a label: "Failed", not a red dot.
- **Links in body text** need an underline, not just a different colour — unless contrast between link and text is 3:1 and hover/focus adds a further change.
- **Charts** need labels or patterns; a legend alone is insufficient when two series are similar in hue.

The test that finds these: view the page in greyscale. Anything that becomes ambiguous is relying on colour alone.

## Dark mode, high contrast mode, and forced colours

Dark mode doubles the palette pairs and therefore the failure surface. Teams routinely ship a dark theme with 3:1 body text because the light theme was tested and the dark one was reviewed visually.

**Windows High Contrast Mode / forced-colours** replaces your colours with the user's. Two rules: do not use background images to convey meaning, and rely on `border`, `outline`, and system colours rather than `box-shadow` and `background-color` for boundaries, because forced-colours removes backgrounds and shadows.

Test it: in Chrome DevTools, emulate `forced-colors: active`. Components that vanish — buttons that were distinguished only by fill, toggles that used colour to show state — are defects.

## Text sizing and reflow

Four related requirements:

**Zoom to 200%** without loss of content or function (1.4.4). Text scales; containers must grow with it.

**Reflow at 320 CSS pixels width** without horizontal scrolling (1.4.10), equivalent to 400% zoom on a 1280px viewport. This is the real test of responsive design, and it is what a low-vision user on a laptop actually experiences.

**Text spacing** overrides (1.4.12): line height 1.5×, letter spacing 0.12em, word spacing 0.16em, paragraph spacing 2em. Nothing may be clipped or lost. Fixed-height buttons and single-line containers with `overflow: hidden` fail here — a common defect in design systems that specify pixel heights for text containers.

**Resize text only** (no full-page zoom) must remain usable.

The practical rule: **never fix the height of a container holding text.** Use `min-height` with padding, and let the text define the box.

## Readability beyond the ratio

Contrast is necessary and not sufficient. Other factors that determine whether text is readable:

- **Line length** 45–75 characters. Full-width text on a 27-inch monitor at 1.5:1... no, at any contrast, is exhausting.
- **Line height** 1.4–1.6 for body text; more for long-form content.
- **Font size** 16px minimum for body text. 14px is common and unkind; 12px is a defect.
- **Paragraph spacing** rather than indents, for scanning.
- **Alignment**: left-aligned. Justified text creates rivers and uneven word spacing, which is specifically hard for dyslexic readers.
- **All-caps** avoided for anything longer than a label; it removes word shape and slows reading.

These are not WCAG failures individually and they are the difference between a page that is technically compliant and one that is comfortable.

## WCAG 1.4.3 and client conversations

When a client's brand colour fails contrast, the conversation is not "your brand is inaccessible". It is:

> The brand orange gives 2.4:1 against white text; the minimum for body text is 4.5:1. Three options: use the darker shade of the same brand orange for text backgrounds (4.6:1), use near-black text on the orange (5.1:1), or restrict the light orange to large decorative areas where the ratio is not required.

Options, measurements, and a recommendation. That framing keeps the brand and fixes the defect, and it is far more likely to be accepted than a policy citation.

## The audit automation

Colour contrast is the most automatable part of accessibility, and the one most worth automating:

- Lint at build time: a tool that parses CSS and component styles, resolves pairs, and fails on ratios below threshold.
- Component tests: render each design-system component in each theme, assert computed contrast.
- Runtime scan in CI on critical pages with axe-core, filtering to colour-contrast and text-spacing rules.

Automation will not catch text over images or meaning conveyed by colour; it will catch the 60% of contrast defects that come from palette mistakes, which is where most of the volume is.

:::practice "Test a palette"
1. List every foreground/background pair in a project: body, muted, link, button, error, success, disabled, placeholder.
2. Compute each ratio. Record pass or fail against 4.5:1 or 3:1.
3. Fix the failures by changing tokens, not individual usages, and re-measure.
4. View the page in greyscale and in forced-colours mode. List what becomes ambiguous.
5. Set zoom to 400% at 1280px wide, and to 200% text-only. Note any clipped or overlapping text.
:::

:::resources
WATCH | Colour contrast, text spacing, and reflow in practice (search: WCAG contrast ratio text spacing reflow testing) | https://www.youtube.com/results?search_query=WCAG+contrast+ratio+text+spacing+reflow+zoom+testing | compute three ratios by hand
READ | the chapter once more after the video | — | find your greyest passing and failing greys
:::

:::checklist
- Every foreground/background pair is measured, and the palette is token-level compliant.
- Colour is never the only channel for state, error, or data series.
- Dark mode and forced-colours were tested, not assumed.
- Text reflows at 320px and survives spacing overrides; no fixed-height text containers.
- Body text is 16px minimum with a 45–75 character measure.
