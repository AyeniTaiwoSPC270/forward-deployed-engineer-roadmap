# Systems, rank, and inverses

> Most applied linear algebra is one question: does this system have a solution, and is it the only one?

## The system

A x = b: A is m × n, x ∈ ℝⁿ, b ∈ ℝᵐ. Three cases:

- **No solution**: b is not in the column space of A. The system is inconsistent.
- **Exactly one solution**: A has full column rank (n independent columns) and b is in the column space.
- **Infinitely many**: the columns are dependent, so there is a non-trivial null space; any solution plus a null-space vector is another solution.

For a square n × n system, "exactly one solution for every b" is equivalent to det A ≠ 0, full rank, and invertibility.

## Gaussian elimination

The algorithm is the one you learned at school, done systematically:

1. Write the augmented matrix [A | b].
2. Use row operations to reach row echelon form: swap rows, add a multiple of one row to another, scale a row.
3. Back-substitute.

Row operations do not change the solution set. That is the whole justification, and it is why elimination is the right way to think about solving systems: you are simplifying the problem without changing its answer.

```
[ 2  1 | 5 ]      [ 1  0 | 2 ]
[ 1 -1 | 1 ]  ->  [ 0  1 | 1 ]
```

x = 2, y = 1. Check: 2(2) + 1 = 5, 2 − 1 = 1.

If a row becomes [0 0 … 0 | c] with c ≠ 0, the system is inconsistent. If it becomes all zeros, there is a free variable and infinitely many solutions.

## Rank and the four subspaces

For an m × n matrix:

- **Column space** C(A) ⊆ ℝᵐ: all possible outputs Ax. Dimension = rank r.
- **Null space** N(A) ⊆ ℝⁿ: all x with Ax = 0. Dimension = n − r.
- **Row space** C(Aᵀ) ⊆ ℝⁿ: dimension r.
- **Left null space** N(Aᵀ) ⊆ ℝᵐ: dimension m − r.

The rank–nullity theorem says dim N(A) + rank = n. In words: every input dimension either contributes to the output or is annihilated.

A x = b has a solution exactly when b ∈ C(A). It is unique exactly when N(A) = {0}.

## Determinant

For a square matrix, det A is the factor by which volumes scale under the transformation, with sign indicating orientation.

- det = 0: the transformation flattens space; not invertible.
- |det| > 1: volumes expand; < 1: they shrink.
- det(AB) = det A det B.

For a 2 × 2, det = ad − bc. For a 3 × 3, expand along a row or use the rule of Sarrus. In code, use a library; the determinant is a diagnostic, not a computation you should hand-roll.

## Conditioning

A system can be solvable and still untrustworthy. The condition number κ(A) = ‖A‖ ‖A⁻¹‖ measures how much relative error in b can be amplified in x.

- κ ≈ 1: well-conditioned; small input error, small output error.
- κ = 10⁶: six digits of input precision can be lost. With float64, that is most of your precision.
- κ = ∞: singular.

Near-singular systems arise constantly in practice: highly correlated features, nearly duplicate rows, features measured on wildly different scales. The fix is rarely "more precision"; it is better features, regularisation, or a different formulation.

:::box note "Ill-conditioned is not the same as wrong"

A well-conditioned model can be wrong because the assumptions are wrong. An ill-conditioned model can be right in exact arithmetic and useless in floating point. Both are failures, and they need different fixes.

:::

## Least squares is the inconsistent case, handled

When A x = b has no solution — more equations than unknowns, noise — we look for x minimising ‖Ax − b‖². That is Chapter 11. The geometry: project b onto the column space of A; the residual is orthogonal to every column, which gives the normal equations AᵀA x = Aᵀb.

The rank of A determines whether that solution is unique. If columns are dependent, AᵀA is singular, and there are infinitely many minimisers — which is exactly why regularisation (adding λI) is used.

:::practice
Solve by hand: 2x + y = 4, 4x + 2y = 8. How many solutions? Then change the right-hand side to 9 and solve again. What changed: rank, consistency, or both?
:::

:::resources
WATCH | Systems, rank, and inverses — lecture (search: mathematics for machine learning) | https://www.youtube.com/results?search_query=mathematics+for+machine+learning+systems+rank+inverses | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I can classify a system as none, one, or infinite solutions.
- I can do Gaussian elimination on a 3 × 3 system without errors.
- I know rank = number of independent columns, and rank–nullity.
- I know det = 0 means information is lost.
- I check conditioning before trusting a fitted model.
:::
