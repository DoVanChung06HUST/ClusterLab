"""Cửa sổ chính ClusterLab.

GUI chỉ gọi DataController và ClusteringController, không chứa thuật toán.
Chạy K-Means, Elbow và so sánh được đưa sang luồng nền (QThreadPool).
Mọi lỗi nghiệp vụ (ClusterLabError) được hiển thị thống nhất qua _report_error.
"""

from __future__ import annotations

import logging
from pathlib import Path

from PySide6.QtCore import QThreadPool, QTimer, Qt
from PySide6.QtWidgets import (
    QComboBox,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSlider,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from clusterlab import __version__
from clusterlab.business.controllers import ClusteringController, DataController
from clusterlab.presentation.views import DataPanel, DataTableView, KMeansPanel
from clusterlab.presentation.visualization import PlotCanvas, draw_elbow, draw_iteration
from clusterlab.presentation.workers import QtIterationObserver, ClusteringWorker
from clusterlab.shared.exceptions import ClusterLabError
from clusterlab.shared.models import AppConfig, CleaningOptions, ExportRequest, ScalingOptions
from clusterlab.shared.paths import resource_path

log = logging.getLogger(__name__)

STOP_REASON_LABELS = {
    "labels_unchanged": "Nhãn không đổi",
    "tolerance_reached": "Tâm dịch ≤ tolerance",
    "max_iter_reached": "Hết max_iter",
}


class MainWindow(QMainWindow):
    def __init__(self, data_controller: DataController, clustering_controller: ClusteringController,
                 config: AppConfig) -> None:
        super().__init__()
        self.setWindowTitle(f"ClusterLab {__version__} - Phân cụm K-Means")
        self.resize(1320, 860)
        self._data = data_controller
        self._clustering = clustering_controller
        self._config = config
        self._pool = QThreadPool.globalInstance()
        self._workers: set[ClusteringWorker] = set()
        self._last_evaluation = None
        self._last_elbow = None
        self._last_experiment = None

        self.data_panel = DataPanel(config.default_scaling, config.default_missing_strategy)
        self.kmeans_panel = KMeansPanel()
        self.kmeans_panel.apply_defaults(config)
        self.kmeans_panel.setEnabled(False)
        left = QWidget()
        left.setObjectName("Sidebar")
        left_layout = QVBoxLayout(left)
        left_layout.addWidget(self.data_panel)
        left_layout.addWidget(self.kmeans_panel)
        left_layout.addStretch()
        scroll = QScrollArea()
        scroll.setWidget(left)
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setFixedWidth(372)
        left_layout.setContentsMargins(0, 0, 10, 0)
        left_layout.setSpacing(4)

        self.data_view = DataTableView()
        self.tabs = QTabWidget()
        self.tabs.addTab(self.data_view, "Dữ liệu")
        self.tabs.addTab(self._build_cluster_tab(), "Hội tụ")
        self.tabs.addTab(self._build_elbow_tab(), "Elbow")
        self.tabs.addTab(self._build_metrics_tab(), "Chỉ số")

        central = QWidget()
        central.setObjectName("Central")
        outer = QVBoxLayout(central)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        outer.addWidget(_header_bar())
        body = QHBoxLayout()
        body.setContentsMargins(14, 6, 14, 12)
        body.setSpacing(12)
        body.addWidget(scroll)
        body.addWidget(self.tabs, 1)
        outer.addLayout(body, 1)
        self.setCentralWidget(central)
        self.statusBar().showMessage("Mở một file dữ liệu để bắt đầu")

        self._play_timer = QTimer(self)
        self._play_timer.setInterval(600)
        self._play_timer.timeout.connect(self._step_forward)
        self._data.add_change_listener(self._on_data_changed)
        self._connect()

    # ---------- dựng giao diện ----------

    def _build_cluster_tab(self) -> QWidget:
        w = QWidget()
        self.cluster_canvas = PlotCanvas(w)
        self.cluster_canvas.clear("Chưa có kết quả phân cụm")
        self.x_combo = QComboBox()
        self.y_combo = QComboBox()
        self.iter_slider = QSlider(Qt.Horizontal)
        self.iter_slider.setEnabled(False)
        self.prev_button = QPushButton("◀")
        self.play_button = QPushButton("Phát")
        self.next_button = QPushButton("▶")
        for b in (self.prev_button, self.next_button):
            b.setProperty("secondary", True)
            b.setFixedWidth(44)
        self.play_button.setFixedWidth(80)
        self.iter_label = QLabel("")
        self.iter_label.setObjectName("Hint")
        self.iter_label.setMinimumWidth(48)
        self.stat_cards = {
            key: _StatCard(title)
            for key, title in (
                ("k", "SỐ CỤM K"), ("wcss", "WCSS"), ("silhouette", "SILHOUETTE"),
                ("iterations", "SỐ VÒNG"), ("status", "TRẠNG THÁI"), ("n_init", "N_INIT (LẦN TỐT NHẤT)"),
            )
        }
        stats = QHBoxLayout()
        stats.setSpacing(8)
        for card in self.stat_cards.values():
            stats.addWidget(card)
        self._reset_stats()
        axes = QHBoxLayout()
        axes.addWidget(QLabel("Trục X:"))
        axes.addWidget(self.x_combo)
        axes.addWidget(QLabel("Trục Y:"))
        axes.addWidget(self.y_combo)
        axes.addStretch()
        controls = QHBoxLayout()
        for b in (self.prev_button, self.play_button, self.next_button):
            controls.addWidget(b)
        controls.addWidget(self.iter_slider, 1)
        controls.addWidget(self.iter_label)
        axes.setSpacing(8)
        controls.setSpacing(8)
        layout = QVBoxLayout(w)
        layout.setContentsMargins(14, 14, 14, 12)
        layout.setSpacing(10)
        layout.addLayout(stats)
        layout.addLayout(axes)
        layout.addWidget(self.cluster_canvas, 1)
        layout.addLayout(controls)
        return w

    def _build_elbow_tab(self) -> QWidget:
        w = QWidget()
        self.elbow_canvas = PlotCanvas(w)
        self.elbow_canvas.clear("Chưa khảo sát Elbow")
        layout = QVBoxLayout(w)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.addWidget(self.elbow_canvas)
        return w

    def _build_metrics_tab(self) -> QWidget:
        self.metrics_table = _make_table(
            ["Mã lần chạy", "K", "Khởi tạo", "Seed", "n_init", "WCSS", "Silhouette", "Số vòng", "Lý do dừng"]
        )
        self.centroid_table = _make_table([])
        self.metrics_note = QLabel("")
        self.metrics_note.setObjectName("Hint")
        self.metrics_note.setWordWrap(True)
        splitter = QSplitter(Qt.Vertical)
        top = QWidget()
        tl = QVBoxLayout(top)
        tl.setContentsMargins(14, 14, 14, 4)
        tl.setSpacing(8)
        tl.addWidget(self.metrics_note)
        tl.addWidget(self.metrics_table)
        bottom = QWidget()
        bl = QVBoxLayout(bottom)
        bl.setContentsMargins(14, 4, 14, 14)
        bl.setSpacing(8)
        centroid_title = QLabel("Tâm cụm của lần chạy hiện tại (thang đo gốc)")
        centroid_title.setObjectName("FileLabel")
        bl.addWidget(centroid_title)
        bl.addWidget(self.centroid_table)
        splitter.addWidget(top)
        splitter.addWidget(bottom)
        return splitter

    def _connect(self) -> None:
        dp, kp, dv = self.data_panel, self.kmeans_panel, self.data_view
        dp.open_button.clicked.connect(self.on_open_file)
        dp.prepare_button.clicked.connect(self.on_prepare)
        dv.cell_edited.connect(lambda rid, col, val: self._guard(self._data.update_cell, rid, col, val))
        dv.add_requested.connect(self.on_add_row)
        dv.delete_requested.connect(lambda rid: self._guard(self._data.delete_row, rid))
        dv.undo_requested.connect(lambda: self._guard(self._undo_redo, self._data.undo, "Đã hoàn tác"))
        dv.redo_requested.connect(lambda: self._guard(self._undo_redo, self._data.redo, "Đã làm lại"))
        kp.run_button.clicked.connect(self.on_run)
        kp.elbow_button.clicked.connect(self.on_elbow)
        kp.compare_button.clicked.connect(self.on_compare)
        kp.export_csv_button.clicked.connect(lambda: self.on_export("csv"))
        kp.export_json_button.clicked.connect(lambda: self.on_export("json"))
        kp.export_elbow_button.clicked.connect(lambda: self.on_export_table("elbow"))
        kp.export_compare_button.clicked.connect(lambda: self.on_export_table("compare"))
        self.iter_slider.valueChanged.connect(self._show_iteration)
        self.prev_button.clicked.connect(lambda: self.iter_slider.setValue(self.iter_slider.value() - 1))
        self.next_button.clicked.connect(self._step_forward)
        self.play_button.clicked.connect(self._toggle_play)
        self.x_combo.currentIndexChanged.connect(lambda _: self._show_iteration(self.iter_slider.value()))
        self.y_combo.currentIndexChanged.connect(lambda _: self._show_iteration(self.iter_slider.value()))

    # ---------- xử lý lỗi thống nhất ----------

    def _guard(self, fn, *args, **kwargs):
        try:
            return fn(*args, **kwargs)
        except ClusterLabError as exc:
            self._report_error(str(exc))
        except Exception as exc:  # lỗi lập trình: ghi log đầy đủ, báo ngắn gọn
            log.exception("Lỗi không mong muốn")
            self._report_error(f"Lỗi không mong muốn: {type(exc).__name__}: {exc}", critical=True)
        return None

    def _report_error(self, message: str, critical: bool = False) -> None:
        self.statusBar().showMessage("Lỗi: " + message)
        box = QMessageBox.critical if critical else QMessageBox.warning
        box(self, "ClusterLab", message)

    # ---------- UC01–UC05 ----------

    def on_open_file(self) -> None:
        exts = " ".join(f"*.{e}" for e in self._data.supported_extensions)
        start = str(resource_path(self._config.sample_data_dir))
        path, _ = QFileDialog.getOpenFileName(self, "Chọn file dữ liệu", start, f"Dữ liệu ({exts})")
        if path:
            self.load_file(path)

    def load_file(self, path: str) -> bool:
        dataset = self._guard(self._data.import_data, path)
        if dataset is None:
            return False
        numeric = dataset.numeric_feature_names
        default = [c for c in numeric if not _looks_like_id(dataset, c)]
        self.data_panel.file_label.setText(f"{Path(path).name}: {dataset.n_rows} dòng, {len(dataset.features)} cột")
        self.data_panel.set_columns(numeric, default)
        self.data_panel.report_label.setText("")
        self.tabs.setCurrentIndex(0)
        self.statusBar().showMessage("Chọn đặc trưng, cách xử lý giá trị thiếu và chuẩn hóa rồi bấm Áp dụng")
        return True

    def on_prepare(self) -> None:
        def prepare():
            self._data.select_features(self.data_panel.selected_features())
            report = self._data.clean_data(
                CleaningOptions(self.data_panel.missing_strategy(), self.data_panel.duplicate_check.isChecked())
            )
            prepared, _ = self._data.normalize(ScalingOptions(self.data_panel.scaling()))
            return prepared, report

        out = self._guard(prepare)
        if out is None:
            return
        prepared, report = out
        self._clustering.set_dataset(prepared)
        names = list(prepared.feature_names)
        for combo, idx in ((self.x_combo, 0), (self.y_combo, 1 if len(names) > 1 else 0)):
            combo.blockSignals(True)
            combo.clear()
            combo.addItems(names)
            combo.setCurrentIndex(idx)
            combo.blockSignals(False)
        self.kmeans_panel.setEnabled(True)
        self._reset_result_views()
        self.data_panel.report_label.setText(report.summary())
        self.statusBar().showMessage(
            f"Dữ liệu sẵn sàng: {prepared.n_samples} dòng x {prepared.n_features} đặc trưng "
            f"({prepared.scaling.method.value})"
        )

    def on_add_row(self) -> None:
        ds = self._data.dataset
        if ds is None:
            return
        row_id = self._guard(self._data.add_row, [None] * len(ds.features))
        if row_id is not None:
            self.statusBar().showMessage(f"Đã thêm dòng {row_id}; nhấp đúp vào ô để nhập giá trị")

    def _undo_redo(self, action, prefix: str) -> None:
        self.statusBar().showMessage(f"{prefix}: {action()}")

    def _on_data_changed(self, dataset) -> None:
        """Dữ liệu gốc đổi: làm mới bảng, kết quả cũ hết hiệu lực (BR08)."""
        self.data_view.show_dataset(dataset, self._config.preview_rows)
        h = self._data.history
        self.data_view.set_history_state(h.can_undo, h.can_redo, h.undo_description, h.redo_description)
        had_prepared = self.kmeans_panel.isEnabled()
        self.kmeans_panel.setEnabled(False)
        self._reset_result_views()
        if had_prepared:
            self.data_panel.report_label.setText(
                "Dữ liệu đã thay đổi: bấm Áp dụng tiền xử lý để chuẩn bị lại. Các lần chạy cũ vẫn được giữ."
            )
            self.statusBar().showMessage("Dữ liệu đã thay đổi, kết quả phân cụm hiện tại không còn hiệu lực")

    # ---------- UC07–UC09 ----------

    def on_run(self) -> None:
        if self._guard(self._clustering.configure, **self.kmeans_panel.config_kwargs()) is None:
            return
        worker = ClusteringWorker(lambda obs: self._clustering.run(observer=obs), None)
        worker.args = (QtIterationObserver(worker.signals),)  # Observer phát signal, Qt chuyển về luồng GUI
        worker.signals.progress.connect(
            lambda t, w: self.statusBar().showMessage(f"Đang chạy... vòng {t}, WCSS = {w:.4f}")
        )
        self._start(worker, self.show_result)

    def show_result(self, result) -> None:
        n = self._clustering.iteration_count()
        self.iter_slider.blockSignals(True)
        self.iter_slider.setRange(0, n - 1)
        self.iter_slider.setValue(n - 1)
        self.iter_slider.blockSignals(False)
        self.iter_slider.setEnabled(True)
        self._show_iteration(n - 1)
        self.tabs.setCurrentIndex(1)
        evaluation = self._clustering.evaluate()
        self._last_evaluation = evaluation
        self._fill_metrics([(result, evaluation)])
        self._fill_centroids(result)
        self._fill_stats(result, evaluation)
        note = "Kết quả lần chạy hiện tại."
        if result.trial_wcss:
            trials = ", ".join(f"{w:.2f}" for w in result.trial_wcss)
            note += f" WCSS của {len(result.trial_wcss)} lần khởi tạo: {trials}; giữ lần {result.best_trial + 1}."
        if evaluation.reason:
            note += f" Silhouette N/A: {evaluation.reason}"
        self.metrics_note.setText(note)
        self.kmeans_panel.set_export_enabled(True)
        state = "hội tụ" if result.converged else "chưa hội tụ (đạt max_iter)"
        self.statusBar().showMessage(
            f"Xong: {result.n_iter} vòng, {state}, WCSS = {result.wcss:.4f}, "
            f"Silhouette = {evaluation.silhouette_text}, {result.elapsed_time * 1000:.1f} ms"
            + (f", tốt nhất trong {len(result.trial_wcss)} lần khởi tạo" if result.trial_wcss else "")
        )

    def _show_iteration(self, t: int) -> None:
        result = self._clustering.current_result
        if result is None:
            return
        snapshot = self._clustering.get_iteration(t)
        draw_iteration(
            self.cluster_canvas, result.prepared_dataset.X, snapshot, result.prepared_dataset.feature_names,
            self.x_combo.currentIndex(), max(self.y_combo.currentIndex(), 0), self._clustering.iteration_count(),
        )
        self.iter_label.setText(f"{t}/{self._clustering.iteration_count() - 1}")

    def _step_forward(self) -> None:
        if self.iter_slider.value() >= self.iter_slider.maximum():
            self._play_timer.stop()
            self.play_button.setText("Phát")
            return
        self.iter_slider.setValue(self.iter_slider.value() + 1)

    def _toggle_play(self) -> None:
        if self._play_timer.isActive():
            self._play_timer.stop()
            self.play_button.setText("Phát")
        elif self._clustering.current_result is not None:
            if self.iter_slider.value() >= self.iter_slider.maximum():
                self.iter_slider.setValue(0)
            self.play_button.setText("Dừng")
            self._play_timer.start()

    # ---------- UC10–UC12 ----------

    def on_elbow(self) -> None:
        kp = self.kmeans_panel
        if self._guard(self._clustering.configure, **kp.config_kwargs()) is None:
            return
        ks = list(range(kp.kmin_spin.value(), kp.kmax_spin.value() + 1))
        self._start(ClusteringWorker(self._clustering.suggest_k, ks), self._on_elbow_done)

    def _on_elbow_done(self, elbow) -> None:
        self._last_elbow = elbow
        self._update_table_export()
        draw_elbow(self.elbow_canvas, elbow)
        self.tabs.setCurrentIndex(2)
        text = elbow.suggested_k if elbow.suggested_k is not None else "không có điểm gãy rõ ràng"
        self.statusBar().showMessage(f"Elbow xong, K gợi ý: {text}")

    def on_compare(self) -> None:
        def request():
            self._clustering.configure(**self.kmeans_panel.config_kwargs())
            return self.kmeans_panel.compare_request()

        req = self._guard(request)
        if req is not None:
            self._start(ClusteringWorker(self._clustering.compare, *req), self._on_compare_done)

    def _on_compare_done(self, experiment) -> None:
        self._last_experiment = experiment
        self._update_table_export()
        self._fill_metrics(list(zip(experiment.runs, experiment.evaluations)))
        self.metrics_note.setText(
            f"So sánh theo tham số '{experiment.varied_parameter}' trên cùng dữ liệu, các tham số khác giữ nguyên."
        )
        self.tabs.setCurrentIndex(3)
        self.statusBar().showMessage(f"So sánh xong {len(experiment.runs)} lần chạy")

    # ---------- UC06 ----------

    def on_export(self, fmt: str) -> None:
        result = self._clustering.current_result
        if result is None:
            return
        default = f"ketqua_{result.run_id}.{fmt}"
        path, _ = QFileDialog.getSaveFileName(self, "Lưu kết quả", default, f"{fmt.upper()} (*.{fmt})")
        if path:
            self.export_current(path, fmt)

    def export_current(self, path: str, fmt: str):
        result = self._clustering.current_result
        if result is None:
            return None
        request = ExportRequest(result.run_id, path, fmt)
        saved = self._guard(self._data.export_result, request, self._last_evaluation)
        if saved is not None:
            self.statusBar().showMessage(f"Đã lưu {saved}")
        return saved

    def on_export_table(self, kind: str) -> None:
        default = "elbow.csv" if kind == "elbow" else "so_sanh.csv"
        path, _ = QFileDialog.getSaveFileName(self, "Lưu bảng số liệu", default, "CSV (*.csv)")
        if path:
            self.export_table(path, kind)

    def export_table(self, path: str, kind: str):
        """kind = "elbow" hoặc "compare"; xuất bảng gần nhất của loại đó."""
        source = self._last_elbow if kind == "elbow" else self._last_experiment
        if source is None:
            return None
        saved = self._guard(self._data.export_table, path, source.COLUMNS, source.to_rows())
        if saved is not None:
            self.statusBar().showMessage(f"Đã lưu {saved}")
        return saved

    def _update_table_export(self) -> None:
        self.kmeans_panel.set_table_export_enabled(
            elbow=self._last_elbow is not None, compare=self._last_experiment is not None
        )

    # ---------- bảng ----------

    def _fill_metrics(self, rows) -> None:
        self.metrics_table.setRowCount(len(rows))
        for i, (r, ev) in enumerate(rows):
            cells = [
                r.run_id, r.config.k, r.config.init_method, "-" if r.config.seed is None else r.config.seed,
                r.config.n_init, f"{ev.wcss:.4f}", ev.silhouette_text, r.n_iter,
                STOP_REASON_LABELS.get(r.stop_reason.value, r.stop_reason.value),
            ]
            for j, value in enumerate(cells):
                self.metrics_table.setItem(i, j, _cell(value))

    def _fill_centroids(self, result) -> None:
        prepared = result.prepared_dataset
        original = prepared.to_original_scale(result.centroids)
        headers = ["Cụm", "Số điểm", *prepared.feature_names]
        self.centroid_table.setColumnCount(len(headers))
        self.centroid_table.setHorizontalHeaderLabels(headers)
        self.centroid_table.setRowCount(len(result.clusters))
        for i, c in enumerate(result.clusters):
            cells = [c.cluster_id, c.size, *(f"{v:.3f}" for v in original[c.cluster_id - 1])]
            for j, value in enumerate(cells):
                self.centroid_table.setItem(i, j, _cell(value))

    def _fill_stats(self, result, evaluation) -> None:
        c = self.stat_cards
        c["k"].set_value(result.config.k)
        c["wcss"].set_value(f"{result.wcss:.4f}")
        c["silhouette"].set_value(evaluation.silhouette_text)
        c["iterations"].set_value(result.n_iter)
        c["status"].set_value("Hội tụ" if result.converged else "Đạt max_iter")
        n = result.config.n_init
        c["n_init"].set_value(f"{n} (lần {result.best_trial + 1})" if n > 1 else "1")

    def _reset_stats(self) -> None:
        for card in self.stat_cards.values():
            card.set_value("–")

    # ---------- tiện ích ----------

    def _start(self, worker: ClusteringWorker, on_done) -> None:
        self._set_busy(True)
        self._workers.add(worker)

        def finish():
            self._workers.discard(worker)
            self._set_busy(False)

        worker.signals.finished.connect(lambda res: (finish(), self._guard(on_done, res)))
        worker.signals.failed.connect(lambda msg: (finish(), self._report_error(msg)))
        worker.setAutoDelete(False)
        self._pool.start(worker)

    def _set_busy(self, busy: bool) -> None:
        self.kmeans_panel.set_busy(busy)
        self.data_panel.setEnabled(not busy)
        self.data_view.setEnabled(not busy)

    def _reset_result_views(self) -> None:
        self._play_timer.stop()
        self.play_button.setText("Phát")
        self.iter_slider.setEnabled(False)
        self.iter_label.setText("")
        self.cluster_canvas.clear("Chưa có kết quả phân cụm")
        self.elbow_canvas.clear("Chưa khảo sát Elbow")
        self.metrics_table.setRowCount(0)
        self.centroid_table.setRowCount(0)
        self.metrics_note.setText("")
        self._reset_stats()
        self.kmeans_panel.set_export_enabled(False)
        self._last_evaluation = None
        self._last_elbow = None
        self._last_experiment = None
        self._update_table_export()


class _StatCard(QFrame):
    """Ô chỉ số nhỏ phía trên biểu đồ hội tụ."""

    def __init__(self, title: str) -> None:
        super().__init__()
        self.setObjectName("StatCard")
        title_label = QLabel(title)
        title_label.setObjectName("StatTitle")
        self._value = QLabel("–")
        self._value.setObjectName("StatValue")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(2)
        layout.addWidget(title_label)
        layout.addWidget(self._value)

    def set_value(self, value) -> None:
        self._value.setText(str(value))

    def value(self) -> str:
        return self._value.text()


def _header_bar() -> QFrame:
    bar = QFrame()
    bar.setObjectName("HeaderBar")
    bar.setFixedHeight(58)
    title = QLabel("ClusterLab")
    title.setObjectName("AppTitle")
    subtitle = QLabel("Phân cụm và trực quan hóa dữ liệu bằng K-Means")
    subtitle.setObjectName("AppSubtitle")
    layout = QHBoxLayout(bar)
    layout.setContentsMargins(20, 0, 20, 0)
    layout.setSpacing(14)
    layout.addWidget(title)
    layout.addWidget(subtitle)
    layout.addStretch()
    return bar


def _cell(value) -> QTableWidgetItem:
    item = QTableWidgetItem(str(value))
    if isinstance(value, (int, float)) or str(value).replace(".", "", 1).replace("-", "", 1).isdigit():
        item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
    return item


def _make_table(headers) -> QTableWidget:
    table = QTableWidget(0, len(headers))
    if headers:
        table.setHorizontalHeaderLabels(headers)
    table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
    table.setAlternatingRowColors(True)
    table.verticalHeader().setVisible(False)
    table.verticalHeader().setDefaultSectionSize(30)
    table.setShowGrid(False)
    table.setEditTriggers(QTableWidget.NoEditTriggers)
    return table


def _looks_like_id(dataset, column: str) -> bool:
    """Cột số nguyên tăng dần 1, 2, 3... thường là mã dòng, mặc định không chọn."""
    values = dataset.column_values(column)
    if any(not isinstance(v, float) or not v.is_integer() for v in values):
        return False
    return values == sorted(values) and len(set(values)) == len(values)
