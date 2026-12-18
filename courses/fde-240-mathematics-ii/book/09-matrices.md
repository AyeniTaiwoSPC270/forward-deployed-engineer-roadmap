# Matrices as transformations

> A matrix is not a table of numbers. It is a function that moves vectors, and the table is just how the function is written down.

## Shapes and products

An m × n matrix has m rows and n columns. It maps ℝⁿ to ℝᵐ. Multiplication A B is defined when A is m × k and B is k × n, and the result is m × n:

(AB)ᵢⱼ = Σₗ Aᵢₗ Bₗⱼ.

The inner dimensions must match; the outer dimensions give the result. This is not a convention to memorise, it is what composition of functions requires: B maps ℝⁿ → ℝᵏ, A maps ℝᵏ → ℝᵐ.

Matrix multiplication is associative — A(BC) = (AB)C — but not commutative: AB ≠ BA in general. The order matters because the transformations do: rotate then scale is not scale then rotate.

## A matrix as a transformation

The columns of A are where the basis vectors go. For A = [[2, 1], [0, 3]]:

- e₁ = (1, 0) maps to (2, 0) — the first column.
- e₂ = (0, 1) maps to (1, 3) — the second column.

Every vector is a combination of basis vectors, so once you know where the basis goes, you know where everything goes. This is the single most useful way to read a matrix.

Common transformations in 2-D:

| Matrix | Effect |
|---|---|
| [[1, 0], [0, 1]] | identity |
| [[2, 0], [0, 2]] | scale by 2 |
| [[0, −1], [1, 0]] | rotate 90° counter-clockwise |
| [[1, 1], [0, 1]] | shear |
| [[1, 0], [0, −1]] | reflect across the x-axis |

## Transpose and symmetry

(Aᵀ)ᵢⱼ = Aⱼᵢ: rows become columns. Properties:

- (AB)ᵀ = Bᵀ Aᵀ — the order reverses.
- (Aᵀ)ᵀ = A.
- x · (Ay) = (Aᵀx) · y.

A symmetric matrix satisfies A = Aᵀ. Covariance matrices, correlation matrices, and Gram matrices are symmetric, which is why they have real eigenvalues and orthogonal eigenvectors (Chapter 12) — a fact that makes PCA work.

## Identity and inverse

The identity I has ones on the diagonal and zeros elsewhere: AI = IA = A.

The inverse A⁻¹ satisfies A⁻¹A = AA⁻¹ = I. It exists only for square matrices with non-zero determinant. For 2 × 2:

A = [[a, b], [c, d]], det A = ad − bc,

A⁻¹ = (1/det A) [[d, −b], [−c, a]].

If det A = 0, the transformation collapses at least one dimension — it is not invertible, information is lost, and no inverse can recover it.

:::box warn "Never invert a matrix to solve a system"

Computing A⁻¹ and multiplying by b is slower and less numerically stable than solving Ax = b directly. In code, use a solve routine (or least squares for rectangular systems). The inverse is a concept for proofs, not a computational recipe.

:::

## Rank, in one paragraph

The rank of A is the dimension of its output: the number of linearly independent columns (equivalently, rows). A 3 × 3 matrix of rank 2 maps 3-D space onto a plane — it loses a dimension. Rank is the precise statement of "this system has redundant information", and it determines whether a system has zero, one, or infinitely many solutions (Chapter 10).

## Matrices in code

The most common performance bug in numerical code is doing in a Python loop what a matrix product does in one call. A batch of 1,000 predictions with 20 features is a 1,000 × 20 matrix times a 20 × 1 vector; written as a loop it is 1,000 Python iterations, written as a product it is one optimised kernel.

Shapes are the type system of this world. When something breaks, print the shapes before you print the values.

:::practice
Write down the 2-D matrix for a 45° rotation and multiply it by (1, 0) by hand. Then apply it twice and verify you get a 90° rotation. Check both with a short Python script using lists.
:::

:::resources
WATCH | Matrices as transformations — lecture (search: mathematics for machine learning) | https://www.youtube.com/results?search_query=mathematics+for+machine+learning+matrices+transformations | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I can multiply two small matrices by hand.
- I can read a matrix as "where the basis vectors go".
- I know why AB ≠ BA.
- I can invert a 2 × 2 matrix and say when it is impossible.
- I solve systems with a solver, not with an explicit inverse.
:::
