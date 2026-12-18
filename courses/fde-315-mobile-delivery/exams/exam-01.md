# FDE-315 — Mobile Delivery

**Examination paper · 100 marks · 3 hours · closed book**

Answer all four sections. A is concepts, B is tracing, C is diagnosis, D is design. No computer, no notes.

---

## Section A — Concepts (25 marks)

Answer **five** of six. 5 marks each.

**A1.** Give three constraints that make mobile different from web, and one design decision each forces.

**A2.** Why is AsyncStorage the wrong place for an access token, and what replaces it? What else should never be stored there?

**A3.** Explain the outbox pattern. Why is the idempotency key generated on the device, and why must it be reused across retries?

**A4.** A push notification is best-effort. What does that mean for the app's design, and why must push never be the only way to learn about a state change?

**A5.** What does the runtime version protect in an OTA update? Describe the failure it prevents.

**A6.** A screen has loading, empty, error, offline, and success states. Why is "the happy path works" not a test plan, and which two states are most often missing?

---

## Section B — Trace (25 marks)

**B1.** (5 marks) An outbox has three pending items: A (k1), B (k2), C (k3), max attempts 3. `drain` calls `send` in order. Results: A → `retry`, B is never attempted, then the app is killed. On restart, A → `retry`, then A → `retry`, then A → `retry` again with max attempts 3. State the final counts of sent, failed, and pending. Explain why B and C were not attempted.

**B2.** (5 marks) Route each link and state whether it is safe. Links: `myapp://orders/42`, `https://app.example.com/orders/42`, `myapp://settings`, `https://evil.example.net/orders/42`, `myapp://orders` (no id), `myapp://promotions/summer?ref=push`.

**B3.** (5 marks) Variants: 320, 640, 1280, 2000 px wide. A phone is 390 CSS px at DPR 3. Which variant is chosen? A tablet is 1024 CSS px at DPR 2 — which variant? What is the wasted download in the second case if the 2000 px file is 480 KB and the chosen one is 220 KB?

**B4.** (5 marks) Current app version 2.3.1, latest 2.5.0, minimum supported 2.4.0. Classify the update. Then repeat for current 2.4.2, and for current 2.5.0. State the user-visible behaviour for each classification.

**B5.** (5 marks) An image cache has capacity 100 KB. Operations: put a/60, put b/30, get a, put c/50, put d/40. Give the evicted keys at each `put` and the final contents and byte total.

---

## Section C — Diagnosis (25 marks)

For each, state the cause, the user impact, and the fix. 5 marks each.

**C1.** A user creates an order offline, the app retries on reconnect, and the server creates three orders. The outbox key was regenerated on each app launch.

**C2.** After a week, every API call returns 401 and the app shows "Something went wrong". The refresh token is stored in AsyncStorage and the refresh call itself uses the access token.

**C3.** Users on Android report that promotional pushes arrive at 2 a.m. and are not muted by the "Promotions" setting they turned off. The payload sets no channel and uses default importance.

**C4.** A push deep-links to `/orders/42`. Tapping it with the app terminated opens the home screen. Tapping it with the app running opens the order. The link parser rejects the host in the cold-start path.

**C5.** An OTA update is published to the production channel and crashes on launch for users on the previous binary. The update imports a native module added in the new build.

---

## Section D — Design (25 marks)

A field-service client needs an app for technicians who inspect equipment in basements with no signal. They must complete inspections offline, attach photos, sync when they return, and receive assignments by push. About 120 technicians, Android and iOS, with low-end devices. The client's IT team will own the store accounts and build pipeline.

**D1.** (10 marks) Design the offline data model and sync: local tables, the outbox, the idempotency key, the conflict policy for two technicians editing the same inspection, and what the UI shows for each sync state.

**D2.** (8 marks) Design the push and permission flow: when permission is requested, the payload shape, routing, channels, and what happens when push is denied or delayed. Include the fallback path.

**D3.** (7 marks) Design the release and handover: versioning, build profiles, signing ownership, staged rollout, OTA policy, the device matrix, and the three drills the client's team must perform before you leave.

---

*End of paper. Total 100 marks. Pass 70.*
