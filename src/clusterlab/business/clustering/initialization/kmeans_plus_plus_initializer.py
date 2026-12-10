"""Khởi tạo K-Means++ (Arthur & Vassilvitskii, 2007).

Tâm đầu chọn đều; mỗi tâm tiếp theo chọn điểm x với xác suất tỉ lệ D(x)^2,
D(x) là khoảng cách từ x tới tâm gần nhất đã chọn. Điểm trùng một tâm đã
chọn có D(x) = 0 nên không bị chọn lại.
"""

from __future__ import annotations

import numpy as np

from clusterlab.business.clustering.validation import (
    squared_distances,
    validate_k,
    validate_matrix,
)
from clusterlab.shared.interfaces import CentroidInitializer


class KMeansPlusPlusInitializer(CentroidInitializer):
    def initialize(self, X: np.ndarray, k: int, rng: np.random.Generator) -> np.ndarray:
        X = validate_matrix(X)
        validate_k(X, k)
        n = X.shape[0]
        centroids = [X[rng.integers(n)]]
        d2 = squared_distances(X, centroids[0][None, :])[:, 0]
        for _ in range(1, k):
            total = d2.sum()
            # validate_k đã bảo đảm còn điểm khác các tâm, nên total > 0
            idx = rng.choice(n, p=d2 / total)
            centroids.append(X[idx])
            d2 = np.minimum(d2, squared_distances(X, X[idx][None, :])[:, 0])
        return np.array(centroids, dtype=float)
