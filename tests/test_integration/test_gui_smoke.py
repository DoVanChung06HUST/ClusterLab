"""Chạy GUI không cần màn hình (offscreen) qua đủ luồng chính."""

import os

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
QtWidgets = pytest.importorskip("PySide6.QtWidgets")

from PySide6.QtCore import QThreadPool  # noqa: E402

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
    data, clustering = create_data_controller(), create_clustering_controller()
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
