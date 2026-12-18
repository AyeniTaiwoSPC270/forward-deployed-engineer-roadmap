# Motion, media, and documents

> Animation, video, and PDFs are where accessibility work quietly stops. They are also where the user with the least tolerance is most likely to be.

## Motion

Three separate concerns, often confused:

**Vestibular safety.** Parallax, large-scale movement, zooming, and spinning can cause nausea, dizziness, and migraine. WCAG 2.3.3 requires that motion-triggered interaction can be disabled unless essential. The mechanism:

```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}
```

That global rule is a starting point, not the whole answer: content that depends on animation to be understood (a progress indicator, a state change) needs an equivalent static treatment, not a 0.01ms instant change that hides the information.

**Flashing.** Content that flashes more than three times per second in a significant area fails 2.3.1 and can trigger seizures. This is a hard line, and it is more often crossed by third-party embeds — an animated GIF, a marketing banner — than by deliberate design.

**Distraction.** Auto-playing carousels, looping background video, and animated hero text make reading hard for anyone with attention difficulties. Provide pause, or do not auto-play. WCAG 2.2.2 requires a pause mechanism for any moving content lasting more than five seconds.

Design rule: **animation must earn its place.** It explains a transition, it directs attention once, or it does not exist. A 400 ms fade is usually enough; a spring animation on every hover is decoration that costs some users their afternoon.

## Video and audio

For pre-recorded video with speech, AA requires **captions** (1.2.2) and, if visual information is not described in the audio, **audio description** (1.2.5). For audio-only, a **transcript** (1.2.1).

The practical standard that satisfies most procurement:

- Captions: accurate, synchronised, with speaker identification and meaningful sound cues. Auto-generated captions edited by a human, not published raw — raw ASR on a technical talk produces errors in exactly the terms that matter.
- Transcript: a text version on the page, searchable, with timestamps. This also helps anyone reading in a noisy environment and improves SEO.
- Audio description: where visual information is essential (a chart, a demonstration). A spoken summary in the transcript is often an acceptable substitute if the client accepts it.
- Player: keyboard operable, captions toggleable, no autoplay with sound, no keyboard trap.

For a forward deployed engineer, the common case is a demo recording handed to a client. Caption it. It costs twenty minutes with a good tool and it makes the video usable in an open-plan office, on a train, and by a client's deaf staff member.

## Audio and video that you control

- **Never autoplay with sound.**
- Provide volume control independent of system volume.
- Pause any other media when one starts.
- If the media is essential content, the page must be usable without it.

## PDFs, decks, and documents

The most overlooked artefact in client work. A PDF is a document with its own accessibility model, and a PDF exported from a design tool is usually untagged, unreadable by screen readers, and untestable.

Requirements for an accessible PDF:

1. **Tagged** structure (headings, lists, tables, reading order).
2. **Alternative text** for images.
3. **Correct reading order**, which is not the visual order in most exported layouts.
4. **Language** set in the document properties.
5. **Bookmarks** for documents over about ten pages.
6. **Selectable, real text** — not scanned images.
7. **Contrast and font size** as for the web.

The practical route for most teams: author in HTML, publish as HTML, and produce a PDF as a secondary artefact. When a PDF is the primary deliverable (a report for a board, a signed document), use an authoring tool with export tagging and check it with a screen reader before sending.

A scanned document without OCR is unreadable to anyone using assistive technology, and to anyone searching it later. If a client sends you scanned contracts, OCR them before they enter a workflow.

## Tables

Tables are the most commonly broken structure, on the web and in documents:

- A `<th>` for every header, with `scope="col"` or `scope="row"`.
- `<caption>` describing what the table shows.
- No layout tables; use CSS.
- For complex tables, `headers` and `id` associations, or split the table.
- Never communicate meaning by cell background colour alone.

A data table without header associations is announced as an undifferentiated list of numbers, which is worse than no table.

## Images, icons, and charts

Three categories with different rules:

**Informative images**: `alt` describes the information, not the pixels. "Revenue rose 40% in Q3, then flattened" — not "line chart".

**Decorative images**: `alt=""` and `aria-hidden` for icons. An icon next to the word "Delete" is decorative.

**Functional images**: the `alt` describes the action — a search icon button needs a name like "Search", not "magnifying glass".

**Charts** need a text alternative that conveys the finding, and a data table where feasible. A chart with `alt="chart"` fails; a chart with `alt="conversion by plan: free 2%, pro 6%, enterprise 11%"` passes and is more useful to everyone.

## Auto-playing content and third-party embeds

The riskiest surface in any product, because you did not build it:

- A marketing banner with motion and no pause.
- A chat widget that steals focus on load.
- A video player that autoplays with sound.
- A cookie banner implemented as a focus trap with no Escape.

Test the page with third parties disabled, and with them enabled: the difference is usually the defect list. Where the client owns the third party, document the failure and escalate with the vendor's own accessibility conformance report.

## A media and motion checklist

- `prefers-reduced-motion` respected, with static equivalents where motion carried meaning.
- Nothing flashes more than three times per second.
- No autoplay with sound; all moving content pausable.
- All owned video captioned and transcribed; players keyboard operable.
- PDFs tagged, with reading order, alt text, and language set.
- Tables with captions and scoped headers.
- Every image either has meaningful alt text or is explicitly decorative.

:::practice "Make one artefact accessible end to end"
1. Take a recording or a PDF you delivered to a client recently.
2. For the recording: add captions and a timestamped transcript, then test the player with the keyboard.
3. For the PDF: check whether it is tagged (in Acrobat, "Accessibility Check"), fix reading order and alt text, and set the language.
4. Add `prefers-reduced-motion` handling to one animated component, with a static equivalent for the meaning.
5. Test one page with a third-party embed blocked and enabled, and list the differences.
:::

:::resources
WATCH | Reduced motion, captions, and accessible documents (search: prefers-reduced-motion captions accessible PDF) | https://www.youtube.com/results?search_query=prefers-reduced-motion+captions+accessible+PDF+screen+reader | add the reduced-motion rule to a real project
READ | the chapter once more after the video | — | find the untagged PDF you sent a client
:::

:::checklist
- Reduced motion is respected, with meaning preserved statically.
- Nothing flashes; moving content can be paused.
- Owned video has edited captions and a transcript; players are keyboard operable.
- PDFs are tagged, ordered, alt-texted, and language-set before sending.
- Third-party embeds are tested rather than assumed.
