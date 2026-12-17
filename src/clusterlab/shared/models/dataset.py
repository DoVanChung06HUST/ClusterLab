"""Dataset: dữ liệu gốc sau khi nhập, có thể chỉnh sửa (UC01, UC02)."""

from __future__ import annotations

import math
from typing import Any, Iterable, Optional, Sequence

from clusterlab.shared.exceptions import EmptyDatasetError, RowNotFoundError
from clusterlab.shared.models.data_row import DataRow
from clusterlab.shared.models.feature import Feature


def normalize_cell(feature: Feature, value: Any) -> Any:
    """Chuẩn hóa một ô: rỗng/NaN -> None; cột số cố gắng đổi sang float.

    Giá trị không đổi được giữ nguyên dạng chuỗi để bước làm sạch phát hiện
    và xử lý (BR03, BR04), không âm thầm bỏ đi.
    """
    if value is None:
        return None
    if isinstance(value, float) and math.isnan(value):
        return None
    if isinstance(value, str):
        value = value.strip()
        if value == "":
            return None
    if feature.is_numeric:
        if isinstance(value, bool):
            return str(value)
        try:
            return float(value)
        except (TypeError, ValueError):
            return str(value)
    return str(value)


class Dataset:
    def __init__(self, name: str, features: Sequence[Feature], rows: Iterable[DataRow]) -> None:
        features = tuple(features)
        if not features:
            raise EmptyDatasetError("Bộ dữ liệu phải có ít nhất một cột")
        names = [f.name for f in features]
        if len(set(names)) != len(names):
            raise ValueError("Tên cột bị trùng")
        self._name = name
        self._features = features
        self._index = {n: i for i, n in enumerate(names)}
        self._version = 0
        self._rows: list[DataRow] = list(rows)
        self.validate()
        self._rows = [self._normalized(row) for row in self._rows]
        self._next_id = max((row.row_id for row in self._rows), default=0) + 1

    def validate(self) -> None:
        seen = set()
        for row in self._rows:
            if len(row.values) != len(self._features):
                raise ValueError(f"Dòng {row.row_id} có {len(row.values)} giá trị, cần {len(self._features)}")
            if row.row_id in seen:
                raise ValueError(f"ID dòng bị trùng: {row.row_id}")
            seen.add(row.row_id)

    # ---------- truy vấn ----------

    @property
    def name(self) -> str:
        return self._name

    @property
    def features(self) -> tuple:
        return self._features

    @property
    def feature_names(self) -> tuple:
        return tuple(f.name for f in self._features)

    @property
    def numeric_feature_names(self) -> tuple:
        return tuple(f.name for f in self._features if f.is_numeric)

    @property
    def rows(self) -> tuple:
        return tuple(self._rows)

    @property
    def n_rows(self) -> int:
        return len(self._rows)

    @property
    def version(self) -> int:
        """Tăng sau mỗi thay đổi; dùng để biết kết quả phân cụm đã cũ (BR08)."""
        return self._version

    def feature(self, name: str) -> Feature:
        return self._features[self.column_index(name)]

    def column_index(self, name: str) -> int:
        if name not in self._index:
            raise KeyError(f"Không có cột {name!r}")
        return self._index[name]

    def column_values(self, name: str) -> list:
        j = self.column_index(name)
        return [r.values[j] for r in self._rows]

    def index_of(self, row_id: int) -> int:
        for i, row in enumerate(self._rows):
            if row.row_id == row_id:
                return i
        raise RowNotFoundError(f"Không có dòng ID {row_id}")

    def get_row(self, row_id: int) -> DataRow:
        return self._rows[self.index_of(row_id)]

    # ---------- thay đổi (được gọi qua Command) ----------

    def add_row(self, values: Sequence[Any], index: Optional[int] = None) -> DataRow:
        if len(values) != len(self._features):
            raise ValueError(f"Cần {len(self._features)} giá trị cho một dòng")
        row = self._normalized(DataRow(self._next_id, tuple(values)))
        self._next_id += 1
        self._insert(len(self._rows) if index is None else index, row)
        return row

    def insert_row(self, index: int, row: DataRow) -> None:
        """Đưa lại một dòng đã xóa về đúng vị trí cũ (dùng khi Undo)."""
        if any(r.row_id == row.row_id for r in self._rows):
            raise ValueError(f"ID dòng bị trùng: {row.row_id}")
        if len(row.values) != len(self._features):
            raise ValueError(f"Cần {len(self._features)} giá trị cho một dòng")
        self._insert(index, self._normalized(row))

    def delete_row(self, row_id: int) -> tuple[int, DataRow]:
        i = self.index_of(row_id)
        row = self._rows.pop(i)
        self._version += 1
        return i, row

    def update_row(self, row_id: int, values: Sequence[Any]) -> tuple:
        if len(values) != len(self._features):
            raise ValueError(f"Cần {len(self._features)} giá trị cho một dòng")
        index = self.index_of(row_id)
        previous = self._rows[index]
        self._rows[index] = self._normalized(DataRow(row_id, tuple(values)))
        self._version += 1
        return previous.values

    def update_value(self, row_id: int, column: str, value: Any) -> Any:
        """Gán giá trị mới, trả giá trị cũ để Undo."""
        i = self.index_of(row_id)
        j = self.column_index(column)
        old = self._rows[i].values[j]
        self._rows[i] = self._rows[i].with_value(j, normalize_cell(self._features[j], value))
        self._version += 1
        return old

    # ---------- nội bộ ----------

    def _insert(self, index: int, row: DataRow) -> None:
        index = max(0, min(index, len(self._rows)))
        self._rows.insert(index, row)
        self._next_id = max(self._next_id, row.row_id + 1)
        self._version += 1

    def _normalized(self, row: DataRow) -> DataRow:
        return DataRow(row.row_id, tuple(normalize_cell(f, v) for f, v in zip(self._features, row.values)))

    def __repr__(self) -> str:
        return f"Dataset({self._name!r}, {self.n_rows} dòng, {len(self._features)} cột)"
