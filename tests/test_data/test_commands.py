import pytest

from clusterlab.business.preprocessing.commands import (
    AddRowCommand,
    CommandHistory,
    DeleteRowCommand,
    UpdateRowCommand,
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
    h.execute(UpdateRowCommand(4, ['d', 99, 40, 7]), small_dataset)
    assert small_dataset.get_row(4).values[1] == 99.0
    h.undo(small_dataset)
    assert snapshot(small_dataset) == before
    h.redo(small_dataset)
    assert small_dataset.get_row(4).values[1] == 99.0


def test_add_and_delete_restore_position_and_id(small_dataset):
    h = CommandHistory()
    before = snapshot(small_dataset)
    add = AddRowCommand(["f", 8, 80, 7])
    h.execute(add, small_dataset)
    assert add.row_id == 6 and small_dataset.n_rows == 6
    h.execute(DeleteRowCommand(2), small_dataset)
    assert 2 not in [r.row_id for r in small_dataset.rows]
    h.undo(small_dataset)
    h.undo(small_dataset)
    assert snapshot(small_dataset) == before  # dòng 2 về đúng vị trí cũ
    h.redo(small_dataset)
    assert small_dataset.get_row(6).values == ("f", 8.0, 80.0, 7.0)  # Redo giữ nguyên ID


def test_new_command_after_undo_clears_redo(small_dataset):
    h = CommandHistory()
    h.execute(UpdateRowCommand(1, ['a', 5, 10, 7]), small_dataset)
    h.undo(small_dataset)
    assert h.can_redo
    h.execute(UpdateRowCommand(1, ['a', 1, 6, 7]), small_dataset)
    assert not h.can_redo  # BR05
    with pytest.raises(CommandError):
        h.redo(small_dataset)


def test_empty_history_and_failed_command(small_dataset):
    h = CommandHistory()
    with pytest.raises(CommandError):
        h.undo(small_dataset)
    with pytest.raises(RowNotFoundError):
        h.execute(DeleteRowCommand(999), small_dataset)
    assert not h.can_undo  # lệnh lỗi không vào lịch sử


def test_every_edit_bumps_version(small_dataset):
    v = small_dataset.version
    h = CommandHistory()
    h.execute(UpdateRowCommand(1, ['a', 5, 10, 7]), small_dataset)
    h.undo(small_dataset)
    assert small_dataset.version == v + 2


def test_update_entire_row_and_reject_wrong_width(small_dataset):
    history = CommandHistory()
    before = snapshot(small_dataset)
    command = UpdateRowCommand(1, ("new", 11, 12, 13))
    history.execute(command, small_dataset)
    assert small_dataset.get_row(1).values == ("new", 11.0, 12.0, 13.0)
    with pytest.raises(ValueError):
        history.execute(UpdateRowCommand(1, (42,)), small_dataset)
    history.undo(small_dataset)
    assert snapshot(small_dataset) == before
