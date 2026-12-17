"""EditCommand: đóng gói một thao tác chỉnh sửa dữ liệu để có thể Undo/Redo (UC02)."""

from __future__ import annotations

from abc import ABC, abstractmethod

from clusterlab.shared.models import Dataset


class EditCommand(ABC):
    @abstractmethod
    def execute(self, dataset: Dataset) -> None:
        """Thực hiện (hoặc thực hiện lại khi Redo)."""

    @abstractmethod
    def undo(self, dataset: Dataset) -> None:
        """Đưa dữ liệu về đúng trạng thái trước execute()."""

    @property
    @abstractmethod
    def description(self) -> str:
        ...
