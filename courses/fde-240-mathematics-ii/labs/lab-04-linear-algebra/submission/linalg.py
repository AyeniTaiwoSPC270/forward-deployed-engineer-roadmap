"""linalg.py — vectors and small matrices, without NumPy."""

from __future__ import annotations

import math


def _vector(v, name="v"):
    if not isinstance(v, (list, tuple)) or not v:
        raise ValueError(f"{name} must be a non-empty sequence")
    out = []
    for value in v:
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise ValueError(f"{name} must contain numbers")
        out.append(float(value))
    return out


def _matrix(m, name="A"):
    if not isinstance(m, (list, tuple)) or not m:
        raise ValueError(f"{name} must be a non-empty sequence of rows")
    rows = []
    width = None
    for row in m:
        if not isinstance(row, (list, tuple)) or not row:
            raise ValueError(f"{name} must contain non-empty rows")
        clean = _vector(row, f"{name} row")
        if width is None:
            width = len(clean)
        elif len(clean) != width:
            raise ValueError(f"{name} rows must all have the same length")
        rows.append(clean)
    return rows


def dot(u, v) -> float:
    a = _vector(u, "u")
    b = _vector(v, "v")
    if len(a) != len(b):
        raise ValueError("vectors must have the same length")
    return sum(x * y for x, y in zip(a, b))


def norm(v) -> float:
    a = _vector(v)
    return math.sqrt(sum(x * x for x in a))


def cosine(u, v) -> float:
    a = _vector(u, "u")
    b = _vector(v, "v")
    nu = norm(a)
    nv = norm(b)
    if nu == 0.0 or nv == 0.0:
        raise ValueError("cosine is undefined for a zero vector")
    return dot(a, b) / (nu * nv)


def project(u, v):
    a = _vector(u, "u")
    b = _vector(v, "v")
    if len(a) != len(b):
        raise ValueError("vectors must have the same length")
    denominator = dot(b, b)
    if denominator == 0.0:
        raise ValueError("cannot project onto a zero vector")
    scale = dot(a, b) / denominator
    return [scale * x for x in b]


def transpose(m):
    rows = _matrix(m)
    return [[rows[i][j] for i in range(len(rows))] for j in range(len(rows[0]))]


def matmul(a, b):
    left = _matrix(a, "A")
    right = _matrix(b, "B")
    if len(left[0]) != len(right):
        raise ValueError("inner dimensions do not match")
    columns = transpose(right)
    return [[sum(x * y for x, y in zip(row, col)) for col in columns] for row in left]


def matvec(a, x):
    matrix = _matrix(a)
    vector = _vector(x, "x")
    if len(matrix[0]) != len(vector):
        raise ValueError("matrix and vector dimensions do not match")
    return [sum(m * v for m, v in zip(row, vector)) for row in matrix]


def identity(n: int):
    if isinstance(n, bool) or not isinstance(n, int) or n <= 0:
        raise ValueError("n must be a positive integer")
    return [[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)]


def det2(m) -> float:
    rows = _matrix(m, "A")
    if len(rows) != 2 or len(rows[0]) != 2:
        raise ValueError("det2 needs a 2x2 matrix")
    return rows[0][0] * rows[1][1] - rows[0][1] * rows[1][0]


def inverse2(m):
    rows = _matrix(m, "A")
    if len(rows) != 2 or len(rows[0]) != 2:
        raise ValueError("inverse2 needs a 2x2 matrix")
    determinant = det2(rows)
    if determinant == 0.0:
        raise ValueError("matrix is singular")
    a, b = rows[0]
    c, d = rows[1]
    return [[d / determinant, -b / determinant], [-c / determinant, a / determinant]]


def solve2(m, rhs):
    rows = _matrix(m, "A")
    vector = _vector(rhs, "b")
    if len(rows) != 2 or len(rows[0]) != 2 or len(vector) != 2:
        raise ValueError("solve2 needs a 2x2 matrix and a 2-vector")
    inverse = inverse2(rows)
    return matvec(inverse, vector)
