# Logic, quantifiers, and the negation of a requirement

> "Only admins can delete" and "admins can delete" differ by one word and one direction of implication. Most security bugs live in that direction.

Sets describe collections; logic describes statements about them. A **proposition** is a claim that is either true or false: "the invoice is urgent", "x > 10", "the user is a manager". Connectives build bigger claims, and the truth table is the complete semantics — for two propositions there are four cases, and for each connective you can write down the answer for all four.

## The connectives, and the one that trips everyone

| p | q | p ∧ q | p ∨ q | ¬p | p → q | p ↔ q |
|---|---|---|---|---|---|---|
| T | T | T | T | F | T | T |
| T | F | F | T | F | **F** | F |
| F | T | F | T | T | **T** | F |
| F | F | F | F | T | **T** | T |

Two rows are counter-intuitive and both matter:

- `p → q` ("if p then q") is **true when p is false**, regardless of q. "If the request is authenticated, it is allowed" is not violated by an anonymous request being rejected — the implication says nothing about that case. This is **vacuous truth**, and it is why an access rule written as an implication silently allows everything for users who do not satisfy the premise.
- `p → q` is equivalent to `¬p ∨ q`. That equivalence is the single most useful rewriting rule in requirements work: it turns "if admin then allowed" into "not admin or allowed", which is directly implementable and immediately reveals the hole.

`p ↔ q` is "if and only if", and it is what you mean when a condition is *required*: "the invoice is payable iff it is approved". Both directions, or nothing.

## Quantifiers

`∀x ∈ S, P(x)` means every member of S satisfies P. `∃x ∈ S, P(x)` means at least one does. The empty set makes the first vacuously true and the second false, which is why "all deleted users have a valid email" is true when there are no deleted users, and why a report saying "no violations found" must distinguish "checked, none" from "checked nothing".

Negating a quantified statement flips the quantifier and negates the body:

```
¬(∀x, P(x))  ≡  ∃x, ¬P(x)
¬(∃x, P(x))  ≡  ∀x, ¬P(x)
```

That is the whole of it, and yet the bug is always the same shape: someone negates the body and forgets to flip the quantifier. "Every invoice has an approver" negated is not "every invoice has no approver"; it is "some invoice has no approver".

Negation also pushes through connectives by De Morgan: `¬(p ∧ q) = ¬p ∨ ¬q` and `¬(p ∨ q) = ¬p ∧ ¬q`. Combine with the implication rewrite and you can mechanically negate any requirement, which is the single most valuable skill in this chapter.

## Worked example: negating a real requirement

Requirement: *"Every user in the EU whose account is active must have accepted the current terms, or be an admin."*

Write it:

```
∀u : u ∈ EU ∧ active(u) → (accepted(u, current) ∨ admin(u))
```

Negate it:

```
∃u : u ∈ EU ∧ active(u) ∧ ¬accepted(u, current) ∧ ¬admin(u)
```

The negation is a query. It is also the test — "find one such user" is an executable counterexample — and it is the alert you would put in production. Note what the negation is not: it is not "every EU user has not accepted", and it is not restricted to inactive users. Each of those is a real bug someone has shipped.

:::box "Implication vs. equivalence, in a rule"
"The invoice is payable if approved" allows a payable invoice that was never approved (vacuously). "The invoice is payable only if approved" allows an approved invoice that is not payable, but forbids payable-without-approval. "Payable iff approved" is usually what the customer meant, and it is the one you should ask about before building.
:::

## Satisfiability, and why a requirements meeting needs it

A set of statements is **satisfiable** if there is at least one assignment of truth values making them all true. Two requirements with no common solution are an inconsistent specification, and finding that out on paper is worth a week.

```python
from itertools import product

def satisfiable(clauses, variables):
    """clauses: list of callables taking a dict of assignments. Brute force."""
    for values in product([False, True], repeat=len(variables)):
        model = dict(zip(variables, values))
        if all(clause(model) for clause in clauses):
            return model
    return None
```

Brute force is `2^n` and fine up to about twenty variables; that is lab 2, and the honest framing is that you are not implementing a SAT solver, you are implementing the thing that tells you when to stop arguing and enumerate.

A useful pattern: encode the constraints, ask whether a model exists, and if one does, look at it. The model is an example — a test case, a config, a schedule — and examples settle meetings faster than arguments. If no model exists, the specification is contradictory, and you can point at the pair of clauses.

## Tautologies, contradictions and the middle

- A **tautology** is true under every assignment: `p ∨ ¬p`, `p → (p ∨ q)`.
- A **contradiction** is false under every assignment: `p ∧ ¬p`.
- A **contingency** depends on the assignment, which is most statements, including every interesting requirement.

For code, the useful special case is the **guard**: `if not (a and b)` should be reviewable as `if not a or not b`. When you rewrite conditions in this way you are doing logic, and when a test suite enumerates all four rows of a two-variable condition you are doing truth tables. Both are cheaper than a production incident.

:::practice "Negate, then test"
1. Negate, mechanically and with the quantifier flipped: "Every payment over 10,000 has two approvers and is not pending." Then write the negation as a SQL `SELECT` that would find a violation.
2. Show with a truth table that `p → q` and `¬q → ¬p` are equivalent (contrapositive), and that `q → p` is not.
3. Encode three requirements from a real ticket as clauses over five booleans and check satisfiability with the `satisfiable` function above. If no model exists, name the two clauses that conflict.
4. Rewrite `if not (user.active and user.paid)` three ways, and say which one you would rather review.
5. A test suite covers `(p, q) ∈ {(T,T), (T,F), (F,T)}`. Which connective's behaviour does it fail to test, and what bug would that hide?
:::

The takeaway is a reflex: when someone says "not all users can do X", write down what that means before you agree with it. Half the time it means "some users cannot", and the other half it means "no user can", and the difference is an authorisation model.

:::resources
WATCH | Logic, quantifiers, and the negation of a requirement — lecture (search: mathematics for computer science) | https://www.youtube.com/results?search_query=mathematics+for+computer+science+logic+quantifiers+negation+requirement | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::
