# Web Fundamentals: HTML, CSS, JavaScript
!!! title

---

# Part One
!!! section The pipeline

---

# The browser is a pipeline
- Parse → tree; cascade → computed style; layout → boxes; paint → pixels
- Every bug lives in one stage
- "It looks wrong" → name the stage
- Six weeks, one stage at a time
> note: Draw the pipeline on the board before the first lab. Ask where each of the four classic bugs belongs. The point is that none of them is "the browser being weird".

---

# HTML is a contract
- Elements carry meaning, not appearance
- A button is focusable and announces itself; a div does not
- One h1, a main, a lang, a title
- The DOM is what the parser produced, not what you wrote
> note: Show a page with `<div onclick>` and one with a button, tab through both. The room sees the difference in ten seconds.

---

# Part Two
!!! section Measurement

---

# Specificity is a tuple
- (ids, classes, types), compared lexicographically
- `#nav .item a:hover` → (1, 2, 1)
- Inline beats author; `!important` beats inline
- Ties go to the later rule
> note: Do one example on the board, then have them do three. The common error is counting `:hover` as an element; it is a class-level selector.

---

# The box model is arithmetic
- content-box: width is content; padding and border add outside
- border-box: width is everything but the margin
- 300 + 48 + 4 = 352 visible; 372 occupied
- `width: 100%` plus padding overflows by the padding
> note: This one slide prevents most "mystery overflow" tickets in a junior's first year. Make them compute 372 themselves before showing it.

---

# Margins collapse
- Adjacent vertical margins merge to the larger
- Negative margins: both negative → more negative; mixed → sum
- Horizontal margins never collapse
- Parent and first child can collapse too
> note: The 16/24 = 24 example lands. Then ask why padding-top: 1px on a wrapper is a known trick — because it blocks collapsing.

---

# Flex is distribution
- Free space = container − gaps − bases
- Grow and shrink share it by weight
- Items refuse to shrink below min-content unless `min-width: 0`
- `flex: 1` is `1 1 0%`; `flex: auto` is `1 1 auto`
> note: The one-line fix for horizontal scroll on mobile is `min-width: 0`. Say it twice; it will be the most reused fact of the term.

---

# Part Three
!!! section Behaviour and delivery

---

# Events have three phases
- Capture down, target, bubble up
- `stopPropagation` stops the journey, not the node
- `stopImmediatePropagation` stops the node too
- Delegation: one listener on a container, `closest` on the target
> note: The modal that closes twice is almost always a duplicated listener. Draw the three phases once, then never again.

---

# Cached is four states
- Fresh: no request
- Stale with a validator: 304, reuse the body
- Stale without: full fetch
- `no-store`: no bytes kept
> note: `no-cache` does not mean "do not cache". Have them say the sentence out loud; it is the most misread header in the industry.

---

# Accessibility is mechanical first
- alt, label, lang, title, one main, one h1
- Contrast 4.5:1 normal, 3:1 large
- `#767676` on white is 4.54
- Then the keyboard and the screen reader
> note: Run the audit tool on a real page from a company they admire. There will be issues. The lesson is that the mechanical part is cheap and still missed.

---

# Performance is a budget
- LCP: the largest thing in the viewport, visible
- Render-blocking CSS and synchronous scripts cost the most
- Images: right size, right format, dimensions set
- Measure on a throttled phone, not your laptop
> note: 4.8s to 2.4s is usually three changes, not thirty. Ask what they would do first and why.

---

# Part Four
!!! section The labs

---

# Eight tools, one pipeline
- Render, box, cascade, select
- Flex, events, cache, audit
- Each is a CLI with a JSON contract
- Exit 64 usage, 65 input, 70 selector or operation
> note: The exit codes are the habit: a tool that fails loudly is a tool a team can run in CI.

---

# Tests are the contract
- Read `lab.md`, not `tests/`, until you can name the failing criterion
- Output values and exit codes are marked; code shape is not
- Exact strings: `amount-usd`, `[1,1,0]`, 4.54
- "Roughly right" is the bug class
> note: Explain why the tests pin strings: a JSON contract that drifts silently is worse than a crash.

---

# The cascade lab is the interview question
- Given rules, an element and an inline style: what wins?
- Tier, then specificity, then order
- Properties resolve independently
- Report the winner's specificity, not its value alone
> note: This is a real interview question at several companies. Being able to write the resolver is the difference between reciting and knowing.

---

# The audit lab is the CI gate
- Ten rules, plus the contrast formula
- `aria-label` and `for` both count as a label
- `type="hidden"` is exempt
- Sort the issues; a stable report is a usable one
> note: Connect it to the public artefact: they will run this on their own page before submitting it.

---

# What the exam asks
- A tuple, a width, a gap, a ratio — exact numbers
- Three diagnoses: overflow, min-width, duplicate listener
- Write the contrast function and a delegated handler
- Judgement: what to fix first, what to measure
> note: Section E separates people who can list fixes from people who can order them by impact. Both matter; the second is the job.

---

# What "done" looks like
- A page you built, that passes your own audit
- Eight tools you can explain without notes
- The vocabulary to name the stage a bug is in
- The habit of measuring before and after
> note: Close on the public artefact: one page, published, with the audit output in the README. That is the thing they show in an interview.

---

# Next: TypeScript in Depth
- Types are specifications the compiler checks
- The same contracts, now enforced
- Your eight tools become typed modules
- Bring the audit tool; it gets a CLI and tests
> note: Hand off to FDE-205 with the promise that the tools they wrote get stricter, not replaced.
