# FDE-140 · Answer Key

## `Q1` (20)

Award marks for structure and specificity; a grammatically perfect but vague answer scores 1.

1. "Edit the configuration file before you start the application." — must be active, ≤20 words, same meaning.
2. Steps to reproduce · what happened · what was expected · environment (version, OS, config).
3. It hides the decision. Replace with the exact config block, the file path, and the reload command.
4. README: a newcomer, once, before using it. Runbook: on-call, during an incident, under time pressure. Changelog: users/upgraders, at release time, to see what changed.
5. Symptom → cause → fix. Example: "`Connection refused` → the service is not listening on that port → check `ss -ltnp` and start the unit."
6. Separation forces you to state the expectation, which is the actual bug: the gap between the two *is* the defect. Mixed together, the reader cannot tell what you assumed.
7. "Not yet — I've confirmed X and I'm checking Y. Next update at 15:30." Must include a time.
8. "Obviously" implies the reader is stupid; "just" implies the task is trivial, which it isn't if they're stuck. Remove both.
9. Any two: internal IPs/hostnames, secrets/tokens, internal ticket IDs, profanity about colleagues, jargon the audience can't resolve. Reason: security, or comprehension.
10. To define terms the audience cannot be assumed to know. Test: would a competent outsider stop reading to look it up? If yes, define it once.
11. It tells the user nothing and breaks the contract of a changelog. Should be entries grouped as Added / Changed / Fixed / Removed, each naming the user-visible effect.
12. Order: impact → cause → new date → what changed → apology. Impact first because that's what the reader needs; the apology last because it must not substitute for the facts. (Cause-first is defensible if you justify it — but impact-first is the answer that respects the reader.)

**Total 20.** Below 14 → rewrite `A1` after reading the key.
