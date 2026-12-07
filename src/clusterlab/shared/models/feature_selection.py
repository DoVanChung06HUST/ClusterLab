"""FeatureSelection: danh sách đặc trưng dùng để phân cụm (UC04, BR06)."""

from __future__ import annotations

from dataclasses import dataclass

from clusterlab.shared.exceptions import FeatureSelectionError


@dataclass(frozen=True)
class FeatureSelection:
    feature_names: tuple

    def __post_init__(self) -> None:
        names = tuple(self.feature_names)
        if not names:
            raise FeatureSelectionError("Cần chọn ít nhất một đặc trưng")
        if len(set(names)) != len(names):
            raise FeatureSelectionError("Đặc trưng bị chọn trùng")
        object.__setattr__(self, "feature_names", names)  # giữ đúng thứ tự người dùng chọn

    def __len__(self) -> int:
        return len(self.feature_names)
