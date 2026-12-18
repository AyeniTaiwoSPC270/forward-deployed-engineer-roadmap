# Lab 4 — Vectors and matrices

**4 hours · 33 hidden tests · pass 70**

## Goal

Implement `linalg.py` with no NumPy: dot products, norms, cosine similarity, projection, matrix multiply, transpose, 2×2 inverse, and solving a 2×2 system. Every later embedding, retrieval, and neural-network lesson rests on these operations.

## Required interface

```python
def dot(u, v) -> float
def norm(v) -> float
def cosine(u, v) -> float
def project(u, v) -> list[float]
def transpose(m) -> list[list[float]]
def matmul(a, b) -> list[list[float]]
def matvec(a, x) -> list[float]
def identity(n) -> list[list[float]]
def det2(m) -> float
def inverse2(m) -> list[list[float]]
def solve2(m, rhs) -> list[float]
```

### Rules

- Vectors are non-empty lists of numbers; matrices are non-empty lists of equal-length rows. A ragged matrix raises `ValueError`.
- `dot` requires equal lengths; `cosine` raises on a zero vector; `project` raises on a zero direction.
- `matmul` requires the inner dimensions to match; `matvec` requires `len(row) == len(x)`.
- `identity(n)` returns ones on the diagonal, for integer n > 0.
- `det2` and `inverse2` accept only 2×2; `inverse2` raises on a singular matrix.
- `solve2` computes `A⁻¹b` and therefore inherits the singular check.
- Outputs are floats. Booleans are not numbers.

## What the hidden tests check

- Values: dot(1,2,3 · 4,5,6) = 32, norm(3,4) = 5, cosine of orthogonal vectors = 0.
- Projection: onto an axis, onto a general vector, and that the residual is orthogonal to the direction.
- Matrix shapes: transpose, non-commuting A·B, a 2×3 times 3×2 product, identity as a no-op.
- Determinant, inverse, inverse·A = I, and solving `2x + y = 5, x − y = 1`.
- Rejections: ragged matrices, mismatched shapes, singular inverse, zero-vector cosine and projection, bad `n`.
- A rotation matrix preserves a vector's norm.

:::terminal
$ python -c "import linalg; print(linalg.matmul([[1,2],[3,4]], [[0,1],[1,0]]))"
[[2.0, 1.0], [4.0, 3.0]]
$ python -c "import linalg; print(linalg.solve2([[2,1],[1,-1]], [5,1]))"
[2.0, 1.0]
:::

:::checklist
- I can compute a 2×2 determinant and inverse by hand.
- I can explain cosine similarity to a non-mathematician.
- I check dimensions before multiplying.
- I know why a singular matrix has no inverse.
:::
