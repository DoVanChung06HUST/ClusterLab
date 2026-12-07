"""CommandHistory: hai ngăn xếp Undo/Redo (BR05)."""

from __future__ import annotations

from typing import Optional

from clusterlab.business.preprocessing.commands.command import Command
from clusterlab.shared.exceptions import CommandError


class CommandHistory:
    def __init__(self, max_size: int = 200) -> None:
        if max_size < 1:
            raise ValueError("max_size phải dương")
        self._max_size = max_size
        self._undo: list[Command] = []
        self._redo: list[Command] = []

    def execute(self, command: Command) -> None:
        command.execute()  # lỗi thì không đưa vào lịch sử
        self._undo.append(command)
        if len(self._undo) > self._max_size:
            self._undo.pop(0)
        self._redo.clear()  # thao tác mới sau Undo xóa nhánh Redo

    def undo(self) -> Command:
        if not self._undo:
            raise CommandError("Không còn thao tác để hoàn tác")
        command = self._undo.pop()
        command.undo()
        self._redo.append(command)
        return command

    def redo(self) -> Command:
        if not self._redo:
            raise CommandError("Không còn thao tác để làm lại")
        command = self._redo.pop()
        command.execute()
        self._undo.append(command)
        return command

    def clear(self) -> None:
        self._undo.clear()
        self._redo.clear()

    @property
    def can_undo(self) -> bool:
        return bool(self._undo)

    @property
    def can_redo(self) -> bool:
        return bool(self._redo)

    @property
    def undo_description(self) -> Optional[str]:
        return self._undo[-1].description if self._undo else None

    @property
    def redo_description(self) -> Optional[str]:
        return self._redo[-1].description if self._redo else None
