import pytest

from clusterlab.business.preprocessing.commands import (
    AddRowCommand,
    CommandHistory,
    DeleteRowCommand,
    UpdateCellCommand,
)
from clusterlab.shared.exceptions import CommandError, RowNotFoundError


def snapshot(ds):
    return [(r.row_id, r.values) for r in ds.rows]


def test_dataset_edit_normalizes_values(small_dataset):
    small_dataset.update_value(1, "x", " 2.5 ")
    assert small_dataset.get_row(1).values[1] == 2.5
    small_dataset.update_value(1, "x", "")
    assert small_dataset.get_row(1).values[1] is None
    small_dataset.update_value(1, "x", "abc")
    assert small_dataset.get_row(1).values[1] == "abc"


def test_update_undo_redo(small_dataset):
    h = CommandHistory()
    before = snapshot(small_dataset)
    h.execute(UpdateCellCommand(small_dataset, 4, "x", 99))
    assert small_dataset.get_row(4).values[1] == 99.0
    h.undo()
    assert snapshot(small_dataset) == before
    h.redo()
    assert small_dataset.get_row(4).values[1] == 99.0


def test_add_and_delete_restore_position_and_id(small_dataset):
    h = CommandHistory()
    before = snapshot(small_dataset)
    add = AddRowCommand(small_dataset, ["f", 8, 80, 7])
    h.execute(add)
    assert add.row_id == 6 and small_dataset.n_rows == 6
    h.execute(DeleteRowCommand(small_dataset, 2))
    assert 2 not in [r.row_id for r in small_dataset.rows]
    h.undo()
    h.undo()
    assert snapshot(small_dataset) == before  # dòng 2 về đúng vị trí cũ
    h.redo()
    assert small_dataset.get_row(6).values == ("f", 8.0, 80.0, 7.0)  # Redo giữ nguyên ID


def test_new_command_after_undo_clears_redo(small_dataset):
    h = CommandHistory()
    h.execute(UpdateCellCommand(small_dataset, 1, "x", 5))
    h.undo()
    assert h.can_redo
    h.execute(UpdateCellCommand(small_dataset, 1, "y", 6))
    assert not h.can_redo  # BR05
    with pytest.raises(CommandError):
        h.redo()


def test_empty_history_and_failed_command(small_dataset):
    h = CommandHistory()
    with pytest.raises(CommandError):
        h.undo()
    with pytest.raises(RowNotFoundError):
        h.execute(DeleteRowCommand(small_dataset, 999))
    assert not h.can_undo  # lệnh lỗi không vào lịch sử


def test_every_edit_bumps_version(small_dataset):
    v = small_dataset.version
    h = CommandHistory()
    h.execute(UpdateCellCommand(small_dataset, 1, "x", 5))
    h.undo()
    assert small_dataset.version == v + 2
