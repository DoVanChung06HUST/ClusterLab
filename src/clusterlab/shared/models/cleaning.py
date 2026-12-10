"""Tùy chọn và báo cáo làm sạch dữ liệu (UC03, BR04)."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class MissingValueStrategy(str, Enum):
    DROP_ROW = "drop"
    FILL_MEAN = "mean"
    FILL_MEDIAN = "median"


@dataclass(frozen=True)
class CleaningOptions:
    missing_strategy: MissingValueStrategy = MissingValueStrategy.DROP_ROW
    drop_duplicates: bool = False

    def __post_init__(self) -> None:
        object.__setattr__(self, "missing_strategy", MissingValueStrategy(self.missing_strategy))


@dataclass(frozen=True)
class CleaningReport:
    rows_before: int
    rows_after: int
    missing_values: int  # ô rỗng trong các cột đã chọn
    invalid_values: int  # ô không đổi được sang số hữu hạn
    rows_dropped: int
    values_imputed: int
    duplicates_removed: int

    def summary(self) -> str:
        return (
            f"{self.rows_before} → {self.rows_after} dòng; thiếu {self.missing_values}, "
            f"không hợp lệ {self.invalid_values}; loại {self.rows_dropped} dòng, "
            f"điền {self.values_imputed} ô, bỏ {self.duplicates_removed} dòng trùng"
        )
