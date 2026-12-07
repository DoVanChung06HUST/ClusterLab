"""Kiểm tra lựa chọn đặc trưng với một Dataset cụ thể (UC04, BR03, BR06)."""

from __future__ import annotations

from clusterlab.shared.exceptions import FeatureSelectionError
from clusterlab.shared.models import Dataset, FeatureSelection


class FeatureSelector:
    def select(self, dataset: Dataset, feature_names) -> FeatureSelection:
        selection = feature_names if isinstance(feature_names, FeatureSelection) else FeatureSelection(tuple(feature_names))
        for name in selection.feature_names:
            if name not in dataset.feature_names:
                raise FeatureSelectionError(f"Không có cột {name!r}")
            if not dataset.feature(name).is_numeric:
                raise FeatureSelectionError(f"Cột {name!r} không phải cột số, không dùng để phân cụm được")
        return selection
