"""Khởi tạo Maximin (farthest-first): mở rộng Strategy mà không sửa KMeansEngine.

Tâm đầu chọn ngẫu nhiên; mỗi tâm tiếp theo là điểm có khoảng cách tới tâm
gần nhất lớn nhất. Khác K-Means++ ở chỗ chọn tất định thay vì lấy mẫu theo
D(x)^2, nên nhạy với điểm ngoại lai hơn.
"""

from __future__ import annotations

import numpy as np

from clusterlab.business.clustering.validation import (
    squared_distances,
    validate_k,
    validate_matrix,
)
from clusterlab.shared.interfaces import CentroidInitializer


class MaximinInitializer(CentroidInitializer):
    def initialize(self, X: np.ndarray, k: int, rng: np.random.Generator) -> np.ndarray:
        X = validate_matrix(X)
        validate_k(X, k)
        centroids = [X[rng.integers(X.shape[0])]]
        d2 = squared_distances(X, centroids[0][None, :])[:, 0]
        for _ in range(1, k):
            idx = int(np.argmax(d2))  # validate_k bảo đảm d2[idx] > 0
            centroids.append(X[idx])
            d2 = np.minimum(d2, squared_distances(X, X[idx][None, :])[:, 0])
        return np.array(centroids, dtype=float)
