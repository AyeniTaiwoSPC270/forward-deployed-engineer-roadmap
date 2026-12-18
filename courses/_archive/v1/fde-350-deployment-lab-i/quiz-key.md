# FDE-350 · Answer Key

## `Q1` (8 × 1.25)

1. Who looks at it and when; what decision it supports; what data exists and how fresh it must be. (Any three that would change the design.)
2. (a) Say what it costs and what it displaces; (b) offer the trade explicitly — this instead of that, same deadline; (c) get the answer in writing. Anything else is either silent scope creep or a unilateral refusal.
3. Runbook, access notes, known issues, next steps, and how to verify it's healthy. Complete = someone else reaches a working state using only the document.
4. Vendor the wheels/images and ship them; or build on the target host from a local mirror. Risks: a large/vulnerable payload; or build-time failures and slow rebuilds with no internet.
5. Flag (or quarantine) and state the impact: dropping loses rows, filling invents data. Defensible = the decision is documented, reversible, and quantified (how many rows affected).
6. An assumption is a decision you made without evidence; an unknown is a gap you have not closed. Both encode risk — and writing them lets the customer correct you cheaply.
7. A recorded fallback demo, plus a local snapshot of the data. The prevention wasn't avoiding failure; it was having a path that works when it fails.
8. Good: delivered the full scope against real constraints. Differently: I'd have frozen testing time earlier instead of testing at the end.

**Total 10.** Below 7 → redo `A1` before week 75.
