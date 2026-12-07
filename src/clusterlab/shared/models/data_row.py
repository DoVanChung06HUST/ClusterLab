"""DataRow: một bản ghi của bộ dữ liệu, gắn với ID dòng cố định."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class DataRow:
    """values xếp theo thứ tự Dataset.features; None là giá trị thiếu.

    row_id không đổi khi dòng khác bị thêm/xóa, nên kết quả phân cụm và
    file xuất luôn tham chiếu đúng bản ghi (BR08).
    """

    row_id: int
    values: tuple

    def __post_init__(self) -> None:
        object.__setattr__(self, "values", tuple(self.values))

    def value_at(self, index: int) -> Any:
        return self.values[index]

    def with_value(self, index: int, value: Any) -> "DataRow":
        values = list(self.values)
        values[index] = value
        return DataRow(self.row_id, tuple(values))
