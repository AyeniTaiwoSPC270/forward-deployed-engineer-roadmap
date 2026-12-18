# FDE-310 — Accessibility and Performance

**Examination paper · 100 marks · 3 hours · closed book**

Answer all four sections. A is concepts, B is computation, C is diagnosis, D is an audit and fix plan. No computer, no notes. A basic calculator is allowed.

---

## Section A — Concepts (25 marks)

Answer **five** of six. 5 marks each.

**A1.** Name the four WCAG principles and give one testable success criterion under each.

**A2.** Why is a `<div onclick>` not a button, even if it looks and behaves like one with a mouse? Name three things the native `<button>` provides.

**A3.** What is a visible focus indicator for, and what is wrong with `outline: none`? What does `:focus-visible` change?

**A4.** "Colour must not be the only means of conveying information." Give two interface examples where colour alone fails, and the structural fix for each.

**A5.** Define LCP, INP, and CLS in one sentence each, and state the "good" threshold for each.

**A6.** Explain the difference between `max-age`, `s-maxage`, `no-cache`, and `no-store`. Which one would you use for a fingerprinted JavaScript bundle, and which for a personalised account page?

---

## Section B — Computation (25 marks)

**B1.** (5 marks) Compute the contrast ratio of `#767676` on `#ffffff` to two decimal places, and state whether it passes WCAG AA for normal text. Then do the same for `#999999` on white. Show the luminance values you used.

**B2.** (5 marks) List five distinct defects in this markup, using the audit's vocabulary:

```html
<h2>Checkout</h2>
<h4>Delivery</h4>
<img src="truck.png">
<input id="postcode" placeholder="Postcode">
<button><svg>...</svg></button>
<div onclick="submitOrder()">Place order</div>
```

**B3.** (5 marks) LCP samples in milliseconds: 1800, 2100, 2400, 2600, 2900, 3100, 3400, 5200. Compute p75 and p95 using nearest rank, rate each against the LCP thresholds, and state the overall LCP rating.

**B4.** (5 marks) Classify each response for a shared CDN cache. State cacheable or not, the freshness lifetime, and one risk.

| Header | Response |
|---|---|
| `public, max-age=3600, immutable` | `app.3f9c2a.js` |
| `no-store` | account statement PDF |
| `private, max-age=60` | user profile JSON |
| `public, s-maxage=300, max-age=30` | product price JSON |
| `public, max-age=600, stale-while-revalidate=60` | category image |

**B5.** (5 marks) A page reports LCP 2.8 s, INP 340 ms, CLS 0.18 at p75. Rate each metric and the overall experience. Name the single change you would make first, and the metric it improves. Justify the choice with the thresholds.

---

## Section C — Diagnosis (25 marks)

For each, state the cause, the user impact, and the fix. 5 marks each.

**C1.** A custom dropdown opens on click, has no keyboard handler, and closes when focus leaves. Keyboard users cannot select an option.

**C2.** A form marks invalid fields with a red border only. A screen-reader user submits, hears nothing, and submits again. The form has no error summary.

**C3.** A page scores 98 on Lighthouse performance, but field data shows LCP 4.6 s on mobile. The team says "the audit is green, so it is fast".

**C4.** A CDN serves one customer's account summary to another. The response header is `Cache-Control: public, max-age=300` and the cache key is the URL only.

**C5.** A checkout page lazy-loads its hero image, sets no width/height, and shifts 0.28 CLS when the image arrives. Conversion drops on mobile.

---

## Section D — Audit and fix plan (25 marks)

A client's checkout page has these known facts: multiple h1s, the primary button is a div with a click handler, the card-number field has a placeholder but no label, error text is red and appears below the field without `aria-describedby`, the page ships 480 KB of JavaScript, LCP at p75 is 4.2 s on mobile, CLS is 0.22, and product images are served at 2000 px wide.

**D1.** (10 marks) Produce a prioritised fix plan. For each fix: the WCAG criterion or metric, the user impact, the change, and the acceptance test that proves it. Order by risk, not by effort.

**D2.** (8 marks) Design the manual verification: the keyboard walkthrough, the screen-reader script, the zoom and reduced-motion checks, and the throttled-device measurement. Name what you would record for each.

**D3.** (7 marks) Set the performance budget and the delivery policy: the metrics and thresholds you would enforce in CI, the image and font strategy, the cache headers for HTML, fingerprinted assets, and API responses, and the one trade-off you would tell the client about.

---

*End of paper. Total 100 marks. Pass 70.*
