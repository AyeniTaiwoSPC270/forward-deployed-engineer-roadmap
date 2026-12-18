# Lab 2 — A truth-table engine and a contradiction finder

**4 hours · 33 hidden tests · pass 70**

## Goal

Build `logic.py`: a propositional-logic evaluator with its own parser, which prints truth tables, evaluates an expression under an assignment, decides satisfiability by enumeration, classifies a formula as tautology, contradiction or contingency, and checks whether two formulas are equivalent.

The parser is the real work. There is no `eval` of the customer's string, and no `ast.literal_eval` trick: you tokenise, parse by precedence, and evaluate the tree. That is how you would build a rules engine for a client whose "if urgent or over 10k" requirement needs to be checkable.

## Required interface

```
python logic.py <op> <input.json>
```

Input object: `{"variables": ["p","q"], "expr": "p -> q"}`. For `eval`, add `"assignment": {"p": true, "q": false}`. For `equivalent`, add `"expr2": "not q -> not p"`.

Grammar, in increasing precedence: `<->`, `->` (right-associative), `or`, `and`, `not`, atoms and parentheses. Variables match `[A-Za-z_][A-Za-z0-9_]*` and must be declared. `not` may be stacked.

| `op` | Output |
|---|---|
| `table` | `{"variables":[…],"rows":[{"p":true,"q":false,"value":…},…]}` — 2ⁿ rows, `False` before `True` |
| `eval` | `{"value": true|false}` |
| `sat` | `{"satisfiable":bool,"model":{…}|null}` — first model in enumeration order |
| `classify` | `{"kind":"tautology"|"contradiction"|"contingency","counterexample":{…}|null}` |
| `equivalent` | `{"equivalent":bool,"counterexample":{…}|null}` |

**One JSON object on stdout per run.**

## Rules

- Standard library only.
- Row order: `itertools.product([False, True], repeat=n)` with variables in declared order. That is the only order accepted.
- `eval` requires exactly the declared variables bound, all booleans; extra or missing keys are input errors.
- Exit codes: `0` ok, `64` usage, `65` bad input or unparseable expression, `70` unknown operation.
- The `->` table must be material implication: false premise gives true. `p <-> q` is equality.

## Errors

| Condition | Exit |
|---|---|
| no arguments, missing file | 64 |
| invalid JSON, missing key, empty/duplicate `variables`, undeclared variable, parse error, bad `assignment`, missing `expr2` | 65 |
| unknown `op` | 70 |

Parse errors must name the position or the offending token — `expected ')' , found 'and'` is the standard.

## Acceptance criteria

1. The implication and biconditional tables are material, not "if and only if" in the colloquial sense.
2. Precedence is exact: `not p and q` is `(not p) and q`; `p -> q -> r` is `p -> (q -> r)`.
3. `sat` returns a model that genuinely satisfies the formula, and `null` only when none exists.
4. `classify` distinguishes all three kinds, with a counterexample for non-tautologies.
5. `equivalent` agrees with the truth-table definition on all four classic pairs (contrapositive, converse, De Morgan, implication rewrite).
6. Every exit code is exact, and stdout is empty on error.

## How it is marked

| Criterion | Marks |
|---|---|
| truth tables and precedence (11 tests) | 30 |
| eval, including vacuous truth and bad assignments (5 tests) | 15 |
| satisfiability with a verified model (4 tests) | 20 |
| classify and equivalence, including the converse trap (7 tests) | 25 |
| errors and exit codes (6 tests) | 10 |

## Hint ladder

1. **Tokenise first.** `re.finditer` over `(<->|->|\(|\)|[A-Za-z_]\w*)` plus `\s*`, then check nothing is left over. Most "cannot parse" bugs are a tokeniser that silently skips a character.
2. **Recursive descent.** One method per precedence level, each calling the next; `biconditional → implication → disjunction → conjunction → negation → atom`. Do not try to parse with a single loop and a stack.
3. **Right associativity.** `a -> b -> c` means `a -> (b -> c)`: recurse on the right instead of looping.
4. **Evaluation.** A tuple per node (`("imp", left, right)`) is enough; there is no need for a class hierarchy.
5. **Enumeration order.** `product([False, True], repeat=n)` gives the table order the tests expect; `product([True, False])` reverses it and fails.
6. **Undeclared variables.** Check at parse time against the declared set, not at evaluation time, or you will report success and produce `KeyError` later.

## Fixtures

```
fixtures/implication.json    p -> q
fixtures/tautology.json      (p and q) -> (p or q)
fixtures/contradiction.json  p and not p
fixtures/assignment.json     (p or q) and (p -> q)
```

## Professional detail

Two habits from this lab transfer directly. First, **errors with positions**: a rule that a customer typed and that does not parse is a support conversation, and `unexpected token 'and' at column 12` ends it faster than `KeyError`. Second, **the model is the artefact**: when a specification is satisfiable, the assignment is a test case; when it is not, the contradiction is the report. That is why `sat` returns the model rather than just a boolean, and it is the shape of every configuration checker you will write.
