"""Command: đóng gói một thao tác chỉnh sửa dữ liệu để có thể Undo/Redo (UC02)."""

from __future__ import annotations

from abc import ABC, abstractmethod


class Command(ABC):
    @abstractmethod
    def execute(self) -> None:
        """Thực hiện (hoặc thực hiện lại khi Redo)."""

    @abstractmethod
    def undo(self) -> None:
        """Đưa dữ liệu về đúng trạng thái trước execute()."""

    @property
    @abstractmethod
    def description(self) -> str:
        ...
