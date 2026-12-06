"""Khung cấu hình K-Means, Elbow và so sánh thực nghiệm."""

from __future__ import annotations

from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDoubleSpinBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLineEdit,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

COMPARE_DEFAULTS = {
    "init_method": "random, kmeans++",
    "k": "2, 3, 4, 5",
    "seed": "0, 1, 2, 3, 4",
    "max_iter": "1, 2, 5, 100",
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

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(cfg_box)
        layout.addWidget(elbow_box)
        layout.addWidget(cmp_box)

    def config_kwargs(self) -> dict:
        return {
            "k": self.k_spin.value(),
            "init_method": self.init_combo.currentData(),
            "max_iter": self.max_iter_spin.value(),
            "tolerance": self.tol_spin.value(),
            "seed": self.seed_spin.value() if self.seed_check.isChecked() else None,
        }

    def compare_request(self) -> tuple[str, list]:
        param = self.param_combo.currentText()
        parts = [p.strip() for p in self.values_edit.text().split(",") if p.strip()]
        if param == "init_method":
            return param, parts
        return param, [int(p) for p in parts]

    def set_busy(self, busy: bool) -> None:
        for b in (self.run_button, self.elbow_button, self.compare_button):
            b.setEnabled(not busy)
