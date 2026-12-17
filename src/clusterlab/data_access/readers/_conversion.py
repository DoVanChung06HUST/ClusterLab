"""Chuyển bảng thô (danh sách cột + bản ghi) thành Dataset."""

from __future__ import annotations

import math
from typing import Any, Sequence

from clusterlab.shared.exceptions import EmptyDatasetError
from clusterlab.shared.models import DataRow, Dataset, Feature, FeatureType

# Một cột được coi là cột số nếu ít nhất 80% ô khác rỗng đổi được sang số.
# Các ô còn lại giữ nguyên chuỗi để bước làm sạch báo "không hợp lệ" (BR04).
NUMERIC_RATIO = 0.8


def _is_missing(value: Any) -> bool:
    if value is None:
        return True
    if isinstance(value, float) and math.isnan(value):
        return True
    return isinstance(value, str) and value.strip() == ""


def _is_number(value: Any) -> bool:
    if isinstance(value, bool):
        return False
    try:
        float(value)
    except (TypeError, ValueError):
        return False
    return True


def infer_feature_type(values: Sequence[Any]) -> FeatureType:
    present = [v for v in values if not _is_missing(v)]
    if not present:
        return FeatureType.TEXT
    numeric = sum(_is_number(v) for v in present)
    return FeatureType.NUMERIC if numeric / len(present) >= NUMERIC_RATIO else FeatureType.TEXT


def build_dataset(name: str, columns: Sequence[str], records: Sequence[Sequence[Any]]) -> Dataset:
    if not records:
        raise EmptyDatasetError(f"{name}: không có bản ghi nào")
    features = []
    for j, col in enumerate(columns):
        features.append(Feature(str(col), infer_feature_type([r[j] for r in records])))
    rows = [DataRow(i + 1, tuple(r)) for i, r in enumerate(records)]  # ID = số thứ tự bản ghi
    return Dataset(name, features, rows)
