"""Trạng thái K-Means sau một vòng lặp, dùng cho mô phỏng hội tụ (UC09)."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from clusterlab.shared.models._array_utils import readonly_copy


@dataclass(frozen=True)
class IterationSnapshot:
    """iteration = 0 là trạng thái ngay sau khởi tạo tâm.

    labels dùng nhãn công khai 1..K. labels, centroids, wcss thuộc cùng một
    trạng thái nên WCSS tính lại từ snapshot luôn khớp.
    """

    iteration: int
    labels: np.ndarray
    centroids: np.ndarray
    wcss: float

    def __post_init__(self) -> None:
        object.__setattr__(self, "labels", readonly_copy(self.labels, dtype=int))
        object.__setattr__(self, "centroids", readonly_copy(self.centroids, dtype=float))
        object.__setattr__(self, "wcss", float(self.wcss))
