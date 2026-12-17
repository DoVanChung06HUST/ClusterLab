"""Các lệnh thêm, sửa, xóa trên Dataset."""

from __future__ import annotations

from typing import Any, Optional, Sequence

from clusterlab.business.preprocessing.commands.edit_command import EditCommand
from clusterlab.shared.models import DataRow, Dataset


class AddRowCommand(EditCommand):
    def __init__(self, values: Sequence[Any]) -> None:
        self._values = tuple(values)
        self._row: Optional[DataRow] = None
        self._index: Optional[int] = None

    @property
    def row_id(self) -> Optional[int]:
        return None if self._row is None else self._row.row_id

    def execute(self, dataset: Dataset) -> None:
        if self._row is None:
            self._row = dataset.add_row(self._values)
            self._index = dataset.index_of(self._row.row_id)
        else:  # Redo: thêm lại đúng dòng cũ, giữ nguyên ID
            dataset.insert_row(self._index, self._row)

    def undo(self, dataset: Dataset) -> None:
        dataset.delete_row(self._row.row_id)

    @property
    def description(self) -> str:
        return "thêm dòng"


class UpdateRowCommand(EditCommand):
    def __init__(self, row_id: int, values: Sequence[Any]) -> None:
        self._row_id = row_id
        self._values = tuple(values)
        self._old_values = None

    def execute(self, dataset: Dataset) -> None:
        self._old_values = dataset.update_row(self._row_id, self._values)

    def undo(self, dataset: Dataset) -> None:
        dataset.update_row(self._row_id, self._old_values)

    @property
    def description(self) -> str:
        return f"sửa dòng {self._row_id}"


class DeleteRowCommand(EditCommand):
    def __init__(self, row_id: int) -> None:
        self._row_id = row_id
        self._index: Optional[int] = None
        self._row: Optional[DataRow] = None

    def execute(self, dataset: Dataset) -> None:
        self._index, self._row = dataset.delete_row(self._row_id)

    def undo(self, dataset: Dataset) -> None:
        dataset.insert_row(self._index, self._row)

    @property
    def description(self) -> str:
        return f"xóa dòng {self._row_id}"
