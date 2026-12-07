"""Feature: một cột của bộ dữ liệu."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class FeatureType(str, Enum):
    NUMERIC = "numeric"
    TEXT = "text"


@dataclass(frozen=True)
class Feature:
    name: str
    feature_type: FeatureType = FeatureType.NUMERIC

    def __post_init__(self) -> None:
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("Tên đặc trưng không được rỗng")

    @property
    def is_numeric(self) -> bool:
        return self.feature_type is FeatureType.NUMERIC
