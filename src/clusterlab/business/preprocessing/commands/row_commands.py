"""Các lệnh thêm, sửa, xóa trên Dataset."""

from __future__ import annotations

from typing import Any, Optional, Sequence

from clusterlab.business.preprocessing.commands.command import Command
from clusterlab.shared.models import DataRow, Dataset


class AddRowCommand(Command):
    def __init__(self, dataset: Dataset, values: Sequence[Any]) -> None:
        self._dataset = dataset
        self._values = tuple(values)
        self._row: Optional[DataRow] = None
        self._index: Optional[int] = None

    @property
    def row_id(self) -> Optional[int]:
        return None if self._row is None else self._row.row_id

    def execute(self) -> None:
        if self._row is None:
            self._row = self._dataset.add_row(self._values)
            self._index = self._dataset.index_of(self._row.row_id)
        else:  # Redo: thêm lại đúng dòng cũ, giữ nguyên ID
            self._dataset.insert_row(self._index, self._row)

    def undo(self) -> None:
        self._dataset.delete_row(self._row.row_id)

    @property
    def description(self) -> str:
        return "thêm dòng"


class UpdateCellCommand(Command):
    def __init__(self, dataset: Dataset, row_id: int, column: str, value: Any) -> None:
        self._dataset = dataset
        self._row_id = row_id
        self._column = column
        self._value = value
        self._old: Any = None

    def execute(self) -> None:
        self._old = self._dataset.update_value(self._row_id, self._column, self._value)

    def undo(self) -> None:
        self._dataset.update_value(self._row_id, self._column, self._old)

    @property
    def description(self) -> str:
        return f"sửa ô dòng {self._row_id}, cột {self._column}"


class DeleteRowCommand(Command):
    def __init__(self, dataset: Dataset, row_id: int) -> None:
        self._dataset = dataset
        self._row_id = row_id
        self._index: Optional[int] = None
        self._row: Optional[DataRow] = None

    def execute(self) -> None:
        self._index, self._row = self._dataset.delete_row(self._row_id)

    def undo(self) -> None:
        self._dataset.insert_row(self._index, self._row)

    @property
    def description(self) -> str:
        return f"xóa dòng {self._row_id}"
