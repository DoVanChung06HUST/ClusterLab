"""Cửa sổ chính của bản GUI demo.

GUI chỉ gọi DataController và ClusteringController; không tính toán thuật
toán. Chạy K-Means, Elbow và so sánh được đưa sang luồng nền (QThreadPool).
"""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QThreadPool, QTimer, Qt
from PySide6.QtWidgets import (
    QComboBox,
    QFileDialog,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSlider,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from clusterlab.business.controllers import ClusteringController, DataController
from clusterlab.presentation.views import DataPanel, KMeansPanel
from clusterlab.presentation.visualization import PlotCanvas, draw_elbow, draw_iteration
from clusterlab.presentation.workers import SignalObserver, TaskWorker

PREVIEW_ROWS = 200


class MainWindow(QMainWindow):
    def __init__(self, data_controller: DataController, clustering_controller: ClusteringController) -> None:
        super().__init__()
        self.setWindowTitle("ClusterLab (bản demo)")
        self.resize(1280, 800)
        self._data = data_controller
        self._clustering = clustering_controller
        self._pool = QThreadPool.globalInstance()
        self._workers: set[TaskWorker] = set()  # giữ tham chiếu tới khi worker xong

        self.data_panel = DataPanel()
        self.kmeans_panel = KMeansPanel()
        self.kmeans_panel.setEnabled(False)
        left = QWidget()
        left_layout = QVBoxLayout(left)
        left_layout.addWidget(self.data_panel)
        left_layout.addWidget(self.kmeans_panel)
        left_layout.addStretch()
        scroll = QScrollArea()
        scroll.setWidget(left)
        scroll.setWidgetResizable(True)
        scroll.setFixedWidth(330)

        self.tabs = QTabWidget()
        self.tabs.addTab(self._build_data_tab(), "Dữ liệu")
        self.tabs.addTab(self._build_cluster_tab(), "Hội tụ")
        self.tabs.addTab(self._build_elbow_tab(), "Elbow")
        self.tabs.addTab(self._build_metrics_tab(), "Chỉ số")

        central = QWidget()
        layout = QHBoxLayout(central)
        layout.addWidget(scroll)
        layout.addWidget(self.tabs, 1)
        self.setCentralWidget(central)
        self.statusBar().showMessage("Mở một file CSV để bắt đầu")

        self._play_timer = QTimer(self)
        self._play_timer.setInterval(600)
        self._play_timer.timeout.connect(self._step_forward)
        self._connect()

    # ---------- dựng giao diện ----------

    def _build_data_tab(self) -> QWidget:
        self.data_table = QTableWidget()
        self.data_table.setAlternatingRowColors(True)
        return self.data_table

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
        self.iter_label = QLabel("")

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

        layout = QVBoxLayout(w)
        layout.addLayout(axes)
        layout.addWidget(self.cluster_canvas, 1)
        layout.addLayout(controls)
        return w

    def _build_elbow_tab(self) -> QWidget:
        self.elbow_canvas = PlotCanvas()
        self.elbow_canvas.clear("Chưa khảo sát Elbow")
        return self.elbow_canvas

    def _build_metrics_tab(self) -> QWidget:
        self.metrics_table = QTableWidget(0, 8)
        self.metrics_table.setHorizontalHeaderLabels(
            ["Mã lần chạy", "K", "Khởi tạo", "Seed", "WCSS", "Silhouette", "Số vòng", "Lý do dừng"]
        )
        self.metrics_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.metrics_table.setAlternatingRowColors(True)
        self.metrics_table.verticalHeader().setVisible(False)
        self.metrics_note = QLabel("")
        self.metrics_note.setWordWrap(True)
        w = QWidget()
        layout = QVBoxLayout(w)
        layout.addWidget(self.metrics_note)
        layout.addWidget(self.metrics_table)
        return w

    def _connect(self) -> None:
        self.data_panel.open_button.clicked.connect(self.on_open_csv)
        self.data_panel.prepare_button.clicked.connect(self.on_prepare)
        self.kmeans_panel.run_button.clicked.connect(self.on_run)
        self.kmeans_panel.elbow_button.clicked.connect(self.on_elbow)
        self.kmeans_panel.compare_button.clicked.connect(self.on_compare)
        self.iter_slider.valueChanged.connect(self._show_iteration)
        self.prev_button.clicked.connect(lambda: self.iter_slider.setValue(self.iter_slider.value() - 1))
        self.next_button.clicked.connect(self._step_forward)
        self.play_button.clicked.connect(self._toggle_play)
        self.x_combo.currentIndexChanged.connect(lambda _: self._show_iteration(self.iter_slider.value()))
        self.y_combo.currentIndexChanged.connect(lambda _: self._show_iteration(self.iter_slider.value()))

    # ---------- dữ liệu ----------

    def on_open_csv(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Chọn file CSV", "", "CSV (*.csv)")
        if path:
            self.load_csv(path)

    def load_csv(self, path: str) -> None:
        try:
            df = self._data.import_data(path)
            columns = self._data.numeric_columns()
        except Exception as exc:
            self._error(str(exc))
            return
        self.data_panel.file_label.setText(f"{Path(path).name}: {df.shape[0]} dòng, {df.shape[1]} cột")
        # Cột kiểu số thứ tự 1, 2, 3... thường là ID nên mặc định bỏ chọn
        id_like = tuple(c for c in columns if df[c].is_monotonic_increasing and df[c].is_unique
                        and str(df[c].dtype).startswith("int"))
        self.data_panel.set_columns(columns, unchecked=id_like)
        self._fill_data_table(df)
        self.kmeans_panel.setEnabled(False)
        self.tabs.setCurrentIndex(0)
        self.statusBar().showMessage("Chọn đặc trưng và bấm Áp dụng tiền xử lý")

    def _fill_data_table(self, df) -> None:
        shown = df.head(PREVIEW_ROWS)
        self.data_table.clear()
        self.data_table.setRowCount(len(shown))
        self.data_table.setColumnCount(len(shown.columns))
        self.data_table.setHorizontalHeaderLabels([str(c) for c in shown.columns])
        for i, row in enumerate(shown.itertuples(index=False)):
            for j, value in enumerate(row):
                text = "" if value is None or value != value else str(value)  # NaN -> ô trống
                self.data_table.setItem(i, j, QTableWidgetItem(text))
        self.data_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

    def on_prepare(self) -> None:
        try:
            dataset, report = self._data.prepare(self.data_panel.selected_features(), self.data_panel.scaling())
        except Exception as exc:
            self._error(str(exc))
            return
        self._clustering.set_dataset(dataset)
        names = list(dataset.feature_names)
        for combo, idx in ((self.x_combo, 0), (self.y_combo, 1 if len(names) > 1 else 0)):
            combo.blockSignals(True)
            combo.clear()
            combo.addItems(names)
            combo.setCurrentIndex(idx)
            combo.blockSignals(False)
        self.kmeans_panel.setEnabled(True)
        self._reset_result_views()
        self.statusBar().showMessage(
            f"Dữ liệu sẵn sàng: {dataset.n_samples} dòng x {dataset.n_features} đặc trưng, "
            f"loại {report.rows_dropped} dòng thiếu/không hợp lệ"
        )

    # ---------- phân cụm ----------

    def on_run(self) -> None:
        try:
            self._clustering.configure(**self.kmeans_panel.config_kwargs())
        except Exception as exc:
            self._error(str(exc))
            return
        worker = TaskWorker(lambda obs: self._clustering.run(observer=obs), None)
        # Observer phát signal mỗi vòng; Qt tự chuyển sang luồng GUI
        worker.args = (SignalObserver(worker.signals),)
        worker.signals.progress.connect(
            lambda t, w: self.statusBar().showMessage(f"Đang chạy... vòng {t}, WCSS = {w:.4f}")
        )
        self._start(worker, self._on_run_done)

    def _on_run_done(self, result) -> None:
        n = self._clustering.iteration_count()
        self.iter_slider.blockSignals(True)
        self.iter_slider.setRange(0, n - 1)
        self.iter_slider.setValue(0)
        self.iter_slider.blockSignals(False)
        self.iter_slider.setEnabled(True)
        self._show_iteration(0)
        self.tabs.setCurrentIndex(1)
        evaluation = self._clustering.evaluate()
        self._fill_metrics([(result, evaluation)])
        self.metrics_note.setText(
            "Kết quả lần chạy hiện tại." + (f" Silhouette N/A: {evaluation.reason}" if evaluation.reason else "")
        )
        state = "hội tụ" if result.converged else "chưa hội tụ (đạt max_iter)"
        self.statusBar().showMessage(
            f"Xong: {result.n_iter} vòng, {state}, WCSS = {result.wcss:.4f}, "
            f"Silhouette = {evaluation.silhouette_text}, {result.elapsed_time * 1000:.1f} ms"
        )

    def _show_iteration(self, t: int) -> None:
        result = self._clustering.current_result
        if result is None:
            return
        snapshot = self._clustering.get_iteration(t)
        X = result.prepared_dataset.X
        draw_iteration(
            self.cluster_canvas, X, snapshot, result.prepared_dataset.feature_names,
            self.x_combo.currentIndex(), max(self.y_combo.currentIndex(), 0),
            self._clustering.iteration_count(),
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

    # ---------- Elbow và so sánh ----------

    def on_elbow(self) -> None:
        kmin, kmax = self.kmeans_panel.kmin_spin.value(), self.kmeans_panel.kmax_spin.value()
        try:
            self._clustering.configure(**self.kmeans_panel.config_kwargs())
        except Exception as exc:
            self._error(str(exc))
            return
        self._start(TaskWorker(self._clustering.suggest_k, list(range(kmin, kmax + 1))), self._on_elbow_done)

    def _on_elbow_done(self, elbow) -> None:
        draw_elbow(self.elbow_canvas, elbow)
        self.tabs.setCurrentIndex(2)
        text = elbow.suggested_k if elbow.suggested_k is not None else "không có điểm gãy rõ ràng"
        self.statusBar().showMessage(f"Elbow xong, K gợi ý: {text}")

    def on_compare(self) -> None:
        try:
            self._clustering.configure(**self.kmeans_panel.config_kwargs())
            param, values = self.kmeans_panel.compare_request()
        except Exception as exc:
            self._error(str(exc))
            return
        worker = TaskWorker(self._clustering.compare, param, values)
        self._start(worker, self._on_compare_done)

    def _on_compare_done(self, experiment) -> None:
        self._fill_metrics(list(zip(experiment.runs, experiment.evaluations)))
        self.metrics_note.setText(
            f"So sánh theo tham số '{experiment.varied_parameter}' trên cùng dữ liệu, "
            "các tham số khác giữ nguyên."
        )
        self.tabs.setCurrentIndex(3)
        self.statusBar().showMessage(f"So sánh xong {len(experiment.runs)} lần chạy")

    def _fill_metrics(self, rows) -> None:
        self.metrics_table.setRowCount(len(rows))
        for i, (r, ev) in enumerate(rows):
            cells = [
                r.run_id, r.config.k, r.config.init_method,
                "-" if r.config.seed is None else r.config.seed,
                f"{ev.wcss:.4f}", ev.silhouette_text, r.n_iter, r.stop_reason.value,
            ]
            for j, value in enumerate(cells):
                self.metrics_table.setItem(i, j, QTableWidgetItem(str(value)))

    # ---------- tiện ích ----------

    def _start(self, worker: TaskWorker, on_done) -> None:
        self.kmeans_panel.set_busy(True)
        self.data_panel.setEnabled(False)
        self._workers.add(worker)

        def finish():
            self._workers.discard(worker)
            self.kmeans_panel.set_busy(False)
            self.data_panel.setEnabled(True)

        worker.signals.finished.connect(lambda res: (finish(), on_done(res)))
        worker.signals.failed.connect(lambda msg: (finish(), self._error(msg)))
        worker.setAutoDelete(False)
        self._pool.start(worker)

    def _reset_result_views(self) -> None:
        self._play_timer.stop()
        self.play_button.setText("Phát")
        self.iter_slider.setEnabled(False)
        self.iter_label.setText("")
        self.cluster_canvas.clear("Chưa có kết quả phân cụm")
        self.elbow_canvas.clear("Chưa khảo sát Elbow")
        self.metrics_table.setRowCount(0)
        self.metrics_note.setText("")

    def _error(self, message: str) -> None:
        self.statusBar().showMessage("Lỗi: " + message)
        QMessageBox.warning(self, "ClusterLab", message)
