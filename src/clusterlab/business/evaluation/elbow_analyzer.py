"""Gợi ý số cụm bằng Elbow Method (UC10).

Tiêu chí phát hiện điểm gãy: chuẩn hóa K và WCSS về [0, 1], nối điểm đầu và
điểm cuối của đường cong bằng một đoạn thẳng, chọn K có khoảng cách lớn nhất
nằm phía dưới đoạn thẳng đó. Nếu khoảng cách lớn nhất nhỏ hơn min_gap thì
coi như không có điểm gãy rõ ràng và không đưa gợi ý.
"""

from __future__ import annotations

from dataclasses import replace
from typing import Optional, Sequence

import numpy as np

from clusterlab.business.clustering import KMeansEngine
from clusterlab.business.clustering.validation import count_distinct_rows, validate_matrix
from clusterlab.shared.exceptions import InvalidConfigError
from clusterlab.shared.models import ElbowPoint, ElbowResult, KMeansConfig, PreparedDataset

MIN_K_VALUES = 3


class ElbowAnalyzer:
    def __init__(self, engine: Optional[KMeansEngine] = None, min_gap: float = 0.1) -> None:
        self._engine = engine if engine is not None else KMeansEngine()
        self._min_gap = min_gap

    def analyze(
        self,
        dataset: PreparedDataset,
        k_values: Sequence[int],
        base_config: KMeansConfig,
    ) -> ElbowResult:
        """Chạy K-Means với từng K; các tham số khác giữ nguyên theo base_config (BR16)."""
        ks = self._validate_range(dataset, k_values)
        runs = []
        points = []
        for k in ks:
            result = self._engine.fit(dataset, replace(base_config, k=k))
            runs.append(result)
            points.append(ElbowPoint(k=k, wcss=result.wcss, run_id=result.run_id))
        suggested = self.detect_elbow(ks, [p.wcss for p in points])
        return ElbowResult(points=tuple(points), suggested_k=suggested, runs=tuple(runs))

    def detect_elbow(self, k_values: Sequence[int], wcss_values: Sequence[float]) -> Optional[int]:
        ks = np.asarray(k_values, dtype=float)
        w = np.asarray(wcss_values, dtype=float)
        if ks.size < MIN_K_VALUES or w[0] <= w[-1]:
            return None
        x = (ks - ks[0]) / (ks[-1] - ks[0])
        y = (w - w[-1]) / (w[0] - w[-1])
        # Đoạn thẳng nối (0, 1) và (1, 0) là y = 1 - x
        gap = (1.0 - x) - y
        best = int(np.argmax(gap[1:-1])) + 1
        if gap[best] < self._min_gap:
            return None
        return int(ks[best])

    def _validate_range(self, dataset: PreparedDataset, k_values: Sequence[int]) -> list[int]:
        ks = sorted(set(k_values))
        if len(ks) < MIN_K_VALUES:
            raise InvalidConfigError(f"Elbow cần ít nhất {MIN_K_VALUES} giá trị K khác nhau")
        if any(isinstance(k, bool) or not isinstance(k, (int, np.integer)) or k < 1 for k in ks):
            raise InvalidConfigError("Các giá trị K phải là số nguyên dương")
        X = validate_matrix(dataset.X)
        n_distinct = count_distinct_rows(X)
        if ks[-1] > n_distinct:
            raise InvalidConfigError(
                f"K lớn nhất ({ks[-1]}) vượt số vector phân biệt ({n_distinct})"
            )
        return [int(k) for k in ks]
