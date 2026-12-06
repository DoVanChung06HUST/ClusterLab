"""Kiểm tra đầu vào dùng chung cho các bộ khởi tạo và KMeansEngine."""

from __future__ import annotations

import numpy as np

from clusterlab.shared.exceptions import InvalidConfigError, InvalidDataError


def validate_matrix(X: np.ndarray) -> np.ndarray:
    """BR02, BR03: X là ma trận 2 chiều, không rỗng, toàn số hữu hạn."""
    X = np.asarray(X, dtype=float)
    if X.ndim != 2:
        raise InvalidDataError("X phải là ma trận 2 chiều n x d")
    if X.shape[0] == 0 or X.shape[1] == 0:
        raise InvalidDataError("Dữ liệu rỗng: cần ít nhất một dòng và một đặc trưng")
    if not np.all(np.isfinite(X)):
        raise InvalidDataError("Dữ liệu chứa NaN hoặc Inf")
    return X


def count_distinct_rows(X: np.ndarray) -> int:
    return int(np.unique(X, axis=0).shape[0])


def validate_k(X: np.ndarray, k: int) -> None:
    """BR09: K không vượt n và số vector đặc trưng phân biệt."""
    if k < 1:
        raise InvalidConfigError("k phải là số nguyên dương")
    if k > X.shape[0]:
        raise InvalidConfigError(f"k = {k} lớn hơn số dòng n = {X.shape[0]}")
    n_distinct = count_distinct_rows(X)
    if k > n_distinct:
        raise InvalidConfigError(
            f"k = {k} lớn hơn số vector đặc trưng phân biệt ({n_distinct})"
        )


def squared_distances(X: np.ndarray, C: np.ndarray) -> np.ndarray:
    """Ma trận n x k chứa ||x_i - c_j||^2."""
    diff = X[:, None, :] - C[None, :, :]
    return np.einsum("ijk,ijk->ij", diff, diff)
