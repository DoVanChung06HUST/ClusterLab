"""Khung cấu hình K-Means, Elbow và so sánh thực nghiệm."""

from __future__ import annotations

from clusterlab.shared.exceptions import InvalidConfigError
from clusterlab.shared.models.kmeans_config import MAX_N_INIT
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDoubleSpinBox,
    QFormLayout,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

COMPARE_DEFAULTS = {
    "init_method": "random, kmeans++, maximin",
    "k": "2, 3, 4, 5",
    "seed": "0, 1, 2, 3, 4",
    "max_iter": "1, 2, 5, 100",
    "n_init": "1, 5, 10",
}


class KMeansPanel(QWidget):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        # --- cấu hình ---
        self.k_spin = QSpinBox()
        self.k_spin.setRange(1, 50)
        self.k_spin.setValue(3)
        self.init_combo = QComboBox()
        self.init_combo.addItem("K-Means++", "kmeans++")
        self.init_combo.addItem("Ngẫu nhiên", "random")
        self.init_combo.addItem("Maximin", "maximin")
        self.max_iter_spin = QSpinBox()
        self.max_iter_spin.setRange(1, 10000)
        self.max_iter_spin.setValue(300)
        self.tol_spin = QDoubleSpinBox()
        self.tol_spin.setDecimals(6)
        self.tol_spin.setRange(0.0, 1.0)
        self.tol_spin.setSingleStep(0.0001)
        self.tol_spin.setValue(0.0001)
        self.seed_check = QCheckBox("Cố định seed")
        self.seed_check.setChecked(True)
        self.seed_spin = QSpinBox()
        self.seed_spin.setRange(0, 2**31 - 1)
        self.seed_check.toggled.connect(self.seed_spin.setEnabled)
        self.n_init_spin = QSpinBox()
        self.n_init_spin.setRange(1, MAX_N_INIT)
        self.n_init_spin.setValue(1)
        self.n_init_spin.setToolTip(
            "Số lần khởi tạo độc lập; giữ lần có WCSS nhỏ nhất để tránh kẹt cực tiểu địa phương"
        )
        self.run_button = QPushButton("Chạy K-Means")

        cfg_box = QGroupBox("2. Cấu hình K-Means")
        form = QFormLayout(cfg_box)
        form.addRow("Số cụm K:", self.k_spin)
        form.addRow("Khởi tạo:", self.init_combo)
        form.addRow("max_iter:", self.max_iter_spin)
        form.addRow("tolerance:", self.tol_spin)
        seed_row = QHBoxLayout()
        seed_row.addWidget(self.seed_check)
        seed_row.addWidget(self.seed_spin)
        form.addRow("Seed:", seed_row)
        form.addRow("n_init:", self.n_init_spin)
        form.addRow(self.run_button)

        # --- Elbow ---
        self.kmin_spin = QSpinBox()
        self.kmin_spin.setRange(1, 50)
        self.kmin_spin.setValue(1)
        self.kmax_spin = QSpinBox()
        self.kmax_spin.setRange(3, 50)
        self.kmax_spin.setValue(8)
        self.elbow_button = QPushButton("Khảo sát Elbow")
        elbow_box = QGroupBox("3. Gợi ý số cụm")
        eform = QFormLayout(elbow_box)
        krow = QHBoxLayout()
        krow.addWidget(self.kmin_spin)
        krow.addWidget(self.kmax_spin)
        eform.addRow("K từ / đến:", krow)
        eform.addRow(self.elbow_button)

        # --- So sánh ---
        self.param_combo = QComboBox()
        for p in COMPARE_DEFAULTS:
            self.param_combo.addItem(p)
        self.values_edit = QLineEdit(COMPARE_DEFAULTS["init_method"])
        self.param_combo.currentTextChanged.connect(
            lambda p: self.values_edit.setText(COMPARE_DEFAULTS[p])
        )
        self.compare_button = QPushButton("So sánh")
        cmp_box = QGroupBox("4. So sánh thực nghiệm")
        cform = QFormLayout(cmp_box)
        cform.addRow("Tham số:", self.param_combo)
        cform.addRow("Giá trị:", self.values_edit)
        cform.addRow(self.compare_button)

        # --- Lưu kết quả ---
        self.export_csv_button = QPushButton("Xuất CSV")
        self.export_json_button = QPushButton("Xuất JSON")
        self.export_elbow_button = QPushButton("Bảng Elbow")
        self.export_compare_button = QPushButton("Bảng so sánh")
        for b in (self.export_csv_button, self.export_json_button,
                  self.export_elbow_button, self.export_compare_button):
            b.setProperty("secondary", True)
        self.export_elbow_button.setToolTip("Xuất bảng K và WCSS của lần khảo sát Elbow gần nhất ra CSV")
        self.export_compare_button.setToolTip("Xuất bảng so sánh thực nghiệm gần nhất ra CSV")
        export_box = QGroupBox("5. Lưu kết quả")
        xgrid = QGridLayout(export_box)
        xgrid.addWidget(self.export_csv_button, 0, 0)
        xgrid.addWidget(self.export_json_button, 0, 1)
        xgrid.addWidget(self.export_elbow_button, 1, 0)
        xgrid.addWidget(self.export_compare_button, 1, 1)
        self.set_export_enabled(False)
        self.set_table_export_enabled(elbow=False, compare=False)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)
        for form_layout in (form, eform, cform):
            _tidy_form(form_layout)
        layout.addWidget(cfg_box)
        layout.addWidget(elbow_box)
        layout.addWidget(cmp_box)
        layout.addWidget(export_box)

    def apply_defaults(self, config) -> None:
        """Lấy giá trị mặc định từ AppConfig (configs/app_config.json)."""
        self.k_spin.setValue(config.default_k)
        index = self.init_combo.findData(config.default_init_method)
        self.init_combo.setCurrentIndex(max(index, 0))
        self.max_iter_spin.setValue(config.default_max_iter)
        self.tol_spin.setValue(config.default_tolerance)
        self.seed_spin.setValue(config.default_seed)
        self.n_init_spin.setValue(config.default_n_init)
        self.kmin_spin.setValue(config.elbow_k_min)
        self.kmax_spin.setValue(config.elbow_k_max)

    def set_export_enabled(self, enabled: bool) -> None:
        self.export_csv_button.setEnabled(enabled)
        self.export_json_button.setEnabled(enabled)

    def set_table_export_enabled(self, *, elbow: bool, compare: bool) -> None:
        self.export_elbow_button.setEnabled(elbow)
        self.export_compare_button.setEnabled(compare)

    def config_kwargs(self) -> dict:
        return {
            "k": self.k_spin.value(),
            "init_method": self.init_combo.currentData(),
            "max_iter": self.max_iter_spin.value(),
            "tolerance": self.tol_spin.value(),
            "seed": self.seed_spin.value() if self.seed_check.isChecked() else None,
            "n_init": self.n_init_spin.value(),
        }

    def compare_request(self) -> tuple[str, list]:
        param = self.param_combo.currentText()
        parts = [p.strip() for p in self.values_edit.text().split(",") if p.strip()]
        if param == "init_method":
            return param, parts
        try:
            return param, [int(p) for p in parts]
        except ValueError:
            raise InvalidConfigError(f"Giá trị của {param} phải là số nguyên, cách nhau bởi dấu phẩy") from None

    def set_busy(self, busy: bool) -> None:
        for b in (self.run_button, self.elbow_button, self.compare_button):
            b.setEnabled(not busy)


def _tidy_form(form: QFormLayout) -> None:
    form.setLabelAlignment(Qt.AlignLeft | Qt.AlignVCenter)
    form.setHorizontalSpacing(12)
    form.setVerticalSpacing(9)
    form.setFieldGrowthPolicy(QFormLayout.AllNonFixedFieldsGrow)
