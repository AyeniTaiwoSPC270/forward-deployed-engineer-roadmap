"""Hidden tests for FDE-240 Lab 4 — linalg.py."""

import math
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "submission"))

import linalg  # noqa: E402


def close(a, b, tol=1e-9):
    if isinstance(a, list):
        return len(a) == len(b) and all(close(x, y, tol) for x, y in zip(a, b))
    return abs(a - b) <= tol


def test_dot():
    assert linalg.dot([1, 2, 3], [4, 5, 6]) == 32


def test_dot_rejects_length_mismatch():
    with pytest.raises(ValueError):
        linalg.dot([1, 2], [1, 2, 3])


def test_dot_rejects_non_numeric():
    with pytest.raises(ValueError):
        linalg.dot([1, "a"], [1, 2])


def test_norm():
    assert linalg.norm([3, 4]) == 5.0


def test_norm_zero_vector():
    assert linalg.norm([0, 0]) == 0.0


def test_cosine_same_direction():
    assert close(linalg.cosine([1, 0], [5, 0]), 1.0)


def test_cosine_orthogonal():
    assert close(linalg.cosine([1, 0], [0, 3]), 0.0)


def test_cosine_opposite():
    assert close(linalg.cosine([1, 0], [-1, 0]), -1.0)


def test_cosine_ignores_magnitude():
    u = [1, 2]
    assert close(linalg.cosine(u, [10, 20]), 1.0)


def test_cosine_zero_vector_rejected():
    with pytest.raises(ValueError):
        linalg.cosine([0, 0], [1, 1])


def test_projection_onto_axis():
    assert close(linalg.project([3, 4], [1, 0]), [3.0, 0.0])


def test_projection_onto_vector():
    # (1,1) onto (2,0) is (1,0)
    assert close(linalg.project([1, 1], [2, 0]), [1.0, 0.0])


def test_projection_residual_is_orthogonal():
    u = [1, 2, 3]
    v = [1, 1, 0]
    p = linalg.project(u, v)
    residual = [a - b for a, b in zip(u, p)]
    assert close(linalg.dot(residual, v), 0.0)


def test_projection_onto_zero_rejected():
    with pytest.raises(ValueError):
        linalg.project([1, 2], [0, 0])


def test_transpose():
    assert linalg.transpose([[1, 2, 3], [4, 5, 6]]) == [[1.0, 4.0], [2.0, 5.0], [3.0, 6.0]]


def test_transpose_of_square():
    assert linalg.transpose([[1, 2], [3, 4]]) == [[1.0, 3.0], [2.0, 4.0]]


def test_matmul_identity():
    a = [[1, 2], [3, 4]]
    assert close(linalg.matmul(a, linalg.identity(2)), [[1.0, 2.0], [3.0, 4.0]])


def test_matmul_non_commutative():
    a = [[1, 2], [3, 4]]
    b = [[0, 1], [1, 0]]
    assert linalg.matmul(a, b) != linalg.matmul(b, a)


def test_matmul_shapes():
    a = [[1, 2, 3], [4, 5, 6]]
    b = [[1, 2], [3, 4], [5, 6]]
    assert close(linalg.matmul(a, b), [[22.0, 28.0], [49.0, 64.0]])


def test_matmul_rejects_bad_shapes():
    with pytest.raises(ValueError):
        linalg.matmul([[1, 2]], [[1, 2]])


def test_matmul_rejects_ragged():
    with pytest.raises(ValueError):
        linalg.matmul([[1, 2], [3]], [[1], [2]])


def test_matvec():
    assert close(linalg.matvec([[1, 2], [3, 4]], [1, 1]), [3.0, 7.0])


def test_matvec_rejects_bad_shape():
    with pytest.raises(ValueError):
        linalg.matvec([[1, 2]], [1, 2, 3])


def test_det2():
    assert linalg.det2([[1, 2], [3, 4]]) == -2.0


def test_det2_singular():
    assert linalg.det2([[1, 2], [2, 4]]) == 0.0


def test_inverse2():
    inverse = linalg.inverse2([[4, 7], [2, 6]])
    assert close(inverse, [[0.6, -0.7], [-0.2, 0.4]])


def test_inverse2_singular_rejected():
    with pytest.raises(ValueError):
        linalg.inverse2([[1, 2], [2, 4]])


def test_inverse_times_matrix_is_identity():
    a = [[2, 1], [1, 3]]
    assert close(linalg.matmul(a, linalg.inverse2(a)), linalg.identity(2))


def test_solve2():
    assert close(linalg.solve2([[2, 1], [1, -1]], [5, 1]), [2.0, 1.0])


def test_solve2_rejects_singular():
    with pytest.raises(ValueError):
        linalg.solve2([[1, 1], [2, 2]], [1, 2])


def test_identity_rejects_bad_n():
    with pytest.raises(ValueError):
        linalg.identity(0)
    with pytest.raises(ValueError):
        linalg.identity(True)


def test_det2_rejects_wrong_shape():
    with pytest.raises(ValueError):
        linalg.det2([[1, 2, 3], [4, 5, 6]])


def test_rotation_preserves_norm():
    theta = math.pi / 4
    rotation = [[math.cos(theta), -math.sin(theta)], [math.sin(theta), math.cos(theta)]]
    rotated = linalg.matvec(rotation, [1, 0])
    assert close(linalg.norm(rotated), 1.0)
