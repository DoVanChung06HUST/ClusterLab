"""Khởi tạo ngẫu nhiên: chọn K điểm dữ liệu có tọa độ khác nhau làm tâm."""

from __future__ import annotations

import numpy as np

from clusterlab.business.clustering.validation import validate_k, validate_matrix
from clusterlab.shared.interfaces import CentroidInitializer


class RandomInitializer(CentroidInitializer):
    def initialize(self, X: np.ndarray, k: int, rng: np.random.Generator) -> np.ndarray:
        X = validate_matrix(X)
        validate_k(X, k)
        chosen: list[np.ndarray] = []
        # Duyệt theo một hoán vị ngẫu nhiên, bỏ qua điểm trùng tọa độ với tâm đã chọn
        for i in rng.permutation(X.shape[0]):
            if not any(np.array_equal(X[i], c) for c in chosen):
                chosen.append(X[i])
                if len(chosen) == k:
                    break
        return np.array(chosen, dtype=float)
