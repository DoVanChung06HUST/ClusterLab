"""PreparedDataset: dữ liệu đã làm sạch, chọn đặc trưng và chuẩn hóa.

Đây là điểm ghép nối giữa hai phân hệ: DataPreprocessor tạo ra, KMeansEngine
chỉ đọc. X có kích thước n x d; row_ids và feature_names khớp thứ tự với X.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional, Sequence

import numpy as np

from clusterlab.shared.models._array_utils import readonly_copy
from clusterlab.shared.models.scaling import ScalingParameters


@dataclass(frozen=True)
class PreparedDataset:
    X: np.ndarray
    row_ids: tuple
    feature_names: tuple
    scaling: Optional[ScalingParameters] = None
    source_name: str = ""
    source_version: int = 0  # Dataset.version lúc tạo, dùng cho BR08

    def __post_init__(self) -> None:
        X = readonly_copy(self.X, dtype=float)
        if X.ndim != 2:
            raise ValueError("X phải là ma trận 2 chiều n x d")
        n, d = X.shape
        row_ids = tuple(self.row_ids)
        feature_names = tuple(self.feature_names)
        if len(row_ids) != n:
            raise ValueError("Số ID dòng phải bằng số dòng của X")
        if len(set(row_ids)) != n:
            raise ValueError("ID dòng bị trùng")
        if len(feature_names) != d:
            raise ValueError("Số tên đặc trưng phải bằng số cột của X")
        if len(set(feature_names)) != d:
            raise ValueError("Tên đặc trưng bị trùng")
        if self.scaling is not None and self.scaling.feature_names != feature_names:
            raise ValueError("Tham số chuẩn hóa không khớp đặc trưng")
        object.__setattr__(self, "X", X)
        object.__setattr__(self, "row_ids", row_ids)
        object.__setattr__(self, "feature_names", feature_names)

    def validate(self) -> None:
        """Check that the prepared matrix is ready for clustering."""
        if not self.X.size or not np.isfinite(self.X).all():
            raise ValueError("Ma trận đặc trưng phải khác rỗng và hữu hạn")

    @property
    def n_samples(self) -> int:
        return self.X.shape[0]

    @property
    def n_features(self) -> int:
        return self.X.shape[1]

    def to_original_scale(self, Z: np.ndarray) -> np.ndarray:
        """Đưa tọa độ (ví dụ tâm cụm) về thang đo gốc."""
        if self.scaling is None:
            return np.asarray(Z, dtype=float)
        return self.scaling.inverse_transform(Z)

    @classmethod
    def from_array(
        cls,
        X,
        feature_names: Optional[Sequence[str]] = None,
        row_ids: Optional[Sequence[Any]] = None,
    ) -> "PreparedDataset":
        """Dựng nhanh từ mảng NumPy, dùng cho kiểm thử và demo lõi."""
        X = np.asarray(X, dtype=float)
        if X.ndim != 2:
            raise ValueError("X phải là ma trận 2 chiều n x d")
        n, d = X.shape
        if feature_names is None:
            feature_names = [f"x{j + 1}" for j in range(d)]
        if row_ids is None:
            row_ids = list(range(1, n + 1))
        return cls(X=X, row_ids=tuple(row_ids), feature_names=tuple(feature_names))
