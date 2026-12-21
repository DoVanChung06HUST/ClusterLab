"""Chạy GUI không cần màn hình (offscreen) qua đủ luồng chính."""

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
QtWidgets = pytest.importorskip("PySide6.QtWidgets")

from PySide6.QtCore import QThreadPool  # noqa: E402

from clusterlab.data_access.repositories import InMemoryResultRepository
from clusterlab.business.controllers import create_clustering_controller, create_data_controller  # noqa: E402
from clusterlab.shared.models import AppConfig  # noqa: E402
from clusterlab.shared.paths import resource_path  # noqa: E402


@pytest.fixture(scope="module")
def qapp():
    app = QtWidgets.QApplication.instance() or QtWidgets.QApplication([])
    yield app


def settle(app):
    QThreadPool.globalInstance().waitForDone()
    for _ in range(10):
        app.processEvents()


@pytest.fixture
def window(qapp, monkeypatch):
    from clusterlab.presentation.main_window import MainWindow

    errors = []
    monkeypatch.setattr(MainWindow, "_report_error", lambda self, msg, critical=False: errors.append(msg))
    repository = InMemoryResultRepository()
    data, clustering = create_data_controller(repository), create_clustering_controller(repository)
    data.add_change_listener(lambda _ds: clustering.invalidate())
    win = MainWindow(data, clustering, AppConfig())
    win.errors = errors
    yield win
    win.close()


def test_gui_full_flow(qapp, window, tmp_path):
    win = window
    assert win.load_file(str(resource_path("datasets", "ba_cum.csv")))
    assert win.data_panel.selected_features() == ["x1", "x2"]  # cột id không được chọn sẵn
    win.on_prepare()
    assert win.kmeans_panel.isEnabled()

    win.kmeans_panel.k_spin.setValue(3)
    win.on_run()
    settle(qapp)
    result = win._clustering.current_result
    assert result is not None and win.iter_slider.maximum() == result.n_iter
    assert win.metrics_table.rowCount() == 1 and win.centroid_table.rowCount() == 3

    win.on_elbow()
    settle(qapp)
    win.kmeans_panel.param_combo.setCurrentText("init_method")
    win.on_compare()
    settle(qapp)
    assert win.metrics_table.rowCount() == 3

    win.on_run()
    settle(qapp)
    saved = win.export_current(str(tmp_path / "kq.csv"), "csv")
    assert saved is not None and saved.exists()

    # Sửa một ô qua bảng: kết quả hiện tại hết hiệu lực, Undo đưa giá trị về cũ
    item = win.data_view.table.item(0, 1)
    old = item.text()
    item.setText("99")
    settle(qapp)
    assert win._clustering.current_result is None
    assert not win.kmeans_panel.isEnabled()
    assert win.data_view.undo_button.isEnabled()
    win.data_view.undo_button.click()
    settle(qapp)
    assert win.data_view.table.item(0, 1).text() == old
    assert win.errors == []


def test_gui_reports_business_errors(qapp, window, tmp_path):
    bad = tmp_path / "loi.json"
    bad.write_text('{"x": 1}', encoding="utf-8")
    assert not window.load_file(str(bad))
    assert window.errors and "mảng bản ghi" in window.errors[0]


def test_gui_n_init_escapes_local_minimum(qapp, window):
    """khach_hang.csv, K = 4, Random, seed 50: n_init = 1 kẹt cực tiểu địa phương, n_init = 10 thì không."""
    win, kp = window, window.kmeans_panel
    assert win.load_file(str(resource_path("datasets", "khach_hang.csv")))
    win.on_prepare()
    kp.k_spin.setValue(4)
    kp.init_combo.setCurrentIndex(kp.init_combo.findData("random"))
    kp.seed_check.setChecked(True)
    kp.seed_spin.setValue(50)
    kp.n_init_spin.setValue(1)
    win.on_run()
    settle(qapp)
    single = win._clustering.current_result
    kp.n_init_spin.setValue(10)
    assert kp.config_kwargs()["n_init"] == 10
    win.on_run()
    settle(qapp)
    best = win._clustering.current_result
    assert not win.errors
    assert best.config.n_init == 10 and len(best.trial_wcss) == 10
    assert best.wcss < single.wcss
    assert win.stat_cards["n_init"].value().startswith("10")
    assert win.metrics_table.item(0, 4).text() == "10"


def test_gui_exports_elbow_and_comparison_tables(qapp, window, tmp_path):
    win = window
    assert win.load_file(str(resource_path("datasets", "ba_cum.csv")))
    win.on_prepare()
    kp = win.kmeans_panel
    assert not kp.export_elbow_button.isEnabled() and not kp.export_compare_button.isEnabled()

    win.on_elbow()
    settle(qapp)
    assert kp.export_elbow_button.isEnabled()
    elbow_csv = win.export_table(str(tmp_path / "elbow.csv"), "elbow")
    lines = elbow_csv.read_text(encoding="utf-8-sig").splitlines()
    assert lines[0] == "k,wcss,run_id,suggested"
    assert len(lines) == 1 + len(win._last_elbow.points)

    kp.param_combo.setCurrentText("init_method")
    win.on_compare()
    settle(qapp)
    compare_csv = win.export_table(str(tmp_path / "so_sanh.csv"), "compare")
    assert len(compare_csv.read_text(encoding="utf-8-sig").splitlines()) == 4

    win.on_prepare()  # chuẩn bị lại dữ liệu: bảng cũ không còn được xuất
    assert not kp.export_elbow_button.isEnabled()
    assert win.errors == []


def test_window_title_shows_version(window):
    from clusterlab import __version__

    assert __version__ in window.windowTitle()
