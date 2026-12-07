import pytest

from clusterlab.business.controllers import create_data_controller
from clusterlab.shared.exceptions import CommandError, ControllerStateError, UnsupportedFileTypeError
from clusterlab.shared.models import CleaningOptions, ScalingOptions


@pytest.fixture
def csv_file(tmp_path):
    p = tmp_path / "d.csv"
    p.write_text("ma,x,y\nA,1,1\nB,1,3\nC,2,2\nD,6,5\nE,7,\nF,7,6\n", encoding="utf-8")
    return p


def test_import_selects_numeric_columns(csv_file):
    dc = create_data_controller()
    ds = dc.import_data(csv_file)
    assert ds.n_rows == 6
    assert dc.selection.feature_names == ("x", "y")


def test_unsupported_and_missing_state(tmp_path):
    dc = create_data_controller()
    with pytest.raises(UnsupportedFileTypeError):
        dc.import_data(tmp_path / "a.xlsx")
    with pytest.raises(ControllerStateError):
        dc.add_row([1, 2])


def test_edit_undo_redo_notify_listeners(csv_file):
    dc = create_data_controller()
    calls = []
    dc.add_change_listener(lambda ds: calls.append(ds.version))
    dc.import_data(csv_file)
    dc.update_cell(5, "y", 4)
    new_id = dc.add_row(["G", 8, 8])
    assert dc.dataset.get_row(new_id).values == ("G", 8.0, 8.0)
    assert dc.undo() == "thêm dòng"
    dc.redo()
    dc.delete_row(1)
    assert len(calls) == 6  # import + 5 thay đổi
    with pytest.raises(CommandError):
        dc.redo()


def test_clean_then_normalize(csv_file):
    dc = create_data_controller()
    dc.import_data(csv_file)
    report = dc.clean_data(CleaningOptions("median"))
    assert report.values_imputed == 1
    prepared, _ = dc.normalize(ScalingOptions("minmax"))
    assert prepared.n_samples == 6
    assert prepared.X.min() == 0.0 and prepared.X.max() == 1.0
    assert not dc.is_stale(prepared)
    dc.update_cell(1, "x", 2)
    assert dc.is_stale(prepared)


def test_import_clears_history(csv_file):
    dc = create_data_controller()
    dc.import_data(csv_file)
    dc.update_cell(1, "x", 9)
    dc.import_data(csv_file)
    assert not dc.history.can_undo
