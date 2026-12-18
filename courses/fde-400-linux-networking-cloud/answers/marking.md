# FDE-400 — Marking guide

**100 marks · pass 70 · two resits allowed**

## Weights

| Section | Marks | What it tests |
|---|---|---|
| A — Concepts | 25 | mechanisms and the reason behind a practice |
| B — Applied | 25 | arithmetic and command output, with units |
| C — Diagnosis | 25 | cause, evidence, fix |
| D — Design | 25 | decisions with alternatives and costs |

## Section A

Five of six, 5 marks each. Award for the mechanism, not the vocabulary. A candidate who names the three layers but cannot say what a command proves scores 2 of 5.

## Section B

One mark per numeric part, and the mark is lost if the unit is missing or the arithmetic is unexplained. In B3 and B5, the reasoning mark is for the *why*: jitter prevents a retry storm; the zero-risk change comes first.

Common errors to mark down, not to fail:

- B1: forgetting the five reserved addresses in a cloud subnet.
- B2: reporting days as a percentage.
- B3: retrying 401 or 404.
- B4: applying the group bits when the uid owns the file.
- B5: adding the three costs but choosing the instance deletion first, which carries risk.

## Section C

5 marks each: 2 for the cause, 2 for the commands, 1 for the fix. A correct cause with no command scores 2. A command that would not distinguish the cause from its alternatives scores 1.

The distinction that separates a pass from a distinction: naming *where* the evidence lives. "Check the logs" scores 1; "read the load balancer access log for the window and compare the idle timeout with the endpoint timing" scores 2.

## Section D

| Part | Marks | Standard |
|---|---|---|
| D1 | 7 | a CIDR plan, a subnet layout with a purpose per subnet, policies per hop, and the zone argument |
| D2 | 6 | three identity types, the secret path, and one refusal with a reason |
| D3 | 6 | compute with a reason, RPO and RTO with a measured drill, four alerts, one runbook |
| D4 | 6 | three written risks, a cost estimate naming the largest line, and a not-yet list with reasons |

A design that ignores the customer's constraints — no infrastructure team, one account, a security review — cannot score above 15 of 25, however elegant it is.

## Pass, merit, distinction

- **Pass (70–79):** all four sections attempted; arithmetic mostly correct; causes identified; design meets the stated requirements.
- **Merit (80–89):** every command proves the claim; the design names alternatives and their costs; the risks are written in the customer's terms.
- **Distinction (90+):** the candidate finds a failure the paper did not name — for example, that the partner API's inbound path needs a public entry point, or that the 30-day recovery window and the cost ceiling are in tension — and resolves it with a decision and a number.

## Resits

Two resits. The second resit is oral: 30 minutes, the same four sections, answered aloud with the marker asking "what would you run next" after each answer. A candidate who cannot name a command under questioning has not done the labs.
