# Vectors, matrices, and what they transform

> A matrix is not a table of numbers. It is a function that moves space, and almost every useful fact about it follows from that sentence.

## Two readings of a vector

A vector of n numbers is either **a point** in n-dimensional space or **a direction with a length**. Both readings are correct, and switching between them is the skill.

```python
v = [3, 4]
# point: three right, four up
# direction: length 5, angle ~53 degrees
```

The length is the Euclidean norm, `sqrt(3² + 4²) = 5`. The direction is the vector divided by its length, the unit vector. In code:

```python
import math
def norm(v):    return math.sqrt(sum(x*x for x in v))
def unit(v):
    n = norm(v)
    return [x / n for x in v]
```

## The dot product, and the one formula to remember

The dot product of two vectors is the sum of elementwise products:

```
a · b = Σ aᵢbᵢ = |a| |b| cos θ
```

That identity is the most useful line in applied mathematics. It says the dot product measures **alignment**. Positive means the same general direction, zero means perpendicular, negative means opposed. Divide by the lengths and you have cosine similarity, which is how embeddings, recommenders and search rank things.

Two consequences you will use constantly. **Projection**: the component of `a` along `b` is `(a·b / |b|²) b`. **Distance**: `|a − b|² = (a−b)·(a−b)`, which is why squared Euclidean distance is a single dot product and why vectorised code is fast.

In Python, without numpy, loops; with numpy, one call, and the difference is a factor of a hundred:

```python
import numpy as np
a, b = np.array([1, 2, 3]), np.array([4, 5, 6])
a @ b          # 32
np.linalg.norm(a)
```

## Matrices as transformations

Multiply a matrix by a vector and you get a vector. That is a function from space to space:

```python
import numpy as np
A = np.array([[2, 0], [0, 1]])   # stretch x by 2
A @ np.array([1, 1])             # [2, 1]
```

Every matrix is a transformation with three questions worth asking. **What does it do to the basis vectors?** The columns are the images of the unit vectors, which is why you can read a matrix's effect off its columns. **Does it preserve dimension?** A 2×2 maps a plane to a plane, but it may collapse it to a line. **Can it be undone?** Only if it does not collapse anything.

Matrix multiplication is composition: `(AB)x = A(Bx)`, apply B then A. That is why the order matters and why matrices generally do not commute. A rotation followed by a reflection is not the same as the reflection followed by the rotation, and you can see it with two pieces of paper.

## Rank, independence, and the collapse

The **rank** of a matrix is the dimension of the space its output occupies. Rank 2 for a 2×2 means it maps the plane to the plane; rank 1 means everything lands on a line; rank 0 means everything lands on the origin.

Vectors are **linearly independent** if none is a combination of the others. A set of n independent vectors in n dimensions forms a basis: every point can be written uniquely as a combination of them.

This is not abstract. In data, **rank deficiency means redundancy**. If one feature is a linear combination of others — total spend = sum of category spends — the design matrix is rank deficient, and regression coefficients become unstable or undefined. The practical fix is to drop a column, not to buy a bigger computer. Recognising collinearity as a rank problem is the difference between a model that converges and one that produces wild coefficients.

## Eigenvectors, in one paragraph each

An eigenvector of A is a direction that A does not rotate, only scales: `Av = λv`. The scale factor λ is the eigenvalue.

Why care: repeated application of A stretches along its eigenvectors, so the largest eigenvalue (in magnitude) dominates the long-run behaviour. That is why power iteration finds it, why PageRank is an eigenvector problem, why stability analysis of a recurrence looks at eigenvalues, and why PCA is the eigendecomposition of a covariance matrix — the directions of greatest variance are the eigenvectors, and the eigenvalues say how much.

You will rarely compute one by hand. You will often need to know that a matrix with an eigenvalue greater than 1 in magnitude amplifies, and one with eigenvalues inside the unit circle damps. That single fact explains a class of exploding-gradient and runaway-feedback bugs.

## The operations that matter in practice

| Operation | Cost | Where it appears |
|---|---|---|
| dot product, length n | O(n) | similarity, projections |
| matrix–vector, m×n | O(mn) | one layer of a network |
| matrix–matrix, m×n by n×p | O(mnp) | batches, transformations |
| transpose | O(mn) or free (view) | reshaping, gradients |
| inverse | O(n³) | almost never — solve instead |
| solve Ax = b | O(n³) | regression, simulation |

The important habit: **never invert a matrix to solve a system**. `np.linalg.solve(A, b)` is more accurate and faster than `inv(A) @ b`. Inverting is numerically worse because it amplifies rounding error, and it is unnecessary because a direct solve exists.

## Broadcasting, and the bug it hides

```python
a = np.array([1, 2, 3])        # shape (3,)
b = np.array([[1], [2]])       # shape (2, 1)
a + b                          # shape (2, 3) — silently
```

Broadcasting stretches dimensions of size 1 to match. It is convenient and it is a source of silent wrong answers when shapes accidentally align. A `(1000, 1)` column and a `(1000,)` vector do not broadcast as you might hope; one produces a 1000×1000 matrix. Assert shapes at boundaries, and read the error when numpy complains: it names both shapes, and the fix is almost always an explicit `reshape`.

## Why an FDE needs this

Three concrete places. **Embeddings**: cosine similarity, nearest-neighbour search, and the fact that high-dimensional distance behaves counter-intuitively (concentration of measure). **Feature engineering**: collinearity, scaling, and why standardising features changes a gradient's behaviour. **Performance**: a loop over a million rows in Python is minutes; the same computation as a matrix product is milliseconds, and knowing which operations vectorise is the difference between a prototype and a pipeline.

You do not need to prove theorems. You need to read a shape, know what a dot product means, know when a matrix collapses a space, and know which operation is O(n) and which is O(n³).

:::practice "See the transformation"
1. Compute the dot product and cosine similarity of `[1,2,3]` and `[2,4,6]`, then of `[1,0]` and `[0,1]`. Explain both answers.
2. Draw the effect of `[[2,0],[0,1]]`, `[[0,-1],[1,0]]` and `[[1,0],[0,0]]` on the unit square. Which one collapses the plane?
3. Find two vectors in R³ that are linearly dependent. Build a 3×3 matrix from them plus a third vector and compute its rank.
4. Solve `Ax = b` with `solve` and with `inv`; compare the residuals on a badly conditioned matrix (`[[1, 1], [1, 1.0001]]`).
5. Time a Python loop computing 10,000 dot products of length 100, then the numpy version. Record the ratio.
6. Create a broadcasting bug on purpose with shapes `(3,)` and `(3,1)`, print the result shape, and fix it with `reshape`.
:::

:::resources
WATCH | Vectors, matrices, and what they transform — lecture (search: mathematics for computer science) | https://www.youtube.com/results?search_query=mathematics+for+computer+science+vectors+matrices+they+transform | watch at 1×, pause and reproduce every command or derivation on paper
READ | the chapter once more after the video | — | note the one thing the video said differently from this chapter
:::

:::checklist
- I read a matrix as a transformation, not a table.
- I know the dot product measures alignment and can compute cosine similarity.
- I solve linear systems with `solve`, never with `inv`.
:::
