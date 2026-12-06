"""PreparedDataset: dữ liệu đã tiền xử lý, đầu vào của KMeansEngine.

Lớp này thuộc phân hệ dữ liệu (phần của Duy). Bản ở đây chỉ giữ các thuộc
tính trong hợp đồng dữ liệu để chạy và kiểm thử lõi phân cụm; khi tích hợp
sẽ thống nhất lại với DataPreprocessor.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional, Sequence

import numpy as np

from clusterlab.shared.models._array_utils import readonly_copy


@dataclass(frozen=True)
class PreparedDataset:
    X: np.ndarray
    row_ids: tuple
    feature_names: tuple
    scaling_info: Optional[Any] = None

    def __post_init__(self) -> None:
        X = readonly_copy(self.X, dtype=float)
        if X.ndim != 2:
            raise ValueError("X phải là ma trận 2 chiều n x d")
        n, d = X.shape
        row_ids = tuple(self.row_ids)
        feature_names = tuple(self.feature_names)
        if len(row_ids) != n:
            raise ValueError("Số ID dòng phải bằng số dòng của X")
        if len(feature_names) != d:
            raise ValueError("Số tên đặc trưng phải bằng số cột của X")
        if len(set(feature_names)) != d:
            raise ValueError("Tên đặc trưng bị trùng")
        object.__setattr__(self, "X", X)
        object.__setattr__(self, "row_ids", row_ids)
        object.__setattr__(self, "feature_names", feature_names)

    @property
    def n_samples(self) -> int:
        return self.X.shape[0]

    @property
    def n_features(self) -> int:
        return self.X.shape[1]

    @classmethod
    def from_array(
        cls,
        X,
        feature_names: Optional[Sequence[str]] = None,
        row_ids: Optional[Sequence[Any]] = None,
    ) -> "PreparedDataset":
        """Dựng nhanh từ mảng NumPy, dùng cho kiểm thử và demo."""
        X = np.asarray(X, dtype=float)
        if X.ndim != 2:
            raise ValueError("X phải là ma trận 2 chiều n x d")
        n, d = X.shape
        if feature_names is None:
            feature_names = [f"x{j + 1}" for j in range(d)]
        if row_ids is None:
            row_ids = list(range(1, n + 1))
        return cls(X=X, row_ids=tuple(row_ids), feature_names=tuple(feature_names))
